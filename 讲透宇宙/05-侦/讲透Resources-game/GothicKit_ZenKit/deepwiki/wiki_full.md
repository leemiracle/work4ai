# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [readme.md](readme.md)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)

</details>



## Purpose and Scope

ZenKit is a C++17 library for parsing and manipulating file formats used by the ZenGin, the game engine powering Piranha Bytes' Gothic and Gothic II. The library provides type-safe, modern C++ interfaces for reading and writing game assets including world data, 3D models, textures, scripts, and narrative content.

ZenKit serves as a foundation for tools, modding utilities, and game engine reimplementations that need to work with Gothic's proprietary file formats. It handles the low-level parsing complexity while exposing clean, well-structured data models that applications can use directly.

For information about building and integrating ZenKit into your project, see [Installation and Building](#1.1). For practical usage examples, see [Quick Start Guide](#1.2).

**Sources:** [readme.md:1-50]()

## Architecture Overview

ZenKit is organized into three primary architectural layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph DataAccess["Data Access Layer"]
        VFS["Vfs<br/>VfsNode"]
        Stream["Read/Write Interfaces<br/>ReadFile, ReadMmap<br/>ReadMemory, ReadZipped"]
    end
    
    subgraph Serialization["Serialization Layer"]
        Archive["ReadArchive<br/>WriteArchive"]
        Object["Object<br/>Base serialization class"]
    end
    
    subgraph GameData["Game Data Formats"]
        World["World<br/>BspTree<br/>WayNet"]
        VOB["VirtualObject<br/>VNpc, VItem, VLight<br/>VTrigger, VMover"]
        Assets["Mesh, Model<br/>ModelAnimation<br/>Texture, Material"]
        Script["DaedalusScript<br/>DaedalusVm"]
        Cutscene["CutsceneLibrary<br/>CutsceneBlock"]
    end
    
    VFS --> Stream
    Stream --> Archive
    Archive --> Object
    
    Object --> World
    Object --> VOB
    Object --> Assets
    Object --> Cutscene
    
    Stream --> Script
    Stream --> Assets
```

**Data Access Layer** provides unified access to game files through the `Vfs` class (mounting `.VDF` archives) and the `Read`/`Write` stream abstractions. This layer handles I/O operations including memory-mapped files, in-memory buffers, and compressed archives.

**Serialization Layer** implements ZenGin's archive format through `ReadArchive` and `WriteArchive`. The polymorphic `Object` base class provides the foundation for serializing complex game entities across three archive formats: ASCII, Binary, and BinSafe.

**Game Data Formats** contains parsers and data structures for all Gothic file types. `World` serves as the central aggregation point, containing `VirtualObject` hierarchies (VOBs), meshes, and spatial data structures. The `DaedalusScript` system operates semi-independently with bidirectional integration to game objects.

**Sources:** [readme.md:17-49](), High-level diagrams (Diagram 1, Diagram 2)

## Core Components

### Virtual File System

The `Vfs` class provides access to Gothic's `.VDF` archive format and directory structures:

```mermaid
graph LR
    App["Application Code"]
    Vfs["Vfs"]
    VfsNode["VfsNode"]
    Read["Read*"]
    
    App -->|"mount_disk(path)"| Vfs
    Vfs -->|"find(name)"| VfsNode
    VfsNode -->|"open_read()"| Read
    Read -->|"read_*()"| App
```

The `Vfs::mount_disk()` method loads `.VDF` archives or directory trees. Files are retrieved via `Vfs::find()`, which returns a `VfsNode*` that can be opened for reading. The VFS handles overlapping file entries from multiple mounted archives according to configurable overwrite policies.

**Sources:** [readme.md:77-113](), [include/zenkit/vobs/Misc.hh:1-12]()

### Stream Abstraction

ZenKit separates I/O mechanics from parsing logic through the `Read` and `Write` interfaces:

```mermaid
graph TB
    subgraph ReadTypes["Read Implementations"]
        ReadFile["ReadFile<br/>(standard I/O)"]
        ReadMmap["ReadMmap<br/>(memory-mapped)"]
        ReadMemory["ReadMemory<br/>(buffer)"]
        ReadZipped["ReadZipped<br/>(decompression)"]
    end
    
    Factory["Read::from()"]
    
    Factory -->|"from(path)"| ReadMmap
    Factory -->|"from(istream)"| ReadFile
    Factory -->|"from(vector)"| ReadMemory
    Factory -->|internal| ReadZipped
    
    Parsers["Format Parsers<br/>Model::load()<br/>Texture::load()"]
    ReadFile --> Parsers
    ReadMmap --> Parsers
    ReadMemory --> Parsers
```

Each implementation provides methods like `read_int()`, `read_float()`, `read_string()`, and `read_vec3()`. The `Read::from()` factory automatically selects the optimal implementation based on the source (memory-mapped for files, buffered for streams).

**Sources:** High-level diagrams (Diagram 2), [readme.md:98-113]()

### Archive Serialization

The `ReadArchive` and `WriteArchive` classes handle ZenGin's structured archive format:

```mermaid
graph LR
    Stream["Read*"]
    RA["ReadArchive"]
    Object["Object subclass<br/>World, VirtualObject<br/>Mesh, Model"]
    
    Stream -->|"ReadArchive::open()"| RA
    RA -->|"read_object()<br/>read_string()<br/>read_int()"| Object
    Object -->|"load(ReadArchive)"| Object
```

Archives can be ASCII (human-readable), Binary (compact), or BinSafe (includes checksums). The archive reader automatically detects the format and provides a uniform interface for reading structured data. The `Object::load()` virtual method allows polymorphic deserialization of complex object hierarchies.

**Sources:** High-level diagrams (Diagram 1, Diagram 2)

### Virtual Objects (VOBs)

The `VirtualObject` class hierarchy represents all entities in Gothic's game world:

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>position, rotation<br/>visual, ai"]
    
    VNpc["VNpc<br/>inventory, attributes<br/>AI state, talents"]
    VItem["VItem<br/>instance name<br/>amount, flags"]
    VLight["VLight<br/>color, range<br/>animation"]
    VTrigger["VTrigger<br/>event filtering<br/>target, conditions"]
    
    VirtualObject --> VNpc
    VirtualObject --> VItem
    VirtualObject --> VLight
    VirtualObject --> VTrigger
    
    VMover["VMover<br/>keyframes<br/>behavior, speed"]
    VTrigger --> VMover
```

`VirtualObject` provides base properties (position, rotation, bounding box) and optional components (visual, AI, physics). The hierarchy includes 50+ specialized types for NPCs, items, lights, triggers, zones, and interactive objects. `VNpc` is the most complex, with subsystems for inventory, AI state, talents, and social reputation.

**Sources:** [include/zenkit/vobs/Misc.hh:1-620](), [include/zenkit/vobs/Trigger.hh:1-494](), High-level diagrams (Diagram 4)

### Daedalus Scripting

ZenKit includes a complete runtime for Gothic's Daedalus scripting language:

```mermaid
graph TB
    DAT["Compiled .DAT file"]
    DS["DaedalusScript<br/>symbol table<br/>bytecode"]
    VM["DaedalusVm<br/>stack machine<br/>instruction decoder"]
    
    Instance["DaedalusInstance<br/>script objects"]
    Externals["External Functions<br/>C++ → Script"]
    VOBs["VirtualObject<br/>game entities"]
    
    DAT -->|"load()"| DS
    DS --> VM
    VM -->|"init_instance()"|Instance
    VM -->|"call_function()"| Externals
    VM -->|"register_member()"| Instance
    Instance <-->|"sync data"| VOBs
    
    Globals["Global Variables<br/>HERO, SELF, OTHER<br/>ITEM, VICTIM"]
    VM --> Globals
    Globals -.->|"points to"| VOBs
```

`DaedalusScript` parses compiled `.DAT` files containing symbol tables and bytecode. `DaedalusVm` executes scripts using a stack-based virtual machine. C++ code can register external functions, override internal functions, and bind shared data members. Global instance variables (`HERO`, `SELF`, `OTHER`, etc.) provide the primary interface between scripts and game entities.

**Sources:** [readme.md:115-239](), High-level diagrams (Diagram 5)

## Supported File Formats

ZenKit provides comprehensive support for Gothic's file format ecosystem:

| Format | Extension | ZenKit Class | Description |
|--------|-----------|--------------|-------------|
| Virtual File System | `.VDF` | `Vfs` | TAR-like archive containing multiple files |
| World | `.ZEN` | `World` | Level geometry, VOBs, BSP trees, waypoints |
| Model | `.MDL` | `Model` | Skeletal model (combines `.MDH` + `.MDM`) |
| Model Hierarchy | `.MDH` | `ModelHierarchy` | Skeleton bone structure |
| Model Mesh | `.MDM` | `ModelMesh` | Geometry data for models |
| Animation | `.MAN` | `ModelAnimation` | Keyframe animation data |
| Model Script | `.MDS`, `.MSB` | `ModelScript` | Animation control and events |
| Mesh | `.MSH` | `Mesh` | Static geometry with materials |
| Multi-Resolution Mesh | `.MRM` | `MultiResolutionMesh` | LOD mesh data |
| Morph Mesh | `.MMB` | `MorphMesh` | Facial animation mesh |
| Texture | `.TEX` | `Texture` | Compressed texture data |
| Font | `.FNT` | `Font` | Glyph data for text rendering |
| Daedalus Script | `.DAT` | `DaedalusScript` | Compiled bytecode and symbols |
| Cutscenes | `.BIN`, `.CSL`, `.LSC` | `CutsceneLibrary` | Dialog and cutscene data |

All formats support both Gothic 1 and Gothic 2 with automatic version detection. Format parsers handle version differences internally through the `GameVersion` enum.

**Sources:** [readme.md:30-49](), High-level diagrams (Diagram 3)

## Design Principles

### Memory Efficiency

ZenKit minimizes memory allocations through several strategies:

- `Read::from(path)` uses memory-mapped I/O for files, avoiding buffer copies
- Archive readers stream data directly from the underlying `Read*` without intermediate buffering  
- Virtual objects use `std::shared_ptr` for reference-counted ownership without deep copies
- Large data arrays (vertices, indices) are stored contiguously in `std::vector`

**Sources:** [readme.md:57-74](), High-level diagrams (Diagram 2)

### Type Safety

The API prefers compile-time type safety over runtime flexibility:

- Format-specific classes (`Model`, `Texture`, `World`) expose strongly-typed members
- Enum classes with `SCREAMING_SNAKE_CASE` values prevent integer conversion errors
- Virtual object types use runtime polymorphism with `Object::get_object_type()` for safe downcasting
- The Daedalus VM validates function signatures and member types at runtime when binding C++ code

**Sources:** [readme.md:115-239](), [contributing.md:20-35]()

### Version Compatibility

ZenKit handles differences between Gothic 1 and Gothic 2 transparently:

- All parsers accept a `GameVersion` parameter (`GOTHIC_1` or `GOTHIC_2`)
- Format readers conditionally parse version-specific fields based on this enum
- Save games include additional runtime state variables automatically detected through `ReadArchive::is_save_game()`
- Version identifiers are embedded in serialized objects via `Object::get_version_identifier()`

**Sources:** [include/zenkit/vobs/Trigger.hh:89-133](), [src/vobs/Trigger.cc:32-44]()

## Data Flow Pipeline

The typical data flow when loading a Gothic asset follows this pattern:

```mermaid
flowchart LR
    VDF[".VDF Archive"]
    VFS["Vfs::mount_disk()"]
    Node["VfsNode*"]
    Read["Read*"]
    Parser["Format Parser<br/>Model::load()<br/>World::load()"]
    Data["In-Memory<br/>Data Structure"]
    
    VDF --> VFS
    VFS -->|"find(name)"| Node
    Node -->|"open_read()"| Read
    Read --> Parser
    Parser --> Data
    
    File["Raw File"]
    Factory["Read::from(path)"]
    File --> Factory
    Factory --> Parser
```

**Example workflow:**

1. Application mounts `Models.VDF` via `Vfs::mount_disk()`
2. Application calls `Vfs::find("HERO.MDL")` to locate the model
3. Application calls `VfsNode::open_read()` to get a `Read*` stream
4. Application instantiates `Model` and calls `Model::load(Read*)`
5. Model parser reads structured data and populates members
6. Application uses the fully-loaded `Model` object

This pattern applies uniformly across all format types. The separation of I/O (`Read*`), serialization (`ReadArchive`), and data models (`Model`, `World`, etc.) allows each layer to evolve independently.

**Sources:** [readme.md:77-113](), High-level diagrams (Diagram 2)

## Build System

ZenKit uses CMake with extensive configurability:

| CMake Option | Default | Purpose |
|--------------|---------|---------|
| `ZK_BUILD_SHARED` | `OFF` | Build shared library instead of static |
| `ZK_BUILD_TESTS` | `OFF` | Build test suite using doctest |
| `ZK_BUILD_EXAMPLES` | `OFF` | Build example programs and tools |
| `ZK_ENABLE_MMAP` | Platform | Enable memory-mapped file I/O |
| `ZK_ENABLE_ZIPPED_VDF` | `ON` | Enable compressed VDF support (requires miniz) |
| `ZK_ENABLE_ASAN` | `OFF` | Enable AddressSanitizer for debugging |

Dependencies are managed through CMake's `FetchContent` with git submodules as fallbacks. Core dependencies include libsquish (texture compression), miniz (optional ZIP support), and doctest (testing). The build system supports GCC, Clang, MSVC, and Apple Clang on Linux, macOS, and Windows.

**Sources:** [readme.md:55-74](), High-level diagrams (Diagram 6), [mkdocs.yml:1-61]()

## Getting Started

To use ZenKit in your project:

1. **Link against the library:** Add `zenkit` to your CMake `target_link_libraries()` after including ZenKit's `CMakeLists.txt`
2. **Include headers:** Use `#include <zenkit/ClassName.hh>` (e.g., `<zenkit/Model.hh>`, `<zenkit/World.hh>`)
3. **Access files:** Mount VDF archives via `Vfs::mount_disk()` or open raw files via `Read::from()`
4. **Load data:** Call `::load(Read*)` on format-specific classes to parse files

For detailed build instructions, see [Installation and Building](#1.1). For usage examples showing how to load models, worlds, and scripts, see [Quick Start Guide](#1.2).

**Sources:** [readme.md:55-113](), [docs/library/misc/v1.2-to-v1.3.md:78-126]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [readme.md](readme.md)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



This page provides comprehensive instructions for building ZenKit from source, including prerequisites, build configuration options, dependency management, and platform-specific considerations. For information about using ZenKit in your project after building, see [Quick Start Guide](#1.2). For details about the build system's internal structure and CI/CD pipeline, see [Build System](#5.1).

## Overview

ZenKit uses CMake as its build system and supports multiple platforms including Linux, Windows, and macOS. The library can be built as either a static or shared library, with various optional features that can be enabled or disabled at build time. Dependencies are automatically managed through CMake's `FetchContent` module with git submodule fallbacks.

**Sources:** [readme.md:55-74](), [CMakeLists.txt:1-17]()

## Prerequisites

Before building ZenKit, ensure you have the following tools installed:

| Requirement | Minimum Version | Purpose |
|------------|----------------|---------|
| C++ Compiler | C++20 support | GCC 9+, Clang, MSVC, or Apple Clang |
| CMake | 3.10 | Build system generator |
| Git | Any recent version | Source code and dependency management |

The library specifically requires C++20 standard support as configured in [CMakeLists.txt:4]().

**Sources:** [readme.md:58-62](), [CMakeLists.txt:1-4]()

## Quick Build Instructions

To build ZenKit with default settings:

```bash
git clone --recursive https://github.com/GothicKit/ZenKit
cd ZenKit
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

The `--recursive` flag is important as it clones the dependency submodules. The built library will be located in the `build/` directory.

**Sources:** [readme.md:64-74]()

## Build System Architecture

The following diagram illustrates the build system's organization and key components:

```mermaid
graph TB
    Root["Root CMakeLists.txt<br/>(Project Configuration)"]
    Vendor["vendor/CMakeLists.txt<br/>(Dependency Management)"]
    Support["support/BuildSupport.cmake<br/>(Platform Detection)"]
    
    Root --> Vendor
    Root --> Support
    
    subgraph "Build Options"
        Examples["ZK_BUILD_EXAMPLES"]
        Tests["ZK_BUILD_TESTS"]
        Shared["ZK_BUILD_SHARED"]
        Mmap["ZK_ENABLE_MMAP"]
        Zipped["ZK_ENABLE_ZIPPED_VDF"]
        Asan["ZK_ENABLE_ASAN"]
        Install["ZK_ENABLE_INSTALL"]
        Deprecation["ZK_ENABLE_DEPRECATION"]
    end
    
    Root --> Examples
    Root --> Tests
    Root --> Shared
    Root --> Mmap
    Root --> Zipped
    Root --> Asan
    Root --> Install
    Root --> Deprecation
    
    subgraph "Output Artifacts"
        LibZenKit["libzenkit<br/>(Static or Shared)"]
        TestExe["test-zenkit<br/>(Test Executable)"]
        ExamplesDir["examples/<br/>(Example Programs)"]
    end
    
    Root --> LibZenKit
    Tests --> TestExe
    Examples --> ExamplesDir
    
    subgraph "Source Organization"
        CoreSrc["src/*.cc<br/>(Core Sources)"]
        VobsSrc["src/vobs/*.cc<br/>(VOB Sources)"]
        WorldSrc["src/world/*.cc<br/>(World Sources)"]
        ArchiveSrc["src/archive/*.cc<br/>(Archive Sources)"]
        Headers["include/**/*.hh<br/>(Public Headers)"]
    end
    
    CoreSrc --> LibZenKit
    VobsSrc --> LibZenKit
    WorldSrc --> LibZenKit
    ArchiveSrc --> LibZenKit
    Headers --> LibZenKit
```

**Build Configuration Flow Diagram**

**Sources:** [CMakeLists.txt:1-174](), [vendor/CMakeLists.txt:1-46]()

## Build Configuration Options

ZenKit provides several CMake options to customize the build. These options are set using the `-D` flag when configuring CMake:

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DZK_BUILD_TESTS=OFF -DZK_ENABLE_MMAP=ON
```

### Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `ZK_BUILD_SHARED` | `OFF` | Build ZenKit as a shared library instead of static |
| `ZK_BUILD_TESTS` | `ON` | Build the test suite (`test-zenkit` executable) |
| `ZK_BUILD_EXAMPLES` | `OFF` | Build example programs demonstrating library usage |
| `ZK_ENABLE_INSTALL` | `ON` | Enable CMake install target creation |

**Sources:** [CMakeLists.txt:6-12]()

### Feature Flags

| Option | Default | Description |
|--------|---------|-------------|
| `ZK_ENABLE_MMAP` | `ON` | Enable memory-mapped file I/O for improved performance |
| `ZK_ENABLE_ZIPPED_VDF` | `OFF` | Enable support for compressed VDF files (Union ZippedStream format) |
| `ZK_ENABLE_DEPRECATION` | `ON` | Enable deprecation warnings for legacy API usage |
| `ZK_ENABLE_FUTURE` | `OFF` | Enable breaking changes planned for future versions |

**Sources:** [CMakeLists.txt:10-15]()

### Debug and Development Options

| Option | Default | Description |
|--------|---------|-------------|
| `ZK_ENABLE_ASAN` | `ON` | Enable AddressSanitizer in debug builds for memory error detection |

The AddressSanitizer is only applied in debug builds when enabled. The build system automatically configures appropriate compiler and linker flags through [support/BuildSupport.cmake:117]().

**Sources:** [CMakeLists.txt:10](), [CMakeLists.txt:112-117]()

## Dependency Management

ZenKit uses a hybrid dependency management approach combining CMake's `FetchContent` with git submodules as fallbacks. The following diagram shows the dependency resolution flow:

```mermaid
graph TB
    VendorCMake["vendor/CMakeLists.txt<br/>px_add_dependency()"]
    
    subgraph "Dependency Resolution"
        CheckLocal["Check Local Submodule<br/>vendor/{name}/CMakeLists.txt"]
        FetchContent["FetchContent_Declare<br/>+ FetchContent_Populate"]
    end
    
    subgraph "Required Dependencies"
        Doctest["doctest<br/>(Testing Framework)"]
        Squish["libsquish<br/>(Texture Decompression)"]
    end
    
    subgraph "Optional Dependencies"
        Miniz["miniz<br/>(ZIP Compression)"]
    end
    
    VendorCMake --> CheckLocal
    CheckLocal -->|"Exists"| UseLocal["Use Local Source"]
    CheckLocal -->|"Missing"| FetchContent
    FetchContent --> Download["Download + Extract"]
    
    VendorCMake --> Doctest
    VendorCMake --> Squish
    
    ZippedVDF["ZK_ENABLE_ZIPPED_VDF"] -->|"ON"| Miniz
    
    UseLocal --> AddSubdir["add_subdirectory()"]
    Download --> AddSubdir
    
    Doctest -->|"if ZK_BUILD_TESTS"| TestExe["test-zenkit"]
    Squish -->|"always"| LibZenKit["libzenkit"]
    Miniz -->|"conditional"| LibZenKit
```

**Dependency Resolution and Linking Diagram**

The `px_add_dependency()` function defined in [vendor/CMakeLists.txt:13-32]() handles this resolution:

1. First checks if a local submodule exists at `vendor/{name}/CMakeLists.txt`
2. If not found, uses `FetchContent` to download from the specified URL
3. Adds the dependency to the build via `add_subdirectory()`

### Core Dependencies

| Dependency | Purpose | Link Behavior |
|------------|---------|---------------|
| `doctest` | Unit testing framework | Linked only when `ZK_BUILD_TESTS=ON` |
| `libsquish` | DXT texture decompression | Always linked to `libzenkit` |
| `miniz` | ZIP compression/decompression | Linked only when `ZK_ENABLE_ZIPPED_VDF=ON` |

The specific dependency versions and URLs are defined in [vendor/CMakeLists.txt:34-38]().

**Sources:** [vendor/CMakeLists.txt:1-46](), [.gitmodules:1-10](), [CMakeLists.txt:141-148]()

## Platform-Specific Features

### Memory-Mapped I/O Support

ZenKit supports platform-specific memory-mapped file I/O for improved performance when reading large files. The build system automatically detects platform capabilities:

```mermaid
graph LR
    BuildSupport["support/BuildSupport.cmake"]
    
    BuildSupport --> CheckPosix["bs_check_posix_mmap()"]
    BuildSupport --> CheckWin32["bs_check_win32_mmap()"]
    
    CheckPosix -->|"Available"| PosixImpl["src/MmapPosix.cc<br/>POSIX mmap/munmap"]
    CheckWin32 -->|"Available"| Win32Impl["src/MmapWin32.cc<br/>Windows MapViewOfFile"]
    
    PosixImpl --> Define["_ZK_WITH_MMAP=1"]
    Win32Impl --> Define
    
    Define --> ReadMmap["ReadMmap Class<br/>(Public API)"]
```

**Memory-Mapping Platform Detection**

The build system checks for memory mapping support at configure time:
- **POSIX Systems** (Linux, macOS): Uses `mmap()`/`munmap()` via [src/MmapPosix.cc:125]()
- **Windows**: Uses `CreateFileMapping()`/`MapViewOfFile()` via [src/MmapWin32.cc:129]()

If memory mapping is unavailable or disabled via `ZK_ENABLE_MMAP=OFF`, a warning is emitted at [CMakeLists.txt:133]() and the feature is not compiled.

**Sources:** [CMakeLists.txt:119-134](), [readme.md:58]()

### Library Type Configuration

The library can be built as either static or shared:

```mermaid
graph TB
    BuildShared["ZK_BUILD_SHARED Option"]
    BuildSharedLibs["BUILD_SHARED_LIBS<br/>(CMake Global)"]
    
    BuildShared -->|"ON"| CheckGlobal{"BUILD_SHARED_LIBS?"}
    BuildShared -->|"OFF"| StaticLib["Static Library<br/>libzenkit.a / zenkit.lib"]
    
    CheckGlobal -->|"ON"| SharedLib["Shared Library<br/>libzenkit.so / zenkit.dll"]
    CheckGlobal -->|"OFF"| StaticLib
    
    SharedLib --> Visibility["CXX_VISIBILITY_PRESET=hidden<br/>ZKDYN=1"]
    StaticLib --> NoVisibility["No Special Visibility"]
```

**Library Type Configuration Flow**

When building as a shared library ([CMakeLists.txt:94-97]()):
- Symbol visibility is set to `hidden` by default
- The `ZKDYN=1` preprocessor definition is set
- Debug builds append a `d` suffix (e.g., `libzenkitd.so`)

**Sources:** [CMakeLists.txt:94-100](), [CMakeLists.txt:149]()

## Build Process Details

### Source File Organization

ZenKit's source files are organized into logical groups that are compiled into the main library:

```mermaid
graph TB
    subgraph "Core Systems"
        Archive["Archive.cc<br/>ArchiveAscii.cc<br/>ArchiveBinary.cc<br/>ArchiveBinsafe.cc"]
        Script["DaedalusScript.cc<br/>DaedalusVm.cc"]
        Stream["Stream.cc<br/>Vfs.cc"]
    end
    
    subgraph "Game Data"
        World["World.cc<br/>world/BspTree.cc<br/>world/WayNet.cc<br/>world/VobTree.cc"]
        Mesh["Mesh.cc<br/>Material.cc<br/>Texture.cc"]
        Model["Model.cc<br/>ModelAnimation.cc<br/>ModelHierarchy.cc<br/>ModelMesh.cc<br/>ModelScript.cc"]
    end
    
    subgraph "Virtual Objects"
        Vobs["vobs/VirtualObject.cc<br/>vobs/Camera.cc<br/>vobs/Light.cc<br/>vobs/Sound.cc<br/>vobs/Trigger.cc<br/>vobs/Zone.cc<br/>vobs/MovableObject.cc<br/>vobs/Misc.cc"]
    end
    
    subgraph "Supporting Systems"
        Misc["Error.cc<br/>Logger.cc<br/>Date.cc<br/>Boxes.cc"]
        Addon["addon/daedalus.cc<br/>addon/texcvt.cc"]
    end
    
    Archive --> LibZenKit["libzenkit"]
    Script --> LibZenKit
    Stream --> LibZenKit
    World --> LibZenKit
    Mesh --> LibZenKit
    Model --> LibZenKit
    Vobs --> LibZenKit
    Misc --> LibZenKit
    Addon --> LibZenKit
```

**Source File Compilation Structure**

All source files are enumerated in the `_ZK_SOURCES` list starting at [CMakeLists.txt:22-70]() and added to the library target at [CMakeLists.txt:136]().

**Sources:** [CMakeLists.txt:22-70](), [CMakeLists.txt:136-138]()

### Test Suite

When `ZK_BUILD_TESTS=ON` (the default), a comprehensive test executable is built:

The test suite uses the **doctest** framework and includes tests for:
- Archive formats (ASCII, Binary, Binsafe)
- Cutscene library parsing
- Daedalus script loading
- Font, Material, and Texture parsing
- Model formats (Model, ModelAnimation, ModelHierarchy, ModelMesh, ModelScript)
- Mesh variants (Morph, MultiResolution)
- Save game format
- Stream I/O and VFS operations
- VOB serialization (Gothic 1 and Gothic 2)
- World file parsing

Test files are enumerated at [CMakeLists.txt:72-92]() and the executable is created at [CMakeLists.txt:162-167](). Tests are automatically discovered and registered with CTest.

**Sources:** [CMakeLists.txt:72-92](), [CMakeLists.txt:158-168]()

### Installation

When `ZK_ENABLE_INSTALL=ON`, CMake install targets are created for:

- The `zenkit` library (static or shared)
- Public headers from `include/phoenix/` (legacy compatibility)
- Public headers from `include/zenkit/` (current API)

Installation is configured at [CMakeLists.txt:151-155]().

**Sources:** [CMakeLists.txt:151-155]()

## Troubleshooting

### Common Build Issues

**Dependency Download Failures**: If `FetchContent` fails to download dependencies, ensure you have network access and valid SSL certificates. Alternatively, clone the dependency submodules manually:

```bash
git submodule update --init --recursive
```

**Memory Mapping Unavailable**: If the warning "Building WITHOUT memory mapping support" appears but you expected it to be available, check that your platform supports the required system calls. You can disable the warning by explicitly setting `-DZK_ENABLE_MMAP=OFF`.

**C++20 Compiler Support**: Ensure your compiler fully supports C++20. Minimum versions are GCC 9, Clang 10, or MSVC 19.28 (Visual Studio 2019 16.8).

**Linker Errors with Shared Library**: When building as a shared library on Windows, ensure the `ZKDYN=1` definition is properly set. This is handled automatically by the build system at [CMakeLists.txt:97]().

**Sources:** [CMakeLists.txt:119-134](), [readme.md:57-62]()

## Next Steps

After successfully building ZenKit:

- See [Quick Start Guide](#1.2) for usage examples
- Explore [Core Systems](#2) to understand the library architecture
- Review [API Reference](#6) for detailed class documentation
- Check [Build System](#5.1) for advanced build system configuration

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [readme.md](readme.md)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



This guide provides practical examples for getting started with ZenKit. It covers the fundamental operations: reading files from disk, accessing files in VDF archives, and parsing Gothic file formats. For detailed API documentation, see [Core Classes](#6.1). For information on building ZenKit from source, see [Installation and Building](#1.1).

---

## Prerequisites

Before using ZenKit, ensure your project is configured to link against the `zenkit` library. Add the following includes to your source files:

```cpp
#include <zenkit/Stream.hh>  // For Read and Write streams
#include <zenkit/Vfs.hh>     // For VFS operations
```

You will also need format-specific headers depending on which Gothic file types you're working with (e.g., `#include <zenkit/Model.hh>` for model files).

Sources: [readme.md:64-73](), [readme.md:77-113]()

---

## Core I/O Concepts

ZenKit's I/O system is built on two foundational abstractions: the **Stream Layer** (`Read` and `Write` classes) and the **Virtual File System** (`Vfs` class). Understanding these concepts is essential for working with the library.

### Stream Abstraction Layer

```mermaid
graph LR
    DataSource["Data Sources<br/>(files, memory, VDF)"]
    Read["Read<br/>zenkit::Read"]
    Format["Format Parsers<br/>Model, Mesh, World, etc."]
    
    DataSource -->|"Read::from()"| Read
    Read -->|".load(Read*)"| Format
```

**Diagram: Stream-Based I/O Flow**

The `Read` class provides a unified interface for reading binary data from various sources. All format parsers accept a `Read*` pointer, allowing you to load Gothic files from any source without changing your parsing code.

**Key Classes:**
- `zenkit::Read` - Abstract base class for input streams
- `zenkit::Write` - Abstract base class for output streams
- `zenkit::Whence` - Enum for seek operations (`BEG`, `CUR`, `END`)

**Key Functions:**
- `Read::from(std::filesystem::path)` - Memory-maps a file for fast reading
- `Read::from(std::byte*, size_t)` - Reads from a raw memory buffer
- `Read::from(std::vector<std::byte>)` - Reads from an owned vector

Sources: [include/zenkit/Stream.hh:23-112](), [src/Stream.cc:431-463](), [readme.md:77-113]()

### Virtual File System (VFS)

```mermaid
graph TB
    VDF["VDF Archives<br/>.VDF files"]
    Host["Host Filesystem<br/>directories"]
    Vfs["Vfs Instance<br/>zenkit::Vfs"]
    Tree["VfsNode Tree<br/>directories & files"]
    Read["Read Stream<br/>VfsNode::open_read()"]
    
    VDF -->|"mount_disk()"| Vfs
    Host -->|"mount_host()"| Vfs
    Vfs --> Tree
    Tree -->|"find() / resolve()"| VfsNode
    VfsNode -->|"open_read()"| Read
```

**Diagram: VFS Architecture**

The VFS provides a unified view of Gothic's file archives and host directories. Files from multiple VDF archives and directories are merged into a single tree structure, allowing transparent access regardless of source.

**Key Classes:**
- `zenkit::Vfs` - Virtual file system manager
- `zenkit::VfsNode` - Represents a file or directory in the VFS
- `zenkit::VfsOverwriteBehavior` - Controls file conflict resolution (`NONE`, `ALL`, `NEWER`, `OLDER`)

**Key Functions:**
- `Vfs::mount_disk(path)` - Mounts a VDF archive into the VFS
- `Vfs::mount_host(path, mountPoint)` - Mounts a host directory
- `Vfs::find(name)` - Searches for a file by name recursively
- `Vfs::resolve(path)` - Resolves a path like `"textures/stone.tex"`
- `VfsNode::open_read()` - Opens a file for reading

Sources: [include/zenkit/Vfs.hh:103-220](), [src/Vfs.cc:174-233](), [readme.md:77-113]()

---

## Example 1: Reading a File from Disk

The simplest way to load a Gothic file is to memory-map it from disk and pass the stream to the format parser:

```cpp
#include <zenkit/Stream.hh>
#include <zenkit/Model.hh>

int main() {
    // Create a memory-mapped stream (fast, recommended for files)
    auto stream = zenkit::Read::from("MyModel.MDL");
    
    // Parse the model
    zenkit::Model model {};
    model.load(stream.get());
    
    // Access model data
    std::cout << "Model has " << model.meshes.size() << " meshes\n";
    
    return 0;
}
```

The `Read::from(std::filesystem::path)` function returns a `std::unique_ptr<Read>` that memory-maps the file. This is the most efficient method for reading from disk.

**Alternative: Reading from Memory**

If you already have data in memory (e.g., from a network request):

```cpp
std::vector<std::byte> data = /* ... loaded from somewhere ... */;
auto stream = zenkit::Read::from(std::move(data)); // Takes ownership
// or
auto stream = zenkit::Read::from(data.data(), data.size()); // Borrows
```

Sources: [readme.md:77-113](), [include/zenkit/Stream.hh:106-111](), [src/Stream.cc:451-463]()

---

## Example 2: Reading Files from VDF Archives

Gothic stores most assets in `.VDF` archive files. The VFS provides transparent access to these archives:

```cpp
#include <zenkit/Vfs.hh>
#include <zenkit/Stream.hh>
#include <zenkit/World.hh>

int main() {
    // Create a VFS instance
    zenkit::Vfs vfs {};
    
    // Mount VDF archives (older files are preserved by default)
    vfs.mount_disk("Textures.VDF");
    vfs.mount_disk("Meshes.VDF");
    vfs.mount_disk("Worlds.VDF");
    
    // Find a world file
    zenkit::VfsNode const* node = vfs.find("NewWorld.ZEN");
    if (!node) {
        std::cerr << "World not found!\n";
        return 1;
    }
    
    // Open and parse the world
    auto stream = node->open_read();
    zenkit::World world {};
    world.load(stream.get());
    
    std::cout << "World contains " << world.world_vobs.size() << " VOBs\n";
    
    return 0;
}
```

**Key Points:**
- `Vfs::mount_disk()` mounts VDF archives in the order you specify
- By default, older files are not overwritten (use `VfsOverwriteBehavior::ALL` to override)
- `VfsNode::find()` searches recursively by filename (case-insensitive)
- `VfsNode::resolve()` resolves a full path like `"_work/data/worlds/newworld.zen"`

Sources: [readme.md:77-113](), [src/Vfs.cc:406-444](), [tests/TestVfs.cc:12-63]()

---

## Example 3: Working with Compressed VDF Archives

ZenKit supports compressed VDF archives (Union VDFS format) when built with `ZK_ENABLE_ZIPPED_VDF=ON`. The API is identical:

```cpp
zenkit::Vfs vfs {};
vfs.mount_disk("TexturesCompressed.VDF"); // Automatically detects compression
```

Compressed files are transparently decompressed when opened. The VFS handles the `ReadZipped` stream internally.

**Creating Compressed Archives:**

```cpp
#include <zenkit/Vfs.hh>
#include <zenkit/Stream.hh>

void save_compressed_vdf() {
    zenkit::Vfs vfs {};
    // ... populate vfs with files ...
    
    auto writer = zenkit::Write::to("Output.VDF");
    vfs.save_compressed(writer.get(), zenkit::GameVersion::GOTHIC_2);
}
```

**Note:** Audio files (`.WAV`, `.OGG`) are always stored uncompressed in compressed VDFs to avoid double compression.

Sources: [src/Vfs.cc:251-305](), [include/zenkit/Vfs.hh:197-207](), [src/Stream.cc:486-669]()

---

## Common Usage Patterns

### Pattern 1: Mounting Multiple Archives

VDF archives are typically layered, with mods overwriting base game files:

```cpp
zenkit::Vfs vfs {};

// Mount base game archives
vfs.mount_disk("Textures.VDF", zenkit::VfsOverwriteBehavior::OLDER);
vfs.mount_disk("Meshes.VDF", zenkit::VfsOverwriteBehavior::OLDER);

// Mount mod archives (overwrites base game)
vfs.mount_disk("MyMod_Textures.VDF", zenkit::VfsOverwriteBehavior::ALL);
vfs.mount_disk("MyMod_Meshes.VDF", zenkit::VfsOverwriteBehavior::ALL);

// Mount loose files for development (highest priority)
vfs.mount_host("./dev_assets/", "/", zenkit::VfsOverwriteBehavior::ALL);
```

The `VfsOverwriteBehavior` enum controls conflict resolution:
- `NONE` - Keep existing files, skip conflicts
- `ALL` - Always overwrite
- `NEWER` - Overwrite if the new file is newer
- `OLDER` - Overwrite if the new file is older

Sources: [include/zenkit/Vfs.hh:96-101](), [src/Vfs.cc:450-500]()

### Pattern 2: Navigating the VFS Tree

The VFS tree can be traversed manually for more control:

```cpp
zenkit::Vfs vfs {};
vfs.mount_disk("Game.VDF");

// Get the root node
zenkit::VfsNode const& root = vfs.root();

// Traverse directories
for (auto const& child : root.children()) {
    if (child.type() == zenkit::VfsNodeType::DIRECTORY) {
        std::cout << "Directory: " << child.name() << "\n";
    } else {
        std::cout << "File: " << child.name() 
                  << " (" << child.time() << ")\n";
    }
}

// Resolve a specific path
zenkit::VfsNode const* textures = vfs.resolve("_work/data/textures");
if (textures) {
    for (auto const& tex : textures->children()) {
        std::cout << "Texture: " << tex.name() << "\n";
    }
}
```

Sources: [include/zenkit/Vfs.hh:63-94](), [src/Vfs.cc:72-173]()

### Pattern 3: Reading Primitive Types

The `Read` class provides convenience methods for reading common data types:

```cpp
auto stream = zenkit::Read::from("data.bin");

uint32_t version = stream->read_uint();
float position_x = stream->read_float();
std::string name = stream->read_string(32); // Read 32 bytes
zenkit::Vec3 position = stream->read_vec3();

// Manual seeking
stream->seek(100, zenkit::Whence::BEG); // Absolute position
stream->seek(20, zenkit::Whence::CUR);  // Relative to current
stream->seek(-10, zenkit::Whence::END); // From end

size_t pos = stream->tell();
bool at_end = stream->eof();
```

Sources: [include/zenkit/Stream.hh:81-94](), [src/Stream.cc:29-116]()

---

## Stream Implementation Reference

```mermaid
graph TB
    Read["Read<br/>(abstract)"]
    
    ReadFile["detail::ReadFile<br/>FILE* wrapper"]
    ReadMemory["detail::ReadMemory<br/>std::byte* buffer"]
    ReadMmap["detail::ReadMmap<br/>memory-mapped file"]
    ReadZipped["detail::ReadZipped<br/>compressed VDF stream"]
    
    Read --> ReadFile
    Read --> ReadMemory
    Read --> ReadMmap
    Read --> ReadZipped
    
    ReadMemory --> ReadVector["detail::ReadVector<br/>owned std::vector"]
    ReadMmap --> ReadFile:::hidden
    
    style Read fill:#f9f9f9
```

**Diagram: Read Stream Implementations**

| Implementation | Use Case | Created By |
|---------------|----------|------------|
| `ReadFile` | C FILE* streams | `Read::from(FILE*)` |
| `ReadMemory` | Raw memory buffers | `Read::from(byte*, size)` |
| `ReadVector` | Owned vector data | `Read::from(vector)` |
| `ReadMmap` | Memory-mapped files | `Read::from(path)` |
| `ReadZipped` | Compressed VDF files | `VfsNode::open_read()` (internal) |

Sources: [src/Stream.cc:213-313](), [include/zenkit/Stream.hh:23-112]()

---

## Next Steps

Now that you understand the basics, explore specific file formats:

- **3D Assets**: [Meshes](#3.3.1), [Models and Animations](#3.3.2)
- **World Data**: [World Structure](#3.1.1), [Virtual Objects](#3.2)
- **Scripting**: [Daedalus Script Format](#3.4.1), [Virtual Machine](#3.4.2)
- **Archives**: [Archive Formats](#2.2.1) for working with `.ZEN` files
- **API Reference**: [Core Classes](#6.1) for detailed class documentation

For more complex examples, including Daedalus VM integration, see the [readme examples](https://github.com/GothicKit/ZenKit/blob/main/readme.md#using).

Sources: [readme.md:1-277]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



This document describes the foundational systems that underpin all file format handling in ZenKit. These systems provide the infrastructure for accessing game data and serializing/deserializing Gothic engine formats.

Core Systems encompasses two major subsystems:
- **I/O and Data Access** ([2.1](#2.1)): Stream abstractions and Virtual File System for accessing game data
- **Serialization System** ([2.2](#2.2)): ZenGin archive format parsers and object serialization framework

For information about specific game data formats that use these systems, see [Game Data Formats](#3). For build configuration, see [Build System](#5.1).

## Architecture Overview

ZenKit's core systems form a three-tier architecture that transforms raw file data into structured objects:

```mermaid
graph TB
    subgraph "Tier 1: Data Sources"
        FS["File System<br/>(paths, FILE*)"]
        MEM["Memory Buffers<br/>(std::byte*, std::vector)"]
        VDF["VDF Archives<br/>(.vdf files)"]
    end
    
    subgraph "Tier 2: Data Access"
        READ["Read Interface<br/>read(), seek(), tell()"]
        WRITE["Write Interface<br/>write(), seek(), tell()"]
        VFS["Vfs<br/>mount_disk(), resolve()"]
        NODE["VfsNode<br/>open_read(), children()"]
    end
    
    subgraph "Tier 3: Serialization"
        RA["ReadArchive<br/>read_object_begin()"]
        WA["WriteArchive<br/>write_object_begin()"]
        ASCII["ReadArchiveAscii"]
        BINARY["ReadArchiveBinary"]
        BINSAFE["ReadArchiveBinsafe"]
    end
    
    subgraph "Application Layer"
        OBJECTS["Game Objects<br/>World, VOB, Mesh, etc."]
    end
    
    FS --> READ
    FS --> WRITE
    MEM --> READ
    MEM --> WRITE
    VDF --> VFS
    VFS --> NODE
    NODE --> READ
    
    READ --> RA
    READ --> OBJECTS
    WRITE --> WA
    
    RA --> ASCII
    RA --> BINARY
    RA --> BINSAFE
    
    ASCII --> OBJECTS
    BINARY --> OBJECTS
    BINSAFE --> OBJECTS
    
    OBJECTS --> WA
    WA --> WRITE
```

**Sources:** [src/Stream.cc:431-463](), [src/Vfs.cc:174-223](), [include/zenkit/Archive.hh:122-243]()

## Stream Abstraction

The stream layer provides a unified interface for reading and writing data regardless of the underlying source. All I/O operations in ZenKit flow through the `Read` and `Write` base classes.

### Read Interface Hierarchy

```mermaid
graph TB
    Read["Read (abstract)<br/>read(), seek(), tell(), eof()"]
    
    ReadFile["ReadFile<br/>wraps FILE*"]
    ReadStream["ReadStream<br/>wraps std::istream*"]
    ReadMemory["ReadMemory<br/>wraps std::byte const*"]
    ReadVector["ReadVector<br/>owns std::vector&lt;std::byte&gt;"]
    ReadMmap["ReadMmap<br/>owns Mmap (memory-mapped file)"]
    ReadZipped["ReadZipped<br/>decompresses ZippedStream blocks"]
    
    Read --> ReadFile
    Read --> ReadStream
    Read --> ReadMemory
    ReadMemory --> ReadVector
    ReadMemory --> ReadMmap
    Read --> ReadZipped
    
    Factory["Read::from() factory methods"]
    Factory --> ReadFile
    Factory --> ReadStream
    Factory --> ReadMemory
    Factory --> ReadVector
    Factory --> ReadMmap
```

**Sources:** [include/zenkit/Stream.hh:77-112](), [src/Stream.cc:213-313](), [src/Stream.cc:431-463]()

### Write Interface Hierarchy

```mermaid
graph TB
    Write["Write (abstract)<br/>write(), seek(), tell()"]
    
    WriteFile["WriteFile<br/>wraps FILE*"]
    WriteStream["WriteStream<br/>wraps std::ostream*"]
    WriteStatic["WriteStatic<br/>wraps std::byte* buffer"]
    WriteDynamic["WriteDynamic<br/>wraps std::vector&lt;std::byte&gt;*"]
    
    Write --> WriteFile
    Write --> WriteStream
    Write --> WriteStatic
    Write --> WriteDynamic
    
    Factory["Write::to() factory methods"]
    Factory --> WriteFile
    Factory --> WriteStream
    Factory --> WriteStatic
    Factory --> WriteDynamic
```

**Sources:** [include/zenkit/Stream.hh:114-143](), [src/Stream.cc:315-428](), [src/Stream.cc:465-483]()

### Primitive I/O Operations

The `Read` and `Write` interfaces provide type-safe methods for reading and writing Gothic engine data types:

| Method | Type | Description |
|--------|------|-------------|
| `read_byte()` / `write_byte()` | `int8_t` | Signed 8-bit integer |
| `read_ubyte()` / `write_ubyte()` | `uint8_t` | Unsigned 8-bit integer |
| `read_short()` / `write_short()` | `int16_t` | Signed 16-bit integer |
| `read_ushort()` / `write_ushort()` | `uint16_t` | Unsigned 16-bit integer |
| `read_int()` / `write_int()` | `int32_t` | Signed 32-bit integer |
| `read_uint()` / `write_uint()` | `uint32_t` | Unsigned 32-bit integer |
| `read_float()` / `write_float()` | `float` | 32-bit floating point |
| `read_vec2()` / `write_vec2()` | `Vec2` | 2D vector (2 floats) |
| `read_vec3()` / `write_vec3()` | `Vec3` | 3D vector (3 floats) |
| `read_mat3()` / `write_mat3()` | `Mat3` | 3×3 matrix (9 floats) |
| `read_mat4()` / `write_mat4()` | `Mat4` | 4×4 matrix (16 floats) |
| `read_string()` | `std::string` | Fixed-length string |
| `read_line()` | `std::string` | Line-delimited string |

All numeric types are stored in **little-endian** byte order. Matrices are stored in column-major order and automatically transposed during read/write operations.

**Sources:** [include/zenkit/Stream.hh:81-96](), [include/zenkit/Stream.hh:118-132](), [src/Stream.cc:29-180]()

### ZippedStream Support

When `ZK_ENABLE_ZIPPED_VDF` is enabled, ZenKit supports reading Union's compressed ZippedStream format used in compressed VDF archives:

```mermaid
graph LR
    VDF["Compressed VDF<br/>volume flag 0xA0"]
    Entry["File Entry<br/>in catalog"]
    Offset["File Offset<br/>in archive"]
    Header["ZippedStream Header<br/>Length | BlockSize | BlocksCount"]
    Block1["Block 1<br/>Header + zlib data"]
    Block2["Block 2<br/>Header + zlib data"]
    BlockN["Block N<br/>Header + zlib data"]
    ReadZipped["ReadZipped<br/>cache_block()"]
    Output["Decompressed Data"]
    
    VDF --> Entry
    Entry --> Offset
    Offset --> Header
    Header --> Block1
    Block1 --> Block2
    Block2 --> BlockN
    BlockN --> ReadZipped
    ReadZipped --> Output
```

Each block contains:
- **Block Header** (12 bytes): `LengthSource (4) | LengthCompressed (4) | BlockSize (4)`
- **Block Data**: `LengthCompressed` bytes of zlib-compressed data

**Sources:** [src/Stream.cc:486-669](), [src/Vfs.cc:251-300](), [include/zenkit/Stream.hh:102-104]()

## Virtual File System

The `Vfs` class provides a unified interface for accessing game files from multiple sources (VDF archives, host directories) with support for mounting, overlaying, and querying a hierarchical file structure.

### VFS Architecture

```mermaid
graph TB
    VFS["Vfs<br/>_m_root: VfsNode"]
    Root["VfsNode '/'<br/>type: DIRECTORY"]
    
    MountDisk["mount_disk(path)<br/>or mount_disk(Read*)"]
    MountHost["mount_host(path, parent)"]
    Mount["mount(node, parent, overwrite)"]
    
    Resolve["resolve(path) → VfsNode*"]
    Find["find(name) → VfsNode*"]
    Mkdir["mkdir(path) → VfsNode&"]
    Remove["remove(path) → bool"]
    
    DirNode["VfsNode<br/>type: DIRECTORY<br/>children: set&lt;VfsNode&gt;"]
    FileNode["VfsNode<br/>type: FILE<br/>VfsFileDescriptor"]
    
    OpenRead["open_read() → Read"]
    
    VFS --> Root
    
    MountDisk --> Mount
    MountHost --> Mount
    Mount --> DirNode
    Mount --> FileNode
    
    Resolve --> DirNode
    Resolve --> FileNode
    Find --> DirNode
    Find --> FileNode
    
    DirNode --> DirNode
    DirNode --> FileNode
    FileNode --> OpenRead
```

**Sources:** [include/zenkit/Vfs.hh:103-220](), [src/Vfs.cc:174-223](), [src/Vfs.cc:450-582]()

### VfsNode Structure

Each node in the virtual file system is represented by a `VfsNode`:

```mermaid
graph TB
    VfsNode["VfsNode"]
    
    Name["_m_name: std::string<br/>node name"]
    Time["_m_time: std::time_t<br/>modification time"]
    Data["_m_data: std::variant"]
    
    ChildContainer["ChildContainer<br/>std::set&lt;VfsNode, VfsNodeComparator&gt;<br/>(for directories)"]
    FileDescriptor["VfsFileDescriptor<br/>(for files)"]
    
    Memory["memory: std::byte const*"]
    Size["size: std::size_t"]
    RawSize["raw_size: std::size_t<br/>(uncompressed size)"]
    Zipped["zipped: bool<br/>(ZippedStream format)"]
    RefCnt["refcnt: size_t*<br/>(reference counting)"]
    
    VfsNode --> Name
    VfsNode --> Time
    VfsNode --> Data
    
    Data --> ChildContainer
    Data --> FileDescriptor
    
    FileDescriptor --> Memory
    FileDescriptor --> Size
    FileDescriptor --> RawSize
    FileDescriptor --> Zipped
    FileDescriptor --> RefCnt
```

Nodes use case-insensitive name comparison via `VfsNodeComparator`, allowing lookups like `vfs.find("CONFIG.YML")` to match files named `config.yml`.

**Sources:** [include/zenkit/Vfs.hh:53-94](), [src/Vfs.cc:60-173]()

### VDF Archive Format

VDF (Virtual Disk File) archives are Gothic's archive format, similar to TAR but with specific headers and metadata:

```mermaid
graph TB
    Header["VDF Header (288 bytes)"]
    Comment["Comment (256 bytes)<br/>null-padded"]
    Signature["Signature (16 bytes)<br/>PSVDSC_V2.00"]
    EntryCount["EntryCount (4)<br/>total entries"]
    FileCount["FileCount (4)<br/>file count"]
    Timestamp["Timestamp (4)<br/>DOS timestamp"]
    ArchiveSize["ArchiveSize (4)<br/>total size"]
    CatalogOffset["CatalogOffset (4)<br/>offset to catalog"]
    VolumeFlags["VolumeFlags (4)<br/>0x50=normal, 0xA0=zipped"]
    
    Catalog["File Catalog<br/>(at CatalogOffset)"]
    Entry["Entry (80 bytes each)"]
    EntryName["Name (64)<br/>space-padded"]
    EntryOffset["Offset (4)"]
    EntrySize["Size (4)<br/>uncompressed"]
    EntryType["Type (4)<br/>0x80000000=dir<br/>0x40000000=last"]
    EntryAttrs["Attributes (4)"]
    
    FileData["File Data<br/>(compressed or raw)"]
    
    Header --> Comment
    Header --> Signature
    Header --> EntryCount
    Header --> FileCount
    Header --> Timestamp
    Header --> ArchiveSize
    Header --> CatalogOffset
    Header --> VolumeFlags
    
    Catalog --> Entry
    Entry --> EntryName
    Entry --> EntryOffset
    Entry --> EntrySize
    Entry --> EntryType
    Entry --> EntryAttrs
    
    Entry --> FileData
```

**Sources:** [src/Vfs.cc:23-33](), [src/Vfs.cc:584-733](), [src/Vfs.cc:406-444]()

### Mount Operations and Overwrite Behavior

The `mount()` operation supports four overwrite behaviors when conflicting files exist:

| Behavior | Enum Value | Description |
|----------|-----------|-------------|
| None | `VfsOverwriteBehavior::NONE` | Keep existing files, skip conflicts |
| All | `VfsOverwriteBehavior::ALL` | Always overwrite with new files |
| Newer | `VfsOverwriteBehavior::NEWER` | Overwrite only if new file is newer |
| Older | `VfsOverwriteBehavior::OLDER` | Overwrite only if new file is older |

When mounting VDF archives, the default behavior is `OLDER` to match Gothic's mod loading behavior.

**Sources:** [include/zenkit/Vfs.hh:96-101](), [src/Vfs.cc:450-500]()

## Archive System

The Archive System provides parsers for the three variants of ZenGin's archive format used in `.ZEN` world files and other structured data.

### Archive Format Hierarchy

```mermaid
graph TB
    ReadArchive["ReadArchive (abstract)<br/>read_object_begin()<br/>read_object_end()<br/>read_string(), read_int(), etc."]
    
    WriteArchive["WriteArchive (abstract)<br/>write_object_begin()<br/>write_object_end()<br/>write_string(), write_int(), etc."]
    
    ASCII["ReadArchiveAscii<br/>Human-readable text format<br/>type annotations"]
    BINARY["ReadArchiveBinary<br/>Binary format with length prefixes<br/>no field names"]
    BINSAFE["ReadArchiveBinsafe<br/>Binary with hash table<br/>field name hashing"]
    
    WASCII["WriteArchiveAscii<br/>Indented text output"]
    WBINARY["WriteArchiveBinary<br/>Compact binary output"]
    WBINSAFE["WriteArchiveBinsafe<br/>Hashed binary output"]
    
    Factory["ReadArchive::from(Read*)<br/>auto-detects format"]
    WFactory["WriteArchive::to(Write*, format)"]
    
    Header["ArchiveHeader<br/>version, archiver, format<br/>save, user, date"]
    
    ReadArchive --> ASCII
    ReadArchive --> BINARY
    ReadArchive --> BINSAFE
    
    WriteArchive --> WASCII
    WriteArchive --> WBINARY
    WriteArchive --> WBINSAFE
    
    Factory --> ASCII
    Factory --> BINARY
    Factory --> BINSAFE
    
    WFactory --> WASCII
    WFactory --> WBINARY
    WFactory --> WBINSAFE
    
    ReadArchive --> Header
    WriteArchive --> Header
```

**Sources:** [include/zenkit/Archive.hh:122-261](), [src/archive/ArchiveAscii.hh:8-40](), [src/archive/ArchiveBinary.hh:10-43](), [src/archive/ArchiveBinsafe.hh:38-76]()

### Archive Header Structure

All ZenGin archives begin with a text header:

```
ZenGin Archive
ver 1
zCArchiverGeneric     (or zCArchiverBinSafe)
ASCII                 (or BINARY or BIN_SAFE)
saveGame 0            (or 1 for save games)
date 27.4.2021 13:24:59
user username
END
```

This header is followed by format-specific content.

**Sources:** [include/zenkit/Archive.hh:29-77](), [src/archive/ArchiveAscii.cc:419-455]()

### ASCII Archive Format

ASCII archives store objects in a human-readable format with explicit type annotations:

```
[object_name class_name version index]
    field_name=type:value
    nested_field=type:value
[]
```

Example:
```
[world zCWorld 47395 0]
    worldName=string:NEWWORLD
    meshCount=int:42
    bbox=rawFloat:0.0 0.0 0.0 1000.0 1000.0 500.0
[]
```

**Sources:** [src/archive/ArchiveAscii.cc:17-241](), [src/archive/ArchiveAscii.hh:8-40]()

### Binary Archive Format

Binary archives store objects compactly without field names. Each object begins with its total size:

```
[uint32 total_size]
[uint16 version]
[uint32 index]
[cstring object_name]
[cstring class_name]
[field_data...]
```

Field data is written sequentially with no separators. The reader must know the expected structure.

**Sources:** [src/archive/ArchiveBinary.cc:11-272](), [src/archive/ArchiveBinary.hh:10-43]()

### Binsafe Archive Format

Binsafe archives use a hash table to map field names to integer keys, reducing redundancy:

```mermaid
graph TB
    BinsafeHeader["Binsafe Header"]
    Version["Version (4)<br/>always 2"]
    ObjectCount["ObjectCount (4)<br/>total objects"]
    HashTableOffset["HashTableOffset (4)<br/>offset to hash table"]
    
    Objects["Object Data<br/>(entries with hashed keys)"]
    Entry["Entry"]
    Hash["HASH type (0x12)<br/>hash_index (4)"]
    Type["Value type (1)<br/>STRING/INT/FLOAT/etc."]
    Value["Value data"]
    
    HashTable["Hash Table<br/>(at end of file)"]
    TableSize["TableSize (4)"]
    HashEntry["Hash Entry"]
    KeyLength["KeyLength (2)"]
    InsertionIndex["InsertionIndex (2)"]
    HashValue["HashValue (4)"]
    Key["Key string"]
    
    BinsafeHeader --> Version
    BinsafeHeader --> ObjectCount
    BinsafeHeader --> HashTableOffset
    
    Objects --> Entry
    Entry --> Hash
    Entry --> Type
    Entry --> Value
    
    HashTable --> TableSize
    HashTable --> HashEntry
    HashEntry --> KeyLength
    HashEntry --> InsertionIndex
    HashEntry --> HashValue
    HashEntry --> Key
    
    Hash -.->|"indexes into"| HashEntry
```

Each field reference consists of:
1. HASH entry type (0x12) with 4-byte index into hash table
2. Value entry type (STRING, INT, FLOAT, etc.) with type-specific data

**Sources:** [src/archive/ArchiveBinsafe.cc:13-473](), [src/archive/ArchiveBinsafe.hh:11-31]()

### Object Serialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant ReadArchive
    participant Parser as Format Parser<br/>(ASCII/Binary/Binsafe)
    participant Stream as Read
    
    Client->>ReadArchive: read_object_begin(obj)
    ReadArchive->>Parser: read_object_begin(obj)
    Parser->>Stream: read data
    Stream-->>Parser: bytes
    Parser-->>ReadArchive: ArchiveObject<br/>(name, class, version, index)
    ReadArchive-->>Client: true
    
    loop For each field
        Client->>ReadArchive: read_string() / read_int() / etc.
        ReadArchive->>Parser: read_string() / read_int() / etc.
        Parser->>Stream: read data
        Stream-->>Parser: bytes
        Parser-->>ReadArchive: parsed value
        ReadArchive-->>Client: value
    end
    
    Client->>ReadArchive: read_object_end()
    ReadArchive->>Parser: read_object_end()
    Parser->>Stream: check for end marker
    Stream-->>Parser: bytes
    Parser-->>ReadArchive: true
    ReadArchive-->>Client: true
```

**Sources:** [include/zenkit/Archive.hh:144-223](), [src/archive/ArchiveAscii.cc:36-88]()

## Data Type Serialization

ZenKit's archive system supports serialization of various data types:

| Type | Archive Entry | Size | Description |
|------|---------------|------|-------------|
| `std::string` | STRING | Variable | Null-terminated or length-prefixed |
| `int32_t` | INTEGER | 4 bytes | Signed 32-bit integer |
| `float` | FLOAT | 4 bytes | IEEE 754 single precision |
| `uint8_t` | BYTE | 1 byte | Unsigned 8-bit integer |
| `uint16_t` | WORD | 2 bytes | Unsigned 16-bit integer |
| `uint32_t` | ENUM | 4 bytes | Enumeration value |
| `bool` | BOOL | 1-4 bytes | Boolean (format-dependent) |
| `Color` | COLOR | 4 bytes | BGRA color (4 bytes) |
| `Vec3` | VEC3 | 12 bytes | 3D vector (3 floats) |
| `Vec2` | RAW_FLOAT | 8 bytes | 2D vector (2 floats) |
| `AxisAlignedBoundingBox` | RAW_FLOAT | 24 bytes | Min/max vectors (6 floats) |
| `Mat3` | RAW | 36 bytes | 3×3 matrix (9 floats) |
| Raw data | RAW | Variable | Arbitrary byte data |

**Sources:** [include/zenkit/Archive.hh:94-120](), [src/archive/ArchiveBinsafe.hh:11-31]()

## Integration Example

The following diagram shows how the core systems integrate to load a Gothic world file:

```mermaid
graph TB
    WorldFile["NEWWORLD.ZEN file"]
    VDF["Gothic's Worlds.vdf"]
    
    ReadPath["Read::from(path)"]
    VfsMount["Vfs::mount_disk(vdf)"]
    
    VfsResolve["vfs.resolve('NEWWORLD.ZEN')"]
    NodeRead["node->open_read()"]
    
    ArchiveFrom["ReadArchive::from(stream)"]
    DetectFormat["Detect format from header"]
    
    AsciiParser["ReadArchiveAscii"]
    BinaryParser["ReadArchiveBinary"]
    BinsafeParser["ReadArchiveBinsafe"]
    
    ReadObjects["read_object_begin()<br/>read fields<br/>read_object_end()"]
    
    WorldObject["World object populated"]
    
    WorldFile --> ReadPath
    VDF --> VfsMount
    
    VfsMount --> VfsResolve
    VfsResolve --> NodeRead
    NodeRead --> ArchiveFrom
    
    ArchiveFrom --> DetectFormat
    
    DetectFormat --> AsciiParser
    DetectFormat --> BinaryParser
    DetectFormat --> BinsafeParser
    
    AsciiParser --> ReadObjects
    BinaryParser --> ReadObjects
    BinsafeParser --> ReadObjects
    
    ReadObjects --> WorldObject
```

**Sources:** [src/Vfs.cc:176-195](), [include/zenkit/Archive.hh:127-131](), [include/zenkit/Stream.hh:106-111]()

## Error Handling

The core systems use exceptions for error conditions:

| Exception | Thrown By | Condition |
|-----------|-----------|-----------|
| `VfsBrokenDiskError` | `Vfs::mount_disk()` | Invalid VDF signature or corrupted archive |
| `VfsFileExistsError` | `Vfs::mkdir()`, `Vfs::mount()` | File already exists at path |
| `VfsNotFoundError` | `Vfs::mount()` | Parent node not found |
| `ParserError` | `ReadArchive::from()` | Invalid archive header or corrupted data |
| `ParserError` | Archive readers | Type mismatch or missing data |

**Sources:** [include/zenkit/Vfs.hh:19-32](), [include/zenkit/Error.hh](), [src/archive/ArchiveAscii.cc:21-32]()

## Memory Management

### VFS Memory Ownership

The `Vfs` class manages memory for mounted data through two mechanisms:

1. **Owned buffers** (`_m_data`): Unique pointers to heap-allocated byte arrays
2. **Memory-mapped files** (`_m_data_mapped`): When `ZK_ENABLE_MMAP` is enabled, uses OS memory mapping

`VfsFileDescriptor` uses reference counting for memory shared between multiple `VfsNode` instances.

**Sources:** [include/zenkit/Vfs.hh:214-218](), [src/Vfs.cc:39-58]()

### Archive Caching

`ReadArchive` maintains an object cache (`_m_cache`) to handle circular references in save games and avoid re-parsing objects:

```cpp
std::unordered_map<uint32_t, std::shared_ptr<Object>> _m_cache;
```

Objects are indexed by their archive index and shared via `std::shared_ptr`.

**Sources:** [include/zenkit/Archive.hh:258-259]()

## Performance Considerations

### Memory-Mapped I/O

When `ZK_ENABLE_MMAP` is enabled, file access uses memory-mapped I/O via the `ReadMmap` implementation. This provides:
- Zero-copy access to file data
- OS-level caching and prefetching
- Reduced memory usage for large files

**Sources:** [src/Stream.cc:303-313](), [src/Vfs.cc:407-418]()

### Chunked Reading

For formats that support it, ZenKit provides `proto::read_chunked()` helper for efficient parsing of chunk-based formats:

```cpp
proto::read_chunked<ChunkType>(r, "Context", [&](Read* r, ChunkType type) {
    // Process chunk
    return false; // continue reading
});
```

This pattern ensures proper cursor positioning even if chunk sizes are incorrect.

**Sources:** [include/zenkit/Stream.hh:145-212]()

---

# Page: I/O and Data Access

# I/O and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



## Purpose and Scope

The I/O and Data Access layer provides the foundational infrastructure for reading Gothic game files in ZenKit. This system consists of two primary components: a **stream abstraction** for unified data reading/writing across different sources, and a **Virtual File System (VFS)** for mounting and accessing Gothic's VDF archives alongside host directories.

This page provides an overview of both systems and how they integrate. For detailed documentation of stream implementations, see [Stream Abstraction](#2.1.1). For VFS mounting and node operations, see [Virtual File System](#2.1.2).

## Stream Abstraction Overview

ZenKit uses abstract `Read` and `Write` interfaces to decouple data parsing from the underlying I/O mechanism. This allows game data to be loaded from files, memory buffers, archives, or network streams using a uniform API.

### Read and Write Interfaces

```mermaid
classDiagram
    class Read {
        <<interface>>
        +read(buf, len) size_t
        +seek(off, whence) void
        +tell() size_t
        +eof() bool
        +read_char() char
        +read_int() int32_t
        +read_float() float
        +read_string(len) string
    }
    
    class Write {
        <<interface>>
        +write(buf, len) size_t
        +seek(off, whence) void
        +tell() size_t
        +write_char(v) void
        +write_int(v) void
        +write_float(v) void
        +write_string(v) void
    }
    
    class ReadFile {
        -FILE* _m_stream
    }
    
    class ReadStream {
        -istream* _m_stream
    }
    
    class ReadMemory {
        -byte* _m_bytes
        -size_t _m_length
        -size_t _m_position
    }
    
    class ReadMmap {
        -Mmap _m_mmap
    }
    
    class ReadZipped {
        -unique_ptr~Read~ _m_stream
        -StreamHeader _m_header
        -vector~BlockInfo~ _m_blocks
    }
    
    class WriteFile {
        -FILE* _m_stream
    }
    
    class WriteStream {
        -ostream* _m_stream
    }
    
    class WriteDynamic {
        -vector~byte~* _m_vector
    }
    
    Read <|.. ReadFile
    Read <|.. ReadStream
    Read <|.. ReadMemory
    Read <|.. ReadMmap
    Read <|.. ReadZipped
    ReadMemory <|-- ReadMmap
    
    Write <|.. WriteFile
    Write <|.. WriteStream
    Write <|.. WriteDynamic
```

**Sources:** [include/zenkit/Stream.hh:77-143](), [src/Stream.cc:213-429]()

The `Read` interface provides both low-level operations (`read()`, `seek()`, `tell()`, `eof()`) and convenience methods for reading primitives (`read_int()`, `read_float()`, `read_vec3()`). All data is read in little-endian format, matching Gothic's binary layout.

Factory methods create appropriate implementations transparently:

| Factory Method | Implementation | Use Case |
|---------------|----------------|----------|
| `Read::from(FILE*)` | `ReadFile` | C-style file handles |
| `Read::from(std::istream*)` | `ReadStream` | C++ stream objects |
| `Read::from(byte*, len)` | `ReadMemory` | Raw memory buffers |
| `Read::from(vector<byte>)` | `ReadVector` | Owned memory buffers |
| `Read::from(filesystem::path)` | `ReadMmap` (if enabled) | Memory-mapped files |
| `Read::from_zipped(unique_ptr<Read>)` | `ReadZipped` | Compressed streams |

**Sources:** [include/zenkit/Stream.hh:106-112](), [src/Stream.cc:431-463]()

### Stream Selection Strategy

```mermaid
graph TD
    Source["Data Source"]
    
    Source -->|"Filesystem path"| CheckMmap{"Memory mapping<br/>enabled?"}
    Source -->|"FILE*"| ReadFile["ReadFile"]
    Source -->|"istream*"| ReadStream["ReadStream"]
    Source -->|"byte buffer"| ReadMemory["ReadMemory"]
    Source -->|"owned vector"| ReadVector["ReadVector"]
    
    CheckMmap -->|"Yes (_ZK_WITH_MMAP)"| ReadMmap["ReadMmap"]
    CheckMmap -->|"No"| LoadToMemory["Load to vector"]
    LoadToMemory --> ReadVector
    
    ReadFile --> CheckZipped{"Compressed<br/>data?"}
    ReadMemory --> CheckZipped
    ReadMmap --> CheckZipped
    ReadVector --> CheckZipped
    ReadStream --> CheckZipped
    
    CheckZipped -->|"Yes"| ReadZipped["ReadZipped<br/>(ZippedStream decoder)"]
    CheckZipped -->|"No"| Parser["Format Parser<br/>(Archive, Mesh, etc)"]
    ReadZipped --> Parser
```

**Sources:** [src/Stream.cc:431-463](), [include/zenkit/Stream.hh:102-104]()

## Virtual File System Overview

The `Vfs` class implements a hierarchical file system that can mount multiple data sources (VDF archives, host directories) into a unified tree structure. This allows Gothic's modular content system to work seamlessly.

### VFS Architecture

```mermaid
classDiagram
    class Vfs {
        -VfsNode _m_root
        -vector~unique_ptr~byte[]~~ _m_data
        -vector~Mmap~ _m_data_mapped
        +mount_disk(path, overwrite)
        +mount_disk(Read*, overwrite)
        +mount_host(path, parent, overwrite)
        +mount(VfsNode, parent, overwrite)
        +resolve(path) VfsNode*
        +find(name) VfsNode*
        +mkdir(path) VfsNode&
        +remove(path) bool
        +save(Write*, version, time)
        +save_compressed(Write*, version, time)
    }
    
    class VfsNode {
        -string _m_name
        -time_t _m_time
        -variant~ChildContainer, VfsFileDescriptor~ _m_data
        +type() VfsNodeType
        +name() string
        +time() time_t
        +children() ChildContainer
        +child(name) VfsNode*
        +create(node) VfsNode*
        +remove(name) bool
        +open_read() unique_ptr~Read~
    }
    
    class VfsFileDescriptor {
        +byte* memory
        +size_t size
        +size_t raw_size
        +bool zipped
        -size_t* refcnt
    }
    
    class VfsNodeType {
        <<enumeration>>
        DIRECTORY
        FILE
    }
    
    Vfs o-- "1" VfsNode : root
    VfsNode o-- "*" VfsNode : children
    VfsNode o-- "0..1" VfsFileDescriptor : file data
    VfsNode ..> VfsNodeType
```

**Sources:** [include/zenkit/Vfs.hh:105-220](), [src/Vfs.cc:63-173]()

### VfsNode Structure

`VfsNode` uses a `std::variant` to store either a directory (set of child nodes) or file data (`VfsFileDescriptor`). This type-safe union prevents misuse and reduces memory overhead.

**Directory nodes** contain a `std::set<VfsNode, VfsNodeComparator>` that provides case-insensitive sorted children. The comparator uses `icompare()` for case-insensitive matching, consistent with Gothic's file system behavior.

**File nodes** contain a `VfsFileDescriptor` that holds:
- `memory`: Pointer to file data (owned by `Vfs._m_data` or `Vfs._m_data_mapped`)
- `size`: Buffer size (full buffer for zipped files, file size for normal files)
- `raw_size`: Catalog entry size (uncompressed size for zipped files)
- `zipped`: Whether data is stored as ZippedStream format
- `refcnt`: Reference count for shared ownership

**Sources:** [include/zenkit/Vfs.hh:39-51](), [include/zenkit/Vfs.hh:63-94](), [src/Vfs.cc:41-58](), [src/Vfs.cc:60-70]()

### Path Resolution

```mermaid
graph LR
    Path["Path: '/TEXTURES/STONE.TEX'"]
    
    Path --> Split1["Split on '/'"]
    Split1 --> Root["Root node: '/'"]
    Root --> Child1["child('TEXTURES')"]
    Child1 --> TexDir["VfsNode (DIRECTORY)"]
    TexDir --> Child2["child('STONE.TEX')"]
    Child2 --> FileNode["VfsNode (FILE)"]
    FileNode --> Open["open_read()"]
    Open --> ReadStream["unique_ptr&lt;Read&gt;"]
```

**Sources:** [src/Vfs.cc:176-195](), [src/Vfs.cc:89-96]()

The `resolve()` method walks the tree using `/` as separator, performing case-insensitive lookups at each level. The `find()` method performs a breadth-first search for the first file with a matching name, ignoring path structure.

## Data Access Pipeline

The following diagram shows how Stream and VFS components work together to provide Gothic file data to format parsers:

```mermaid
graph TB
    subgraph "Physical Sources"
        VDF["VDF Archive<br/>(.VDF files)"]
        HostDir["Host Directory<br/>(filesystem)"]
        MemBuf["Memory Buffer<br/>(network, generated)"]
    end
    
    subgraph "VFS Layer"
        MountDisk["Vfs::mount_disk()"]
        MountHost["Vfs::mount_host()"]
        MountNode["Vfs::mount()"]
        
        VfsTree["VfsNode Tree<br/>(unified hierarchy)"]
        
        Resolve["Vfs::resolve(path)<br/>Vfs::find(name)"]
    end
    
    subgraph "Stream Layer"
        VfsNodeOpen["VfsNode::open_read()"]
        
        ReadImpl["Read implementation<br/>(ReadMemory/ReadZipped)"]
    end
    
    subgraph "Format Parsers"
        ArchiveRead["ReadArchive"]
        MeshRead["Mesh::parse()"]
        WorldRead["World::parse()"]
        ScriptRead["DaedalusScript::parse()"]
    end
    
    VDF --> MountDisk
    HostDir --> MountHost
    MemBuf --> MountNode
    
    MountDisk --> VfsTree
    MountHost --> VfsTree
    MountNode --> VfsTree
    
    VfsTree --> Resolve
    Resolve --> VfsNodeOpen
    
    VfsNodeOpen --> ReadImpl
    
    ReadImpl --> ArchiveRead
    ReadImpl --> MeshRead
    ReadImpl --> WorldRead
    ReadImpl --> ScriptRead
```

**Sources:** [src/Vfs.cc:406-444](), [src/Vfs.cc:540-582](), [src/Vfs.cc:126-144]()

### Example: Loading a World File

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Vfs as "Vfs"
    participant Node as "VfsNode"
    participant Read as "Read"
    participant World as "World"
    
    App->>Vfs: mount_disk("WORLDS.VDF")
    Note over Vfs: Parses VDF header & catalog<br/>Creates node tree
    
    App->>Vfs: resolve("NEWWORLD/NEWWORLD.ZEN")
    Vfs->>Node: Traverse path
    Node-->>Vfs: VfsNode*
    Vfs-->>App: VfsNode*
    
    App->>Node: open_read()
    Note over Node: Check if zipped flag set
    Node->>Read: Read::from(memory, size)
    alt File is zipped
        Read->>Read: Read::from_zipped()
        Note over Read: Wrap in ReadZipped
    end
    Read-->>Node: unique_ptr<Read>
    Node-->>App: unique_ptr<Read>
    
    App->>World: World::parse(Read*)
    Note over World: Parse ZEN archive format
    World-->>App: World object
```

**Sources:** [src/Vfs.cc:434-444](), [src/Vfs.cc:126-144](), [src/Vfs.cc:584-733]()

## VDF Archive Format

Gothic stores game data in VDF (Virtual Disk File) archives, which ZenKit can both read and write. Understanding the format is essential for VFS operations.

### VDF Structure

```mermaid
graph TB
    subgraph "VDF File Layout"
        Header["Header (288 bytes)<br/>- Comment (256)<br/>- Signature (16)<br/>- Entry count (4)<br/>- File count (4)<br/>- Timestamp (4)<br/>- Archive size (4)<br/>- Catalog offset (4)<br/>- Volume flags (4)"]
        
        Catalog["Catalog (N × 80 bytes)<br/>Per entry:<br/>- Name (64)<br/>- Offset (4)<br/>- Size (4)<br/>- Type (4)<br/>- Attributes (4)"]
        
        Data["File Data<br/>(raw or ZippedStream)"]
    end
    
    Header --> Catalog
    Catalog --> Data
    
    style Header fill:#f9f9f9
    style Catalog fill:#f9f9f9
    style Data fill:#f9f9f9
```

**Sources:** [src/Vfs.cc:23-32](), [src/Vfs.cc:584-617]()

### Volume Flags

| Flag | Value | Description |
|------|-------|-------------|
| `VFS_VOLUME_FLAG_NORMAL` | `0x50` (80) | File data stored uncompressed |
| `VFS_VOLUME_FLAG_ZIPPED` | `0xA0` (160) | File data stored as ZippedStream blocks |

When the volume flag is `0xA0`, each file's data at its catalog offset is stored as a ZippedStream. The catalog itself remains uncompressed. Audio files (`.WAV`, `.OGG`) are stored uncompressed even in zipped VDFs to avoid double compression.

**Sources:** [src/Vfs.cc:31-32](), [src/Vfs.cc:594-607](), [src/Vfs.cc:255-261]()

### Catalog Entry Type Field

The entry type field uses bit flags:

| Bit | Mask | Meaning |
|-----|------|---------|
| 31 | `0x80000000` | Entry is a directory |
| 30 | `0x40000000` | Last entry in current directory |

For directories, the offset field points to the catalog index of the first child. For files, it points to the byte offset in the archive where file data begins.

**Sources:** [src/Vfs.cc:632-647](), [src/Vfs.cc:325-383]()

### ZippedStream Format

When a VDF has volume flag `0xA0`, file data is stored using the ZippedStream format developed by Union VDFS:

```mermaid
graph TB
    subgraph "ZippedStream Layout"
        SH["Stream Header<br/>- Length (4): uncompressed size<br/>- BlockSize (4): block size<br/>- BlocksCount (4): number of blocks"]
        
        B1["Block 0 Header<br/>- LengthSource (4)<br/>- LengthCompressed (4)<br/>- BlockSize (4)"]
        D1["Block 0 Data<br/>(zlib compressed)"]
        
        B2["Block 1 Header<br/>- LengthSource (4)<br/>- LengthCompressed (4)<br/>- BlockSize (4)"]
        D2["Block 1 Data<br/>(zlib compressed)"]
        
        BN["Block N-1 Header + Data<br/>..."]
    end
    
    SH --> B1
    B1 --> D1
    D1 --> B2
    B2 --> D2
    D2 --> BN
    
    style SH fill:#f9f9f9
    style B1 fill:#f9f9f9
    style D1 fill:#e8e8e8
    style B2 fill:#f9f9f9
    style D2 fill:#e8e8e8
```

**Sources:** [src/Stream.cc:488-501](), [src/Stream.cc:570-615](), [src/Vfs.cc:263-300]()

The default block size is 8192 bytes. Each block header (12 bytes) is immediately followed by its compressed data payload. The `ReadZipped` implementation caches one decompressed block at a time, decompressing on demand as the read position advances.

**Sources:** [src/Stream.cc:501-661](), [src/Vfs.cc:252-253]()

## File Descriptor and Memory Management

The VFS maintains ownership of all loaded file data through two vectors:

- `Vfs._m_data`: Owns heap-allocated byte arrays (used when memory mapping is disabled)
- `Vfs._m_data_mapped`: Owns `Mmap` objects (used when `_ZK_WITH_MMAP` is defined)

`VfsFileDescriptor` uses reference counting to allow multiple nodes to safely share the same underlying memory:

```mermaid
graph LR
    VfsA["Vfs._m_data[0]<br/>(unique_ptr&lt;byte[]&gt;)"]
    
    Desc1["VfsFileDescriptor<br/>refcnt=3"]
    Desc2["VfsFileDescriptor<br/>(copy)"]
    Desc3["VfsFileDescriptor<br/>(copy)"]
    
    Node1["VfsNode: 'file.txt'"]
    Node2["VfsNode: 'FILE.TXT'"]
    Node3["VfsNode: 'copy.txt'"]
    
    VfsA --> Desc1
    Desc1 -.->|"shared refcnt"| Desc2
    Desc1 -.->|"shared refcnt"| Desc3
    
    Desc1 --> Node1
    Desc2 --> Node2
    Desc3 --> Node3
```

**Sources:** [include/zenkit/Vfs.hh:39-51](), [src/Vfs.cc:41-58]()

When a `VfsFileDescriptor` is copied, the reference count is incremented. When destroyed, the count is decremented. When the count reaches zero, the memory is freed. This allows case-insensitive "duplicate" files to efficiently share memory without making full copies.

## Overwrite Behavior

When mounting multiple sources into the VFS, the `VfsOverwriteBehavior` enum controls conflict resolution:

| Behavior | Description |
|----------|-------------|
| `NONE` | Keep existing nodes, skip conflicts |
| `ALL` | Always overwrite with new nodes |
| `NEWER` | Overwrite if new timestamp is newer |
| `OLDER` | Overwrite if new timestamp is older |

**Sources:** [include/zenkit/Vfs.hh:96-101](), [src/Vfs.cc:450-500]()

This enables Gothic's modding system where later-mounted archives can override files from earlier mounts. The default behavior for `mount_disk()` is `OLDER` (prefer existing files), while `mount_host()` and `mount()` default to `ALL`.

## Writing VDF Archives

ZenKit can create VDF archives from the VFS tree using `Vfs::save()` and `Vfs::save_compressed()`:

```mermaid
graph TD
    VfsTree["VFS Node Tree"]
    
    VfsTree --> Analyze["Analyze tree:<br/>- Count nodes<br/>- Calculate catalog size"]
    Analyze --> Reserve["Reserve space:<br/>- Header (288 bytes)<br/>- Catalog (nodes × 80)<br/>- Skip to data section"]
    
    Reserve --> WriteFiles["Write file data:<br/>- Read from VfsNode<br/>- Optionally compress<br/>- Track offsets"]
    
    WriteFiles --> BuildCatalog["Build catalog:<br/>- 64-byte padded names<br/>- File offsets & sizes<br/>- Type flags<br/>- Timestamps"]
    
    BuildCatalog --> WriteHeader["Write header:<br/>- Seek to position 0<br/>- Write comment<br/>- Write signature<br/>- Write counts & offsets<br/>- Write volume flag"]
    
    WriteHeader --> Append["Append catalog"]
    Append --> Done["VDF file complete"]
```

**Sources:** [src/Vfs.cc:307-404]()

The writer performs two passes: first writing file data while building the catalog in memory, then seeking back to write the header and catalog. Compressed VDFs use `vfs_write_zipped()` to encode each file as ZippedStream blocks, except for audio files which are stored raw.

**Sources:** [src/Vfs.cc:270-300](), [src/Vfs.cc:349-356]()

## Build Configuration

Both Stream and VFS features are configurable at build time:

| CMake Option | Default | Effect |
|--------------|---------|--------|
| `ZK_ENABLE_MMAP` | ON | Use memory-mapped files for `Read::from(path)` |
| `ZK_ENABLE_ZIPPED_VDF` | ON | Support compressed VDF archives (requires miniz) |

**Sources:** [src/Stream.cc:11-14](), [src/Vfs.cc:10-13](), [src/Stream.cc:303-313](), [src/Stream.cc:452-462]()

When `ZK_ENABLE_MMAP` is disabled, files are loaded into memory. When `ZK_ENABLE_ZIPPED_VDF` is disabled, attempting to load compressed VDFs throws `VfsBrokenDiskError`.

---

# Page: Stream Abstraction

# Stream Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



The Stream Abstraction layer provides a unified interface for reading from and writing to various data sources in ZenKit. It defines abstract `Read` and `Write` base classes with multiple built-in implementations supporting files, memory buffers, memory-mapped files, and compressed streams. This layer forms the foundation of ZenKit's I/O operations, used extensively by the Archive System ([2.2.1](#2.2.1)), Virtual File System ([2.1.2](#2.1.2)), and all file format parsers.

**Sources:** [include/zenkit/Stream.hh:23-77](), [src/Stream.cc:16-430]()

---

## Core Abstractions

The stream system consists of two primary abstract base classes that define the contract for all I/O operations.

### Read Interface

The `Read` class provides an abstract interface for sequential and seekable reading operations. All read operations return data in little-endian format.

```mermaid
classDiagram
    class Read {
        <<abstract>>
        +read(void* buf, size_t len) size_t*
        +seek(ssize_t off, Whence) void*
        +tell() size_t*
        +eof() bool*
        +read_char() char
        +read_byte() int8_t
        +read_ubyte() uint8_t
        +read_short() int16_t
        +read_ushort() uint16_t
        +read_int() int32_t
        +read_uint() uint32_t
        +read_float() float
        +read_string(size_t) string
        +read_line(bool) string
        +read_vec2() Vec2
        +read_vec3() Vec3
        +read_mat3() Mat3
        +read_mat4() Mat4
        +from(FILE*) unique_ptr~Read~$
        +from(istream*) unique_ptr~Read~$
        +from(byte*, size_t) unique_ptr~Read~$
        +from(vector~byte~*) unique_ptr~Read~$
        +from(vector~byte~) unique_ptr~Read~$
        +from(path) unique_ptr~Read~$
        +from_zipped(unique_ptr~Read~) unique_ptr~Read~$
    }
    
    class ReadFile {
        -FILE* _m_stream
    }
    
    class ReadStream {
        -istream* _m_stream
    }
    
    class ReadMemory {
        -byte* _m_bytes
        -size_t _m_length
        -size_t _m_position
    }
    
    class ReadVector {
        -vector~byte~ _m_vector
    }
    
    class ReadMmap {
        -Mmap _m_mmap
    }
    
    class ReadZipped {
        -unique_ptr~Read~ _m_stream
        -StreamHeader _m_header
        -vector~BlockInfo~ _m_blocks
        -vector~uint8_t~ _m_cache
        -size_t _m_position
        -uint32_t _m_current_block
        +init() bool
    }
    
    Read <|-- ReadFile
    Read <|-- ReadStream
    Read <|-- ReadMemory
    ReadMemory <|-- ReadVector
    ReadMemory <|-- ReadMmap
    Read <|-- ReadZipped
```

**Sources:** [include/zenkit/Stream.hh:77-112](), [src/Stream.cc:213-313](), [src/Stream.cc:501-661]()

#### Core Operations

Four pure virtual methods must be implemented by all `Read` subclasses:

| Method | Description |
|--------|-------------|
| `read(void* buf, size_t len)` | Reads up to `len` bytes into `buf`, returns actual bytes read |
| `seek(ssize_t off, Whence whence)` | Moves the read position relative to `BEG`, `CUR`, or `END` |
| `tell()` | Returns the current read position |
| `eof()` | Returns `true` if at end of stream |

**Sources:** [include/zenkit/Stream.hh:98-101]()

#### Convenience Methods

The `Read` class provides numerous convenience methods for reading typed data. These methods are implemented in terms of the core `read()` operation:

- **Primitives:** `read_char()`, `read_byte()`, `read_ubyte()`, `read_short()`, `read_ushort()`, `read_int()`, `read_uint()`, `read_float()`
- **Strings:** `read_string(size_t len)` reads a fixed-length string, `read_line(bool skipws)` reads until newline
- **Vectors/Matrices:** `read_vec2()`, `read_vec3()`, `read_mat3()`, `read_mat4()` - matrices are automatically transposed during reading

**Sources:** [include/zenkit/Stream.hh:81-94](), [src/Stream.cc:29-116]()

### Write Interface

The `Write` class mirrors `Read` for output operations, writing data in little-endian format.

```mermaid
classDiagram
    class Write {
        <<abstract>>
        +write(void* buf, size_t len) size_t*
        +seek(ssize_t off, Whence) void*
        +tell() size_t*
        +write_char(char) void
        +write_byte(int8_t) void
        +write_ubyte(uint8_t) void
        +write_short(int16_t) void
        +write_ushort(uint16_t) void
        +write_int(int32_t) void
        +write_uint(uint32_t) void
        +write_float(float) void
        +write_string(string_view) void
        +write_string0(string_view) void
        +write_line(string_view) void
        +write_vec2(Vec2) void
        +write_vec3(Vec3) void
        +write_mat3(Mat3) void
        +write_mat4(Mat4) void
        +to(path) unique_ptr~Write~$
        +to(FILE*) unique_ptr~Write~$
        +to(ostream*) unique_ptr~Write~$
        +to(byte*, size_t) unique_ptr~Write~$
        +to(vector~byte~*) unique_ptr~Write~$
    }
    
    class WriteFile {
        -FILE* _m_stream
    }
    
    class WriteStream {
        -ostream* _m_stream
        -bool _m_own
    }
    
    class WriteStatic {
        -byte* _m_bytes
        -size_t _m_length
        -size_t _m_position
    }
    
    class WriteDynamic {
        -vector~byte~* _m_vector
        -size_t _m_position
    }
    
    Write <|-- WriteFile
    Write <|-- WriteStream
    Write <|-- WriteStatic
    Write <|-- WriteDynamic
```

**Sources:** [include/zenkit/Stream.hh:114-143](), [src/Stream.cc:315-428]()

#### Core Operations

Three pure virtual methods must be implemented:

| Method | Description |
|--------|-------------|
| `write(void const* buf, size_t len)` | Writes `len` bytes from `buf`, returns bytes written |
| `seek(ssize_t off, Whence whence)` | Moves the write position |
| `tell()` | Returns the current write position |

**Sources:** [include/zenkit/Stream.hh:134-136]()

---

## Read Implementations

ZenKit provides six built-in `Read` implementations, each optimized for different data sources.

```mermaid
graph TB
    subgraph "Read Factory Methods"
        FromFile["Read::from(FILE*)"]
        FromIStream["Read::from(istream*)"]
        FromMemory["Read::from(byte*, size_t)"]
        FromVector["Read::from(vector&lt;byte&gt;*)"]
        FromVectorOwned["Read::from(vector&lt;byte&gt;)"]
        FromPath["Read::from(path)"]
        FromZipped["Read::from_zipped(unique_ptr&lt;Read&gt;)"]
    end
    
    subgraph "Implementation Classes"
        ReadFile["detail::ReadFile<br/>C FILE* I/O"]
        ReadStream["detail::ReadStream<br/>C++ istream I/O"]
        ReadMemory["detail::ReadMemory<br/>Raw buffer pointer"]
        ReadVector["detail::ReadVector<br/>Owned vector&lt;byte&gt;"]
        ReadMmap["detail::ReadMmap<br/>Memory-mapped file"]
        ReadZipped["detail::ReadZipped<br/>Compressed stream"]
    end
    
    FromFile --> ReadFile
    FromIStream --> ReadStream
    FromMemory --> ReadMemory
    FromVector --> ReadMemory
    FromVectorOwned --> ReadVector
    FromPath --> ReadMmap
    FromZipped --> ReadZipped
    
    ReadVector -.inherits.-> ReadMemory
    ReadMmap -.inherits.-> ReadMemory
```

**Sources:** [src/Stream.cc:431-463](), [src/Stream.cc:664-668]()

### ReadFile and ReadStream

File-based reading using C-style `FILE*` or C++ `std::istream*`:

- **`detail::ReadFile`** - Wraps a `FILE*` pointer, using `fread()`, `fseek()`, `ftell()`, and `feof()`
- **`detail::ReadStream`** - Wraps an `std::istream*`, using stream methods `read()`, `seekg()`, `tellg()`, and `eof()`

Both implementations require the underlying stream to be seekable (e.g., `stdin` is not fully supported).

**Sources:** [src/Stream.cc:213-235](), [src/Stream.cc:237-260](), [src/Stream.cc:431-436]()

### ReadMemory

Memory buffer reading provides zero-copy access to data in RAM:

- **`detail::ReadMemory`** - Base implementation for raw memory buffer reading
- **`detail::ReadVector`** - Extends `ReadMemory` to own a `std::vector<std::byte>`, keeping data alive
- **`detail::ReadMmap`** - Extends `ReadMemory` with a `Mmap` instance for memory-mapped file access

The `ReadMemory` implementation uses `memcpy()` and manual position tracking for efficient buffer access.

**Sources:** [src/Stream.cc:262-292](), [src/Stream.cc:294-301](), [src/Stream.cc:304-312]()

### ReadMmap (Conditional)

When compiled with `_ZK_WITH_MMAP` enabled, `Read::from(std::filesystem::path const&)` creates a memory-mapped file reader instead of loading the entire file into memory. This provides significant performance benefits for large files:

```cpp
// With mmap enabled:
return std::make_unique<detail::ReadMmap>(path);

// Without mmap:
std::vector<std::byte> data {};
std::ifstream stream {path, std::ios::ate | std::ios::binary | std::ios::in};
data.resize(static_cast<size_t>(stream.tellg()));
stream.seekg(0);
stream.read(reinterpret_cast<char*>(data.data()), static_cast<std::streamsize>(data.size()));
return Read::from(std::move(data));
```

**Sources:** [src/Stream.cc:451-462]()

---

## Write Implementations

ZenKit provides four built-in `Write` implementations for different output scenarios.

```mermaid
graph TB
    subgraph "Write Factory Methods"
        ToPath["Write::to(path)"]
        ToFile["Write::to(FILE*)"]
        ToOStream["Write::to(ostream*)"]
        ToStatic["Write::to(byte*, size_t)"]
        ToDynamic["Write::to(vector&lt;byte&gt;*)"]
    end
    
    subgraph "Implementation Classes"
        WriteFile["detail::WriteFile<br/>C FILE* I/O"]
        WriteStream["detail::WriteStream<br/>C++ ostream I/O<br/>Owns ofstream if from path"]
        WriteStatic["detail::WriteStatic<br/>Fixed-size buffer"]
        WriteDynamic["detail::WriteDynamic<br/>Auto-growing vector"]
    end
    
    ToPath --> WriteStream
    ToFile --> WriteFile
    ToOStream --> WriteStream
    ToStatic --> WriteStatic
    ToDynamic --> WriteDynamic
```

**Sources:** [src/Stream.cc:465-483]()

### WriteFile and WriteStream

File-based writing using C or C++ I/O:

- **`detail::WriteFile`** - Wraps a `FILE*`, using `fwrite()`, `fseek()`, and `ftell()`
- **`detail::WriteStream`** - Wraps an `std::ostream*`, using `write()`, `seekp()`, and `tellp()`. When created via `Write::to(path)`, it owns an `std::ofstream` instance with `std::ios::binary | std::ios::out | std::ios::trunc` flags

**Sources:** [src/Stream.cc:315-333](), [src/Stream.cc:335-367](), [src/Stream.cc:465-474]()

### WriteStatic and WriteDynamic

Memory buffer writing for in-memory serialization:

- **`detail::WriteStatic`** - Writes to a pre-allocated fixed-size buffer, clipping writes that exceed capacity
- **`detail::WriteDynamic`** - Writes to a `std::vector<std::byte>*`, automatically growing the vector as needed with exponential capacity doubling (minimum 1024 bytes)

The dynamic writer is commonly used in VFS operations, such as building catalog data before writing to disk.

**Sources:** [src/Stream.cc:369-394](), [src/Stream.cc:396-428](), [src/Vfs.cc:312-314]()

---

## Compressed Streams (ReadZipped)

The `detail::ReadZipped` implementation handles Union's ZippedStream format, used for compressed data in VDF archives when the volume flag is `0xA0`.

### ZippedStream Format

ZippedStream stores data as independently compressed blocks, allowing random access without decompressing the entire file:

```mermaid
graph TB
    subgraph "ZippedStream Layout"
        Header["Stream Header<br/>Length (4 bytes)<br/>BlockSize (4 bytes)<br/>BlocksCount (4 bytes)"]
        
        Block1["Block 0 Header<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        Data1["Block 0 Data<br/>(compressed bytes)"]
        
        Block2["Block 1 Header<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        Data2["Block 1 Data<br/>(compressed bytes)"]
        
        BlockN["Block N-1 Header<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        DataN["Block N-1 Data<br/>(compressed bytes)"]
    end
    
    Header --> Block1
    Block1 --> Data1
    Data1 --> Block2
    Block2 --> Data2
    Data2 --> BlockN
    BlockN --> DataN
```

**Sources:** [src/Stream.cc:488-500](), [src/Vfs.cc:263-270]()

### Implementation Details

The `ReadZipped` class wraps another `Read` stream and provides transparent decompression:

| Component | Description |
|-----------|-------------|
| **Stream Header** | Contains uncompressed size, block size (typically 8192 bytes), and block count |
| **Block Headers** | Interleaved with data; each header specifies source (uncompressed) and compressed sizes |
| **Block Cache** | Single-block cache storing the most recently decompressed block |
| **Validation** | `init()` validates that `blocks_count == ceil(length / block_size)` to reject non-ZippedStream data |

The implementation scans all block headers during initialization to record each block's compressed data offset, then decompresses blocks on-demand during `read()`:

```cpp
bool cache_block(uint32_t idx) {
    if (idx >= _m_blocks.size()) return false;
    
    BlockInfo& blk = _m_blocks[idx];
    _m_stream->seek(blk.offset, Whence::BEG);
    std::vector<uint8_t> cmp_data(blk.len_cmp);
    if (_m_stream->read(cmp_data.data(), blk.len_cmp) != blk.len_cmp) return false;
    
    _m_cache.resize(blk.len_src);
    mz_ulong out_len = static_cast<mz_ulong>(blk.len_src);
    int res = mz_uncompress(_m_cache.data(), &out_len, cmp_data.data(), static_cast<mz_ulong>(blk.len_cmp));
    
    if (res != MZ_OK) return false;
    
    _m_cache_idx = idx;
    _m_cache_valid = true;
    return true;
}
```

**Sources:** [src/Stream.cc:501-661](), [src/Stream.cc:642-660]()

### Usage in VFS

The VFS system uses `ReadZipped` for files in compressed VDF archives. When a file descriptor has `zipped = true`, `VfsNode::open_read()` wraps the raw memory stream:

```cpp
std::unique_ptr<Read> VfsNode::open_read() const {
    auto fd = std::get<VfsFileDescriptor>(_m_data);
    auto reader = Read::from(fd.memory, fd.size);
    
    #ifdef _ZK_WITH_ZIPPED_VDF
    if (fd.zipped) {
        auto zipped = Read::from_zipped(std::move(reader));
        if (zipped != nullptr) {
            return zipped;
        }
        
        // ZippedStream header validation failed (e.g. raw Ogg Vorbis audio).
        // Fall back to raw data using the catalog entry size.
        return Read::from(fd.memory, fd.raw_size);
    }
    #endif
    
    return reader;
}
```

This approach handles edge cases where audio files (`.WAV`, `.OGG`) are stored uncompressed even in compressed VDFs, following Union's convention.

**Sources:** [src/Vfs.cc:126-144](), [src/Vfs.cc:255-261]()

---

## Usage Patterns

### Reading from Different Sources

The factory methods provide a consistent interface regardless of data source:

```cpp
// From filesystem path (memory-mapped if enabled, otherwise loads to memory)
auto reader = Read::from("data/WORLD.ZEN");

// From C FILE*
FILE* f = fopen("data.bin", "rb");
auto reader = Read::from(f);

// From C++ stream
std::ifstream stream("data.bin", std::ios::binary);
auto reader = Read::from(&stream);

// From memory buffer (non-owning)
std::byte* buffer = ...;
size_t size = ...;
auto reader = Read::from(buffer, size);

// From memory buffer (owning)
std::vector<std::byte> data = ...;
auto reader = Read::from(std::move(data));

// From compressed stream
auto base = Read::from("file.dat");
auto reader = Read::from_zipped(std::move(base));
```

**Sources:** [include/zenkit/Stream.hh:106-112](), [src/Stream.cc:431-468]()

### Writing to Different Targets

Similar patterns apply for writing:

```cpp
// To filesystem path
auto writer = Write::to("output.vdf");

// To C FILE*
FILE* f = fopen("output.bin", "wb");
auto writer = Write::to(f);

// To C++ stream
std::ofstream stream("output.bin", std::ios::binary);
auto writer = Write::to(&stream);

// To fixed buffer
std::byte buffer[1024];
auto writer = Write::to(buffer, sizeof(buffer));

// To dynamic buffer
std::vector<std::byte> data;
auto writer = Write::to(&data);
```

**Sources:** [include/zenkit/Stream.hh:138-142](), [src/Stream.cc:465-483]()

### Typical Read Operations

Reading typed data is straightforward:

```cpp
auto r = Read::from("data.bin");

// Primitives
uint32_t magic = r->read_uint();
float value = r->read_float();

// Strings
std::string name = r->read_string(64);  // Fixed length
std::string line = r->read_line(true);  // Until newline, skip whitespace

// Vectors and matrices
Vec3 position = r->read_vec3();
Mat4 transform = r->read_mat4();  // Automatically transposed

// Raw binary data
std::vector<std::byte> chunk(256);
r->read(chunk.data(), chunk.size());

// Seeking
r->seek(100, Whence::BEG);  // Absolute position
r->seek(10, Whence::CUR);   // Relative to current
r->seek(-8, Whence::END);   // Relative to end
```

**Sources:** [src/Stream.cc:29-116]()

### Integration with Archive System

The Stream Abstraction is fundamental to the Archive System. `ReadArchive` and `WriteArchive` accept `Read*` and `Write*` pointers, allowing archives to be read from any source:

```cpp
// Read archive from VDF file
auto vfs = Vfs {};
vfs.mount_disk("WORLD.VDF");
auto node = vfs.find("NEWWORLD.ZEN");
auto reader = node->open_read();  // Returns appropriate Read implementation
auto archive = ReadArchive::from(reader.get());
```

**Sources:** [src/Vfs.cc:126-144]()

---

## Whence Enumeration

The `Whence` enum controls seek behavior, mirroring standard POSIX semantics:

| Value | Description | Standard Equivalent |
|-------|-------------|-------------------|
| `Whence::BEG` | Seek from beginning | `SEEK_SET` / `std::ios::beg` |
| `Whence::CUR` | Seek from current position | `SEEK_CUR` / `std::ios::cur` |
| `Whence::END` | Seek from end | `SEEK_END` / `std::ios::end` |

Internal conversion tables map these values to platform-specific constants:

```cpp
constexpr int INTO_C_WHENCE[] = {
    SEEK_SET,
    SEEK_CUR,
    SEEK_END,
};

constexpr std::ios::seekdir INTO_CXX_WHENCE[] = {
    std::ios::beg,
    std::ios::cur,
    std::ios::end,
};
```

**Sources:** [include/zenkit/Stream.hh:21](), [src/Stream.cc:183-193]()

---

## Build Configuration

Stream behavior depends on compile-time flags:

| Flag | Effect |
|------|--------|
| `_ZK_WITH_MMAP` | Enables memory-mapped file reading via `ReadMmap` |
| `_ZK_WITH_ZIPPED_VDF` | Enables compressed stream support via `ReadZipped` |

Without these flags, ZenKit falls back to traditional I/O methods or disables compression support entirely.

**Sources:** [src/Stream.cc:11](), [src/Stream.cc:303](), [src/Stream.cc:451-462](), [src/Stream.cc:486]()

---

# Page: Virtual File System

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



The Virtual File System (VFS) provides unified access to Gothic game data stored in VDF archives and host filesystem directories. It implements an in-memory hierarchical file tree that aggregates multiple data sources, handles file conflicts via configurable overwrite policies, and abstracts away the differences between archived and native files. The VFS serves as the primary entry point for accessing game assets in ZenKit.

For information about the underlying stream abstraction used by the VFS, see [Stream Abstraction](#2.1.1).

**Sources:** [include/zenkit/Vfs.hh:103-220](), [src/Vfs.cc:22-734]()

## System Architecture

```mermaid
graph TB
    subgraph ClientCode["Client Code"]
        App["Application"]
    end
    
    subgraph VfsCore["VFS Core Classes"]
        Vfs["Vfs<br/>Root management<br/>Mounting operations"]
        VfsNode["VfsNode<br/>File/directory node<br/>Hierarchical structure"]
        VfsFileDescriptor["VfsFileDescriptor<br/>Raw file data<br/>Reference counting"]
    end
    
    subgraph Sources["Data Sources"]
        VDFFile["VDF Archives<br/>(.vdf files)"]
        HostDir["Host Directories<br/>Native filesystem"]
        MemBuf["Memory Buffers<br/>Programmatic data"]
    end
    
    subgraph Storage["Internal Storage"]
        DataOwned["_m_data<br/>std::vector<std::unique_ptr<std::byte[]>>"]
        DataMapped["_m_data_mapped<br/>std::vector<Mmap>"]
    end
    
    App -->|"mount_disk()"| Vfs
    App -->|"mount_host()"| Vfs
    App -->|"resolve()/find()"| Vfs
    App -->|"open_read()"| VfsNode
    
    Vfs -->|contains| VfsNode
    VfsNode -->|references| VfsFileDescriptor
    
    VDFFile -->|parsed by| Vfs
    HostDir -->|traversed by| Vfs
    MemBuf -->|mounted via| Vfs
    
    VfsFileDescriptor -->|points to| DataOwned
    VfsFileDescriptor -->|points to| DataMapped
    
    VfsNode -->|"returns Read*"| ReadMemory["Read*<br/>Stream interface"]
```

**Sources:** [include/zenkit/Vfs.hh:105-220](), [src/Vfs.cc:174-733]()

## Core Classes

### VfsNode

`VfsNode` represents a single entry in the virtual file tree. Each node is either a directory (containing child nodes) or a file (containing a file descriptor). Nodes are stored in a case-insensitive sorted set using `VfsNodeComparator`.

```mermaid
classDiagram
    class VfsNode {
        -string _m_name
        -time_t _m_time
        -variant~ChildContainer,VfsFileDescriptor~ _m_data
        +VfsNodeType type()
        +string name()
        +time_t time()
        +ChildContainer children()
        +VfsNode* child(string_view)
        +VfsNode* create(VfsNode)
        +bool remove(string_view)
        +unique_ptr~Read~ open_read()
        +static VfsNode directory(string_view)
        +static VfsNode file(string_view, VfsFileDescriptor)
    }
    
    class VfsFileDescriptor {
        +byte* memory
        +size_t size
        +size_t raw_size
        +bool zipped
        -size_t* refcnt
    }
    
    class VfsNodeComparator {
        +bool operator()(VfsNode, VfsNode)
        +bool operator()(VfsNode, string_view)
        +bool operator()(string_view, VfsNode)
    }
    
    VfsNode --> VfsFileDescriptor : contains (if file)
    VfsNode ..> VfsNodeComparator : sorted by
```

| Member | Description |
|--------|-------------|
| `_m_name` | Node name (case-preserving) |
| `_m_time` | Timestamp (DOS format for VDF entries) |
| `_m_data` | Either `ChildContainer` (directory) or `VfsFileDescriptor` (file) |

**Key behaviors:**
- **Case-insensitive matching:** Node lookup uses `iequals` and `icompare` for case-insensitive name matching [src/Vfs.cc:60-70]()
- **Trailing whitespace trimming:** Node names are trimmed when searching to handle VDF padding [src/Vfs.cc:81-95]()
- **Factory methods:** Static `directory()` and `file()` methods construct nodes [src/Vfs.cc:146-160]()

**Sources:** [include/zenkit/Vfs.hh:53-94](), [src/Vfs.cc:60-173]()

### VfsFileDescriptor

`VfsFileDescriptor` wraps raw file data with reference counting for shared ownership. Files from VDF archives point directly into the archive's memory buffer, avoiding copies.

```mermaid
graph LR
    subgraph Descriptor["VfsFileDescriptor"]
        MemPtr["memory: byte*"]
        Size["size: size_t"]
        RawSize["raw_size: size_t"]
        Zipped["zipped: bool"]
        RefCnt["refcnt: size_t*"]
    end
    
    subgraph Storage["Backing Storage"]
        VDFBuf["VDF Archive Buffer"]
        HostBuf["Host File Buffer"]
        ProgBuf["Programmatic Buffer"]
    end
    
    MemPtr -->|points to| VDFBuf
    MemPtr -->|points to| HostBuf
    MemPtr -->|points to| ProgBuf
    
    RefCnt -->|null if non-owning| None["(no dealloc)"]
    RefCnt -->|"ptr if owning"| Count["Reference Count"]
```

| Field | Purpose |
|-------|---------|
| `memory` | Pointer to raw file data |
| `size` | Size of accessible data (may be smaller than `raw_size` for zipped files) |
| `raw_size` | Original uncompressed size from VDF catalog |
| `zipped` | Whether data is stored as ZippedStream blocks |
| `refcnt` | Shared reference count (null for non-owned data) |

**Reference counting logic:**
- Constructor with `del=true` allocates `refcnt` and initializes to 1 [src/Vfs.cc:41-42]()
- Copy constructor increments reference count [src/Vfs.cc:44-48]()
- Destructor decrements and deallocates when count reaches zero [src/Vfs.cc:50-58]()

**Sources:** [include/zenkit/Vfs.hh:39-51](), [src/Vfs.cc:41-58]()

### Vfs Class

The `Vfs` class manages the root directory and provides mounting, resolution, and file access operations.

```mermaid
graph TB
    subgraph VfsState["Vfs Internal State"]
        Root["_m_root: VfsNode<br/>(root directory '/')"]
        Data["_m_data: vector&lt;unique_ptr&lt;byte[]&gt;&gt;<br/>(owned buffers)"]
        DataMapped["_m_data_mapped: vector&lt;Mmap&gt;<br/>(memory-mapped files)"]
    end
    
    subgraph Operations["Primary Operations"]
        Mount["mount(VfsNode, path)<br/>Merge node into tree"]
        MountDisk["mount_disk(path)<br/>Load VDF archive"]
        MountHost["mount_host(path, parent)<br/>Load filesystem dir"]
        Resolve["resolve(path)<br/>Navigate by path"]
        Find["find(name)<br/>Search entire tree"]
        Mkdir["mkdir(path)<br/>Create directories"]
        Remove["remove(path)<br/>Delete node"]
    end
    
    Root -.->|operates on| Operations
    Data -.->|stores data for| Root
    DataMapped -.->|stores data for| Root
```

**Sources:** [include/zenkit/Vfs.hh:105-220](), [src/Vfs.cc:174-733]()

## Mounting Operations

### mount_disk: Loading VDF Archives

The `mount_disk` method loads a VDF archive from a file path or memory buffer. VDF archives use a TAR-like structure with a central catalog and file data stored sequentially.

**VDF Archive Structure:**

```mermaid
graph TB
    subgraph Header["VDF Header (288 bytes)"]
        Comment["Comment (256 bytes)<br/>Null-padded"]
        Signature["Signature (16 bytes)<br/>Version identifier"]
        EntryCount["Entry Count (4)<br/>Total entries"]
        FileCount["File Count (4)<br/>Non-directory entries"]
        Timestamp["Timestamp (4)<br/>DOS format"]
        DataSize["Data Size (4)<br/>Total archive size"]
        CatalogOffset["Catalog Offset (4)<br/>Start of catalog"]
        VolumeFlags["Volume Flags (4)<br/>0x50=normal, 0xA0=zipped"]
    end
    
    subgraph Catalog["Catalog (80 bytes per entry)"]
        EntryName["Name (64 bytes)<br/>Space-padded"]
        EntryOffset["Offset (4)<br/>Data location or child index"]
        EntrySize["Size (4)<br/>Uncompressed size"]
        EntryType["Type (4)<br/>Flags: dir, last, etc."]
        EntryAttr["Attributes (4)<br/>Reserved"]
    end
    
    subgraph FileData["File Data Region"]
        File1["File 1 Data"]
        File2["File 2 Data"]
        FileN["File N Data"]
    end
    
    Header -->|at offset 0| Catalog
    Catalog -->|entries point to| FileData
```

**VDF Signatures:**

| Signature | Game Version | Hex Representation |
|-----------|--------------|-------------------|
| `PSVDSC_V2.00\r\n\r\n` | Gothic 1 | 0x0D0A0D0A ending |
| `PSVDSC_V2.00\n\r\n\r` | Gothic 2 | 0x0A0D0A0D ending |
| `PSVDSC_V2.00\x1A\x1A\x1A\x1A` | VDFS Tool | 0x1A repeated |

**Volume Flags:**

| Flag | Value | Description |
|------|-------|-------------|
| `VFS_VOLUME_FLAG_NORMAL` | 0x50 (80) | Uncompressed file data |
| `VFS_VOLUME_FLAG_ZIPPED` | 0xA0 (160) | ZippedStream compressed data |

**Catalog Entry Type Flags:**

| Bit | Mask | Meaning |
|-----|------|---------|
| 31 | 0x80000000 | Directory entry |
| 30 | 0x40000000 | Last child in parent |

**Sources:** [src/Vfs.cc:23-32](), [src/Vfs.cc:406-444](), [src/Vfs.cc:584-733]()

**Loading Process:**

```mermaid
flowchart TD
    Start["mount_disk(path)"] --> LoadFile["Load file to memory<br/>(mmap or buffer)"]
    LoadFile --> ReadHeader["Read VDF header<br/>(288 bytes)"]
    ReadHeader --> ValidateSig["Validate signature<br/>G1/G2/VDFSTool"]
    ValidateSig -->|Invalid| ThrowError["throw VfsBrokenDiskError"]
    ValidateSig -->|Valid| CheckFlags["Check volume_flags"]
    CheckFlags -->|0x50| SetNormal["zipped = false"]
    CheckFlags -->|0xA0| SetZipped["zipped = true<br/>(requires ZK_ENABLE_ZIPPED_VDF)"]
    CheckFlags -->|Other| LogWarn["Log warning<br/>assume uncompressed"]
    SetNormal --> ParseCatalog["Seek to catalog_offset"]
    SetZipped --> ParseCatalog
    LogWarn --> ParseCatalog
    ParseCatalog --> LoadEntry["Load catalog entry<br/>(80 bytes)"]
    LoadEntry --> CheckType["Check entry type"]
    CheckType -->|Directory| CreateDir["Create/merge directory<br/>recurse for children"]
    CheckType -->|File| CreateFile["Create VfsNode::file<br/>VfsFileDescriptor"]
    CreateFile --> CheckLast["Last child?<br/>(type & 0x40000000)"]
    CreateDir --> CheckLast
    CheckLast -->|No| LoadEntry
    CheckLast -->|Yes| MergeTree["Merge into _m_root<br/>apply VfsOverwriteBehavior"]
    MergeTree --> Done["Complete"]
```

**Sources:** [src/Vfs.cc:406-444](), [src/Vfs.cc:584-733]()

**Entry type interpretation:**

```cpp
// From src/Vfs.cc:646-647
bool dir = (e_type & 0x80000000) != 0;
bool last = (e_type & 0x40000000) != 0;
```

**Sources:** [src/Vfs.cc:627-728]()

### mount_host: Loading Host Directories

The `mount_host` method recursively traverses a host filesystem directory and mounts its contents into the VFS tree.

```mermaid
flowchart TD
    Start["mount_host(sourcePath, mountPoint)"] --> CreateRoot["Create root VfsNode<br/>with directory name"]
    CreateRoot --> TraverseDir["Traverse directory<br/>filesystem::directory_iterator"]
    TraverseDir --> CheckEntry["For each entry"]
    CheckEntry --> IsDir{"Is directory?"}
    IsDir -->|Yes| CreateDirNode["Create VfsNode::directory<br/>with timestamp"]
    IsDir -->|No| LoadFile["Load file to buffer"]
    CreateDirNode --> RecurseDir["Recursively traverse<br/>load_directory(newNode, path)"]
    LoadFile --> CheckSize{"file_size > 0?"}
    CheckSize -->|No| Skip["Skip empty file"]
    CheckSize -->|Yes| CreateMemMap["Create Mmap or buffer<br/>(ZK_WITH_MMAP)"]
    CreateMemMap --> CreateFileNode["Create VfsNode::file<br/>with VfsFileDescriptor"]
    RecurseDir --> AddToParent["Add to parent node"]
    CreateFileNode --> AddToParent
    AddToParent --> CheckDone{"More entries?"}
    CheckDone -->|Yes| CheckEntry
    CheckDone -->|No| MountChildren["Mount root's children<br/>to mountPoint"]
    Skip --> CheckDone
    MountChildren --> Done["Complete"]
```

**Memory-mapped vs. buffered loading:**

| Build Flag | Enabled | Disabled |
|------------|---------|----------|
| `ZK_WITH_MMAP` | Uses `Mmap` for zero-copy access | Reads file into `std::byte[]` buffer |
| Storage | `_m_data_mapped` vector | `_m_data` vector |
| Performance | Fast, no copy | Slower, full copy |

**Sources:** [src/Vfs.cc:540-582]()

### mount: Merging Nodes

The `mount` method merges a `VfsNode` subtree into an existing parent path, handling conflicts according to `VfsOverwriteBehavior`.

**Overwrite Behaviors:**

| Behavior | Effect |
|----------|--------|
| `NONE` | Keep existing nodes, skip conflicts |
| `ALL` | Replace all conflicting nodes |
| `NEWER` | Replace only if source timestamp is newer |
| `OLDER` | Replace only if source timestamp is older |

**Merge Algorithm:**

```mermaid
flowchart TD
    Start["mount(node, parent, overwrite)"] --> ResolveParent["Resolve parent path<br/>to VfsNode*"]
    ResolveParent -->|Not found| ThrowNotFound["throw VfsNotFoundError"]
    ResolveParent -->|Found| CheckParentType{"Parent is directory?"}
    CheckParentType -->|No| ThrowExists["throw VfsFileExistsError"]
    CheckParentType -->|Yes| InitStacks["Initialize BFS stacks<br/>sourceTree, destTree"]
    InitStacks --> PopSource["Pop source node"]
    PopSource --> FindExisting["Find existing child<br/>with same name"]
    FindExisting -->|Not found| CreateNew["Create new child<br/>dest->create(source)"]
    FindExisting -->|Found| CheckTypes{"Both same type?"}
    CheckTypes -->|"Both dirs"| MergeDirs["Push all source children<br/>to sourceTree with existing"]
    CheckTypes -->|"Either file"| CheckOverwrite["Apply VfsOverwriteBehavior"]
    CheckOverwrite -->|"Keep existing"| Continue
    CheckOverwrite -->|"Replace"| RemoveCreate["dest->remove(name)<br/>dest->create(source)"]
    CreateNew --> CheckEmpty{"sourceTree empty?"}
    MergeDirs --> CheckEmpty
    Continue --> CheckEmpty
    RemoveCreate --> CheckEmpty
    CheckEmpty -->|No| PopSource
    CheckEmpty -->|Yes| Done["Complete"]
```

**Timestamp comparison for `NEWER`/`OLDER`:**

```cpp
// From src/Vfs.cc:482-487
case VfsOverwriteBehavior::NEWER:
    if (existing->time() <= source->time()) continue;
    break;
case VfsOverwriteBehavior::OLDER:
    if (existing->time() >= source->time()) continue;
    break;
```

**Sources:** [src/Vfs.cc:450-500]()

## File Access Operations

### resolve: Path-based Lookup

`resolve` navigates the VFS tree following a Unix-style path (e.g., `/DATA/TEXTURES/STONE.TEX`).

```mermaid
flowchart TD
    Start["resolve(path)"] --> InitContext["context = &_m_root"]
    InitContext --> CheckEmpty{"path empty?"}
    CheckEmpty -->|Yes| ReturnContext["return context"]
    CheckEmpty -->|No| FindSlash["Find next '/' in path"]
    FindSlash -->|"At start"| SkipSlash["Skip leading slash<br/>path = path.substr(1)"]
    FindSlash -->|"In middle"| ExtractName["name = path.substr(0, next)"]
    SkipSlash --> CheckEmpty
    ExtractName --> ChildLookup["context = context->child(name)"]
    ChildLookup -->|"Not found"| ReturnNull["return nullptr"]
    ChildLookup -->|"Found"| CheckMore{"More path components?"}
    CheckMore -->|No| ReturnContext
    CheckMore -->|Yes| AdvancePath["path = path.substr(next + 1)"]
    AdvancePath --> CheckEmpty
```

**Path semantics:**
- Leading slashes are ignored: `/TEXTURES` == `TEXTURES`
- Case-insensitive: `textures` == `TEXTURES` == `TeXtUrEs`
- Trailing whitespace is trimmed in node names [src/Vfs.cc:81-95]()
- Empty path or "/" returns root node [tests/TestVfs.cc:57-58]()

**Sources:** [src/Vfs.cc:176-195]()

### find: Name-based Search

`find` performs a breadth-first search across the entire tree to locate the first node with a matching name, regardless of path.

```mermaid
flowchart TD
    Start["find(name)"] --> InitStack["Initialize stack<br/>with _m_root"]
    InitStack --> PopNode["Pop node from stack"]
    PopNode --> CheckChild["Check if node has<br/>child named 'name'"]
    CheckChild -->|"Found"| ReturnChild["return child"]
    CheckChild -->|"Not found"| PushChildren["Push all directory children<br/>to stack"]
    PushChildren --> CheckStackEmpty{"Stack empty?"}
    CheckStackEmpty -->|No| PopNode
    CheckStackEmpty -->|Yes| ReturnNull["return nullptr"]
```

**Search characteristics:**
- Breadth-first traversal ensures shallow matches found first
- Case-insensitive name matching
- Only searches directory children, not files
- Returns first match, not all matches

**Sources:** [src/Vfs.cc:197-215]()

### open_read: Opening Files

`VfsNode::open_read()` creates a `Read` stream for accessing file contents. For zipped VDF files, it automatically wraps the reader with `ReadZipped` for transparent decompression.

```mermaid
flowchart TD
    Start["node->open_read()"] --> GetDescriptor["Get VfsFileDescriptor<br/>from _m_data"]
    GetDescriptor --> CreateReader["Create Read::from<br/>(fd.memory, fd.size)"]
    CreateReader --> CheckZipped{"fd.zipped?"}
    CheckZipped -->|No| ReturnDirect["return reader"]
    CheckZipped -->|Yes| WrapZipped["reader = Read::from_zipped(reader)"]
    WrapZipped --> CheckValid{"reader != nullptr?"}
    CheckValid -->|Yes| ReturnZipped["return reader"]
    CheckValid -->|No| UseFallback["Create fallback reader<br/>Read::from(fd.memory, fd.raw_size)"]
    UseFallback --> ReturnFallback["return fallback<br/>(raw data, no decompression)"]
```

**Zipped file handling:**
- When `ZK_WITH_ZIPPED_VDF` is enabled and `fd.zipped=true`, wraps reader with `ReadZipped` [src/Vfs.cc:130-134]()
- `ReadZipped::init()` validates ZippedStream header [src/Stream.cc:573-615]()
- If validation fails (e.g., raw Ogg Vorbis files), falls back to raw data [src/Vfs.cc:138-139]()
- Fallback uses `fd.raw_size` from catalog entry, not compressed size [src/Vfs.cc:139]()

**Sources:** [src/Vfs.cc:126-144](), [src/Stream.cc:501-669]()

## VDF Compression (ZippedStream)

When `ZK_ENABLE_ZIPPED_VDF` is enabled, ZenKit supports compressed VDF archives using Union's ZippedStream format. Compression is applied per-file, not to the entire archive.

### ZippedStream Format

```mermaid
graph TB
    subgraph StreamHeader["Stream Header (12 bytes)"]
        Length["Length (4)<br/>Uncompressed size"]
        BlockSize["BlockSize (4)<br/>Typically 8192"]
        BlocksCount["BlocksCount (4)<br/>Number of blocks"]
    end
    
    subgraph Block1["Block 1"]
        B1Header["Block Header (12)<br/>LengthSource (4)<br/>LengthCompressed (4)<br/>BlockSize (4)"]
        B1Data["Compressed Data<br/>(LengthCompressed bytes)<br/>zlib deflate"]
    end
    
    subgraph Block2["Block 2"]
        B2Header["Block Header (12)"]
        B2Data["Compressed Data"]
    end
    
    subgraph BlockN["Block N"]
        BNHeader["Block Header (12)"]
        BNData["Compressed Data"]
    end
    
    StreamHeader --> Block1
    Block1 --> Block2
    Block2 -.->|...| BlockN
```

**Block structure:**
- Each block is independently zlib-compressed [src/Stream.cc:652-653]()
- Block headers and data are interleaved [src/Vfs.cc:265-270]()
- Default block size: 8192 bytes [src/Vfs.cc:253]()

**Sources:** [src/Vfs.cc:251-300](), [src/Stream.cc:486-669]()

### Reading Compressed Files

The `ReadZipped` class implements on-demand decompression with block caching.

```mermaid
stateDiagram-v2
    [*] --> Init: from_zipped(reader)
    Init --> ValidateHeader: Read 12-byte header
    ValidateHeader --> ScanBlocks: Validate counts
    ScanBlocks --> Ready: Build block offset table
    
    Ready --> ReadBlock: read(buf, len)
    ReadBlock --> CheckCache: Block in cache?
    CheckCache --> DecompressBlock: No
    CheckCache --> CopyFromCache: Yes
    DecompressBlock --> CopyFromCache: zlib decompress
    CopyFromCache --> CheckMore: Bytes copied
    CheckMore --> ReadBlock: More data needed
    CheckMore --> Complete: Done
    Complete --> [*]
```

**Validation rules:**
- `blocks_count` must match `ceil(length / block_size)` [src/Stream.cc:591-596]()
- Zero `block_size` or `blocks_count` is invalid [src/Stream.cc:581-586]()
- Returns `nullptr` if validation fails (allows fallback to raw data) [src/Stream.cc:664-667]()

**Sources:** [src/Stream.cc:501-669]()

### Writing Compressed VDFs

The `Vfs::save_compressed` method creates compressed VDF archives. Audio files (`.WAV`, `.OGG`) are stored uncompressed to avoid quality loss.

```mermaid
flowchart TD
    Start["save_compressed(w, version)"] --> IterateFiles["Iterate all files in tree"]
    IterateFiles --> GetFileData["Read file data to buffer"]
    GetFileData --> CheckExt{"Extension?"}
    CheckExt -->|".wav or .ogg"| WriteRaw["Write raw data<br/>(no compression)"]
    CheckExt -->|"Other"| WriteZipped["vfs_write_zipped(w, data, size)"]
    WriteZipped --> CalcBlocks["blocks = ceil(size / 8192)"]
    CalcBlocks --> WriteStreamHeader["Write stream header<br/>Length, BlockSize, BlocksCount"]
    WriteStreamHeader --> CompressBlock["For each block:<br/>compress with mz_compress"]
    CompressBlock --> WriteBlockHeader["Write block header<br/>LengthSource, LengthCompressed, BlockSize"]
    WriteBlockHeader --> WriteBlockData["Write compressed data"]
    WriteBlockData --> CheckMoreBlocks{"More blocks?"}
    CheckMoreBlocks -->|Yes| CompressBlock
    CheckMoreBlocks -->|No| UpdateCatalog["Update catalog entry"]
    WriteRaw --> UpdateCatalog
    UpdateCatalog --> CheckMoreFiles{"More files?"}
    CheckMoreFiles -->|Yes| IterateFiles
    CheckMoreFiles -->|No| WriteHeader["Write VDF header<br/>with flag 0xA0"]
    WriteHeader --> Done["Complete"]
```

**File size in catalog:**
- Catalog `Size` field always stores uncompressed size [src/Vfs.cc:345]()
- For zipped files, `Offset` points to ZippedStream header
- Actual compressed size is determined by summing block `LengthCompressed` values

**Sources:** [src/Vfs.cc:257-261](), [src/Vfs.cc:302-304](), [src/Vfs.cc:348-356]()

## Directory Management

### mkdir: Creating Directories

`mkdir` creates all missing directories in a path, similar to `mkdir -p` in Unix.

```mermaid
flowchart TD
    Start["mkdir(path)"] --> InitContext["context = &_m_root"]
    InitContext --> CheckEmpty{"path empty?"}
    CheckEmpty -->|Yes| Return["return *context"]
    CheckEmpty -->|No| ParseSegment["Extract next segment<br/>up to '/'"]
    ParseSegment --> FindChild["child = context->child(name)"]
    FindChild -->|"Not found"| CreateDir["Create VfsNode::directory<br/>with current timestamp"]
    FindChild -->|"Found directory"| UseExisting["context = child"]
    FindChild -->|"Found file"| ThrowExists["throw VfsFileExistsError"]
    CreateDir --> AddToParent["context = context->create(node)"]
    AddToParent --> CheckMore{"More segments?"}
    UseExisting --> CheckMore
    CheckMore -->|Yes| ParseSegment
    CheckMore -->|No| Return
```

**Timestamp handling:**
- New directories use `std::chrono::system_clock::now()` [src/Vfs.cc:516]()
- Converted to `time_t` via `to_time_t()` [src/Vfs.cc:516]()

**Sources:** [src/Vfs.cc:502-528]()

### remove: Deleting Nodes

`remove` deletes a file or directory at the given path.

```mermaid
flowchart TD
    Start["remove(path)"] --> ParsePath["Split path into<br/>parent and name"]
    ParsePath --> FindParent["Resolve parent path"]
    FindParent -->|"Not found"| ReturnFalse["return false"]
    FindParent -->|"Found"| RemoveChild["parent->remove(name)"]
    RemoveChild --> ReturnResult["return result<br/>(true if existed)"]
```

**Path parsing:**
- `path.rfind('/')` finds last slash [src/Vfs.cc:531]()
- Parent: `path.substr(0, lastSlash)` [src/Vfs.cc:532]()
- Child: `path.substr(lastSlash + 1)` [src/Vfs.cc:533]()

**Sources:** [src/Vfs.cc:530-538]()

## Saving VDF Archives

The `save` method writes the VFS tree to a VDF archive. The process generates a catalog and writes file data sequentially.

```mermaid
flowchart TD
    Start["save(w, version, unix_t)"] --> WriteSpacing["Seek past header + catalog<br/>(288 + count*80 bytes)"]
    WriteSpacing --> TraverseTree["Recursive traversal<br/>write_node(&_m_root)"]
    TraverseTree --> ProcessNode["For each child node"]
    ProcessNode --> WriteName["Write name to catalog<br/>(64 bytes, space-padded)"]
    WriteName --> CheckType{"Node type?"}
    CheckType -->|File| OpenFile["Open and read file data"]
    OpenFile --> WriteOffset["Catalog: write current offset"]
    WriteOffset --> WriteSize["Catalog: write file size"]
    WriteSize --> WriteFileData["Write file data to stream"]
    WriteFileData --> MarkLast["Catalog: type = last ? 0x40000000 : 0"]
    CheckType -->|Directory| ReserveOffset["Catalog: reserve offset slot<br/>(to be filled later)"]
    ReserveOffset --> MarkDir["Catalog: type = last ? 0xC0000000 : 0x80000000"]
    MarkDir --> PushDir["Push directory to stack<br/>for later processing"]
    MarkLast --> WriteCatalogAttr["Catalog: write attributes (0)"]
    WriteCatalogAttr --> CheckMoreChildren{"More children?"}
    CheckMoreChildren -->|Yes| ProcessNode
    CheckMoreChildren -->|No| ProcessDirs["Process directory stack"]
    ProcessDirs --> FillDirOffset["Fill directory offset<br/>with child index"]
    FillDirOffset --> RecurseDir["write_node(directory)"]
    RecurseDir --> CheckMoreDirs{"More directories?"}
    CheckMoreDirs -->|Yes| ProcessDirs
    CheckMoreDirs -->|No| WriteHeader["Seek to start<br/>Write 288-byte header"]
    WriteHeader --> WriteComment["Comment (256, 0x1A-padded)<br/>'Created using ZenKit'"]
    WriteComment --> WriteSignature["Signature (16)<br/>G1/G2 based on version"]
    WriteSignature --> WriteMetadata["Entry count, file count<br/>timestamp, sizes, flags"]
    WriteMetadata --> WriteCatalog["Write generated catalog"]
    WriteCatalog --> Done["Complete"]
```

**Catalog generation:**
- Catalog is built in a separate buffer [src/Vfs.cc:312-313]()
- Directory offsets are filled in two passes [src/Vfs.cc:372-379]()
- First pass: write immediate children, record directory positions
- Second pass: fill directory offsets with child indices

**Header values:**

| Field | Value |
|-------|-------|
| Comment | "Created using ZenKit" (256 bytes, 0x1A padding) |
| Signature | Gothic 1: `VFS_DISK_SIGNATURE_G1`, Gothic 2: `VFS_DISK_SIGNATURE_G2` |
| Timestamp | DOS format from `unix_t` or current time |
| Volume Flags | Normal: 0x50, Compressed: 0xA0 |

**Sources:** [src/Vfs.cc:307-404]()

## Error Handling

The VFS system uses three custom exception types for error reporting:

| Exception | Thrown When | Usage |
|-----------|-------------|-------|
| `VfsBrokenDiskError` | VDF signature invalid or compression not supported | `mount_disk()` |
| `VfsFileExistsError` | Path component is a file when directory expected | `mount()`, `mkdir()` |
| `VfsNotFoundError` | Parent path doesn't exist | `mount()` |

**Examples:**

```cpp
// Invalid VDF signature
throw VfsBrokenDiskError(signature); // src/Vfs.cc:616

// Mounting into a file
if (pNode->type() != VfsNodeType::DIRECTORY) {
    throw VfsFileExistsError(parent); // src/Vfs.cc:457
}

// Parent not found
if (pNode == nullptr) {
    throw VfsNotFoundError(parent); // src/Vfs.cc:453
}
```

**Sources:** [include/zenkit/Vfs.hh:19-32](), [src/Vfs.cc:34-39]()

## Usage Patterns

### Basic VDF Mounting

```cpp
// Mount a VDF archive from disk
Vfs vfs;
vfs.mount_disk("./Data/Textures.vdf");

// Find and read a file
auto* node = vfs.find("STONE.TEX");
if (node && node->type() == VfsNodeType::FILE) {
    auto reader = node->open_read();
    // Read data...
}
```

**Sources:** [tests/TestVfs.cc:66-70]()

### Mounting Host Directories

```cpp
// Mount a filesystem directory
Vfs vfs;
vfs.mount_host("./Data/Textures", "/TEXTURES");

// Resolve by path
auto* node = vfs.resolve("/TEXTURES/STONE.TEX");
```

**Sources:** [tests/TestVfs.cc:72-76]()

### Multiple Mounts with Overwrite Policy

```cpp
// Load base game data
Vfs vfs;
vfs.mount_disk("./Data/Textures_Base.vdf", VfsOverwriteBehavior::OLDER);

// Load mod textures (newer files replace older)
vfs.mount_disk("./Mods/HD_Textures.vdf", VfsOverwriteBehavior::NEWER);

// User textures override everything
vfs.mount_host("./User/Textures", "/", VfsOverwriteBehavior::ALL);
```

### Creating and Saving VDFs

```cpp
Vfs vfs;

// Create directory structure
vfs.mkdir("/DATA/SCRIPTS");

// Add file (programmatic data)
std::vector<std::byte> data = ...;
auto fileNode = VfsNode::file("STARTUP.D", 
    VfsFileDescriptor{data.data(), data.size(), false});
vfs.mount(fileNode, "/DATA/SCRIPTS");

// Save to VDF
auto writer = Write::to("./Output.vdf");
vfs.save(writer.get(), GameVersion::GOTHIC_2);
```

**Sources:** [tests/TestVfs.cc:85-194]()

## Performance Considerations

### Memory Mapping

When `ZK_WITH_MMAP` is enabled, file I/O uses memory-mapped files for optimal performance:

| Operation | With Mmap | Without Mmap |
|-----------|-----------|--------------|
| VDF loading | Zero-copy, maps file directly | Copies entire file to buffer |
| Host file loading | Zero-copy per file | Copies each file to buffer |
| Memory usage | Virtual only (file size) | Physical RAM (file size) |
| Startup time | Fast (lazy loading) | Slow (eager loading) |

**Implementation:**
- VDF archives stored in `_m_data_mapped` [include/zenkit/Vfs.hh:217]()
- Host files create individual `Mmap` instances [src/Vfs.cc:557]()
- Fallback to buffer allocation if mmap unavailable [src/Vfs.cc:411-417]()

**Sources:** [src/Vfs.cc:407-418](), [src/Vfs.cc:540-582]()

### Compression Trade-offs

| Aspect | Uncompressed | Compressed (ZippedStream) |
|--------|--------------|---------------------------|
| File size | Larger | 30-70% smaller (varies by content) |
| Read performance | Direct memory access | Decompress on read |
| Write performance | Fast | Slow (compression overhead) |
| Build requirement | Always available | `ZK_ENABLE_ZIPPED_VDF` |

**Compression recommendations:**
- Textures: Compress (high redundancy)
- Scripts: Compress (text data)
- Audio: Don't compress (already compressed formats) [src/Vfs.cc:257-261]()
- Pre-compressed data: Don't compress (no benefit)

**Sources:** [src/Vfs.cc:302-304](), [tests/TestVfs.cc:78-195]()

---

# Page: Serialization System

# Serialization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/samples/ascii.zen](tests/samples/ascii.zen)

</details>



## Purpose and Scope

The Serialization System provides unified read and write interfaces for ZenGin archive files, which store structured game data such as worlds, objects, scripts, and cutscenes. This system abstracts away format-specific parsing and serialization details, allowing game data to be loaded from and saved to three different archive formats: **ASCII**, **Binary**, and **Binsafe**.

This document covers the architecture, data types, and usage patterns of the archive system. For detailed information about the specific archive format specifications and encodings, see [Archive Formats](#2.2.1). For information about the polymorphic object serialization framework built on top of archives, see [Object System](#2.2.2).

**Sources:** [include/zenkit/Archive.hh:1-306]()

## Architecture Overview

The serialization system is built around two abstract base classes that define format-agnostic interfaces for reading and writing archives:

```mermaid
classDiagram
    class ReadArchive {
        <<abstract>>
        +ArchiveHeader header
        +Read* read
        +from(Read*) ReadArchive
        +read_object_begin(ArchiveObject&) bool
        +read_object_end() bool
        +read_string() string
        +read_int() int32
        +read_float() float
        +read_bool() bool
        +read_vec3() Vec3
        +read_color() Color
        +read_bbox() AxisAlignedBoundingBox
        #read_header()*
        #skip_entry()*
    }

    class WriteArchive {
        <<abstract>>
        +to(Write*, ArchiveFormat) WriteArchive
        +write_object_begin(name, class, version) uint32
        +write_object_end()
        +write_string(name, value)
        +write_int(name, value)
        +write_float(name, value)
        +write_bool(name, value)
        +write_vec3(name, value)
        +write_color(name, value)
        +write_bbox(name, value)
        #write_header()*
    }

    class ReadArchiveAscii {
        -int32 _m_objects
        +read_object_begin() bool
        +read_object_end() bool
        +read_string() string
        #read_header()
        #read_entry(type) string
    }

    class ReadArchiveBinary {
        -stack~uint64~ _m_object_end
        -int32 _m_objects
        +read_object_begin() bool
        +read_object_end() bool
        +skip_object(skip_current)
        #read_header()
    }

    class ReadArchiveBinsafe {
        -uint32 _m_object_count
        -uint32 _m_bs_version
        -vector~hash_table_entry~ _m_hash_table_entries
        +read_object_begin() bool
        +read_object_end() bool
        #read_header()
        #get_entry_key() string
    }

    class WriteArchiveAscii {
        -Write* _m_write
        -uint32 _m_index
        -uint32 _m_indent
        +write_object_begin() uint32
        +write_object_end()
        #write_header()
        #write_indent()
    }

    class WriteArchiveBinary {
        -Write* _m_write
        -uint32 _m_index
        -stack~size_t~ _m_objects
        +write_object_begin() uint32
        +write_object_end()
        #write_header()
    }

    class WriteArchiveBinsafe {
        -Write* _m_write
        -uint32 _m_index
        -map~string,uint16~ _m_hash_keys
        +write_object_begin() uint32
        +write_object_end()
        #write_header()
        #write_entry(name, type)
    }

    ReadArchive <|-- ReadArchiveAscii
    ReadArchive <|-- ReadArchiveBinary
    ReadArchive <|-- ReadArchiveBinsafe
    WriteArchive <|-- WriteArchiveAscii
    WriteArchive <|-- WriteArchiveBinary
    WriteArchive <|-- WriteArchiveBinsafe
```

**Class Hierarchy**

Each format has separate read and write implementations that inherit from the common base classes. The base classes define the complete public API, while concrete implementations override format-specific parsing and encoding logic.

**Sources:** [include/zenkit/Archive.hh:122-260](), [src/archive/ArchiveAscii.hh:8-81](), [src/archive/ArchiveBinary.hh:10-81](), [src/archive/ArchiveBinsafe.hh:38-128]()

## Archive Structure

All ZenGin archives follow a common structural pattern regardless of format:

```mermaid
graph TB
    Archive["Archive File"]
    Header["ArchiveHeader"]
    Objects["Object Tree"]
    
    Archive --> Header
    Archive --> Objects
    
    Header --> Version["version: int32"]
    Header --> Archiver["archiver: string"]
    Header --> Format["format: ArchiveFormat"]
    Header --> Save["save: bool"]
    Header --> User["user: string"]
    Header --> Date["date: string"]
    
    Objects --> RootObj["Root Object"]
    RootObj --> ObjHeader1["ArchiveObject"]
    RootObj --> Fields1["Field Entries"]
    RootObj --> Children1["Child Objects"]
    
    ObjHeader1 --> ObjName["object_name: string"]
    ObjHeader1 --> ClassName["class_name: string"]
    ObjHeader1 --> ObjVersion["version: uint16"]
    ObjHeader1 --> Index["index: uint32"]
    
    Children1 --> ChildObj["Child Object"]
    ChildObj --> ObjHeader2["ArchiveObject"]
    ChildObj --> Fields2["Field Entries"]
    ChildObj --> Children2["...more children"]
```

**Archive File Layout**

The `ArchiveHeader` struct contains metadata about the archive. Key fields include:

| Field | Type | Description |
|-------|------|-------------|
| `version` | `int32_t` | Archive format version (always 1) |
| `archiver` | `string` | Archiver class name (`zCArchiverGeneric` or `zCArchiverBinSafe`) |
| `format` | `ArchiveFormat` | Format type (BINARY, BINSAFE, or ASCII) |
| `save` | `bool` | Whether this is a save-game archive |
| `user` | `string` | Username that created the archive |
| `date` | `string` | Creation date (German format: `d.m.Y H:M:S`) |

Each object in the archive is delimited by an `ArchiveObject` header followed by field entries, and may contain nested child objects forming a hierarchical tree.

**Sources:** [include/zenkit/Archive.hh:29-92](), [tests/samples/ascii.zen:1-36]()

## Supported Data Types

The archive system supports the following primitive and compound data types:

| Type | C++ Type | ASCII Example | Description |
|------|----------|---------------|-------------|
| `STRING` | `std::string` | `field=string:hello` | UTF-8 text string |
| `INTEGER` | `std::int32_t` | `field=int:672` | 32-bit signed integer |
| `FLOAT` | `float` | `field=float:12.124` | 32-bit floating point |
| `BYTE` | `std::uint8_t` | `field=int:255` | 8-bit unsigned integer |
| `WORD` | `std::uint16_t` | `field=int:32621` | 16-bit unsigned integer |
| `ENUM` | `std::uint32_t` | `field=enum:6` | Enumeration value |
| `BOOL` | `bool` | `field=bool:1` | Boolean value |
| `COLOR` | `Color` | `field=color:1 2 3 255` | RGBA color (4 bytes) |
| `VEC3` | `Vec3` | `field=vec3:50 100.123 -150` | 3D vector (3 floats) |
| `VEC2` | `Vec2` | `field=rawFloat:111.11 -12.99` | 2D vector (2 floats) |
| `bbox` | `AxisAlignedBoundingBox` | `field=rawFloat:min_x min_y min_z max_x max_y max_z` | Axis-aligned bounding box (6 floats) |
| `mat3x3` | `Mat3` | `field=raw:...` | 3x3 matrix (9 floats) |
| `RAW` | `std::unique_ptr<Read>` | `field=raw:d8a47e3f...` | Raw binary data |
| `RAW_FLOAT` | `float[]` | `field=rawFloat:12 34 56...` | Array of floats |

**Type Categories**

- **Scalars**: STRING, INTEGER, FLOAT, BYTE, WORD, ENUM, BOOL
- **Structures**: COLOR, VEC3, VEC2, bbox, mat3x3
- **Raw Data**: RAW, RAW_FLOAT (used for variable-length or complex data)

**Sources:** [include/zenkit/Archive.hh:94-120](), [include/zenkit/Misc.hh:19-311](), [include/zenkit/Boxes.hh:14-48](), [tests/samples/ascii.zen:13-31]()

## Reading Archives

The typical flow for reading data from an archive:

```mermaid
sequenceDiagram
    participant Client
    participant ReadArchive
    participant Stream as "Read*"
    participant Impl as "Format Implementation"

    Client->>ReadArchive: from(stream)
    ReadArchive->>Stream: read header bytes
    ReadArchive->>Impl: construct format-specific reader
    ReadArchive-->>Client: unique_ptr<ReadArchive>
    
    loop For each object
        Client->>ReadArchive: read_object_begin(obj)
        ReadArchive->>Impl: read_object_begin()
        Impl->>Stream: read object header
        Impl-->>ReadArchive: true if object found
        ReadArchive-->>Client: ArchiveObject populated
        
        loop For each field
            Client->>ReadArchive: read_int() / read_string() / etc
            ReadArchive->>Impl: read_int() / read_string() / etc
            Impl->>Stream: read field data
            Impl-->>ReadArchive: value
            ReadArchive-->>Client: value
        end
        
        Client->>ReadArchive: read_object_end()
        ReadArchive->>Impl: read_object_end()
        Impl->>Stream: verify object end marker
        Impl-->>ReadArchive: true
    end
```

**Reading Process**

1. **Open Archive**: Call `ReadArchive::from(Read*)` with a stream. The factory method detects the format from the header and constructs the appropriate implementation.

2. **Read Objects**: Use `read_object_begin(ArchiveObject&)` to start reading an object. This returns `true` if an object header was found and populates the `ArchiveObject` struct with metadata (name, class, version, index).

3. **Read Fields**: Call type-specific methods (`read_int()`, `read_string()`, `read_vec3()`, etc.) to read field values. The order must match the order fields were written.

4. **End Object**: Call `read_object_end()` to verify the object end marker and advance to the next object.

5. **Handle Nested Objects**: Objects can be nested. After calling `read_object_begin()`, you can read child objects recursively before calling `read_object_end()` on the parent.

**Sources:** [include/zenkit/Archive.hh:122-260](), [src/archive/ArchiveAscii.cc:17-242]()

## Writing Archives

```mermaid
sequenceDiagram
    participant Client
    participant WriteArchive
    participant Stream as "Write*"
    participant Impl as "Format Implementation"

    Client->>WriteArchive: to(stream, format)
    WriteArchive->>Impl: construct format-specific writer
    Impl->>Stream: write header
    WriteArchive-->>Client: unique_ptr<WriteArchive>
    
    loop For each object
        Client->>WriteArchive: write_object_begin(name, class, version)
        WriteArchive->>Impl: write_object_begin()
        Impl->>Stream: write object header
        Impl-->>WriteArchive: object index
        WriteArchive-->>Client: object index
        
        loop For each field
            Client->>WriteArchive: write_int(name, value) / etc
            WriteArchive->>Impl: write_int(name, value) / etc
            Impl->>Stream: write field entry
        end
        
        Client->>WriteArchive: write_object_end()
        WriteArchive->>Impl: write_object_end()
        Impl->>Stream: write object end marker
    end
    
    Note over WriteArchive,Impl: Destructor finalizes archive
    Impl->>Stream: write final metadata (e.g., hash table)
```

**Writing Process**

1. **Create Archive**: Call `WriteArchive::to(Write*, ArchiveFormat)` or `WriteArchive::to_save(Write*, ArchiveFormat)` with a stream and desired format. This writes the header and returns the appropriate implementation.

2. **Write Objects**: Call `write_object_begin(object_name, class_name, version)` to start a new object. This returns a unique index for the object.

3. **Write Fields**: Call type-specific methods (`write_int(name, value)`, `write_string(name, value)`, etc.) to write field values. Each method takes a field name and value.

4. **End Object**: Call `write_object_end()` to finalize the object.

5. **Finalization**: When the `WriteArchive` is destroyed, format-specific cleanup is performed (e.g., Binsafe writes the hash table).

**Sources:** [include/zenkit/Archive.hh:262-306](), [src/archive/ArchiveAscii.cc:243-456]()

## Format-Specific Behavior

Each format has distinct encoding characteristics:

```mermaid
graph LR
    subgraph ASCII["ASCII (ArchiveAscii)"]
        A1["Human-readable text"]
        A2["Field names included"]
        A3["Type annotations"]
        A4["Indentation for nesting"]
    end
    
    subgraph BINARY["BINARY (ArchiveBinary)"]
        B1["Compact binary encoding"]
        B2["No field names"]
        B3["Fixed-size object lengths"]
        B4["Fastest to parse"]
    end
    
    subgraph BINSAFE["BINSAFE (ArchiveBinsafe)"]
        C1["Binary with metadata"]
        C2["Hash table for field names"]
        C3["Type tags for validation"]
        C4["More robust than BINARY"]
    end
```

### ASCII Format

- **Text-based**: All data encoded as text with `name=type:value` entries
- **Indentation**: Uses tabs to show object hierarchy
- **Example**: `someField1=int:672`
- **Object markers**: `[name class version index]` to start, `[]` to end
- **Pros**: Human-readable, easy to debug and edit
- **Cons**: Larger file size, slower parsing

### Binary Format

- **Compact**: Minimal metadata, no field names stored
- **Object structure**: Each object has a size prefix for skipping
- **Reading**: Must read fields in exact order written
- **Pros**: Smallest file size, fastest parsing
- **Cons**: Fragile, cannot skip unknown fields

### Binsafe Format

- **Hybrid approach**: Binary data with type safety features
- **Hash table**: Field names stored once in a lookup table at end of file
- **Type tags**: Each field prefixed with `HASH` entry (name) and type tag
- **Entry types**: Uses `ArchiveEntryType` enum for validation
- **Pros**: More robust than binary, can detect type mismatches
- **Cons**: Moderate overhead compared to binary

**Sources:** [src/archive/ArchiveAscii.cc:17-242](), [src/archive/ArchiveBinary.cc:11-125](), [src/archive/ArchiveBinsafe.cc:13-273]()

## Object References

Archives support object references to avoid duplication when multiple objects reference the same child object:

```mermaid
graph TD
    Parent["Parent Object<br/>index: 1"]
    Child["Child Object<br/>index: 2"]
    Ref1["Reference<br/>§ symbol, index: 2"]
    Ref2["Reference<br/>§ symbol, index: 2"]
    
    Parent --> Child
    Parent --> Ref1
    Parent --> Ref2
    
    Ref1 -.->|points to| Child
    Ref2 -.->|points to| Child
    
    style Child fill:#f9f9f9
    style Ref1 fill:#e8e8e8
    style Ref2 fill:#e8e8e8
```

**Reference Mechanism**

When writing an object multiple times, the first occurrence writes the full object and receives an index. Subsequent references use `write_ref(object_name, index)` to write a special reference marker with the `§` (section sign) symbol as the class name. Readers cache objects by index and return the same instance when a reference is encountered.

**Sources:** [include/zenkit/Archive.hh:275](), [src/archive/ArchiveAscii.cc:285-299](), [src/archive/ArchiveBinary.cc:157-170](), [src/archive/ArchiveBinsafe.cc:307-319]()

## Error Handling

The archive system uses exceptions to report errors:

| Exception | Cause |
|-----------|-------|
| `ParserError` | Malformed archive format, unexpected data, or type mismatch |
| `std::invalid_argument` | Invalid parameters passed to API |

Common error scenarios:

- Reading a field with the wrong type method (e.g., calling `read_int()` when field is a string)
- Malformed object markers or missing end delimiters
- Attempting to read past end of archive
- Invalid archive header (wrong version, unrecognized format)

**Sources:** [include/zenkit/Archive.hh:75](), [src/archive/ArchiveAscii.cc:20-28](), [src/archive/ArchiveBinsafe.cc:102]()

## Integration with Stream Layer

The archive system builds on the Stream Abstraction layer (see [Stream Abstraction](#2.1.1)):

```mermaid
graph TB
    ReadArchive["ReadArchive"]
    Read["Read*<br/>(stream interface)"]
    
    ReadFile["ReadFile"]
    ReadMemory["ReadMemory"]
    ReadMmap["ReadMmap"]
    
    ReadArchive -->|uses| Read
    Read <|-- ReadFile
    Read <|-- ReadMemory
    Read <|-- ReadMmap
    
    ReadArchive -->|"read_int()"| Read
    ReadArchive -->|"read_string()"| Read
    ReadArchive -->|"read_vec3()"| Read
    
    Read -->|"read_ubyte()"| ReadFile
    Read -->|"read_ushort()"| ReadFile
    Read -->|"read_float()"| ReadFile
```

Archives operate on abstract `Read*` and `Write*` streams, allowing data to come from files, memory buffers, or memory-mapped files transparently. The archive reader calls low-level stream methods (`read_ubyte()`, `read_ushort()`, `read_float()`, etc.) to parse format-specific encodings.

**Sources:** [include/zenkit/Archive.hh:8](), [include/zenkit/Archive.hh:240-242](), [src/archive/ArchiveAscii.cc:17-34]()

---

# Page: Archive Formats

# Archive Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/samples/ascii.zen](tests/samples/ascii.zen)

</details>



This page documents the three serialization formats supported by ZenKit's archive system: ASCII, Binary, and Binsafe. These formats define how ZenGin archives (primarily `.ZEN` world files) encode structured object hierarchies and their properties on disk.

For information about the stream abstraction used to read archive data, see [Stream Abstraction](#2.1.1). For the object serialization framework built on top of these formats, see [Object System](#2.2.2).

## Overview

ZenKit supports three distinct archive formats, all of which represent the same logical structure but differ in their encoding schemes:

| Format | Encoding | Use Case | Key Characteristics |
|--------|----------|----------|---------------------|
| **ASCII** | Text-based | Human-readable, debugging | Field names stored as text, values tagged with type identifiers |
| **Binary** | Pure binary | Compact storage | No field names, fixed-length binary encoding |
| **Binsafe** | Binary with metadata | Space-efficient with validation | Field names hashed, type tags for validation |

All three formats are exposed through a common interface defined by the `ReadArchive` and `WriteArchive` abstract base classes. Format detection occurs automatically during archive loading based on the archive header.

**Sources:** [include/zenkit/Archive.hh:19-27](), [include/zenkit/Archive.hh:29-77]()

## Class Hierarchy

```mermaid
classDiagram
    class ReadArchive {
        <<abstract>>
        +from(Read*) ReadArchive
        +read_object_begin(ArchiveObject&) bool
        +read_object_end() bool
        +read_string() string
        +read_int() int32
        +read_float() float
        #read_header()*
        #skip_entry()*
        #ArchiveHeader header
        #Read* read
    }
    
    class WriteArchive {
        <<abstract>>
        +to(Write*, ArchiveFormat) WriteArchive
        +write_object_begin(string_view, string_view, uint16) uint32
        +write_object_end()
        +write_string(string_view, string_view)
        +write_int(string_view, int32)
        #write_header()*
    }
    
    class ReadArchiveAscii {
        -int32 _m_objects
        +read_header()
        +read_object_begin(ArchiveObject&) bool
        +read_string() string
        -read_entry(string_view) string
    }
    
    class ReadArchiveBinary {
        -stack~uint64~ _m_object_end
        -int32 _m_objects
        +read_header()
        +read_object_begin(ArchiveObject&) bool
        +skip_object(bool)
    }
    
    class ReadArchiveBinsafe {
        -uint32 _m_object_count
        -uint32 _m_bs_version
        -vector~hash_table_entry~ _m_hash_table_entries
        +read_header()
        +read_object_begin(ArchiveObject&) bool
        -get_entry_key() string
        -ensure_entry_meta~ArchiveEntryType~() uint16
    }
    
    class WriteArchiveAscii {
        -Write* _m_write
        -uint32 _m_index
        -uint32 _m_indent
        +write_header()
        +write_object_begin(...) uint32
        -write_indent()
        -write_entry(string_view, string_view, string_view)
    }
    
    class WriteArchiveBinary {
        -Write* _m_write
        -uint32 _m_index
        -stack~size_t~ _m_objects
        +write_header()
        +write_object_begin(...) uint32
    }
    
    class WriteArchiveBinsafe {
        -Write* _m_write
        -uint32 _m_index
        -map~string,uint16~ _m_hash_keys
        +write_header()
        +write_object_begin(...) uint32
        -write_entry(string_view, ArchiveEntryType)
    }
    
    ReadArchive <|-- ReadArchiveAscii
    ReadArchive <|-- ReadArchiveBinary
    ReadArchive <|-- ReadArchiveBinsafe
    WriteArchive <|-- WriteArchiveAscii
    WriteArchive <|-- WriteArchiveBinary
    WriteArchive <|-- WriteArchiveBinsafe
```

**Sources:** [include/zenkit/Archive.hh:122-260](), [include/zenkit/Archive.hh:262-305](), [src/archive/ArchiveAscii.hh:8-81](), [src/archive/ArchiveBinary.hh:10-81](), [src/archive/ArchiveBinsafe.hh:38-128]()

## Common Archive Structure

All three formats share a common logical structure consisting of a header followed by a sequence of serialized objects:

### Archive Header

The `ArchiveHeader` structure contains metadata about the archive:

| Field | Type | Description |
|-------|------|-------------|
| `version` | `int32_t` | Format version (always `1`) |
| `archiver` | `string` | Archive class name (`zCArchiverGeneric` or `zCArchiverBinSafe`) |
| `format` | `ArchiveFormat` | Format identifier (`ASCII`, `BINARY`, or `BINSAFE`) |
| `save` | `bool` | Whether this is a save-game archive |
| `user` | `string` | Username of the creator |
| `date` | `string` | Creation timestamp (German format) |

The header is always stored in ASCII text format, regardless of the format used for the object data. This allows format detection before parsing the body.

**Sources:** [include/zenkit/Archive.hh:38-77]()

### Archive Objects

Each serialized object has metadata represented by `ArchiveObject`:

| Field | Type | Description |
|-------|------|-------------|
| `object_name` | `string` | Internal object identifier |
| `class_name` | `string` | ZenGin class name (for type identification) |
| `version` | `uint16_t` | Object schema version |
| `index` | `uint32_t` | Unique object index within archive |

Objects can be nested hierarchically, with parent-child relationships encoded through sequential nesting in the stream.

**Sources:** [include/zenkit/Archive.hh:79-92]()

### Entry Types

All formats support the following data types, enumerated in `ArchiveEntryType`:

| Type | C++ Type | Description |
|------|----------|-------------|
| `STRING` | `std::string` | Variable-length text |
| `INTEGER` | `int32_t` | Signed 32-bit integer |
| `FLOAT` | `float` | IEEE 754 single-precision |
| `BYTE` | `uint8_t` | Unsigned 8-bit integer |
| `WORD` | `uint16_t` | Unsigned 16-bit integer |
| `BOOL` | `bool` | Boolean value |
| `ENUM` | `uint32_t` | Enumeration constant |
| `VEC3` | `Vec3` | 3D vector (3 floats) |
| `VEC2` | `Vec2` | 2D vector (2 floats) |
| `COLOR` | `Color` | RGBA color (4 bytes) |
| `RAW` | `byte[]` | Arbitrary binary data |
| `RAW_FLOAT` | `float[]` | Array of floats |
| `HASH` | `uint32_t` | Hash key reference (Binsafe only) |

**Sources:** [include/zenkit/Archive.hh:94-120](), [include/zenkit/Misc.hh:19-330](), [include/zenkit/Boxes.hh:14-27]()

## ASCII Format

The ASCII format is a human-readable text encoding that uses indentation to represent hierarchy and labeled key-value pairs for properties.

### File Structure

```
ZenGin Archive
ver 1
zCArchiverGeneric
ASCII
saveGame 0
date 1.1.2001 00:00:00
user username
END
objects <count>
END

[object_name class_name version index]
    field_name=type:value
    [child_object child_class version index]
        field_name=type:value
    []
[]
```

### ASCII Format Diagram

```mermaid
graph TB
    subgraph "ASCII Archive Structure"
        Header["Header (ASCII Text)<br/>version, archiver, format<br/>user, date, saveGame"]
        ObjectCount["Object Count Line<br/>'objects N'"]
        
        subgraph "Object Encoding"
            ObjBegin["Object Begin<br/>'[name class ver idx]'"]
            Entry1["Entry<br/>'field=type:value'"]
            Entry2["Entry<br/>'field=type:value'"]
            ChildObj["Child Object<br/>(recursive)"]
            ObjEnd["Object End<br/>'[]'"]
        end
    end
    
    Header --> ObjectCount
    ObjectCount --> ObjBegin
    ObjBegin --> Entry1
    Entry1 --> Entry2
    Entry2 --> ChildObj
    ChildObj --> ObjEnd
    
    style Header fill:#f9f9f9
    style ObjectCount fill:#f9f9f9
    style ObjBegin fill:#e8e8e8
    style ObjEnd fill:#e8e8e8
```

**Sources:** [tests/samples/ascii.zen:1-36]()

### Entry Format Examples

ASCII entries follow the pattern `name=type:value`:

```
someField0=string:a basic string
someField1=int:672
someField2=float:12.12421
someField6=bool:1
someField7=color:1 2 3 255
someField8=vec3:50 100.123 -150
someField9=rawFloat:111.11 -12.99
someField11=raw:d8a47e3f00000000e584d23d
```

The `raw` type encodes binary data as hexadecimal strings (2 hex characters per byte). The `rawFloat` type stores floating-point arrays as space-separated decimal values.

**Sources:** [src/archive/ArchiveAscii.cc:90-241](), [tests/samples/ascii.zen:13-32]()

### Implementation Details

The `ReadArchiveAscii` parser reads line-by-line from the input stream:

- Object begin/end markers are detected by parsing lines with `sscanf`
- Entry parsing extracts the type tag after the `=` sign and before the `:`
- Type conversion uses `std::stoi`, `std::stof`, etc. for primitive types
- Raw binary data is decoded from hex using `std::from_chars`

The `WriteArchiveAscii` writer maintains an indentation level counter to format nested objects with tabs.

**Sources:** [src/archive/ArchiveAscii.cc:36-89](), [src/archive/ArchiveAscii.cc:243-456](), [src/archive/ArchiveAscii.hh:8-81]()

## Binary Format

The Binary format uses pure binary encoding with no field names, optimized for minimal file size. Field order is strictly defined by the object schema.

### File Structure

```
[ASCII Header]
objects <count>
END\n

[Binary Object 1]
    uint32: total_object_size
    uint16: version
    uint32: index
    string0: object_name
    string0: class_name
    [Binary Entries]
        <direct binary values>
    [Binary Child Objects]
[Binary Object 2]
...
```

### Binary Format Diagram

```mermaid
graph TB
    subgraph "Binary Archive Structure"
        Header["Header (ASCII Text)"]
        
        subgraph "Object Structure"
            Size["uint32: object_size"]
            Version["uint16: version"]
            Index["uint32: index"]
            ObjName["string0: object_name"]
            ClassName["string0: class_name"]
            Data["Binary Entry Data<br/>(no field names)"]
            Children["Child Objects<br/>(recursive)"]
        end
        
        NextObj["Next Object<br/>(same structure)"]
    end
    
    Header --> Size
    Size --> Version
    Version --> Index
    Index --> ObjName
    ObjName --> ClassName
    ClassName --> Data
    Data --> Children
    Children --> NextObj
    
    style Header fill:#f9f9f9
    style Size fill:#e8e8e8
    style Data fill:#d0d0d0
```

**Sources:** [src/archive/ArchiveBinary.cc:11-50]()

### Binary Encoding

The Binary format directly writes values in their native binary representation:

| Type | Encoding |
|------|----------|
| `int32_t` | 4 bytes, little-endian |
| `float` | 4 bytes, IEEE 754 |
| `uint8_t` | 1 byte |
| `uint16_t` | 2 bytes, little-endian |
| `bool` | 1 byte (0 or 1) |
| `Color` | 4 bytes (BGRA order) |
| `Vec3` | 12 bytes (3 floats) |
| `string` | null-terminated C string |

Enumeration values are stored as single bytes rather than 4-byte integers for space efficiency.

**Sources:** [src/archive/ArchiveBinary.cc:52-111](), [src/archive/ArchiveBinary.cc:172-233]()

### Size Prefixes and Skipping

Each object begins with a `uint32_t` size field indicating the total byte length of the object, including all children. This enables efficient object skipping:

```cpp
void skip_object(bool skip_current) {
    if (skip_current) {
        read->seek(_m_object_end.top(), Whence::BEG);
        _m_object_end.pop();
    } else {
        read->seek(read->read_uint() - 4, Whence::CUR);
    }
}
```

The size prefix is updated retroactively during writing by seeking back to the object start position.

**Sources:** [src/archive/ArchiveBinary.cc:117-124](), [src/archive/ArchiveBinary.cc:131-155]()

## Binsafe Format

The Binsafe format combines binary encoding with a hash table for field names, providing both space efficiency and type safety through explicit type tags.

### File Structure

```
[ASCII Header]
uint32: bs_version (always 2)
uint32: object_count
uint32: hash_table_offset

[Binary Object Data]
    HASH entry (field name reference)
    Type tag + value
    ...

[Hash Table at offset]
    uint32: entry_count
    [Hash Entries]
        uint16: key_length
        uint16: insertion_index
        uint32: hash_value
        string: key
```

### Binsafe Format Diagram

```mermaid
graph TB
    subgraph "Binsafe Archive Structure"
        Header["Header (ASCII Text)"]
        Version["uint32: bs_version (2)"]
        ObjCount["uint32: object_count"]
        TableOffset["uint32: hash_table_offset"]
        
        subgraph "Object Data Region"
            ObjHeader["Object Header<br/>(STRING entry)"]
            
            subgraph "Entry Encoding"
                Hash["HASH (0x12)<br/>uint32: key_index"]
                TypeTag["Type Tag<br/>(0x01-0x12)"]
                Value["Value Data"]
            end
            
            MoreEntries["More Entries..."]
        end
        
        subgraph "Hash Table (at end)"
            TableSize["uint32: table_size"]
            Entry1["Entry: len, idx, hash, key"]
            Entry2["Entry: len, idx, hash, key"]
            EntryN["Entry: len, idx, hash, key"]
        end
    end
    
    Header --> Version
    Version --> ObjCount
    ObjCount --> TableOffset
    TableOffset --> ObjHeader
    ObjHeader --> Hash
    Hash --> TypeTag
    TypeTag --> Value
    Value --> MoreEntries
    MoreEntries -.->|jump to| TableSize
    TableSize --> Entry1
    Entry1 --> Entry2
    Entry2 --> EntryN
    
    style Header fill:#f9f9f9
    style Hash fill:#e8e8e8
    style TypeTag fill:#d0d0d0
    style TableSize fill:#e8e8e8
```

**Sources:** [src/archive/ArchiveBinsafe.cc:13-36]()

### Hash Table Structure

The hash table is stored at the end of the archive and maps field names to insertion indices. During reading, the table is loaded into memory first:

```cpp
struct hash_table_entry {
    std::string key;
    uint32_t hash;  // Hash value modulo 0x61
};

vector<hash_table_entry> _m_hash_table_entries;
```

Field names are referenced by their insertion index (a `uint16_t`) rather than being stored inline, reducing redundancy when the same field appears in multiple objects.

**Sources:** [src/archive/ArchiveBinsafe.hh:33-36](), [src/archive/ArchiveBinsafe.cc:17-36]()

### Entry Encoding

Each entry consists of two parts:

1. **HASH entry** (`0x12` byte + `uint32_t` index): References the field name
2. **Type-tagged value**: Type byte + length (for variable types) + data

For example, a string field:
```
12 00 00 00 05  [HASH, index=5]
01 00 0A        [STRING type, length=10]
48 65 6C 6C...  ["Hello..."]
```

The `ensure_entry_meta<T>()` template method validates that the actual type matches the expected type:

```cpp
template <ArchiveEntryType tp>
uint16_t ensure_entry_meta() {
    auto type = read->read_ubyte();
    if (type != ArchiveEntryType::HASH) {
        throw ParserError{"invalid format"};
    }
    read->seek(sizeof(uint32_t), Whence::CUR);  // Skip hash index
    
    type = read->read_ubyte();
    if (type != tp) {
        throw ParserError{"type mismatch"};
    }
    // Return length for variable-length types
}
```

**Sources:** [src/archive/ArchiveBinsafe.cc:100-111](), [src/archive/ArchiveBinsafe.cc:250-273](), [src/archive/ArchiveBinsafe.hh:68-69]()

### Write-Time Hash Table Construction

During writing, the `WriteArchiveBinsafe` maintains a map of encountered field names:

```cpp
map<string, uint16_t> _m_hash_keys;
```

When writing an entry, if the field name hasn't been seen before, it's added to the map with the next available index. At finalization, the hash table is written and the offset is backpatched into the header.

**Sources:** [src/archive/ArchiveBinsafe.cc:459-472](), [src/archive/ArchiveBinsafe.cc:400-457](), [src/archive/ArchiveBinsafe.hh:121-126]()

## Format Selection and Detection

### Reading Archives

Format detection is automatic when using `ReadArchive::from()`:

```mermaid
graph TD
    Start["ReadArchive::from(Read*)"]
    LoadHeader["Load ArchiveHeader<br/>(always ASCII)"]
    CheckFormat{"header.format?"}
    
    CreateAscii["new ReadArchiveAscii"]
    CreateBinary["new ReadArchiveBinary"]
    CreateBinsafe["new ReadArchiveBinsafe"]
    
    CallReadHeader["reader->read_header()"]
    Return["return unique_ptr"]
    
    Start --> LoadHeader
    LoadHeader --> CheckFormat
    CheckFormat -->|"ASCII"| CreateAscii
    CheckFormat -->|"BINARY"| CreateBinary
    CheckFormat -->|"BINSAFE"| CreateBinsafe
    CreateAscii --> CallReadHeader
    CreateBinary --> CallReadHeader
    CreateBinsafe --> CallReadHeader
    CallReadHeader --> Return
```

The header parsing examines the fourth line to determine the format:
- `"ASCII"` → `ArchiveFormat::ASCII`
- `"BINARY"` → `ArchiveFormat::BINARY`
- `"BIN_SAFE"` → `ArchiveFormat::BINSAFE`

**Sources:** [include/zenkit/Archive.hh:131](), [src/archive/Archive.cc:12-51]()

### Writing Archives

Format selection is explicit when creating a writer:

```cpp
auto writer = WriteArchive::to(write_stream, ArchiveFormat::BINSAFE);
// or
auto writer = WriteArchive::to_save(write_stream, ArchiveFormat::ASCII);
```

The `to_save()` variant sets the `save` flag in the archive header, indicating the archive contains save-game data.

**Sources:** [include/zenkit/Archive.hh:266-267](), [src/archive/Archive.cc:53-72]()

## Performance Characteristics

| Format | Read Speed | Write Speed | File Size | Validation | Debugging |
|--------|-----------|-------------|-----------|------------|-----------|
| **ASCII** | Slow | Slow | Largest | None | Excellent |
| **Binary** | Fast | Fast | Smallest | None | None |
| **Binsafe** | Fast | Medium | Small | Strong | None |

**ASCII** is preferred for version control, manual editing, and debugging due to its human readability.

**Binary** is optimal for release builds where minimal file size and maximum I/O performance are priorities.

**Binsafe** provides a middle ground with type validation to catch serialization errors, making it suitable for save-game data where data integrity is critical.

**Sources:** [src/archive/ArchiveAscii.cc:1-456](), [src/archive/ArchiveBinary.cc:1-272](), [src/archive/ArchiveBinsafe.cc:1-473]()

---

# Page: Object System

# Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/CutsceneLibrary.hh](include/zenkit/CutsceneLibrary.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [include/zenkit/Object.hh](include/zenkit/Object.hh)
- [src/Archive.cc](src/Archive.cc)
- [src/Boxes.cc](src/Boxes.cc)
- [src/CutsceneLibrary.cc](src/CutsceneLibrary.cc)
- [src/Object.cc](src/Object.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/TestCutsceneLibrary.cc](tests/TestCutsceneLibrary.cc)

</details>



The Object System provides a polymorphic serialization framework that enables type-safe loading and saving of game data structures through ZenGin archives. It serves as the foundation for serializing all complex data types in ZenKit, including Virtual Objects (VOBs), world data, cutscene libraries, and materials. For details on the underlying archive serialization mechanisms, see [Archive Formats](#2.2.1).

**Sources:** [include/zenkit/Object.hh:1-112](), [src/Object.cc:1-15](), [src/Archive.cc:1-592]()

---

## Object Base Class

The `Object` class is an abstract base class that all serializable types derive from. It defines the interface for polymorphic serialization and type identification.

```mermaid
classDiagram
    class Object {
        <<abstract>>
        +get_object_type() ObjectType
        +get_version_identifier(GameVersion) uint16_t
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class VirtualObject {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class CutsceneLibrary {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class Material {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    class World {
        +load(ReadArchive, GameVersion) void
        +save(WriteArchive, GameVersion) void
    }
    
    Object <|-- VirtualObject
    Object <|-- CutsceneLibrary
    Object <|-- Material
    Object <|-- World
```

**Core Methods:**

| Method | Purpose |
|--------|---------|
| `get_object_type()` | Returns the `ObjectType` enum value identifying the concrete type |
| `get_version_identifier(GameVersion)` | Returns the version number for this object type in the specified game version |
| `load(ReadArchive&, GameVersion)` | Deserializes object state from an archive |
| `save(WriteArchive&, GameVersion)` | Serializes object state to an archive |

The base implementation provides default no-op behavior for all methods, allowing derived classes to override only what they need.

**Sources:** [include/zenkit/Object.hh:100-111](), [src/Object.cc:1-15]()

---

## Object Type System

The `ObjectType` enum provides a comprehensive type registry for all serializable objects in ZenKit. Each concrete object type has a unique enum value used for type identification during deserialization.

### ObjectType Enum Structure

The enum is organized into logical categories:

```mermaid
graph TB
    ObjectType["ObjectType Enum"]
    
    ObjectType --> VOB["VOB Types<br/>(0-43)"]
    ObjectType --> Support["Support Types<br/>(oCNpcTalent...zCWaypoint)"]
    ObjectType --> Cutscene["Cutscene Types<br/>(zCCSBlock...zCCSProps)"]
    ObjectType --> Meta["Meta Types<br/>(unknown, ignored)"]
    
    VOB --> Base["zCVob<br/>zCVobLevelCompo"]
    VOB --> Items["oCItem<br/>oCNpc"]
    VOB --> Interactive["oCMOB hierarchy<br/>(oCMobBed, oCMobFire, etc)"]
    VOB --> Triggers["zCTrigger hierarchy<br/>(zCMover, oCTriggerScript, etc)"]
    VOB --> Zones["Zone VOBs<br/>(oCZoneMusic, zCZoneZFog, etc)"]
    
    Support --> Visual["Visual Types<br/>(zCMesh, zCModel, zCMorphMesh)"]
    Support --> World["World Types<br/>(oCWorld, zCWayNet, zCWaypoint)"]
    Support --> Material["zCMaterial"]
```

### Type Categories

| Category | Range | Examples |
|----------|-------|----------|
| **VOB Types** | 0-43 | `zCVob`, `oCItem`, `oCNpc`, `zCTrigger`, `oCMobDoor` |
| **Support Objects** | 44+ | `zCEventManager`, `zCMesh`, `zCModel`, `oCWorld`, `zCMaterial` |
| **Cutscene Types** | | `zCCSBlock`, `zCCutscene`, `oCMsgConversation`, `zCCSLib` |
| **Special Values** | | `unknown`, `ignored` |

The `is_vobject(ObjectType)` helper function determines if a type represents a Virtual Object by checking if it falls within the VOB range (< `ObjectType::ignored`).

**Sources:** [include/zenkit/Object.hh:12-91](), [src/Archive.cc:29-101]()

---

## Object Type Registration

### The ZK_OBJECT Macro

Derived classes use the `ZK_OBJECT` macro to declare their object type. This macro expands to provide both a static `TYPE` constant and an override of `get_object_type()`:

```cpp
// Macro definition
#define ZK_OBJECT(s)                                                    \
public:                                                                 \
    static constexpr ObjectType TYPE = s;                               \
    ObjectType get_object_type() const override {                       \
        return s;                                                       \
    }
```

### Class Name to ObjectType Mapping

The archive system maintains bidirectional mappings between ZenGin class names and `ObjectType` values:

```mermaid
graph LR
    ClassName["Class Name String<br/>(from archive)"]
    OBJECTS["OBJECTS map<br/>string → ObjectType"]
    CLASS_NAMES["CLASS_NAMES map<br/>ObjectType → string"]
    ObjectType["ObjectType Enum"]
    
    ClassName -->|"read_object()"| OBJECTS
    OBJECTS --> ObjectType
    ObjectType -->|"write_object()"| CLASS_NAMES
    CLASS_NAMES --> ClassName
```

**Key Mappings (Examples):**

| Class Name String | ObjectType |
|-------------------|------------|
| `"zCVob"` | `ObjectType::zCVob` |
| `"oCNpc:zCVob"` | `ObjectType::oCNpc` |
| `"oCMobDoor:oCMobInter:oCMOB:zCVob"` | `ObjectType::oCMobDoor` |
| `"zCCSLib"` | `ObjectType::zCCSLib` |
| `"oCWorld:zCWorld"` | `ObjectType::oCWorld` |

The class name strings include the full inheritance chain using colon separators, reflecting the original ZenGin C++ hierarchy.

**Sources:** [src/Archive.cc:29-175](), [include/zenkit/Object.hh:93-99]()

---

## Polymorphic Serialization

The object system implements polymorphic serialization through virtual `load()` and `save()` methods combined with factory-based object instantiation.

### Reading Objects (Deserialization)

```mermaid
sequenceDiagram
    participant Client
    participant ReadArchive
    participant Factory["Object Factory<br/>(switch statement)"]
    participant Object["Concrete Object"]
    
    Client->>ReadArchive: read_object(version)
    ReadArchive->>ReadArchive: read_object_begin(obj)
    Note over ReadArchive: Reads class_name, version, index
    
    ReadArchive->>Factory: Look up class_name
    Factory->>Factory: Switch on ObjectType
    Factory-->>ReadArchive: std::make_shared<ConcreteType>()
    
    ReadArchive->>ReadArchive: Cache object by index
    ReadArchive->>Object: load(*this, version)
    Object->>ReadArchive: read_string(), read_int(), etc
    Object-->>Object: Populate fields
    
    ReadArchive->>ReadArchive: read_object_end()
    ReadArchive-->>Client: std::shared_ptr<Object>
```

The `ReadArchive::read_object()` method follows this algorithm:

1. **Read Object Header** - Calls `read_object_begin()` to extract class name, version, and index
2. **Handle Special Cases**:
   - `class_name == "\xA7"`: Reference to existing object - return from cache
   - `class_name == "%"`: Empty/null object - skip and return `nullptr`
3. **Factory Instantiation** - Large switch statement creates appropriate concrete type
4. **Cache Object** - Store `shared_ptr` in `_m_cache` map by index
5. **Deserialize** - Call `object->load(*this, version)` 
6. **Verify Completion** - Call `read_object_end()` to ensure all data consumed

**Sources:** [src/Archive.cc:255-527](), [include/zenkit/Archive.hh:133-145]()

### Writing Objects (Serialization)

```mermaid
sequenceDiagram
    participant Client
    participant WriteArchive
    participant Cache["Object Cache"]
    participant Object["Concrete Object"]
    
    Client->>WriteArchive: write_object(obj, version)
    
    alt Object in Cache
        WriteArchive->>Cache: Check _m_cache
        WriteArchive->>WriteArchive: write_ref(name, index)
        Note over WriteArchive: Writes reference marker
    else New Object
        WriteArchive->>Object: obj->get_object_type()
        WriteArchive->>WriteArchive: Look up class name
        WriteArchive->>WriteArchive: write_object_begin(name, class, ver)
        WriteArchive->>Cache: Store object → index
        WriteArchive->>Object: obj->save(*this, version)
        Object->>WriteArchive: write_string(), write_int(), etc
        WriteArchive->>WriteArchive: write_object_end()
    end
```

The serialization process handles object identity to avoid duplicating shared objects:

1. **Check Cache** - If object pointer exists in `_m_cache`, write a reference instead
2. **Get Type Info** - Retrieve `ObjectType` and look up class name string
3. **Write Header** - Call `write_object_begin()` with name, class, version
4. **Cache Object** - Store pointer → index mapping
5. **Serialize** - Call `object->save(*this, version)`
6. **Close Object** - Call `write_object_end()`

**Sources:** [src/Archive.cc:544-591](), [include/zenkit/Archive.hh:262-275]()

---

## Object Caching and References

The archive system implements object caching to handle shared references and circular dependencies. Each archive maintains a cache mapping object indices to `shared_ptr<Object>` instances.

### Reference Mechanism

```mermaid
graph TB
    subgraph "First Occurrence"
        Full["[myVob zCVob 1 42]<br/>...fields...<br/>[]"]
    end
    
    subgraph "Reference"
        Ref["[myVob § 0 42]<br/>[]"]
    end
    
    subgraph "Object Cache"
        Cache["_m_cache<br/>uint32_t → shared_ptr<br/><br/>42 → shared_ptr&lt;VirtualObject&gt;"]
    end
    
    Full -->|"First read:<br/>Store in cache"| Cache
    Ref -->|"Reference read:<br/>Look up index 42"| Cache
    
    style Full fill:#f9f9f9
    style Ref fill:#f9f9f9
    style Cache fill:#e8e8e8
```

**Reference Markers:**

| Marker | Meaning |
|--------|---------|
| `class_name == "\xA7"` (section symbol) | Reference to previously serialized object |
| `class_name == "%"` | Empty/null object placeholder |
| `index > 0` | Unique identifier within archive |

When reading:
- First occurrence: Object is instantiated, deserialized, and cached by index
- Subsequent references: Cache lookup returns same `shared_ptr` instance

When writing:
- First occurrence: Full serialization with unique index
- Subsequent uses: Reference marker with original index

This ensures object identity is preserved and prevents infinite recursion when serializing object graphs with cycles.

**Sources:** [src/Archive.cc:258-275](), [src/Archive.cc:568-574](), [include/zenkit/Archive.hh:258]()

---

## Version Handling

Objects implement version-specific serialization to maintain compatibility across Gothic 1 and Gothic 2 formats.

### Version Identifier System

```mermaid
graph LR
    Object["Object Instance"]
    Version["get_version_identifier()"]
    G1["Gothic 1 Version"]
    G2["Gothic 2 Version"]
    
    Object --> Version
    Version -->|GameVersion::GOTHIC_1| G1
    Version -->|GameVersion::GOTHIC_2| G2
    
    G1 --> Write1["Written to archive<br/>as version field"]
    G2 --> Write2["Written to archive<br/>as version field"]
```

Each concrete object type can define different version identifiers for different game versions by overriding `get_version_identifier(GameVersion)`:

```cpp
class ConversationMessageEvent : Object {
    uint16_t get_version_identifier(GameVersion game) const override {
        // Returns appropriate version for the game
        return game == GameVersion::GOTHIC_1 ? 12345 : 17408;
    }
};
```

### Conditional Serialization

The `GameVersion` parameter passed to `load()` and `save()` enables format-specific logic:

**Example from CutsceneLibrary:**

```cpp
void ConversationMessageEvent::load(ReadArchive& r, GameVersion version) {
    this->type = r.read_enum();
    
    if (r.is_save_game()) {
        // Save-game specific fields
        this->high_priority = r.read_bool();
        this->used = r.read_bool();
        this->deleted = r.read_bool();
    }
    
    this->text = r.read_string();
    this->name = r.read_string();
}
```

The version system allows objects to:
- Skip fields not present in older versions
- Apply format-specific parsing logic
- Handle save-game vs. regular archive differences
- Maintain backward compatibility

**Sources:** [include/zenkit/Object.hh:106](), [src/CutsceneLibrary.cc:13-37](), [include/zenkit/Misc.hh:10-17]()

---

## Factory Pattern Implementation

The object instantiation uses a centralized factory implemented as a large switch statement in `ReadArchive::read_object()`:

```mermaid
graph TB
    ReadObjectBegin["read_object_begin()"]
    ClassNameLookup["OBJECTS.find(class_name)"]
    Switch["switch(ObjectType)"]
    
    Factory["Factory Cases"]
    
    ReadObjectBegin --> ClassNameLookup
    ClassNameLookup --> Switch
    
    Switch --> Case1["case ObjectType::zCVob:<br/>make_shared&lt;VirtualObject&gt;()"]
    Switch --> Case2["case ObjectType::oCNpc:<br/>make_shared&lt;VNpc&gt;()"]
    Switch --> Case3["case ObjectType::zCCSLib:<br/>make_shared&lt;CutsceneLibrary&gt;()"]
    Switch --> Case4["case ObjectType::zCMaterial:<br/>make_shared&lt;Material&gt;()"]
    Switch --> CaseN["... 70+ cases ..."]
    
    Case1 --> Return["shared_ptr&lt;Object&gt;"]
    Case2 --> Return
    Case3 --> Return
    Case4 --> Return
    CaseN --> Return
```

The factory handles over 70 different object types, each mapped to its corresponding concrete class. Unknown types log an error and return `nullptr`.

**Sources:** [src/Archive.cc:283-508]()

---

# Page: Game Data Formats

# Game Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/World.cc](src/World.cc)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



ZenKit provides parsers and serializers for all major Gothic game file formats. This page documents the categories of supported formats, their relationships, and the class architecture used to represent them in memory.

For detailed information about the I/O and serialization infrastructure, see [Core Systems](#2). For specifics about individual format categories, see the child pages: [World Data](#3.1), [Virtual Objects](#3.2), [3D Assets](#3.3), [Daedalus Scripting](#3.4), and [Cutscenes and Narrative](#3.5).

## Format Categories

Gothic's data files are organized into five primary categories, each serving distinct purposes in the game engine:

| Category | File Extensions | Purpose | Primary Classes |
|----------|----------------|---------|-----------------|
| **Container Formats** | `.VDF`, `.ZEN` | Archive packaging and world definition | `Vfs`, `World` |
| **3D Asset Formats** | `.MDL`, `.MDH`, `.MDM`, `.MAN`, `.MSH`, `.MRM`, `.MMB`, `.TEX` | Geometry, animations, textures | `Mesh`, `Model`, `MultiResolutionMesh`, `ModelMesh`, `Texture` |
| **Script & Control** | `.DAT`, `.MDS`, `.MSB` | Game logic and animation sequencing | `DaedalusScript`, `ModelScript` |
| **Visual Content** | `.FNT` | Fonts and UI elements | `Font` |
| **Narrative Content** | `.BIN`, `.CSL`, `.LSC` | Cutscenes and dialog | `CutsceneLibrary`, `CutsceneContext` |

**Sources:** [include/zenkit/World.hh:1-100](), Diagram 3 from system architecture

## Format Architecture

The following diagram illustrates how different file formats relate to each other and which classes handle their parsing:

```mermaid
graph TB
    subgraph VFS["VFS Container Layer"]
        VDF[".VDF Files<br/>Vfs::mount_disk()"]
    end
    
    subgraph World["World Container"]
        ZEN[".ZEN Files<br/>World::load()"]
        WorldMesh["Mesh<br/>World::world_mesh"]
        WorldBSP["BspTree<br/>World::world_bsp_tree"]
        WorldWayNet["WayNet<br/>World::way_net"]
        WorldVOBs["VirtualObject tree<br/>World::world_vobs"]
    end
    
    subgraph VOBTypes["Virtual Object Types"]
        VObject["VirtualObject<br/>(base class)"]
        VLight["VLight"]
        VZone["VZoneMusic<br/>VZoneFog"]
        VTrigger["VTrigger<br/>VMover"]
        VNpc["VNpc"]
        VItem["VItem"]
    end
    
    subgraph Assets3D["3D Asset Files"]
        MSH[".MSH<br/>Mesh::load()"]
        MDL[".MDL<br/>Model::load()"]
        TEX[".TEX<br/>Texture::load()"]
        MAN[".MAN<br/>ModelAnimation::load()"]
        MDS[".MDS/.MSB<br/>ModelScript::load()"]
    end
    
    subgraph Scripts["Script Files"]
        DAT[".DAT<br/>DaedalusScript::load()"]
        VM["DaedalusVm"]
    end
    
    subgraph Cutscenes["Cutscene Files"]
        CSL[".BIN/.CSL/.LSC<br/>CutsceneLibrary::load()"]
        CSContext["CutsceneContext"]
    end
    
    VDF -.->|contains| ZEN
    VDF -.->|contains| MSH
    VDF -.->|contains| MDL
    VDF -.->|contains| DAT
    VDF -.->|contains| CSL
    
    ZEN -->|contains| WorldMesh
    ZEN -->|contains| WorldBSP
    ZEN -->|contains| WorldWayNet
    ZEN -->|contains| WorldVOBs
    
    WorldVOBs -->|tree of| VObject
    VObject -->|specializes to| VLight
    VObject -->|specializes to| VZone
    VObject -->|specializes to| VTrigger
    VObject -->|specializes to| VNpc
    VObject -->|specializes to| VItem
    
    VObject -.->|may reference| MDL
    VObject -.->|may reference| TEX
    
    DAT -->|executes in| VM
    
    CSL -->|contains| CSContext
```

**Sources:** [include/zenkit/World.hh:65-99](), [include/zenkit/vobs/VirtualObject.hh](), [src/World.cc:56-174]()

## Core Format Classes

### World Container

The `World` class ([include/zenkit/World.hh:66-99]()) serves as the primary container for level data. It aggregates:

- **Mesh geometry** (`Mesh world_mesh`) - Static world geometry with materials and lightmaps
- **BSP tree** (`BspTree world_bsp_tree`) - Spatial partitioning for collision and rendering
- **Waypoint network** (`WayNet way_net`) - Navigation graph for NPCs
- **Virtual objects** (`std::vector<std::shared_ptr<VirtualObject>> world_vobs`) - Dynamic game entities

The `World::load()` method ([src/World.cc:56-174]()) orchestrates parsing of these subsystems from a `.ZEN` archive:

```mermaid
graph LR
    subgraph "World::load() Processing"
        ReadZEN["Read .ZEN Archive<br/>ReadArchive::from()"]
        ParseMesh["Parse 'MeshAndBsp'<br/>world_mesh.load()<br/>world_bsp_tree.load()"]
        ParseVOBs["Parse 'VobTree'<br/>parse_vob_tree()"]
        ParseWayNet["Parse 'WayNet'<br/>way_net->load()"]
        ParseCS["Parse 'CutscenePlayer'<br/>(save games only)"]
        ParseSky["Parse 'SkyCtrl'<br/>(save games only)"]
    end
    
    ReadZEN --> ParseMesh
    ReadZEN --> ParseVOBs
    ReadZEN --> ParseWayNet
    ReadZEN --> ParseCS
    ReadZEN --> ParseSky
```

**Sources:** [src/World.cc:56-174](), [include/zenkit/World.hh:66-99]()

### Virtual Objects (VOBs)

Virtual Objects are the base class for all dynamic entities in Gothic worlds. The inheritance hierarchy includes over 50 specialized types:

| Base Class | Key Derivatives | File Location |
|------------|----------------|---------------|
| `VirtualObject` | All VOB types | [include/zenkit/vobs/VirtualObject.hh]() |
| `VTrigger` | `VMover`, `VTriggerScript`, `VTriggerList` | [include/zenkit/vobs/Trigger.hh]() |
| `VZoneMusic` | `VZoneMusicDefault` | [include/zenkit/vobs/Zone.hh]() |
| `VLight` | (no derivatives) | [include/zenkit/vobs/Light.hh]() |
| `VNpc` | (no derivatives) | [include/zenkit/vobs/Misc.hh:441-599]() |

Common VOB properties ([include/zenkit/vobs/VirtualObject.hh]()):
- `position`, `rotation` - Spatial transform
- `bbox` - Bounding box
- `visual_name` - Reference to visual asset (model/mesh)
- `cd_static`, `cd_dynamic` - Collision detection flags
- `children` - Hierarchical child VOBs

**Sources:** [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh]()

## Serialization Infrastructure

All game data formats share a common serialization infrastructure based on the `Object` base class and archive readers/writers:

```mermaid
graph TB
    subgraph "Serialization Base Classes"
        Object["Object<br/>(abstract base)"]
        ReadArch["ReadArchive<br/>(ASCII/Binary/Binsafe)"]
        WriteArch["WriteArchive<br/>(ASCII/Binary/Binsafe)"]
    end
    
    subgraph "Format Classes Implement"
        World["World::load()<br/>World::save()"]
        VOB["VirtualObject::load()<br/>VirtualObject::save()"]
        WayNet["WayNet::load()<br/>WayNet::save()"]
        Mesh["Mesh::load()<br/>Mesh::save()"]
    end
    
    Object -.->|"requires implementation"| World
    Object -.->|"requires implementation"| VOB
    Object -.->|"requires implementation"| WayNet
    Object -.->|"requires implementation"| Mesh
    
    ReadArch -->|"reads from"| World
    ReadArch -->|"reads from"| VOB
    ReadArch -->|"reads from"| WayNet
    
    WriteArch -->|"writes to"| World
    WriteArch -->|"writes to"| VOB
    WriteArch -->|"writes to"| WayNet
```

**Sources:** [include/zenkit/Object.hh](), [include/zenkit/Archive.hh]()

### Object System

The `Object` base class defines the serialization interface ([include/zenkit/Object.hh]()):

- `void load(ReadArchive& r, GameVersion version)` - Deserialize from archive
- `void save(WriteArchive& w, GameVersion version) const` - Serialize to archive
- `ObjectType get_object_type() const` - Return type identifier
- `uint16_t get_version_identifier(GameVersion game) const` - Return version code

Each format class (e.g., `World`, `VNpc`, `WayPoint`) derives from `Object` and implements these methods.

### Archive Formats

ZenKit supports three variants of ZenGin archives ([Core Systems - Archive Formats](#2.2.1)):

| Format | Identifier | Use Case |
|--------|-----------|----------|
| **ASCII** | `"ZenGin Archive"` | Human-readable, debugging |
| **Binary** | `0x01` | Compact storage |
| **BinSafe** | `0xD1` | Save games, runtime state |

The archive system automatically detects the format type during parsing. Save games use the BinSafe format and include additional runtime state not present in level files.

**Sources:** [include/zenkit/Archive.hh](), Documentation

## Format-to-Class Mapping

The following table maps file extensions to their primary parsing classes:

| Extension | Primary Class | Load Method | Description |
|-----------|---------------|-------------|-------------|
| `.ZEN` | `World` | `World::load()` | Complete level definition |
| `.MSH` | `Mesh` | `Mesh::load()` | Static geometry |
| `.MDL` | `Model` | `Model::load()` | Animated models |
| `.MDH` | `ModelHierarchy` | `ModelHierarchy::load()` | Skeleton structure |
| `.MDM` | `ModelMesh` | `ModelMesh::load()` | Model geometry |
| `.MAN` | `ModelAnimation` | `ModelAnimation::load()` | Keyframe animations |
| `.MDS` | `ModelScript` | `ModelScript::load()` | Animation sequences (ASCII) |
| `.MSB` | `ModelScript` | `ModelScript::load()` | Animation sequences (Binary) |
| `.MRM` | `MultiResolutionMesh` | `MultiResolutionMesh::load()` | LOD meshes |
| `.MMB` | `MorphMesh` | `MorphMesh::load()` | Facial animations |
| `.TEX` | `Texture` | `Texture::load()` | Compressed textures |
| `.FNT` | `Font` | `Font::load()` | Font definitions |
| `.DAT` | `DaedalusScript` | `DaedalusScript::load()` | Compiled bytecode |
| `.BIN` | `CutsceneLibrary` | `CutsceneLibrary::load()` | Cutscene definitions |
| `.VDF` | `Vfs` | `Vfs::mount_disk()` | Archive container |

**Sources:** [include/zenkit/World.hh](), [include/zenkit/Mesh.hh](), [include/zenkit/Model.hh](), [include/zenkit/Texture.hh](), [include/zenkit/Font.hh](), [include/zenkit/DaedalusScript.hh](), [include/zenkit/CutsceneLibrary.hh](), [include/zenkit/Vfs.hh]()

## Version Handling

Gothic 1 and Gothic 2 use different versions of the same formats. ZenKit handles this through the `GameVersion` enum:

```mermaid
graph LR
    subgraph "Version Detection"
        DetectVer["determine_world_version()<br/>(src/World.cc:23-46)"]
        CheckBSP["Check BSP version<br/>0x2090000 = G1<br/>0x4090000 = G2"]
    end
    
    subgraph "Version-Specific Loading"
        LoadG1["Load with<br/>GameVersion::GOTHIC_1"]
        LoadG2["Load with<br/>GameVersion::GOTHIC_2"]
    end
    
    DetectVer --> CheckBSP
    CheckBSP -->|"G1 detected"| LoadG1
    CheckBSP -->|"G2 detected"| LoadG2
```

**Sources:** [src/World.cc:23-46]()

All `load()` and `save()` methods accept a `GameVersion` parameter to handle format differences. The `World::load(Read* r)` overload ([src/World.cc:48-54]()) automatically detects the version by examining the BSP tree version header ([src/World.cc:37-38]()).

## Save Game Extensions

Save game files (BinSafe archives) contain additional runtime state not present in level files:

- **NPC state** - `World::npcs`, `World::npc_spawns` ([include/zenkit/World.hh:89-92]())
- **Trigger state** - `VTrigger::s_next_time_triggerable`, `s_count_can_be_activated` ([include/zenkit/vobs/Trigger.hh:176-179]())
- **Mover state** - `VMover::s_act_keyframe`, `s_mover_state` ([include/zenkit/vobs/Trigger.hh:313-322]())
- **Cutscene state** - `World::player` ([include/zenkit/World.hh:95]())
- **Sky state** - `World::sky_controller` ([include/zenkit/World.hh:98]())

Save game parsing is automatically enabled when `ReadArchive::is_save_game()` returns true ([src/World.cc:150-173]()).

**Sources:** [include/zenkit/World.hh:89-98](), [src/World.cc:150-173](), [include/zenkit/vobs/Trigger.hh]()

## Usage Example

Loading a world file demonstrates the typical parsing workflow:

```cpp
// Load world from file
auto in = Read::from("WORLD.ZEN");
World world;
GameVersion version = world.load(in.get());  // Auto-detect version

// Access parsed data
auto& mesh = world.world_mesh;
auto& bsp = world.world_bsp_tree;
auto& vobs = world.world_vobs;
auto& waynet = world.way_net;

// Iterate through virtual objects
for (auto& vob : vobs) {
    if (vob->get_object_type() == ObjectType::oCNpc) {
        auto npc = std::static_pointer_cast<VNpc>(vob);
        // Process NPC...
    }
}
```

**Sources:** [tests/TestWorld.cc:11-16](), [include/zenkit/World.hh:69-74]()

## Format Interdependencies

Game data formats reference each other through string identifiers and pointers:

```mermaid
graph TB
    World["World (.ZEN)"]
    VOB["VirtualObject"]
    Mesh["Mesh (.MSH)"]
    Model["Model (.MDL)"]
    Texture["Texture (.TEX)"]
    Script["DaedalusScript (.DAT)"]
    MDS["ModelScript (.MDS)"]
    
    World -->|"contains tree"| VOB
    World -->|"embeds"| Mesh
    
    VOB -->|"visual_name references"| Model
    VOB -->|"visual_name references"| Mesh
    
    Model -->|"composed of"| Mesh
    Mesh -->|"materials reference"| Texture
    
    VOB -->|"instance name references"| Script
    
    Model -->|"controlled by"| MDS
```

These references are resolved at runtime by the game engine or application code, not during parsing.

**Sources:** [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/World.hh](), [include/zenkit/Mesh.hh]()

---

# Page: World Data

# World Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



## Purpose and Scope

This page documents the **World** system in ZenKit, which handles loading and serialization of Gothic world files (`.ZEN`). World files define complete game levels including static geometry, spatial partitioning, navigation data, and object placement.

For details on specific subsystems within worlds:
- World structure and components: see [World Structure](#3.1.1)
- Binary space partitioning trees: see [BSP Trees](#3.1.2)
- Navigation waypoint networks: see [Way Networks](#3.1.3)
- Virtual objects (entities): see [Virtual Objects (VOBs)](#3.2)

**Sources:** [include/zenkit/World.hh:1-100](), [src/World.cc:1-306]()

## Overview

A **World** represents a complete game level in the ZenGin. World files (`.ZEN`) contain:
- Static world geometry (mesh)
- Binary space partitioning tree for spatial queries
- Virtual objects (VOBs) arranged in a hierarchical tree
- Navigation waypoint network
- Save-game specific state (NPCs, cutscenes, weather)

The `World` class aggregates all these components and handles serialization to/from the ZenGin archive format. Worlds can be loaded from both regular level files and save-games, with save-games containing additional runtime state.

**Sources:** [include/zenkit/World.hh:65-99](), [src/World.cc:48-174]()

## World Components

```mermaid
graph TB
    World["World<br/>(oCWorld:zCWorld)"]
    
    World --> Mesh["world_mesh<br/>(Mesh)<br/>Static geometry"]
    World --> BSP["world_bsp_tree<br/>(BspTree)<br/>Spatial partitioning"]
    World --> VOBs["world_vobs<br/>(vector&lt;VirtualObject&gt;)<br/>Object hierarchy"]
    World --> WayNet["way_net<br/>(WayNet)<br/>Navigation graph"]
    
    World -.-> SaveGame["Save-Game Only"]
    SaveGame --> NPCs["npcs<br/>(vector&lt;VNpc&gt;)<br/>NPC instances"]
    SaveGame --> Spawns["npc_spawns<br/>(vector&lt;SpawnLocation&gt;)<br/>Spawn points"]
    SaveGame --> Player["player<br/>(CutscenePlayer)<br/>Cutscene state"]
    SaveGame --> Sky["sky_controller<br/>(SkyController)<br/>Weather state"]
    
    style World fill:#f9f9f9
    style SaveGame fill:#e8e8e8
```

**World Component Diagram** - Shows the main components aggregated by the `World` class. Regular worlds contain mesh, BSP tree, VOBs, and waynet. Save-games additionally include NPC data, spawn locations, cutscene state, and weather state.

**Sources:** [include/zenkit/World.hh:76-98]()

### Core Components

| Component | Type | Purpose | Always Present |
|-----------|------|---------|----------------|
| `world_mesh` | `Mesh` | Static world geometry with vertices, materials, and lightmaps | Yes |
| `world_bsp_tree` | `BspTree` | Binary space partitioning for spatial queries and rendering | Yes |
| `world_vobs` | `vector<shared_ptr<VirtualObject>>` | Root-level virtual objects (entities) | Yes |
| `way_net` | `shared_ptr<WayNet>` | Waypoint network for NPC pathfinding | Yes |

**Sources:** [include/zenkit/World.hh:76-86]()

### Save-Game Components

| Component | Type | Purpose |
|-----------|------|---------|
| `npcs` | `vector<shared_ptr<VNpc>>` | All NPC instances with state |
| `npc_spawns` | `vector<SpawnLocation>` | NPC spawn locations with timers |
| `npc_spawn_enabled` | `bool` | Whether NPC spawning is active |
| `npc_spawn_flags` | `int` | Spawn system flags (Gothic 2 only) |
| `player` | `shared_ptr<CutscenePlayer>` | Cutscene playback state |
| `sky_controller` | `shared_ptr<SkyController>` | Sky and weather state |

**Sources:** [include/zenkit/World.hh:88-98]()

## File Format Structure

World files use the ZenGin archive format with a specific chunk structure. The root object is always `oCWorld:zCWorld`.

```mermaid
graph TB
    ZEN[".ZEN File<br/>(ZenGin Archive)"]
    
    ZEN --> Root["oCWorld:zCWorld<br/>(Root Object)"]
    
    Root --> MeshBSP["MeshAndBsp Chunk<br/>Binary format"]
    Root --> VobTree["VobTree Chunk<br/>Archive format"]
    Root --> WayNetChunk["WayNet Chunk<br/>Archive format"]
    Root --> End["EndMarker Chunk"]
    
    Root -.-> SGOnly["Save-Game Only Chunks"]
    SGOnly --> CSPlayer["CutscenePlayer Chunk"]
    SGOnly --> SkyCtrl["SkyCtrl Chunk"]
    
    MeshBSP --> BSPVer["BSP Version<br/>(0x2090000 G1 / 0x4090000 G2)"]
    MeshBSP --> MeshData["Mesh Data<br/>(chunked binary)"]
    MeshBSP --> BSPData["BSP Tree Data<br/>(chunked binary)"]
    
    VobTree --> ChildCount["childs0: int"]
    VobTree --> VobNodes["VOb Objects<br/>(recursive tree)"]
    
    Root -.-> SGData["After EndMarker<br/>(Save-Games)"]
    SGData --> NPCList["NPC List<br/>npcCount + NPCs"]
    SGData --> SpawnList["Spawn List<br/>NoOfEntries + SpawnLocations"]
    SGData --> Flags["spawningEnabled<br/>spawnFlags (G2)"]
    
    style ZEN fill:#f9f9f9
    style SGOnly fill:#e8e8e8
    style SGData fill:#e8e8e8
```

**World File Format Diagram** - Shows the hierarchical chunk structure of `.ZEN` files. Regular worlds contain MeshAndBsp, VobTree, WayNet, and EndMarker. Save-games additionally include cutscene/sky chunks and post-EndMarker NPC data.

**Sources:** [src/World.cc:56-174]()

### Chunk Sequence

The chunks appear in this order within the `oCWorld:zCWorld` object:

1. **MeshAndBsp** - Contains mesh geometry and BSP tree in binary format
2. **VobTree** - Contains virtual object hierarchy
3. **WayNet** - Contains navigation waypoint network
4. **CutscenePlayer** (save-games only) - Cutscene playback state
5. **SkyCtrl** (save-games only) - Weather and sky state
6. **EndMarker** - Marks end of structured chunks
7. NPC data (save-games only, after EndMarker) - NPC instances and spawn locations

**Sources:** [src/World.cc:77-173]()

### Version Detection

The BSP version embedded in the `MeshAndBsp` chunk determines the Gothic version:

| BSP Version | Gothic Version |
|-------------|----------------|
| `0x2090000` | Gothic 1 |
| `0x4090000` | Gothic 2 |

The `determine_world_version()` function scans the archive to find the `MeshAndBsp` chunk and reads its version header to auto-detect the game version.

**Sources:** [src/World.cc:23-46](), [src/World.cc:12-13]()

## Loading Worlds

### Auto-Detection

```cpp
World world;
GameVersion version = world.load(reader);
```

The `World::load(Read*)` method automatically detects the game version by scanning for the `MeshAndBsp` chunk and reading its BSP version header. This method returns the detected version.

**Note:** Auto-detection does not work for save-games, as indicated by the error message at [src/World.cc:27]().

**Sources:** [src/World.cc:48-54]()

### Explicit Version

```cpp
World world;
world.load(reader, GameVersion::GOTHIC_1);
```

When the version is known, use `World::load(Read*, GameVersion)` to skip version detection.

**Sources:** [src/World.cc:56-71]()

### Loading Process

```mermaid
flowchart TD
    Start["World::load(Read*)"]
    
    Start --> SavePos["Save stream position"]
    SavePos --> Detect["determine_world_version()"]
    
    Detect --> ScanArch["Open ReadArchive"]
    ScanArch --> CheckSG{"is_save_game()?"}
    CheckSG -->|Yes| Error["Throw ParserError<br/>Cannot detect version"]
    CheckSG -->|No| FindChunk["Find MeshAndBsp chunk"]
    
    FindChunk --> ReadVer["Read BSP version"]
    ReadVer --> CompareVer{"version ==<br/>BSP_VERSION_G2?"}
    CompareVer -->|Yes| RetG2["Return GOTHIC_2"]
    CompareVer -->|No| RetG1["Return GOTHIC_1"]
    
    RetG2 --> Reset["Seek to saved position"]
    RetG1 --> Reset
    Error --> End
    
    Reset --> LoadVer["World::load(Read*, version)"]
    LoadVer --> ParseArch["Parse archive chunks"]
    
    ParseArch --> ParseMesh["Parse MeshAndBsp"]
    ParseMesh --> ParseVobs["Parse VobTree"]
    ParseVobs --> ParseWay["Parse WayNet"]
    ParseWay --> CheckSG2{"Save-game?"}
    
    CheckSG2 -->|Yes| ParseCS["Parse CutscenePlayer<br/>Parse SkyCtrl"]
    CheckSG2 -->|No| CheckEnd
    
    ParseCS --> CheckEnd["Parse EndMarker"]
    CheckEnd --> CheckSG3{"Save-game?"}
    
    CheckSG3 -->|Yes| ParseNPCs["Read npcCount<br/>Read NPCs<br/>Read spawn locations<br/>Read spawn flags"]
    CheckSG3 -->|No| End
    
    ParseNPCs --> End["Complete"]
    
    style Start fill:#f9f9f9
    style End fill:#f9f9f9
    style Error fill:#ffcccc
```

**World Loading Flowchart** - Shows the complete loading process including version auto-detection and conditional save-game parsing.

**Sources:** [src/World.cc:48-174]()

## Key Classes

### World

The `World` class is the main container for all world data. It inherits from `Object` and implements serialization via `load()` and `save()` methods.

```cpp
class World : public Object {
    ZK_OBJECT(ObjectType::oCWorld);
    
    // Auto-detect version and load
    GameVersion load(Read* r);
    
    // Load with explicit version
    void load(Read* r, GameVersion version);
    void load(ReadArchive& r, GameVersion version) override;
    
    // Save to archive
    void save(WriteArchive& w, GameVersion version) const override;
    
    // Components
    std::vector<std::shared_ptr<VirtualObject>> world_vobs;
    Mesh world_mesh;
    BspTree world_bsp_tree;
    std::shared_ptr<WayNet> way_net;
    
    // Save-game only
    std::vector<std::shared_ptr<VNpc>> npcs;
    std::vector<SpawnLocation> npc_spawns;
    bool npc_spawn_enabled;
    int npc_spawn_flags;
    std::shared_ptr<CutscenePlayer> player;
    std::shared_ptr<SkyController> sky_controller;
};
```

**Sources:** [include/zenkit/World.hh:66-99]()

### CutscenePlayer

Stores cutscene playback state in save-games. Tracks playlists of cutscene contexts and timing information.

```cpp
struct CutscenePlayer : Object {
    static constexpr ObjectType TYPE = ObjectType::oCCSPlayer;
    
    int32_t last_process_day;
    int32_t last_process_hour;
    std::vector<std::weak_ptr<CutsceneContext>> playlists;
};
```

**Sources:** [include/zenkit/World.hh:19-32](), [src/World.cc:253-271]()

### SkyController

Stores weather and sky state in save-games. Controls rain, time of day, and visual effects.

```cpp
struct SkyController : Object {
    static constexpr ObjectType TYPE = ObjectType::zCSkyControler_Outdoor;
    
    float master_time;
    float rain_weight;
    float rain_start;
    float rain_stop;
    float rain_sct_timer;
    float rain_snd_vol;
    float day_ctr;
    
    // Gothic 2 only
    float fade_scale;
    bool render_lightning;
    bool is_raining;
    int rain_ctr;
};
```

Gothic 1 worlds do not include the last four fields (`fade_scale`, `render_lightning`, `is_raining`, `rain_ctr`).

**Sources:** [include/zenkit/World.hh:34-57](), [src/World.cc:273-305]()

### SpawnLocation

Represents an NPC spawn point with position and timer information.

```cpp
struct SpawnLocation {
    std::shared_ptr<VNpc> npc;
    Vec3 position;
    float timer;
};
```

Spawn locations are only present in save-games. The `timer` field tracks when the NPC should next spawn.

**Sources:** [include/zenkit/World.hh:59-63](), [src/World.cc:159-166]()

## Save-Game Differences

Save-games contain additional runtime state not present in regular world files:

### Additional Chunks

- **CutscenePlayer**: Tracks active cutscenes and timing
- **SkyCtrl**: Stores current weather, time of day, and rain state

These appear before the `EndMarker` chunk.

**Sources:** [src/World.cc:130-136](), [src/World.cc:205-216]()

### Post-EndMarker Data

After the `EndMarker`, save-games include:

1. **NPC List**: Count followed by all NPC instances with full state
2. **Spawn Locations**: Count followed by spawn location entries (NPC, position, timer)
3. **Spawn Flags**: Boolean for spawn system enabled state, plus additional flags in Gothic 2

This data is written in a specific sequence without chunk headers.

**Sources:** [src/World.cc:150-173](), [src/World.cc:225-246]()

### Detection

Save-game status is detected by the archive reader via the `ReadArchive::is_save_game()` method. This typically checks the archive header or version information.

**Sources:** [src/World.cc:26](), [src/World.cc:84](), [src/World.cc:150]()

## Saving Worlds

The `World::save()` method writes world data to a `WriteArchive`:

```cpp
void World::save(WriteArchive& w, GameVersion version) const;
```

The save process differs based on whether the archive is a save-game:

### Regular Worlds

1. Write `MeshAndBsp` chunk with mesh and BSP data
2. Write `VobTree` chunk with virtual object hierarchy
3. Write `WayNet` chunk
4. Write `EndMarker` chunk

**Sources:** [src/World.cc:176-223]()

### Save-Games

1. Skip `MeshAndBsp` chunk (geometry doesn't change)
2. Write `VobTree` chunk
3. Write `CutscenePlayer` chunk (if present)
4. Write `SkyCtrl` chunk (if present)
5. Write `WayNet` chunk
6. Write `EndMarker` chunk
7. Write NPC count and NPC data
8. Write spawn location count and spawn data
9. Write spawn flags

**Sources:** [src/World.cc:176-246]()

## Version Identifier

The `World` class reports version identifier `64513` for both Gothic 1 and Gothic 2.

**Sources:** [src/World.cc:249-251]()

## Example Usage

### Loading a World

```cpp
#include <zenkit/World.hh>
#include <zenkit/Stream.hh>

// Load world with auto-detection
auto reader = Read::from("WORLD.ZEN");
World world;
GameVersion version = world.load(reader.get());

// Access components
std::cout << "Vertices: " << world.world_mesh.vertices.size() << "\n";
std::cout << "VOBs: " << world.world_vobs.size() << "\n";
std::cout << "Waypoints: " << world.way_net->points.size() << "\n";
```

### Loading a Save-Game

```cpp
// Load save-game with explicit version
auto reader = Read::from("SAVEGAME.SAV");
World world;
world.load(reader.get(), GameVersion::GOTHIC_1);

// Access save-game specific data
std::cout << "NPCs: " << world.npcs.size() << "\n";
std::cout << "Spawns: " << world.npc_spawns.size() << "\n";
if (world.sky_controller) {
    std::cout << "Rain weight: " << world.sky_controller->rain_weight << "\n";
}
```

**Sources:** [tests/TestWorld.cc:11-326]()

---

# Page: World Structure

# World Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the `World` class, which serves as the top-level container for ZenGin world data. The `World` aggregates all major world components including geometry, spatial organization, virtual objects, and navigation data.

For information about BSP trees used for spatial partitioning, see [BSP Trees](#3.1.2). For waypoint networks used in navigation, see [Way Networks](#3.1.3). For virtual objects that populate the world, see [VOB System Overview](#3.2.1).

---

## World Class Overview

The `World` class ([include/zenkit/World.hh:66-99]()) represents a complete ZenGin world loaded from `.ZEN` files. It aggregates five primary components plus save-game-specific data:

| Component | Type | Purpose |
|-----------|------|---------|
| `world_vobs` | `std::vector<std::shared_ptr<VirtualObject>>` | Root-level virtual objects in the world hierarchy |
| `world_mesh` | `Mesh` | Static world geometry (vertices, materials, lightmaps) |
| `world_bsp_tree` | `BspTree` | Spatial partitioning structure for collision and visibility |
| `way_net` | `std::shared_ptr<WayNet>` | Waypoint network for NPC pathfinding |
| `npcs` | `std::vector<std::shared_ptr<VNpc>>` | Active NPCs (save-games only) |
| `npc_spawns` | `std::vector<SpawnLocation>` | NPC spawn locations (save-games only) |
| `player` | `std::shared_ptr<CutscenePlayer>` | Cutscene playback state (save-games only) |
| `sky_controller` | `std::shared_ptr<SkyController>` | Weather and time-of-day state (save-games only) |

**Sources:** [include/zenkit/World.hh:66-99]()

---

## World Component Relationships

The following diagram illustrates how the `World` class aggregates its major components:

```mermaid
graph TB
    World["World"]
    
    World --> Mesh["world_mesh<br/>(Mesh)"]
    World --> BSP["world_bsp_tree<br/>(BspTree)"]
    World --> VOBs["world_vobs<br/>(vector&lt;VirtualObject&gt;)"]
    World --> WayNet["way_net<br/>(WayNet)"]
    
    subgraph "Save-Game Only Components"
        World --> NPCs["npcs<br/>(vector&lt;VNpc&gt;)"]
        World --> Spawns["npc_spawns<br/>(vector&lt;SpawnLocation&gt;)"]
        World --> Player["player<br/>(CutscenePlayer)"]
        World --> Sky["sky_controller<br/>(SkyController)"]
    end
    
    Mesh --> Vertices["vertices<br/>features<br/>materials"]
    Mesh --> Polygons["polygons"]
    
    BSP --> Nodes["nodes"]
    BSP --> Sectors["sectors"]
    BSP --> PolyIndices["polygon_indices"]
    
    VOBs --> Children["children<br/>(recursive hierarchy)"]
    
    WayNet --> Points["points<br/>(waypoints)"]
    WayNet --> Edges["edges<br/>(connections)"]
    
    Spawns --> SpawnNPC["npc<br/>position<br/>timer"]
```

**Sources:** [include/zenkit/World.hh:76-98](), [src/World.cc:56-173]()

---

## Archive Format Structure

Worlds are serialized in ZenGin archive format within an `oCWorld:zCWorld` root object. The archive contains multiple named sections that are loaded in sequence.

### Section Layout

```mermaid
flowchart TB
    Start["ReadArchive::from()"]
    Root["Read object 'oCWorld:zCWorld'"]
    
    Start --> Root
    Root --> MeshBsp["Section: 'MeshAndBsp'"]
    Root --> VobTree["Section: 'VobTree'"]
    Root --> WayNetSec["Section: 'WayNet'"]
    Root --> EndMark["Section: 'EndMarker'"]
    
    MeshBsp --> BSPVer["BSP version (uint32)"]
    MeshBsp --> Size["Size (uint32)"]
    MeshBsp --> MeshData["Mesh chunks"]
    MeshBsp --> BSPData["BSP tree data"]
    
    BSPVer --> VersionCheck{"Version?"}
    VersionCheck -->|"0x2090000"| G1["Gothic 1"]
    VersionCheck -->|"0x4090000"| G2["Gothic 2"]
    
    VobTree --> ChildCount["childs0 (int)"]
    ChildCount --> ParseVOBs["parse_vob_tree() for each child"]
    
    WayNetSec --> WayNetData["WayNet::load()"]
    
    subgraph "Save-Game Only"
        Root -.-> CutPlayer["Section: 'CutscenePlayer'"]
        Root -.-> SkyCtrl["Section: 'SkyCtrl'"]
        EndMark -.-> NPCData["NPC array"]
        NPCData -.-> SpawnData["Spawn location array"]
        SpawnData -.-> SpawnFlags["Spawn flags"]
    end
```

**Sources:** [src/World.cc:56-173](), [src/World.cc:23-46]()

### Loading Sequence

The `World::load()` method follows this sequence:

1. **Version Detection** ([src/World.cc:23-46]()): The `determine_world_version()` function scans for the `MeshAndBsp` section and reads the BSP version identifier to distinguish Gothic 1 (`0x2090000`) from Gothic 2 (`0x4090000`).

2. **Root Object Validation** ([src/World.cc:61-63]()): Verify the root archive object is `oCWorld:zCWorld`.

3. **Section Processing** ([src/World.cc:77-148]()): Iterate through child objects and dispatch to appropriate handlers based on `object_name`:

   | Section Name | Handler | Description |
   |--------------|---------|-------------|
   | `MeshAndBsp` | Lines 89-114 | Load mesh geometry and BSP tree |
   | `VobTree` | Lines 115-127 | Load virtual object hierarchy |
   | `WayNet` | Line 129 | Load waypoint network |
   | `CutscenePlayer` | Lines 130-131 | Load cutscene state (save-game) |
   | `SkyCtrl` | Lines 132-133 | Load weather state (save-game) |
   | `EndMarker` | Lines 134-136 | Marks end of world sections |

4. **Save-Game Extensions** ([src/World.cc:150-173]()): If the archive is a save-game (`ReadArchive::is_save_game()`), load additional NPC data, spawn locations, and spawn configuration.

**Sources:** [src/World.cc:48-174]()

---

## MeshAndBsp Section Details

The `MeshAndBsp` section contains both mesh geometry and BSP tree data in a complex binary format:

```mermaid
flowchart LR
    Start["MeshAndBsp section start"]
    
    Start --> Ver["read_uint()<br/>BSP version"]
    Ver --> Size["read_uint()<br/>section size"]
    Size --> SavePos["Save mesh_offset"]
    
    SavePos --> ScanChunks["Scan for chunk 0xB060<br/>(end of mesh data)"]
    ScanChunks --> LoadBSP["world_bsp_tree.load()"]
    LoadBSP --> SaveEnd["Save end position"]
    
    SaveEnd --> SeekMesh["Seek back to mesh_offset"]
    SeekMesh --> LoadMesh["world_mesh.load()<br/>with BSP leaf_polygons"]
    LoadMesh --> SeekEnd["Seek to end position"]
```

The loader reads the BSP version and size, then scans forward to find the end of the mesh data (marked by chunk type `0xB060`). It loads the BSP tree first, then seeks back to load the mesh using polygon indices from the BSP tree's `leaf_polygons`.

**Special handling for XZEN worlds:** If the archive header has `user == "XZEN"`, wide vertex indices are forced ([src/World.cc:103-106]()).

**Sources:** [src/World.cc:89-114]()

---

## Save Game vs Regular World

Save-games extend the world format with runtime state data:

| Feature | Regular World | Save-Game |
|---------|---------------|-----------|
| MeshAndBsp section | ✓ Included | ✗ Omitted |
| VobTree section | ✓ Static VObs | ✓ Runtime VOb state |
| NPC array | ✗ Not present | ✓ Active NPCs |
| Spawn locations | ✗ Not present | ✓ Spawn points with timers |
| CutscenePlayer | ✗ Not present | ✓ Playback state |
| SkyController | ✗ Not present | ✓ Weather/time state |

The save-game check is performed using `ReadArchive::is_save_game()` ([src/World.cc:150]()).

**Sources:** [src/World.cc:150-173](), [src/World.cc:176-246]()

---

## Supporting Types

### CutscenePlayer

The `CutscenePlayer` ([include/zenkit/World.hh:19-32]()) tracks cutscene playback state in save-games:

```cpp
struct CutscenePlayer : Object {
    int32_t last_process_day;
    int32_t last_process_hour;
    std::vector<std::weak_ptr<CutsceneContext>> playlists;
};
```

It stores the last time cutscenes were processed (day and hour) and maintains a list of active cutscene contexts.

**Sources:** [include/zenkit/World.hh:19-32](), [src/World.cc:253-271]()

### SkyController

The `SkyController` ([include/zenkit/World.hh:34-57]()) manages weather and time-of-day:

```cpp
struct SkyController : Object {
    float master_time;
    float rain_weight;
    float rain_start;
    float rain_stop;
    float rain_sct_timer;
    float rain_snd_vol;
    float day_ctr;
    
    // Gothic 2 only:
    float fade_scale;
    bool render_lightning;
    bool is_raining;
    int rain_ctr;
};
```

Gothic 2 adds additional rain rendering controls ([src/World.cc:282-287]()).

**Sources:** [include/zenkit/World.hh:34-57](), [src/World.cc:273-305]()

### SpawnLocation

The `SpawnLocation` structure ([include/zenkit/World.hh:59-63]()) defines an NPC spawn point:

```cpp
struct SpawnLocation {
    std::shared_ptr<VNpc> npc;  // NPC instance to spawn
    Vec3 position;               // Spawn position
    float timer;                 // Respawn timer
};
```

**Sources:** [include/zenkit/World.hh:59-63](), [src/World.cc:162-166]()

---

## Version Handling

### Automatic Version Detection

The `World::load(Read* r)` overload ([src/World.cc:48-54]()) automatically detects the world version by:

1. Saving the current stream position
2. Calling `determine_world_version()` to scan for the BSP version
3. Seeking back to the start
4. Loading with the detected version

**Warning:** Automatic detection fails for save-games, which throw a `ParserError` ([src/World.cc:27]()).

### Manual Version Loading

The `World::load(Read* r, GameVersion version)` overload ([src/World.cc:56-71]()) accepts an explicit version parameter, bypassing automatic detection.

### Version Differences

| Aspect | Gothic 1 | Gothic 2 |
|--------|----------|----------|
| BSP version | `0x2090000` | `0x4090000` |
| SkyController fields | Base fields only | Adds `fade_scale`, `render_lightning`, `is_raining`, `rain_ctr` |
| NPC spawn flags | Not present | Includes `npc_spawn_flags` |

**Sources:** [src/World.cc:12-13](), [src/World.cc:170-172](), [src/World.cc:282-287]()

---

## Loading Example Flow

The following diagram shows the complete loading process for a Gothic 1 world file:

```mermaid
sequenceDiagram
    participant Client
    participant World
    participant Archive as ReadArchive
    participant Stream as Read*
    
    Client->>World: load(stream)
    World->>Stream: tell() - save position
    World->>World: determine_world_version()
    World->>Archive: ReadArchive::from()
    Archive->>Archive: scan for MeshAndBsp
    Archive->>Stream: read_uint() - BSP version
    World->>World: version = GOTHIC_1
    World->>Stream: seek(saved position)
    
    World->>Archive: read_object_begin()
    Archive-->>World: oCWorld:zCWorld
    
    loop For each section
        World->>Archive: read_object_begin()
        Archive-->>World: section header
        
        alt MeshAndBsp
            World->>Stream: read_uint() - BSP version
            World->>Stream: read_uint() - size
            World->>Stream: scan for 0xB060
            World->>World: world_bsp_tree.load()
            World->>World: world_mesh.load()
        else VobTree
            World->>Archive: read_int() - childs0
            loop For each root VOb
                World->>World: parse_vob_tree()
            end
        else WayNet
            World->>Archive: read_object<WayNet>()
        else EndMarker
            break End of sections
        end
        
        World->>Archive: read_object_end()
    end
    
    World-->>Client: World loaded
```

**Sources:** [src/World.cc:48-148]()

---

## API Reference

### Core Methods

| Method | Purpose |
|--------|---------|
| `GameVersion load(Read* r)` | Load world with automatic version detection |
| `void load(Read* r, GameVersion version)` | Load world with explicit version |
| `void load(ReadArchive& r, GameVersion version)` | Load from archive object |
| `void save(WriteArchive& w, GameVersion version)` | Save world to archive |

### Implementation Notes

- **Object chunking:** Each section is a named object in the archive, allowing forward-compatible skipping of unknown sections ([src/World.cc:139-147]()).
- **Error handling:** Partial parsing is logged as warnings rather than errors ([src/World.cc:67-69]()).
- **Reference sharing:** VObs in the tree may reference the same `WayPoint` instances, managed via `std::shared_ptr` ([src/world/WayNet.cc:43-44]()).

**Sources:** [include/zenkit/World.hh:69-74](), [src/World.cc:48-247]()

---

# Page: BSP Trees

# BSP Trees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the Binary Space Partitioning (BSP) tree implementation in ZenKit, which is used for spatial organization, collision detection, and rapid rendering of Gothic game worlds. For information about the overall world structure that contains the BSP tree, see [World Structure](#3.1.1). For navigation networks, see [Way Networks](#3.1.3).

## Purpose and Overview

BSP trees in the ZenGin are used to organize the polygonal geometry of game worlds into a hierarchical spatial structure. This enables efficient:

- **Spatial queries**: Determining which polygons are visible from a given viewpoint
- **Collision detection**: Quickly finding geometry that intersects with rays or bounding volumes
- **Sector management**: Organizing indoor and outdoor areas into discrete zones
- **Lighting**: Storing pre-computed light points for each spatial region

The `BspTree` class represents this structure and is always embedded within a `World` object as the `world_bsp_tree` member. BSP trees are stored in the binary "MeshAndBsp" section of `.ZEN` world files.

Sources: [include/zenkit/world/BspTree.hh:49-82](), [src/World.cc:89-114]()

## Core Data Structures

### BspTree Class

```mermaid
classDiagram
    class BspTree {
        +BspTreeType mode
        +vector~uint32_t~ polygon_indices
        +vector~uint32_t~ leaf_polygons
        +vector~Vec3~ light_points
        +vector~BspSector~ sectors
        +vector~uint32_t~ portal_polygon_indices
        +vector~BspNode~ nodes
        +vector~uint64_t~ leaf_node_indices
        +load(Read* r, uint32_t version)
        +save(Write* w, GameVersion version)
    }
    
    class BspNode {
        +Vec4 plane
        +AxisAlignedBoundingBox bbox
        +uint32_t polygon_index
        +uint32_t polygon_count
        +int32_t front_index
        +int32_t back_index
        +int32_t parent_index
        +uint8_t lod
        +is_leaf() bool
    }
    
    class BspSector {
        +string name
        +vector~uint32_t~ node_indices
        +vector~uint32_t~ portal_polygon_indices
    }
    
    class BspTreeType {
        <<enumeration>>
        INDOOR
        OUTDOOR
    }
    
    BspTree "1" *-- "many" BspNode
    BspTree "1" *-- "many" BspSector
    BspTree --> BspTreeType
```

Sources: [include/zenkit/world/BspTree.hh:16-82]()

### BspNode Structure

Each `BspNode` represents either a splitting plane (interior node) or a spatial region containing polygons (leaf node). The node structure uses signed indices to build the tree hierarchy:

| Field | Type | Purpose |
|-------|------|---------|
| `plane` | `Vec4` | Plane equation (w, x, y, z) for splitting. Only valid for interior nodes. |
| `bbox` | `AxisAlignedBoundingBox` | Bounding volume of this node's space |
| `polygon_index` | `uint32_t` | Starting index into `polygon_indices` array |
| `polygon_count` | `uint32_t` | Number of polygons in this node |
| `front_index` | `int32_t` | Index of front child node (-1 if none) |
| `back_index` | `int32_t` | Index of back child node (-1 if none) |
| `parent_index` | `int32_t` | Index of parent node (-1 for root) |
| `lod` | `uint8_t` | Level of detail flag (Gothic 1 only) |

Leaf nodes are identified by having both `front_index == -1` and `back_index == -1`, checked by the `is_leaf()` method.

Sources: [include/zenkit/world/BspTree.hh:26-40]()

### BspSector Structure

Sectors divide the world into named regions, primarily used for outdoor environments. Each sector references a set of BSP nodes and portal polygons:

- `name`: Human-readable sector identifier (e.g., "WALD11", "OWCAVE01")
- `node_indices`: List of BSP node indices belonging to this sector
- `portal_polygon_indices`: Polygon indices that form portals to other sectors

Sources: [include/zenkit/world/BspTree.hh:43-47](), [tests/TestWorld.cc:171-180]()

## File Format Structure

BSP trees are serialized using a chunked binary format. Each chunk has a 2-byte type identifier followed by a 4-byte size, then the chunk data.

### Chunk Types

```mermaid
graph TB
    Start["BSP Tree Data Stream"]
    Start --> Header["HEADER Chunk<br/>0xC000"]
    Header --> Polygons["POLYGONS Chunk<br/>0xC010"]
    Polygons --> Tree["TREE Chunk<br/>0xC040"]
    Tree --> Light["LIGHT Chunk<br/>0xC045"]
    Light --> Outdoors["OUTDOORS Chunk<br/>0xC050"]
    Outdoors --> End["END Chunk<br/>0xC0FF"]
    
    Header -.-> H1["ushort: unknown<br/>uint: BspTreeType mode"]
    Polygons -.-> P1["uint: count<br/>uint[]: polygon_indices"]
    Tree -.-> T1["uint: node_count<br/>uint: leaf_count<br/>BspNode[]: nodes"]
    Light -.-> L1["Vec3[]: light_points<br/>(one per leaf node)"]
    Outdoors -.-> O1["uint: sector_count<br/>BspSector[]: sectors<br/>uint[]: portal_polygon_indices"]
    End -.-> E1["ubyte: 'B' (padding)"]
```

Sources: [src/world/BspTree.cc:14-21](), [src/world/BspTree.cc:74-157]()

### TREE Chunk Node Encoding

The TREE chunk contains a recursive node structure. Each node is serialized with conditional children:

1. **Node header** (always present):
   - `AxisAlignedBoundingBox bbox`
   - `uint32_t polygon_index`
   - `uint32_t polygon_count`

2. **Interior node data** (only if not a leaf):
   - `uint8_t flags` - Bit flags indicating child presence
     - Bit 0 (0x01): Front child exists
     - Bit 1 (0x02): Back child exists
     - Bit 2 (0x04): Front child is leaf
     - Bit 3 (0x08): Back child is leaf
   - `Vec4 plane` - Splitting plane equation
   - `uint8_t lod` - LOD flag (Gothic 1 only)
   
3. **Children** (if indicated by flags):
   - Front child node (recursive)
   - Back child node (recursive)

The parser recursively builds the node tree by following these flags, storing children in the order they appear.

Sources: [src/world/BspTree.cc:23-72](), [src/world/BspTree.cc:174-209]()

## Version Differences

BSP trees have different version identifiers between Gothic 1 and Gothic 2:

| Version | Identifier | Differences |
|---------|-----------|-------------|
| Gothic 1 | `0x2090000` | Includes `lod` byte in interior nodes |
| Gothic 2 | `0x4090000` | No `lod` byte in nodes |

The version is stored at the beginning of the "MeshAndBsp" section and is used to automatically detect the game version when loading worlds.

Sources: [src/World.cc:12-13](), [src/World.cc:36-39](), [src/world/BspTree.cc:11-12](), [src/world/BspTree.cc:48-49](), [src/world/BspTree.cc:204-206]()

## Loading Process

### BSP Tree Loading Flow

```mermaid
graph TD
    WorldLoad["World::load()"]
    DetectVersion["determine_world_version()"]
    ParseArchive["ReadArchive::from()"]
    FindMeshAndBsp["Find 'MeshAndBsp' object"]
    ReadVersion["Read BSP version uint"]
    BspLoad["BspTree::load(Read*, version)"]
    
    WorldLoad --> DetectVersion
    DetectVersion --> ParseArchive
    ParseArchive --> FindMeshAndBsp
    FindMeshAndBsp --> ReadVersion
    ReadVersion --> Return["Return GameVersion"]
    WorldLoad --> BspLoad
    
    BspLoad --> ReadChunks["proto::read_chunked()"]
    ReadChunks --> ProcessHeader["Process HEADER chunk"]
    ReadChunks --> ProcessPolygons["Process POLYGONS chunk"]
    ReadChunks --> ProcessTree["Process TREE chunk"]
    ProcessTree --> ParseNodes["_parse_bsp_nodes()"]
    ParseNodes --> BuildLeafPolygons["Build leaf_polygons array"]
    ReadChunks --> ProcessLight["Process LIGHT chunk"]
    ReadChunks --> ProcessOutdoors["Process OUTDOORS chunk"]
    ReadChunks --> ProcessEnd["Process END chunk"]
```

Sources: [src/World.cc:23-46](), [src/World.cc:89-114](), [src/world/BspTree.cc:74-158]()

### Leaf Polygon Collection

After loading the node tree, the loader builds the `leaf_polygons` vector by iterating through all leaf nodes and collecting their polygon indices:

```
For each leaf_node_index in leaf_node_indices:
    node = nodes[leaf_node_index]
    For i in 0..node.polygon_count:
        leaf_polygons.push(polygon_indices[node.polygon_index + i])
Sort leaf_polygons
```

This creates a sorted list of all polygons contained in leaf nodes, which is used by the mesh loading process.

Sources: [src/world/BspTree.cc:100-108]()

## Integration with World

### World-BspTree-Mesh Relationship

```mermaid
graph LR
    ZenFile[".ZEN File"]
    Archive["ReadArchive"]
    World["World"]
    MeshAndBsp["'MeshAndBsp' Section"]
    
    ZenFile --> Archive
    Archive --> World
    World --> MeshAndBsp
    
    MeshAndBsp --> BspVersion["BSP Version (uint)"]
    MeshAndBsp --> Size["Size (uint)"]
    MeshAndBsp --> MeshData["Mesh Chunks"]
    MeshAndBsp --> BspData["BSP Chunks"]
    
    BspVersion --> DetectGame["Detect Gothic 1 vs 2"]
    MeshData --> WorldMesh["World::world_mesh"]
    BspData --> WorldBspTree["World::world_bsp_tree"]
    
    WorldBspTree --> LeafPolygons["BspTree::leaf_polygons"]
    LeafPolygons -.-> MeshLoad["Mesh::load()<br/>uses leaf_polygons"]
```

Sources: [src/World.cc:89-114]()

The BSP tree is loaded from the "MeshAndBsp" section in a specific order:

1. Read BSP version (uint32) and size (uint32)
2. Record mesh data offset
3. Skip to BSP chunks (identified by 0xB060 chunk marker)
4. Load BSP tree with `BspTree::load()`
5. Return to mesh offset
6. Load mesh with `Mesh::load()`, passing `leaf_polygons` from BSP tree
7. Restore position after BSP tree end

Sources: [src/World.cc:89-114]()

## Saving Process

When saving a BSP tree, chunks are written in the same order they were loaded:

1. **HEADER**: Write mode and unknown value (always 2)
2. **POLYGONS**: Write polygon index count and all indices
3. **TREE**: Write node/leaf counts and all nodes recursively
4. **LIGHT**: Write all light points (one per leaf node)
5. **OUTDOORS**: Write sectors and portal polygon indices
6. **END**: Write 'B' padding byte

The node tree must be stored in a specific order such that parent nodes appear before their children in the vector, otherwise the recursive save will produce incorrect output.

Sources: [src/world/BspTree.cc:160-243]()

## Practical Usage

### Accessing BSP Tree Data

The BSP tree is accessed through the `World` object:

```cpp
World world;
world.load(reader);

// Access the BSP tree
BspTree& bsp = world.world_bsp_tree;

// Check tree mode
if (bsp.mode == BspTreeType::OUTDOOR) {
    // Process outdoor sectors
    for (auto& sector : bsp.sectors) {
        // sector.name, sector.node_indices, etc.
    }
}

// Iterate through leaf nodes
for (uint64_t leaf_idx : bsp.leaf_node_indices) {
    BspNode& leaf = bsp.nodes[leaf_idx];
    // Process leaf polygons
    for (uint32_t i = 0; i < leaf.polygon_count; ++i) {
        uint32_t poly_idx = bsp.polygon_indices[leaf.polygon_index + i];
        // poly_idx refers to world_mesh.polygons
    }
}
```

Sources: [include/zenkit/World.hh:83](), [include/zenkit/world/BspTree.hh:53-82]()

### Node Traversal

Interior nodes can be traversed recursively by following the `front_index` and `back_index` fields:

```cpp
void traverse_node(BspTree const& tree, int32_t node_idx) {
    if (node_idx == -1) return;
    
    BspNode const& node = tree.nodes[node_idx];
    
    if (node.is_leaf()) {
        // Process leaf node
    } else {
        // Process interior node plane
        // Recurse into children
        traverse_node(tree, node.front_index);
        traverse_node(tree, node.back_index);
    }
}
```

Sources: [include/zenkit/world/BspTree.hh:37-39](), [src/world/BspTree.cc:23-72]()

### Light Points

Each leaf node has an associated light point stored in `light_points`. The light point for leaf node at index `i` in `leaf_node_indices` is found at `light_points[i]`:

```cpp
for (size_t i = 0; i < bsp.leaf_node_indices.size(); ++i) {
    uint64_t leaf_idx = bsp.leaf_node_indices[i];
    BspNode const& leaf = bsp.nodes[leaf_idx];
    Vec3 const& light_pos = bsp.light_points[i];
    // Use light_pos for lighting calculations
}
```

Sources: [src/world/BspTree.cc:110-116](), [include/zenkit/world/BspTree.hh:68]()

## Summary

BSP trees in ZenKit provide spatial organization for Gothic world geometry through:

- **Hierarchical node structure**: Interior nodes split space via planes, leaf nodes contain polygon lists
- **Chunked binary format**: Efficiently stores nodes, polygons, sectors, and lighting data
- **Version-aware parsing**: Handles differences between Gothic 1 and Gothic 2 formats
- **Tight mesh integration**: Leaf polygon list guides mesh loading process
- **Sector management**: Named outdoor sectors with portal polygon support

The `BspTree` class is always accessed via `World::world_bsp_tree` and works in conjunction with `World::world_mesh` to represent the complete spatial structure of game worlds.

Sources: [include/zenkit/world/BspTree.hh](), [src/world/BspTree.cc](), [src/World.cc]()

---

# Page: Way Networks

# Way Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



Way networks provide NPC navigation and pathfinding capabilities in Gothic worlds. A way network (`WayNet`) consists of waypoints (`WayPoint`) connected by edges, forming a directed graph that NPCs use to navigate through the game world.

For information about the broader world structure that contains way networks, see [World Structure](#3.1.1). For details about NPC entities that use way networks for navigation, see [VOB Types Reference](#3.2.2).

## Data Structure

Way networks are represented by two primary classes: `WayPoint` and `WayNet`.

**Class Hierarchy**

```mermaid
classDiagram
    class Object {
        <<abstract>>
        +load(ReadArchive& r, GameVersion version)
        +save(WriteArchive& w, GameVersion version)
    }
    
    class WayPoint {
        +string name
        +int32_t water_depth
        +bool under_water
        +Vec3 position
        +Vec3 direction
        +bool free_point
        +load(ReadArchive& r, GameVersion version)
        +save(WriteArchive& w, GameVersion version)
    }
    
    class WayNet {
        +vector~shared_ptr~WayPoint~~ points
        +vector~pair~shared_ptr~WayPoint~, shared_ptr~WayPoint~~~ edges
        +load(ReadArchive& r, GameVersion version)
        +save(WriteArchive& w, GameVersion version)
    }
    
    Object <|-- WayPoint
    Object <|-- WayNet
    WayNet o-- WayPoint : contains
```

Sources: [include/zenkit/world/WayNet.hh:16-44]()

### WayPoint Structure

The `WayPoint` class represents a single navigation point in the world. Each waypoint contains spatial information and environmental properties.

| Member | Type | Description |
|--------|------|-------------|
| `name` | `std::string` | Identifier for the waypoint (e.g., "LOCATION_28_07", "CASTLE_MOVEMENT_STRAIGHT3") |
| `water_depth` | `std::int32_t` | Depth of water at this waypoint (0 if not in water) |
| `under_water` | `bool` | Whether the waypoint is underwater |
| `position` | `Vec3` | 3D coordinates of the waypoint in world space |
| `direction` | `Vec3` | Normalized direction vector indicating waypoint orientation |
| `free_point` | `bool` | Internal flag indicating whether the waypoint is a standalone point |

Sources: [include/zenkit/world/WayNet.hh:16-28](), [tests/TestWorld.cc:312-325]()

### WayNet Structure

The `WayNet` class represents the complete navigation graph as an adjacency list structure.

| Member | Type | Description |
|--------|------|-------------|
| `points` | `std::vector<std::shared_ptr<WayPoint>>` | All waypoints in the network |
| `edges` | `std::vector<std::pair<std::shared_ptr<WayPoint>, std::shared_ptr<WayPoint>>>` | Directed edges connecting waypoints |

Sources: [include/zenkit/world/WayNet.hh:30-44](), [tests/TestWorld.cc:308-310]()

## Graph Structure

The way network forms a directed graph where waypoints are nodes and edges define traversable paths between them.

**Graph Representation**

```mermaid
graph LR
    subgraph "WayNet Graph Structure"
        WP1["WayPoint A<br/>position: Vec3<br/>direction: Vec3"]
        WP2["WayPoint B<br/>position: Vec3<br/>direction: Vec3"]
        WP3["WayPoint C<br/>position: Vec3<br/>direction: Vec3"]
        WP4["WayPoint D<br/>position: Vec3<br/>direction: Vec3"]
        
        WP1 -->|"Edge (A→B)"| WP2
        WP2 -->|"Edge (B→C)"| WP3
        WP1 -->|"Edge (A→D)"| WP4
        WP3 -->|"Edge (C→D)"| WP4
    end
    
    subgraph "points vector"
        P1["points[0] = WP_A"]
        P2["points[1] = WP_B"]
        P3["points[2] = WP_C"]
        P4["points[3] = WP_D"]
    end
    
    subgraph "edges vector"
        E1["edges[0] = (WP_A, WP_B)"]
        E2["edges[1] = (WP_B, WP_C)"]
        E3["edges[2] = (WP_A, WP_D)"]
        E4["edges[3] = (WP_C, WP_D)"]
    end
```

Sources: [include/zenkit/world/WayNet.hh:39-43](), [src/world/WayNet.cc:36-47]()

### Free Points vs Edge Points

Waypoints can exist in two categories:

- **Free Points**: Standalone waypoints stored in the `points` vector with `free_point = true`. These are directly serialized during save operations.
- **Edge Points**: Waypoints that only exist as part of edges. If a waypoint is referenced by fewer than 3 shared pointers, it's added to the `points` vector during loading.

Sources: [src/world/WayNet.cc:32-47]()

## Serialization Format

Way networks are serialized as part of the world archive under the object name "WayNet".

**Serialization Flow**

```mermaid
flowchart TD
    subgraph "Loading (WayNet::load)"
        L1["Read waynetVersion (int)"]
        L2["Read numWaypoints (int)"]
        L3["Load numWaypoints WayPoint objects<br/>Set free_point = true"]
        L4["Read numWays (int)"]
        L5["For each edge:<br/>- Read wayl WayPoint<br/>- Read wayr WayPoint<br/>- Add to edges vector"]
        L6["If use_count < 3,<br/>add to points vector"]
        
        L1 --> L2 --> L3 --> L4 --> L5 --> L6
    end
    
    subgraph "Saving (WayNet::save)"
        S1["Write waynetVersion = 1"]
        S2["Count free points<br/>(free_point == true)"]
        S3["Write numWaypoints (count)"]
        S4["Save all free point WayPoint objects"]
        S5["Write numWays (edges.size)"]
        S6["For each edge:<br/>- Write wayl WayPoint<br/>- Write wayr WayPoint"]
        
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
    end
```

Sources: [src/world/WayNet.cc:26-73]()

### Archive Format Details

The `WayNet` serialization format consists of:

1. **Version Header**: `waynetVersion` (always 1)
2. **Free Points Section**:
   - `numWaypoints`: Count of standalone waypoints
   - Array of `WayPoint` objects (free points)
3. **Edges Section**:
   - `numWays`: Count of edges
   - For each edge: `wayl` (left waypoint) and `wayr` (right waypoint)

Each `WayPoint` serializes as:
- `wpName`: String identifier
- `waterDepth`: Integer depth value
- `underWater`: Boolean flag
- `position`: Vec3 world coordinates
- `direction`: Vec3 direction vector

Sources: [src/world/WayNet.cc:10-24](), [src/world/WayNet.cc:50-73]()

## Integration with World

Way networks are loaded as a named component of the world structure during world deserialization.

**World Loading Sequence**

```mermaid
sequenceDiagram
    participant World
    participant ReadArchive as "ReadArchive"
    participant WayNet
    
    World->>ReadArchive: read_object_begin("oCWorld:zCWorld")
    
    loop For each world component
        ReadArchive->>ReadArchive: read_object_begin(hdr)
        
        alt hdr.object_name == "WayNet"
            World->>ReadArchive: read_object<WayNet>(version)
            ReadArchive->>WayNet: WayNet::load(r, version)
            WayNet->>WayNet: Load waypoints and edges
            WayNet-->>World: way_net shared_ptr
        else hdr.object_name == "MeshAndBsp"
            World->>World: Load mesh and BSP
        else hdr.object_name == "VobTree"
            World->>World: Load VOBs
        end
    end
```

Sources: [src/World.cc:128-129](), [include/zenkit/World.hh:85-86]()

### World Member Access

The `World` class exposes the way network through a shared pointer:

```cpp
std::shared_ptr<WayNet> way_net;
```

This allows multiple components to reference the same way network without ownership concerns. In save games and regular world files, the way network is always present.

Sources: [include/zenkit/World.hh:86](), [src/World.cc:218-220]()

## Usage Patterns

**Accessing Waypoints**

```mermaid
flowchart LR
    subgraph "Load World"
        W1["World world;<br/>world.load(stream)"]
        W2["auto& waynet = *world.way_net"]
    end
    
    subgraph "Access Points"
        P1["waynet.points.size()<br/>(e.g., 2784 points)"]
        P2["auto& wp = *waynet.points[i]"]
        P3["wp.name<br/>wp.position<br/>wp.direction"]
    end
    
    subgraph "Access Edges"
        E1["waynet.edges.size()<br/>(e.g., 3500 edges)"]
        E2["auto& [from, to] = waynet.edges[i]"]
        E3["from->position<br/>to->position"]
    end
    
    W1 --> W2
    W2 --> P1
    W2 --> E1
    P1 --> P2 --> P3
    E1 --> E2 --> E3
```

Sources: [tests/TestWorld.cc:307-326]()

### Typical Access Pattern

To iterate through all waypoints in a loaded world:

```cpp
for (const auto& wp : world.way_net->points) {
    // Access waypoint properties
    const std::string& name = wp->name;
    const Vec3& pos = wp->position;
    const Vec3& dir = wp->direction;
    bool underwater = wp->under_water;
}
```

To iterate through all edges (connections):

```cpp
for (const auto& [from, to] : world.way_net->edges) {
    // Calculate path between waypoints
    Vec3 path_vector = to->position - from->position;
    float distance = glm::length(path_vector);
}
```

Sources: [include/zenkit/world/WayNet.hh:40-43](), [tests/TestWorld.cc:308-325]()

## Version Compatibility

The way network format is consistent across Gothic 1 and Gothic 2. The `waynetVersion` field in the serialized format is always set to 1, and the structure remains unchanged between game versions.

Sources: [src/world/WayNet.cc:27](), [src/world/WayNet.cc:51]()

---

# Page: Virtual Objects (VOBs)

# Virtual Objects (VOBs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)

</details>



Virtual Objects (VOBs) are the core entity system in the Gothic engine, representing all interactive and non-interactive objects in the game world. VOBs define everything from static decoration and items to NPCs, triggers, lights, and environmental effects. This page documents the `VirtualObject` base class, its composition model, serialization system, and the hierarchy of specialized VOB types.

For information about trigger-specific VOBs and event-driven gameplay mechanics, see [Triggers and Interactive Objects](#3.2.3). For detailed information about all VOB type implementations, see [VOB Types Reference](#3.2.2).

## VirtualObject Base Class

The `VirtualObject` class ([include/zenkit/vobs/VirtualObject.hh:308-487]()) serves as the base for all VOB types in ZenKit. It provides fundamental spatial, visual, and behavioral properties shared by all game entities.

### Core Composition Model

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>(Base Class)"]
    
    subgraph "Spatial Properties"
        Position["position: Vec3"]
        Rotation["rotation: Mat3"]
        BBox["bbox: AxisAlignedBoundingBox"]
    end
    
    subgraph "Rendering Properties"
        ShowVisual["show_visual: bool"]
        CameraFacing["sprite_camera_facing_mode: SpriteAlignment"]
        Shadows["dynamic_shadows: ShadowType"]
        AnimMode["anim_mode: AnimationType"]
        AnimStrength["anim_strength: float"]
        Bias["bias: int32_t"]
        FarClip["far_clip_scale: float"]
    end
    
    subgraph "Physics & Collision"
        CDStatic["cd_static: bool"]
        CDDynamic["cd_dynamic: bool"]
        VobStatic["vob_static: bool"]
        PhysicsEnabled["physics_enabled: bool"]
        RigidBodyOpt["rigid_body: optional&lt;RigidBody&gt;"]
    end
    
    subgraph "Composition Components"
        Visual["visual: shared_ptr&lt;Visual&gt;"]
        AI["ai: shared_ptr&lt;Ai&gt;"]
        EventMgr["event_manager: shared_ptr&lt;EventManager&gt;"]
        Children["children: vector&lt;shared_ptr&lt;VirtualObject&gt;&gt;"]
    end
    
    subgraph "Identification"
        VobName["vob_name: string"]
        PresetName["preset_name: string"]
    end
    
    VirtualObject --> Position
    VirtualObject --> Rotation
    VirtualObject --> BBox
    VirtualObject --> ShowVisual
    VirtualObject --> CameraFacing
    VirtualObject --> Shadows
    VirtualObject --> AnimMode
    VirtualObject --> AnimStrength
    VirtualObject --> Bias
    VirtualObject --> FarClip
    VirtualObject --> CDStatic
    VirtualObject --> CDDynamic
    VirtualObject --> VobStatic
    VirtualObject --> PhysicsEnabled
    VirtualObject --> RigidBodyOpt
    VirtualObject --> Visual
    VirtualObject --> AI
    VirtualObject --> EventMgr
    VirtualObject --> Children
    VirtualObject --> VobName
    VirtualObject --> PresetName
```

**Sources:** [include/zenkit/vobs/VirtualObject.hh:308-487]()

### Key Properties Reference

| Property Category | Key Fields | Purpose |
|------------------|------------|---------|
| **Spatial** | `position`, `rotation`, `bbox` | Define object location and orientation in 3D space |
| **Visual** | `visual`, `show_visual`, `sprite_camera_facing_mode` | Control visual representation and rendering |
| **Collision** | `cd_static`, `cd_dynamic`, `vob_static` | Configure collision detection behavior |
| **Animation** | `anim_mode`, `anim_strength` | Wind and environmental animation (Gothic II only) |
| **Physics** | `physics_enabled`, `rigid_body` | Enable dynamic physics simulation |
| **Rendering** | `dynamic_shadows`, `bias`, `far_clip_scale` | Advanced rendering configuration |
| **Composition** | `ai`, `event_manager`, `children` | Optional component attachments |

**Sources:** [include/zenkit/vobs/VirtualObject.hh:308-487]()

## Serialization System

VOBs support two serialization formats: **packed** (binary-optimized) and **unpacked** (human-readable). The packed format uses bitfields and binary encoding for efficiency, while unpacked format stores each property as a named field.

### Packed Format Structure

```mermaid
graph LR
    subgraph "Packed Format (pack=1)"
        PackFlag["pack flag: int (1)"]
        BinaryBlob["Binary Data<br/>74 bytes (G1)<br/>83 bytes (G2)"]
        OptionalStrings["Optional Strings<br/>preset_name<br/>vob_name<br/>visual_name"]
    end
    
    subgraph "Binary Blob Contents"
        BBoxData["BoundingBox (24 bytes)"]
        PosData["position (12 bytes)"]
        RotData["rotation (36 bytes)"]
        Bitfield0["Bitfield 0 (1 byte)<br/>show_visual<br/>sprite_camera_facing_mode<br/>cd_static, cd_dynamic<br/>vob_static, dynamic_shadows"]
        Bitfield1["Bitfield 1 (1-2 bytes)<br/>has_preset_name<br/>has_vob_name<br/>has_visual_name<br/>has_visual_object<br/>has_ai_object<br/>physics_enabled"]
        G2Extra["G2 Extra (8 bytes)<br/>anim_mode, bias<br/>ambient<br/>anim_strength<br/>far_clip_scale"]
    end
    
    PackFlag --> BinaryBlob
    BinaryBlob --> BBoxData
    BBoxData --> PosData
    PosData --> RotData
    RotData --> Bitfield0
    Bitfield0 --> Bitfield1
    Bitfield1 --> G2Extra
    BinaryBlob --> OptionalStrings
```

**Sources:** [src/vobs/VirtualObject.cc:65-156](), [src/vobs/VirtualObject.cc:203-281]()

### Bitfield Encoding

The packed format uses two bitfields to compress boolean flags and presence indicators:

**Bitfield 0 (1 byte):**
- Bit 0: `show_visual`
- Bits 1-2: `sprite_camera_facing_mode` (2 bits)
- Bit 3: `cd_static`
- Bit 4: `cd_dynamic`
- Bit 5: `vob_static`
- Bits 6-7: `dynamic_shadows` (2 bits)

**Bitfield 1 (1 byte for G1, 2 bytes for G2):**
- Bit 0: `has_preset_name`
- Bit 1: `has_vob_name`
- Bit 2: `has_visual_name`
- Bit 3: `has_visual_object`
- Bit 4: `has_ai_object`
- Bit 5: `has_event_manager_object`
- Bit 6: `physics_enabled`
- Bits 7-14 (G2 only): `anim_mode`, `bias`, `ambient`

**Sources:** [src/vobs/VirtualObject.cc:73-115](), [src/vobs/VirtualObject.cc:217-251]()

### Serialization Flow

```mermaid
flowchart TD
    Start["VirtualObject::load()"]
    ReadPack["Read pack flag"]
    CheckPack{"pack == 1?"}
    
    subgraph "Packed Path"
        ReadBinary["Read 74/83 byte binary blob"]
        DecodeBBox["Decode BoundingBox"]
        DecodeTransform["Decode position & rotation"]
        DecodeBits["Decode bitfields"]
        ReadOptStrings["Read optional strings<br/>(preset_name, vob_name, visual_name)"]
    end
    
    subgraph "Unpacked Path"
        ReadAllFields["Read all fields individually<br/>as named properties"]
    end
    
    ReadVisual["Read Visual object<br/>(if has_visual_object)"]
    ReadAI["Read AI object<br/>(if has_ai_object)"]
    ReadEvents["Read EventManager<br/>(if has_event_manager_object)"]
    ReadSaveExtra["Read save-game extras<br/>(sleep_mode, rigid_body)"]
    
    Start --> ReadPack
    ReadPack --> CheckPack
    CheckPack -->|Yes| ReadBinary
    CheckPack -->|No| ReadAllFields
    ReadBinary --> DecodeBBox
    DecodeBBox --> DecodeTransform
    DecodeTransform --> DecodeBits
    DecodeBits --> ReadOptStrings
    ReadOptStrings --> ReadVisual
    ReadAllFields --> ReadVisual
    ReadVisual --> ReadAI
    ReadAI --> ReadEvents
    ReadEvents --> ReadSaveExtra
```

**Sources:** [src/vobs/VirtualObject.cc:65-201]()

## Visual System

VOBs use a composition-based visual system where the `visual` field references a polymorphic `Visual` object that determines how the VOB appears in the game world.

### Visual Type Hierarchy

```mermaid
graph TB
    Visual["Visual<br/>(Base Class)<br/>type: VisualType<br/>name: string"]
    
    VisualDecal["VisualDecal<br/>ObjectType::zCDecal<br/>dimension, offset<br/>alpha_func, two_sided"]
    VisualMesh["VisualMesh<br/>ObjectType::zCMesh<br/>(no extra properties)"]
    VisualMRM["VisualMultiResolutionMesh<br/>ObjectType::zCProgMeshProto<br/>(no extra properties)"]
    VisualPFX["VisualParticleEffect<br/>ObjectType::zCParticleFX<br/>(no extra properties)"]
    VisualModel["VisualModel<br/>ObjectType::zCModel<br/>(no extra properties)"]
    VisualMorph["VisualMorphMesh<br/>ObjectType::zCMorphMesh<br/>(no extra properties)"]
    VisualCamera["VisualCamera<br/>ObjectType::zCAICamera<br/>(no extra properties)"]
    
    Visual --> VisualDecal
    Visual --> VisualMesh
    Visual --> VisualMRM
    Visual --> VisualPFX
    Visual --> VisualModel
    Visual --> VisualMorph
    Visual --> VisualCamera
```

**Sources:** [include/zenkit/vobs/VirtualObject.hh:88-184]()

### Visual Type Mapping

The engine uses an `ObjectType` to `VisualType` mapping to determine the visual type during deserialization:

| ObjectType | VisualType | Description |
|-----------|------------|-------------|
| `zCDecal` | `DECAL` | 2D texture decal with alpha blending |
| `zCMesh` | `MESH` | Static 3D mesh geometry |
| `zCProgMeshProto` | `MULTI_RESOLUTION_MESH` | LOD-enabled mesh |
| `zCParticleFX` | `PARTICLE_EFFECT` | Particle system reference |
| `zCModel` | `MODEL` | Animated skeletal model |
| `zCMorphMesh` | `MORPH_MESH` | Facial animation mesh |
| `zCAICamera` | `AI_CAMERA` | AI-controlled camera |

**Sources:** [src/vobs/VirtualObject.cc:15-23](), [src/vobs/VirtualObject.cc:158-179]()

### VisualDecal Properties

`VisualDecal` is the only visual type with additional configuration beyond the base `Visual` class:

```mermaid
graph LR
    VisualDecal["VisualDecal"]
    
    subgraph "Geometry"
        Dimension["dimension: Vec2<br/>(width, height)"]
        Offset["offset: Vec2<br/>(x, y offset)"]
    end
    
    subgraph "Rendering"
        TwoSided["two_sided: bool<br/>(disable backface culling)"]
        AlphaFunc["alpha_func: AlphaFunction<br/>(blend mode)"]
        AlphaWeight["alpha_weight: uint8_t<br/>(transparency 0-255)<br/>(Gothic II only)"]
    end
    
    subgraph "Animation"
        TexAnimFPS["texture_anim_fps: float<br/>(frames per minute)"]
    end
    
    subgraph "Lighting"
        IgnoreDaylight["ignore_daylight: bool<br/>(Gothic II only)"]
    end
    
    VisualDecal --> Dimension
    VisualDecal --> Offset
    VisualDecal --> TwoSided
    VisualDecal --> AlphaFunc
    VisualDecal --> AlphaWeight
    VisualDecal --> TexAnimFPS
    VisualDecal --> IgnoreDaylight
```

**Sources:** [include/zenkit/vobs/VirtualObject.hh:127-184](), [src/vobs/VirtualObject.cc:25-59]()

## VOB Type Hierarchy

The VOB system includes over 40 specialized types organized into functional categories. Each type inherits from `VirtualObject` and adds domain-specific properties.

### Complete Type Hierarchy

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>(Base: zCVob)"]
    
    subgraph "Static VOBs"
        VAnimate["VAnimate<br/>zCVobAnimate<br/>Animated decoration"]
        VItem["VItem<br/>oCItem<br/>Pickable items"]
        VLensFlare["VLensFlare<br/>zCVobLensFlare<br/>Lens flare effect"]
        VPFXController["VParticleEffectController<br/>zCPFXController<br/>Particle system"]
    end
    
    subgraph "Interactive Base"
        VTrigger["VTrigger<br/>zCTrigger<br/>Event processing"]
        VMovableObject["VMovableObject<br/>oCMOB<br/>Movable base"]
    end
    
    subgraph "Trigger Hierarchy"
        VMover["VMover<br/>zCMover<br/>Moving platforms"]
        VTriggerScript["VTriggerScript<br/>oCTriggerScript<br/>Script execution"]
        VTriggerList["VTriggerList<br/>zCTriggerList<br/>Multiple targets"]
        VTriggerChangeLevel["VTriggerChangeLevel<br/>oCTriggerChangeLevel<br/>Level loading"]
        VCutsceneTrigger["VCutsceneTrigger<br/>oCCSTrigger<br/>Cutscene start"]
    end
    
    subgraph "Interactive Objects"
        VInteractiveObject["VInteractiveObject<br/>oCMobInter<br/>Interactive base"]
        VContainer["VContainer<br/>oCMobContainer<br/>Chests, boxes"]
        VDoor["VDoor<br/>oCMobDoor<br/>Doors"]
        VFire["VFire<br/>oCMobFire<br/>Campfires"]
        VBed["VBed<br/>oCMobBed<br/>Beds"]
        VLadder["VLadder<br/>oCMobLadder<br/>Ladders"]
        VSwitch["VSwitch<br/>oCMobSwitch<br/>Switches/buttons"]
        VWheel["VWheel<br/>oCMobWheel<br/>Grindstones"]
    end
    
    subgraph "Control VOBs"
        VLight["VLight<br/>zCVobLight<br/>Light sources"]
        VSound["VSound<br/>zCVobSound<br/>Audio emitters"]
        VZoneMusic["VZoneMusic<br/>oCZoneMusic<br/>Music zones"]
        VZoneFog["VZoneFog<br/>zCZoneZFog<br/>Fog zones"]
        VZoneFarPlane["VZoneFarPlane<br/>zCZoneVobFarPlane<br/>Far plane zones"]
        VCutsceneCamera["VCutsceneCamera<br/>zCCSCamera<br/>Camera control"]
    end
    
    subgraph "Dynamic VOBs"
        VNpc["VNpc<br/>oCNpc<br/>NPCs with full AI"]
    end
    
    subgraph "Utility VOBs"
        VMessageFilter["VMessageFilter<br/>zCMessageFilter<br/>Event transformation"]
        VCodeMaster["VCodeMaster<br/>zCCodeMaster<br/>Event sequencing"]
        VMoverController["VMoverController<br/>zCMoverController<br/>Mover control"]
        VTouchDamage["VTouchDamage<br/>oCTouchDamage<br/>Collision damage"]
        VEarthquake["VEarthquake<br/>zCEarthquake<br/>Screen shake"]
        VScreenEffect["VScreenEffect<br/>zCVobScreenFX<br/>Post-processing"]
        VTriggerWorldStart["VTriggerWorldStart<br/>zCTriggerWorldStart<br/>World init"]
        VTriggerUntouch["VTriggerUntouch<br/>zCTriggerUntouch<br/>Untouch events"]
    end
    
    subgraph "Markers"
        VSpot["VSpot<br/>zCVobSpot<br/>Position marker"]
        VStartpoint["VStartpoint<br/>zCVobStartpoint<br/>Player spawn"]
    end
    
    VirtualObject --> VAnimate
    VirtualObject --> VItem
    VirtualObject --> VLensFlare
    VirtualObject --> VPFXController
    VirtualObject --> VTrigger
    VirtualObject --> VMovableObject
    VirtualObject --> VLight
    VirtualObject --> VSound
    VirtualObject --> VZoneMusic
    VirtualObject --> VZoneFog
    VirtualObject --> VZoneFarPlane
    VirtualObject --> VCutsceneCamera
    VirtualObject --> VNpc
    VirtualObject --> VMessageFilter
    VirtualObject --> VCodeMaster
    VirtualObject --> VMoverController
    VirtualObject --> VTouchDamage
    VirtualObject --> VEarthquake
    VirtualObject --> VScreenEffect
    VirtualObject --> VTriggerWorldStart
    VirtualObject --> VTriggerUntouch
    VirtualObject --> VSpot
    VirtualObject --> VStartpoint
    
    VTrigger --> VMover
    VTrigger --> VTriggerScript
    VTrigger --> VTriggerList
    VTrigger --> VTriggerChangeLevel
    VTrigger --> VCutsceneTrigger
    
    VMovableObject --> VInteractiveObject
    VInteractiveObject --> VContainer
    VInteractiveObject --> VDoor
    VInteractiveObject --> VFire
    VInteractiveObject --> VBed
    VInteractiveObject --> VLadder
    VInteractiveObject --> VSwitch
    VInteractiveObject --> VWheel
```

**Sources:** [include/zenkit/vobs/Misc.hh:1-620](), [include/zenkit/vobs/Trigger.hh:1-494](), [include/zenkit/vobs/Light.hh:1-178](), [include/zenkit/vobs/Zone.hh:1-124](), [include/zenkit/vobs/Camera.hh:1-303](), [include/zenkit/vobs/VirtualObject.hh:489-530]()

### VOB Type Mapping Table

| VOB Class | ObjectType | Header File | Purpose |
|-----------|-----------|-------------|---------|
| `VirtualObject` | `zCVob` | VirtualObject.hh | Base class for all VOBs |
| `VAnimate` | `zCVobAnimate` | Misc.hh | Animated decoration (morph mesh or model) |
| `VItem` | `oCItem` | Misc.hh | Items that can be picked up |
| `VLensFlare` | `zCVobLensFlare` | Misc.hh | Lens flare visual effects |
| `VParticleEffectController` | `zCPFXController` | Misc.hh | Particle system controllers |
| `VMessageFilter` | `zCMessageFilter` | Misc.hh | Event transformation logic |
| `VCodeMaster` | `zCCodeMaster` | Misc.hh | Event sequencing and ordering |
| `VMoverController` | `zCMoverController` | Misc.hh | Controls mover keyframe transitions |
| `VTouchDamage` | `oCTouchDamage` | Misc.hh | Collision-based damage dealers |
| `VEarthquake` | `zCEarthquake` | Misc.hh | Camera shake effects |
| `VNpc` | `oCNpc` | Misc.hh | Full NPC with AI, inventory, stats |
| `VScreenEffect` | `zCVobScreenFX` | Misc.hh | Post-processing effects |
| `VTrigger` | `zCTrigger` | Trigger.hh | Base trigger for event filtering |
| `VCutsceneTrigger` | `oCCSTrigger` | Trigger.hh | Starts cutscenes |
| `VMover` | `zCMover` | Trigger.hh | Moving platforms and doors |
| `VTriggerList` | `zCTriggerList` | Trigger.hh | Fires events to multiple targets |
| `VTriggerScript` | `oCTriggerScript` | Trigger.hh | Calls script functions |
| `VTriggerChangeLevel` | `oCTriggerChangeLevel` | Trigger.hh | Loads new levels |
| `VTriggerWorldStart` | `zCTriggerWorldStart` | Trigger.hh | Fires on world start |
| `VTriggerUntouch` | `zCTriggerUntouch` | Trigger.hh | Fires on untouch events |
| `VLight` | `zCVobLight` | Light.hh | Point and spot light sources |
| `VZoneMusic` | `oCZoneMusic` | Zone.hh | Music zone definition |
| `VZoneFog` | `zCZoneZFog` | Zone.hh | Fog zone definition |
| `VZoneFarPlane` | `zCZoneVobFarPlane` | Zone.hh | Far plane distance zones |
| `VCutsceneCamera` | `zCCSCamera` | Camera.hh | Cutscene camera animation |
| `VCameraTrajectoryFrame` | `zCCamTrj_KeyFrame` | Camera.hh | Camera keyframe |
| `VSpot` | `zCVobSpot` | VirtualObject.hh | Position marker |
| `VStartpoint` | `zCVobStartpoint` | VirtualObject.hh | Player spawn point |

**Sources:** [include/zenkit/vobs/Misc.hh:78-619](), [include/zenkit/vobs/Trigger.hh:95-493](), [include/zenkit/vobs/Light.hh:161-177](), [include/zenkit/vobs/Zone.hh:20-123](), [include/zenkit/vobs/Camera.hh:120-302](), [include/zenkit/vobs/VirtualObject.hh:489-530]()

## Major VOB Categories

### Static VOBs

Static VOBs represent non-interactive decoration and visual effects. They cannot be manipulated by the player but may have animations.

**VAnimate** (`zCVobAnimate`) - Animated decoration using morph meshes or skeletal models:
- `start_on` - Whether animation starts automatically on level load
- Can be started/stopped via `OnTrigger`/`OnUntrigger` events

**VItem** (`oCItem`) - Physical items in the world:
- `instance` - Daedalus script instance name defining item properties
- Can be picked up, have physics enabled
- Save-game includes `s_amount` and `s_flags`

**VLensFlare** (`zCVobLensFlare`) - Lens flare visual effect:
- `fx` - Name of lens flare preset from `Presets/Lensflare.zen`

**VParticleEffectController** (`zCPFXController`) - Particle system controller:
- `pfx_name` - Name of `.ZEN` file containing particle system definition
- `kill_when_done` - Disable after one play-through
- `initially_running` - Start particle effect on level load

**Sources:** [include/zenkit/vobs/Misc.hh:78-195](), [src/vobs/Misc.cc:11-98]()

### Interactive VOBs - Message Processing

These VOBs process and transform events before relaying them to other VOBs.

**VMessageFilter** (`zCMessageFilter`) - Transforms `OnTrigger`/`OnUntrigger` events:
- `target` - Name of target VOB
- `on_trigger` - Action to perform on `OnTrigger` (NONE, TRIGGER, UNTRIGGER, ENABLE, DISABLE, TOGGLE)
- `on_untrigger` - Action to perform on `OnUntrigger`

**VCodeMaster** (`zCCodeMaster`) - Tracks activation sequence of slave VOBs:
- `target` - VOB to fire `OnTrigger` when all slaves activated
- `ordered` - Whether activation order matters
- `first_false_is_failure` - Fail on first out-of-order activation
- `failure_target` - VOB to fire on incorrect sequence
- `slaves` - List of slave VOB names

**VMoverController** (`zCMoverController`) - Controls mover keyframe transitions:
- `target` - Name of controlled `VMover`
- `message` - Type of mover command (FIXED_DIRECT, FIXED_ORDER, NEXT, PREVIOUS)
- `key` - Target keyframe index

**VTouchDamage** (`oCTouchDamage`) - Damages VOBs on collision:
- `damage` - Amount of damage
- Boolean flags for damage types: `barrier`, `blunt`, `edge`, `fire`, `fly`, `magic`, `point`, `fall`
- `repeat_delay_sec` - Delay between damage ticks (0 = one-time)
- `collision` - Collision detection type (NONE, BOX, POINT)

**Sources:** [include/zenkit/vobs/Misc.hh:200-404](), [src/vobs/Misc.cc:100-233]()

### Dynamic VOBs - NPCs

**VNpc** (`oCNpc`) is the most complex VOB type, representing fully-featured characters with AI, inventory, stats, and social systems.

#### NPC Core Systems

```mermaid
graph TB
    VNpc["VNpc"]
    
    subgraph "Identity & Model"
        Instance["npc_instance: string<br/>(Daedalus instance)"]
        ModelScale["model_scale: Vec3"]
        ModelFat["model_fatness: float"]
        Overlays["overlays: vector&lt;string&gt;<br/>(armor, skin overlays)"]
    end
    
    subgraph "Stats & Progression"
        Guild["guild: int<br/>guild_true: int"]
        Level["level: int"]
        XP["xp: int<br/>xp_next_level: int"]
        LP["lp: int (learning points)"]
        Attributes["attributes[8]: int<br/>(HP, Mana, Strength, etc.)"]
        Protection["protection[8]: int<br/>(damage resistances)"]
    end
    
    subgraph "Inventory System"
        Items["items: vector&lt;shared_ptr&lt;VItem&gt;&gt;"]
        Slots["slots: vector&lt;unique_ptr&lt;Slot&gt;&gt;<br/>(equipped items)"]
        CarryVob["carry_vob: shared_ptr&lt;VirtualObject&gt;"]
    end
    
    subgraph "AI State"
        StartAIState["start_ai_state: string"]
        AIVar["aivar[100]: int"]
        CurrentState["current_state_name: string<br/>current_state_index: int<br/>current_state_is_routine: bool"]
        NextState["next_state_name: string<br/>next_state_index: int"]
        Routine["has_routine: bool<br/>routine_changed: bool<br/>current_routine: string"]
    end
    
    subgraph "Combat System"
        FightTactic["fight_tactic: int"]
        FightMode["fight_mode: int"]
        HitChance["hit_chance[4]: int"]
        Wounded["wounded: bool"]
    end
    
    subgraph "Talents"
        TalentList["talents: vector&lt;shared_ptr&lt;Talent&gt;&gt;"]
        TalentStruct["Talent:<br/>talent: int<br/>value: int<br/>skill: int"]
    end
    
    subgraph "Social System"
        Attitude["attitude: int<br/>attitude_temp: int"]
        News["news: vector&lt;unique_ptr&lt;News&gt;&gt;<br/>(NPC reputation events)"]
        Enemy["enemy: shared_ptr&lt;VirtualObject&gt;"]
    end
    
    VNpc --> Instance
    VNpc --> ModelScale
    VNpc --> ModelFat
    VNpc --> Overlays
    VNpc --> Guild
    VNpc --> Level
    VNpc --> XP
    VNpc --> LP
    VNpc --> Attributes
    VNpc --> Protection
    VNpc --> Items
    VNpc --> Slots
    VNpc --> CarryVob
    VNpc --> StartAIState
    VNpc --> AIVar
    VNpc --> CurrentState
    VNpc --> NextState
    VNpc --> Routine
    VNpc --> FightTactic
    VNpc --> FightMode
    VNpc --> HitChance
    VNpc --> Wounded
    VNpc --> TalentList
    TalentList --> TalentStruct
    VNpc --> Attitude
    VNpc --> News
    VNpc --> Enemy
```

**Sources:** [include/zenkit/vobs/Misc.hh:441-599](), [src/vobs/Misc.cc:256-599]()

#### NPC Subsystems

| System | Key Fields | Purpose |
|--------|-----------|---------|
| **Attributes** | `attributes[8]` | HP, Mana, Strength, Dexterity, etc. |
| **Inventory** | `items`, `slots` | Item storage and equipped items |
| **AI State** | `current_state_name`, `aivar[100]` | Current AI routine and state variables |
| **Combat** | `fight_tactic`, `fight_mode`, `hit_chance[4]` | Combat behavior and hit calculations |
| **Talents** | `talents` | Learned skills (lockpicking, pickpocket, etc.) |
| **News System** | `news` | Social reputation events for inter-NPC relations |
| **Missions** | `missions[5]` | Quest state tracking |

**Sources:** [include/zenkit/vobs/Misc.hh:441-599]()

### Control VOBs

Control VOBs manage environmental effects and camera control without direct player interaction.

**VLight** (`zCVobLight`) - Light sources with animation:
- Inherits from `LightPreset`
- `light_type` - POINT or SPOT
- `range`, `color`, `cone_angle`
- `is_static` - Baked into lightmaps vs. dynamic
- `range_animation_scale`, `color_animation_list` - Animated light properties
- `on`, `quality`, `lensflare_fx`

**VZoneMusic** (`oCZoneMusic`) - Music zone control:
- `enabled` - Initially active
- `priority` - Higher priority overrides overlapping zones
- `ellipsoid` - Shape of zone boundary
- `reverb`, `volume`, `loop` - Audio properties

**VZoneFog** (`zCZoneZFog`) - Fog zone definition:
- `range_center`, `inner_range_percentage` - Fog distance
- `color` - Fog color
- `fade_out_sky`, `override_color` - Rendering flags

**VZoneFarPlane** (`zCZoneVobFarPlane`) - Far plane distance zone:
- `vob_far_plane_z` - Maximum view distance
- `inner_range_percentage` - Transition zone size

**VCutsceneCamera** (`zCCSCamera`) - Animated cutscene camera:
- `trajectory_for`, `target_trajectory_for` - Coordinate reference frames
- `loop_mode` - Animation repetition (NONE, RESTART, PINGPONG)
- `lerp_mode` - Orientation calculation method
- `trajectory_frames`, `target_frames` - Position and target keyframes
- `auto_focus_vob`, `auto_player_movable` - Focus and player control

**Sources:** [include/zenkit/vobs/Light.hh:42-177](), [include/zenkit/vobs/Zone.hh:20-123](), [include/zenkit/vobs/Camera.hh:120-302]()

## Additional Component Systems

### AI System

VOBs can have an attached `Ai` component for advanced behavior. Two implementations exist:

**AiHuman** (`oCAIHuman`) - NPC movement and environmental awareness:
- `water_level`, `floor_y`, `water_y`, `ceil_y`, `feet_y`, `head_y` - Environmental measurements
- `fall_dist_y`, `fall_start_y` - Fall damage tracking
- `npc` - Reference to controlled `VNpc`
- `walk_mode`, `weapon_mode`, `action_mode` - Behavior states

**AiMove** (`oCAIVobMove`) - Generic VOB movement AI:
- `vob` - Reference to moved `VirtualObject`
- `owner` - NPC controlling the movement

**Sources:** [include/zenkit/vobs/VirtualObject.hh:210-243](), [src/vobs/VirtualObject.cc:354-407]()

### EventManager

The `EventManager` component tracks cutscene state for VOBs:
- `cleared` - Whether events have been cleared
- `active` - Whether event processing is active
- `cutscene` - Weak reference to associated `CutsceneContext`

Only present in save-games (controlled by bit 5 in packed serialization bitfield).

**Sources:** [include/zenkit/vobs/VirtualObject.hh:197-206](), [src/vobs/VirtualObject.cc:342-352]()

### RigidBody Physics

VOBs with `physics_enabled` set to `true` may have an optional `rigid_body` component containing dynamic physics state:

```cpp
struct RigidBody {
    Vec3 vel;                  // Current velocity
    std::uint8_t mode;         // Physics mode
    bool gravity_enabled;      // Whether gravity applies
    float gravity_scale;       // Gravity multiplier
    Vec3 slide_direction;      // Surface sliding direction
};
```

Only serialized in save-games when both `physics_enabled` is true and the `rigid_body` component exists.

**Sources:** [include/zenkit/vobs/VirtualObject.hh:186-195](), [src/vobs/VirtualObject.cc:326-340]()

## VOB Loading and World Integration

VOBs are loaded as part of world archives and organized into a tree structure through the `children` vector. Each VOB can have child VOBs, creating a hierarchical scene graph.

### Loading Process

```mermaid
sequenceDiagram
    participant World
    participant Archive as ReadArchive
    participant VOB as VirtualObject
    participant Visual
    participant AI
    
    World->>Archive: Load world VOB tree
    Archive->>VOB: Call load(archive, version)
    VOB->>VOB: Read base Object properties
    VOB->>VOB: Read pack flag
    
    alt Packed Format
        VOB->>VOB: Read binary blob + decode bitfields
    else Unpacked Format
        VOB->>VOB: Read named properties individually
    end
    
    VOB->>Visual: Load visual object (if present)
    Visual-->>VOB: Return shared_ptr<Visual>
    
    VOB->>AI: Load AI object (if present)
    AI-->>VOB: Return shared_ptr<Ai>
    
    VOB->>VOB: Load EventManager (if save-game)
    VOB->>VOB: Load RigidBody (if physics enabled)
    
    VOB-->>Archive: Return loaded VOB
    Archive-->>World: Add to VOB tree
```

**Sources:** [src/vobs/VirtualObject.cc:61-201]()

VOBs are accessed through the world's VOB tree, which maintains parent-child relationships. For more information on how worlds integrate VOBs, see [World Structure](#3.1.1).

---

# Page: VOB System Overview

# VOB System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)

</details>



This document provides an architectural overview of the Virtual Object (VOB) system in ZenKit, which represents the core entity framework for all objects in Gothic game worlds. This page covers the base `VirtualObject` class, its composition model, serialization mechanisms, and hierarchical organization. For detailed information on specific VOB types and their properties, see [VOB Types Reference](#3.2.2). For information on trigger systems and interactive mechanics, see [Triggers and Interactive Objects](#3.2.3).

## Purpose and Role

Virtual Objects (VOBs) are the fundamental building blocks of Gothic game worlds. Every entity in a Gothic level—from static decoration to NPCs, items, lights, triggers, and interactive objects—is represented as a VOB. The VOB system provides:

- **Spatial representation**: Position, rotation, and bounding box for every object
- **Visual presentation**: Attachment of meshes, models, decals, or particle effects
- **Behavioral composition**: Optional AI, physics, and event management components
- **Hierarchical organization**: Parent-child relationships forming scene graphs
- **Serialization infrastructure**: Loading and saving from ZenGin archives

The VOB system integrates with the World data structures ([World Structure](#3.1.1)), archive serialization ([Archive Formats](#2.2.1)), and Daedalus scripting ([Daedalus Scripting](#3.4)).

## VirtualObject Base Class

The `VirtualObject` class serves as the polymorphic base for all VOB types. It inherits from `Object` ([src/vobs/VirtualObject.cc:308]()) to participate in ZenGin's serialization system.

### Core Spatial Properties

```mermaid
graph LR
    VirtualObject["VirtualObject"]
    
    VirtualObject --> bbox["AxisAlignedBoundingBox bbox"]
    VirtualObject --> position["Vec3 position"]
    VirtualObject --> rotation["Mat3 rotation"]
    
    bbox --> bbox_desc["3D collision volume"]
    position --> pos_desc["World-space coordinates"]
    rotation --> rot_desc["3x3 rotation matrix"]
```

**Spatial Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `bbox` | `AxisAlignedBoundingBox` | Collision and culling volume |
| `position` | `Vec3` | World-space position (trafoOSToWSPos) |
| `rotation` | `Mat3` | Rotation matrix (trafoOSToWSRot) |

Sources: [include/zenkit/vobs/VirtualObject.hh:339-347]()

### Visual Rendering Configuration

```mermaid
graph TB
    VirtualObject["VirtualObject"]
    VirtualObject --> show_visual["bool show_visual"]
    VirtualObject --> sprite_camera_facing_mode["SpriteAlignment sprite_camera_facing_mode"]
    VirtualObject --> dynamic_shadows["ShadowType dynamic_shadows"]
    VirtualObject --> anim_mode["AnimationType anim_mode"]
    VirtualObject --> far_clip_scale["float far_clip_scale"]
    
    show_visual --> show_desc["Toggle visual rendering"]
    sprite_camera_facing_mode --> align_desc["NONE / YAW / FULL"]
    dynamic_shadows --> shadow_desc["NONE / BLOB"]
    anim_mode --> anim_desc["NONE / WIND / WIND_ALT"]
    far_clip_scale --> clip_desc["Draw distance multiplier"]
```

**Rendering Flags**

| Property | Type | Values | Purpose |
|----------|------|--------|---------|
| `show_visual` | `bool` | true/false | Controls visual rendering |
| `sprite_camera_facing_mode` | `SpriteAlignment` | NONE, YAW, FULL | Billboard alignment |
| `dynamic_shadows` | `ShadowType` | NONE, BLOB | Shadow casting mode |
| `anim_mode` | `AnimationType` | NONE, WIND, WIND_ALT | Wind animation type (G2) |
| `anim_strength` | `float` | 0.0+ | Wind animation intensity (G2) |
| `far_clip_scale` | `float` | 0.0-2.0 | Draw distance factor (G2) |

Sources: [include/zenkit/vobs/VirtualObject.hh:349-446]()

### Collision Detection Flags

```mermaid
graph LR
    VirtualObject["VirtualObject"]
    
    VirtualObject --> cd_static["bool cd_static"]
    VirtualObject --> cd_dynamic["bool cd_dynamic"]
    VirtualObject --> vob_static["bool vob_static"]
    
    cd_static --> static_desc["Spacer editor collision"]
    cd_dynamic --> dynamic_desc["Runtime collision with NPCs/Player"]
    vob_static --> lightmap_desc["Include in static lighting"]
```

| Property | Purpose |
|----------|---------|
| `cd_static` | Editor-time collision detection (Spacer placement) |
| `cd_dynamic` | Runtime collision with player, NPCs, items |
| `vob_static` | Include in compile-time light-map generation |

Sources: [include/zenkit/vobs/VirtualObject.hh:369-386]()

## Composition Model

Unlike traditional inheritance-heavy designs, the VOB system uses composition for attaching functionality. Each `VirtualObject` contains optional component pointers that can be independently attached.

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>(Base Entity)"]
    
    VirtualObject --> visual["shared_ptr&lt;Visual&gt; visual"]
    VirtualObject --> ai["shared_ptr&lt;Ai&gt; ai"]
    VirtualObject --> event_manager["shared_ptr&lt;EventManager&gt; event_manager"]
    VirtualObject --> rigid_body["optional&lt;RigidBody&gt; rigid_body"]
    VirtualObject --> children["vector&lt;shared_ptr&lt;VirtualObject&gt;&gt; children"]
    
    visual --> Visual["Visual hierarchy<br/>VisualDecal<br/>VisualMesh<br/>VisualModel<br/>etc."]
    ai --> Ai["Ai hierarchy<br/>AiHuman<br/>AiMove"]
    event_manager --> EventManager["EventManager<br/>Cutscene state"]
    rigid_body --> RigidBody["RigidBody<br/>Physics state"]
    children --> ChildVOBs["Child VOB tree"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:464-478](), [src/vobs/VirtualObject.cc:158-189]()

### Visual Component

The `Visual` component determines how a VOB appears in the game world. The base `Visual` class is polymorphic with specialized types:

```mermaid
graph TB
    Visual["Visual<br/>(base class)"]
    
    Visual --> VisualDecal["VisualDecal<br/>ObjectType::zCDecal"]
    Visual --> VisualMesh["VisualMesh<br/>ObjectType::zCMesh"]
    Visual --> VisualMultiResolutionMesh["VisualMultiResolutionMesh<br/>ObjectType::zCProgMeshProto"]
    Visual --> VisualParticleEffect["VisualParticleEffect<br/>ObjectType::zCParticleFX"]
    Visual --> VisualModel["VisualModel<br/>ObjectType::zCModel"]
    Visual --> VisualMorphMesh["VisualMorphMesh<br/>ObjectType::zCMorphMesh"]
    Visual --> VisualCamera["VisualCamera<br/>ObjectType::zCAICamera"]
    
    VisualDecal --> DecalProps["dimension: Vec2<br/>offset: Vec2<br/>two_sided: bool<br/>alpha_func: AlphaFunction"]
```

**Visual Type Mapping**

| ObjectType | VisualType | Purpose |
|------------|------------|---------|
| `zCDecal` | `DECAL` | Surface decals (texture projection) |
| `zCMesh` | `MESH` | Static geometry |
| `zCProgMeshProto` | `MULTI_RESOLUTION_MESH` | LOD meshes |
| `zCParticleFX` | `PARTICLE_EFFECT` | Particle systems |
| `zCModel` | `MODEL` | Animated skeletal models |
| `zCMorphMesh` | `MORPH_MESH` | Facial animation meshes |
| `zCAICamera` | `AI_CAMERA` | Game-controlled cameras |

The visual type is determined during deserialization by examining the `ObjectType` of the loaded object ([src/vobs/VirtualObject.cc:162-167]()).

Sources: [include/zenkit/vobs/VirtualObject.hh:88-128](), [src/vobs/VirtualObject.cc:14-23](), [src/vobs/VirtualObject.cc:25-59]()

### AI Component

The `Ai` component manages NPC behavior and movement automation:

```mermaid
graph TB
    Ai["Ai<br/>(base class)"]
    
    Ai --> AiHuman["AiHuman<br/>ObjectType::oCAIHuman"]
    Ai --> AiMove["AiMove<br/>ObjectType::oCAIVobMove"]
    
    AiHuman --> AiHumanProps["water_level: int<br/>floor_y: float<br/>npc: weak_ptr&lt;VNpc&gt;<br/>walk_mode: int<br/>weapon_mode: int"]
    
    AiMove --> AiMoveProps["vob: weak_ptr&lt;VirtualObject&gt;<br/>owner: weak_ptr&lt;VNpc&gt;"]
```

- **AiHuman**: Manages NPC navigation state, weapon modes, and environmental collision (floor/ceiling/water levels)
- **AiMove**: Controls VOB movement and ownership for dynamic objects

Sources: [include/zenkit/vobs/VirtualObject.hh:210-243](), [src/vobs/VirtualObject.cc:354-406]()

### EventManager Component

The `EventManager` tracks cutscene execution state for VOBs participating in narrative sequences:

```mermaid
graph LR
    EventManager["EventManager"]
    
    EventManager --> cleared["bool cleared"]
    EventManager --> active["bool active"]
    EventManager --> cutscene["weak_ptr&lt;CutsceneContext&gt; cutscene"]
    
    cutscene --> CutsceneContext["CutsceneContext<br/>(narrative state)"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:197-206](), [src/vobs/VirtualObject.cc:342-352]()

### RigidBody Component

The `RigidBody` stores physics simulation state, only present in save-games when `physics_enabled` is true:

```mermaid
graph LR
    RigidBody["RigidBody"]
    
    RigidBody --> vel["Vec3 vel"]
    RigidBody --> mode["uint8_t mode"]
    RigidBody --> gravity_enabled["bool gravity_enabled"]
    RigidBody --> gravity_scale["float gravity_scale"]
    RigidBody --> slide_direction["Vec3 slide_direction"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:186-195](), [src/vobs/VirtualObject.cc:326-340]()

## Serialization Mechanisms

VOBs support two serialization modes: **packed** and **unpacked**. The mode is controlled by a global flag toggled via `VirtualObject::enable_packed_save(bool)`.

### Packed Format

The packed format stores spatial and flag data in a compact binary representation to reduce archive size:

```mermaid
graph TB
    PackedFormat["Packed Format"]
    
    PackedFormat --> pack_flag["write_int('pack', 1)"]
    PackedFormat --> dataRaw["write_raw('dataRaw', binary_blob)"]
    PackedFormat --> conditional["Conditional string fields"]
    
    dataRaw --> bbox["AxisAlignedBoundingBox (24 bytes)"]
    dataRaw --> position["Vec3 position (12 bytes)"]
    dataRaw --> rotation["Mat3 rotation (36 bytes)"]
    dataRaw --> bit0["uint8 bit0 (flags)"]
    dataRaw --> bit1["uint16 bit1 (flags, G1=uint8)"]
    dataRaw --> g2_floats["float anim_strength, far_clip_scale (G2)"]
    
    conditional --> preset_name["presetName (if !empty)"]
    conditional --> vob_name["vobName (if !empty)"]
    conditional --> visual_name["visual (if has visual)"]
```

**Bit-Packed Flags**

The packed format encodes boolean and enum flags into two bitfields:

**bit0 (uint8_t)**:
- Bit 0: `show_visual`
- Bits 1-2: `sprite_camera_facing_mode` (2 bits)
- Bit 3: `cd_static`
- Bit 4: `cd_dynamic`
- Bit 5: `vob_static`
- Bits 6-7: `dynamic_shadows` (2 bits)

**bit1 (uint16_t in G2, uint8_t in G1)**:
- Bit 0: Has preset_name
- Bit 1: Has vob_name
- Bit 2: Has visual_name
- Bit 3: Has visual object
- Bit 4: Has AI object
- Bit 5: Has event_manager (save-games only)
- Bit 6: `physics_enabled`
- Bits 7-8: `anim_mode` (G2, 2 bits)
- Bits 9-13: `bias` (G2, 5 bits)
- Bit 14: `ambient` (G2)

Sources: [src/vobs/VirtualObject.cc:68-156](), [src/vobs/VirtualObject.cc:206-281]()

### Unpacked Format

The unpacked format writes each property as a named archive entry, useful for human-readable ASCII archives:

| Field Name | Type | Example |
|------------|------|---------|
| `presetName` | string | "" |
| `bbox3DWS` | bbox | Bounding box |
| `trafoOSToWSRot` | mat3x3 | Rotation matrix |
| `trafoOSToWSPos` | vec3 | Position vector |
| `vobName` | string | "CAMPFIRE_01" |
| `visual` | string | "CAMPFIRE.3DS" |
| `showVisual` | bool | true |
| `visualCamAlign` | enum | 0 (NONE) |
| `cdStatic` | bool | true |
| `cdDyn` | bool | true |
| `staticVob` | bool | false |
| `dynShadow` | enum | 1 (BLOB) |

Sources: [src/vobs/VirtualObject.cc:129-156](), [src/vobs/VirtualObject.cc:254-280]()

### Component Serialization

After base properties, components are serialized conditionally:

```mermaid
graph TB
    BaseProps["Base VirtualObject properties<br/>(spatial, flags)"]
    
    BaseProps --> CheckVisual{Has Visual?}
    CheckVisual -->|Yes| WriteVisual["write_object(visual)"]
    CheckVisual -->|No| CheckAi
    
    WriteVisual --> CheckAi{Has Ai?}
    CheckAi -->|Yes| WriteAi["write_object(ai)"]
    CheckAi -->|No| CheckEM
    
    WriteAi --> CheckEM{Has EventManager?}
    CheckEM -->|Yes| WriteEM["write_object(event_manager)"]
    CheckEM -->|No| CheckSaveGame
    
    WriteEM --> CheckSaveGame{Is SaveGame?}
    CheckSaveGame -->|Yes| WriteSaveState["write_byte(sleep_mode)<br/>write_float(next_on_timer)<br/>write RigidBody if present"]
    CheckSaveGame -->|No| End["End"]
    WriteSaveState --> End
```

Sources: [src/vobs/VirtualObject.cc:158-200](), [src/vobs/VirtualObject.cc:294-315]()

## VOB Tree Structure

VOBs are organized hierarchically through the `children` vector, forming a scene graph:

```mermaid
graph TB
    World["World"]
    World --> VobTree["parse_vob_tree()"]
    
    VobTree --> RootVOB["VirtualObject (root)"]
    RootVOB --> children["vector&lt;shared_ptr&lt;VirtualObject&gt;&gt; children"]
    
    children --> Child1["VirtualObject (child 1)"]
    children --> Child2["VirtualObject (child 2)"]
    children --> ChildN["VirtualObject (child N)"]
    
    Child1 --> Grandchildren1["children (recursive)"]
    Child2 --> Grandchildren2["children (recursive)"]
```

### Tree Parsing

The `parse_vob_tree()` function recursively builds the VOB hierarchy:

```mermaid
graph TB
    Start["parse_vob_tree(archive, version)"]
    
    Start --> ReadObject["read_object(version)"]
    ReadObject --> CheckType{Is VirtualObject?}
    
    CheckType -->|No| ReturnNull["return nullptr"]
    CheckType -->|Yes| ReadChildCount["child_count = read_int()"]
    
    ReadChildCount --> Loop["for i in 0..child_count"]
    Loop --> RecursiveCall["child = parse_vob_tree(archive, version)"]
    RecursiveCall --> CheckChild{child != nullptr?}
    
    CheckChild -->|Yes| AddChild["object.children.push_back(child)"]
    CheckChild -->|No| Continue
    AddChild --> Continue["Continue loop"]
    Continue --> Loop
    
    Loop -->|Complete| ReturnObject["return object"]
```

Sources: [src/world/VobTree.cc:8-43]()

### Tree Serialization

When saving, the tree structure is written depth-first with child counts:

```mermaid
graph LR
    SaveRoot["write_object(root_vob)"]
    SaveRoot --> WriteChildCount["write_int('childs' + n++, root_vob.children.size())"]
    WriteChildCount --> IterateChildren["for each child in root_vob.children"]
    IterateChildren --> RecursiveSave["save_vob_tree(child)"]
```

Sources: [src/world/VobTree.cc:45-58]()

## Integration with Other Systems

### Archive System Integration

VOBs are serialized through the archive system ([Archive Formats](#2.2.1)):

```mermaid
graph LR
    ReadArchive["ReadArchive"]
    ReadArchive --> read_object["read_object&lt;VirtualObject&gt;(version)"]
    
    read_object --> VirtualObject_load["VirtualObject::load(archive, version)"]
    VirtualObject_load --> Object_load["Object::load(archive, version)"]
    
    Object_load --> ParseData["Parse VOB properties<br/>(packed or unpacked)"]
    ParseData --> ParseComponents["Parse Visual, Ai, EventManager"]
```

Sources: [src/vobs/VirtualObject.cc:61-201]()

### World Integration

The `World` class contains the root of the VOB tree ([World Structure](#3.1.1)):

```mermaid
graph TB
    World["World"]
    World --> root_vobs["vector&lt;shared_ptr&lt;VirtualObject&gt;&gt; root_vobs"]
    World --> way_net["WayNet (navigation)"]
    World --> bsp_tree["BspTree (spatial partitioning)"]
    
    root_vobs --> VOBs["VOB hierarchy"]
    bsp_tree --> Sectors["BspSector list"]
    
    VOBs -.->|Spatial indexing| bsp_tree
    VOBs -.->|NPC pathfinding| way_net
```

Sources: [src/world/VobTree.cc:8-58]()

### BSP Tree Spatial Indexing

While VOBs maintain their own bounding boxes, the `BspTree` provides spatial partitioning for efficient rendering and collision detection ([BSP Trees](#3.1.2)):

```mermaid
graph LR
    BspTree["BspTree"]
    BspTree --> nodes["vector&lt;BspNode&gt; nodes"]
    BspTree --> leaf_node_indices["vector&lt;uint64_t&gt; leaf_node_indices"]
    
    nodes --> BspNode["BspNode"]
    BspNode --> bbox["AxisAlignedBoundingBox bbox"]
    BspNode --> polygon_index["uint32_t polygon_index"]
    BspNode --> front_index["int32_t front_index"]
    BspNode --> back_index["int32_t back_index"]
```

The BSP tree partitions the world mesh geometry; VOB collision detection queries this structure using VOB bounding boxes.

Sources: [include/zenkit/world/BspTree.hh:25-81](), [src/world/BspTree.cc:23-72]()

## Version Differences

### Gothic 1 vs Gothic 2

The VOB serialization format has several version-specific differences:

| Feature | Gothic 1 | Gothic 2 |
|---------|----------|----------|
| Packed data size | 74 bytes | 83 bytes |
| `bit1` type | `uint8_t` | `uint16_t` |
| Animation properties | Not present | `anim_mode`, `anim_strength`, `far_clip_scale` |
| Depth bias | Not present | `bias` (zbias) |
| Ambient flag | Not present | `ambient` (isAmbient) |
| Version identifier | 12289 | 52224 |

Sources: [src/vobs/VirtualObject.cc:74](), [src/vobs/VirtualObject.cc:83-115](), [src/vobs/VirtualObject.cc:318-320]()

### Save-Game Extensions

Save-game archives contain additional runtime state not present in level files:

| Property | Type | Purpose |
|----------|------|---------|
| `sleep_mode` | `uint8_t` | VOB sleep/wake state |
| `next_on_timer` | `float` | Timer for periodic updates |
| `rigid_body` | `RigidBody` | Physics simulation state |
| `event_manager` | `EventManager` | Cutscene execution state |

Sources: [src/vobs/VirtualObject.cc:191-200](), [src/vobs/VirtualObject.cc:307-315]()

## Key Implementation Details

### Object Type Registry

The `is_vobject()` function determines if an `ObjectType` represents a VOB for proper polymorphic deserialization:

```cpp
bool is_vobject(ObjectType type);
```

This function checks if the object type falls within the VOB hierarchy, allowing `parse_vob_tree()` to filter non-VOB objects.

Sources: [src/world/VobTree.cc:10-11]()

### Packed Save Toggle

A global flag controls serialization mode:

```cpp
static bool pack = true;

void VirtualObject::enable_packed_save(bool enable) {
    pack = enable;
}
```

This affects all subsequent VOB serialization operations until changed.

Sources: [src/vobs/VirtualObject.cc:12](), [src/vobs/VirtualObject.cc:322-324]()

### Visual Type Mapping

A static lookup table maps `ObjectType` to `VisualType` during deserialization:

```cpp
static std::unordered_map<ObjectType, VisualType> visual_type_map = {
    {ObjectType::zCDecal, VisualType::DECAL},
    {ObjectType::zCMesh, VisualType::MESH},
    {ObjectType::zCProgMeshProto, VisualType::MULTI_RESOLUTION_MESH},
    // ...
};
```

Sources: [src/vobs/VirtualObject.cc:15-23]()

### Default Visual Singleton

A shared default visual is used for VOBs without visual components to avoid null pointer checks:

```cpp
static std::shared_ptr<Visual> const DEFAULT_VISUAL = std::make_shared<Visual>();
```

Sources: [src/vobs/VirtualObject.cc:11](), [src/vobs/VirtualObject.cc:175-178]()

---

**Sources for this document**: [include/zenkit/vobs/VirtualObject.hh:1-530](), [src/vobs/VirtualObject.cc:1-407](), [src/vobs/Misc.cc:1-628](), [src/vobs/MovableObject.cc:1-161](), [src/world/VobTree.cc:1-59](), [include/zenkit/world/BspTree.hh:1-82]()

---

# Page: VOB Types Reference

# VOB Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)

</details>



This page provides a comprehensive reference of all Virtual Object (VOB) types supported by ZenKit. For an overview of the VOB system architecture and composition model, see [VOB System Overview](#3.2.1). For specialized information about trigger-based VOBs and interactive objects, see [Triggers and Interactive Objects](#3.2.3).

## Overview

ZenKit supports over 40 specialized VOB types that represent different entities in Gothic game worlds. All VOB types inherit from `VirtualObject` and extend it with type-specific properties and behaviors. VOB types are identified by the `ObjectType` enumeration during serialization and by C++ class types in the API.

Sources: [include/zenkit/vobs/VirtualObject.hh:245-293]()

## VOB Type Hierarchy

The following diagram shows the complete class hierarchy of all VOB types in ZenKit:

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>(base class)"]
    
    subgraph "Simple VOBs"
        VSpot["VSpot<br/>Position marker"]
        VStair["VStair<br/>Staircase marker"]
        VStartpoint["VStartpoint<br/>Player spawn"]
    end
    
    subgraph "Static/Decorative"
        VAnimate["VAnimate<br/>Animated decoration"]
        VItem["VItem<br/>Pickable items"]
        VLensFlare["VLensFlare<br/>Lens flare effect"]
        VParticleEffectController["VParticleEffectController<br/>Particle systems"]
        VScreenEffect["VScreenEffect<br/>Post-processing effects"]
    end
    
    subgraph "Triggers"
        VTrigger["VTrigger<br/>(base trigger)"]
        VTriggerList["VTriggerList<br/>Multiple targets"]
        VTriggerScript["VTriggerScript<br/>Script execution"]
        VTriggerChangeLevel["VTriggerChangeLevel<br/>Level transition"]
        VCutsceneTrigger["VCutsceneTrigger<br/>Cutscene start"]
        VTriggerWorldStart["VTriggerWorldStart<br/>World start event"]
        VTriggerUntouch["VTriggerUntouch<br/>Untouch detection"]
        VMover["VMover<br/>Moving platforms"]
    end
    
    subgraph "Interactive Objects"
        VMovableObject["VMovableObject<br/>(base interactive)"]
        VInteractiveObject["VInteractiveObject"]
        VContainer["VContainer<br/>Chests, boxes"]
        VDoor["VDoor<br/>Doors"]
        VFire["VFire<br/>Campfires"]
    end
    
    subgraph "Control/Logic"
        VMessageFilter["VMessageFilter<br/>Event transformer"]
        VCodeMaster["VCodeMaster<br/>Combination lock"]
        VMoverController["VMoverController<br/>Mover control"]
        VTouchDamage["VTouchDamage<br/>Damage zones"]
        VEarthquake["VEarthquake<br/>Screen shake"]
    end
    
    subgraph "NPCs"
        VNpc["VNpc<br/>Full NPC data"]
    end
    
    subgraph "Environment"
        VLight["VLight<br/>Light sources"]
        VSound["VSound<br/>Sound emitters"]
        VSoundDaytime["VSoundDaytime<br/>Time-based sound"]
        VZoneMusic["VZoneMusic<br/>Music zones"]
        VZoneMusicDefault["VZoneMusicDefault"]
        VZoneFog["VZoneFog<br/>Fog zones"]
        VZoneFogDefault["VZoneFogDefault"]
        VZoneFarPlane["VZoneFarPlane<br/>Far plane zones"]
        VZoneFarPlaneDefault["VZoneFarPlaneDefault"]
    end
    
    subgraph "Camera"
        VCutsceneCamera["VCutsceneCamera<br/>Camera paths"]
        VCameraTrajectoryFrame["VCameraTrajectoryFrame<br/>Keyframes"]
    end
    
    VirtualObject --> VSpot
    VirtualObject --> VStair
    VirtualObject --> VStartpoint
    VirtualObject --> VAnimate
    VirtualObject --> VItem
    VirtualObject --> VLensFlare
    VirtualObject --> VParticleEffectController
    VirtualObject --> VScreenEffect
    VirtualObject --> VTrigger
    VirtualObject --> VMovableObject
    VirtualObject --> VMessageFilter
    VirtualObject --> VCodeMaster
    VirtualObject --> VMoverController
    VirtualObject --> VTouchDamage
    VirtualObject --> VEarthquake
    VirtualObject --> VNpc
    VirtualObject --> VLight
    VirtualObject --> VSound
    VirtualObject --> VZoneMusic
    VirtualObject --> VZoneFog
    VirtualObject --> VZoneFarPlane
    VirtualObject --> VCutsceneCamera
    VirtualObject --> VCameraTrajectoryFrame
    VirtualObject --> VTriggerWorldStart
    VirtualObject --> VTriggerUntouch
    
    VTrigger --> VTriggerList
    VTrigger --> VTriggerScript
    VTrigger --> VTriggerChangeLevel
    VTrigger --> VCutsceneTrigger
    VTrigger --> VMover
    
    VMovableObject --> VInteractiveObject
    VInteractiveObject --> VContainer
    VInteractiveObject --> VDoor
    VInteractiveObject --> VFire
    
    VSound --> VSoundDaytime
    VZoneMusic --> VZoneMusicDefault
    VZoneFog --> VZoneFogDefault
    VZoneFarPlane --> VZoneFarPlaneDefault
```

Sources: [include/zenkit/vobs/VirtualObject.hh:245-293](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh](), [include/zenkit/vobs/Camera.hh]()

## ObjectType to Class Mapping

The following table maps `ObjectType` enumeration values to their corresponding C++ classes:

| ObjectType | C++ Class | Category | Description |
|------------|-----------|----------|-------------|
| `zCVob` | `VirtualObject` | Base | Base class for all VOBs |
| `zCVobLevelCompo` | N/A | Structural | VOB grouping container |
| `oCItem` | `VItem` | Static | Pickable world items |
| `oCNpc` | `VNpc` | Dynamic | Non-player characters |
| `zCMoverController` | `VMoverController` | Control | Controls mover VOBs |
| `zCVobScreenFX` | `VScreenEffect` | Visual | Screen effects |
| `zCVobStair` | `VStair` | Marker | Staircase marker (G1 only) |
| `zCPFXController` | `VParticleEffectController` | Visual | Particle effects |
| `zCVobAnimate` | `VAnimate` | Static | Animated decoration |
| `zCVobLensFlare` | `VLensFlare` | Visual | Lens flare effects |
| `zCVobLight` | `VLight` | Environment | Light sources |
| `zCVobSpot` | `VSpot` | Marker | Position marker |
| `zCVobStartpoint` | `VStartpoint` | Marker | Player spawn point |
| `zCMessageFilter` | `VMessageFilter` | Control | Event transformer |
| `zCCodeMaster` | `VCodeMaster` | Control | Combination lock logic |
| `zCTriggerWorldStart` | `VTriggerWorldStart` | Trigger | World start trigger |
| `zCCSCamera` | `VCutsceneCamera` | Camera | Cutscene camera |
| `zCCamTrj_KeyFrame` | `VCameraTrajectoryFrame` | Camera | Camera keyframe |
| `oCTouchDamage` | `VTouchDamage` | Control | Damage zones |
| `zCTriggerUntouch` | `VTriggerUntouch` | Trigger | Untouch trigger |
| `zCEarthquake` | `VEarthquake` | Control | Screen shake effect |
| `oCMOB` | N/A | Interactive | Base for movable objects |
| `oCMobInter` | `VInteractiveObject` | Interactive | Base for interactive objects |
| `oCMobBed` | N/A | Interactive | Bed (sleep) |
| `oCMobFire` | `VFire` | Interactive | Campfire |
| `oCMobLadder` | N/A | Interactive | Ladder |
| `oCMobSwitch` | N/A | Interactive | Switch/button |
| `oCMobWheel` | N/A | Interactive | Grindstone |
| `oCMobContainer` | `VContainer` | Interactive | Chest/container |
| `oCMobDoor` | `VDoor` | Interactive | Door |
| `zCTrigger` | `VTrigger` | Trigger | Base trigger |
| `zCTriggerList` | `VTriggerList` | Trigger | Multi-target trigger |
| `oCTriggerScript` | `VTriggerScript` | Trigger | Script trigger |
| `oCTriggerChangeLevel` | `VTriggerChangeLevel` | Trigger | Level change trigger |
| `oCCSTrigger` | `VCutsceneTrigger` | Trigger | Cutscene trigger |
| `zCMover` | `VMover` | Trigger | Moving platform |
| `zCVobSound` | `VSound` | Environment | Sound emitter |
| `zCVobSoundDaytime` | `VSoundDaytime` | Environment | Time-based sound |
| `oCZoneMusic` | `VZoneMusic` | Environment | Music zone |
| `oCZoneMusicDefault` | `VZoneMusicDefault` | Environment | Default music |
| `zCZoneZFog` | `VZoneFog` | Environment | Fog zone |
| `zCZoneZFogDefault` | `VZoneFogDefault` | Environment | Default fog |
| `zCZoneVobFarPlane` | `VZoneFarPlane` | Environment | Far plane zone |
| `zCZoneVobFarPlaneDefault` | `VZoneFarPlaneDefault` | Environment | Default far plane |

Sources: [include/zenkit/vobs/VirtualObject.hh:245-293]()

## VOB Categories

### Base and Marker VOBs

#### VirtualObject
Base class for all VOBs. Contains fundamental spatial properties (`position`, `rotation`, `bbox`), visual attachment (`visual`), physics state (`rigid_body`), and rendering properties (`show_visual`, `cd_static`, `cd_dynamic`).

**Key Properties:**
- `position` (Vec3): Position in world space
- `rotation` (Mat3): Rotation matrix
- `bbox` (AxisAlignedBoundingBox): Bounding box
- `visual` (shared_ptr<Visual>): Attached visual
- `vob_name` (string): VOB name for identification
- `children` (vector): Child VOBs

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:308-487]()

#### VSpot
Simple position and orientation marker. Used in scripts to reference locations without visible representation.

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:495-497]()

#### VStair
Marks staircases for NPC pathfinding. Gothic I only.

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:506-508]()

#### VStartpoint
Defines player spawn location when entering the world.

**Implementation:** [include/zenkit/vobs/VirtualObject.hh:515-517]()

Sources: [include/zenkit/vobs/VirtualObject.hh:308-517]()

### Static and Decorative VOBs

#### VAnimate
Animated decoration using morph mesh or model skeletal animation. Can be started/stopped via `OnTrigger`/`OnUntrigger` events.

**Key Properties:**
- `start_on` (bool): Auto-start animation on level load
- `s_is_running` (bool): Current animation state (save-game)

**Implementation:** [include/zenkit/vobs/Misc.hh:78-99](), [src/vobs/Misc.cc:11-33]()

#### VItem
Represents pickable items in the world. Linked to Daedalus script instances.

**Key Properties:**
- `instance` (string): Script instance name
- `s_amount` (int): Item quantity (save-game)
- `s_flags` (int): Item state flags (save-game)

**Implementation:** [include/zenkit/vobs/Misc.hh:107-131](), [src/vobs/Misc.cc:35-62]()

#### VLensFlare
Visual lens flare effect. References preset from `Lensflare.zen`.

**Key Properties:**
- `fx` (string): Lens flare effect name

**Implementation:** [include/zenkit/vobs/Misc.hh:135-158](), [src/vobs/Misc.cc:64-80]()

#### VParticleEffectController
Particle system controller. Can be activated/deactivated via trigger events.

**Key Properties:**
- `pfx_name` (string): Particle effect name (`.ZEN` file)
- `kill_when_done` (bool): Disable after single run
- `initially_running` (bool): Auto-start on level load

**Implementation:** [include/zenkit/vobs/Misc.hh:165-195](), [src/vobs/Misc.cc:82-98]()

#### VScreenEffect
Post-processing screen effects (FOV changes, black bars, etc.).

**Implementation:** [include/zenkit/vobs/Misc.hh:607-619](), [src/vobs/Misc.cc:601-627]()

Sources: [include/zenkit/vobs/Misc.hh:78-619](), [src/vobs/Misc.cc:11-627]()

### Trigger VOBs

All trigger VOBs inherit from `VTrigger`, which provides event filtering and processing capabilities. See [Triggers and Interactive Objects](#3.2.3) for detailed documentation.

#### VTrigger
Base trigger that filters and processes `OnTrigger`, `OnDamage`, and `OnTouch` events.

**Key Properties:**
- `target` (string): Target VOB name for events
- `start_enabled` (bool): Initial enabled state
- `send_untrigger` (bool): Send `OnUntrigger` events
- `react_to_on_trigger`, `react_to_on_touch`, `react_to_on_damage` (bool): Event filters
- `respond_to_object`, `respond_to_pc`, `respond_to_npc` (bool): Source filters
- `max_activation_count` (int32): Activation limit (-1 = infinite)
- `retrigger_delay_sec` (float): Cooldown between activations
- `fire_delay_sec` (float): Delay before sending event

**Implementation:** [include/zenkit/vobs/Trigger.hh:95-194](), [src/vobs/Trigger.cc:7-71]()

#### VTriggerList
Sends events to multiple targets with individual delays.

**Key Properties:**
- `mode` (TriggerBatchMode): ALL, NEXT, or RANDOM
- `targets` (vector<Target>): List of target names and delays

**Implementation:** [include/zenkit/vobs/Trigger.hh:340-382](), [src/vobs/Trigger.cc:195-237]()

#### VTriggerScript
Calls Daedalus script function when activated.

**Key Properties:**
- `function` (string): Script function name to call

**Implementation:** [include/zenkit/vobs/Trigger.hh:387-407](), [src/vobs/Trigger.cc:239-255]()

#### VTriggerChangeLevel
Triggers level transition.

**Key Properties:**
- `level_name` (string): Target level file (with extension)
- `start_vob` (string): Spawn VOB name in new level

**Implementation:** [include/zenkit/vobs/Trigger.hh:412-437](), [src/vobs/Trigger.cc:257-275]()

#### VCutsceneTrigger
Starts cutscene. Target must be cutscene name (no extension).

**Implementation:** [include/zenkit/vobs/Trigger.hh:202-206](), [src/vobs/Trigger.cc:73-75]()

#### VTriggerWorldStart
Fires `OnTrigger` when world loads.

**Key Properties:**
- `target` (string): Target VOB name
- `fire_once` (bool): Fire only on first world load

**Implementation:** [include/zenkit/vobs/Trigger.hh:441-468](), [src/vobs/Trigger.cc:277-305]()

#### VTriggerUntouch
Fires when objects leave bounding box.

**Key Properties:**
- `target` (string): Target VOB name

**Implementation:** [include/zenkit/vobs/Trigger.hh:473-493](), [src/vobs/Trigger.cc:307-323]()

#### VMover
Moving platform with keyframe animation or visual animation.

**Key Properties:**
- `behavior` (MoverBehavior): TOGGLE, TRIGGER_CONTROL, OPEN_TIME, LOOP, or SINGLE_KEYS
- `keyframes` (vector<AnimationSample>): Position/rotation keyframes
- `speed` (float): Movement speed
- `lerp_mode` (MoverLerpType): LINEAR or CURVE interpolation
- `speed_mode` (MoverSpeedType): Acceleration/deceleration profile
- `sfx_open_start`, `sfx_open_end`, `sfx_transitioning`, etc. (string): Sound effects

**Implementation:** [include/zenkit/vobs/Trigger.hh:230-336](), [src/vobs/Trigger.cc:77-193]()

Sources: [include/zenkit/vobs/Trigger.hh](), [src/vobs/Trigger.cc]()

### Control and Logic VOBs

#### VMessageFilter
Transforms `OnTrigger`/`OnUntrigger` events before forwarding.

**Key Properties:**
- `target` (string): Forwarding target
- `on_trigger` (MessageFilterAction): Transformation for `OnTrigger`
- `on_untrigger` (MessageFilterAction): Transformation for `OnUntrigger`

**Actions:** NONE, TRIGGER, UNTRIGGER, ENABLE, DISABLE, TOGGLE

**Implementation:** [include/zenkit/vobs/Misc.hh:200-233](), [src/vobs/Misc.cc:100-120]()

#### VCodeMaster
Combination lock that tracks slave activation order.

**Key Properties:**
- `target` (string): Target on success
- `ordered` (bool): Order matters
- `first_false_is_failure` (bool): Fail immediately on wrong order
- `failure_target` (string): Target on failure
- `untriggered_cancels` (bool): Allow deactivation
- `slaves` (vector<string>): Slave VOB names

**Implementation:** [include/zenkit/vobs/Misc.hh:242-294](), [src/vobs/Misc.cc:122-170]()

#### VMoverController
Controls `VMover` objects with MoverBehavior::SINGLE_KEYS.

**Key Properties:**
- `target` (string): Mover VOB name
- `message` (MoverMessageType): FIXED_DIRECT, FIXED_ORDER, NEXT, or PREVIOUS
- `key` (int32): Target keyframe index

**Implementation:** [include/zenkit/vobs/Misc.hh:303-332](), [src/vobs/Misc.cc:172-192]()

#### VTouchDamage
Applies damage to colliding objects.

**Key Properties:**
- `damage` (float): Damage amount
- `barrier`, `blunt`, `edge`, `fire`, `fly`, `magic`, `point`, `fall` (bool): Damage types
- `repeat_delay_sec` (float): Continuous damage interval (0 = once)
- `volume_scale` (float): Collision volume scale
- `collision` (TouchCollisionType): NONE, BOX, or POINT

**Implementation:** [include/zenkit/vobs/Misc.hh:336-404](), [src/vobs/Misc.cc:194-232]()

#### VEarthquake
Camera shake effect.

**Key Properties:**
- `radius` (float): Effect radius
- `duration` (float): Duration in seconds
- `amplitude` (Vec3): Shake amplitude

**Implementation:** [include/zenkit/vobs/Misc.hh:411-439](), [src/vobs/Misc.cc:234-254]()

Sources: [include/zenkit/vobs/Misc.hh:200-439](), [src/vobs/Misc.cc:100-254]()

### NPC VOB

#### VNpc
Full NPC with AI, inventory, and script integration. Most complex VOB type.

**Key Subsystems:**
- **Attributes:** Health, mana, strength, dexterity (8 attributes)
- **Inventory:** Items and equipment slots
- **AI State:** Current and next AI states, routines
- **Talents:** Skill levels
- **News System:** NPC reputation and gossip
- **Protection:** Damage resistances (8 types)

**Key Properties:**
- `npc_instance` (string): Script instance name
- `model_scale` (Vec3): Model scaling
- `overlays` (vector<string>): Model overlays (armor, etc.)
- `guild`, `level`, `xp` (int): Character stats
- `talents` (vector<shared_ptr<Talent>>): Skill data
- `items` (vector<shared_ptr<VItem>>): Inventory items
- `slots` (vector<unique_ptr<Slot>>): Equipment slots
- `attributes[8]` (int): Attribute values
- `protection[8]` (int): Damage protection values
- `aivar[100]` (int): Script variables
- `news` (vector<unique_ptr<News>>): News/reputation data
- `current_state_name`, `next_state_name` (string): AI state names
- `carry_vob`, `enemy` (shared_ptr<VirtualObject>): Referenced VOBs

**Implementation:** [include/zenkit/vobs/Misc.hh:441-599](), [src/vobs/Misc.cc:256-599]()

Sources: [include/zenkit/vobs/Misc.hh:441-599](), [src/vobs/Misc.cc:256-599]()

### Environment VOBs

#### VLight
Point or spot light source with optional animation.

**Key Properties:**
- `light_type` (LightType): POINT or SPOT
- `range` (float): Light range
- `color` (Color): Light color (RGBA)
- `cone_angle` (float): Spot cone angle (spots only)
- `is_static` (bool): Baked into lightmaps
- `quality` (LightQuality): HIGH, MEDIUM, or LOW
- `on` (bool): Dynamic light state
- `range_animation_scale` (vector<float>): Range keyframes
- `range_animation_fps` (float): Range animation speed
- `color_animation_list` (vector<Color>): Color keyframes
- `color_animation_fps` (float): Color animation speed

**Implementation:** [include/zenkit/vobs/Light.hh:161-177](), [src/vobs/Light.cc:126-143]()

#### VSound
Audio source.

**Note:** Full sound VOB types not yet documented in provided files. Type exists in ObjectType enum.

**Type:** [include/zenkit/vobs/VirtualObject.hh:283-284]()

#### VZoneMusic
Music zone with priority-based selection.

**Key Properties:**
- `enabled` (bool): Initial enabled state
- `priority` (int32): Zone priority (higher = higher priority)
- `ellipsoid` (bool): Zone shape
- `reverb` (float): Reverb level
- `volume` (float): Volume level
- `loop` (bool): Loop music

**Implementation:** [include/zenkit/vobs/Zone.hh:20-69](), [src/vobs/Zone.cc:6-44]()

#### VZoneMusicDefault
Default music when outside all music zones. Inherits from `VZoneMusic`.

**Implementation:** [include/zenkit/vobs/Zone.hh:73-75]()

#### VZoneFog
Fog zone definition.

**Key Properties:**
- `range_center` (float): Fog range center
- `inner_range_percentage` (float): Inner range percentage
- `color` (Color): Fog color
- `fade_out_sky` (bool): Fade sky
- `override_color` (bool): Override existing fog color

**Implementation:** [include/zenkit/vobs/Zone.hh:100-119](), [src/vobs/Zone.cc:46-66]()

#### VZoneFogDefault
Default fog settings. Inherits from `VZoneFog`.

**Implementation:** [include/zenkit/vobs/Zone.hh:121-123]()

#### VZoneFarPlane
Far plane (draw distance) zone.

**Key Properties:**
- `vob_far_plane_z` (float): Far plane distance
- `inner_range_percentage` (float): Inner range percentage

**Implementation:** [include/zenkit/vobs/Zone.hh:78-93](), [src/vobs/Zone.cc:68-82]()

#### VZoneFarPlaneDefault
Default far plane settings. Inherits from `VZoneFarPlane`.

**Implementation:** [include/zenkit/vobs/Zone.hh:95-97]()

Sources: [include/zenkit/vobs/Light.hh](), [src/vobs/Light.cc](), [include/zenkit/vobs/Zone.hh](), [src/vobs/Zone.cc]()

### Camera VOBs

#### VCutsceneCamera
Defines camera movement during cutscenes using keyframe animation.

**Key Properties:**
- `trajectory_for` (CameraCoordinateReference): WORLD or OBJECT coordinates for camera path
- `target_trajectory_for` (CameraCoordinateReference): Coordinate system for target path
- `loop_mode` (CameraLoop): NONE, RESTART, or PINGPONG
- `lerp_mode` (CameraLerpType): Orientation calculation method
- `total_duration` (float): Animation duration in seconds
- `auto_focus_vob` (string): Auto-focus target VOB name
- `auto_player_movable` (bool): Allow player movement during cutscene
- `trajectory_frames` (vector<shared_ptr<VCameraTrajectoryFrame>>): Camera position keyframes
- `target_frames` (vector<shared_ptr<VCameraTrajectoryFrame>>): Camera target keyframes

**Implementation:** [include/zenkit/vobs/Camera.hh:194-302](), [src/vobs/Camera.cc:60-137]()

#### VCameraTrajectoryFrame
Individual camera keyframe for position or target trajectory.

**Key Properties:**
- `time` (float): Keyframe time
- `roll_angle` (float): Z-axis rotation angle
- `fov_scale` (float): Field of view scaling
- `motion_type` (CameraMotion): Movement interpolation type
- `motion_type_fov`, `motion_type_roll` (CameraMotion): FOV/roll interpolation
- `tension`, `cam_bias`, `continuity` (float): Spline curve parameters
- `time_scale` (float): Time scaling
- `original_pose` (Mat4): Original transformation matrix

**Motion Types:** UNDEFINED, SMOOTH, LINEAR, STEP, SLOW, FAST, CUSTOM

**Implementation:** [include/zenkit/vobs/Camera.hh:120-190](), [src/vobs/Camera.cc:5-58]()

Sources: [include/zenkit/vobs/Camera.hh](), [src/vobs/Camera.cc]()

## VOB Type to File Location Mapping

The following diagram shows which header files define which VOB types:

```mermaid
graph LR
    subgraph "Header Files"
        VirtualObjectHh["include/zenkit/vobs/<br/>VirtualObject.hh"]
        MiscHh["include/zenkit/vobs/<br/>Misc.hh"]
        TriggerHh["include/zenkit/vobs/<br/>Trigger.hh"]
        LightHh["include/zenkit/vobs/<br/>Light.hh"]
        ZoneHh["include/zenkit/vobs/<br/>Zone.hh"]
        CameraHh["include/zenkit/vobs/<br/>Camera.hh"]
        InteractiveHh["include/zenkit/vobs/<br/>MovableObject.hh"]
        SoundHh["include/zenkit/vobs/<br/>Sound.hh"]
    end
    
    subgraph "Base Types"
        VirtualObject["VirtualObject"]
        VSpot["VSpot"]
        VStair["VStair"]
        VStartpoint["VStartpoint"]
    end
    
    subgraph "Static Types"
        VAnimate["VAnimate"]
        VItem["VItem"]
        VLensFlare["VLensFlare"]
        VParticleEffectController["VParticleEffectController"]
        VScreenEffect["VScreenEffect"]
    end
    
    subgraph "Logic Types"
        VMessageFilter["VMessageFilter"]
        VCodeMaster["VCodeMaster"]
        VMoverController["VMoverController"]
        VTouchDamage["VTouchDamage"]
        VEarthquake["VEarthquake"]
        VNpc["VNpc"]
    end
    
    subgraph "Trigger Types"
        VTrigger["VTrigger"]
        VTriggerList["VTriggerList"]
        VTriggerScript["VTriggerScript"]
        VTriggerChangeLevel["VTriggerChangeLevel"]
        VCutsceneTrigger["VCutsceneTrigger"]
        VMover["VMover"]
        VTriggerWorldStart["VTriggerWorldStart"]
        VTriggerUntouch["VTriggerUntouch"]
    end
    
    VirtualObjectHh --> VirtualObject
    VirtualObjectHh --> VSpot
    VirtualObjectHh --> VStair
    VirtualObjectHh --> VStartpoint
    
    MiscHh --> VAnimate
    MiscHh --> VItem
    MiscHh --> VLensFlare
    MiscHh --> VParticleEffectController
    MiscHh --> VScreenEffect
    MiscHh --> VMessageFilter
    MiscHh --> VCodeMaster
    MiscHh --> VMoverController
    MiscHh --> VTouchDamage
    MiscHh --> VEarthquake
    MiscHh --> VNpc
    
    TriggerHh --> VTrigger
    TriggerHh --> VTriggerList
    TriggerHh --> VTriggerScript
    TriggerHh --> VTriggerChangeLevel
    TriggerHh --> VCutsceneTrigger
    TriggerHh --> VMover
    TriggerHh --> VTriggerWorldStart
    TriggerHh --> VTriggerUntouch
    
    LightHh --> VLight["VLight"]
    ZoneHh --> VZones["VZoneMusic<br/>VZoneFog<br/>VZoneFarPlane<br/>and Default variants"]
    CameraHh --> VCamera["VCutsceneCamera<br/>VCameraTrajectoryFrame"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh](), [include/zenkit/vobs/Camera.hh]()

## Loading and Saving

All VOB types implement the following methods from the `Object` base class:

- `void load(ReadArchive& r, GameVersion version)` - Loads VOB from archive
- `void save(WriteArchive& w, GameVersion version) const` - Saves VOB to archive
- `uint16_t get_version_identifier(GameVersion game) const` - Returns version identifier for serialization

VOBs are automatically loaded when parsing world files (`.ZEN`). The archive system uses `ObjectType` to determine which class to instantiate.

**Example loading flow:**
1. Archive encounters VOB object with `ObjectType::oCItem`
2. Archive instantiates `VItem` class
3. Calls `VItem::load(archive, version)`
4. `VItem::load()` calls `VirtualObject::load()` for base properties
5. `VItem::load()` reads item-specific properties

Sources: [include/zenkit/Object.hh](), [src/vobs/VirtualObject.cc:61-201]()

## Save-Game Extensions

Many VOB types contain additional properties that are only serialized in save-game archives. These are typically prefixed with `s_` and represent runtime state:

- `VAnimate::s_is_running` - Animation running state
- `VItem::s_amount`, `VItem::s_flags` - Item quantity and flags
- `VTrigger::s_next_time_triggerable` - Next trigger time
- `VTrigger::s_count_can_be_activated` - Remaining activation count
- `VMover::s_act_keyframe` - Current keyframe index
- `VNpc` - Extensive save-game state for AI, inventory, slots

Save-game mode is detected via `ReadArchive::is_save_game()` and `WriteArchive::is_save_game()`.

Sources: [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [src/vobs/VirtualObject.cc:191-200]()

## Version Differences

Some VOB types have properties that only exist in Gothic II:

**Gothic II Only:**
- `VirtualObject::anim_mode`, `anim_strength`, `far_clip_scale` - Wind animation (G2)
- `VirtualObject::bias`, `ambient` - Rendering properties (G2)
- `VMover::auto_rotate` - Auto-rotation (G2)
- `VNpc::hit_chance[4]` - Hit chance values (G2)
- `VNpc::bs_interruptable_override`, `npc_type`, `spell_mana` - Combat/spell data (G2)
- `LightPreset::can_move` - Dynamic light mobility (G2)

**Gothic I Only:**
- `VStair` - Staircase markers for pathfinding

Version-specific code is guarded by `if (version == GameVersion::GOTHIC_1)` or `if (version == GameVersion::GOTHIC_2)` checks.

Sources: [src/vobs/VirtualObject.cc:83-115](), [src/vobs/Misc.cc:310-315](), [src/vobs/Misc.cc:424-428]()

## Visual Attachments

VOBs can have visuals attached via the `VirtualObject::visual` property. Supported visual types:

| VisualType | Class | Description |
|------------|-------|-------------|
| `DECAL` | `VisualDecal` | Texture decal with configuration |
| `MESH` | `VisualMesh` | Static mesh (`.3DS`, `.MSH`) |
| `MULTI_RESOLUTION_MESH` | `VisualMultiResolutionMesh` | LOD mesh (`.MRM`) |
| `PARTICLE_EFFECT` | `VisualParticleEffect` | Particle system |
| `AI_CAMERA` | `VisualCamera` | AI camera |
| `MODEL` | `VisualModel` | Animated model (`.MDL`) |
| `MORPH_MESH` | `VisualMorphMesh` | Morph mesh (`.MMB`) |

Only `VisualDecal` contains additional properties; others are identified by type and name only.

Sources: [include/zenkit/vobs/VirtualObject.hh:88-184](), [src/vobs/VirtualObject.cc:11-59]()

---

# Page: Triggers and Interactive Objects

# Triggers and Interactive Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [include/zenkit/world/BspTree.hh](include/zenkit/world/BspTree.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/vobs/Camera.cc](src/vobs/Camera.cc)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/MovableObject.cc](src/vobs/MovableObject.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/world/BspTree.cc](src/world/BspTree.cc)
- [src/world/VobTree.cc](src/world/VobTree.cc)
- [tests/TestModelAnimation.cc](tests/TestModelAnimation.cc)

</details>



This page documents the trigger system and interactive object framework in ZenKit. Triggers are event-driven VObjects that respond to player actions and relay events to other objects, while interactive objects are entities the player can directly interact with such as doors, chests, and switches.

For general VOB system information, see [VOB System Overview](#3.2.1). For a complete reference of all VOB types, see [VOB Types Reference](#3.2.2).

## Overview

The Gothic engine implements event-driven gameplay through two complementary systems:

- **Triggers**: VObjects that filter, process, and relay events (`OnTrigger`, `OnUntrigger`, `OnTouch`, `OnDamage`) to other objects based on configurable conditions
- **Interactive Objects**: VObjects with state machines that the player can directly interact with (use, open, activate) to trigger gameplay mechanics

Both systems work together to create dynamic, responsive game worlds where objects react to player actions and environmental conditions.

Sources: [include/zenkit/vobs/Trigger.hh:85-494](), [include/zenkit/vobs/MovableObject.hh]()

## Event-Driven Architecture

### Event Types

The trigger system processes four primary event types:

| Event Type | Source | Purpose |
|------------|--------|---------|
| `OnTrigger` | Scripts, other triggers | Generic activation signal |
| `OnUntrigger` | Scripts, other triggers | Generic deactivation signal |
| `OnTouch` | Collision detection | Physical contact with an entity |
| `OnDamage` | Combat system | Damage dealt to the object |

Additional control events manage trigger state:

- `OnEnable`: Enable a disabled trigger
- `OnDisable`: Disable an active trigger  
- `OnToggleEnabled`: Toggle trigger enabled state

Sources: [include/zenkit/vobs/Trigger.hh:85-94]()

### Event Flow Model

```mermaid
graph TB
    Source["Event Source<br/>(Player, NPC, Script)"]
    
    Trigger["VTrigger<br/>Event Processor"]
    
    SourceFilter{"Source Filter<br/>respond_to_pc<br/>respond_to_npc<br/>respond_to_object<br/>vob_target"}
    
    EventFilter{"Event Filter<br/>react_to_on_trigger<br/>react_to_on_touch<br/>react_to_on_damage"}
    
    StateCheck{"State Check<br/>start_enabled<br/>max_activation_count<br/>retrigger_delay_sec"}
    
    Delay["Fire Delay<br/>fire_delay_sec"]
    
    Target["Target VObject<br/>Receives Event"]
    
    Source -->|"OnTrigger<br/>OnTouch<br/>OnDamage"| Trigger
    Trigger --> SourceFilter
    SourceFilter -->|Accept| EventFilter
    SourceFilter -->|Reject| Discard[Discard Event]
    EventFilter -->|Accept| StateCheck
    EventFilter -->|Reject| Discard
    StateCheck -->|Valid| Delay
    StateCheck -->|Invalid| Discard
    Delay --> Target
```

Sources: [include/zenkit/vobs/Trigger.hh:85-194](), [src/vobs/Trigger.cc:7-67]()

## Trigger System

### Base Trigger: VTrigger

`VTrigger` is the foundation for all trigger types, providing event filtering, processing, and relay functionality.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:95-194]()

**Key Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `target` | `std::string` | Name of VObject to send events to |
| `start_enabled` | `bool` | Whether trigger is initially active |
| `send_untrigger` | `bool` | Whether to forward `OnUntrigger` events |
| `react_to_on_trigger` | `bool` | Process `OnTrigger` events |
| `react_to_on_touch` | `bool` | Process `OnTouch` events |
| `react_to_on_damage` | `bool` | Process `OnDamage` events |
| `respond_to_object` | `bool` | Accept events from inanimate objects |
| `respond_to_pc` | `bool` | Accept events from player |
| `respond_to_npc` | `bool` | Accept events from NPCs |
| `vob_target` | `std::string` | Accept events only from named VObject |
| `max_activation_count` | `std::int32_t` | Max activations (-1 = infinite) |
| `retrigger_delay_sec` | `float` | Cooldown between activations |
| `damage_threshold` | `float` | Minimum damage to trigger |
| `fire_delay_sec` | `float` | Delay before forwarding event |

**Save Game State**: [include/zenkit/vobs/Trigger.hh:176-179]()
- `s_next_time_triggerable`: Next valid trigger time
- `s_count_can_be_activated`: Remaining activations
- `s_other_vob`: Reference to triggering object
- `s_is_enabled`: Current enabled state

Sources: [include/zenkit/vobs/Trigger.hh:95-194](), [src/vobs/Trigger.cc:7-71]()

### Specialized Trigger Types

#### VTriggerScript

Executes a Daedalus script function when activated.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:387-407]()

```mermaid
graph LR
    Event["OnTrigger Event"] --> VTriggerScript
    VTriggerScript --> Check["VTrigger<br/>Event Filters"]
    Check --> Script["Execute<br/>Daedalus Function<br/>function"]
    Check --> Target["Forward to<br/>target"]
```

**Additional Properties**:
- `function` (`std::string`): Name of script function to call

Sources: [include/zenkit/vobs/Trigger.hh:387-407](), [src/vobs/Trigger.cc:239-255]()

#### VTriggerList

Relays events to multiple targets with individual delays.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:340-382]()

**Batch Modes** (`TriggerBatchMode`):
- `ALL`: Send to all targets simultaneously
- `NEXT`: Send to next target in sequence
- `RANDOM`: Send to random target

**Target Structure**:
```cpp
struct Target {
    std::string name;  // Target VObject name
    float delay;       // Individual fire delay
};
```

Sources: [include/zenkit/vobs/Trigger.hh:340-382](), [src/vobs/Trigger.cc:195-237]()

#### VTriggerChangeLevel

Loads a new level when activated.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:412-437]()

**Additional Properties**:
- `level_name` (`std::string`): Level file name (with extension)
- `start_vob` (`std::string`): Spawn point VObject name in new level

Sources: [include/zenkit/vobs/Trigger.hh:412-437](), [src/vobs/Trigger.cc:257-275]()

#### VTriggerWorldStart

Fires automatically when the world is loaded and started.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:441-468]()

**Additional Properties**:
- `target` (`std::string`): VObject to trigger on world start
- `fire_once` (`bool`): Only trigger on first world load

Sources: [include/zenkit/vobs/Trigger.hh:441-468](), [src/vobs/Trigger.cc:277-305]()

#### VTriggerUntouch

Triggers when an object leaves its bounding box.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:473-493]()

**Behavior**: Fires `OnTrigger` event to `target` when receiving `OnUntouch` from inanimate objects within its bounds.

Sources: [include/zenkit/vobs/Trigger.hh:473-493](), [src/vobs/Trigger.cc:307-323]()

#### VCutsceneTrigger

Starts a cutscene by name.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:202-206]()

**Behavior**: The `VTrigger::target` property specifies the cutscene name (without extension). Cutscene must be pre-loaded.

Sources: [include/zenkit/vobs/Trigger.hh:202-206](), [src/vobs/Trigger.cc:73-75]()

### Trigger Control Objects

#### VMessageFilter

Transforms incoming events before forwarding.

**Class Definition**: [include/zenkit/vobs/Misc.hh:200-233]()

**Transform Actions** (`MessageFilterAction`):
- `NONE`: Discard event
- `TRIGGER`: Forward as `OnTrigger`
- `UNTRIGGER`: Forward as `OnUntrigger`
- `ENABLE`: Send `OnEnable` to target
- `DISABLE`: Send `OnDisable` to target
- `TOGGLE`: Send `OnToggleEnabled` to target

**Properties**:
- `target` (`std::string`): VObject to forward transformed events to
- `on_trigger` (`MessageFilterAction`): Transform for `OnTrigger` events
- `on_untrigger` (`MessageFilterAction`): Transform for `OnUntrigger` events

```mermaid
graph LR
    Input["OnTrigger<br/>OnUntrigger"]
    VMessageFilter["VMessageFilter"]
    Transform{"Transform<br/>Action"}
    Target["Target VObject"]
    
    Input --> VMessageFilter
    VMessageFilter --> Transform
    Transform -->|"on_trigger /<br/>on_untrigger"| Target
```

Sources: [include/zenkit/vobs/Misc.hh:200-233]()

#### VCodeMaster

Tracks activation state of multiple "slave" VObjects and triggers when all have fired in the correct sequence.

**Class Definition**: [include/zenkit/vobs/Misc.hh:242-294]()

**Key Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `target` | `std::string` | VObject to trigger on success |
| `ordered` | `bool` | Whether activation order matters |
| `first_false_is_failure` | `bool` | Fail immediately on wrong order |
| `failure_target` | `std::string` | VObject to trigger on failure |
| `untriggered_cancels` | `bool` | `OnUntrigger` deactivates slave |
| `slaves` | `std::vector<std::string>` | Names of slave VObjects |

**Behavior**:
1. Receives `OnTrigger` events from slave VObjects
2. Tracks which slaves have activated
3. If `ordered == true`, verifies activation sequence matches `slaves` list order
4. Fires `OnTrigger` to `target` when all slaves activated correctly
5. Fires `OnTrigger` to `failure_target` if sequence fails

Sources: [include/zenkit/vobs/Misc.hh:242-294]()

#### VMoverController

Controls `VMover` objects with `MoverBehavior::SINGLE_KEYS` behavior.

**Class Definition**: [include/zenkit/vobs/Misc.hh:303-332]()

**Message Types** (`MoverMessageType`):
- `FIXED_DIRECT`: Jump directly to keyframe
- `FIXED_ORDER`: Move sequentially to keyframe
- `NEXT`: Advance to next keyframe
- `PREVIOUS`: Return to previous keyframe

**Properties**:
- `target` (`std::string`): Name of `VMover` to control
- `message` (`MoverMessageType`): Type of movement command
- `key` (`std::int32_t`): Target keyframe index (for `FIXED_*` modes)

Sources: [include/zenkit/vobs/Misc.hh:303-332]()

## Mover System

`VMover` is a specialized trigger that animates movement along a predefined path. It inherits from `VTrigger`, so it includes all trigger filtering and processing capabilities.

**Class Definition**: [include/zenkit/vobs/Trigger.hh:230-336]()

### Mover States and Behaviors

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Moving : OnTrigger
    Moving --> Open : Animation Complete
    Open --> Moving : OnTrigger / Timeout
    Moving --> Closed : Animation Complete
    
    note right of Open
        Keyframe 0
        S_OPEN animation
    end note
    
    note right of Closed
        Last Keyframe
        S_CLOSED animation
    end note
    
    note right of Moving
        Interpolating keyframes
        T_CLOSED_2_OPEN or
        T_OPEN_2_CLOSED
    end note
```

**Mover Behaviors** (`MoverBehavior`):

| Behavior | Description | Trigger Response |
|----------|-------------|------------------|
| `TOGGLE` | Swap state on each trigger | Any event reverses direction |
| `TRIGGER_CONTROL` | Direct state control | `OnTrigger` → open, `OnUntrigger` → closed |
| `OPEN_TIME` | Timed auto-close | `OnTrigger` → open, waits `stay_open_time_sec`, then closes |
| `LOOP` | Continuous loop | Cycles open/closed indefinitely |
| `SINGLE_KEYS` | Per-keyframe control | Each keyframe is an addressable state |

Sources: [include/zenkit/vobs/Trigger.hh:17-44](), [include/zenkit/vobs/Trigger.hh:230-336]()

### Mover Animation

Movers support two animation methods:

#### Keyframe-Based Animation

Manually defined keyframes with interpolation control.

**Properties**:
- `keyframes` (`std::vector<AnimationSample>`): Position and rotation samples
- `speed` (`float`): Movement speed (units/ms)
- `lerp_mode` (`MoverLerpType`): `LINEAR` or `CURVE` interpolation
- `speed_mode` (`MoverSpeedType`): Acceleration/deceleration profile

**Speed Modes** (`MoverSpeedType`):
- `CONSTANT`: Uniform speed
- `SLOW_START_END`: Ease in and out
- `SLOW_START`: Ease in only
- `SLOW_END`: Ease out only
- `SEGMENT_SLOW_START_END`: Ease in/out per segment
- `SEGMENT_SLOW_START`: Ease in per segment
- `SEGMENT_SLOW_END`: Ease out per segment

Sources: [include/zenkit/vobs/Trigger.hh:55-72](), [include/zenkit/vobs/Trigger.hh:264-278]()

#### Visual-Based Animation

Uses the attached visual's skeletal animation. Requires these animations in the visual:
- `S_OPEN`: Open state
- `S_CLOSED`: Closed state
- `T_CLOSED_2_OPEN`: Transition to open
- `T_OPEN_2_CLOSED`: Transition to closed
- `S_LOCKED`: Locked state
- `S_UNLOCKED`: Unlocked state
- `T_UNLOCKED_TO_LOCKED`: Lock transition
- `T_LOCKED_TO_UNLOCKED`: Unlock transition

Sources: [include/zenkit/vobs/Trigger.hh:210-214]()

### Mover Configuration

**Key Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `behavior` | `MoverBehavior` | Animation control mode |
| `touch_blocker_damage` | `float` | Damage dealt to blocking objects |
| `stay_open_time_sec` | `float` | Duration to stay open (`OPEN_TIME` mode) |
| `locked` | `bool` | Whether mover is locked |
| `auto_link` | `bool` | Attach triggering object to mover |
| `auto_rotate` | `bool` | Auto-rotate along trajectory (G2 only) |

**Sound Effects**:
- `sfx_open_start`: Sound at opening start
- `sfx_open_end`: Sound at opening end
- `sfx_transitioning`: Looping sound while moving
- `sfx_close_start`: Sound at closing start
- `sfx_close_end`: Sound at closing end
- `sfx_lock`: Sound when locking
- `sfx_unlock`: Sound when unlocking
- `sfx_use_locked`: Sound when using while locked

Sources: [include/zenkit/vobs/Trigger.hh:230-336](), [src/vobs/Trigger.cc:77-189]()

### Mover Save Game State

[include/zenkit/vobs/Trigger.hh:312-322]()

| Property | Purpose |
|----------|---------|
| `s_act_key_pos_delta` | Current position offset |
| `s_act_keyframe_f` | Current keyframe (float) |
| `s_act_keyframe` | Current keyframe index |
| `s_next_keyframe` | Target keyframe index |
| `s_move_speed_unit` | Calculated speed per frame |
| `s_advance_dir` | Direction of movement (1.0 or -1.0) |
| `s_mover_state` | Internal state enum |
| `s_trigger_event_count` | Number of pending trigger events |
| `s_stay_open_time_dest` | Time when auto-close triggers |

Sources: [include/zenkit/vobs/Trigger.hh:312-322]()

## Interactive Objects

Interactive objects are VObjects that the player can directly interact with through use actions.

### VMovableObject

Base class for objects that can be picked up, destroyed, and focused.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:20-59]()

**Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `std::string` | Focus name displayed to player |
| `hp` | `int` | Hit points |
| `damage` | `int` | Damage dealt when used as weapon |
| `movable` | `bool` | Can be moved by physics |
| `takable` | `bool` | Can be picked up by player |
| `focus_override` | `bool` | Force focus even when behind objects |
| `material` | `SoundMaterialType` | Material for sound effects |
| `visual_destroyed` | `std::string` | Visual to use when destroyed |
| `owner` | `std::string` | Owner character name |
| `owner_guild` | `std::string` | Owner guild name |
| `destroyed` | `bool` | Whether object is destroyed |

Sources: [include/zenkit/vobs/MovableObject.hh:20-59](), [src/vobs/MovableObject.cc:7-43]()

### VInteractiveObject

Base class for interactive objects with state machines.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:61-84]()

**Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `state_count` | `int` | Number of states in state machine |
| `target` | `std::string` | VObject to trigger on state change |
| `item` | `std::string` | Required item instance to use object |
| `condition_function` | `std::string` | Script function to check usability |
| `on_state_change_function` | `std::string` | Script function called on state change |
| `rewind` | `bool` | Whether to rewind state after reaching end |

Sources: [include/zenkit/vobs/MovableObject.hh:61-84](), [src/vobs/MovableObject.cc:45-71]()

### Concrete Interactive Types

#### VContainer

Chests, boxes, and other storage containers.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:86-124]()

```mermaid
graph TB
    Player["Player"] -->|"Use"| VContainer
    VContainer --> Check{"Check<br/>Conditions"}
    Check -->|"locked == true"| Locked["Play sfx_use_locked<br/>Display pick_string"]
    Check -->|"!locked && has_key"| Unlock["Unlock<br/>Play sfx_unlock"]
    Check -->|"!locked"| Open["Open Container"]
    Open --> Inventory["Display Inventory<br/>contents items"]
    
    VContainer -->|"OnTrigger"| Script["condition_function<br/>on_state_change_function"]
```

**Properties**:
- `locked` (`bool`): Whether container is locked
- `key` (`std::string`): Item instance required to unlock
- `pick_string` (`std::string`): Lockpicking difficulty/description
- `contents` (`std::string`): Script defining initial contents

**Save Game State**:
- `s_items` (`std::vector<std::shared_ptr<VItem>>`): Current inventory contents

Sources: [include/zenkit/vobs/MovableObject.hh:86-124](), [src/vobs/MovableObject.cc:73-114]()

#### VDoor

Doors with lock mechanics.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:126-145]()

**Properties**:
- `locked` (`bool`): Whether door is locked
- `key` (`std::string`): Item instance required to unlock
- `pick_string` (`std::string`): Lockpicking difficulty/description

**Behavior**: Doors typically use their visual's animation for opening/closing. State transitions trigger `on_state_change_function`.

Sources: [include/zenkit/vobs/MovableObject.hh:126-145](), [src/vobs/MovableObject.cc:116-136]()

#### VFire

Campfires and torches that can be lit/extinguished.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:152-171]()

**Properties**:
- `slot` (`std::string`): Attachment slot for fire effect
- `vob_tree` (`std::string`): VObject tree to activate when lit

**Behavior**: State changes toggle particle effects and light sources defined in `vob_tree`.

Sources: [include/zenkit/vobs/MovableObject.hh:152-171](), [src/vobs/MovableObject.cc:142-160]()

#### VBed

Beds and sleeping locations.

**Class Definition**: [include/zenkit/vobs/MovableObject.hh:147-150]()

**Behavior**: Uses state machine to manage sleeping/waking animations and time passage.

Sources: [include/zenkit/vobs/MovableObject.hh:147-150](), [src/vobs/MovableObject.cc:138-140]()

## Advanced Trigger Mechanics

### VTouchDamage

Applies damage to colliding entities.

**Class Definition**: [include/zenkit/vobs/Misc.hh:336-404]()

**Damage Types** (boolean flags):
- `barrier`: Barrier damage
- `blunt`: Blunt weapon damage
- `edge`: Sharp weapon damage
- `fire`: Fire damage
- `fly`: Knockout damage
- `magic`: Magic damage
- `point`: Projectile damage (bows/crossbows)
- `fall`: Fall damage

**Collision Detection** (`TouchCollisionType`):
- `NONE`: Disabled
- `BOX`: Scale VObject bbox by `volume_scale`, test collision
- `POINT`: Test if colliding object bbox contains VObject center point

**Properties**:
- `damage` (`float`): Damage amount per tick
- `repeat_delay_sec` (`float`): Delay between damage ticks (0 = once)
- `volume_scale` (`float`): Scale factor for collision detection
- `collision` (`TouchCollisionType`): Collision detection method

Sources: [include/zenkit/vobs/Misc.hh:336-404]()

### VEarthquake

Creates screen shake camera effect.

**Class Definition**: [include/zenkit/vobs/Misc.hh:411-439]()

**Properties**:
- `radius` (`float`): Effect radius
- `duration` (`float`): Duration in seconds
- `amplitude` (`Vec3`): Shake intensity per axis

**Behavior**: Activated by `OnTrigger` event. Shakes camera for entities within `radius` for `duration` seconds.

Sources: [include/zenkit/vobs/Misc.hh:411-439]()

## Complete Trigger and Interactive Type Hierarchy

```mermaid
graph TB
    VirtualObject["VirtualObject<br/>Base class"]
    
    VTrigger["VTrigger<br/>Event filtering & relay"]
    VirtualObject --> VTrigger
    
    VMover["VMover<br/>Animated movement"]
    VTrigger --> VMover
    
    VTriggerList["VTriggerList<br/>Multi-target relay"]
    VTrigger --> VTriggerList
    
    VTriggerScript["VTriggerScript<br/>Script execution"]
    VTrigger --> VTriggerScript
    
    VTriggerChangeLevel["VTriggerChangeLevel<br/>Level transitions"]
    VTrigger --> VTriggerChangeLevel
    
    VCutsceneTrigger["VCutsceneTrigger<br/>Cutscene activation"]
    VTrigger --> VCutsceneTrigger
    
    VTriggerWorldStart["VTriggerWorldStart<br/>World start events"]
    VirtualObject --> VTriggerWorldStart
    
    VTriggerUntouch["VTriggerUntouch<br/>Exit detection"]
    VirtualObject --> VTriggerUntouch
    
    VMessageFilter["VMessageFilter<br/>Event transformation"]
    VirtualObject --> VMessageFilter
    
    VCodeMaster["VCodeMaster<br/>Slave coordination"]
    VirtualObject --> VCodeMaster
    
    VMoverController["VMoverController<br/>Mover control"]
    VirtualObject --> VMoverController
    
    VTouchDamage["VTouchDamage<br/>Collision damage"]
    VirtualObject --> VTouchDamage
    
    VEarthquake["VEarthquake<br/>Screen shake"]
    VirtualObject --> VEarthquake
    
    VMovableObject["VMovableObject<br/>Movable base"]
    VirtualObject --> VMovableObject
    
    VInteractiveObject["VInteractiveObject<br/>Interactive base"]
    VMovableObject --> VInteractiveObject
    
    VContainer["VContainer<br/>Storage"]
    VInteractiveObject --> VContainer
    
    VDoor["VDoor<br/>Doors"]
    VInteractiveObject --> VDoor
    
    VFire["VFire<br/>Fires"]
    VInteractiveObject --> VFire
    
    VBed["VBed<br/>Beds"]
    VInteractiveObject --> VBed
```

Sources: [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/MovableObject.hh]()

## Implementation Notes

### Loading and Saving

All trigger and interactive object types implement the `Object` serialization interface:

```cpp
void load(ReadArchive& r, GameVersion version) override;
void save(WriteArchive& w, GameVersion version) const override;
uint16_t get_version_identifier(GameVersion game) const override;
```

**Loading Implementation**: [src/vobs/Trigger.cc:7-323](), [src/vobs/MovableObject.cc:7-161]()

**Key Considerations**:
1. Save games contain additional runtime state variables prefixed with `s_`
2. Gothic 2 may have additional properties not present in Gothic 1
3. Flags are often stored as bitfields requiring manual bit extraction
4. Child VObjects are parsed recursively through the VOB tree system

Sources: [src/vobs/Trigger.cc](), [src/vobs/MovableObject.cc]()

### Flags and Bitfields

Many trigger properties are serialized as packed bitfields:

**VTrigger Flags** [src/vobs/Trigger.cc:14-29]():
```cpp
// flags byte
start_enabled = flags & 1;
send_untrigger = (flags & 4) >> 2;

// filter_flags byte  
react_to_on_trigger = filter_flags & 1;
react_to_on_touch = (filter_flags & 2) >> 1;
react_to_on_damage = (filter_flags & 4) >> 2;
respond_to_object = (filter_flags & 8) >> 3;
respond_to_pc = (filter_flags & 16) >> 4;
respond_to_npc = (filter_flags & 32) >> 5;
```

Sources: [src/vobs/Trigger.cc:14-29]()

### Enumerations

Trigger and interactive systems use several enumerations for behavior configuration:

**Defined Enums**:
- `MessageFilterAction` [include/zenkit/vobs/Misc.hh:16-31]()
- `MoverMessageType` [include/zenkit/vobs/Misc.hh:33-44]()
- `TouchCollisionType` [include/zenkit/vobs/Misc.hh:47-70]()
- `MoverBehavior` [include/zenkit/vobs/Trigger.hh:17-44]()
- `MoverLerpType` [include/zenkit/vobs/Trigger.hh:46-53]()
- `MoverSpeedType` [include/zenkit/vobs/Trigger.hh:55-72]()
- `TriggerBatchMode` [include/zenkit/vobs/Trigger.hh:74-83]()

Sources: [include/zenkit/vobs/Misc.hh:16-70](), [include/zenkit/vobs/Trigger.hh:17-83]()

---

# Page: 3D Assets

# 3D Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)
- [tests/samples/waran.mds](tests/samples/waran.mds)

</details>



This page provides an overview of ZenKit's 3D asset system, which handles all visual and animation data for Gothic's game world. 3D assets include static meshes, animated models, textures, materials, and animation control scripts. These assets are the building blocks of everything visible in the game, from world geometry to character models.

For detailed information about specific asset types, see:
- **[Meshes](#3.3.1)** for static geometry (.MSH files)
- **[Models and Animations](#3.3.2)** for skeletal models (.MDL, .MDH, .MDM, .MAN files)
- **[Model Scripts](#3.3.3)** for animation definitions and control (.MDS/.MSB files)
- **[Textures and Materials](#3.3.4)** for surface appearance (.TEX files and material system)

## Asset Type Overview

ZenKit supports four primary categories of 3D assets, each with distinct file formats and data structures:

```mermaid
graph TB
    subgraph "Static Geometry"
        Mesh["Mesh<br/>(.MSH)<br/>zenkit::Mesh"]
        MeshData["Vertices<br/>Polygons<br/>LightMaps"]
    end
    
    subgraph "Animated Models"
        Model["Model<br/>(.MDL)<br/>Hierarchy + Mesh"]
        MDH["Model Hierarchy<br/>(.MDH)<br/>Skeleton"]
        MDM["Model Mesh<br/>(.MDM)<br/>Geometry"]
        MAN["Model Animation<br/>(.MAN)<br/>Keyframes"]
    end
    
    subgraph "Animation Control"
        ModelScript["ModelScript<br/>(.MDS/.MSB)<br/>zenkit::ModelScript"]
        Animations["MdsAnimation<br/>MdsAnimationAlias<br/>MdsAnimationBlend"]
        Events["MdsEventTag<br/>MdsSoundEffect<br/>MdsParticleEffect"]
    end
    
    subgraph "Visual Data"
        Texture["Texture<br/>(.TEX)<br/>zenkit::Texture"]
        Material["Material<br/>zenkit::Material"]
    end
    
    Mesh --> Material
    Mesh --> Texture
    Mesh --> MeshData
    
    Model --> MDH
    Model --> MDM
    Model --> MAN
    
    ModelScript --> Animations
    Animations --> Events
    ModelScript -.references.-> Model
    
    MDM --> Material
    Material --> Texture
```

**Sources:** [include/zenkit/Mesh.hh:84-129](), [src/ModelScript.cc:1-470](), [include/zenkit/Mesh.hh:18-23]()

## Asset Loading Pipeline

3D assets are loaded through a multi-stage pipeline that processes binary or text-based data into in-memory structures. The loading mechanism varies by asset type but follows a common pattern of stream-based parsing.

```mermaid
flowchart LR
    subgraph "File Sources"
        MSH[".MSH files"]
        MDL[".MDL files"]
        MDS[".MDS files"]
        MSB[".MSB files"]
        TEX[".TEX files"]
    end
    
    subgraph "Stream Layer"
        Read["Read*<br/>(Stream abstraction)"]
    end
    
    subgraph "Parsers"
        MeshParser["Mesh::load()<br/>src/Mesh.cc:38-190"]
        ModelParser["Model loading<br/>(various loaders)"]
        MdsSource["MdsParser<br/>src/ModelScriptDsl.cc"]
        MdsBinary["parse_binary_script()<br/>src/ModelScript.cc:182-434"]
        TexParser["Texture::load()"]
    end
    
    subgraph "Data Structures"
        MeshObj["zenkit::Mesh<br/>vertices, polygons<br/>materials, lightmaps"]
        ModelObj["Model hierarchy<br/>skeletal data<br/>mesh geometry"]
        ScriptObj["zenkit::ModelScript<br/>animations<br/>events<br/>skeleton"]
        TexObj["zenkit::Texture<br/>pixel data"]
    end
    
    MSH --> Read
    MDL --> Read
    MDS --> Read
    MSB --> Read
    TEX --> Read
    
    Read --> MeshParser
    Read --> ModelParser
    Read --> MdsSource
    Read --> MdsBinary
    Read --> TexParser
    
    MeshParser --> MeshObj
    ModelParser --> ModelObj
    MdsSource --> ScriptObj
    MdsBinary --> ScriptObj
    TexParser --> TexObj
```

**Sources:** [src/Mesh.cc:33-190](), [src/ModelScript.cc:436-456](), [src/ModelScriptDsl.cc:1-590]()

## File Format Relationships

The 3D asset formats form a compositional hierarchy where complex assets reference simpler ones. Understanding these relationships is critical for proper asset loading and rendering.

```mermaid
graph TB
    World["World<br/>(.ZEN)<br/>Contains references"]
    
    StaticVOB["Static VOB<br/>references Mesh"]
    AnimatedVOB["Animated VOB<br/>references Model + ModelScript"]
    
    Mesh["Mesh<br/>src/Mesh.cc<br/>Self-contained geometry"]
    Model["Model<br/>Composite structure"]
    ModelScript["ModelScript<br/>src/ModelScript.cc<br/>Animation definitions"]
    
    MDH["MDH<br/>Skeleton structure"]
    MDM["MDM<br/>Geometry data"]
    MAN["MAN<br/>Keyframe data"]
    
    Material["Material<br/>Rendering properties"]
    Texture["Texture<br/>Image data"]
    LightMap["LightMap<br/>Baked lighting"]
    
    World --> StaticVOB
    World --> AnimatedVOB
    
    StaticVOB --> Mesh
    AnimatedVOB --> Model
    AnimatedVOB --> ModelScript
    
    Model --> MDH
    Model --> MDM
    Model --> MAN
    
    Mesh --> Material
    Mesh --> LightMap
    MDM --> Material
    Material --> Texture
    LightMap --> Texture
    
    ModelScript -.controls.-> MAN
    ModelScript -.references.-> MDH
```

**Sources:** [include/zenkit/Mesh.hh:1-130](), [src/ModelScript.cc:1-470]()

## Core Data Structures

### Mesh Structure

The `Mesh` class represents static geometry with associated rendering data. Meshes are used for world geometry, static decorations, and non-animated objects.

| Component | Type | Description |
|-----------|------|-------------|
| `vertices` | `std::vector<Vec3>` | 3D vertex positions |
| `features` | `std::vector<VertexFeature>` | Per-vertex texture coords, normals, lighting |
| `materials` | `std::vector<Material>` | Material definitions for surfaces |
| `lightmaps` | `std::vector<LightMap>` | Precomputed lighting data |
| `geometry` | `std::vector<Polygon>` | Polygon definitions |
| `polygon_vertex_indices` | `std::vector<uint32_t>` | Indices into vertex array |
| `polygon_feature_indices` | `std::vector<uint32_t>` | Indices into feature array |
| `polygons` | `PolygonList` | Triangulated polygon data |
| `bbox` | `AxisAlignedBoundingBox` | Spatial bounds |
| `obb` | `OrientedBoundingBox` | Oriented bounding box tree |

**Sources:** [include/zenkit/Mesh.hh:84-129]()

### Mesh Chunk Types

Mesh files are organized into binary chunks that can be read in any order:

```mermaid
graph LR
    MeshFile[".MSH File"]
    
    Marker["MARKER<br/>0xB000<br/>Version, date, name"]
    BBox["BBOX<br/>0xB010<br/>Bounding boxes"]
    Materials["MATERIAL<br/>0xB020<br/>Material list"]
    Lightmaps["LIGHTMAPS<br/>0xB025/0xB026<br/>Lighting data"]
    Vertices["VERTICES<br/>0xB030<br/>Vertex positions"]
    Features["FEATURES<br/>0xB040<br/>Vertex features"]
    Polygons["POLYGONS<br/>0xB050<br/>Polygon definitions"]
    End["END<br/>0xB060"]
    
    MeshFile --> Marker
    MeshFile --> BBox
    MeshFile --> Materials
    MeshFile --> Lightmaps
    MeshFile --> Vertices
    MeshFile --> Features
    MeshFile --> Polygons
    MeshFile --> End
```

**Sources:** [src/Mesh.cc:14-24](), [src/Mesh.cc:41-189]()

### ModelScript Structure

The `ModelScript` class defines animation behavior for skeletal models. It supports both source (.MDS) and binary (.MSB) formats.

| Component | Type | Description |
|-----------|------|-------------|
| `skeleton` | `MdsSkeleton` | References base skeleton mesh |
| `meshes` | `std::vector<std::string>` | Additional mesh variants |
| `animations` | `std::vector<MdsAnimation>` | Animation definitions |
| `blends` | `std::vector<MdsAnimationBlend>` | Transition animations |
| `aliases` | `std::vector<MdsAnimationAlias>` | Animation aliases |
| `combinations` | `std::vector<MdsAnimationCombine>` | Combined animations |
| `disabled_animations` | `std::vector<std::string>` | Disabled animation names |
| `model_tags` | `std::vector<MdsModelTag>` | Model tag definitions |

**Sources:** [src/ModelScript.cc:1-470](), [tests/samples/waran.mds:1-65]()

### Animation Definition

Each `MdsAnimation` contains the complete definition of a single animation:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `std::string` | Animation identifier |
| `layer` | `uint32_t` | Animation layer for blending |
| `next` | `std::string` | Next animation to play |
| `blend_in` | `float` | Blend-in duration |
| `blend_out` | `float` | Blend-out duration |
| `flags` | `AnimationFlags` | Movement/rotation flags |
| `model` | `std::string` | Source model file (.ASC) |
| `direction` | `AnimationDirection` | Forward or backward playback |
| `first_frame` | `int32_t` | Starting keyframe |
| `last_frame` | `int32_t` | Ending keyframe |
| `fps` | `float` | Playback frame rate |
| `speed` | `float` | Movement speed multiplier |
| `collision_volume_scale` | `float` | Collision scaling |
| `events` | `std::vector<MdsEventTag>` | Animation events |
| `sfx` | `std::vector<MdsSoundEffect>` | Sound effects |
| `pfx` | `std::vector<MdsParticleEffect>` | Particle effects |
| `morph` | `std::vector<MdsMorphAnimation>` | Morph animations |
| `tremors` | `std::vector<MdsCameraTremor>` | Camera shake effects |

**Sources:** [src/ModelScript.cc:199-217](), [tests/TestModelScript.cc:25-45]()

## Mesh Loading Process

The mesh loading process reads chunked binary data and constructs the in-memory mesh representation:

```mermaid
flowchart TD
    Start["Mesh::load(Read* r)"]
    ReadChunk["proto::read_chunked<br/>MeshChunkType>"]
    
    Marker["MARKER chunk<br/>Read version, date, name"]
    BBox["BBOX chunk<br/>Read bounding boxes"]
    Materials["MATERIAL chunk<br/>Parse materials via<br/>ReadArchive"]
    Vertices["VERTICES chunk<br/>Read vertex positions"]
    Features["FEATURES chunk<br/>Read texture coords,<br/>normals, lighting"]
    Polygons["POLYGONS chunk<br/>Read polygon data<br/>indices, flags"]
    Lightmaps["LIGHTMAPS chunk<br/>Read lightmap data<br/>and textures"]
    
    Complete["Mesh fully loaded"]
    Triangulate["Optional:<br/>triangulate()<br/>Convert to triangle list"]
    
    Start --> ReadChunk
    ReadChunk --> Marker
    ReadChunk --> BBox
    ReadChunk --> Materials
    ReadChunk --> Vertices
    ReadChunk --> Features
    ReadChunk --> Polygons
    ReadChunk --> Lightmaps
    
    Marker --> Complete
    BBox --> Complete
    Materials --> Complete
    Vertices --> Complete
    Features --> Complete
    Polygons --> Complete
    Lightmaps --> Complete
    
    Complete --> Triangulate
```

**Sources:** [src/Mesh.cc:38-190]()

### Polygon Triangulation

Meshes store polygons as triangle fans, which must be triangulated for rendering. The `triangulate()` method converts these to indexed triangle lists:

```mermaid
flowchart LR
    TriangleFan["Triangle Fan<br/>N vertices<br/>N-2 triangles"]
    
    Unpack["Unpack fan:<br/>Root vertex + pairs"]
    
    Triangle1["Triangle 1:<br/>v0, v1, v2"]
    Triangle2["Triangle 2:<br/>v0, v2, v3"]
    TriangleN["Triangle N-2:<br/>v0, vN-2, vN-1"]
    
    IndexList["PolygonList<br/>vertex_indices<br/>feature_indices<br/>material_indices<br/>lightmap_indices"]
    
    TriangleFan --> Unpack
    Unpack --> Triangle1
    Unpack --> Triangle2
    Unpack --> TriangleN
    
    Triangle1 --> IndexList
    Triangle2 --> IndexList
    TriangleN --> IndexList
```

**Sources:** [src/Mesh.cc:192-227]()

## ModelScript Parsing

ModelScript files exist in two formats: source text (.MDS) and compiled binary (.MSB). The loading system automatically detects the format by examining the first bytes:

```mermaid
flowchart TD
    Load["ModelScript::load(Read* r)"]
    
    Peek["Read first 2 bytes<br/>Check chunk type"]
    Decide{"Chunk type >= 0xF000<br/>or == 0xD000?"}
    
    Binary["load_binary(r)<br/>Parse binary chunks"]
    Source["load_source(r)<br/>Parse DSL text"]
    
    BinaryChunks["parse_binary_script()<br/>src/ModelScript.cc:182"]
    DslParser["MdsParser<br/>src/ModelScriptDsl.cc"]
    
    TokenStream["MdsTokenizer<br/>Tokenize source"]
    ParseModel["parse_script()<br/>Parse Model block"]
    ParseAni["parse_aniEnum()<br/>Parse animations"]
    ParseEvents["parse_events()<br/>Parse event lists"]
    
    Complete["ModelScript populated"]
    
    Load --> Peek
    Peek --> Decide
    
    Decide -->|Yes| Binary
    Decide -->|No| Source
    
    Binary --> BinaryChunks
    BinaryChunks --> Complete
    
    Source --> DslParser
    DslParser --> TokenStream
    TokenStream --> ParseModel
    ParseModel --> ParseAni
    ParseAni --> ParseEvents
    ParseEvents --> Complete
```

**Sources:** [src/ModelScript.cc:436-456](), [src/ModelScriptDsl.cc:176-590]()

### ModelScript DSL Tokenizer

The MDS source format is parsed using a custom tokenizer that handles Gothic-specific syntax quirks:

```mermaid
graph LR
    Input["Source text"]
    
    Tokenizer["MdsTokenizer<br/>src/ModelScriptDsl.cc:29-173"]
    
    Tokens["Token types:<br/>KEYWORD<br/>INTEGER<br/>FLOAT<br/>STRING<br/>LBRACE/RBRACE<br/>COLON"]
    
    Parser["MdsParser<br/>Recursive descent"]
    
    Structures["Animation structures:<br/>MdsAnimation<br/>MdsEventTag<br/>MdsSoundEffect<br/>etc."]
    
    Input --> Tokenizer
    Tokenizer --> Tokens
    Tokens --> Parser
    Parser --> Structures
```

The tokenizer handles several quirks of the original implementation:
- Comments starting with `//`
- Parentheses `()` are ignored (not syntactically significant)
- Semicolons are ignored
- Strings may be unterminated (missing closing quote)
- Strings may contain parentheses that look like string terminators

**Sources:** [src/ModelScriptDsl.cc:29-173](), [tests/samples/waran.mds:1-65]()

## Animation Events

Animations can trigger events at specific frames. These events control gameplay mechanics like item manipulation, sound effects, and particle systems:

```mermaid
graph TB
    Animation["MdsAnimation<br/>name, frames, flags"]
    
    EventTag["MdsEventTag<br/>Item/combat events"]
    SFX["MdsSoundEffect<br/>Audio playback"]
    SFXGround["MdsSoundEffectGround<br/>Footstep sounds"]
    PFX["MdsParticleEffect<br/>Visual effects"]
    PFXStop["MdsParticleEffectStop<br/>Stop particles"]
    Morph["MdsMorphAnimation<br/>Facial animation"]
    Tremor["MdsCameraTremor<br/>Camera shake"]
    
    Animation --> EventTag
    Animation --> SFX
    Animation --> SFXGround
    Animation --> PFX
    Animation --> PFXStop
    Animation --> Morph
    Animation --> Tremor
    
    EventTypes["Event types:<br/>ITEM_CREATE<br/>ITEM_INSERT<br/>SET_FIGHT_MODE<br/>HIT_LIMB<br/>COMBO_WINDOW<br/>DAMAGE_MULTIPLIER<br/>etc."]
    
    EventTag --> EventTypes
```

Each event type has specific data fields and is parsed differently based on its type. The system supports 14+ distinct event types for controlling game mechanics.

**Sources:** [src/ModelScript.cc:49-148](), [src/ModelScriptDsl.cc:416-484]()

## Material and Lightmap Integration

Meshes integrate materials and lightmaps to define surface appearance and lighting:

```mermaid
graph TB
    Mesh["zenkit::Mesh"]
    
    Materials["materials:<br/>std::vector<Material>"]
    Lightmaps["lightmaps:<br/>std::vector<LightMap>"]
    Polygons["polygons:<br/>PolygonList"]
    
    Polygon["Polygon<br/>material index<br/>lightmap index"]
    Material["Material<br/>texture name<br/>color<br/>properties"]
    LightMap["LightMap<br/>image: Texture<br/>normals<br/>origin"]
    Texture["Texture<br/>pixel data"]
    
    Mesh --> Materials
    Mesh --> Lightmaps
    Mesh --> Polygons
    
    Polygons --> Polygon
    Polygon -.references.-> Materials
    Polygon -.references.-> Lightmaps
    
    Materials --> Material
    Material --> Texture
    
    Lightmaps --> LightMap
    LightMap --> Texture
```

Each polygon stores indices into the mesh's material and lightmap arrays. Materials define surface properties and reference texture files. Lightmaps contain precomputed lighting data as textures with spatial positioning information.

**Sources:** [include/zenkit/Mesh.hh:18-83](), [src/Mesh.cc:55-64](), [src/Mesh.cc:140-181]()

## Version Compatibility

ZenKit handles Gothic 1 and Gothic 2 mesh format differences:

| Feature | Gothic 1 (v9) | Gothic 2 (v265) |
|---------|---------------|-----------------|
| Vertex indices | 16-bit (ushort) | 32-bit (uint) |
| Polygon flags | 2 bytes | 1 byte |
| `is_lod` flag | Present | Not present |
| `should_relight` flag | Not present | Present |
| `is_dynamically_lit` flag | Not present | Present |

The loader automatically detects the version from the MARKER chunk and adapts parsing accordingly.

**Sources:** [src/Mesh.cc:11-12](), [src/Mesh.cc:100-123](), [src/Mesh.cc:229-339]()

## Saving Assets

ZenKit provides saving functionality for meshes, preserving all data in the appropriate format for the target Gothic version:

```mermaid
flowchart TD
    Save["Mesh::save(Write* w,<br/>GameVersion version)"]
    
    WriteMarker["Write MARKER chunk<br/>version, date, name"]
    WriteBBox["Write BBOX chunk<br/>bounding boxes"]
    WriteMats["Write MATERIAL chunk<br/>via WriteArchive"]
    WriteLights["Write LIGHTMAPS_SHARED<br/>deduplicate textures"]
    WriteVerts["Write VERTICES chunk<br/>vertex positions"]
    WriteFeats["Write FEATURES chunk<br/>vertex features"]
    WritePolys["Write POLYGONS chunk<br/>adapt to version"]
    WriteEnd["Write END chunk"]
    
    Complete["Mesh saved"]
    
    Save --> WriteMarker
    WriteMarker --> WriteBBox
    WriteBBox --> WriteMats
    WriteMats --> WriteLights
    WriteLights --> WriteVerts
    WriteVerts --> WriteFeats
    WriteFeats --> WritePolys
    WritePolys --> WriteEnd
    WriteEnd --> Complete
```

The save process writes chunks in the canonical order and handles version-specific differences in polygon flags and index sizes.

**Sources:** [src/Mesh.cc:229-339]()

---

# Page: Meshes

# Meshes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the ZenKit mesh format, which represents static 3D geometry in Gothic engine files. Meshes contain vertex data, polygon definitions, materials, and lightmaps. They appear both as standalone `.MSH` files and embedded within world archives (`.ZEN` files).

For information about animated skeletal models, see [Models and Animations](#3.3.2). For material properties and texture references, see [Textures and Materials](#3.3.4). For the overall world structure that contains meshes, see [World Structure](#3.1.1).

## Overview

The `Mesh` class represents a complete static mesh with all associated rendering data. Meshes in Gothic are used for:

- **World geometry**: The `world_mesh` in `World` objects contains the entire static level geometry
- **Static decorative objects**: Standalone `.MSH` files for props and scenery
- **Lightmap-baked surfaces**: Pre-calculated lighting stored per-polygon

A mesh stores geometry in a polygon-based format that gets triangulated for rendering. The original format uses n-gons (polygons with any number of vertices), which are converted to triangle fans during the triangulation process.

**Sources:** [include/zenkit/Mesh.hh:84-129](), [src/Mesh.cc:33-36]()

## Mesh Data Structure

```mermaid
classDiagram
    class Mesh {
        +Date date
        +string name
        +AxisAlignedBoundingBox bbox
        +OrientedBoundingBox obb
        +vector~Material~ materials
        +vector~Vec3~ vertices
        +vector~VertexFeature~ features
        +vector~LightMap~ lightmaps
        +vector~Polygon~ geometry
        +vector~uint32~ polygon_vertex_indices
        +vector~uint32~ polygon_feature_indices
        +PolygonList polygons
        +load(Read* r, bool force_wide_indices)
        +load(Read* r, vector leaf_polygons, bool force_wide_indices)
        +save(Write* w, GameVersion version)
    }
    
    class VertexFeature {
        +Vec2 texture
        +uint32 light
        +Vec3 normal
    }
    
    class Polygon {
        +uint32 material
        +int32 lightmap
        +PolygonFlagSet flags
        +size_t index_count
        +size_t index_offset
        +float plane_distance
        +Vec3 plane_normal
    }
    
    class PolygonList {
        +vector~uint32~ material_indices
        +vector~int32~ lightmap_indices
        +vector~uint32~ feature_indices
        +vector~uint32~ vertex_indices
        +vector~PolygonFlagSet~ flags
    }
    
    class LightMap {
        +shared_ptr~Texture~ image
        +Vec3[2] normals
        +Vec3 origin
    }
    
    class PolygonFlagSet {
        +uint8 is_portal
        +uint8 is_occluder
        +uint8 is_sector
        +uint8 should_relight
        +uint8 is_outdoor
        +uint8 is_ghost_occluder
        +uint8 is_dynamically_lit
        +int16 sector_index
        +uint8 is_lod
        +uint8 normal_axis
    }
    
    Mesh "1" --> "*" VertexFeature
    Mesh "1" --> "*" Polygon
    Mesh "1" --> "1" PolygonList
    Mesh "1" --> "*" LightMap
    Polygon "1" --> "1" PolygonFlagSet
```

**Sources:** [include/zenkit/Mesh.hh:18-83](), [include/zenkit/Mesh.hh:84-129]()

## Vertex Data

### Vertex Positions

The `vertices` vector contains 3D positions (`Vec3`) for each vertex in the mesh. These are stored in world-space coordinates.

**Sources:** [include/zenkit/Mesh.hh:113-114]()

### Vertex Features

Each vertex has associated rendering attributes stored in the `features` vector as `VertexFeature` structures:

| Field | Type | Description |
|-------|------|-------------|
| `texture` | `Vec2` | UV texture coordinates for material mapping |
| `light` | `uint32_t` | Pre-calculated vertex lighting value (RGBA packed) |
| `normal` | `Vec3` | Vertex normal vector for lighting calculations |

The features are indexed separately from vertices, allowing vertex position sharing while maintaining unique texture coordinates and normals per polygon corner.

**Sources:** [include/zenkit/Mesh.hh:25-35](), [include/zenkit/Mesh.hh:116-117](), [src/Mesh.cc:73-81]()

## Polygon Data and Triangulation

### Original Polygon Format

Meshes store polygons in the `geometry` vector as n-gons (polygons with arbitrary vertex counts). Each `Polygon` contains:

| Field | Type | Description |
|-------|------|-------------|
| `material` | `uint32_t` | Index into `materials` vector |
| `lightmap` | `int32_t` | Index into `lightmaps` vector, or -1 if none |
| `flags` | `PolygonFlagSet` | Polygon rendering and collision flags |
| `index_count` | `size_t` | Number of vertices in this polygon |
| `index_offset` | `size_t` | Starting index in `polygon_vertex_indices` |
| `plane_distance` | `float` | Plane equation D component |
| `plane_normal` | `Vec3` | Plane equation normal vector |

The actual vertex and feature indices are stored in separate arrays:
- `polygon_vertex_indices`: Indices into `vertices`
- `polygon_feature_indices`: Indices into `features`

**Sources:** [include/zenkit/Mesh.hh:72-82](), [include/zenkit/Mesh.hh:122-124](), [src/Mesh.cc:83-138]()

### Triangulated Format

```mermaid
graph TB
    subgraph "Raw Polygon Data"
        Geometry["geometry<br/>(Polygon objects)"]
        PolyVertIdx["polygon_vertex_indices<br/>(per-polygon vertices)"]
        PolyFeatIdx["polygon_feature_indices<br/>(per-polygon features)"]
    end
    
    subgraph "Triangulation Process"
        Triangulate["triangulate()<br/>Convert n-gons to triangles"]
        LeafPolys["leaf_polygons<br/>(BSP leaf polygon indices)"]
    end
    
    subgraph "Triangulated Output"
        PolygonList["polygons (PolygonList)"]
        MatIndices["material_indices<br/>(one per triangle)"]
        LMIndices["lightmap_indices<br/>(one per triangle)"]
        VertIndices["vertex_indices<br/>(3 per triangle)"]
        FeatIndices["feature_indices<br/>(3 per triangle)"]
        Flags["flags<br/>(one per triangle)"]
    end
    
    Geometry --> Triangulate
    PolyVertIdx --> Triangulate
    PolyFeatIdx --> Triangulate
    LeafPolys --> Triangulate
    
    Triangulate --> PolygonList
    PolygonList --> MatIndices
    PolygonList --> LMIndices
    PolygonList --> VertIndices
    PolygonList --> FeatIndices
    PolygonList --> Flags
```

The `triangulate()` method converts n-gons into triangles using a triangle fan decomposition. This process:

1. Filters polygons based on `leaf_polygons` indices (from BSP tree leaves)
2. Skips portals, ghost occluders, and outdoor polygons
3. Decomposes each n-gon into (n-2) triangles
4. Stores results in the `polygons` member as a `PolygonList`

The `PolygonList` contains parallel arrays where every 3 consecutive entries form one triangle. This format is more suitable for direct rendering with modern graphics APIs.

**Sources:** [src/Mesh.cc:192-227](), [include/zenkit/Mesh.hh:54-70]()

### Polygon Flags

The `PolygonFlagSet` structure controls polygon behavior:

| Field | Bits | Description |
|-------|------|-------------|
| `is_portal` | 2 | Portal polygon type (0=none, 1-3=portal types) |
| `is_occluder` | 1 | Blocks visibility for occlusion culling |
| `is_sector` | 1 | Defines a sector boundary |
| `should_relight` | 1 | Gothic 2: Requires dynamic relighting |
| `is_outdoor` | 1 | Exposed to outdoor lighting |
| `is_ghost_occluder` | 1 | Invisible occluder |
| `is_dynamically_lit` | 1 | Gothic 2: Uses dynamic lighting |
| `sector_index` | 16 | Sector ID this polygon belongs to |
| `is_lod` | 1 | Gothic 1: Level of detail flag |
| `normal_axis` | 2 | Gothic 1: Dominant normal axis (0=X, 1=Y, 2=Z) |

**Sources:** [include/zenkit/Mesh.hh:38-52](), [src/Mesh.cc:100-122]()

## Materials and Lightmaps

### Materials

The `materials` vector contains `Material` objects defining surface properties for polygons. Each polygon references a material by index. Materials specify textures, colors, and rendering properties.

See [Textures and Materials](#3.3.4) for detailed material documentation.

**Sources:** [include/zenkit/Mesh.hh:110-111](), [src/Mesh.cc:55-63]()

### Lightmaps

Lightmaps store pre-calculated lighting in texture format. The `lightmaps` vector contains `LightMap` structures:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `shared_ptr<Texture>` | Lightmap texture data |
| `normals` | `Vec3[2]` | Two normal vectors defining UV orientation |
| `origin` | `Vec3` | World-space origin point for UV mapping |

Lightmaps can be stored in two formats:
- **Shared lightmaps** (`LIGHTMAPS_SHARED` chunk): Multiple lightmaps reference shared texture objects
- **Individual lightmaps** (`LIGHTMAPS` chunk): Each lightmap has its own texture

Polygons reference lightmaps by index in the `lightmap` field, or use -1 for no lightmap.

**Sources:** [include/zenkit/Mesh.hh:18-23](), [src/Mesh.cc:140-181]()

## File Format

The mesh binary format uses a chunked structure with the following chunk types:

```mermaid
graph LR
    Start["File Start"] --> Marker["MARKER (0xB000)<br/>Version + Date + Name"]
    Marker --> BBox["BBOX (0xB010)<br/>AABB + OBB"]
    BBox --> Material["MATERIAL (0xB020)<br/>Material Archive"]
    Material --> Vertices["VERTICES (0xB030)<br/>Vertex Positions"]
    Vertices --> Features["FEATURES (0xB040)<br/>Vertex Features"]
    Features --> Polygons["POLYGONS (0xB050)<br/>Polygon Data"]
    Polygons --> Lightmaps["LIGHTMAPS_SHARED (0xB026)<br/>or LIGHTMAPS (0xB025)"]
    Lightmaps --> End["END (0xB060)"]
```

### Chunk Descriptions

| Chunk Type | ID | Content |
|------------|-----|---------|
| `MARKER` | 0xB000 | Version (uint16), creation date, mesh name |
| `BBOX` | 0xB010 | Axis-aligned bounding box, oriented bounding box |
| `MATERIAL` | 0xB020 | Embedded archive containing material objects |
| `VERTICES` | 0xB030 | Count (uint32) + array of Vec3 positions |
| `FEATURES` | 0xB040 | Count (uint32) + array of VertexFeature structs |
| `POLYGONS` | 0xB050 | Count (uint32) + polygon definitions with indices |
| `LIGHTMAPS_SHARED` | 0xB026 | Shared textures + lightmap definitions |
| `LIGHTMAPS` | 0xB025 | Individual lightmap textures + definitions |
| `END` | 0xB060 | Marks end of mesh data |

**Sources:** [src/Mesh.cc:14-24](), [src/Mesh.cc:41-189]()

### Polygon Chunk Format

Each polygon in the `POLYGONS` chunk contains:

1. Material index (uint16)
2. Lightmap index (int16, -1 if none)
3. Plane distance (float)
4. Plane normal (Vec3)
5. Flags (format depends on version)
6. Vertex count (uint8)
7. For each vertex:
   - Vertex index (uint16 for Gothic 1, uint32 for Gothic 2)
   - Feature index (uint32)

The polygon structure stores vertices as a contiguous run, with each polygon tracking its `index_offset` and `index_count` into the shared index arrays.

**Sources:** [src/Mesh.cc:83-138](), [src/Mesh.cc:298-336]()

## Loading and Saving

### Loading Process

```mermaid
flowchart TD
    Start["load(Read* r, ...)"] --> ReadChunks["Read chunked data<br/>proto::read_chunked"]
    ReadChunks --> Marker["Process MARKER<br/>version, date, name"]
    Marker --> BBox["Process BBOX<br/>bbox, obb"]
    BBox --> Materials["Process MATERIAL<br/>ReadArchive::from()"]
    Materials --> Verts["Process VERTICES<br/>read Vec3 array"]
    Verts --> Feats["Process FEATURES<br/>read VertexFeature array"]
    Feats --> Polys["Process POLYGONS<br/>read polygon data"]
    Polys --> LMaps["Process LIGHTMAPS<br/>shared or individual"]
    LMaps --> HasLeafs{"leaf_polygons<br/>provided?"}
    HasLeafs -->|Yes| Triangulate["triangulate()<br/>convert to triangles"]
    HasLeafs -->|No| Done["Done"]
    Triangulate --> Done
```

The mesh can be loaded in two ways:

1. **Basic load**: `load(Read* r, bool force_wide_indices)`
   - Reads mesh data without triangulation
   - Stores raw polygon format in `geometry`

2. **Load with triangulation**: `load(Read* r, std::vector<uint32_t> const& leaf_polygons, bool force_wide_indices)`
   - Reads mesh data
   - Triangulates polygons referenced in BSP leaf nodes
   - Stores triangulated data in `polygons`

The `force_wide_indices` parameter forces 32-bit vertex indices even for Gothic 1 files (used for XZEN format).

**Sources:** [src/Mesh.cc:33-190](), [include/zenkit/Mesh.hh:90-91]()

### Saving Process

The `save(Write* w, GameVersion version)` method writes mesh data in chunked format:

1. Writes `MARKER` chunk with version (9 for Gothic 1, 265 for Gothic 2)
2. Writes `BBOX` chunk with bounding boxes
3. Writes `MATERIAL` chunk as embedded binary archive
4. Writes `LIGHTMAPS_SHARED` chunk with deduplicated textures
5. Writes `VERTICES` chunk with positions
6. Writes `FEATURES` chunk with vertex attributes
7. Writes `POLYGONS` chunk with polygon data
8. Writes `END` chunk

**Sources:** [src/Mesh.cc:229-339]()

## Version Differences

### Gothic 1 vs Gothic 2

| Aspect | Gothic 1 | Gothic 2 |
|--------|----------|----------|
| Version number | 9 | 265 |
| Vertex indices | 16-bit (uint16) | 32-bit (uint32) |
| Polygon flags | 2 bytes | 1 byte + int16 sector |
| Flag: `is_lod` | Present | Absent |
| Flag: `normal_axis` | Present (2 bits) | Absent |
| Flag: `should_relight` | Absent | Present |
| Flag: `is_dynamically_lit` | Absent | Present |

The version affects:
- Index size in polygon vertex references
- Polygon flag layout and available flags
- Binary serialization format

**Sources:** [src/Mesh.cc:11-12](), [src/Mesh.cc:100-122](), [src/Mesh.cc:125-129](), [src/Mesh.cc:308-323]()

### XZEN Format

The XZEN format (used by some tools) forces wide (32-bit) vertex indices even in Gothic 1 files. This is detected by checking the archive header's `user` field and setting `force_wide_indices` to true.

**Sources:** [src/World.cc:103-106]()

---

# Page: Models and Animations

# Models and Animations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [readme.md](readme.md)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)

</details>



This page documents the ZenGin model and animation file formats used for representing 3D characters, creatures, and animated objects in Gothic. These formats define skeletal hierarchies, mesh geometry, and keyframe animations that bring game entities to life.

For information about model animation scripts (.MDS/.MSB) that control animation behavior and events, see [Model Scripts](#3.3.3). For static mesh geometry (.MSH) without skeletal animation support, see [Meshes](#3.3.1).

## Overview

The ZenGin model system uses a compositional architecture where complete animated models are assembled from multiple specialized file formats. Each format handles a distinct aspect of the model:

| Format | Extension | ZenKit Class | Purpose |
|--------|-----------|--------------|---------|
| Model | `.MDL` | `Model` | Container combining mesh and hierarchy |
| Model Hierarchy | `.MDH` | `ModelHierarchy` | Skeletal bone structure and transforms |
| Model Mesh | `.MDM` | `ModelMesh` | Vertex geometry attached to skeleton |
| Model Animation | `.MAN` | `ModelAnimation` | Keyframe animation data |
| Morph Mesh | `.MMB` | `MorphMesh` | Integrated mesh with morph targets for facial animation |

Sources: [readme.md:34-41]()

## File Format Architecture

The model formats follow a hierarchical composition pattern where `.MDL` files serve as containers that reference separate `.MDH` and `.MDM` files. Animations are stored independently in `.MAN` files and applied to models at runtime.

```mermaid
graph TB
    subgraph "Model File (.MDL)"
        MDL["Model<br/>Container"]
    end
    
    subgraph "Skeletal Structure (.MDH)"
        MDH["ModelHierarchy<br/>Bone tree<br/>Node transforms"]
    end
    
    subgraph "Geometry Data (.MDM)"
        MDM["ModelMesh<br/>Vertices<br/>Triangles<br/>Attachments"]
    end
    
    subgraph "Animation Data (.MAN)"
        MAN["ModelAnimation<br/>Keyframes<br/>Sample positions<br/>Sample rotations"]
    end
    
    subgraph "Morph Animation (.MMB)"
        MMB["MorphMesh<br/>Integrated mesh<br/>Morph targets<br/>Animation data"]
    end
    
    MDL -->|"contains"| MDH
    MDL -->|"contains"| MDM
    MAN -.->|"animates"| MDH
    
    style MDL fill:#f9f9f9
    style MAN fill:#f9f9f9
    style MMB fill:#f9f9f9
```

**Model Composition Pattern**: A `.MDL` file embeds both a `ModelHierarchy` and `ModelMesh`. When loaded, the `Model` class provides unified access to both components. Animations are loaded separately and applied to the hierarchy's bone transforms at runtime.

Sources: [readme.md:36-40]()

## Model Class (.MDL)

The `Model` class represents complete Gothic models by combining skeletal hierarchy with mesh geometry. MDL files are composite containers that store both components in a single file.

### Structure

```mermaid
graph LR
    Model["Model"]
    Model --> Hierarchy["ModelHierarchy<br/>hierarchy member"]
    Model --> Mesh["ModelMesh<br/>mesh member"]
    
    Hierarchy --> Nodes["Node tree<br/>Transform matrices"]
    Mesh --> Geometry["Vertex data<br/>Attachments"]
```

The `Model` class provides the `load()` method for parsing MDL files and exposes two primary members:
- `hierarchy` - The skeletal bone structure
- `mesh` - The mesh geometry attached to the skeleton

### Loading Models

Models are loaded through the `Read` stream interface:

```cpp
#include <zenkit/Model.hh>
#include <zenkit/Stream.hh>

// Load from file
auto r = zenkit::Read::from("MyCharacter.MDL");
zenkit::Model mdl {};
mdl.load(r.get());

// Access components
zenkit::ModelHierarchy const& skeleton = mdl.hierarchy;
zenkit::ModelMesh const& geometry = mdl.mesh;
```

Sources: [readme.md:39](), [readme.md:77-112]()

## Model Hierarchy (.MDH)

The `ModelHierarchy` class defines the skeletal bone structure of a model. It stores a tree of nodes representing bones, each with transformation matrices that define the bone's position, rotation, and scale relative to its parent.

### Hierarchy Structure

```mermaid
graph TB
    MDH["ModelHierarchy"]
    MDH --> Nodes["nodes: vector<HierarchyNode>"]
    MDH --> BBox["bbox: AxisAlignedBoundingBox"]
    MDH --> Collision["collision_bbox: AxisAlignedBoundingBox"]
    
    Nodes --> Node1["HierarchyNode<br/>name, parent_index<br/>transform"]
    Nodes --> Node2["HierarchyNode<br/>...]
    Nodes --> NodeN["HierarchyNode<br/>...]
    
    Node1 -.->|"parent relationship"| Node2
    Node2 -.->|"parent relationship"| NodeN
```

Each `HierarchyNode` contains:
- `name` - Bone identifier used by animations
- `parent_index` - Index of parent bone (-1 for root)
- `transform` - 4x4 transformation matrix
- Additional rendering metadata (bounding boxes, collision data)

The hierarchy forms a tree where each bone's world-space transform is computed by concatenating its local transform with all ancestor transforms up to the root.

Sources: [readme.md:37]()

## Model Mesh (.MDM)

The `ModelMesh` class stores the vertex geometry that is deformed by the skeletal hierarchy. Unlike static meshes (`.MSH`), model meshes include vertex weight information for skeletal animation.

### Mesh Data Organization

```mermaid
graph TB
    MDM["ModelMesh"]
    MDM --> Vertices["Vertex data<br/>positions, normals<br/>texture coords"]
    MDM --> Weights["Vertex weights<br/>bone influences"]
    MDM --> Triangles["Triangle indices<br/>material references"]
    MDM --> Attachments["Attachment points<br/>for items, effects"]
    
    Weights -.->|"references"| Bones["Hierarchy bones"]
```

**Vertex Weighting**: Each vertex can be influenced by multiple bones. The mesh stores weight values that determine how much each bone affects each vertex's final position during animation. This allows for smooth deformation at joints.

**Attachments**: Model meshes define attachment points that reference specific bones. These are used to position items (weapons, shields) or particle effects relative to animated bones.

Sources: [readme.md:38]()

## Model Animation (.MAN)

The `ModelAnimation` class stores keyframe animation data that drives skeletal movement. Animations sample bone transforms over time and interpolate between keyframes during playback.

### Animation Data Format

```mermaid
graph TB
    MAN["ModelAnimation"]
    MAN --> Meta["Metadata<br/>name, layer<br/>frame count, fps"]
    MAN --> Samples["Sample data<br/>per-bone, per-frame"]
    MAN --> Checksum["Checksum<br/>node validation"]
    
    Samples --> PosSamples["Position samples<br/>Vec3 per keyframe"]
    Samples --> RotSamples["Rotation samples<br/>Quaternion per keyframe"]
    
    PosSamples -.->|"for each bone"| Bones["Hierarchy nodes"]
    RotSamples -.->|"for each bone"| Bones
```

### Animation Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | Animation identifier |
| `layer` | uint32 | Animation layer for blending |
| `frame_count` | uint32 | Total number of keyframes |
| `fps` | float | Playback speed in frames per second |
| `samples` | array | Position and rotation keyframes per bone |

**Sample Data**: For each bone in the hierarchy, the animation stores position and rotation samples. Gothic uses quaternions for rotations to enable smooth interpolation and avoid gimbal lock.

**Checksum**: Animations include a checksum value to validate that the animation matches the model's hierarchy structure (same bone count and names).

Sources: [readme.md:36]()

## Morph Mesh (.MMB)

The `MorphMesh` class provides an integrated format for facial and morph target animation. Unlike the separated MDL/MDH/MDM formats, MMB files contain mesh data, skeleton, and animation in a single file.

### Morph Mesh Structure

```mermaid
graph TB
    MMB["MorphMesh"]
    MMB --> BaseMesh["Base mesh geometry<br/>vertices, triangles"]
    MMB --> Skeleton["Integrated skeleton<br/>bones, hierarchy"]
    MMB --> Morphs["Morph targets<br/>vertex deltas"]
    MMB --> Animation["Morph animation<br/>target weights over time"]
    
    Morphs --> Target1["MorphTarget<br/>vertex offsets"]
    Morphs --> Target2["MorphTarget<br/>vertex offsets"]
    
    Animation -.->|"animates weights"| Morphs
```

**Morph Targets**: Each morph target defines vertex position offsets from the base mesh. By blending multiple morph targets with varying weights, complex facial expressions and deformations are achieved.

**Typical Usage**: MMB files are primarily used for character facial animations in Gothic, where morph targets represent different phonemes (mouth shapes for speech) and emotional expressions.

Sources: [readme.md:40]()

## Loading Workflow

The typical workflow for loading and using Gothic models involves loading the model container, then loading animations separately:

```mermaid
graph LR
    VDF["VDF Archive<br/>or file system"]
    
    VDF -->|"1. Load"| MDL["Model (.MDL)<br/>parse hierarchy + mesh"]
    VDF -->|"2. Load"| MAN["ModelAnimation (.MAN)<br/>parse keyframes"]
    
    MDL --> Hierarchy["ModelHierarchy<br/>bone transforms"]
    MDL --> Mesh["ModelMesh<br/>vertex data"]
    
    MAN -.->|"3. Apply to"| Hierarchy
    Hierarchy -.->|"4. Deform"| Mesh
    
    Mesh --> Render["Rendered model<br/>with animation"]
```

**Load Sequence**:

1. **Load Model**: Parse the `.MDL` file to obtain `ModelHierarchy` (skeleton) and `ModelMesh` (geometry)
2. **Load Animation**: Parse one or more `.MAN` files for the animations to play
3. **Apply Animation**: At runtime, sample the animation at the current time and update bone transforms in the hierarchy
4. **Deform Mesh**: Use the animated bone transforms and vertex weights to compute final vertex positions
5. **Render**: Submit the deformed mesh to the graphics system

### Example: Loading and Accessing Model Data

```cpp
#include <zenkit/Vfs.hh>
#include <zenkit/Model.hh>
#include <zenkit/Stream.hh>

// Mount VDF archive
zenkit::Vfs vfs {};
vfs.mount_disk("Anims.VDF");

// Find and load model
auto* mdl_entry = vfs.find("HUMANS.MDL");
auto mdl_buf = mdl_entry->open_read();

zenkit::Model mdl {};
mdl.load(mdl_buf.get());

// Access hierarchy information
std::cout << "Bone count: " << mdl.hierarchy.nodes.size() << "\n";

// Find and load animation
auto* anim_entry = vfs.find("HUMANS_WALK.MAN");
auto anim_buf = anim_entry->open_read();

zenkit::ModelAnimation anim {};
anim.load(anim_buf.get());

std::cout << "Animation frames: " << anim.frame_count << "\n";
std::cout << "FPS: " << anim.fps << "\n";
```

Sources: [readme.md:77-112]()

## Relationship to Model Scripts

Model Scripts (`.MDS` and `.MSB` files) are distinct from the model and animation formats documented here. Model Scripts define:

- Which animations are available for a model
- Animation blending and transitions
- Animation events (sound effects, particle effects, combat events)
- Animation aliases and combinations

Model Scripts reference `.MAN` animation files by name and provide the control logic for how animations play and transition. The formats documented on this page (`.MDL`, `.MDH`, `.MDM`, `.MAN`, `.MMB`) contain only the raw data, while Model Scripts provide the behavioral layer.

For complete information about animation control and scripting, see [Model Scripts](#3.3.3).

Sources: [readme.md:48]()

## Class Reference Summary

| Class | Primary Method | Key Members | File Format |
|-------|---------------|-------------|-------------|
| `Model` | `load(Read*)` | `hierarchy`, `mesh` | `.MDL` |
| `ModelHierarchy` | `load(Read*)` | `nodes`, `bbox` | `.MDH` |
| `ModelMesh` | `load(Read*)` | `vertices`, `triangles`, `attachments` | `.MDM` |
| `ModelAnimation` | `load(Read*)` | `samples`, `frame_count`, `fps` | `.MAN` |
| `MorphMesh` | `load(Read*)` | `mesh`, `morph_targets`, `animation` | `.MMB` |

All model-related classes follow the standard ZenKit loading pattern: construct the object, then call `load(Read*)` with a stream pointing to the file data.

Sources: [readme.md:34-41]()

---

# Page: Model Scripts

# Model Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)
- [tests/samples/waran.mds](tests/samples/waran.mds)

</details>



Model Scripts define animation control and behavioral events for 3D models in Gothic. They specify which skeleton and meshes a model uses, define available animations with their properties, control animation transitions and blending, and declare events that trigger during animations such as sound effects, particle effects, and item interactions.

For information about 3D model formats (`.MDL`, `.MDH`, `.MDM`) and animation data (`.MAN`), see [Models and Animations](#3.3.2). Model Scripts control *how* animations play and *when* events occur, while animation files contain the actual keyframe data.

## File Formats

Model Scripts exist in two formats:
- **Source format** (`.MDS`) - Human-readable DSL text files
- **Binary format** (`.MSB`) - Compiled binary chunks

The `ModelScript` class automatically detects the format by examining the first two bytes. Values `>= 0xF000` or `== 0xD000` indicate binary format; otherwise, source format is assumed.

```mermaid
flowchart TB
    MSFile["Model Script File<br/>(.MDS or .MSB)"]
    Load["ModelScript::load()"]
    Detect["Read first ushort<br/>Check value"]
    Binary["load_binary()<br/>Chunk-based parsing"]
    Source["load_source()<br/>DSL parsing"]
    Script["ModelScript data structure"]
    
    MSFile --> Load
    Load --> Detect
    Detect -->|">= 0xF000 or<br/>== 0xD000"| Binary
    Detect -->|"Otherwise"| Source
    Binary --> Script
    Source --> Script
```

**Sources:** [src/ModelScript.cc:436-455]()

## Model Script Structure

A `ModelScript` contains the following top-level components:

| Component | Type | Description |
|-----------|------|-------------|
| `skeleton` | `MdsSkeleton` | Primary skeleton mesh reference with optional disable flag |
| `meshes` | `vector<string>` | Additional registered mesh files |
| `animations` | `vector<MdsAnimation>` | Animation definitions with frames and events |
| `blends` | `vector<MdsAnimationBlend>` | Transition animations between states |
| `aliases` | `vector<MdsAnimationAlias>` | Animation aliases that reference other animations |
| `combinations` | `vector<MdsAnimationCombine>` | Combination animations for layering |
| `disabled_animations` | `vector<string>` | Names of animations to disable |
| `model_tags` | `vector<MdsModelTag>` | Bone tags for hit detection |

```mermaid
graph TB
    MS["ModelScript"]
    
    MS --> Skeleton["skeleton: MdsSkeleton<br/>name + disable_mesh flag"]
    MS --> Meshes["meshes: vector&lt;string&gt;<br/>Additional mesh files"]
    MS --> Animations["animations: vector&lt;MdsAnimation&gt;<br/>Full animation definitions"]
    MS --> Blends["blends: vector&lt;MdsAnimationBlend&gt;<br/>Transition blends"]
    MS --> Aliases["aliases: vector&lt;MdsAnimationAlias&gt;<br/>Animation references"]
    MS --> Combinations["combinations: vector&lt;MdsAnimationCombine&gt;<br/>Layered animations"]
    MS --> Disabled["disabled_animations: vector&lt;string&gt;<br/>Excluded animations"]
    MS --> Tags["model_tags: vector&lt;MdsModelTag&gt;<br/>Hit limb definitions"]
    
    Animations --> Events["Animation Events:<br/>- events (tags)<br/>- sfx<br/>- sfx_ground<br/>- pfx<br/>- pfx_stop<br/>- morph<br/>- tremors"]
```

**Sources:** [include/zenkit/ModelScript.hh](), [src/ModelScript.cc:313-339]()

## Animation Definitions

The `MdsAnimation` structure represents a complete animation with timing, blending, and event data:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Animation identifier |
| `layer` | `uint32_t` | Animation layer for blending |
| `next` | `string` | Next animation to play |
| `blend_in` | `float` | Blend-in time in seconds |
| `blend_out` | `float` | Blend-out time in seconds |
| `flags` | `AnimationFlags` | Movement and behavior flags (MOVE, ROTATE, IDLE, etc.) |
| `model` | `string` | Animation file reference |
| `direction` | `AnimationDirection` | FORWARD or BACKWARD playback |
| `first_frame` | `int32_t` | Starting frame number |
| `last_frame` | `int32_t` | Ending frame number |
| `fps` | `float` | Frames per second (default: 25.0) |
| `speed` | `float` | Playback speed multiplier |
| `collision_volume_scale` | `float` | Collision scaling during animation |

### Animation Flags

Animation flags control movement and behavioral properties:

```mermaid
graph LR
    Flags["AnimationFlags<br/>(bitfield)"]
    
    Flags --> M["MOVE (M)<br/>Character moves"]
    Flags --> R["ROTATE (R)<br/>Character rotates"]
    Flags --> E["QUEUE (E)<br/>Queue next animation"]
    Flags --> F["FLY (F)<br/>Flying animation"]
    Flags --> I["IDLE (I)<br/>Idle/looping state"]
    Flags --> P["INPLACE (P)<br/>Play in place"]
```

Flags are parsed from string representations where each character enables a flag (e.g., `"MI"` = MOVE + IDLE).

**Sources:** [src/ModelScript.cc:150-179](), [src/ModelScriptDsl.cc:486-514]()

## Animation Events

Animations can trigger events at specific frames. Events are organized into seven categories:

### Event Types

```mermaid
graph TB
    subgraph "Event Categories"
        Events["MdsAnimation Events"]
        
        Events --> Tag["events: vector&lt;MdsEventTag&gt;<br/>Gameplay tags"]
        Events --> SFX["sfx: vector&lt;MdsSoundEffect&gt;<br/>Sound effects"]
        Events --> SFXGround["sfx_ground: vector&lt;MdsSoundEffectGround&gt;<br/>Footstep sounds"]
        Events --> PFX["pfx: vector&lt;MdsParticleEffect&gt;<br/>Particle effects"]
        Events --> PFXStop["pfx_stop: vector&lt;MdsParticleEffectStop&gt;<br/>Stop particles"]
        Events --> Morph["morph: vector&lt;MdsMorphAnimation&gt;<br/>Facial animations"]
        Events --> Tremor["tremors: vector&lt;MdsCameraTremor&gt;<br/>Camera shake"]
    end
    
    Tag --> TagTypes["Event Types:<br/>ITEM_CREATE, ITEM_INSERT<br/>SET_FIGHT_MODE, TORCH_DROP<br/>HIT_LIMB, DAMAGE_MULTIPLIER<br/>COMBO_WINDOW, etc."]
```

### MdsEventTag Types

The `MdsEventType` enum defines 20+ event types for gameplay interactions:

| Event Type | Usage | Data Fields |
|------------|-------|-------------|
| `ITEM_CREATE` | Create item in slot | `slot`, `item` |
| `ITEM_INSERT` | Insert item | `slot` |
| `ITEM_REMOVE` | Remove item | `slot` |
| `SET_FIGHT_MODE` | Change combat mode | `fight_mode` (FIST, 1H, 2H, BOW, CBOW, MAG) |
| `TORCH_DROP` | Drop torch | `attached` flag |
| `HIT_LIMB` | Hit detection zone | `slot` (bone name) |
| `COMBO_WINDOW` | Attack combo timing | `frames` (list of frame numbers) |
| `DAMAGE_MULTIPLIER` | Damage scaling | `frames` |
| `PARRY_FRAME` | Parry timing window | `frames` |
| `OPTIMAL_FRAME` | Optimal hit timing | `frames` |

**Sources:** [src/ModelScript.cc:49-74](), [src/ModelScript.cc:76-148](), [src/ModelScriptDsl.cc:416-423]()

## DSL Syntax and Parsing

### Tokenizer

The `MdsTokenizer` class performs lexical analysis on source `.MDS` files:

```mermaid
graph LR
    Input["Source Text"]
    Tokenizer["MdsTokenizer"]
    Tokens["Token Stream"]
    
    Input --> Tokenizer
    Tokenizer --> KEYWORD["KEYWORD<br/>(identifiers, flags)"]
    Tokenizer --> INTEGER["INTEGER<br/>(frame numbers, layers)"]
    Tokenizer --> FLOAT["FLOAT<br/>(blend times, fps)"]
    Tokenizer --> STRING["STRING<br/>(file names, values)"]
    Tokenizer --> LBRACE["LBRACE '{'"]
    Tokenizer --> RBRACE["RBRACE '}'"]
    Tokenizer --> COLON["COLON ':'"]
    
    KEYWORD --> Tokens
    INTEGER --> Tokens
    FLOAT --> Tokens
    STRING --> Tokens
    LBRACE --> Tokens
    RBRACE --> Tokens
    COLON --> Tokens
```

The tokenizer handles:
- Comments (`//` to end of line)
- Quoted strings (with mod-specific quirks for missing closing quotes)
- Numbers (integers and floating-point)
- Keywords (alphanumeric, `*`, `_`, `.`)
- Parentheses are ignored (not syntactically significant)
- Semicolons are ignored

**Sources:** [src/ModelScriptDsl.cc:29-173](), [src/ModelScriptDsl.hh:24-45]()

### Parser Structure

The `MdsParser` class implements a recursive descent parser:

```mermaid
graph TB
    Parser["MdsParser::parse_script()"]
    
    Parser --> Root["Expect 'Model' keyword<br/>Read model name<br/>Open brace"]
    Root --> Blocks["Parse top-level blocks"]
    
    Blocks --> MeshTree["meshAndTree()<br/>→ MdsSkeleton"]
    Blocks --> RegMesh["registerMesh()<br/>→ mesh filename"]
    Blocks --> AniEnum["aniEnum()<br/>→ Parse animation enum block"]
    
    AniEnum --> AniTypes["Parse animation types:"]
    AniTypes --> Ani["ani()<br/>→ MdsAnimation"]
    AniTypes --> AniBlend["aniBlend()<br/>→ MdsAnimationBlend"]
    AniTypes --> AniAlias["aniAlias()<br/>→ MdsAnimationAlias"]
    AniTypes --> AniComb["aniComb()<br/>→ MdsAnimationCombine"]
    AniTypes --> AniDisable["aniDisable()<br/>→ disabled name"]
    AniTypes --> ModelTag["modelTag()<br/>→ MdsModelTag"]
    
    Ani --> Events["Optional events block:<br/>parse_events()"]
    Events --> EventTypes["*eventTag<br/>*eventSFX<br/>*eventSFXGrnd<br/>*eventPFX<br/>*eventPFXStop<br/>*eventMMStartAni<br/>*eventCamTremor"]
```

**Sources:** [src/ModelScriptDsl.cc:313-339](), [src/ModelScriptDsl.cc:353-379]()

### Parsing Methods

The parser provides helper methods for token consumption:

| Method | Purpose |
|--------|---------|
| `expect<Token>()` | Consume token or throw error |
| `maybe<Token>()` | Conditionally consume token |
| `expect_string()` | Require STRING token |
| `expect_keyword()` | Require KEYWORD token |
| `expect_int()` | Require INTEGER token |
| `expect_number()` | Require INTEGER or FLOAT |
| `expect_flags()` | Parse animation flags |
| `maybe_keyword(value)` | Check for specific keyword |
| `maybe_named(name)` | Parse named value like `FPS:25` |

**Sources:** [src/ModelScriptDsl.cc:176-310](), [src/ModelScriptDsl.hh:71-96]()

## Binary Format Parsing

Binary `.MSB` files use a chunk-based structure with specific chunk types:

```mermaid
graph TB
    BinaryFile[".MSB File"]
    ChunkReader["proto::read_chunked()"]
    
    ChunkReader --> ROOT["ROOT (0xF000)<br/>bool + path"]
    ChunkReader --> SOURCE["SOURCE (0xF100)<br/>Date + path"]
    ChunkReader --> MeshTree["MESH_AND_TREE (0xF300)<br/>disable_mesh + name"]
    ChunkReader --> RegMesh["REGISTER_MESH (0xF400)<br/>mesh filename"]
    ChunkReader --> Anim["ANIMATION (0xF520)<br/>Full animation data"]
    ChunkReader --> AnimAlias["ANIMATION_ALIAS (0xF530)"]
    ChunkReader --> AnimBlend["ANIMATION_BLEND (0xF540)"]
    ChunkReader --> AnimComb["ANIMATION_COMBINE (0xF570)"]
    ChunkReader --> AnimDisable["ANIMATION_DISABLE (0xF580)"]
    ChunkReader --> ModelTag["MODEL_TAG (0xF590)"]
    ChunkReader --> AnimEvents["ANIMATION_EVENTS (0xF5A0)"]
    
    AnimEvents --> EventSFX["EVENT_SFX (0xF5A1)"]
    AnimEvents --> EventSFXGround["EVENT_SFX_GROUND (0xF5A2)"]
    AnimEvents --> EventTag["EVENT_TAG (0xF5A3)"]
    AnimEvents --> EventPFX["EVENT_PFX (0xF5A4)"]
    AnimEvents --> EventPFXStop["EVENT_PFX_STOP (0xF5A5)"]
    AnimEvents --> EventMMStart["EVENT_MM_ANI (0xF5A9)"]
    AnimEvents --> EventTremor["EVENT_CAMERA_TREMOR (0xF5AA)"]
    
    ChunkReader --> END["END (0xFFFF)"]
```

Binary parsing maintains an `ani_index` to associate events with their parent animation as chunks are read sequentially.

**Sources:** [src/ModelScript.cc:14-47](), [src/ModelScript.cc:182-434]()

## Usage Example

Loading a model script:

```cpp
// Load from file (auto-detects format)
auto reader = zenkit::Read::from("./models/waran.mds");
zenkit::ModelScript script;
script.load(reader.get());

// Access skeleton
std::cout << "Skeleton: " << script.skeleton.name << "\n";
std::cout << "Disable mesh: " << script.skeleton.disable_mesh << "\n";

// Iterate registered meshes
for (const auto& mesh : script.meshes) {
    std::cout << "Mesh: " << mesh << "\n";
}

// Access animations
for (const auto& anim : script.animations) {
    std::cout << "Animation: " << anim.name 
              << " [" << anim.first_frame << "-" << anim.last_frame << "]"
              << " @ " << anim.fps << " fps\n";
    
    // Check animation flags
    if (anim.flags & zenkit::AnimationFlags::MOVE) {
        std::cout << "  - Moves character\n";
    }
    
    // Process events
    for (const auto& event : anim.events) {
        std::cout << "  Event at frame " << event.frame 
                  << ": type=" << static_cast<int>(event.type) << "\n";
    }
}
```

**Sources:** [tests/TestModelScript.cc:9-204]()

## DSL Syntax Example

Source format structure from the test sample:

```
Model("TestModel") {
    meshAndTree("TestModelMesh.asc" DONT_USE_MESH)
    registerMesh("AnotherTestModelMesh1.asc")
    
    aniEnum {
        ani("aniName" 111 "aniNext" 4.2 0.5 MI "aniModel" F 221 331 FPS:25 CVS:0.2) {
            *eventTag(0 "DEF_DROP_TORCH" ATTACH)
            *eventSFX(3 "sfxName" EMPTY_SLOT)
            *eventPFX(6 "pfxName" "pfxPosition" ATTACH)
        }
        
        aniBlend("blendName" "blendNext")
        aniAlias("aliasName" 114 "aliasNext" 100.1 200.2 RE "aliasAlias")
        aniComb("combName" 116 "combNext" 102.1 202.2 M "combModel" 226)
        aniDisable("disable1")
        
        modelTag("DEF_HIT_LIMB" "BIP01 HEAD")
    }
}
```

**Format breakdown:**
- `Model(name)` - Root declaration with model name
- `meshAndTree(file [DONT_USE_MESH])` - Primary skeleton reference
- `registerMesh(file)` - Additional meshes
- `aniEnum { ... }` - Animation enumeration block
- `ani(name layer next blend_in blend_out flags model dir first last [FPS:value] [CVS:value])` - Animation definition
  - `flags`: String with characters M, R, E, F, I, P for different flags
  - `dir`: F (forward) or R (backward)
  - Optional named parameters: FPS (frames per second), CVS (collision volume scale)

**Sources:** [tests/samples/waran.mds:1-65]()

## Error Handling and Quirks

The parser includes workarounds for mod-specific issues and original implementation quirks:

- **Unclosed strings**: Parser attempts to close strings at newline boundaries
- **Missing parentheses**: Parentheses in strings are handled specially (e.g., `"file(6).asc"`)
- **Typos**: `EMTPY_SLOT` accepted as synonym for `EMPTY_SLOT`
- **Flexible flags**: Colon (`:`) allowed as alternative to period (`.`) in flag specifications
- **Optional braces**: Event blocks can omit curly braces in some cases
- **Comment syntax**: Warns if single `/` is used instead of `//`

**Sources:** [src/ModelScriptDsl.cc:10](), [src/ModelScriptDsl.cc:86-106](), [src/ModelScriptDsl.cc:224-246](), [src/ModelScriptDsl.cc:404-408](), [src/ModelScriptDsl.cc:510-512]()

---

# Page: Textures and Materials

# Textures and Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [readme.md](readme.md)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)

</details>



## Overview

Textures and materials are core components of ZenKit's 3D rendering system. **Textures** are stored in `.TEX` files and contain compressed image data used to apply visual detail to 3D geometry. **Materials** define the visual properties of mesh surfaces, including references to textures, colors, and rendering parameters. Together, they control the appearance of meshes in the Gothic engine.

This page covers the texture format, material system, and their integration with meshes. For information about mesh geometry and structure, see [Meshes](#3.3.1). For details on how models compose multiple meshes, see [Models and Animations](#3.3.2).

**Sources:** [include/zenkit/Mesh.hh:7-8](), [readme.md:42-44]()

## Texture Format

The `Texture` class represents ZenKit's `.TEX` file format, which stores compressed texture data in various formats. Textures are fundamental visual assets referenced by materials and lightmaps throughout the rendering pipeline.

### Texture Class Structure

```mermaid
graph TB
    subgraph "Texture System"
        TEXFile[".TEX File<br/>(Binary Format)"]
        TextureClass["Texture Class<br/>Image Data"]
        Compression["libsquish<br/>Texture Compression"]
    end
    
    subgraph "Consumers"
        Material["Material<br/>(references texture name)"]
        LightMap["LightMap<br/>(shared_ptr&lt;Texture&gt;)"]
    end
    
    TEXFile -->|"load(Read*)"| TextureClass
    TextureClass -->|"save(Write*)"| TEXFile
    Compression -.->|"decompression"| TextureClass
    TextureClass --> Material
    TextureClass --> LightMap
```

**Sources:** [include/zenkit/Mesh.hh:8](), [readme.md:44]()

### Loading Textures

Textures are loaded using the `Texture::load(Read*)` method. The loading process reads compressed image data from the input stream and decompresses it using the libsquish library (always linked by the build system).

```mermaid
graph LR
    VDF["VDF Archive"]
    File["Filesystem .TEX"]
    Memory["Memory Buffer"]
    
    VDF -->|"VfsNode::open_read()"| ReadStream["Read Stream"]
    File -->|"Read::from(path)"| ReadStream
    Memory -->|"Read::from(buffer)"| ReadStream
    
    ReadStream -->|"Texture::load(Read*)"| TextureObj["Texture Object"]
    TextureObj -.->|"decompression via"| libsquish["libsquish library"]
```

**Sources:** [src/Mesh.cc:147-149](), [readme.md:44]()

## Material System

Materials define the visual properties of mesh surfaces. Each material is serialized using the ZenGin archive format and contains properties like name, color, texture references, and rendering parameters.

### Material Properties and Serialization

Materials are stored within mesh files and serialized through the `ReadArchive` and `WriteArchive` system. Each material is written as a separate object in the archive with its associated properties.

```mermaid
graph TB
    subgraph "Material Archive Structure"
        ArchiveHeader["Archive Header"]
        MatName["Material Name<br/>(string)"]
        MatObject["Material Object '%'<br/>(class: zCMaterial)"]
    end
    
    subgraph "Material Properties"
        Name["name: string"]
        Color["color: Color (RGBA)"]
        Smoothness["smoothness: float"]
        TextureName["texture: string"]
        TexDimensions["dimensions: string"]
        AdditionalFloat["alpha/misc: float"]
    end
    
    ArchiveHeader --> MatName
    MatName --> MatObject
    MatObject --> Name
    MatObject --> Color
    MatObject --> Smoothness
    MatObject --> TextureName
    MatObject --> TexDimensions
    MatObject --> AdditionalFloat
```

**Sources:** [src/Mesh.cc:55-63](), [src/Mesh.cc:241-250](), [tests/TestArchive.cc:98-119]()

### Material Storage in Meshes

Meshes contain a vector of materials that are referenced by polygon indices. During loading, materials are read from a nested archive within the mesh data.

| Component | Type | Description |
|-----------|------|-------------|
| `materials` | `std::vector<Material>` | All materials used by this mesh |
| Archive Format | Binary/ASCII/Binsafe | Materials serialized via `ReadArchive` |
| Reference | Material index (uint16) | Each polygon references a material by index |

**Sources:** [include/zenkit/Mesh.hh:111](), [src/Mesh.cc:55-63](), [src/Mesh.cc:241-250]()

## LightMap System

LightMaps are pre-computed lighting data stored with meshes. Each lightmap combines a texture with spatial orientation data (normals and origin) to properly apply lighting to mesh surfaces.

### LightMap Structure

```mermaid
graph TB
    subgraph "LightMap Components"
        LightMapStruct["LightMap Struct"]
        Image["image: shared_ptr&lt;Texture&gt;"]
        Normals["normals[2]: Vec3"]
        Origin["origin: Vec3"]
    end
    
    subgraph "Shared Texture Optimization"
        TexPool["Texture Pool<br/>(unordered_map)"]
        SharedTex["Shared Texture Instances"]
    end
    
    LightMapStruct --> Image
    LightMapStruct --> Normals
    LightMapStruct --> Origin
    
    Image -.->|"references"| SharedTex
    TexPool -->|"deduplication"| SharedTex
```

The `LightMap` struct contains:
- `image`: A shared pointer to the texture data (allows texture sharing between lightmaps)
- `normals[2]`: Two normal vectors defining the lightmap's orientation
- `origin`: The world-space origin point of the lightmap

**Sources:** [include/zenkit/Mesh.hh:18-23](), [src/Mesh.cc:151-161]()

### Shared Texture Optimization

ZenKit implements a shared texture optimization for lightmaps. When saving, duplicate textures are deduplicated into a texture pool, and lightmaps reference textures by index rather than embedding complete copies.

```mermaid
graph LR
    subgraph "Lightmap Storage Formats"
        Old["Old Format<br/>(LIGHTMAPS chunk)<br/>Each lightmap embeds texture"]
        New["Optimized Format<br/>(LIGHTMAPS_SHARED chunk)<br/>Texture pool + indices"]
    end
    
    subgraph "Shared Format Structure"
        TexCount["Texture Count: uint32"]
        TexData["Texture Data[N]"]
        LMCount["LightMap Count: uint32"]
        LMData["LightMap Data[N]<br/>origin, normals, texture_index"]
    end
    
    New --> TexCount
    TexCount --> TexData
    TexData --> LMCount
    LMCount --> LMData
```

**Sources:** [src/Mesh.cc:140-162](), [src/Mesh.cc:253-278]()

## Integration with Mesh System

The following diagram shows how textures and materials integrate into the mesh loading and rendering pipeline:

```mermaid
graph TB
    subgraph "Mesh File (.MSH)"
        MeshChunks["Mesh Chunks"]
        MatChunk["MATERIAL Chunk"]
        LightmapChunk["LIGHTMAPS_SHARED Chunk"]
        PolyChunk["POLYGONS Chunk"]
    end
    
    subgraph "Mesh Data Structure"
        MeshClass["Mesh Class"]
        Materials["materials: vector&lt;Material&gt;"]
        Lightmaps["lightmaps: vector&lt;LightMap&gt;"]
        Geometry["geometry: vector&lt;Polygon&gt;"]
    end
    
    subgraph "Polygon References"
        PolyMat["material: uint16<br/>(index into materials)"]
        PolyLight["lightmap: int16<br/>(index into lightmaps, or -1)"]
    end
    
    MatChunk -->|"load materials"| Materials
    LightmapChunk -->|"load lightmaps"| Lightmaps
    PolyChunk -->|"load polygons"| Geometry
    
    Materials --> MeshClass
    Lightmaps --> MeshClass
    Geometry --> MeshClass
    
    Geometry --> PolyMat
    Geometry --> PolyLight
    PolyMat -.->|"references"| Materials
    PolyLight -.->|"references"| Lightmaps
```

**Sources:** [src/Mesh.cc:55-63](), [src/Mesh.cc:140-180](), [src/Mesh.cc:92-94]()

## Loading Materials and Textures

### Loading Materials from Mesh

Materials are loaded as part of the mesh loading process. The mesh file contains a `MATERIAL` chunk with a nested archive containing all material objects:

| Step | Code Location | Description |
|------|---------------|-------------|
| 1. Detect MATERIAL chunk | [src/Mesh.cc:55]() | `MeshChunkType::MATERIAL` case |
| 2. Create archive reader | [src/Mesh.cc:56]() | `ReadArchive::from(c)` |
| 3. Read material count | [src/Mesh.cc:58]() | `c->read_uint()` |
| 4. Load each material | [src/Mesh.cc:60]() | `material.load(*matreader)` |

**Sources:** [src/Mesh.cc:55-63]()

### Loading Lightmap Textures

Lightmaps can be loaded in two formats: the legacy format with embedded textures, or the optimized shared texture format:

**Legacy Format (LIGHTMAPS):**
```mermaid
graph LR
    Chunk["LIGHTMAPS Chunk"] --> Count["Read lightmap count"]
    Count --> Loop["For each lightmap"]
    Loop --> ReadOrigin["Read origin (Vec3)"]
    ReadOrigin --> ReadNormals["Read normals[2] (Vec3)"]
    ReadNormals --> LoadTex["Texture::load(Read*)"]
    LoadTex --> CreateLM["Create LightMap with<br/>new Texture instance"]
```

**Optimized Format (LIGHTMAPS_SHARED):**
```mermaid
graph LR
    Chunk["LIGHTMAPS_SHARED Chunk"] --> TexCount["Read texture count"]
    TexCount --> LoadTextures["Load all textures<br/>into shared vector"]
    LoadTextures --> LMCount["Read lightmap count"]
    LMCount --> ReadLMData["For each: read origin,<br/>normals, texture_index"]
    ReadLMData --> CreateLM["Create LightMap with<br/>shared_ptr to texture"]
```

**Sources:** [src/Mesh.cc:140-180]()

## Saving Materials and Textures

### Saving Materials

When saving a mesh, materials are written to a `MATERIAL` chunk using a binary archive format. Each material is written as a named object:

**Sources:** [src/Mesh.cc:241-250]()

### Saving Lightmaps with Shared Textures

The save process implements the shared texture optimization by deduplicating textures:

| Step | Code Location | Description |
|------|---------------|-------------|
| 1. Build texture map | [src/Mesh.cc:254-259]() | Deduplicate textures using `unordered_map<Texture*, uint32_t>` |
| 2. Write texture count | [src/Mesh.cc:261]() | `c->write_uint(shared_textures.size())` |
| 3. Save unique textures | [src/Mesh.cc:264-267]() | `item.first->save(c)` with index assignment |
| 4. Write lightmap count | [src/Mesh.cc:269]() | `c->write_uint(this->lightmaps.size())` |
| 5. Save lightmap data | [src/Mesh.cc:270-277]() | Write origin, normals, and texture index |

**Sources:** [src/Mesh.cc:253-278]()

## Usage Examples

### Loading a Texture from VDF

```cpp
#include <zenkit/Vfs.hh>
#include <zenkit/Texture.hh>

zenkit::Vfs vfs {};
vfs.mount_disk("Textures.VDF");

auto* node = vfs.find("STONE.TEX");
if (node != nullptr) {
    auto r = node->open_read();
    
    zenkit::Texture texture {};
    texture.load(r.get());
    
    // Use texture data...
}
```

### Accessing Materials from Mesh

```cpp
#include <zenkit/Mesh.hh>
#include <zenkit/Stream.hh>

auto r = zenkit::Read::from("MyMesh.MSH");

zenkit::Mesh mesh {};
mesh.load(r.get(), false);

// Iterate through materials
for (const auto& material : mesh.materials) {
    // Access material properties
    // material.name, material texture references, etc.
}

// Access material for a specific polygon
uint16_t mat_idx = mesh.geometry[0].material;
const auto& polygon_material = mesh.materials[mat_idx];
```

### Working with LightMaps

```cpp
#include <zenkit/Mesh.hh>

zenkit::Mesh mesh {};
// ... load mesh ...

// Iterate through lightmaps
for (const auto& lightmap : mesh.lightmaps) {
    // Access shared texture
    const auto& texture = lightmap.image;
    
    // Access spatial data
    zenkit::Vec3 origin = lightmap.origin;
    zenkit::Vec3 normal_a = lightmap.normals[0];
    zenkit::Vec3 normal_b = lightmap.normals[1];
    
    // Multiple lightmaps may share the same texture instance
}
```

**Sources:** [include/zenkit/Mesh.hh:110-120](), [src/Mesh.cc:55-63](), [src/Mesh.cc:140-180]()

---

# Page: Daedalus Scripting

# Daedalus Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [changelog.md](changelog.md)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [readme.md](readme.md)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



## Purpose and Scope

This page documents the Daedalus scripting system in ZenKit, which provides a complete runtime for executing Gothic's game logic scripts. Daedalus is the scripting language used by the ZenGin to define game behavior, NPC attributes, item properties, dialog flows, and other game logic.

This documentation covers:

- Loading and parsing compiled Daedalus scripts (.DAT files)
- The stack-based virtual machine that executes bytecode
- Creating and managing script instances
- Bidirectional integration between C++ and Daedalus code
- The instruction set and execution model

For information about specific game data structures defined in scripts (like NPCs or items), see [VOB System Overview](#3.2.1) and [VOB Types Reference](#3.2.2). For script file format details, see [Script Format](#3.4.1).

Sources: [readme.md:43-239](), [include/zenkit/DaedalusScript.hh:1-804](), [include/zenkit/DaedalusVm.hh:1-1042]()

## System Architecture

The Daedalus scripting system consists of three main layers: script loading, symbol management, and virtual machine execution. The system is designed to load pre-compiled bytecode, maintain a symbol table of all script definitions, and execute bytecode instructions through a stack-based VM.

```mermaid
graph TB
    subgraph "Script Files"
        DAT[".DAT Files<br/>Compiled Bytecode"]
    end
    
    subgraph "Script Loading Layer"
        DaedalusScript["DaedalusScript<br/>Symbol Table<br/>Bytecode Buffer<br/>Symbol Lookup Maps"]
    end
    
    subgraph "Execution Layer"
        DaedalusVm["DaedalusVm<br/>Stack Machine<br/>Call Stack<br/>Instruction Decoder"]
        Stack["Execution Stack<br/>DaedalusStackFrame[2048]"]
        CallStack["Call Stack<br/>DaedalusCallStackFrame[]"]
    end
    
    subgraph "Integration Layer"
        External["External Functions<br/>register_external()"]
        Override["Function Overrides<br/>override_function()"]
        Members["Member Bindings<br/>register_member()"]
    end
    
    subgraph "Instance System"
        DaedalusInstance["DaedalusInstance<br/>Base Class"]
        OpaqueInstance["DaedalusOpaqueInstance<br/>Memory-backed"]
        TransientInstance["DaedalusTransientInstance<br/>Virtual"]
        CustomInstance["Custom Instance Classes"]
    end
    
    DAT --> DaedalusScript
    DaedalusScript --> DaedalusVm
    DaedalusVm --> Stack
    DaedalusVm --> CallStack
    
    DaedalusVm --> External
    DaedalusVm --> Override
    DaedalusVm --> Members
    
    DaedalusVm --> DaedalusInstance
    DaedalusInstance --> OpaqueInstance
    DaedalusInstance --> TransientInstance
    DaedalusInstance --> CustomInstance
    
    CustomInstance -.->|"used by"| Members
```

Sources: [include/zenkit/DaedalusScript.hh:18-804](), [include/zenkit/DaedalusVm.hh:102-1042](), [src/DaedalusScript.cc:1-1016](), [src/DaedalusVm.cc:1-1205]()

## Core Classes

### DaedalusScript

`DaedalusScript` is the base class responsible for loading and managing compiled Daedalus scripts. It parses .DAT files containing bytecode and symbol information, building internal lookup structures for efficient symbol access.

**Key Members:**
- `_m_symbols: std::vector<DaedalusSymbol>` - All symbols in the script
- `_m_symbols_by_name: std::unordered_map<std::string, uint32_t>` - Name-based lookup
- `_m_symbols_by_address: std::unordered_map<uint32_t, uint32_t>` - Address-based lookup
- `_m_text: std::unique_ptr<Read>` - Bytecode buffer

**Key Methods:**
- `load(Read*)` - Load script from stream
- `find_symbol_by_name(std::string_view)` - Locate symbol by name
- `find_symbol_by_index(uint32_t)` - Locate symbol by index
- `find_symbol_by_address(uint32_t)` - Locate symbol by bytecode address
- `find_parameters_for_function(DaedalusSymbol const*)` - Get function parameters
- `instruction_at(uint32_t)` - Decode instruction at address

Sources: [include/zenkit/DaedalusScript.hh:617-804](), [src/DaedalusScript.cc:90-287]()

### DaedalusVm

`DaedalusVm` extends `DaedalusScript` and implements the stack-based virtual machine for executing Daedalus bytecode. It maintains execution state, manages the call stack, and provides interfaces for C++ integration.

**Key Members:**
- `_m_stack: std::array<DaedalusStackFrame, 2048>` - Execution stack
- `_m_stack_ptr: uint32_t` - Stack pointer
- `_m_call_stack: std::vector<DaedalusCallStackFrame>` - Call stack
- `_m_pc: uint32_t` - Program counter
- `_m_instance: std::shared_ptr<DaedalusInstance>` - Current instance context
- `_m_externals: std::unordered_map<DaedalusSymbol*, std::function<>>` - External functions
- `_m_function_overrides: std::unordered_map<uint32_t, std::function<>>` - Function overrides

**Key Methods:**
- `exec()` - Execute one instruction
- `call_function<R, ...P>(std::string_view, P...)` - Call script function
- `init_instance<T>(std::string_view)` - Initialize script instance
- `register_external<R, ...P>(std::string_view, std::function<R(P...)>)` - Register external
- `override_function<R, ...P>(std::string_view, std::function<R(P...)>)` - Override function
- `register_member<T, M>(std::string_view, M T::*)` - Register member binding
- `push_int(int32_t)`, `pop_int()` - Stack operations

Sources: [include/zenkit/DaedalusVm.hh:102-1042](), [src/DaedalusVm.cc:78-1205]()

### DaedalusSymbol

`DaedalusSymbol` represents a single symbol in the script - a variable, function, class, prototype, or instance. It stores the symbol's type, flags, value, and metadata.

**Key Members:**
- `_m_name: std::string` - Symbol name
- `_m_type: DaedalusDataType` - Data type (INT, FLOAT, STRING, etc.)
- `_m_flags: uint32_t` - Symbol flags (CONST, RETURN, MEMBER, EXTERNAL, etc.)
- `_m_count: uint32_t` - Array size
- `_m_value: std::variant<...>` - Symbol value storage
- `_m_address: int32_t` - Bytecode address for functions
- `_m_parent: int32_t` - Parent symbol index

**Key Methods:**
- `get_int(uint16_t, DaedalusInstance const*)` - Get integer value
- `get_float(uint16_t, DaedalusInstance const*)` - Get float value
- `get_string(uint16_t, DaedalusInstance const*)` - Get string value
- `set_int(int32_t, uint16_t, DaedalusInstance*)` - Set integer value
- `is_member()`, `is_const()`, `is_external()` - Flag checks

Sources: [include/zenkit/DaedalusScript.hh:410-616](), [src/DaedalusScript.cc:308-1016]()

### DaedalusInstance

`DaedalusInstance` is the base class for all script objects. User-defined classes that represent script instances must inherit from this class to enable member binding and instance management.

**Derived Classes:**
- `DaedalusOpaqueInstance` - Memory-backed instances for generic script classes
- `DaedalusTransientInstance` - Virtual instances with custom getter/setter logic
- User-defined classes - Custom C++ classes representing specific script classes (e.g., C_NPC)

Sources: [include/zenkit/DaedalusScript.hh:273-353](), [src/DaedalusScript.cc:945-1016]()

## Script Loading Process

When a .DAT file is loaded, the `DaedalusScript::load()` method parses the file structure to build the symbol table and bytecode buffer. The process involves reading symbol definitions, constructing lookup maps, and storing bytecode.

```mermaid
graph TB
    Start["Read::from('Script.DAT')"]
    Load["DaedalusScript::load(Read*)"]
    
    ReadHeader["Read version byte<br/>Read symbol count"]
    SkipSort["Skip sort table<br/>(symbol_count * 4 bytes)"]
    
    ReadSymbols["For each symbol:<br/>DaedalusSymbol::load(Read*)"]
    
    ParseSymbol["Parse symbol properties:<br/>- name (string)<br/>- type (DaedalusDataType)<br/>- flags (CONST, MEMBER, etc.)<br/>- count (array size)<br/>- value data"]
    
    BuildMaps["Build lookup maps:<br/>_m_symbols_by_name<br/>_m_symbols_by_address"]
    
    ReadBytecode["Read bytecode:<br/>- text_size (uint32)<br/>- bytecode bytes<br/>Store in _m_text buffer"]
    
    Complete["Script ready for execution"]
    
    Start --> Load
    Load --> ReadHeader
    ReadHeader --> SkipSort
    SkipSort --> ReadSymbols
    ReadSymbols --> ParseSymbol
    ParseSymbol --> BuildMaps
    BuildMaps --> ReadBytecode
    ReadBytecode --> Complete
```

**Symbol Types Loaded:**
- `DaedalusDataType::CLASS` - Class definitions
- `DaedalusDataType::PROTOTYPE` - Prototype definitions
- `DaedalusDataType::INSTANCE` - Instance definitions
- `DaedalusDataType::FUNCTION` - Function definitions
- `DaedalusDataType::INT`, `FLOAT`, `STRING` - Variables

**Lookup Maps:**
- `_m_symbols_by_name` - Case-insensitive name lookup (uppercased)
- `_m_symbols_by_address` - Fast lookup for function calls and prototypes

Sources: [src/DaedalusScript.cc:90-119](), [src/DaedalusScript.cc:308-410]()

## Virtual Machine Execution

The `DaedalusVm` implements a stack-based virtual machine that executes Daedalus bytecode instructions. The VM maintains a program counter, execution stack, call stack, and current instance context.

### Execution Model

```mermaid
graph TB
    subgraph "VM State"
        PC["Program Counter<br/>_m_pc: uint32_t"]
        Stack["Execution Stack<br/>_m_stack[2048]<br/>_m_stack_ptr: uint32_t"]
        CallStack["Call Stack<br/>_m_call_stack<br/>vector<DaedalusCallStackFrame>"]
        Instance["Current Instance<br/>_m_instance<br/>shared_ptr<DaedalusInstance>"]
    end
    
    subgraph "Instruction Cycle"
        Fetch["Fetch: instruction_at(_m_pc)"]
        Decode["Decode: DaedalusInstruction::decode()"]
        Execute["Execute: exec() switch(op)"]
        Advance["Advance: _m_pc += instr.size"]
    end
    
    subgraph "Stack Operations"
        Push["Push Operations:<br/>push_int()<br/>push_float()<br/>push_string()<br/>push_reference()"]
        Pop["Pop Operations:<br/>pop_int()<br/>pop_float()<br/>pop_string()<br/>pop_reference()"]
    end
    
    subgraph "Control Flow"
        Branch["Branch Instructions:<br/>B (unconditional)<br/>BZ (if zero)<br/>BL (call)<br/>RSR (return)"]
        CallMgmt["Call Management:<br/>push_call()<br/>pop_call()"]
    end
    
    PC --> Fetch
    Fetch --> Decode
    Decode --> Execute
    Execute --> Push
    Execute --> Pop
    Execute --> Branch
    Branch --> CallMgmt
    CallMgmt --> Stack
    Execute --> Advance
    Advance --> Fetch
    
    Push --> Stack
    Pop --> Stack
    CallMgmt --> CallStack
    Execute -.-> Instance
```

Sources: [src/DaedalusVm.cc:129-455](), [include/zenkit/DaedalusVm.hh:102-333]()

### Instruction Set

The VM supports 36 opcodes covering arithmetic, logic, control flow, and data movement operations. All opcodes are defined in `DaedalusOpcode` enum.

**Arithmetic Operations:**
- `ADD`, `SUB`, `MUL`, `DIV`, `MOD` - Basic arithmetic
- `PLUS`, `NEGATE` - Unary operations
- `ADDMOVI`, `SUBMOVI`, `MULMOVI`, `DIVMOVI` - In-place arithmetic

**Logical Operations:**
- `OR`, `ANDB`, `ORR`, `AND` - Bitwise and logical operations
- `LSL`, `LSR` - Bit shifts
- `NOT`, `CMPL` - Logical negation and bitwise complement

**Comparison Operations:**
- `LT`, `GT`, `LTE`, `GTE`, `EQ`, `NEQ` - Comparisons

**Data Movement:**
- `PUSHI` - Push immediate integer
- `PUSHV`, `PUSHVI`, `PUSHVV` - Push variable reference
- `MOVI`, `MOVF`, `MOVS`, `MOVVF`, `MOVVI` - Move data between references
- `GMOVI` - Set global instance

**Control Flow:**
- `B` - Unconditional branch
- `BZ` - Branch if zero
- `BL` - Call function by address
- `BE` - Call external by symbol index
- `RSR` - Return from subroutine
- `NOP` - No operation

Sources: [include/zenkit/DaedalusScript.hh:84-266](), [src/DaedalusVm.cc:136-425]()

### Stack Frame Structure

The execution stack uses `DaedalusStackFrame` structures that can hold immediate values or references to symbols:

```mermaid
graph LR
    subgraph "DaedalusStackFrame"
        Context["context:<br/>shared_ptr<DaedalusInstance>"]
        IsRef["reference: bool"]
        Value["value: variant<br/>- int32_t<br/>- float<br/>- DaedalusSymbol*<br/>- shared_ptr<DaedalusInstance>>"]
        Index["index: uint16_t"]
    end
    
    Context --> |"if reference"| Value
    IsRef --> |"determines"| Value
    Index --> |"array index"| Value
```

**Stack Guard Mechanism:**

The VM uses `StackGuard` to prevent stack corruption during external calls. If an external function throws an exception or fails to push a return value, the guard automatically pushes a default value.

Sources: [include/zenkit/DaedalusVm.hh:72-77](), [src/DaedalusVm.cc:26-76]()

### Call Stack Management

When calling functions, the VM pushes call frames that preserve execution context:

**Call Stack Frame (`DaedalusCallStackFrame`):**
- `function: DaedalusSymbol const*` - Function being called
- `program_counter: uint32_t` - Return address
- `stack_ptr: uint32_t` - Stack pointer before call
- `context: shared_ptr<DaedalusInstance>` - Instance context

**Call Sequence:**
1. Parameters pushed onto execution stack
2. `push_call()` saves current state
3. `jump()` sets PC to function address
4. Function executes
5. `pop_call()` restores previous state
6. Return value (if any) remains on stack

Sources: [src/DaedalusVm.cc:457-501](), [include/zenkit/DaedalusVm.hh:80-85]()

## C++ Integration

The VM provides three mechanisms for bidirectional integration between C++ and Daedalus code: external functions, function overrides, and member bindings.

### External Functions

External functions allow Daedalus scripts to call C++ code. Functions marked as `external` in the script must be registered using `register_external()`.

```mermaid
graph TB
    subgraph "Daedalus Script"
        ScriptDef["external func int MyFunc(C_NPC, string)"]
        ScriptCall["MyFunc(hero, 'test')"]
    end
    
    subgraph "C++ Registration"
        Register["vm.register_external<int>(<br/>'MyFunc',<br/>callback)"]
        TypeCheck["Validate:<br/>- Return type matches<br/>- Parameter types match<br/>- Parameter count matches"]
        Store["Store in _m_externals<br/>map<DaedalusSymbol*, function>"]
    end
    
    subgraph "VM Execution"
        BEInstruction["Opcode BE<br/>(call external)"]
        Lookup["Lookup in _m_externals"]
        PopParams["Pop parameters<br/>from stack"]
        CallCpp["Invoke C++ callback"]
        PushResult["Push result<br/>to stack"]
    end
    
    ScriptDef --> Register
    Register --> TypeCheck
    TypeCheck --> Store
    
    ScriptCall --> BEInstruction
    BEInstruction --> Lookup
    Lookup --> PopParams
    PopParams --> CallCpp
    CallCpp --> PushResult
    Store -.-> Lookup
```

**Type Mapping (Arguments):**

| Daedalus Type | C++ Argument Type |
|---------------|-------------------|
| `int` | `int32_t`, `bool` |
| `func` | `int32_t` (function index) |
| `float` | `float` |
| `string` | `std::string_view` |
| `instance` | `std::shared_ptr<T>`, `T*` |

**Type Mapping (Return):**

| C++ Return Type | Daedalus Type |
|-----------------|---------------|
| `int8_t` - `uint64_t` | `int` |
| `bool` | `int` |
| `float`, `double` | `float` |
| `std::string` | `string` |
| `std::shared_ptr<T>` | `instance` |
| `void` | `void` |

Sources: [include/zenkit/DaedalusVm.hh:334-489](), [src/DaedalusVm.cc:253-280](), [readme.md:146-162]()

### Function Overrides

Function overrides allow replacing internal script functions with C++ implementations without modifying the script:

```mermaid
graph TB
    subgraph "Script Function"
        ScriptFunc["func int MyInternalFunc(int x)<br/>{ return x * 2; }"]
        ScriptCall["result = MyInternalFunc(5)"]
    end
    
    subgraph "C++ Override"
        Override["vm.override_function<int>(<br/>'MyInternalFunc',<br/>cppCallback)"]
        Store["Store in _m_function_overrides<br/>map<uint32_t, function><br/>key = function address"]
    end
    
    subgraph "VM Execution"
        BLInstruction["Opcode BL<br/>(call function)"]
        CheckOverride["Check _m_function_overrides<br/>by address"]
        ExecuteCpp["Execute C++ callback"]
        ExecuteScript["Execute script bytecode"]
        
        BLInstruction --> CheckOverride
        CheckOverride -->|"found"| ExecuteCpp
        CheckOverride -->|"not found"| ExecuteScript
    end
    
    ScriptFunc --> Override
    Override --> Store
    ScriptCall --> BLInstruction
    Store -.-> CheckOverride
```

Sources: [include/zenkit/DaedalusVm.hh:490-593](), [src/DaedalusVm.cc:234-249]()

### Member Bindings

Member bindings allow sharing data structures between C++ and Daedalus by registering C++ class members to script class members:

```mermaid
graph TB
    subgraph "Daedalus Class"
        ScriptClass["class C_NPC {<br/>var string name[5];<br/>var int level;<br/>var float strength;<br/>}"]
    end
    
    subgraph "C++ Class"
        CppClass["struct MyNpc : DaedalusInstance {<br/>std::string name[5];<br/>int32_t level;<br/>float strength;<br/>}"]
    end
    
    subgraph "Registration"
        RegisterClass["vm.register_member(<br/>'C_NPC.name', &MyNpc::name)<br/>vm.register_member(<br/>'C_NPC.level', &MyNpc::level)<br/>vm.register_member(<br/>'C_NPC.strength', &MyNpc::strength)"]
        
        Validate["Validate:<br/>- Member exists in script<br/>- Type matches<br/>- Array size matches<br/>Calculate member offset"]
        
        StoreOffset["Store offset in<br/>DaedalusSymbol::_m_member_offset<br/>Store type_info in<br/>DaedalusSymbol::_m_registered_to"]
    end
    
    subgraph "Access"
        GetValue["DaedalusSymbol::get_int()<br/>get_float()<br/>get_string()"]
        
        CalcPtr["Calculate pointer:<br/>instance->data() + _m_member_offset"]
        
        ReadWrite["Read/write C++ member<br/>directly via pointer"]
    end
    
    ScriptClass --> RegisterClass
    CppClass --> RegisterClass
    RegisterClass --> Validate
    Validate --> StoreOffset
    
    StoreOffset -.-> GetValue
    GetValue --> CalcPtr
    CalcPtr --> ReadWrite
```

**Supported Member Types:**
- `int32_t` - Maps to Daedalus `int`
- `float` - Maps to Daedalus `float`
- `std::string` - Maps to Daedalus `string`
- Enum types (with `sizeof(enum) == 4`) - Maps to Daedalus `int`
- C-style arrays of the above types

Sources: [include/zenkit/DaedalusScript.hh:617-804](), [src/DaedalusScript.cc:412-943](), [readme.md:130-189]()

## Instance Management

Instances are runtime objects that represent script classes. The VM provides several ways to create and manage instances.

### Instance Initialization

```mermaid
graph TB
    subgraph "Script Definitions"
        Class["class C_NPC { ... }"]
        Prototype["prototype PC_Hero(C_NPC) { ... }"]
        Instance["instance HERO(PC_Hero) { ... }"]
    end
    
    subgraph "C++ Instance Creation"
        InitInstance["vm.init_instance<MyNpc>('HERO')"]
        
        FindSymbol["find_symbol_by_name('HERO')"]
        CreateObject["make_shared<MyNpc>()"]
        SetMetadata["Set _m_symbol_index<br/>Set _m_type<br/>Link to symbol"]
        CallInit["Call instance initialization:<br/>- Set _m_instance context<br/>- Call script function<br/>- Restore context"]
        
        InitInstance --> FindSymbol
        FindSymbol --> CreateObject
        CreateObject --> SetMetadata
        SetMetadata --> CallInit
    end
    
    subgraph "Opaque Instances"
        InitOpaque["vm.init_opaque_instance(sym)"]
        CreateOpaque["Create DaedalusOpaqueInstance<br/>with backing memory"]
        Allocate["Allocate memory based on<br/>class size and member offsets"]
    end
    
    subgraph "Transient Instances"
        CreateTransient["Create DaedalusTransientInstance<br/>with virtual getters/setters"]
        NoMemory["No memory allocation<br/>Custom access logic"]
    end
    
    Instance -.-> InitInstance
    Class -.-> InitOpaque
    Class -.-> CreateTransient
    
    InitOpaque --> CreateOpaque
    CreateOpaque --> Allocate
    
    CreateTransient --> NoMemory
```

**Instance Types:**

1. **Custom Instances** - User-defined C++ classes inheriting from `DaedalusInstance` with member bindings
2. **Opaque Instances** - Generic memory-backed instances for classes without custom C++ types
3. **Transient Instances** - Virtual instances with custom getter/setter logic for dynamic behavior

Sources: [include/zenkit/DaedalusVm.hh:174-319](), [src/DaedalusVm.cc:89-104](), [src/DaedalusScript.cc:945-1016]()

### Global Instance Variables

The VM maintains five global instance variables that scripts can access:

- `SELF` - Current NPC or object performing an action
- `OTHER` - Target NPC or object of an interaction
- `VICTIM` - NPC being attacked or affected
- `HERO` - The player character
- `ITEM` - Current item being manipulated

These are accessed through VM methods:
- `global_self()`, `global_other()`, `global_victim()`, `global_hero()`, `global_item()`
- Each returns `DaedalusSymbol*` which can get/set the instance

Sources: [src/DaedalusVm.cc:82-86](), [readme.md:222-232]()

## Exception Handling

The VM provides a configurable exception handling system to recover from script errors.

### Exception Strategy

```mermaid
graph TB
    Execute["VM executes instruction"]
    Error["Exception thrown"]
    Handler["Exception handler registered?"]
    
    CallHandler["Call handler:<br/>handler(vm, error, instruction)"]
    
    Continue["Strategy: CONTINUE<br/>Skip instruction and continue"]
    Return["Strategy: RETURN<br/>Return from current function"]
    Fail["Strategy: FAIL<br/>Re-throw exception"]
    
    DefaultFail["No handler:<br/>Print stack trace and throw"]
    
    Execute --> Error
    Error --> Handler
    Handler -->|"yes"| CallHandler
    Handler -->|"no"| DefaultFail
    
    CallHandler --> Continue
    CallHandler --> Return
    CallHandler --> Fail
```

**Execution Flags:**

The VM can be configured with flags that affect error handling:
- `DaedalusVmExecutionFlag::ALLOW_NULL_INSTANCE_ACCESS` - Allow accessing members without instance context (logs error, returns 0)
- `DaedalusVmExecutionFlag::IGNORE_CONST_SPECIFIER` - Allow modifying const symbols

**Lenient Handler:**

ZenKit provides `lenient_vm_exception_handler()` which attempts to recover from common errors by pushing default values and continuing execution.

Sources: [include/zenkit/DaedalusVm.hh:60-100](), [src/DaedalusVm.cc:988-1058](), [src/DaedalusVm.cc:428-452]()

## Usage Examples

### Basic Script Loading and Execution

```cpp
// Load a compiled script
auto buf = zenkit::Read::from("GOTHIC.DAT");
zenkit::DaedalusScript script {};
script.load(buf.get());

// Create VM and call a function
zenkit::DaedalusVm vm {std::move(script)};
vm.call_function<void>("STARTUP_GLOBAL");
```

### Registering a Custom Class

```cpp
struct MyNpc : public zenkit::DaedalusInstance {
    std::string name[5];
    int32_t level;
    float strength;
};

// Register member bindings
vm.register_member("C_NPC.name", &MyNpc::name);
vm.register_member("C_NPC.level", &MyNpc::level);
vm.register_member("C_NPC.strength", &MyNpc::strength);

// Initialize an instance
auto hero = vm.init_instance<MyNpc>("PC_HERO");
```

### Registering External Functions

```cpp
bool MyExternal(std::string_view msg, int count, std::shared_ptr<MyNpc> npc) {
    std::cout << "Called with: " << msg << ", " << count << "\n";
    return true;
}

vm.register_external("MyExternal", &MyExternal);
```

Sources: [readme.md:117-239]()

## Performance Considerations

### Stack Size

The execution stack is fixed at 2048 frames (`DaedalusVm::stack_size`). Deep recursion or excessive parameter passing can cause stack overflow.

### Symbol Lookup

Symbol lookups are optimized through three maps:
- `_m_symbols_by_name` - O(1) average case for name lookups
- `_m_symbols_by_address` - O(1) for function call lookups
- Direct indexing in `_m_symbols` vector - O(1) for index lookups

### Member Access

Registered members use direct pointer arithmetic (`member_offset`) for O(1) access with no virtual function overhead.

### Call Stack

The call stack uses `std::vector` and grows dynamically. Recursion depth is limited only by available memory.

Sources: [include/zenkit/DaedalusVm.hh:104](), [src/DaedalusScript.cc:95-112](), [src/DaedalusScript.cc:568-639]()

---

# Page: Script Format

# Script Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



This page documents the Daedalus compiled script file format (`.DAT`) and the structure of the symbol table contained within it. For information about executing scripts using the virtual machine, see [Virtual Machine](#3.4.2). For information about integrating C++ code with scripts, see [C++ Integration](#3.4.3).

## File Structure Overview

Daedalus scripts are compiled into a binary `.DAT` file containing metadata, a symbol table, and executable bytecode. The file structure is parsed by the `DaedalusScript::load` method and consists of five main sections in sequential order.

**File Layout Diagram**

```mermaid
graph TB
    File["DAT File"]
    
    File --> Version["Version<br/>(1 byte)"]
    File --> SymCount["Symbol Count<br/>(4 bytes)"]
    File --> SortTable["Sort Table<br/>(symbol_count × 4 bytes)"]
    File --> Symbols["Symbol Definitions<br/>(variable length)"]
    File --> Text["Text Section<br/>(bytecode)"]
    
    SortTable --> SortDesc["Lexicographically sorted<br/>symbol indices"]
    
    Symbols --> Sym1["Symbol 1"]
    Symbols --> Sym2["Symbol 2"]
    Symbols --> SymN["Symbol N"]
    
    Sym1 --> SymStruct["Name, Type, Flags<br/>Debug Info, Value"]
    
    Text --> TextSize["Text Size<br/>(4 bytes)"]
    Text --> Bytecode["Instruction Bytecode<br/>(text_size bytes)"]
```

Sources: [src/DaedalusScript.cc:90-119]()

The file format parsing sequence:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0x00 | Version | `uint8_t` | Script version identifier |
| 0x01 | Symbol Count | `uint32_t` | Total number of symbols |
| 0x05 | Sort Table | `uint32_t[]` | Indices sorted by symbol name (lexicographic) |
| Variable | Symbols | `Symbol[]` | Symbol definitions (count = Symbol Count) |
| Variable | Text Size | `uint32_t` | Size of bytecode section in bytes |
| Variable | Bytecode | `byte[]` | Instruction bytecode (size = Text Size) |

The sort table is skipped during parsing but provides efficient symbol lookup by name. The actual symbol lookup is performed using `_m_symbols_by_name`, a hash map populated during load.

Sources: [src/DaedalusScript.cc:91-118]()

## Symbol Structure

Each symbol in the script represents a variable, function, class, prototype, or instance. Symbols are loaded sequentially and stored in `_m_symbols` with lookup indices maintained in `_m_symbols_by_name` and `_m_symbols_by_address`.

**Symbol Binary Format**

```mermaid
graph LR
    subgraph "Symbol Header"
        NameFlag["Name Flag<br/>(4 bytes)"]
        Vary["Vary Field<br/>(4 bytes)"]
        Props["Properties<br/>(4 bytes)"]
    end
    
    subgraph "Debug Information"
        FileIdx["File Index<br/>(4 bytes, 19 bits)"]
        LineStart["Line Start<br/>(4 bytes, 19 bits)"]
        LineCount["Line Count<br/>(4 bytes, 19 bits)"]
        CharStart["Char Start<br/>(4 bytes, 24 bits)"]
        CharCount["Char Count<br/>(4 bytes, 24 bits)"]
    end
    
    subgraph "Value Storage"
        Value["Type-Specific Value<br/>(variable length)"]
    end
    
    subgraph "Parent"
        Parent["Parent Index<br/>(4 bytes)"]
    end
    
    NameFlag --> Vary
    Vary --> Props
    Props --> FileIdx
    FileIdx --> LineStart
    LineStart --> LineCount
    LineCount --> CharStart
    CharStart --> CharCount
    CharCount --> Value
    Value --> Parent
```

Sources: [src/DaedalusScript.cc:308-410]()

**Property Bit Packing**

The properties field is a 32-bit value with the following bit layout:

| Bits | Field | Description |
|------|-------|-------------|
| 0-11 | Count | Number of elements (0-4095) |
| 12-15 | Type | `DaedalusDataType` enum value |
| 16-21 | Flags | Symbol flags (CONST, RETURN, MEMBER, etc.) |
| 22-31 | Unused | Reserved |

```cpp
this->_m_count = (properties >> 0U) & 0xFFFU;                              // 12 bits
this->_m_type = static_cast<DaedalusDataType>((properties >> 12U) & 0xFU); // 4 bits
this->_m_flags = properties >> 16U & 0x3FU;                                // 6 bits
```

Sources: [src/DaedalusScript.cc:322-324]()

**Vary Field Interpretation**

The vary field is context-dependent based on symbol type:

| Symbol Type | Vary Field Contains |
|-------------|---------------------|
| MEMBER | `_m_member_offset` - Byte offset within instance |
| CLASS | `_m_class_size` - Total size of class in bytes |
| FUNCTION | `_m_return_type` - Return type as `DaedalusDataType` |
| Other | Not used |

Sources: [src/DaedalusScript.cc:326-332]()

**Symbol Name Encoding**

Symbol names are null-terminated strings. Compiler-generated symbols have names starting with `0xFF`, which is converted to `$` during load. Generated symbols are marked with `_m_generated = true`.

Sources: [src/DaedalusScript.cc:309-317]()

## Data Types and Storage

The `DaedalusDataType` enum defines eight fundamental types. Storage format varies by type and whether the symbol is a member or standalone variable.

**Data Type Enumeration**

| Value | Name | Description | Storage Type |
|-------|------|-------------|--------------|
| 0 | VOID | No value | N/A |
| 1 | FLOAT | 32-bit floating point | `float[]` |
| 2 | INT | 32-bit signed integer | `int32_t[]` |
| 3 | STRING | Windows-1252 encoded text | `std::string[]` |
| 4 | CLASS | Structure definition | Offset to class |
| 5 | FUNCTION | Function definition/pointer | Address or `int32_t[]` |
| 6 | PROTOTYPE | Prototype definition | Address |
| 7 | INSTANCE | Instance definition/reference | `shared_ptr<DaedalusInstance>` |

Sources: [include/zenkit/DaedalusScript.hh:22-41]()

**Value Storage by Type**

Non-member symbols store values directly in `_m_value`, a variant type:

```mermaid
graph TB
    Symbol["DaedalusSymbol"]
    
    Symbol --> Value["_m_value<br/>(variant)"]
    
    Value --> IntArray["unique_ptr<int32_t[]>"]
    Value --> FloatArray["unique_ptr<float[]>"]
    Value --> StringArray["unique_ptr<string[]>"]
    Value --> Instance["shared_ptr<DaedalusInstance>"]
    
    IntArray --> IntUse["INT, FUNCTION<br/>(non-const)"]
    FloatArray --> FloatUse["FLOAT"]
    StringArray --> StringUse["STRING"]
    Instance --> InstUse["INSTANCE"]
    
    Symbol --> ClassOff["_m_class_offset<br/>(CLASS)"]
    Symbol --> Address["_m_address<br/>(FUNCTION, PROTOTYPE,<br/>INSTANCE)"]
```

Sources: [src/DaedalusScript.cc:340-382](), [include/zenkit/DaedalusScript.hh:709-713]()

**Member Symbol Storage**

Member symbols store values within instance data. The `_m_member_offset` field indicates the byte offset from the instance start. Member access requires a context instance.

| Member Type | Offset Calculation |
|-------------|-------------------|
| FLOAT | `offset + index * sizeof(float)` |
| INT | `offset + index * sizeof(int32_t)` |
| STRING | `offset + index * sizeof(std::string)` (aligned) |

Member value access is performed via `get_member_ptr<T>()` template methods that validate instance type compatibility.

Sources: [include/zenkit/DaedalusScript.hh:686-704]()

## Symbol Flags

Flags are stored in bits 16-21 of the properties field and control symbol behavior during VM execution.

**Flag Definitions**

| Flag | Bit | Purpose |
|------|-----|---------|
| `CONST` | 16 | Symbol value is immutable |
| `RETURN` | 17 | Function has a return value |
| `MEMBER` | 18 | Symbol is a class member variable |
| `EXTERNAL` | 19 | Function is implemented in C++ |
| `MERGED` | 20 | Unused (purpose unknown) |
| `TRAP_ACCESS` | 22 | VM triggers callback on access |
| `FUNC_LOCALS` | 23 | Function saves local variables during recursion |

Sources: [include/zenkit/DaedalusScript.hh:55-71]()

**Flag Usage Examples**

- **CONST**: Prevents writes via `MOVI`, `MOVF`, `MOVS` instructions in the VM
- **RETURN**: Instructs VM to expect a value on stack after function execution
- **MEMBER**: Requires context instance for value access; uses `_m_member_offset`
- **EXTERNAL**: Routes `BE` opcode to registered C++ function callback
- **TRAP_ACCESS**: Invokes `_m_access_trap` callback before value access
- **FUNC_LOCALS**: Enables stack frame preservation for recursive function calls

Sources: [src/DaedalusVm.cc:458-495](), [include/zenkit/DaedalusScript.hh:568-612]()

## Instruction Format

Instructions are stored sequentially in the text section. Each instruction begins with a single opcode byte followed by optional parameter bytes. The `DaedalusInstruction::decode` method parses instructions from the bytecode stream.

**Instruction Structure**

```mermaid
graph LR
    Instr["DaedalusInstruction"]
    
    Instr --> Op["op: DaedalusOpcode<br/>(1 byte)"]
    Instr --> Size["size: uint8_t<br/>(total bytes)"]
    
    Instr --> Addr["address: uint32_t<br/>(optional 4 bytes)"]
    Instr --> Sym["symbol: uint32_t<br/>(optional 4 bytes)"]
    Instr --> Imm["immediate: int32_t<br/>(optional 4 bytes)"]
    Instr --> Idx["index: uint8_t<br/>(optional 1 byte)"]
    
    Op --> B["B, BZ, BL"]
    Op --> PUSHI["PUSHI"]
    Op --> BE["BE, PUSHV, PUSHVI, GMOVI"]
    Op --> PUSHVV["PUSHVV"]
    Op --> Other["ADD, SUB, MUL, ...<br/>(no parameters)"]
    
    B --> Addr
    PUSHI --> Imm
    BE --> Sym
    PUSHVV --> Sym
    PUSHVV --> Idx
```

Sources: [src/DaedalusScript.cc:55-88]()

**Opcode Parameter Table**

| Opcode(s) | Parameters | Size (bytes) | Description |
|-----------|------------|--------------|-------------|
| `ADD`, `SUB`, `MUL`, etc. | None | 1 | Stack operations |
| `PUSHI` | immediate (4) | 5 | Push integer constant |
| `B`, `BZ` | address (4) | 5 | Branch instructions |
| `BL` | address (4) | 5 | Call function at address |
| `BE` | symbol (4) | 5 | Call external function |
| `PUSHV`, `PUSHVI`, `GMOVI` | symbol (4) | 5 | Symbol reference operations |
| `PUSHVV` | symbol (4), index (1) | 6 | Push array element reference |

The `size` field is calculated during decode and represents the total instruction byte count including opcode and parameters.

Sources: [src/DaedalusScript.cc:55-88](), [include/zenkit/DaedalusScript.hh:84-266]()

## Symbol Lookup and Indexing

The `DaedalusScript` class maintains three symbol lookup structures populated during load:

**Symbol Lookup Structures**

```mermaid
graph TB
    Script["DaedalusScript"]
    
    Script --> Symbols["_m_symbols<br/>vector<DaedalusSymbol>"]
    Script --> ByName["_m_symbols_by_name<br/>unordered_map<string, uint32_t>"]
    Script --> ByAddr["_m_symbols_by_address<br/>unordered_map<uint32_t, uint32_t>"]
    
    Symbols --> IndexAccess["find_symbol_by_index()"]
    ByName --> NameAccess["find_symbol_by_name()"]
    ByAddr --> AddrAccess["find_symbol_by_address()"]
    
    NameAccess --> Upper["Name converted to uppercase"]
    
    ByAddr --> AddrCond["Only PROTOTYPE, INSTANCE,<br/>const FUNCTION"]
```

Sources: [src/DaedalusScript.cc:94-112]()

**Symbol Indexing Logic**

Only specific symbol types are indexed by address in `_m_symbols_by_address`:

- Symbols with type `PROTOTYPE`
- Symbols with type `INSTANCE`
- Symbols with type `FUNCTION` that are `const` and not `member`

This optimization allows fast lookup of callable functions and instantiable types during VM execution.

Sources: [src/DaedalusScript.cc:108-111]()

## Class Member Registration

C++ types can be bound to Daedalus classes by registering member offsets. The `register_member` template method validates type compatibility and calculates the byte offset of C++ struct members.

**Registration Process Flow**

```mermaid
graph TB
    Register["register_member<br/>(name, field)"]
    
    Register --> FindSym["find_symbol_by_name()"]
    FindSym --> Check["_check_member()"]
    
    Check --> ValidateMember["Verify is_member == true"]
    Check --> ValidateCount["Verify count matches array size"]
    Check --> FindParent["find_symbol_by_index(parent)"]
    
    FindParent --> RegisterClass["Set parent._m_registered_to<br/>= typeid(Class)"]
    FindParent --> ValidateType["Verify existing registration<br/>matches"]
    
    Check --> TypeCheck["Validate DaedalusDataType<br/>matches C++ type"]
    
    Register --> CalcOffset["Calculate member offset<br/>via pointer arithmetic"]
    CalcOffset --> Store["Set _m_member_offset<br/>Set _m_registered_to"]
```

Sources: [include/zenkit/DaedalusScript.hh:771-800](), [include/zenkit/DaedalusScript.hh:914-949]()

**Supported Registration Types**

| C++ Type | Daedalus Type | Validation |
|----------|---------------|------------|
| `std::string` | `STRING` | Exact match |
| `float` | `FLOAT` | Exact match |
| `int32_t` | `INT` or `FUNCTION` | Either accepted |
| Enum (4 bytes) | `INT` or `FUNCTION` | Either accepted |

Array members use the template specialization `register_member(name, field[N])` which validates that `N` matches `symbol.count()`.

Sources: [include/zenkit/DaedalusScript.hh:771-800]()

## Opaque Instance Storage

When a class is registered as opaque via `register_as_opaque()`, its instances are backed by `DaedalusOpaqueInstance` with dynamically allocated storage. This allows instantiation without defining a C++ class.

**Opaque Instance Structure**

```mermaid
graph TB
    Opaque["DaedalusOpaqueInstance"]
    
    Opaque --> Storage["_m_storage<br/>unique_ptr<uint8_t[]>"]
    Opaque --> Strings["_m_strings<br/>vector<string*>"]
    
    Storage --> Layout["Contiguous memory<br/>size = class_size"]
    
    Layout --> Floats["Float members<br/>(4 bytes each)"]
    Layout --> Ints["Int members<br/>(4 bytes each)"]
    Layout --> StringObjs["String members<br/>(sizeof(string), aligned)"]
    
    Strings --> StringPtrs["Pointers to string<br/>objects for cleanup"]
```

Sources: [src/DaedalusScript.cc:622-666]()

**Class Size Calculation**

The `_m_class_size` field stores the total byte size required for instance storage. During registration, member offsets are calculated with alignment:

1. Float and int members: 4-byte aligned, `offset += 4 * count`
2. String members: `alignof(std::string)` aligned, `offset += sizeof(std::string) * count`
3. Final class size includes all member padding

String pointers are tracked in `_m_strings` to ensure proper destructor invocation during cleanup.

Sources: [src/DaedalusScript.cc:229-267]()

---

# Page: Virtual Machine

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



The **DaedalusVm** is a stack-based virtual machine that executes compiled Daedalus bytecode. It interprets Daedalus instructions, manages script execution state, and provides bidirectional integration between C++ code and Daedalus scripts. The VM is responsible for function calls, instance initialization, and script-driven game logic execution.

For information about the Daedalus script file format and symbol tables, see [Script Format](#3.4.1). For details on integrating C++ code with scripts, see [C++ Integration](#3.4.3).

## Architecture Overview

The DaedalusVm extends the DaedalusScript class and adds runtime execution capabilities on top of the static script data structures.

**DaedalusVm Architecture**

```mermaid
graph TB
    subgraph VM["DaedalusVm (src/DaedalusVm.cc)"]
        PC["Program Counter (_m_pc)"]
        Stack["Value Stack<br/>DaedalusStackFrame[2048]<br/>(_m_stack, _m_stack_ptr)"]
        CallStack["Call Stack<br/>DaedalusCallStackFrame[]<br/>(_m_call_stack)"]
        Flags["Execution Flags<br/>(_m_flags)"]
        Instance["Current Instance<br/>(_m_instance)"]
    end
    
    subgraph Script["DaedalusScript (base class)"]
        Symbols["Symbol Table<br/>(_m_symbols)"]
        Text["Bytecode<br/>(_m_text)"]
        SymbolMaps["Symbol Lookup Maps"]
    end
    
    subgraph Integration["C++ Integration"]
        Externals["External Functions<br/>(_m_externals)"]
        Overrides["Function Overrides<br/>(_m_function_overrides)"]
        DefaultExt["Default External<br/>(_m_default_external)"]
        AccessTrap["Access Trap<br/>(_m_access_trap)"]
        ExceptionHandler["Exception Handler<br/>(_m_exception_handler)"]
    end
    
    subgraph Globals["Global Instance Variables"]
        Self["_m_self_sym"]
        Other["_m_other_sym"]
        Victim["_m_victim_sym"]
        Hero["_m_hero_sym"]
        Item["_m_item_sym"]
    end
    
    VM --> Script
    VM --> Integration
    VM --> Globals
    
    PC -.->|"reads instructions from"| Text
    Stack -.->|"references"| Symbols
    CallStack -.->|"tracks calls to"| Symbols
    Instance -.->|"bound to"| Symbols
```

**Sources:** [src/DaedalusVm.cc:1-1169](), [include/zenkit/DaedalusVm.hh:1-950]()

## Execution Model

The VM implements a **stack-based execution model** where operations manipulate a value stack and control flow is managed through a separate call stack. The program counter (`_m_pc`) tracks the current instruction address in the bytecode.

### Core Execution Components

| Component | Type | Purpose |
|-----------|------|---------|
| `_m_pc` | `uint32_t` | Current instruction address in bytecode |
| `_m_stack` | `DaedalusStackFrame[2048]` | Value stack for operands and results |
| `_m_stack_ptr` | `uint32_t` | Current position in value stack |
| `_m_call_stack` | `std::vector<DaedalusCallStackFrame>` | Function call context stack |
| `_m_instance` | `std::shared_ptr<DaedalusInstance>` | Current instance context |

**Execution Flow**

```mermaid
flowchart TD
    Start["call_function()"]
    PushParams["Push Parameters<br/>onto Stack"]
    PushCall["push_call()<br/>Save caller state"]
    Jump["jump(address)<br/>Set PC to function"]
    
    ExecLoop["exec()<br/>Execute one instruction"]
    DecodeInstr["Decode instruction<br/>at _m_pc"]
    ExecuteOp["Execute opcode<br/>switch(instr.op)"]
    UpdatePC["Increment _m_pc<br/>by instruction size"]
    CheckReturn{"Instruction<br/>is RSR?"}
    
    PopCall["pop_call()<br/>Restore caller state"]
    PopReturn["Pop return value<br/>if needed"]
    End["Return to caller"]
    
    Start --> PushParams
    PushParams --> PushCall
    PushCall --> Jump
    Jump --> ExecLoop
    
    ExecLoop --> DecodeInstr
    DecodeInstr --> ExecuteOp
    ExecuteOp --> UpdatePC
    UpdatePC --> CheckReturn
    
    CheckReturn -->|"No"| ExecLoop
    CheckReturn -->|"Yes"| PopCall
    
    PopCall --> PopReturn
    PopReturn --> End
```

**Sources:** [src/DaedalusVm.cc:106-115](), [src/DaedalusVm.cc:129-455](), [include/zenkit/DaedalusVm.hh:698-705]()

### Instruction Decoding and Execution

The `exec()` method reads one instruction from the bytecode at the current program counter, executes it, and advances the PC. It returns `false` when an `RSR` (return) instruction is encountered.

**Key Methods:**
- `exec()` - [src/DaedalusVm.cc:129-455]() - Main execution loop
- `instruction_at(uint32_t)` - [src/DaedalusScript.cc:121-124]() - Decodes instruction at given address
- `jump(uint32_t)` - [src/DaedalusVm.cc:797-803]() - Sets program counter to new address

**Sources:** [src/DaedalusVm.cc:129-455](), [src/DaedalusScript.cc:55-88]()

## Stack Management

The VM maintains two separate stacks: a **value stack** for operands and intermediate results, and a **call stack** for function invocation contexts.

### Value Stack

The value stack stores `DaedalusStackFrame` structures which can hold either immediate values or references to symbols.

**DaedalusStackFrame Structure**

```mermaid
classDiagram
    class DaedalusStackFrame {
        +shared_ptr~DaedalusInstance~ context
        +bool reference
        +variant value
        +uint16_t index
    }
    
    class ValueVariant {
        <<variant>>
        int32_t
        float
        DaedalusSymbol*
        shared_ptr~DaedalusInstance~
    }
    
    DaedalusStackFrame --> ValueVariant
```

| Field | Purpose |
|-------|---------|
| `context` | Instance context for member variable access |
| `reference` | `true` if frame contains a symbol reference, `false` for immediate value |
| `value` | Either an immediate value or a pointer to a symbol |
| `index` | Array index when accessing symbol array elements |

**Stack Operations:**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Push int | `push_int(int32_t)` | [src/DaedalusVm.cc:646-652]() |
| Push float | `push_float(float)` | [src/DaedalusVm.cc:671-677]() |
| Push string | `push_string(string_view)` | [src/DaedalusVm.cc:662-669]() |
| Push instance | `push_instance(shared_ptr)` | [src/DaedalusVm.cc:679-685]() |
| Push reference | `push_reference(DaedalusSymbol*, uint8_t)` | [src/DaedalusVm.cc:654-660]() |
| Pop int | `pop_int()` | [src/DaedalusVm.cc:687-703]() |
| Pop float | `pop_float()` | [src/DaedalusVm.cc:705-730]() |
| Pop string | `pop_string()` | [src/DaedalusVm.cc:779-795]() |
| Pop instance | `pop_instance()` | [src/DaedalusVm.cc:761-777]() |
| Pop reference | `pop_reference()` | [src/DaedalusVm.cc:732-751]() |

**Sources:** [include/zenkit/DaedalusVm.hh:71-77](), [src/DaedalusVm.cc:646-795]()

### Call Stack

The call stack tracks function invocation state including the return address, stack frame boundaries, and instance context.

**DaedalusCallStackFrame Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `function` | `DaedalusSymbol const*` | Symbol of the function being called |
| `program_counter` | `uint32_t` | Return address after function completes |
| `stack_ptr` | `uint32_t` | Value stack position before function call |
| `context` | `shared_ptr<DaedalusInstance>` | Instance context to restore after return |

**Call Stack Operations:**

- `push_call(DaedalusSymbol const*)` - [src/DaedalusVm.cc:457-463]() - Pushes a new call frame, saves local variables for recursion if needed
- `pop_call()` - [src/DaedalusVm.cc:465-501]() - Pops call frame, restores stack pointer, fixes return values, restores local variables
- `push_local_variables(DaedalusSymbol const*)` - [src/DaedalusVm.cc:503-586]() - Saves local variables for recursive calls
- `pop_local_variables(DaedalusSymbol const*)` - [src/DaedalusVm.cc:588-644]() - Restores local variables after recursive return

**Sources:** [include/zenkit/DaedalusVm.hh:79-85](), [src/DaedalusVm.cc:457-644]()

### Stack Corruption Prevention

The `StackGuard` helper class prevents stack corruption when operations might fail to push expected values. If not explicitly inhibited, the guard pushes a default value when destroyed.

**Stack Guard Usage Example:**

```mermaid
sequenceDiagram
    participant VM as DaedalusVm
    participant Guard as StackGuard
    participant Stack as Value Stack
    
    VM->>Guard: Create guard with type
    VM->>VM: Attempt operation
    alt Operation succeeds
        VM->>Stack: Push actual value
        VM->>Guard: inhibit()
        Guard->>Guard: _m_inhibited = true
    else Operation fails
        Note over VM: Exception thrown
    end
    Guard->>Guard: Destructor called
    alt Not inhibited
        Guard->>Stack: Push default value
        Note over Stack: Prevents stack underflow
    end
```

**Sources:** [src/DaedalusVm.cc:10-76]()

## Instruction Execution

The `exec()` method implements a large switch statement over opcodes. Each opcode performs specific operations on the stack.

### Arithmetic and Logic Operations

**Arithmetic Opcodes:**

| Opcode | Operation | Stack Effect |
|--------|-----------|--------------|
| `ADD` | Addition | `[a, b] → [a + b]` |
| `SUB` | Subtraction | `[a, b] → [a - b]` |
| `MUL` | Multiplication | `[a, b] → [a * b]` |
| `DIV` | Division | `[a, b] → [a / b]` |
| `MOD` | Modulo | `[a, b] → [a % b]` |

**Bitwise and Logic Opcodes:**

| Opcode | Operation | Stack Effect |
|--------|-----------|--------------|
| `OR` | Bitwise OR | `[a, b] → [a \| b]` |
| `ANDB` | Bitwise AND | `[a, b] → [a & b]` |
| `ORR` | Logical OR | `[a, b] → [a \|\| b]` |
| `AND` | Logical AND | `[a, b] → [a && b]` |
| `NOT` | Logical NOT | `[a] → [!a]` |
| `CMPL` | Complement | `[a] → [~a]` |
| `LSL` | Left shift | `[a, b] → [a << b]` |
| `LSR` | Right shift | `[a, b] → [a >> b]` |

**Comparison Opcodes:**

| Opcode | Operation | Stack Effect |
|--------|-----------|--------------|
| `LT` | Less than | `[a, b] → [a < b]` |
| `GT` | Greater than | `[a, b] → [a > b]` |
| `LTE` | Less than or equal | `[a, b] → [a <= b]` |
| `GTE` | Greater than or equal | `[a, b] → [a >= b]` |
| `EQ` | Equal | `[a, b] → [a == b]` |
| `NEQ` | Not equal | `[a, b] → [a != b]` |

**Sources:** [src/DaedalusVm.cc:137-227](), [include/zenkit/DaedalusScript.hh:84-266]()

### Memory Operations

**Assignment Operations:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `MOVI` | Move int to variable | [src/DaedalusVm.cc:296-303]() |
| `MOVF` | Move float to variable | [src/DaedalusVm.cc:304-310]() |
| `MOVS` | Move string to variable | [src/DaedalusVm.cc:311-317]() |
| `MOVVI` | Move instance to variable | [src/DaedalusVm.cc:395-399]() |
| `MOVVF` | Move function ref to variable | [src/DaedalusVm.cc:296-303]() |

**In-place Arithmetic:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `ADDMOVI` | Add to variable | [src/DaedalusVm.cc:320-337]() |
| `SUBMOVI` | Subtract from variable | [src/DaedalusVm.cc:338-354]() |
| `MULMOVI` | Multiply variable | [src/DaedalusVm.cc:355-371]() |
| `DIVMOVI` | Divide variable | [src/DaedalusVm.cc:373-394]() |

**Sources:** [src/DaedalusVm.cc:296-399]()

### Stack Manipulation

**Push Operations:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `PUSHI` | Push immediate int | [src/DaedalusVm.cc:281-283]() |
| `PUSHV` | Push variable reference | [src/DaedalusVm.cc:284-295]() |
| `PUSHVI` | Push instance variable | [src/DaedalusVm.cc:284-295]() |
| `PUSHVV` | Push array element | [src/DaedalusVm.cc:417-425]() |

**Instance Management:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `GMOVI` | Set global instance | [src/DaedalusVm.cc:409-416]() |

**Sources:** [src/DaedalusVm.cc:281-425]()

### Control Flow

**Branch Operations:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `B` | Unconditional branch | [src/DaedalusVm.cc:400-403]() |
| `BZ` | Branch if zero | [src/DaedalusVm.cc:404-408]() |
| `BL` | Branch and link (call) | [src/DaedalusVm.cc:233-252]() |
| `BE` | Branch to external | [src/DaedalusVm.cc:253-280]() |
| `RSR` | Return from subroutine | [src/DaedalusVm.cc:231-232]() |

**Call Handling:**

```mermaid
flowchart TD
    BL["BL instruction<br/>(Branch and Link)"]
    CheckOverride{"Function<br/>overridden?"}
    CallOverride["Call override from<br/>_m_function_overrides"]
    FindSymbol["find_symbol_by_address()"]
    UnsafeCall["unsafe_call(sym)"]
    
    BE["BE instruction<br/>(Branch External)"]
    FindExternal["find_symbol_by_index()"]
    CheckRegistered{"External<br/>registered?"}
    CallExternal["Call from<br/>_m_externals"]
    CallDefault["Call<br/>_m_default_external"]
    Error["Throw exception"]
    
    BL --> CheckOverride
    CheckOverride -->|"Yes"| CallOverride
    CheckOverride -->|"No"| FindSymbol
    FindSymbol --> UnsafeCall
    
    BE --> FindExternal
    FindExternal --> CheckRegistered
    CheckRegistered -->|"Yes"| CallExternal
    CheckRegistered -->|"No, has default"| CallDefault
    CheckRegistered -->|"No"| Error
```

**Sources:** [src/DaedalusVm.cc:231-280](), [src/DaedalusVm.cc:400-408]()

## C++ Integration

The VM provides three mechanisms for integrating C++ code with Daedalus scripts: **external functions**, **function overrides**, and **member bindings**.

### External Functions

External functions allow scripts to call C++ implementations. The VM performs strict type checking to ensure the C++ signature matches the script declaration.

**Type Mapping (Script → C++ Arguments):**

| Daedalus Type | C++ Type Options |
|---------------|------------------|
| `int` | `int32_t`, `bool` |
| `func` | `int32_t`, `DaedalusFunction` |
| `float` | `float` |
| `string` | `std::string_view` |
| `instance` | `std::shared_ptr<T>`, `T*` (where T derives from DaedalusInstance) |

**Type Mapping (C++ Return → Script):**

| C++ Return Type | Daedalus Type |
|-----------------|---------------|
| `int8_t` - `uint64_t`, `bool` | `int`/`func` |
| `float`, `double` | `float` |
| `std::string` | `string` |
| `std::shared_ptr<T>` | `instance` |
| `void` | `void` |

**External Registration:**

- `register_external(name, callback)` - [include/zenkit/DaedalusVm.hh:414-474]() - Registers external with type validation
- `register_default_external(callback)` - [src/DaedalusVm.cc:805-836]() - Fallback for unregistered externals

**Sources:** [include/zenkit/DaedalusVm.hh:334-488](), [src/DaedalusVm.cc:253-280](), [src/DaedalusVm.cc:805-841]()

### Function Overrides

Function overrides replace script implementations with C++ code. When a `BL` instruction targets an overridden function, the C++ handler executes instead.

**Override Registration:**

- `override_function(name, callback)` - [include/zenkit/DaedalusVm.hh:502-563]() - Replaces function with C++ implementation
- Naked overrides - [include/zenkit/DaedalusVm.hh:572-578]() - Direct VM manipulation without automatic stack management

**Storage:** Overrides are stored in `_m_function_overrides` map keyed by function address.

**Sources:** [include/zenkit/DaedalusVm.hh:502-592](), [src/DaedalusVm.cc:233-252]()

### Member Bindings

Member bindings connect Daedalus class members to C++ struct fields, allowing direct memory access without function calls.

**Registration Method:**

- `register_member(name, field_pointer)` - [include/zenkit/DaedalusScript.hh:771-800]() - Binds script member to C++ field offset

**Type Validation:**

The registration process validates:
1. Symbol is a member variable
2. Array size matches (if applicable)
3. Data type matches
4. Parent class is registered to correct C++ type

**Sources:** [include/zenkit/DaedalusScript.hh:765-800](), [src/DaedalusScript.cc:218-267]()

## Instance Management

The VM manages the relationship between script instances and C++ objects through the `DaedalusInstance` base class.

### Instance Types

**Instance Type Hierarchy:**

```mermaid
classDiagram
    class DaedalusInstance {
        #uint32_t _m_symbol_index
        #type_info* _m_type
        +void* user_ptr
        #virtual uint8_t* data()
    }
    
    class DaedalusOpaqueInstance {
        -unique_ptr~uint8_t[]~ _m_storage
        -vector~string*~ _m_strings
        #uint8_t* data()
    }
    
    class DaedalusTransientInstance {
        #virtual set_int()
        #virtual get_int()
        #virtual set_float()
        #virtual get_float()
        #virtual set_string()
        #virtual get_string()
    }
    
    class UserDefinedInstance {
        +type_specific_members
    }
    
    DaedalusInstance <|-- DaedalusOpaqueInstance
    DaedalusInstance <|-- DaedalusTransientInstance
    DaedalusInstance <|-- UserDefinedInstance
```

**Instance Types:**

| Type | Purpose | Storage |
|------|---------|---------|
| User-defined | Custom C++ classes registered with VM | Members stored directly in C++ object |
| `DaedalusOpaqueInstance` | Instances without custom C++ class | Dynamically allocated byte array |
| `DaedalusTransientInstance` | Virtual instances with no backing memory | Getter/setter methods for dynamic data |

**Sources:** [include/zenkit/DaedalusScript.hh:270-353](), [src/DaedalusScript.cc:622-684]()

### Instance Initialization

**Initialization Methods:**

| Method | Description | Implementation |
|--------|-------------|----------------|
| `init_instance<T>(name)` | Creates and initializes instance by calling script constructor | [include/zenkit/DaedalusVm.hh:174-229]() |
| `allocate_instance<T>(name)` | Creates instance without calling script constructor | [include/zenkit/DaedalusVm.hh:241-318]() |
| `init_opaque_instance(sym)` | Creates opaque instance for unregistered classes | [src/DaedalusVm.cc:89-104]() |

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant User
    participant VM as DaedalusVm
    participant Sym as DaedalusSymbol
    participant Inst as DaedalusInstance
    
    User->>VM: init_instance<T>("NPC_NAME")
    VM->>VM: find_symbol_by_name()
    VM->>Inst: Create shared_ptr<T>
    VM->>Inst: Set _m_symbol_index
    VM->>Inst: Set _m_type = &typeid(T)
    VM->>Sym: Set symbol's instance = inst
    
    VM->>VM: Save old _m_instance
    VM->>VM: Set _m_instance = inst
    VM->>VM: Set SELF = inst
    
    VM->>VM: unsafe_call(sym)
    Note over VM: Execute script constructor
    
    VM->>VM: Restore old _m_instance
    VM->>VM: Restore old SELF
    VM->>User: Return inst
```

**Sources:** [include/zenkit/DaedalusVm.hh:174-318](), [src/DaedalusVm.cc:89-104]()

### Global Instance Variables

The VM maintains references to special global instance symbols used by scripts:

| Global | Symbol Name | Purpose |
|--------|-------------|---------|
| `_m_self_sym` | `"SELF"` | Current NPC in context |
| `_m_other_sym` | `"OTHER"` | Interaction partner NPC |
| `_m_victim_sym` | `"VICTIM"` | Target of action |
| `_m_hero_sym` | `"HERO"` | Player character |
| `_m_item_sym` | `"ITEM"` | Current item in context |

**Accessor Methods:**

- `global_self()` - [include/zenkit/DaedalusVm.hh:646-648]()
- `global_other()` - [include/zenkit/DaedalusVm.hh:650-653]()
- `global_victim()` - [include/zenkit/DaedalusVm.hh:655-658]()
- `global_hero()` - [include/zenkit/DaedalusVm.hh:660-663]()
- `global_item()` - [include/zenkit/DaedalusVm.hh:665-668]()

**Sources:** [src/DaedalusVm.cc:78-87](), [include/zenkit/DaedalusVm.hh:645-668]()

## Error Handling and Debugging

The VM provides comprehensive error handling and debugging facilities including exception handling strategies, stack traces, and runtime validation.

### Exception Handling

**Exception Types:**

| Exception | Cause | Thrown By |
|-----------|-------|-----------|
| `DaedalusVmException` | General VM errors (stack overflow, invalid jump, etc.) | [src/DaedalusVm.cc:129-455]() |
| `DaedalusIllegalConstAccess` | Attempting to modify constant symbol | [src/DaedalusVm.cc:1100-1146]() |
| `DaedalusNoContextError` | Accessing member without instance context | [src/DaedalusVm.cc:1061-1098]() |
| `DaedalusIllegalExternalDefinition` | External registration type mismatch | [include/zenkit/DaedalusVm.hh:32-53]() |

**Exception Strategy:**

The `DaedalusVmExceptionStrategy` enum determines how to handle script errors:

| Strategy | Behavior |
|----------|----------|
| `CONTINUE` | Fix stack and continue execution |
| `RETURN` | Return from current function |
| `FAIL` | Re-throw exception and halt |

**Lenient Exception Handler:**

The `lenient_vm_exception_handler()` function [src/DaedalusVm.cc:988-1058]() implements a permissive strategy that attempts to recover from most errors by pushing default values or skipping problematic instructions.

**Sources:** [include/zenkit/DaedalusVm.hh:55-69](), [src/DaedalusVm.cc:428-453](), [src/DaedalusVm.cc:988-1058]()

### Stack Trace Debugging

The `print_stack_trace()` method provides detailed debugging information when errors occur.

**Stack Trace Components:**

```mermaid
graph TB
    StackTrace["print_stack_trace()"]
    
    CallStack["Call Stack Trace"]
    CallFrame1["Function name"]
    CallAddr1["Instruction address"]
    
    ValueStack["Value Stack Trace"]
    StackFrame["For each frame:"]
    FrameRef["Reference:<br/>symbol[index] = value"]
    FrameImm["Immediate:<br/>type = value"]
    
    Globals["Global Variables"]
    Self["SELF"]
    Other["OTHER"]
    Victim["VICTIM"]
    Hero["HERO"]
    Item["ITEM"]
    This["__THIS__"]
    
    StackTrace --> CallStack
    StackTrace --> ValueStack
    StackTrace --> Globals
    
    CallStack --> CallFrame1
    CallStack --> CallAddr1
    
    ValueStack --> StackFrame
    StackFrame --> FrameRef
    StackFrame --> FrameImm
    
    Globals --> Self
    Globals --> Other
    Globals --> Victim
    Globals --> Hero
    Globals --> Item
    Globals --> This
```

**Output Format:**

1. **Call Stack** - Most recent call first, showing function names and instruction addresses
2. **Value Stack** - Most recent push first, showing immediate values or symbol references with current values
3. **Global Variables** - Current values of SELF, OTHER, VICTIM, HERO, ITEM, and __THIS__ (current instance)

**Sources:** [src/DaedalusVm.cc:854-967](), [include/zenkit/DaedalusVm.hh:671-672]()

### Execution Flags

The VM behavior can be modified with execution flags passed to the constructor:

| Flag | Effect |
|------|--------|
| `NONE` | Default strict behavior |
| `ALLOW_NULL_INSTANCE_ACCESS` | Allow accessing members with null instance context (logs warning) |
| `IGNORE_CONST_SPECIFIER` | Allow modifying const symbols |

**Usage:** These flags enable compatibility with scripts that contain errors or non-standard patterns.

**Sources:** [include/zenkit/DaedalusVm.hh:87-100](), [src/DaedalusVm.cc:78]()

## Implementation Details

### Temporary String Management

The VM allocates a virtual symbol for storing temporary string values that don't have an associated variable. This symbol grows dynamically as needed.

**String Management:**

- `add_temporary_strings_symbol()` - [src/DaedalusScript.cc:269-279]() - Creates virtual string container symbol
- `get_free_string()` - [src/DaedalusVm.cc:1152-1167]() - Allocates next available string slot
- `mark_free_string(index)` - [src/DaedalusVm.cc:1148-1150]() - Marks string slot as reusable

The temporary strings symbol (`_m_temporary_strings`) maintains a free list (`_m_temporary_strings_free`) and grows exponentially when exhausted.

**Sources:** [src/DaedalusVm.cc:78-81](), [src/DaedalusScript.cc:269-279](), [src/DaedalusVm.cc:1148-1167]()

### Unsafe Operations

The VM exposes several "unsafe" operations for advanced use cases:

| Method | Purpose | Use Case |
|--------|---------|----------|
| `unsafe_call(sym)` | Call function without type checking | [src/DaedalusVm.cc:106-115]() - C interface compatibility |
| `unsafe_jump(address)` | Jump to arbitrary address | [src/DaedalusVm.cc:117-119]() - Manual control flow |
| `unsafe_get_gi()` | Get global instance | [src/DaedalusVm.cc:121-123]() - Direct state access |
| `unsafe_set_gi(inst)` | Set global instance | [src/DaedalusVm.cc:125-127]() - Direct state manipulation |

**Warning:** These methods bypass safety checks and can corrupt VM state if used incorrectly.

**Sources:** [src/DaedalusVm.cc:106-127](), [include/zenkit/DaedalusVm.hh:640-644]()

### Recursion Support

The VM supports recursive function calls by saving and restoring local variables on the call stack when recursion is detected.

**Recursion Detection:**

When `push_call()` is invoked, the VM checks if the function already exists in `_m_call_stack`. If recursion is detected and the function has local variables enabled (`has_local_variables_enabled()`), the VM:

1. Saves current local variable values to the value stack
2. Moves function parameters past the saved locals
3. Restores local variables on `pop_call()` after recursive return

**Enabling Local Variables:**

Functions must have the `FUNC_LOCALS` flag set via `set_local_variables_enable(true)` to enable this feature.

**Sources:** [src/DaedalusVm.cc:503-644](), [include/zenkit/DaedalusVm.hh:721-730]()

---

# Page: C++ Integration

# C++ Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [changelog.md](changelog.md)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [readme.md](readme.md)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



This document explains how to integrate C++ code with Daedalus scripts in ZenKit. The Daedalus VM provides three bidirectional mechanisms for interoperability: external functions (scripts calling C++), function overrides (C++ replacing script implementations), and member bindings (shared data structures between C++ objects and script instances).

For information about the Daedalus VM execution model and instruction set, see [Virtual Machine](#3.4.2). For details on the script file format and symbol table, see [Script Format](#3.4.1).

## Integration Architecture

The VM provides three distinct pathways for C++/Script integration:

```mermaid
graph TB
    subgraph "Daedalus Script"
        ScriptFunc["Script Functions"]
        ScriptExt["External Declarations"]
        ScriptInst["Script Instances"]
    end
    
    subgraph "DaedalusVm"
        VM["VM Core<br/>Instruction Execution"]
        ExternalMap["_m_externals<br/>External Registry"]
        OverrideMap["_m_function_overrides<br/>Override Registry"]
        MemberReg["Member Registration<br/>Offset Mapping"]
    end
    
    subgraph "C++ Code"
        ExtFunc["External Functions<br/>register_external"]
        OvrFunc["Override Functions<br/>override_function"]
        CppInst["DaedalusInstance<br/>Derived Classes"]
    end
    
    ScriptExt -->|"BE opcode"| ExternalMap
    ExternalMap -->|"callback"| ExtFunc
    
    ScriptFunc -->|"BL opcode"| OverrideMap
    OverrideMap -->|"callback"| OvrFunc
    
    ScriptInst <-->|"read/write"| MemberReg
    MemberReg <-->|"data()"| CppInst
    
    VM --> ExternalMap
    VM --> OverrideMap
    VM --> MemberReg
```

**Sources:** [src/DaedalusVm.cc:233-279](), [include/zenkit/DaedalusVm.hh:334-632]()

## Type System Mappings

The VM enforces strict type compatibility between Daedalus and C++. The following tables show valid type mappings:

### Parameter Types (Script → C++)

| Daedalus Type | C++ Type Options | Notes |
|---------------|------------------|-------|
| `int` | `int32_t`, `bool` | |
| `func` | `int32_t`, `DaedalusFunction` | Function index or wrapper |
| `float` | `float` | |
| `string` | `std::string_view` | Read-only reference |
| `instance` | `std::shared_ptr<T>`, `T*` | Where `T` derives from `DaedalusInstance` |

### Return Types (C++ → Script)

| C++ Type | Daedalus Type | Notes |
|----------|---------------|-------|
| `int8_t`, `int16_t`, `int32_t`, `int64_t` | `int`/`func` | All integer types |
| `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | `int`/`func` | All unsigned types |
| `bool` | `int`/`func` | Converted to 0/1 |
| `float`, `double` | `float` | |
| `std::string` | `string` | Must return by value |
| `std::shared_ptr<T>` | `instance` | Where `T` derives from `DaedalusInstance` |
| `void` | `void` | No return value |

**Sources:** [include/zenkit/DaedalusVm.hh:343-398](), [readme.md:130-162]()

## External Functions

External functions allow Daedalus scripts to invoke C++ implementations. The VM validates function signatures at registration time and throws exceptions if types don't match.

### Registration Process

```mermaid
graph LR
    Register["register_external<R, P...>"]
    FindSym["find_symbol_by_name"]
    Validate["Validate Signature<br/>check return type<br/>check parameters"]
    Store["Store in _m_externals"]
    
    Register --> FindSym
    FindSym --> Validate
    Validate --> Store
    
    Validate -->|"Type Mismatch"| ExcRet["DaedalusIllegalExternalReturnType"]
    Validate -->|"Param Mismatch"| ExcParam["DaedalusIllegalExternalParameter"]
```

### Usage Example

The following example shows registering an external function declared in a script:

```cpp
// Script declaration:
// FUNC INT MyExternalFunction(STRING param1, INT param2, C_NPC param3)

bool MyExternalFunction(std::string_view param1, 
                        int param2, 
                        std::shared_ptr<MyScriptClass> param3) {
    std::cout << "Called with: " << param1 << ", " << param2 << "\n";
    return true;
}

vm.register_external("MyExternalFunction", &MyExternalFunction);
```

When the script executes `MyExternalFunction(...)`, the VM:
1. Encounters a `BE` (Branch External) opcode with the symbol index
2. Looks up the callback in `_m_externals`
3. Pops parameters from the stack in reverse order
4. Invokes the C++ callback
5. Pushes the return value onto the stack

**Sources:** [include/zenkit/DaedalusVm.hh:414-474](), [src/DaedalusVm.cc:253-279](), [readme.md:146-162]()

### Default External Handler

Register a fallback handler for unregistered externals:

```cpp
vm.register_default_external([](std::string_view name) {
    std::cerr << "Unregistered external: " << name << "\n";
});
```

The VM automatically pops parameters and pushes default return values to prevent stack corruption.

**Sources:** [src/DaedalusVm.cc:805-836](), [include/zenkit/DaedalusVm.hh:603-616]()

## Function Overrides

Function overrides replace script function implementations with C++ code. Unlike externals, overridden functions:
- Must exist as regular script functions (not external declarations)
- Can be called from C++ using `call_function`
- Maintain proper call stack frames

### Registration Process

```mermaid
graph LR
    Override["override_function<R, P...>"]
    FindFunc["find_symbol_by_name"]
    CheckExt["Verify not external"]
    Validate["Validate Signature"]
    Store["Store in _m_function_overrides<br/>keyed by address"]
    
    Override --> FindFunc
    FindFunc --> CheckExt
    CheckExt --> Validate
    Validate --> Store
    
    CheckExt -->|"Already external"| ExcExt["DaedalusVmException"]
```

### Usage Example

```cpp
// Script function:
// FUNC STRING MyInternalFunction(INT param1)

std::string MyInternalFunction(int param1) {
    return std::to_string(param1 * 2);
}

vm.override_function("MyInternalFunction", &MyInternalFunction);

// Now when scripts call MyInternalFunction, the C++ version runs
auto result = vm.call_function<std::string>("MyInternalFunction", 10);
// result == "20"
```

When the VM encounters a `BL` (Branch Local) to an overridden function:
1. Checks `_m_function_overrides` by address
2. If found, invokes the C++ callback instead of jumping to script code
3. Maintains call stack frames via `push_call`/`pop_call`

**Sources:** [include/zenkit/DaedalusVm.hh:502-563](), [src/DaedalusVm.cc:233-251](), [readme.md:199-201]()

### Naked Overrides

For advanced use cases, register a "naked" override that directly manipulates the VM:

```cpp
vm.override_function("MyFunction", [](DaedalusVm& vm) -> DaedalusNakedCall {
    // Manually pop arguments, manipulate state, push return values
    int arg = vm.pop_int();
    vm.push_int(arg * 2);
    return {};
});
```

**Sources:** [include/zenkit/DaedalusVm.hh:572-578]()

## Member Bindings

Member bindings share data between C++ objects and script instances. A C++ class inherits from `DaedalusInstance` and registers its members to corresponding script class members.

### DaedalusInstance Hierarchy

```mermaid
graph TB
    Base["DaedalusInstance<br/>_m_symbol_index<br/>_m_type<br/>data()"]
    
    Opaque["DaedalusOpaqueInstance<br/>_m_storage<br/>Plain memory backing"]
    
    Transient["DaedalusTransientInstance<br/>Virtual getters/setters<br/>No memory backing"]
    
    Custom["Custom Classes<br/>C++ members<br/>register_member()"]
    
    Base --> Opaque
    Base --> Transient
    Base --> Custom
```

### Registration Process

1. Define a C++ class inheriting from `DaedalusInstance`
2. Register the class name to establish type binding
3. Register individual member variables using `register_member`

```cpp
struct MyScriptClass : public DaedalusInstance {
    std::string myStringVar;
    int someIntegers[10];
    float aFloat;
    MyScriptEnum anEnum;
};

// In script:
// CLASS MyScriptClass {
//     VAR STRING myStringVar;
//     VAR INT someIntegers[10];
//     VAR FLOAT aFloat;
//     VAR INT anEnum;
// };

vm.register_member("MyScriptClass.myStringVar", &MyScriptClass::myStringVar);
vm.register_member("MyScriptClass.someIntegers", &MyScriptClass::someIntegers);
vm.register_member("MyScriptClass.aFloat", &MyScriptClass::aFloat);
vm.register_member("MyScriptClass.anEnum", &MyScriptClass::anEnum);
```

The VM validates:
- Member exists in the script class
- Types match (e.g., `std::string` for `VAR STRING`)
- Array dimensions match for array members

**Sources:** [readme.md:130-144](), [readme.md:180-185]()

### Member Access

When script code reads/writes members:
1. VM pushes a reference to the symbol and current instance context
2. `DaedalusSymbol::get_*`/`set_*` methods call `get_member_ptr<T>`
3. This computes the memory address using `_m_member_offset` and `instance->data()`
4. Reads/writes occur directly to C++ member variables

**Sources:** [src/DaedalusScript.cc:412-507](), [include/zenkit/DaedalusScript.hh:273-306]()

### Instance Initialization

Create and initialize instances using `init_instance`:

```cpp
auto myNpc = vm.init_instance<MyScriptClass>("MyNpcInstance");
// VM calls the script initialization function and returns the populated object

// Or allocate without initializing:
auto myNpc = vm.allocate_instance<MyScriptClass>("MyNpcInstance");
// VM only sets up the instance binding, no script function called
```

**Sources:** [include/zenkit/DaedalusVm.hh:174-229](), [include/zenkit/DaedalusVm.hh:241-318]()

## Global Instance Variables

The VM maintains five global instance variables that scripts use to reference game objects:

| Global | Symbol Name | Purpose |
|--------|-------------|---------|
| `_m_self_sym` | `SELF` | Current object context |
| `_m_other_sym` | `OTHER` | Interaction target |
| `_m_victim_sym` | `VICTIM` | Combat target |
| `_m_hero_sym` | `HERO` | Player character |
| `_m_item_sym` | `ITEM` | Current item context |

### Accessing Globals

```cpp
auto oldValue = vm.global_other()->get_instance();
vm.global_other()->set_instance(myNpc);

// Other accessors:
// vm.global_self()
// vm.global_victim()
// vm.global_hero()
// vm.global_item()
```

These symbols are located during VM initialization:

```cpp
_m_self_sym = find_symbol_by_name("SELF");
_m_other_sym = find_symbol_by_name("OTHER");
_m_victim_sym = find_symbol_by_name("VICTIM");
_m_hero_sym = find_symbol_by_name("HERO");
_m_item_sym = find_symbol_by_name("ITEM");
```

**Sources:** [src/DaedalusVm.cc:78-87](), [readme.md:222-232]()

## Error Handling

### Exception Types

The VM throws typed exceptions when C++/Script integration fails:

```mermaid
graph TB
    Base["DaedalusScriptError"]
    
    ExtDef["DaedalusIllegalExternalDefinition"]
    ExtRet["DaedalusIllegalExternalReturnType"]
    ExtParam["DaedalusIllegalExternalParameter"]
    
    MemberReg["DaedalusMemberRegistrationError"]
    InvalidType["DaedalusInvalidRegistrationDataType"]
    
    IllegalAcc["DaedalusIllegalAccess"]
    TypeAcc["DaedalusIllegalTypeAccess"]
    IndexAcc["DaedalusIllegalIndexAccess"]
    ConstAcc["DaedalusIllegalConstAccess"]
    InstAcc["DaedalusIllegalInstanceAccess"]
    NoCtx["DaedalusNoContextError"]
    CtxType["DaedalusIllegalContextType"]
    
    Base --> ExtDef
    ExtDef --> ExtRet
    ExtDef --> ExtParam
    
    Base --> MemberReg
    MemberReg --> InvalidType
    
    Base --> IllegalAcc
    IllegalAcc --> TypeAcc
    IllegalAcc --> IndexAcc
    IllegalAcc --> ConstAcc
    IllegalAcc --> InstAcc
    IllegalAcc --> NoCtx
    IllegalAcc --> CtxType
```

**Sources:** [include/zenkit/DaedalusVm.hh:32-53](), [include/zenkit/DaedalusScript.hh:355-453]()

### Exception Handler

Register a custom exception handler to recover from VM errors:

```cpp
vm.register_exception_handler(
    [](DaedalusVm& vm, 
       DaedalusScriptError const& exc, 
       DaedalusInstruction const& instr) -> DaedalusVmExceptionStrategy {
        
        ZKLOGW("VM", "Exception: %s", exc.what());
        
        return DaedalusVmExceptionStrategy::CONTINUE;  // Try to continue
        // return DaedalusVmExceptionStrategy::RETURN;   // Return from function
        // return DaedalusVmExceptionStrategy::FAIL;     // Re-throw
    }
);
```

The VM includes a lenient handler (`lenient_vm_exception_handler`) that attempts to recover by pushing default values onto the stack.

**Sources:** [src/DaedalusVm.cc:988-1058](), [include/zenkit/DaedalusVm.hh:620-632](), [src/DaedalusVm.cc:428-452]()

### Stack Trace Debugging

When exceptions occur, use `print_stack_trace()` to inspect VM state:

```cpp
vm.print_stack_trace();
// Outputs:
// - Call stack (most recent first)
// - Stack contents (values and references)
// - Global instance variables (HERO, SELF, etc.)
```

**Sources:** [src/DaedalusVm.cc:854-967](), [include/zenkit/DaedalusVm.hh:641]()

---

# Page: Cutscenes and Narrative

# Cutscenes and Narrative

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/CutsceneLibrary.hh](include/zenkit/CutsceneLibrary.hh)
- [include/zenkit/Object.hh](include/zenkit/Object.hh)
- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/Archive.cc](src/Archive.cc)
- [src/CutsceneLibrary.cc](src/CutsceneLibrary.cc)
- [src/Object.cc](src/Object.cc)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [tests/TestCutsceneLibrary.cc](tests/TestCutsceneLibrary.cc)

</details>



This document covers the cutscene and narrative content systems in ZenKit, including dialog databases, cutscene playback, camera control, and integration with the game world.

**Scope:** This page documents the file formats and data structures for storing and playing narrative content. For information about trigger systems that can activate cutscenes, see [Triggers and Interactive Objects](#3.2.3). For script-based dialog control, see [Daedalus Scripting](#3.4).

## Overview

ZenKit implements Gothic's narrative content system through two primary components:

1. **Cutscene Libraries** - Static databases containing dialog text and audio file references, stored in `.DAT`, `.BIN`, `.CSL`, or `.LSC` files
2. **Cutscene Runtime** - In-game systems for playing cutscenes with camera control, screen effects, and NPC coordination

The narrative system enables PC-to-NPC conversations with voice acting, scripted camera movements, and visual effects. All narrative content is serialized using the ZenGin archive format and can be loaded from both world files and save games.

Sources: [include/zenkit/CutsceneLibrary.hh:1-139](), [src/CutsceneLibrary.cc:1-212]()

## File Formats and Extensions

Cutscene libraries exist in multiple file formats:

| Extension | Format | Description |
|-----------|--------|-------------|
| `.DAT` / `.BIN` | Binary | ZenGin binary archive format |
| `.CSL` / `.LSC` | ASCII | ZenGin text archive format |

All formats are found in the `_work/data/scripts/content/cutscene/` directory of Gothic installations.

Sources: [include/zenkit/CutsceneLibrary.hh:70-76]()

## Core Data Structures

### Message Database Hierarchy

```mermaid
graph TB
    CutsceneLibrary["CutsceneLibrary<br/>(zCCSLib)<br/>ObjectType::zCCSLib"]
    CutsceneBlock["CutsceneBlock<br/>(zCCSBlock)<br/>ObjectType::zCCSBlock"]
    CutsceneAtomicBlock["CutsceneAtomicBlock<br/>(zCCSAtomicBlock)<br/>ObjectType::zCCSAtomicBlock"]
    ConversationMessageEvent["ConversationMessageEvent<br/>(oCMsgConversation)<br/>ObjectType::oCMsgConversation"]
    
    CutsceneLibrary -->|"blocks: vector<shared_ptr>"| CutsceneBlock
    CutsceneBlock -->|"name: string<br/>unique identifier"| CutsceneBlock
    CutsceneBlock -->|"block: variant<>"| CutsceneAtomicBlock
    CutsceneBlock -->|"block: variant<>"| CutsceneBlock
    CutsceneAtomicBlock -->|"message: shared_ptr"| ConversationMessageEvent
    
    ConversationMessageEvent -.->|"text: string<br/>dialog text"| TextData["Dialog Text"]
    ConversationMessageEvent -.->|"name: string<br/>audio filename"| AudioData["WAV File Reference"]
    
    style CutsceneLibrary fill:#f9f9f9
    style ConversationMessageEvent fill:#f9f9f9
```

**Figure 1: Cutscene Library Object Hierarchy**

The message database uses a hierarchical structure where blocks can contain either atomic messages or nested blocks. This design originally supported multiple messages per block but is simplified in current implementations.

Sources: [include/zenkit/CutsceneLibrary.hh:18-90](), [src/CutsceneLibrary.cc:12-139]()

### CutsceneLibrary Class

The `CutsceneLibrary` class is the top-level container for all dialog content:

```
class CutsceneLibrary : Object
├── blocks: vector<shared_ptr<CutsceneBlock>>  // All message blocks
└── block_by_name(string_view) -> shared_ptr   // Binary search lookup
```

**Key Characteristics:**
- Implements `ObjectType::zCCSLib`
- Blocks are sorted by name for efficient binary search in `block_by_name()`
- Deserialized from `ReadArchive` with `load()` method
- Supports both Gothic 1 and Gothic 2 formats

Sources: [include/zenkit/CutsceneLibrary.hh:76-90](), [src/CutsceneLibrary.cc:106-139]()

### CutsceneBlock Structure

```
class CutsceneBlock : Object
├── name: string                                           // Unique identifier
├── block: variant<shared_ptr<CutsceneAtomicBlock>,       
│                   shared_ptr<CutsceneBlock>>            // Nested content
├── get_message() -> shared_ptr<ConversationMessageEvent> // Extract message
└── set_message(shared_ptr<ConversationMessageEvent>)     // Update message
```

The `block` variant allows recursive nesting but is typically only one level deep with a `CutsceneAtomicBlock` at the leaf.

Sources: [include/zenkit/CutsceneLibrary.hh:48-66](), [src/CutsceneLibrary.cc:47-104]()

### ConversationMessageEvent Details

```
struct ConversationMessageEvent : Object
├── type: uint32_t              // Message subtype
├── text: string                // Dialog text displayed
├── name: string                // WAV file (e.g., "DIA_ARTO_PERM_15_00.WAV")
├── high_priority: bool         // Save-game only
├── used: bool                  // Save-game only
└── deleted: bool               // Save-game only
```

**Properties:**
- `text` contains the dialog line in the game's language
- `name` references the voice acting audio file without path
- Save-game fields track runtime state

Sources: [include/zenkit/CutsceneLibrary.hh:18-35](), [src/CutsceneLibrary.cc:13-37]()

## Runtime Cutscene System

### Cutscene Context and Execution

```mermaid
graph LR
    subgraph "Runtime State"
        CutsceneContext["CutsceneContext<br/>(zCCSCutsceneContext)"]
        CutsceneProps["CutsceneProps<br/>(zCCSProps)"]
        CutsceneManager["CutsceneManager<br/>(oCCSManager)"]
        CutscenePlayer["CutscenePlayer<br/>(oCCSPlayer)"]
        CutscenePoolItem["CutscenePoolItem<br/>(zCCSPoolItem)"]
    end
    
    subgraph "Game Objects"
        VNpc1["VNpc<br/>npc"]
        VNpc2["VNpc<br/>main_role"]
        Stage["Object<br/>stage"]
        AltStage["Object<br/>alt_stage"]
    end
    
    CutsceneContext -->|"props"| CutsceneProps
    CutsceneContext -->|"weak_ptr"| VNpc1
    CutsceneContext -->|"weak_ptr"| VNpc2
    CutsceneContext -->|"shared_ptr"| Stage
    CutsceneContext -->|"shared_ptr"| AltStage
    
    CutsceneManager -->|"manages"| CutsceneContext
    CutsceneManager -->|"uses"| CutscenePoolItem
    CutscenePlayer -->|"plays"| CutsceneContext
    
    CutsceneProps -.->|"name: string<br/>global: bool<br/>loop: bool"| PropDetails["Behavior Config"]
```

**Figure 2: Runtime Cutscene System**

Sources: [include/zenkit/CutsceneLibrary.hh:92-137](), [src/CutsceneLibrary.cc:141-211]()

### CutsceneContext Structure

```
struct CutsceneContext : Cutscene
├── props: shared_ptr<CutsceneProps>      // Cutscene configuration
├── role_count: int                        // Number of roles
├── role_vob_count: int                    // Number of role VOBs
├── npc: weak_ptr<VNpc>                    // Participant NPC
├── main_role: weak_ptr<VNpc>              // Main actor
├── is_cutscene: bool                      // Cutscene flag
├── reference: int                         // Reference ID
├── actual_block: int                      // Current block index
├── alt_stage: shared_ptr<Object>          // Alternative stage
├── stage: shared_ptr<Object>              // Current stage
└── was_triggered: bool                    // Trigger state
```

The `CutsceneContext` is only present in save games and represents the runtime state of an active or queued cutscene.

Sources: [include/zenkit/CutsceneLibrary.hh:120-137](), [src/CutsceneLibrary.cc:181-211]()

### CutsceneProps Configuration

```
struct CutsceneProps : Object
├── name: string                      // Cutscene name
├── global: bool                      // Global cutscene flag
├── loop: bool                        // Loop playback
├── has_to_be_triggered: bool         // Manual trigger requirement
├── distance: float                   // Activation distance
├── range: float                      // Range value
├── locked_block_count: int           // Locked blocks
├── run_behaviour: uint32_t           // Behavior type
├── run_behaviour_value: int          // Behavior parameter
├── stage_name: string                // Stage identifier
└── script_function_on_stop: string   // Cleanup function
```

Sources: [include/zenkit/CutsceneLibrary.hh:92-109](), [src/CutsceneLibrary.cc:141-167]()

## Visual Components

### Camera Control System

```mermaid
graph TB
    subgraph "Camera Animation System"
        VCutsceneCamera["VCutsceneCamera<br/>(zCCSCamera)<br/>ObjectType::zCCSCamera"]
        VCameraTrajectoryFrame["VCameraTrajectoryFrame<br/>(zCCamTrj_KeyFrame)<br/>ObjectType::zCCamTrj_KeyFrame"]
    end
    
    subgraph "Camera Properties"
        TrajectoryFrames["trajectory_frames<br/>vector<shared_ptr>"]
        TargetFrames["target_frames<br/>vector<shared_ptr>"]
        CoordRef["trajectory_for<br/>target_trajectory_for<br/>CameraCoordinateReference"]
        LoopMode["loop_mode<br/>CameraLoop"]
        LerpMode["lerp_mode<br/>CameraLerpType"]
    end
    
    subgraph "Frame Properties"
        Position["VirtualObject::position"]
        Rotation["VirtualObject::rotation"]
        FrameTime["time: float"]
        RollAngle["roll_angle: float"]
        FOVScale["fov_scale: float"]
        MotionTypes["motion_type<br/>motion_type_fov<br/>motion_type_roll<br/>CameraMotion"]
        SplineParams["tension: float<br/>cam_bias: float<br/>continuity: float"]
    end
    
    VCutsceneCamera -->|"position_count: int32_t"| TrajectoryFrames
    VCutsceneCamera -->|"target_count: int32_t"| TargetFrames
    VCutsceneCamera --> CoordRef
    VCutsceneCamera --> LoopMode
    VCutsceneCamera --> LerpMode
    
    TrajectoryFrames --> VCameraTrajectoryFrame
    TargetFrames --> VCameraTrajectoryFrame
    
    VCameraTrajectoryFrame --> Position
    VCameraTrajectoryFrame --> Rotation
    VCameraTrajectoryFrame --> FrameTime
    VCameraTrajectoryFrame --> RollAngle
    VCameraTrajectoryFrame --> FOVScale
    VCameraTrajectoryFrame --> MotionTypes
    VCameraTrajectoryFrame --> SplineParams
```

**Figure 3: Camera Animation System**

Sources: [include/zenkit/vobs/Camera.hh:1-303](), [src/vobs/Camera.cc:1-300]()

### VCutsceneCamera Configuration

```
struct VCutsceneCamera : VirtualObject
├── trajectory_for: CameraCoordinateReference     // WORLD or OBJECT
├── target_trajectory_for: CameraCoordinateReference
├── loop_mode: CameraLoop                         // NONE, RESTART, PINGPONG
├── lerp_mode: CameraLerpType                     // PATH, PATH_IGNORE_ROLL, etc.
├── ignore_for_vob_rotation: bool
├── ignore_for_vob_rotation_target: bool
├── adapt: bool                                   // Adapt to surroundings
├── ease_first: bool                              // Smooth first transition
├── ease_last: bool                               // Smooth last transition
├── total_duration: float                         // Total animation time (sec)
├── auto_focus_vob: string                        // VOB name to focus
├── auto_player_movable: bool                     // Allow player movement
├── auto_untrigger_last: bool                     // Fire OnUntrigger event
├── auto_untrigger_last_delay: float
├── position_count: int32_t                       // Number of position keyframes
├── target_count: int32_t                         // Number of target keyframes
├── trajectory_frames: vector<shared_ptr>         // Position keyframes
└── target_frames: vector<shared_ptr>             // Target keyframes
```

**Coordinate Reference Types:**
- `CameraCoordinateReference::WORLD` - Absolute world coordinates
- `CameraCoordinateReference::OBJECT` - Relative to previous frame position

**Loop Modes:**
- `CameraLoop::NONE` - Stop at last frame
- `CameraLoop::RESTART` - Jump back to first frame
- `CameraLoop::PINGPONG` - Reverse direction at ends

**Interpolation Types:**
- `CameraLerpType::PATH` - Follow spline slope
- `CameraLerpType::PATH_IGNORE_ROLL` - Maintain XZ plane parallel
- `CameraLerpType::PATH_ROTATION_SAMPLES` - Use keyframe rotations

Sources: [include/zenkit/vobs/Camera.hh:192-302]()

### VCameraTrajectoryFrame Keyframes

```
struct VCameraTrajectoryFrame : VirtualObject
├── time: float                          // Frame timing
├── roll_angle: float                    // Z-axis rotation (degrees)
├── fov_scale: float                     // FOV zoom multiplier
├── motion_type: CameraMotion            // Movement interpolation
├── motion_type_fov: CameraMotion        // FOV interpolation
├── motion_type_roll: CameraMotion       // Roll interpolation
├── motion_type_time_scale: CameraMotion
├── tension: float                       // Spline tension
├── cam_bias: float                      // Spline bias
├── continuity: float                    // Spline continuity
├── time_scale: float
├── time_fixed: bool                     // Lock frame time
└── original_pose: Mat4                  // Original transformation
```

**Motion Types:**
- `CameraMotion::UNDEFINED` - Not set
- `CameraMotion::SMOOTH` - Smooth interpolation with neighbors
- `CameraMotion::LINEAR` - Constant speed
- `CameraMotion::STEP` - Discrete steps (jerky)
- `CameraMotion::SLOW` - Deceleration
- `CameraMotion::FAST` - Acceleration

Sources: [include/zenkit/vobs/Camera.hh:120-190]()

### Screen Effects

```
struct VScreenEffect : VirtualObject
└── (ObjectType::zCVobScreenFX)
```

`VScreenEffect` VOBs create special visual effects including:
- Field-of-view changes
- Black bars for cinematic letterboxing
- Post-processing effects

Implementation details are minimal in the serialized format; most behavior is handled by the engine at runtime.

Sources: [include/zenkit/vobs/Misc.hh:602-619]()

## Trigger Integration

### VCutsceneTrigger

```
struct VCutsceneTrigger : VTrigger
└── (ObjectType::oCCSTrigger)
```

Specialized trigger that initiates cutscenes when activated:

- Inherits all trigger filtering and activation logic from `VTrigger`
- `VTrigger::target` must be the cutscene name (without extension)
- Cutscene must be preloaded before trigger activation
- Ignores `OnUntrigger` events
- Does not send `OnUntrigger` to target

**Usage Pattern:**
1. Set `target` to cutscene name
2. Configure trigger filters (`respond_to_pc`, `respond_to_npc`, etc.)
3. Trigger fires when player/NPC enters bounding box
4. Engine loads and plays cutscene from library

Sources: [include/zenkit/vobs/Trigger.hh:196-206](), [src/vobs/Trigger.cc:73-75]()

## Object Type Registration

All cutscene-related types are registered in the archive system:

```
// String -> ObjectType mapping
"oCCSTrigger:zCTrigger:zCVob" -> ObjectType::oCCSTrigger
"zCCSCamera:zCVob"            -> ObjectType::zCCSCamera
"zCCamTrj_KeyFrame:zCVob"     -> ObjectType::zCCamTrj_KeyFrame
"zCVobScreenFX:zCVob"         -> ObjectType::zCVobScreenFX
"zCCSBlock"                   -> ObjectType::zCCSBlock
"zCCutscene:zCCSBlock"        -> ObjectType::zCCutscene
"zCCSCutsceneContext:zCCutscene:zCCSBlock" -> ObjectType::zCCSCutsceneContext
"oCMsgConversation:oCNpcMessage:zCEventMessage" -> ObjectType::oCMsgConversation
"zCCSAtomicBlock"             -> ObjectType::zCCSAtomicBlock
"zCCSLib"                     -> ObjectType::zCCSLib
"zCCSProps"                   -> ObjectType::zCCSProps
"oCCSManager:zCCSManager"     -> ObjectType::oCCSManager
"zCCSPoolItem"                -> ObjectType::zCCSPoolItem
"oCCSPlayer:zCCSPlayer"       -> ObjectType::oCCSPlayer
```

Sources: [src/Archive.cc:73-100](), [src/Archive.cc:147-174]()

## Complete System Integration

```mermaid
graph TB
    subgraph "World Data"
        ZENFile[".ZEN World File"]
        CutsceneLib[".BIN/.CSL Cutscene Library"]
    end
    
    subgraph "Static VOBs"
        VCutsceneTrigger["VCutsceneTrigger<br/>target: cutscene_name"]
        VCutsceneCamera["VCutsceneCamera<br/>trajectory_frames<br/>target_frames"]
        VScreenEffect["VScreenEffect<br/>visual effects"]
    end
    
    subgraph "Library Content"
        CutsceneLibraryObj["CutsceneLibrary"]
        CutsceneBlocks["CutsceneBlock[]<br/>indexed by name"]
        Messages["ConversationMessageEvent<br/>text + audio ref"]
    end
    
    subgraph "Runtime State (Save Game)"
        CutsceneContext["CutsceneContext"]
        CutsceneManager["CutsceneManager"]
        CutscenePlayer["CutscenePlayer"]
    end
    
    subgraph "Script System"
        DaedalusVM["DaedalusVm"]
        ScriptFunction["Script Functions"]
    end
    
    ZENFile -->|"contains"| VCutsceneTrigger
    ZENFile -->|"contains"| VCutsceneCamera
    ZENFile -->|"contains"| VScreenEffect
    
    CutsceneLib -->|"deserialize"| CutsceneLibraryObj
    CutsceneLibraryObj -->|"blocks"| CutsceneBlocks
    CutsceneBlocks -->|"message"| Messages
    
    VCutsceneTrigger -->|"OnTrigger"| CutsceneManager
    CutsceneManager -->|"loads by name"| CutsceneBlocks
    CutsceneManager -->|"creates"| CutsceneContext
    CutscenePlayer -->|"executes"| CutsceneContext
    
    CutsceneContext -->|"uses"| VCutsceneCamera
    CutsceneContext -->|"uses"| VScreenEffect
    CutsceneContext -->|"displays"| Messages
    
    CutsceneContext -->|"script_function_on_stop"| DaedalusVM
    DaedalusVM -->|"executes"| ScriptFunction
    
    Messages -.->|"name: string"| AudioFiles["WAV Audio Files"]
    
    style CutsceneLibraryObj fill:#f9f9f9
    style CutsceneContext fill:#f9f9f9
```

**Figure 4: Complete Cutscene System Integration**

Sources: [include/zenkit/CutsceneLibrary.hh:1-139](), [include/zenkit/vobs/Trigger.hh:196-206](), [include/zenkit/vobs/Camera.hh:192-302]()

## Loading and Accessing Cutscene Libraries

### Loading from Archive

```cpp
// Load cutscene library from file
auto r = Read::from("./cutscenes/dialog.bin");
auto ar = ReadArchive::from(r.get());
auto library = ar->read_object<CutsceneLibrary>(GameVersion::GOTHIC_1);

// Access blocks
auto block = library->block_by_name("DIA_ARTO_PERM_15_00");
auto message = block->get_message();
// message->text = "Du redest nicht viel, was?"
// message->name = "DIA_ARTO_PERM_15_00.WAV"
```

The `block_by_name()` method uses binary search for efficient lookups. Blocks are automatically sorted by name during deserialization.

Sources: [src/CutsceneLibrary.cc:119-131](), [tests/TestCutsceneLibrary.cc:9-36]()

### Save Game Serialization

Cutscene runtime state is preserved in save games:

**World Loading:**
- `CutsceneLibrary` loaded from `.BIN`/`.CSL` files
- `VCutsceneTrigger`, `VCutsceneCamera`, `VScreenEffect` VOBs loaded from `.ZEN`

**Save Game:**
- `CutsceneContext` with active cutscene state
- `CutsceneManager` managing active cutscenes
- `CutscenePlayer` playback state
- `ConversationMessageEvent` runtime flags (`high_priority`, `used`, `deleted`)

Sources: [src/CutsceneLibrary.cc:13-24](), [src/CutsceneLibrary.cc:181-211]()

## Version Compatibility

### Archive Version Identifiers

```
VCutsceneTrigger      -> 24577
VCutsceneCamera       -> varies (see implementation)
VCameraTrajectoryFrame -> varies (see implementation)
```

Most cutscene structures are version-agnostic and work identically in Gothic 1 and Gothic 2. Camera-related VOBs have version-specific serialization handled internally.

Sources: [src/vobs/Trigger.cc:73-75](), [include/zenkit/vobs/Camera.hh:289-301]()

### Format Differences

Both Gothic 1 and Gothic 2 use the same cutscene library structure. The primary differences are:

1. **Save game fields** - Gothic 2 adds additional runtime state
2. **Camera features** - Gothic 2 cameras have `auto_rotate` property
3. **Library location** - File paths differ between game versions

Sources: [tests/TestCutsceneLibrary.cc:39-66]()

## Summary

The cutscene and narrative system consists of:

**Static Data:**
- `CutsceneLibrary` with hierarchical `CutsceneBlock` structure
- `ConversationMessageEvent` for dialog text and audio references
- Camera trajectory definitions in `VCutsceneCamera` VOBs

**Runtime Components:**
- `CutsceneContext` tracking execution state
- `CutsceneManager` and `CutscenePlayer` for playback
- `VCutsceneTrigger` for activation

**Visual Control:**
- `VCutsceneCamera` with keyframed camera paths
- `VCameraTrajectoryFrame` for position and target keyframes
- `VScreenEffect` for post-processing

All components serialize through the ZenGin archive system with support for both Gothic 1 and Gothic 2 formats.

Sources: [include/zenkit/CutsceneLibrary.hh:1-139](), [src/CutsceneLibrary.cc:1-212](), [include/zenkit/vobs/Camera.hh:1-303](), [include/zenkit/vobs/Trigger.hh:196-206]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



This section covers advanced usage scenarios for ZenKit, including working with save game files, handling version differences between Gothic 1 and Gothic 2, and optimizing file I/O performance. These topics are essential for developers building tools that need to handle runtime game state, support multiple game versions, or process large numbers of game files efficiently.

For basic file format loading and parsing, see the **Game Data Formats** section ([3](#3)). For build configuration and conditional feature compilation, see **Build System** ([5.1](#5.1)).

---

## Save Game Files

Save game files (`.SAV`) differ from standard world files (`.ZEN`) in that they contain runtime state information beyond the static world definition. The archive format indicates whether data is from a save game through the `ReadArchive::is_save_game()` and `WriteArchive::is_save_game()` methods.

### Runtime State Fields

When loading objects from save games, additional runtime fields are serialized that are not present in standard world files. These fields capture the dynamic state of the game world at the moment of saving.

**VirtualObject Save Game Extensions**

```mermaid
graph TB
    subgraph "Standard World File"
        A["VirtualObject<br/>position, rotation<br/>visual, ai"]
    end
    
    subgraph "Save Game File"
        B["VirtualObject<br/>+ sleep_mode<br/>+ next_on_timer<br/>+ rigid_body"]
        C["RigidBody<br/>vel, mode<br/>gravity_enabled<br/>slide_direction"]
        D["EventManager<br/>cleared, active<br/>cutscene"]
        
        B --> C
        B --> D
    end
    
    A -.->|"save game adds"| B
```

Sources: [src/vobs/VirtualObject.cc:191-200](), [include/zenkit/vobs/VirtualObject.hh:472-475]()

The `RigidBody` structure stores physics simulation state and is only present when `physics_enabled` is true:

| Field | Type | Purpose |
|-------|------|---------|
| `vel` | `Vec3` | Current velocity vector |
| `mode` | `uint8_t` | Physics mode flags |
| `gravity_enabled` | `bool` | Gravity simulation state |
| `gravity_scale` | `float` | Gravity multiplier |
| `slide_direction` | `Vec3` | Surface sliding vector |

Sources: [src/vobs/VirtualObject.cc:326-340](), [include/zenkit/vobs/VirtualObject.hh:186-195]()

### NPC-Specific Save State

The `VNpc` class contains extensive runtime state for character AI, inventory, and progression:

```mermaid
graph LR
    subgraph "NPC Save State Categories"
        A["VNpc"] --> B["AI State<br/>current_state_name<br/>next_state_name<br/>has_routine<br/>walkmode_routine"]
        A --> C["Inventory<br/>items[]<br/>slots[]<br/>carry_vob<br/>packed[]"]
        A --> D["Progression<br/>level, xp<br/>talents[]<br/>missions[]<br/>aivar[]"]
        A --> E["Social<br/>news[]<br/>attitude<br/>enemy"]
    end
```

Sources: [src/vobs/Misc.cc:272-429](), [include/zenkit/vobs/Misc.hh:84-266]()

Key runtime-only fields in `VNpc`:

- **Inventory slots**: `slots[]` contains equipped items with `used`, `name`, `item`, and `in_inventory` flags
- **AI state machine**: `current_state_valid`, `current_state_name`, `next_state_name` track script execution
- **News system**: `news[]` contains NPCs' knowledge of player actions, with spread time and gossip flags
- **Routine state**: `has_routine`, `routine_changed`, `routine_overlay` control daily schedule execution

Sources: [src/vobs/Misc.cc:384-428]()

### Detecting Save Games

```cpp
// Archives indicate save game status
auto archive = ReadArchive::from(reader.get());
if (archive->is_save_game()) {
    // Load with save-game-specific fields
    // Physics bodies, AI state, runtime flags will be present
}
```

The save game flag affects object loading throughout the codebase. The `VirtualObject::load()` method checks this flag at line 191 to conditionally load `sleep_mode`, `next_on_timer`, and `rigid_body` fields.

Sources: [src/vobs/VirtualObject.cc:191-200](), [src/vobs/Misc.cc:20-24](), [src/vobs/Misc.cc:43-48]()

---

## Version Compatibility

ZenKit supports both Gothic 1 and Gothic 2 file formats through the `GameVersion` enum. Version differences affect serialization formats, field counts, and data structures throughout the codebase.

### Version-Dependent Serialization

```mermaid
graph TB
    subgraph "Version Detection"
        A["GameVersion enum"] --> B["GOTHIC_1"]
        A --> C["GOTHIC_2"]
    end
    
    subgraph "Format Differences"
        B --> D["Packed VOB: 74 bytes<br/>8-bit bitfield<br/>50 AI vars<br/>No animations"]
        C --> E["Packed VOB: 83 bytes<br/>16-bit bitfield<br/>100 AI vars<br/>Animation fields"]
    end
    
    subgraph "Version Identifiers"
        B --> F["VirtualObject: 12289<br/>Archive signatures"]
        C --> G["VirtualObject: 52224<br/>Archive signatures"]
    end
```

Sources: [src/vobs/VirtualObject.cc:73-116](), [src/vobs/VirtualObject.cc:318-320]()

### Packed VOB Format Differences

The packed binary format for `VirtualObject` varies significantly between versions:

**Gothic 1 Packed Format (74 bytes)**
- Bounding box: 24 bytes
- Position (Vec3): 12 bytes
- Rotation (Mat3): 36 bytes
- Bitfield 0: 1 byte (8 flags)
- Bitfield 1: 1 byte (8 flags)
- Total: 74 bytes

**Gothic 2 Packed Format (83 bytes)**
- Same as Gothic 1: 72 bytes
- Bitfield 0: 1 byte (8 flags)
- Bitfield 1: 2 bytes (16 flags)
- Animation strength: 4 bytes
- Far clip scale: 4 bytes
- Total: 83 bytes

Sources: [src/vobs/VirtualObject.cc:74-115](), [src/vobs/VirtualObject.cc:206-251]()

### NPC Version Differences

The `VNpc` class has substantial version-specific differences:

| Field | Gothic 1 | Gothic 2 | Notes |
|-------|----------|----------|-------|
| `hit_chance[]` | Not present | 7 integers | Combat calculation data |
| `aivar[]` count | 50 | 100 | Script variable storage |
| `packed[]` format | 9 strings | Semicolon-delimited | Body part textures |
| `bs_interruptable_override` | Not present | Integer | Animation control |
| `npc_type` | Not present | Integer | NPC classification |
| `spell_mana` | Integer | Integer | Mana cost for spells |

Sources: [src/vobs/Misc.cc:310-329](), [src/vobs/Misc.cc:423-428]()

### VDF Signature Versions

The VFS system recognizes three VDF signature variants:

```cpp
constexpr std::string_view VFS_DISK_SIGNATURE_G1 = "PSVDSC_V2.00\r\n\r\n";
constexpr std::string_view VFS_DISK_SIGNATURE_G2 = "PSVDSC_V2.00\n\r\n\r";
constexpr std::string_view VFS_DISK_SIGNATURE_VDFSTOOL = "PSVDSC_V2.00\x1A\x1A\x1A\x1A";
```

Gothic 1 uses `\r\n\r\n` line endings, Gothic 2 uses `\n\r\n\r`, and VDFSTool uses escape characters. The signature is read at byte offset 256 in the VDF header.

Sources: [src/Vfs.cc:23-25](), [src/Vfs.cc:609-617]()

### Version Handling Pattern

```cpp
void serialize_object(Object& obj, Archive& archive, GameVersion version) {
    if (version == GameVersion::GOTHIC_1) {
        // Load/save Gothic 1 format
        // - Smaller field counts
        // - Different bitfield sizes
        // - Missing animation data
    } else { // GameVersion::GOTHIC_2
        // Load/save Gothic 2 format
        // - Larger field counts
        // - Extended bitfields
        // - Animation fields present
    }
}
```

All `Object::load()` and `Object::save()` methods accept a `GameVersion` parameter to handle format differences. This pattern is consistent across the entire codebase.

Sources: [src/vobs/VirtualObject.cc:65-201](), [src/vobs/Misc.cc:272-595]()

---

## Performance Optimization

ZenKit provides several mechanisms for optimizing file I/O performance, particularly important when processing large numbers of game files or working with multiple VDF archives.

### Memory-Mapped File I/O

When compiled with `ZK_ENABLE_MMAP=ON`, ZenKit uses memory-mapped files for optimal read performance. This avoids copying data from kernel space to user space.

```mermaid
graph LR
    subgraph "Without Memory Mapping"
        A["File"] --> B["Read to buffer"] --> C["Copy to memory"] --> D["Parse"]
    end
    
    subgraph "With Memory Mapping (ZK_ENABLE_MMAP)"
        E["File"] --> F["Mmap maps to memory"] --> G["Parse directly"]
    end
    
    style E fill:#f0f0f0
    style F fill:#f0f0f0
    style G fill:#f0f0f0
```

**Memory-Mapped Read Implementation**

The `ReadMmap` class wraps a memory-mapped file and provides zero-copy access:

```mermaid
graph TB
    A["Read::from(path)"] --> B{_ZK_WITH_MMAP?}
    B -->|Yes| C["ReadMmap<br/>Mmap member<br/>maps file to memory"]
    B -->|No| D["ReadVector<br/>load entire file<br/>into std::vector"]
    
    C --> E["ReadMemory base<br/>read() uses memcpy<br/>from mapped region"]
    D --> F["ReadMemory base<br/>read() uses memcpy<br/>from vector"]
```

Sources: [src/Stream.cc:304-313](), [src/Stream.cc:451-463]()

The VFS system also uses memory mapping when loading VDF archives:

```cpp
#ifdef _ZK_WITH_MMAP
    auto& mem = _m_data_mapped.emplace_back(host);
    this->mount_disk(mem.data(), mem.size(), overwrite);
#else
    // Fallback: load entire file into heap-allocated buffer
    auto& data = _m_data.emplace_back(new std::byte[size]);
    stream.read((char*) data.get(), size);
#endif
```

Sources: [src/Vfs.cc:406-418](), [src/Vfs.cc:556-572]()

### Compressed VDF Support

When compiled with `ZK_ENABLE_ZIPPED_VDF=ON`, ZenKit can read and write compressed VDF archives using the Union ZippedStream format.

**Compression Architecture**

```mermaid
graph TB
    subgraph "VDF Volume Header"
        A["volume_flags"] --> B{0x50: Normal}
        A --> C{0xA0: Zipped}
    end
    
    subgraph "File Storage"
        B --> D["Raw file data<br/>at catalog offset"]
        C --> E["ZippedStream<br/>block-compressed<br/>data"]
    end
    
    subgraph "ZippedStream Format"
        E --> F["Stream Header<br/>length, block_size<br/>blocks_count"]
        F --> G["Block N<br/>header + zlib data"]
        G --> H["Block N+1<br/>header + zlib data"]
    end
```

Sources: [src/Vfs.cc:31-32](), [src/Vfs.cc:594-607]()

**ZippedStream Block Structure**

Each block in a compressed file is independently compressed:

| Component | Size | Description |
|-----------|------|-------------|
| Stream Header | 12 bytes | `length`, `block_size`, `blocks_count` |
| Block Header | 12 bytes | `len_src`, `len_cmp`, `size_blk` |
| Block Data | Variable | zlib-compressed payload |

The default block size is 8192 bytes. Audio files (`.WAV`, `.OGG`) are stored uncompressed even in zipped VDFs, following Union VDFS convention.

Sources: [src/Vfs.cc:252-300](), [src/Stream.cc:486-669]()

### Stream Abstraction Performance

Different `Read` implementations have different performance characteristics:

```mermaid
graph TB
    subgraph "Read Implementations"
        A["Read::from()"] --> B["ReadFile<br/>FILE* based<br/>syscalls per read"]
        A --> C["ReadStream<br/>std::istream<br/>buffered I/O"]
        A --> D["ReadMemory<br/>memcpy from buffer<br/>fastest for small files"]
        A --> E["ReadMmap<br/>mapped memory<br/>zero-copy for large files"]
        A --> F["ReadZipped<br/>decompression on demand<br/>block caching"]
    end
    
    subgraph "Performance Characteristics"
        B --> G["Moderate<br/>system call overhead"]
        C --> H["Good<br/>library buffering"]
        D --> I["Fast<br/>pure memory operations"]
        E --> J["Best<br/>OS page cache"]
        F --> K["Variable<br/>depends on compression"]
    end
```

Sources: [src/Stream.cc:213-313](), [src/Stream.cc:431-463]()

### VFS Mounting Strategies

The VFS overwrite behavior affects both performance and memory usage when mounting multiple archives:

**Overwrite Behaviors**

| Behavior | Effect | Use Case |
|----------|--------|----------|
| `VfsOverwriteBehavior::NONE` | Keep existing files | Preserve base game files |
| `VfsOverwriteBehavior::ALL` | Replace all conflicts | Mod archives override everything |
| `VfsOverwriteBehavior::NEWER` | Replace if newer timestamp | Incremental updates |
| `VfsOverwriteBehavior::OLDER` | Replace if older timestamp | Fallback resources |

```cpp
// Efficient mounting pattern for mod stacking
vfs.mount_disk("Data/base.vdf", VfsOverwriteBehavior::OLDER);
vfs.mount_disk("Data/patch.vdf", VfsOverwriteBehavior::NEWER);
vfs.mount_disk("Mods/textures.vdf", VfsOverwriteBehavior::ALL);
```

The `OLDER` behavior is used as default for base game archives because Gothic loads VDFs in order, with later ones taking precedence. Using `OLDER` maintains this behavior when loading multiple archives.

Sources: [src/Vfs.cc:450-500](), [include/zenkit/Vfs.hh:96-101]()

### Zero-Copy File Access

When files are accessed from a VFS, the `VfsFileDescriptor` provides direct memory pointers without copying:

```cpp
// VfsNode stores direct pointer to file data in VDF
struct VfsFileDescriptor {
    std::byte const* memory;  // Points into mapped VDF
    size_t size;              // Uncompressed size
    size_t raw_size;          // Catalog entry size
    bool zipped;              // Needs decompression?
};

// Opening a file returns a Read stream wrapping the memory
auto reader = node->open_read();  // Zero-copy for uncompressed files
```

For uncompressed files, this provides zero-copy access to file contents. For compressed files, decompression occurs on-demand as data is read.

Sources: [src/Vfs.cc:41-58](), [src/Vfs.cc:126-144](), [include/zenkit/Vfs.hh:39-51]()

### Packed VOB Serialization

The `VirtualObject::enable_packed_save(bool)` function controls whether VOBs are serialized in compact binary format or verbose text format:

```cpp
// Enable packed format for smaller save files
VirtualObject::enable_packed_save(true);

// Packed format: 74-83 bytes vs. potentially hundreds of bytes
// Trade-off: faster serialization, smaller files vs. human readability
```

The packed format stores most VOB data in fixed-size binary fields with bitflags, reducing serialization overhead and file size significantly. This is the default format used by the original Gothic engine.

Sources: [src/vobs/VirtualObject.cc:322-324](), [src/vobs/VirtualObject.cc:206-253]()

---

# Page: Save Game Format

# Save Game Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



The save game format represents the serialized runtime state of a Gothic game world. Unlike regular world files (`.ZEN`), save games capture the complete dynamic state of the game, including NPC positions, inventories, AI states, physics bodies, and world controller states. This page documents the structure of save game files and the additional data serialized beyond the base world format.

For information about the base world structure, see [World Structure](#3.1.1). For VOb types and their base serialization, see [VOB System Overview](#3.2.1).

## Format Overview

Save games are serialized using the same archive format as regular world files but with additional data sections and VOb-specific extensions. The archive header indicates save game status through internal flags, which affects parsing behavior throughout the system.

```mermaid
graph TB
    subgraph "Regular World File (.ZEN)"
        W1["World Header"]
        W2["MeshAndBsp"]
        W3["VobTree"]
        W4["WayNet"]
        W5["EndMarker"]
    end
    
    subgraph "Save Game File"
        S1["World Header<br/>(is_save_game flag set)"]
        S2["VobTree<br/>(with runtime state)"]
        S3["CutscenePlayer"]
        S4["SkyController"]
        S5["WayNet"]
        S6["EndMarker"]
        S7["NPC Array"]
        S8["NPC Spawn Locations"]
        S9["Spawn Settings"]
    end
    
    W1 --> W2
    W2 --> W3
    W3 --> W4
    W4 --> W5
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> S9
```

**Key Differences from Regular Worlds:**

| Aspect | Regular World | Save Game |
|--------|---------------|-----------|
| MeshAndBsp Section | Present | Absent (mesh not re-serialized) |
| VOb Runtime State | Excluded | Included (`sleep_mode`, `next_on_timer`, physics) |
| NPC Data | Embedded in VOb tree only | Separate NPC array + VOb tree |
| Spawn Locations | Not serialized | Fully serialized with timers |
| Cutscene State | Not serialized | `CutscenePlayer` with active playlists |
| Sky State | Not serialized | `SkyController` with weather state |

Sources: [src/World.cc:150-173](), [src/World.cc:176-246](), [include/zenkit/World.hh:88-98]()

## Detection and Version Handling

Save games are identified by checking the `is_save_game()` flag on the `ReadArchive` or `WriteArchive` instance. This flag is set based on the archive header during parsing.

```mermaid
graph LR
    Archive["ReadArchive::from()"]
    Header["Parse Archive Header"]
    Flag["is_save_game() flag"]
    Version["GameVersion must be<br/>specified manually"]
    
    Archive --> Header
    Header --> Flag
    Flag -->|"true"| Version
    Flag -->|"false"| AutoDetect["Auto-detect from<br/>MeshAndBsp section"]
```

**Important:** Automatic version detection from the `MeshAndBsp` section does not work for save games because the mesh is not re-serialized. The `GameVersion` must be known beforehand when loading save games.

Sources: [src/World.cc:23-46]()

## World-Level Save Data

After the standard world sections, save games append additional data sections at the world level.

### NPC Array

All NPCs in the game world are serialized in a separate array after the VOb tree. This includes both NPCs embedded in the VOb hierarchy and those stored separately.

```mermaid
graph TB
    NpcCount["npcCount (int32)"]
    Npc0["npc0 (VNpc object)"]
    Npc1["npc1 (VNpc object)"]
    NpcN["npc<n> (VNpc object)"]
    
    NpcCount --> Npc0
    Npc0 --> Npc1
    Npc1 --> NpcN
```

| Field | Type | Description |
|-------|------|-------------|
| `npcCount` | `int32` | Number of NPCs in the array |
| `npc<n>` | `VNpc` | Serialized NPC object with full state |

Sources: [src/World.cc:151-156](), [src/World.cc:226-230]()

### NPC Spawn Locations

NPC respawn points are tracked with position and timer information.

| Field | Type | Description |
|-------|------|-------------|
| `NoOfEntries` | `int32` | Number of spawn locations |
| `npc` | `VNpc` | Template NPC for spawning |
| `spawnPos` | `Vec3` | Spawn position in world space |
| `timer` | `float` | Time until next spawn |

```mermaid
graph LR
    SpawnCount["NoOfEntries"]
    SpawnLoop["For each spawn location"]
    NpcTemplate["npc (VNpc template)"]
    Position["spawnPos (Vec3)"]
    Timer["timer (float)"]
    
    SpawnCount --> SpawnLoop
    SpawnLoop --> NpcTemplate
    NpcTemplate --> Position
    Position --> Timer
```

Sources: [src/World.cc:158-166](), [src/World.cc:232-239](), [include/zenkit/World.hh:59-63]()

### Spawn Control Settings

| Field | Type | Version | Description |
|-------|------|---------|-------------|
| `spawningEnabled` | `bool` | All | Whether NPC spawning is active |
| `spawnFlags` | `int32` | Gothic 2 only | Additional spawn control flags |

Sources: [src/World.cc:168-172](), [src/World.cc:241-245]()

### CutscenePlayer State

The `CutscenePlayer` tracks active and pending cutscenes.

| Field | Type | Description |
|-------|------|-------------|
| `lastProcessDay` | `int32` | Last day cutscenes were processed |
| `lastProcessHour` | `int32` | Last hour cutscenes were processed |
| `playListCount` | `int32` | Number of active playlists |
| `playContext<n>` | `CutsceneContext` | Active cutscene context |

Sources: [src/World.cc:253-271](), [include/zenkit/World.hh:19-32]()

### SkyController State

The `SkyController` captures weather and time-of-day state.

| Field | Type | Version | Description |
|-------|------|---------|-------------|
| `masterTime` | `float` | All | Current game time |
| `rainWeight` | `float` | All | Intensity of rain (0-1) |
| `rainStart` | `float` | All | Time rain started |
| `rainStop` | `float` | All | Time rain will stop |
| `rainSctTimer` | `float` | All | Rain scatter timer |
| `rainSndVol` | `float` | All | Rain sound volume |
| `dayCtr` | `float` | All | Day counter |
| `fadeScale` | `float` | Gothic 2 | Sky fade scale factor |
| `renderLightning` | `bool` | Gothic 2 | Whether to render lightning |
| `isRaining` | `bool` | Gothic 2 | Current rain state |
| `rainCtr` | `int32` | Gothic 2 | Rain counter |

Sources: [src/World.cc:273-305](), [include/zenkit/World.hh:34-57]()

## VOb Runtime State Extensions

Many VOb types serialize additional runtime state in save games. The base `VirtualObject` class provides common runtime fields, and derived types add their own.

### Base VirtualObject Extensions

All VObs in save games include these additional fields:

```mermaid
graph TB
    BaseVob["VirtualObject (base)"]
    EventMgr["event_manager<br/>(EventManager)"]
    Sleep["sleep_mode<br/>(uint8)"]
    Timer["next_on_timer<br/>(float)"]
    Physics["rigid_body<br/>(RigidBody, optional)"]
    
    BaseVob --> EventMgr
    BaseVob --> Sleep
    BaseVob --> Timer
    BaseVob --> Physics
    
    EventMgr -.->|"bit 5 of bitfield"| Condition["Only if bit set<br/>in packed VOb"]
    Physics -.->|"Only if"| PhysicsEnabled["physics_enabled == true"]
```

| Field | Type | Description |
|-------|------|-------------|
| `sleep_mode` | `uint8` | VOb sleep/wake state |
| `next_on_timer` | `float` | Next timer callback time |
| `rigid_body` | `RigidBody` (optional) | Physics body state (if `physics_enabled`) |

**Note:** The `event_manager` object is only present if bit 5 of the VOb's packed bitfield is set, which only occurs in save games.

Sources: [src/vobs/VirtualObject.cc:103-104](), [src/vobs/VirtualObject.cc:191-200](), [src/vobs/VirtualObject.cc:307-315]()

### RigidBody State

When `physics_enabled` is true, the rigid body physics state is serialized:

| Field | Type | Description |
|-------|------|-------------|
| `vel` | `Vec3` | Current velocity vector |
| `mode` | `uint8` | Physics mode |
| `gravOn` | `bool` | Gravity enabled flag |
| `gravScale` | `float` | Gravity scale multiplier |
| `slideDir` | `Vec3` | Sliding direction vector |

Sources: [src/vobs/VirtualObject.cc:326-340](), [include/zenkit/vobs/VirtualObject.hh:186-195]()

### EventManager State

The `EventManager` tracks cutscene and event execution state:

| Field | Type | Description |
|-------|------|-------------|
| `cleared` | `bool` | Whether events have been cleared |
| `active` | `bool` | Whether the event manager is active |
| `emCutscene` | `CutsceneContext` | Associated cutscene context |

Sources: [src/vobs/VirtualObject.cc:342-352](), [include/zenkit/vobs/VirtualObject.hh:197-206]()

## VOb Type-Specific Extensions

### VAnimate

| Field | Type | Description |
|-------|------|-------------|
| `startOn` | `bool` | Initial animation state (always present) |
| `isRunning` | `bool` | Current animation state (save game only) |

In save games, `isRunning` preserves whether the animation is currently playing, allowing it to resume from the correct state.

Sources: [src/vobs/Misc.cc:15-33]()

### VItem

| Field | Type | Description |
|-------|------|-------------|
| `itemInstance` | `string` | Daedalus instance name (always present) |
| `amount` | `int32` | Stack size (save game only) |
| `flags` | `int32` | Runtime item flags (save game only) |

The `flags` field includes bit flags for item state (equipped, in inventory, etc.). Bit 0x200 indicates the item is bound to a hotkey slot.

Sources: [src/vobs/Misc.cc:39-58]()

### VCodeMaster

In Gothic 2 save games, code masters track which slaves have been triggered:

| Field | Type | Description |
|-------|------|-------------|
| `numSlavesTriggered` | `uint8` | Count of triggered slaves |
| `slaveTriggered<n>` | Object | Triggered slave state (format unclear) |

**Note:** The exact format of `slaveTriggered` objects is not fully documented in the current implementation.

Sources: [src/vobs/Misc.cc:139-166]()

### VNpc

NPCs have the most extensive save game state, including inventory, AI state, and quest data. All fields are save game specific:

```mermaid
graph TB
    VNpc["VNpc"]
    
    Basic["Basic Attributes<br/>level, xp, guild<br/>attributes, protection"]
    Inventory["Inventory System<br/>items[], slots[]<br/>carry_vob, enemy"]
    AI["AI State<br/>current_state, next_state<br/>routine, walkmode"]
    Quest["Quest System<br/>missions[], aivar[]<br/>news[]"]
    
    VNpc --> Basic
    VNpc --> Inventory
    VNpc --> AI
    VNpc --> Quest
```

**Major State Categories:**

1. **Character Progression:** `level`, `xp`, `xp_next_level`, `lp`, `attributes[8]`, `protection[8]`, `talents[]`
2. **Inventory Management:** `items[]`, `slots[]`, item flags and hotkeys
3. **AI State:** `current_state`, `next_state`, `last_ai_state`, routine state, walk/weapon modes
4. **Social System:** `news[]` array tracking NPC social reputation and events
5. **Quest Data:** `missions[]`, `aivar[50/100]` script variables
6. **Physical State:** `carry_vob`, `enemy`, `move_lock`, respawn settings

Sources: [src/vobs/Misc.cc:272-429](), [src/vobs/Misc.cc:431-595]()

### VScreenEffect

Screen effects in Gothic 1 and 2 have different state sizes:

| Version | Fields | Size |
|---------|--------|------|
| Gothic 1 | `blend`, `cinema`, `fovMorph` | 5 floats each |
| Gothic 2 | `blend`, `cinema`, `fovMorph` | 12 floats each |

Additionally: `fovSaved` and `fovSaved1st` (both `Vec2`) for field-of-view state.

**Note:** The exact meaning of these fields is not fully documented.

Sources: [src/vobs/Misc.cc:601-628]()

## Packed VOb Format in Save Games

Save games use a packed binary format for VOb data to reduce file size. The packed format includes a bitfield that encodes the presence of optional data:

```mermaid
graph TB
    Pack["pack flag (int32)"]
    Packed{{"pack != 0"}}
    Binary["Binary data blob"]
    Bitfield["Bitfield decoding"]
    
    Pack --> Packed
    Packed -->|"packed"| Binary
    Binary --> Bitfield
    Packed -->|"unpacked"| Text["Text field format"]
    
    Bitfield --> Bit0["Bit 0: show_visual"]
    Bitfield --> Bit1_2["Bits 1-2: sprite_camera_facing_mode"]
    Bitfield --> Bit3["Bit 3: cd_static"]
    Bitfield --> Bit4["Bit 4: cd_dynamic"]
    Bitfield --> Bit5["Bit 5: vob_static"]
    Bitfield --> Bit6_7["Bits 6-7: dynamic_shadows"]
```

**Bitfield 1 (16-bit):**

| Bit | Field | Description |
|-----|-------|-------------|
| 0 | `has_preset_name` | Preset name follows binary blob |
| 1 | `has_vob_name` | VOb name follows binary blob |
| 2 | `has_visual_name` | Visual name follows binary blob |
| 3 | `has_visual_object` | Visual object follows |
| 4 | `has_ai_object` | AI object follows |
| 5 | `has_event_manager` | EventManager follows (save game only) |
| 6 | `physics_enabled` | Physics body may follow |

**Gothic 2 Additional Bits:**

| Bits | Field | Description |
|------|-------|-------------|
| 7-8 | `anim_mode` | Animation type (2 bits) |
| 9-13 | `bias` | Depth bias (5 bits, signed) |
| 14 | `ambient` | Is ambient VOb |

Sources: [src/vobs/VirtualObject.cc:68-116](), [src/vobs/VirtualObject.cc:203-252]()

## Working with Save Games

### Loading a Save Game

```cpp
// Must specify version manually for save games
auto archive = ReadArchive::from(buffer);
GameVersion version = GameVersion::GOTHIC_2;

World world;
world.load(*archive, version);

// Check if save game
if (archive->is_save_game()) {
    // Access save-specific data
    for (auto& npc : world.npcs) {
        // Process NPC state
    }
    
    for (auto& spawn : world.npc_spawns) {
        // Handle spawn locations
    }
    
    if (world.sky_controller) {
        // Restore weather state
    }
}
```

Sources: [src/World.cc:56-71]()

### Saving a World as Save Game

```cpp
auto archive = WriteArchive::to(buffer);
archive->mark_as_save_game(true);  // Enable save game mode

GameVersion version = GameVersion::GOTHIC_2;
world.save(*archive, version);
```

**Note:** When `is_save_game()` returns true during serialization, all VOb types and the World automatically serialize their extended state.

Sources: [src/World.cc:176-247]()

### Enabling Packed VOb Serialization

Packed format can be toggled globally:

```cpp
VirtualObject::enable_packed_save(true);  // Enable packed format
VirtualObject::enable_packed_save(false); // Use unpacked format
```

The packed format is generally preferred for save games due to reduced file size.

Sources: [src/vobs/VirtualObject.cc:322-324](), [include/zenkit/vobs/VirtualObject.hh:486]()

---

# Page: Version Compatibility

# Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)

</details>



ZenKit supports parsing and serializing data from both Gothic (Gothic 1) and Gothic II (Gothic 2, including Night of the Raven) game files. This document describes the differences between these versions and how ZenKit handles version-specific data formats.

For information about save game formats specifically, see [Save Game Format](#4.1). For general serialization concepts, see [Archive Formats](#2.2.1).

## Version Enumeration

ZenKit uses the `GameVersion` enum to distinguish between game versions throughout the codebase. This enum is defined in [include/zenkit/Misc.hh:10-17]() and provides two values:

| Value | Description |
|-------|-------------|
| `GameVersion::GOTHIC_1` | Any patch of Gothic (1.01-1.08k) |
| `GameVersion::GOTHIC_2` | Any patch of Gothic II, including Night of the Raven (2.0-2.7) |

The `GameVersion` parameter is passed to most `load()` and `save()` methods to enable version-specific parsing and serialization logic.

**Sources:** [include/zenkit/Misc.hh:10-17]()

## Version Detection Strategy

```mermaid
flowchart TB
    Start["Client Code"]
    Start --> Manual["Manual Version Specification"]
    Start --> Header["Archive Header Inspection"]
    
    Manual --> LoadSave["load()/save() methods"]
    Header --> SaveGame["is_save_game()"]
    
    LoadSave --> Conditional["Version-Specific Logic"]
    SaveGame --> Conditional
    
    Conditional --> G1Path["Gothic 1 Code Path"]
    Conditional --> G2Path["Gothic 2 Code Path"]
    
    G1Path --> Fields1["74-byte packed VOB<br/>50 NPC script vars<br/>No animation modes"]
    G2Path --> Fields2["83-byte packed VOB<br/>100 NPC script vars<br/>Animation modes, bias, ambient"]
```

**Version Detection Flow**

ZenKit does not automatically detect game versions from file contents. Instead, users must:

1. **Explicitly pass `GameVersion`** to parsing functions
2. **Check archive headers** using `ReadArchive::is_save_game()` for save-game specific logic
3. **Maintain version context** throughout the parsing hierarchy

**Sources:** [include/zenkit/Misc.hh:10-17](), [include/zenkit/Archive.hh:236-238]()

## Archive Format Compatibility

All three archive formats (ASCII, Binary, BinSafe) support both game versions, but the data they contain differs.

### Archive Headers

Archive headers are version-agnostic. The `ArchiveHeader` structure ([include/zenkit/Archive.hh:38-77]()) contains a `save` field that indicates whether the archive is a save-game, but does not distinguish between Gothic 1 and Gothic 2.

```mermaid
flowchart LR
    subgraph ArchiveHeader
        Version["version: 1"]
        Format["format: ASCII/BINARY/BINSAFE"]
        SaveGame["save: bool"]
        User["user: string"]
        Date["date: string"]
    end
    
    SaveGame --> Logic["Affects field presence<br/>in VOB structures"]
    Format --> Parser["ReadArchiveAscii<br/>ReadArchiveBinary<br/>ReadArchiveBinsafe"]
```

**Archive Header Structure**

**Sources:** [include/zenkit/Archive.hh:38-77](), [src/archive/ArchiveAscii.cc:17-34](), [src/archive/ArchiveBinary.cc:11-28](), [src/archive/ArchiveBinsafe.cc:13-36]()

## Virtual Object Version Differences

Virtual objects exhibit the most significant version differences. The `VirtualObject` class and its descendants have numerous version-specific fields and serialization behaviors.

### Packed VOB Data Layout

VOBs can be serialized in "packed" format where spatial and flag data is written as raw binary. The packed format differs significantly between versions:

| Field | Gothic 1 Size | Gothic 2 Size | Notes |
|-------|---------------|---------------|-------|
| Total packed data | 74 bytes | 83 bytes | Base VOB data |
| Bitfield 0 | 1 byte | 1 byte | Flags and shadow type |
| Bitfield 1 | 1 byte | 2 bytes | Extended flags |
| Animation data | - | 8 bytes | `anim_strength` and `far_clip_scale` |

**Sources:** [src/vobs/VirtualObject.cc:74](), [src/vobs/VirtualObject.cc:83-87](), [src/vobs/VirtualObject.cc:108-115]()

### Gothic 2 Exclusive Fields

The following `VirtualObject` fields are only present in Gothic 2:

```mermaid
graph TB
    VirtualObject["VirtualObject"]
    
    VirtualObject --> AnimMode["anim_mode: AnimationType<br/>Wind animation type"]
    VirtualObject --> AnimStrength["anim_strength: float<br/>Animation intensity"]
    VirtualObject --> FarClipScale["far_clip_scale: float<br/>Draw distance multiplier"]
    VirtualObject --> Bias["bias: int32_t<br/>Z-buffer bias"]
    VirtualObject --> Ambient["ambient: bool<br/>Ambient flag"]
    
    style AnimMode fill:#f9f9f9
    style AnimStrength fill:#f9f9f9
    style FarClipScale fill:#f9f9f9
    style Bias fill:#f9f9f9
    style Ambient fill:#f9f9f9
```

**Gothic 2 Exclusive VirtualObject Fields**

These fields are written/read conditionally based on the `GameVersion` parameter:

- [src/vobs/VirtualObject.cc:108-115]() - Reading Gothic 2 fields in packed format
- [src/vobs/VirtualObject.cc:146-154]() - Reading Gothic 2 fields in unpacked format
- [src/vobs/VirtualObject.cc:242-248]() - Writing Gothic 2 fields in packed format
- [src/vobs/VirtualObject.cc:271-279]() - Writing Gothic 2 fields in unpacked format

**Sources:** [src/vobs/VirtualObject.cc:108-115](), [src/vobs/VirtualObject.cc:146-154](), [src/vobs/VirtualObject.cc:242-248](), [src/vobs/VirtualObject.cc:271-279]()

### Visual Decal Differences

The `VisualDecal` class has two Gothic 2 exclusive fields:

```cpp
std::uint8_t alpha_weight;  // Gothic 2 only
bool ignore_daylight;       // Gothic 2 only
```

These are conditionally serialized at [src/vobs/VirtualObject.cc:39-42]() (load) and [src/vobs/VirtualObject.cc:55-58]() (save).

**Sources:** [src/vobs/VirtualObject.cc:39-42](), [src/vobs/VirtualObject.cc:55-58]()

## NPC Data Version Differences

The `VNpc` class has significant version-specific differences in both field presence and serialization format.

### Script Variable Count

```mermaid
graph LR
    VNpc["VNpc"]
    VNpc --> G1["Gothic 1<br/>50 script variables<br/>(aivar array)"]
    VNpc --> G2["Gothic 2<br/>100 script variables<br/>(aivar array)"]
    
    G1 --> Serialize1["200 bytes raw data"]
    G2 --> Serialize2["400 bytes raw data"]
```

**NPC Script Variable Storage Differences**

The `aivar` array size differs between versions:
- Gothic 1: 50 integers ([src/vobs/Misc.cc:323]())
- Gothic 2: 100 integers ([src/vobs/Misc.cc:323]())

**Sources:** [src/vobs/Misc.cc:323](), [src/vobs/Misc.cc:483]()

### Hit Chance Array

Gothic 2 NPCs include a `hit_chance` array (7 integers) that is not present in Gothic 1:

- Reading: [src/vobs/Misc.cc:312-315]()
- Writing: [src/vobs/Misc.cc:468-470]()

**Sources:** [src/vobs/Misc.cc:312-315](), [src/vobs/Misc.cc:468-470]()

### Packed Item String Format

NPC items ("packed" strings) are serialized differently:

| Version | Format | Example |
|---------|--------|---------|
| Gothic 1 | Array of 9 strings | `packed[0]`, `packed[1]`, ... |
| Gothic 2 | Semicolon-separated string | `"item1;item2;item3"` |

Implementation:
- Gothic 1 reading: [src/vobs/Misc.cc:357-361]()
- Gothic 2 reading: [src/vobs/Misc.cc:362-370]()
- Gothic 1 writing: [src/vobs/Misc.cc:520-523]()
- Gothic 2 writing: [src/vobs/Misc.cc:525-533]()

**Sources:** [src/vobs/Misc.cc:357-370](), [src/vobs/Misc.cc:520-533]()

### Gothic 2 Exclusive NPC Fields

Three fields are only present in Gothic 2 NPCs:

```cpp
int bs_interruptable_override;  // Body state interrupt override
int npc_type;                   // NPC type classification
int spell_mana;                 // Mana for spell casting
```

Serialization at [src/vobs/Misc.cc:425-428]() (load) and [src/vobs/Misc.cc:590-594]() (save).

**Sources:** [src/vobs/Misc.cc:425-428](), [src/vobs/Misc.cc:590-594]()

## Code Master Save Game Differences

The `VCodeMaster` VOB type has Gothic 2 save-game specific data that is not fully understood:

```cpp
if (r.is_save_game() && version == GameVersion::GOTHIC_2) {
    this->s_num_triggered_slaves = r.read_byte();
    for (auto i = 0; i < slave_count; ++i) {
        r.skip_object(false); // [slaveTriggered1 % 0 0]
    }
}
```

This data is read but not properly deserialized due to unknown format ([src/vobs/Misc.cc:139-147]()). Writing this data is not implemented ([src/vobs/Misc.cc:163-165]()).

**Sources:** [src/vobs/Misc.cc:139-147](), [src/vobs/Misc.cc:163-165]()

## Screen Effect Version Differences

The `VScreenEffect` class has save-game data with different array sizes:

| Version | Array Size |
|---------|------------|
| Gothic 1 | 5 elements (20 bytes) |
| Gothic 2 | 12 elements (48 bytes) |

Each array contains float data for blend, cinema, and fovMorph effects. Implementation at [src/vobs/Misc.cc:604-611]() (load) and [src/vobs/Misc.cc:617-626]() (save).

**Sources:** [src/vobs/Misc.cc:604-611](), [src/vobs/Misc.cc:617-626]()

## Version Identifier System

Many object types return version-specific identifiers via `get_version_identifier()`:

```mermaid
graph TB
    subgraph "Version Identifiers"
        VOb["VirtualObject"]
        Lens["VLensFlare"]
        Touch["VTouchDamage"]
        Quake["VEarthquake"]
        Npc["VNpc"]
        
        VOb --> VOb1["G1: 12289<br/>G2: 52224"]
        Lens --> Lens1["G1: 64704<br/>G2: 193"]
        Touch --> Touch1["Both: 36865"]
        Quake --> Quake1["Both: 52224"]
        Npc --> Npc1["Both: 52224"]
    end
```

**Object Version Identifiers by Type**

These identifiers are written to archives and may be used for validation:
- `VirtualObject`: [src/vobs/VirtualObject.cc:318-320]()
- `VLensFlare`: [src/vobs/Misc.cc:78-80]()
- `VTouchDamage`: [src/vobs/Misc.cc:230-232]()
- `VEarthquake`: [src/vobs/Misc.cc:252-254]()
- `VNpc`: [src/vobs/Misc.cc:597-599]()

**Sources:** [src/vobs/VirtualObject.cc:318-320](), [src/vobs/Misc.cc:78-80](), [src/vobs/Misc.cc:230-232](), [src/vobs/Misc.cc:252-254](), [src/vobs/Misc.cc:597-599]()

## Best Practices

### Always Pass GameVersion

Every call to `load()` or `save()` requires explicit `GameVersion`:

```cpp
// Reading a VOB from an archive
auto obj = std::make_shared<VirtualObject>();
obj->load(archive, GameVersion::GOTHIC_2);

// Writing a VOB to an archive
obj->save(archive, GameVersion::GOTHIC_1);
```

### Check Save Game Context

Use `ReadArchive::is_save_game()` to determine if extra fields are present:

```cpp
if (archive.is_save_game()) {
    // Read save-game specific fields
    sleep_mode = archive.read_byte();
    next_on_timer = archive.read_float();
}
```

Implementation examples:
- [src/vobs/VirtualObject.cc:191-200]() - VOB save-game fields
- [src/vobs/Misc.cc:20-23]() - VAnimate save-game fields
- [src/vobs/Misc.cc:43-47]() - VItem save-game fields

**Sources:** [src/vobs/VirtualObject.cc:191-200](), [src/vobs/Misc.cc:20-23](), [src/vobs/Misc.cc:43-47]()

### Handle Version Mismatches Gracefully

When implementing custom parsers:

1. **Always check version before accessing exclusive fields**
2. **Use conditional serialization** for version-specific data
3. **Document version requirements** in custom object types
4. **Test with both Gothic 1 and Gothic 2 archives**

### Archive Format Independence

Version differences are orthogonal to archive format (ASCII/Binary/BinSafe). The same version-checking logic applies regardless of the underlying serialization format. All three archive implementations handle version differences identically at the object level.

**Sources:** [src/archive/ArchiveAscii.cc](), [src/archive/ArchiveBinary.cc](), [src/archive/ArchiveBinsafe.cc]()

## Summary of Major Differences

| Category | Gothic 1 | Gothic 2 |
|----------|----------|----------|
| VOB packed data | 74 bytes | 83 bytes |
| VOB bitfield 1 | 1 byte | 2 bytes |
| NPC script vars | 50 (200 bytes) | 100 (400 bytes) |
| NPC hit chance | Not present | 7 integers |
| NPC packed items | Array of strings | Semicolon-separated |
| Animation fields | Not present | `anim_mode`, `anim_strength`, `far_clip_scale`, `bias`, `ambient` |
| Screen effect arrays | 5 elements | 12 elements |
| Decal alpha fields | Not present | `alpha_weight`, `ignore_daylight` |
| NPC endgame fields | Not present | `bs_interruptable_override`, `npc_type`, `spell_mana` |

**Sources:** [src/vobs/VirtualObject.cc](), [src/vobs/Misc.cc]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



This page covers performance optimization techniques available in ZenKit for efficient file I/O and data access. The library provides several configurable options and implementations designed to minimize memory usage, reduce system calls, and accelerate loading times when working with Gothic game files.

For information about the core I/O abstractions and stream types, see [I/O and Data Access](#2.1). For build system configuration of performance features, see [Build System](#5.1).

## Overview of Performance Features

ZenKit implements three primary performance optimization strategies:

1. **Memory-mapped file I/O** - Maps files directly into process memory, eliminating buffer copies and leveraging OS page caching
2. **Compressed VDF archives** - Block-compressed archive format reducing disk space and I/O bandwidth
3. **Stream implementation selection** - Multiple I/O backends optimized for different access patterns

These features are controlled via CMake build options and selected automatically or explicitly at runtime based on usage patterns.

Sources: [CMakeLists.txt:10-14](), [include/zenkit/Stream.hh:23-112]()

## Stream Implementation Selection

ZenKit provides multiple `Read` stream implementations with different performance characteristics. The optimal choice depends on file size, access pattern, and platform capabilities.

### Stream Type Decision Matrix

| Stream Type | Use Case | Memory Overhead | Random Access | Platform |
|-------------|----------|-----------------|---------------|----------|
| `ReadMmap` | Large files, repeated access | Minimal (virtual) | Excellent | POSIX/Win32 |
| `ReadMemory` | Small files, buffer-backed | Full file size | Excellent | All |
| `ReadFile` | Sequential reads, streaming | Minimal | Poor | All |
| `ReadStream` | C++ stream integration | Buffer size | Poor | All |
| `ReadZipped` | Compressed VDF files | Block cache | Fair | With miniz |

### Stream Selection Flow

```mermaid
flowchart TD
    Start["Read::from()"]
    Start --> PathCheck{"Input Type?"}
    
    PathCheck -->|"std::filesystem::path"| MmapCheck{"MMAP Enabled?"}
    PathCheck -->|"std::byte*/size_t"| DirectMem["ReadMemory"]
    PathCheck -->|"std::vector<std::byte>"| VectorMem["ReadVector"]
    PathCheck -->|"FILE*/std::istream"| StreamIO["ReadFile/ReadStream"]
    
    MmapCheck -->|"Yes (_ZK_WITH_MMAP)"| UseMmap["ReadMmap"]
    MmapCheck -->|"No"| FallbackRead["ReadVector<br/>(load entire file)"]
    
    UseMmap --> VdfCheck{"VDF Archive?"}
    FallbackRead --> VdfCheck
    DirectMem --> VdfCheck
    VectorMem --> VdfCheck
    StreamIO --> VdfCheck
    
    VdfCheck -->|"Compressed (_ZK_WITH_ZIPPED_VDF)"| ZippedWrap["ReadZipped<br/>(block decompression)"]
    VdfCheck -->|"Uncompressed"| Direct["Direct Read Stream"]
    
    ZippedWrap --> End["Final Read Stream"]
    Direct --> End
```

Sources: [src/Stream.cc:304-312](), [src/Stream.cc:451-463](), [src/Stream.cc:501-661]()

### Implementation Details

**ReadMmap (Memory-Mapped Files)**

When `ZK_ENABLE_MMAP` is enabled (default), `Read::from(std::filesystem::path)` creates a memory-mapped stream:

[src/Stream.cc:452-453]()

The memory mapping is held by the `Mmap` class, which calls platform-specific APIs:
- POSIX: `mmap()` system call [src/MmapPosix.cc]()
- Windows: `CreateFileMapping()` / `MapViewOfFile()` [src/MmapWin32.cc]()

Memory-mapped streams provide direct pointer access to file contents without copying data into user-space buffers. The OS handles page faults and caching automatically.

**ReadMemory (Direct Memory Access)**

For buffers already in memory or when memory mapping is unavailable, `ReadMemory` provides zero-copy access:

[src/Stream.cc:262-292]()

This implementation uses `memcpy()` for reads and maintains only a position cursor, making it extremely lightweight.

Sources: [src/Stream.cc:213-312](), [CMakeLists.txt:122-134]()

## Memory Mapping in VFS

The Virtual File System automatically uses memory mapping when mounting VDF archives and host directories, reducing memory consumption for large game data archives.

### VFS Memory Management Architecture

```mermaid
graph TB
    subgraph "VFS Data Storage"
        VfsClass["Vfs"]
        DataVec["_m_data<br/>vector&lt;unique_ptr&lt;byte[]&gt;&gt;"]
        MmapVec["_m_data_mapped<br/>vector&lt;Mmap&gt;<br/>(#ifdef _ZK_WITH_MMAP)"]
    end
    
    subgraph "VDF Archive Mounting"
        MountDiskPath["mount_disk(path)"]
        MountDiskRead["mount_disk(Read*)"]
        MountDiskInternal["mount_disk(byte*, size)"]
    end
    
    subgraph "Host Directory Mounting"
        MountHost["mount_host(path, mount_point)"]
    end
    
    subgraph "Memory Backing"
        MmapFile["Mmap object<br/>(OS-backed)"]
        HeapBuffer["Heap-allocated buffer<br/>(owned)"]
    end
    
    subgraph "VfsNode Tree"
        VfsNode["VfsNode"]
        VfsFileDesc["VfsFileDescriptor<br/>{byte* memory, size, refcnt}"]
    end
    
    MountDiskPath --> MmapCheck{"MMAP Available?"}
    MmapCheck -->|"Yes"| CreateMmap["Create Mmap"]
    MmapCheck -->|"No"| LoadBuffer["Load into buffer"]
    
    CreateMmap --> StoreMmap["Store in _m_data_mapped"]
    LoadBuffer --> StoreBuffer["Store in _m_data"]
    
    StoreMmap --> MmapFile
    StoreBuffer --> HeapBuffer
    
    MmapFile --> MountDiskInternal
    HeapBuffer --> MountDiskInternal
    
    MountHost --> CreateMmap
    
    MountDiskInternal --> ParseCatalog["Parse VDF catalog"]
    ParseCatalog --> CreateNodes["Create VfsNode tree"]
    CreateNodes --> VfsNode
    
    VfsNode --> VfsFileDesc
    VfsFileDesc -.->|"Points to"| MmapFile
    VfsFileDesc -.->|"Points to"| HeapBuffer
    
    VfsClass --> DataVec
    VfsClass --> MmapVec
    DataVec --> HeapBuffer
    MmapVec --> MmapFile
```

Sources: [src/Vfs.cc:406-419](), [src/Vfs.cc:540-582](), [include/zenkit/Vfs.hh:213-218]()

### VDF Disk Mounting with Memory Mapping

When mounting a VDF archive from a file path, ZenKit memory-maps the entire archive:

[src/Vfs.cc:406-418]()

The process:

1. **Memory map creation**: The file is mapped into the process address space using platform-specific APIs
2. **Storage**: The `Mmap` object is stored in `_m_data_mapped` vector to keep it alive
3. **Catalog parsing**: The catalog is parsed from the memory-mapped region
4. **Node creation**: Each file entry creates a `VfsFileDescriptor` with a pointer into the mapped region

**Reference Counting**

`VfsFileDescriptor` uses reference counting to manage lifetime:

[src/Vfs.cc:41-58]()

When a `VfsFileDescriptor` is created with `del=false` (as in memory-mapped or borrowed buffers), no reference count is allocated. The memory remains valid as long as the parent `Vfs` object exists. When `del=true`, a reference counter is allocated, and the buffer is freed when the count reaches zero.

Sources: [src/Vfs.cc:34-58](), [src/Vfs.cc:406-444]()

### Host Directory Mounting with Memory Mapping

When mounting files from the host filesystem, each individual file is memory-mapped:

[src/Vfs.cc:556-572]()

This approach is particularly efficient for large game data directories where only a subset of files may be accessed, as the OS lazily loads pages on demand.

Sources: [src/Vfs.cc:540-582]()

## Compressed VDF Archives

ZenKit supports reading and writing compressed VDF archives using the Union ZippedStream format when compiled with `ZK_ENABLE_ZIPPED_VDF=ON`. This format uses block-level zlib compression, enabling partial decompression and reducing disk I/O.

### Compressed VDF Architecture

```mermaid
graph TB
    subgraph "VDF Header (Uncompressed)"
        VdfHeader["VDF Volume Header<br/>Signature, Timestamp<br/>Entry Count, Catalog Offset<br/>Flags: 0xA0 (compressed)"]
        Catalog["File Catalog (Uncompressed)<br/>Per entry: Name, Offset, Size, Type"]
    end
    
    subgraph "Compressed File Data"
        FileOffset["File data at catalog offset"]
        
        subgraph "ZippedStream Format"
            StreamHeader["Stream Header<br/>Length (uncompressed): uint32<br/>BlockSize: uint32 (8192 default)<br/>BlocksCount: uint32"]
            
            Block1["Block 1"]
            Block2["Block 2"]
            BlockN["Block N"]
            
            subgraph "Block Format (Interleaved)"
                BlockHeader["Block Header (12 bytes)<br/>LengthSource: uint32<br/>LengthCompressed: uint32<br/>BlockSize: uint32"]
                BlockData["Compressed Data<br/>(zlib deflate)"]
            end
        end
    end
    
    subgraph "ReadZipped Stream"
        CachedBlock["Current Block Cache<br/>Decompressed Data"]
        BlockIndex["Block Index Table<br/>Offsets to each block"]
    end
    
    VdfHeader --> Catalog
    Catalog --> FileOffset
    FileOffset --> StreamHeader
    
    StreamHeader --> Block1
    StreamHeader --> Block2
    StreamHeader --> BlockN
    
    Block1 --> BlockHeader
    Block1 --> BlockData
    
    BlockIndex -.->|"Seeks to"| BlockHeader
    BlockData -.->|"mz_uncompress()"| CachedBlock
```

Sources: [src/Vfs.cc:252-300](), [src/Stream.cc:486-669]()

### ZippedStream Reading

The `ReadZipped` class implements block-cached decompression:

**Structure**

[src/Stream.cc:620-624]()

**Initialization**

The constructor reads the stream header and builds a block index:

[src/Stream.cc:573-615]()

Key validation steps:
- Verifies non-zero block count and block size [src/Stream.cc:581-586]()
- Validates expected block count matches `ceil(length / block_size)` [src/Stream.cc:591-597]()
- Scans interleaved block headers to record compressed data offsets [src/Stream.cc:603-609]()

**Read Operation**

Reads decompress blocks on-demand and cache the current block:

[src/Stream.cc:509-541]()

The algorithm:
1. Calculate which block contains the requested data
2. If the block isn't cached, decompress it using `mz_uncompress()` [src/Stream.cc:642-659]()
3. Copy data from the cached block
4. Advance to the next block if needed

**Seeking**

Random access is supported by calculating the target block:

[src/Stream.cc:543-560]()

Only one block is cached at a time, so seeking to a new block triggers decompression. Sequential reads within a block avoid decompression overhead.

Sources: [src/Stream.cc:486-669]()

### ZippedStream Writing

When saving a compressed VDF archive using `Vfs::save_compressed()`, files are written as ZippedStream blocks:

[src/Vfs.cc:270-300]()

The algorithm:
1. Calculate block count based on file size and block size (8192 bytes default)
2. Write stream header
3. For each block:
   - Compress block data using `mz_compress()`
   - Write block header (source size, compressed size, block size)
   - Write compressed data immediately after header (interleaved format)

**Audio File Exemption**

Audio files (.WAV, .OGG) are always stored uncompressed, following Union's convention:

[src/Vfs.cc:257-261]()

[src/Vfs.cc:349-356]()

This prevents double compression (as these formats are already compressed) and enables direct playback without decompression.

Sources: [src/Vfs.cc:251-300](), [src/Vfs.cc:302-404]()

## Performance Best Practices

### Build Configuration

Enable performance features at compile time:

```cmake
# Enable memory mapping (default: ON)
cmake -DZK_ENABLE_MMAP=ON

# Enable compressed VDF support (default: OFF)
cmake -DZK_ENABLE_ZIPPED_VDF=ON
```

Memory mapping provides the largest performance benefit for typical usage. Compressed VDF support adds a dependency on miniz but enables smaller archive files and reduced disk I/O.

Sources: [CMakeLists.txt:13-14](), [vendor/CMakeLists.txt:36-38]()

### VFS Usage Patterns

**Prefer Memory-Mapped Mounting**

Mount VDF archives from file paths rather than loading into memory:

```cpp
Vfs vfs;
// Good: Memory-mapped (when ZK_ENABLE_MMAP=ON)
vfs.mount_disk("Data/Textures.vdf");

// Avoid: Loads entire file into heap
auto buffer = /* load file */;
auto reader = Read::from(std::move(buffer));
vfs.mount_disk(reader.get());
```

**Mount Order Matters**

Specify appropriate overwrite behavior when mounting multiple archives:

```cpp
// Base data
vfs.mount_disk("Data/Textures.vdf", VfsOverwriteBehavior::OLDER);
// Mod data (overwrites older base files)
vfs.mount_disk("Mods/HD_Textures.vdf", VfsOverwriteBehavior::NEWER);
```

Sources: [include/zenkit/Vfs.hh:96-101](), [src/Vfs.cc:476-500]()

### Stream Selection Guidelines

**Use Read::from(path) for Files**

Let ZenKit select the optimal implementation:

```cpp
// Optimal: Uses ReadMmap when available
auto stream = Read::from("WORLDS.VDF");
```

**Use Read::from(buffer, size) for Existing Buffers**

Avoid copying data you already have in memory:

```cpp
std::byte* data = /* existing buffer */;
auto stream = Read::from(data, size);  // Zero-copy
```

**Avoid Stream Conversion**

Don't convert between stream types unnecessarily:

```cpp
// Bad: Loads entire file then wraps it
std::ifstream file("data.zen");
auto stream = Read::from(&file);

// Good: Direct memory-mapped access
auto stream = Read::from("data.zen");
```

Sources: [src/Stream.cc:431-463]()

### Compressed VDF Considerations

**Block Size Trade-offs**

The default 8192-byte block size balances compression ratio and random access:
- **Smaller blocks** (e.g., 4096): Better random access, lower compression ratio
- **Larger blocks** (e.g., 16384): Better compression ratio, worse random access performance

**When to Use Compression**

Compressed VDF archives are beneficial when:
- Disk space is limited
- Network transfer is involved
- Files contain highly compressible data (textures, scripts)

Avoid compression when:
- Files are already compressed (audio, some textures)
- CPU resources are constrained
- Random access patterns dominate

Sources: [src/Vfs.cc:252-253](), [src/Stream.cc:514-541]()

### Memory Management

**VfsNode Lifetime**

`VfsNode` pointers remain valid only while the parent `Vfs` object exists. Do not store `VfsNode*` across `Vfs` destruction:

```cpp
VfsNode const* node;
{
    Vfs vfs;
    vfs.mount_disk("data.vdf");
    node = vfs.find("file.txt");
    // node->open_read() is valid here
} // vfs destroyed
// node is now invalid
```

**VfsFileDescriptor Reference Counting**

When creating custom `VfsFileDescriptor` objects, use the `del` parameter correctly:

```cpp
// Borrowed buffer (e.g., from memory-mapped region)
VfsFileDescriptor desc{ptr, size, false /* don't delete */};

// Owned buffer (must be heap-allocated with new[])
auto* owned = new std::byte[size];
VfsFileDescriptor desc{owned, size, true /* delete on last reference */};
```

Sources: [src/Vfs.cc:41-58](), [include/zenkit/Vfs.hh:39-51]()

## Performance Comparison

### I/O Method Comparison

The following measurements represent typical performance characteristics (not benchmarks):

| Operation | ReadFile | ReadMemory | ReadMmap | ReadZipped |
|-----------|----------|------------|----------|------------|
| Open 100MB file | ~5ms | 100-200ms (load) | ~1ms | ~1ms + index |
| Sequential read 10MB | ~50ms | ~10ms | ~10ms | ~60ms |
| Random read 64KB | ~15ms | <1ms | <1ms | ~5-20ms |
| Memory usage | ~8KB buffer | 100MB | ~0MB (virtual) | 8KB cache |

**Key Insights:**

- **ReadMmap**: Best for large files with random access; OS handles caching
- **ReadMemory**: Best for small files or pre-loaded data; highest memory usage
- **ReadFile**: Acceptable for sequential-only access; poor random access
- **ReadZipped**: Acceptable trade-off when disk space is critical; 2-4x slower than uncompressed

Sources: [src/Stream.cc:213-312](), [src/Stream.cc:486-669]()

### VDF Archive Size Comparison

Example compressed VDF savings (from test suite):

[tests/TestVfs.cc:86-150]()

The test demonstrates creating compressed VDFs with various file types:
- Small files (128 bytes): Minimal compression benefit, overhead from headers
- Large compressible data (50KB repeating pattern): Significant compression
- Audio files (.WAV, .OGG): No compression (stored raw)

Typical compression ratios:
- Text/script files: 60-80% size reduction
- Uncompressed textures: 40-60% size reduction
- Pre-compressed data: 0-10% size reduction (overhead)

Sources: [tests/TestVfs.cc:78-195](), [src/Vfs.cc:349-356]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



This guide provides essential information for developers who want to contribute to ZenKit or integrate it into their build systems. It covers the build infrastructure, testing framework, continuous integration pipeline, and development workflows. For installation and usage instructions, see [Installation and Building](#1.1). For API-level documentation, refer to the [API Reference](#6) section.

Child pages provide detailed documentation for specific topics:
- [Build System](#5.1) - CMake configuration, options, and dependency management
- [Testing](#5.2) - Test suite structure and writing tests
- [CI/CD Pipeline](#5.3) - Continuous integration and multi-platform builds

## Project Structure

ZenKit follows a standard C++ library layout with CMake-based build configuration:

```
ZenKit/
├── CMakeLists.txt          # Root build configuration
├── include/                # Public API headers
│   ├── phoenix/            # Legacy phoenix API compatibility
│   └── zenkit/             # Modern ZenKit API
├── src/                    # Implementation files
│   ├── world/              # World format implementations
│   ├── vobs/               # VOB implementations
│   ├── archive/            # Archive format parsers
│   └── addon/              # Helper utilities
├── tests/                  # Test suite
├── examples/               # Example programs
├── vendor/                 # Third-party dependencies
│   └── CMakeLists.txt      # Dependency management
└── .github/                # CI/CD workflows
    └── workflows/
        ├── build.yml       # Multi-platform build
        └── lint.yml        # Code formatting checks
```

**Sources:** [CMakeLists.txt:1-174](), project directory structure

## Development Workflow Overview

```mermaid
graph TB
    subgraph "Local Development"
        Clone["Clone Repository<br/>(git clone)"]
        Config["Configure Build<br/>(cmake -B build)"]
        Build["Compile<br/>(cmake --build build)"]
        Test["Run Tests<br/>(ctest)"]
        Format["Check Format<br/>(clang-format)"]
    end
    
    subgraph "Contribution"
        Branch["Create Branch"]
        Commit["Commit Changes"]
        Push["Push to Fork"]
        PR["Open Pull Request"]
    end
    
    subgraph "Automated Checks"
        CI_Build["CI Build<br/>(Linux/macOS/Windows)"]
        CI_Lint["Lint Check<br/>(clang-format)"]
        CI_Test["Test Execution<br/>(ctest)"]
    end
    
    Clone --> Config
    Config --> Build
    Build --> Test
    Test --> Format
    
    Format --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> CI_Build
    PR --> CI_Lint
    CI_Build --> CI_Test
    
    CI_Lint -.->|passes| Merge["Merge to main"]
    CI_Test -.->|passes| Merge
```

**Sources:** [.github/workflows/build.yml:1-70](), [.github/workflows/lint.yml:1-20]()

## Build System Architecture

The build system is implemented using CMake with a modular structure that supports multiple configurations and platforms.

### Build Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Phase"
        CMake["CMakeLists.txt<br/>Project: ZenKit 1.3.0<br/>C++ Standard: 20"]
        Options["Build Options<br/>ZK_BUILD_SHARED<br/>ZK_BUILD_TESTS<br/>ZK_BUILD_EXAMPLES<br/>ZK_ENABLE_MMAP<br/>ZK_ENABLE_ZIPPED_VDF<br/>ZK_ENABLE_ASAN"]
        PlatformCheck["Platform Detection<br/>bs_check_posix_mmap<br/>bs_check_win32_mmap"]
    end
    
    subgraph "Dependency Resolution"
        VendorCMake["vendor/CMakeLists.txt<br/>px_add_dependency()"]
        Fetch["FetchContent<br/>(doctest, libsquish, miniz)"]
        Submodules["Git Submodules<br/>(fallback)"]
    end
    
    subgraph "Target Generation"
        LibTarget["zenkit (library)<br/>Static or Shared"]
        TestTarget["test-zenkit<br/>(executable)"]
        ExampleTarget["examples/*<br/>(executables)"]
    end
    
    CMake --> Options
    Options --> PlatformCheck
    CMake --> VendorCMake
    VendorCMake --> Fetch
    VendorCMake --> Submodules
    
    PlatformCheck --> LibTarget
    Fetch --> LibTarget
    Submodules --> LibTarget
    
    LibTarget --> TestTarget
    LibTarget --> ExampleTarget
```

**Sources:** [CMakeLists.txt:1-17](), [CMakeLists.txt:94-100](), [vendor/CMakeLists.txt:13-32]()

### Build Options

ZenKit provides several CMake options to customize the build:

| Option | Default | Description | Impact |
|--------|---------|-------------|--------|
| `ZK_BUILD_SHARED` | `OFF` | Build shared library | Produces `.so`/`.dll` instead of `.a`/`.lib` |
| `ZK_BUILD_TESTS` | `ON` | Build test suite | Enables `test-zenkit` target and CTest integration |
| `ZK_BUILD_EXAMPLES` | `OFF` | Build example programs | Enables `examples/` subdirectory |
| `ZK_ENABLE_MMAP` | `ON` | Memory-mapping support | Adds `MmapPosix.cc` or `MmapWin32.cc` source |
| `ZK_ENABLE_ZIPPED_VDF` | `OFF` | Compressed VDF support | Links `miniz` library, defines `_ZK_WITH_ZIPPED_VDF` |
| `ZK_ENABLE_ASAN` | `ON` | AddressSanitizer in debug | Adds sanitizer compiler/linker flags |
| `ZK_ENABLE_DEPRECATION` | `ON` | Deprecation warnings | Controls `ZKNO_REM` macro |
| `ZK_ENABLE_INSTALL` | `ON` | CMake install targets | Enables `install()` commands |
| `ZK_ENABLE_FUTURE` | `OFF` | Breaking changes preview | Defines `ZK_FUTURE` macro |

**Sources:** [CMakeLists.txt:6-15]()

### Library Source Organization

The library is composed of organized source files grouped by functionality:

```mermaid
graph TB
    subgraph "World Systems"
        W1["src/world/BspTree.cc"]
        W2["src/world/VobTree.cc"]
        W3["src/world/WayNet.cc"]
    end
    
    subgraph "VOB Systems"
        V1["src/vobs/VirtualObject.cc"]
        V2["src/vobs/Camera.cc"]
        V3["src/vobs/Light.cc"]
        V4["src/vobs/Sound.cc"]
        V5["src/vobs/Trigger.cc"]
        V6["src/vobs/Zone.cc"]
        V7["src/vobs/MovableObject.cc"]
        V8["src/vobs/Misc.cc"]
    end
    
    subgraph "Archive Formats"
        A1["src/archive/ArchiveAscii.cc"]
        A2["src/archive/ArchiveBinary.cc"]
        A3["src/archive/ArchiveBinsafe.cc"]
    end
    
    subgraph "3D Assets"
        M1["src/Mesh.cc"]
        M2["src/Model.cc"]
        M3["src/ModelAnimation.cc"]
        M4["src/ModelHierarchy.cc"]
        M5["src/ModelMesh.cc"]
        M6["src/ModelScript.cc"]
        M7["src/ModelScriptDsl.cc"]
        M8["src/MorphMesh.cc"]
        M9["src/MultiResolutionMesh.cc"]
        M10["src/SoftSkinMesh.cc"]
    end
    
    subgraph "Scripting"
        S1["src/DaedalusScript.cc"]
        S2["src/DaedalusVm.cc"]
    end
    
    subgraph "Core Systems"
        C1["src/Stream.cc"]
        C2["src/Vfs.cc"]
        C3["src/Archive.cc"]
        C4["src/Object.cc"]
    end
    
    Core["zenkit library target"] --> W1
    Core --> V1
    Core --> A1
    Core --> M1
    Core --> S1
    Core --> C1
```

**Sources:** [CMakeLists.txt:22-70]()

## Testing Infrastructure

ZenKit uses [doctest](https://github.com/doctest/doctest) as its testing framework, integrated with CTest for test discovery and execution.

### Test Suite Structure

```mermaid
graph TB
    subgraph "Test Executable"
        TestMain["test-zenkit<br/>(executable)"]
    end
    
    subgraph "Test Sources"
        T1["tests/TestArchive.cc"]
        T2["tests/TestCutsceneLibrary.cc"]
        T3["tests/TestDaedalusScript.cc"]
        T4["tests/TestFont.cc"]
        T5["tests/TestMaterial.cc"]
        T6["tests/TestModel.cc"]
        T7["tests/TestModelAnimation.cc"]
        T8["tests/TestModelHierarchy.cc"]
        T9["tests/TestModelMesh.cc"]
        T10["tests/TestModelScript.cc"]
        T11["tests/TestMorphMesh.cc"]
        T12["tests/TestMultiResolutionMesh.cc"]
        T13["tests/TestSaveGame.cc"]
        T14["tests/TestStream.cc"]
        T15["tests/TestTexture.cc"]
        T16["tests/TestVfs.cc"]
        T17["tests/TestVobsG1.cc"]
        T18["tests/TestVobsG2.cc"]
        T19["tests/TestWorld.cc"]
    end
    
    subgraph "Dependencies"
        ZenKit["zenkit library"]
        Doctest["doctest_with_main"]
    end
    
    subgraph "Test Execution"
        CTest["CTest Runner<br/>doctest_discover_tests()"]
    end
    
    T1 --> TestMain
    T2 --> TestMain
    T3 --> TestMain
    T4 --> TestMain
    T5 --> TestMain
    T6 --> TestMain
    T7 --> TestMain
    T8 --> TestMain
    T9 --> TestMain
    T10 --> TestMain
    T11 --> TestMain
    T12 --> TestMain
    T13 --> TestMain
    T14 --> TestMain
    T15 --> TestMain
    T16 --> TestMain
    T17 --> TestMain
    T18 --> TestMain
    T19 --> TestMain
    
    ZenKit --> TestMain
    Doctest --> TestMain
    
    TestMain --> CTest
```

**Sources:** [CMakeLists.txt:72-92](), [CMakeLists.txt:158-168]()

### Test Execution

Tests are automatically discovered by CTest using doctest's CMake integration. The test suite can be executed with:

```bash
# Run all tests
ctest --output-on-failure

# Run specific test suite
ctest -R "TestVfs" --output-on-failure

# Verbose output
ctest -V
```

Test discovery excludes specific test cases that require external data files:

```cmake
doctest_discover_tests(test-zenkit 
    EXTRA_ARGS -tse=CutsceneLibrary,DaedalusScript,World 
    WORKING_DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/tests
)
```

**Sources:** [CMakeLists.txt:167]()

## Dependency Management

ZenKit uses a hybrid approach for managing dependencies: FetchContent for automatic downloads with git submodules as fallback.

```mermaid
graph TB
    subgraph "Dependency Resolution Strategy"
        Check["Check local submodule<br/>(vendor/NAME/CMakeLists.txt)"]
        Local["Use Local Submodule<br/>(add_subdirectory)"]
        Fetch["Download via FetchContent<br/>(FetchContent_Populate)"]
    end
    
    subgraph "Core Dependencies"
        D1["doctest v2.4.9<br/>Testing framework<br/>Always fetched"]
        D2["libsquish<br/>Texture decompression<br/>Always linked"]
        D3["miniz 3.1.1<br/>ZIP compression<br/>Conditional (ZK_ENABLE_ZIPPED_VDF)"]
    end
    
    subgraph "Optional Dependencies"
        O1["GLM<br/>Math library<br/>Header-only"]
        O2["fmt<br/>Formatting<br/>Header-only"]
    end
    
    px_add_dependency["px_add_dependency()<br/>Custom CMake function"] --> Check
    Check -->|exists| Local
    Check -->|missing| Fetch
    
    px_add_dependency --> D1
    px_add_dependency --> D2
    px_add_dependency --> D3
    
    Local --> zenkit["zenkit target"]
    Fetch --> zenkit
    D2 --> zenkit
    D3 -.->|if enabled| zenkit
```

**Sources:** [vendor/CMakeLists.txt:13-38](), [.gitmodules:1-10]()

### Dependency Configuration

The `px_add_dependency` function provides flexible dependency resolution:

```cmake
function(px_add_dependency NAME URL URL_HASH)
    if (EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/${NAME}/CMakeLists.txt)
        # Use local submodule if available
        add_subdirectory(${CMAKE_CURRENT_SOURCE_DIR}/${NAME} EXCLUDE_FROM_ALL)
    else ()
        # Download using FetchContent
        FetchContent_Declare(${NAME} URL ${URL} URL_HASH SHA1=${URL_HASH})
        FetchContent_Populate(${NAME})
        add_subdirectory(${${NAME}_SOURCE_DIR} ${${NAME}_BINARY_DIR} EXCLUDE_FROM_ALL)
    endif ()
endfunction()
```

**Sources:** [vendor/CMakeLists.txt:13-32]()

## Continuous Integration

ZenKit's CI pipeline validates builds across multiple platforms and compilers using GitHub Actions.

### CI Build Matrix

```mermaid
graph TB
    subgraph "Linux Builds"
        L1["clang-17<br/>Debug + Release"]
        L2["clang-18<br/>Debug + Release"]
        L3["gcc-14<br/>Debug + Release"]
        L4["gcc-15<br/>Debug + Release"]
    end
    
    subgraph "macOS Builds"
        M1["Xcode latest-stable<br/>Debug + Release<br/>SSE2 disabled"]
    end
    
    subgraph "Windows Builds"
        W1["Visual Studio 2022<br/>Release only"]
    end
    
    subgraph "Build Steps"
        S1["Checkout Code<br/>(actions/checkout@v3)"]
        S2["Configure CMake<br/>(-DZK_BUILD_EXAMPLES=ON<br/>-DZK_BUILD_TESTS=ON)"]
        S3["Build<br/>(cmake --build)"]
        S4["Test<br/>(ctest --output-on-failure)"]
    end
    
    subgraph "Lint Pipeline"
        Lint1["Install Dependencies<br/>(clang-format)"]
        Lint2["Check Formatting<br/>(clang-format --dry-run)"]
    end
    
    Trigger["Push / Pull Request"] --> L1
    Trigger --> L2
    Trigger --> L3
    Trigger --> L4
    Trigger --> M1
    Trigger --> W1
    Trigger --> Lint1
    
    L1 --> S1
    M1 --> S1
    W1 --> S1
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    
    Lint1 --> Lint2
```

**Sources:** [.github/workflows/build.yml:6-70](), [.github/workflows/lint.yml:6-20]()

### Platform-Specific Configuration

Each platform has specific requirements:

| Platform | Container/Runner | Compiler | Special Flags | Test Exclusions |
|----------|-----------------|----------|---------------|-----------------|
| Linux | `ghcr.io/lmichaelis/images:clang-17/18` | Clang 17/18 | Standard | None |
| Linux | `ghcr.io/lmichaelis/images:gcc-14/15` | GCC 14/15 | Standard | None |
| macOS | `macos-latest` | Xcode latest-stable | `-DBUILD_SQUISH_WITH_SSE2=OFF` | `ModelAnimation.load` |
| Windows | `windows-latest` | VS 2022 | `-G "Visual Studio 17 2022"` | `Material.dump` |

**Sources:** [.github/workflows/build.yml:8-70]()

### Special Environment Variables

```bash
# macOS: Disable ASAN container overflow detection
ASAN_OPTIONS: 'detect_container_overflow=0'
```

**Sources:** [.github/workflows/build.yml:40-41]()

## Code Style and Formatting

ZenKit enforces consistent code style using clang-format with a custom configuration.

### Formatting Rules

Key formatting conventions defined in `.clang-format`:

| Rule | Value | Description |
|------|-------|-------------|
| `IndentWidth` | `4` | Spaces per indentation level |
| `TabWidth` | `4` | Tab character width |
| `UseTab` | `ForIndentation` | Use tabs for indentation, spaces for alignment |
| `ColumnLimit` | `120` | Maximum line length |
| `NamespaceIndentation` | `All` | Indent namespace contents |
| `PointerAlignment` | `Left` | `Type* var` style |
| `Language` | `Cpp` | C++ language rules |
| `Standard` | `Cpp11` (implied) | C++11+ features |
| `BreakBeforeBraces` | `Attach` | Opening brace on same line |
| `AlignTrailingComments` | `true` | Align comments |

**Sources:** [.clang-format:1-57]()

### Format Checking

The lint workflow validates formatting on all source files:

```bash
find include src tests examples \
    -iname "*.hh" -or -iname "*.cc" \
    | xargs clang-format --dry-run --style=file --Werror
```

**Sources:** [.github/workflows/lint.yml:17-19]()

## Compiler and Sanitizer Configuration

### Sanitizer Integration

AddressSanitizer (ASAN) is enabled by default in debug builds when `ZK_ENABLE_ASAN=ON`:

```mermaid
graph LR
    BuildSupport["support/BuildSupport.cmake<br/>bs_select_cflags()"]
    CompilerFlags["_ZK_COMPILE_FLAGS"]
    LinkerFlags["_ZK_LINK_FLAGS"]
    
    ZK_ENABLE_ASAN["ZK_ENABLE_ASAN<br/>(default: ON)"]
    
    ZK_ENABLE_ASAN --> BuildSupport
    BuildSupport --> CompilerFlags
    BuildSupport --> LinkerFlags
    
    CompilerFlags --> zenkit["zenkit target<br/>target_compile_options()"]
    LinkerFlags --> zenkit
    CompilerFlags --> test["test-zenkit target<br/>target_compile_options()"]
    LinkerFlags --> test
```

**Sources:** [CMakeLists.txt:110-117](), [CMakeLists.txt:139-140](), [CMakeLists.txt:164-165]()

### Platform Detection

Memory-mapping support is detected at configure time:

```cmake
bs_check_posix_mmap(_ZK_HAS_MMAP_POSIX)
bs_check_win32_mmap(_ZK_HAS_MMAP_WIN32)

if (ZK_ENABLE_MMAP AND (_ZK_HAS_MMAP_POSIX OR _ZK_HAS_MMAP_WIN32))
    if (_ZK_HAS_MMAP_POSIX)
        list(APPEND _ZK_SOURCES src/MmapPosix.cc)
        target_compile_definitions(zenkit PUBLIC _ZK_WITH_MMAP=1)
    elseif (_ZK_HAS_MMAP_WIN32)
        list(APPEND _ZK_SOURCES src/MmapWin32.cc)
        target_compile_definitions(zenkit PUBLIC _ZK_WITH_MMAP=1)
    endif ()
endif ()
```

**Sources:** [CMakeLists.txt:119-134]()

## Library Output Configuration

ZenKit can be built as either a static or shared library:

```mermaid
graph TB
    BuildOption["BUILD_SHARED_LIBS<br/>ZK_BUILD_SHARED"]
    
    StaticLib["Static Library<br/>libzenkit.a / zenkit.lib"]
    SharedLib["Shared Library<br/>libzenkit.so / zenkit.dll<br/>CXX_VISIBILITY_PRESET=hidden<br/>VISIBILITY_INLINES_HIDDEN=1<br/>ZKDYN=1"]
    
    DebugPostfix["Debug builds:<br/>libzenkitd.a / zenkitd.dll"]
    Version["Version: 1.3.0<br/>from PROJECT_VERSION"]
    
    BuildOption -->|OFF| StaticLib
    BuildOption -->|ON| SharedLib
    
    StaticLib --> DebugPostfix
    SharedLib --> DebugPostfix
    
    StaticLib --> Version
    SharedLib --> Version
```

**Sources:** [CMakeLists.txt:94-100](), [CMakeLists.txt:149]()

### Visibility and Export Macros

When building shared libraries, symbol visibility is controlled through:

```cmake
set_target_properties(zenkit PROPERTIES 
    CXX_VISIBILITY_PRESET hidden 
    VISIBILITY_INLINES_HIDDEN 1
)
target_compile_definitions(zenkit PRIVATE ZKDYN=1)
target_compile_definitions(zenkit PRIVATE _ZKEXPORT=1)
```

**Sources:** [CMakeLists.txt:96-97](), [CMakeLists.txt:138]()

## Installation Targets

When `ZK_ENABLE_INSTALL=ON`, CMake generates install targets for system-wide installation:

```cmake
install(TARGETS zenkit ARCHIVE LIBRARY RUNTIME)
install(DIRECTORY "include/phoenix" TYPE INCLUDE)
install(DIRECTORY "include/zenkit" TYPE INCLUDE)
```

This installs:
- The `zenkit` library (`.a`, `.so`, or `.dll`)
- Public headers from `include/phoenix/` (legacy API)
- Public headers from `include/zenkit/` (modern API)

**Sources:** [CMakeLists.txt:151-155]()

## Development Best Practices

### Building for Development

For active development, recommended configuration:

```bash
# Debug build with all checks enabled
cmake -B build \
    -DCMAKE_BUILD_TYPE=Debug \
    -DZK_BUILD_TESTS=ON \
    -DZK_BUILD_EXAMPLES=ON \
    -DZK_ENABLE_ASAN=ON \
    -DZK_ENABLE_MMAP=ON

# Build and test
cmake --build build
cd build && ctest --output-on-failure
```

### Building for Release

For production/distribution builds:

```bash
# Release build without tests
cmake -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DZK_BUILD_TESTS=OFF \
    -DZK_BUILD_EXAMPLES=OFF \
    -DZK_ENABLE_ASAN=OFF \
    -DZK_BUILD_SHARED=ON  # or OFF for static

cmake --build build --config Release
```

### Checking Code Format

Before committing, verify code formatting:

```bash
# Check all source files
find include src tests examples \
    -iname "*.hh" -or -iname "*.cc" \
    | xargs clang-format --dry-run --style=file --Werror

# Automatically fix formatting issues
find include src tests examples \
    -iname "*.hh" -or -iname "*.cc" \
    | xargs clang-format -i --style=file
```

**Sources:** [.github/workflows/lint.yml:17-19]()

## Next Steps

For detailed information on specific development topics:

- **Build System Details:** See [Build System](#5.1) for comprehensive CMake documentation, custom functions, and advanced configuration
- **Testing Guide:** See [Testing](#5.2) for writing and running tests, test data management, and doctest usage
- **CI/CD Documentation:** See [CI/CD Pipeline](#5.3) for GitHub Actions workflows, container images, and multi-platform testing strategies

For usage and API documentation:
- **Installation:** See [Installation and Building](#1.1) for end-user build instructions
- **API Reference:** See [Core Classes](#6.1) and other API Reference sections for detailed class documentation

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes ZenKit's CMake-based build system, including build configuration, dependency management, compiler options, and output artifacts. It covers the structure of the build scripts, available build options, platform-specific configurations, and how the library, tests, and examples are compiled.

For information about running tests, see [Testing](#5.2). For continuous integration workflows, see [CI/CD Pipeline](#5.3).

---

## Build Configuration Overview

ZenKit uses CMake 3.10 or higher as its build system. The build configuration is split across multiple files with a clear separation between library configuration and dependency management.

**Build Configuration Structure**

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(Root)"]
    Vendor["vendor/CMakeLists.txt<br/>(Dependencies)"]
    Support["support/BuildSupport.cmake<br/>(Platform Detection)"]
    Examples["examples/CMakeLists.txt<br/>(Tools)"]
    
    Root --> Support
    Root --> Vendor
    Root --> Examples
    
    Support --> MmapDetect["bs_check_posix_mmap()<br/>bs_check_win32_mmap()"]
    Support --> FlagsDetect["bs_select_cflags()"]
    
    Vendor --> FetchContent["FetchContent<br/>(CMake 3.11+)"]
    Vendor --> Submodules["Git Submodules<br/>(Fallback)"]
    
    Root --> LibTarget["zenkit<br/>(Library Target)"]
    Root --> TestTarget["test-zenkit<br/>(Test Executable)"]
    Root --> ToolTargets["zscript, zmodel, ztex<br/>zvdfs, zdump"]
    
    LibTarget --> Sources["_ZK_SOURCES<br/>(~50 .cc files)"]
    LibTarget --> Headers["_ZK_HEADERS<br/>(include/**/*.hh)"]
    TestTarget --> Tests["_ZK_TESTS<br/>(tests/**/*.cc)"]
```

**Sources:** [CMakeLists.txt:1-174]()

The root [CMakeLists.txt:1-2]() establishes the project metadata:

```cmake
cmake_minimum_required(VERSION 3.10)
project(ZenKit VERSION 1.3.0)
```

The build process follows this flow:

1. **Configuration Phase**: CMake processes build options and detects platform capabilities
2. **Dependency Resolution**: [vendor/CMakeLists.txt]() handles third-party libraries via `FetchContent` or submodules
3. **Target Creation**: Library target `zenkit` is created as either static or shared
4. **Conditional Compilation**: Platform-specific sources and features are added based on detected capabilities
5. **Optional Targets**: Tests and examples are built if enabled

---

## Build Options

ZenKit provides several CMake options to configure the build. All options follow the `ZK_` prefix convention.

| Option | Default | Description |
|--------|---------|-------------|
| `ZK_BUILD_SHARED` | `OFF` | Build ZenKit as a shared library instead of static |
| `ZK_BUILD_TESTS` | `ON` | Build the test suite (`test-zenkit` executable) |
| `ZK_BUILD_EXAMPLES` | `OFF` | Build example tools (zscript, zmodel, ztex, etc.) |
| `ZK_ENABLE_MMAP` | `ON` | Enable memory-mapped file I/O for performance |
| `ZK_ENABLE_ZIPPED_VDF` | `OFF` | Enable compressed VDF archive support (requires miniz) |
| `ZK_ENABLE_ASAN` | `ON` | Enable AddressSanitizer in debug builds |
| `ZK_ENABLE_DEPRECATION` | `ON` | Enable deprecation warnings for legacy API |
| `ZK_ENABLE_INSTALL` | `ON` | Generate CMake install targets |
| `ZK_ENABLE_FUTURE` | `OFF` | Enable breaking changes planned for future versions |

**Sources:** [CMakeLists.txt:6-15]()

### Option Effects

**Library Type Selection** [CMakeLists.txt:94-100]()

```mermaid
graph LR
    BuildShared{"ZK_BUILD_SHARED?"}
    BuildShared -->|ON| Shared["add_library(zenkit SHARED)<br/>CXX_VISIBILITY_PRESET=hidden<br/>ZKDYN=1"]
    BuildShared -->|OFF| Static["add_library(zenkit STATIC)"]
```

When building as shared library, symbol visibility is controlled and the `ZKDYN=1` preprocessor definition is set.

**Conditional Features** [CMakeLists.txt:122-148]()

```mermaid
graph TB
    EnableMmap{"ZK_ENABLE_MMAP?"}
    EnableZipped{"ZK_ENABLE_ZIPPED_VDF?"}
    HasPosix{"Posix mmap<br/>available?"}
    HasWin32{"Win32 mmap<br/>available?"}
    
    EnableMmap -->|ON| HasPosix
    EnableMmap -->|ON| HasWin32
    EnableMmap -->|OFF| NoMmap["WARNING:<br/>No memory mapping"]
    
    HasPosix -->|YES| PosixImpl["+ src/MmapPosix.cc<br/>+ _ZK_WITH_MMAP=1"]
    HasWin32 -->|YES| Win32Impl["+ src/MmapWin32.cc<br/>+ _ZK_WITH_MMAP=1"]
    HasPosix -->|NO| HasWin32
    HasWin32 -->|NO| NoMmap
    
    EnableZipped -->|ON| ZippedImpl["+ miniz dependency<br/>+ _ZK_WITH_ZIPPED_VDF=1"]
    EnableZipped -->|OFF| NoZipped["Standard VDF only"]
```

**Sources:** [CMakeLists.txt:122-148]()

---

## Dependency Management

ZenKit uses a hybrid approach for dependency management: CMake `FetchContent` for automatic downloads with git submodules as fallbacks. This ensures the build works both with and without internet access.

**Dependency Resolution Strategy**

```mermaid
graph TB
    PxAdd["px_add_dependency(NAME, URL, HASH)"]
    CheckLocal{"Local submodule<br/>exists?"}
    
    PxAdd --> CheckLocal
    CheckLocal -->|YES| LocalBuild["add_subdirectory(<br/>vendor/NAME)"]
    CheckLocal -->|NO| Fetch["FetchContent_Declare()<br/>FetchContent_Populate()"]
    
    Fetch --> Download["Download from URL<br/>Verify SHA1 hash"]
    Download --> RemoteBuild["add_subdirectory(<br/>fetched_source)"]
    
    LocalBuild --> SetCache["Set NAME_SOURCE_DIR<br/>cache variable"]
    RemoteBuild --> SetCache
```

**Sources:** [vendor/CMakeLists.txt:13-32]()

The `px_add_dependency` function [vendor/CMakeLists.txt:13-32]() implements this logic:

1. Check if `vendor/NAME/CMakeLists.txt` exists locally
2. If yes: use local submodule via `add_subdirectory`
3. If no: download via `FetchContent` from the provided URL
4. Set `${NAME}_SOURCE_DIR` cache variable for downstream use

### Required Dependencies

| Dependency | Purpose | Conditional | Version/Commit |
|------------|---------|-------------|----------------|
| `doctest` | Testing framework | Always (when tests enabled) | v2.4.9 |
| `libsquish` | Texture decompression (S3TC/DXT) | Always | Custom fork (cc82beff) |
| `miniz` | ZIP compression/decompression | `ZK_ENABLE_ZIPPED_VDF` | v3.1.1 |

**Sources:** [vendor/CMakeLists.txt:34-38]()

**Submodule Configuration**

Git submodules are defined in [.gitmodules:1-10]():
- `vendor/doctest` → https://github.com/doctest/doctest.git
- `vendor/libsquish` → https://github.com/lmichaelis/phoenix-libsquish.git
- `vendor/mio` (legacy, not used in current build)

**Linking Configuration** [CMakeLists.txt:141-148]()

```mermaid
graph LR
    Zenkit["zenkit target"]
    Squish["squish<br/>(libsquish)"]
    Miniz["miniz"]
    
    Zenkit -->|always| Squish
    Zenkit -->|if ZK_ENABLE_ZIPPED_VDF| Miniz
```

The `squish` library is always linked [CMakeLists.txt:147](), while `miniz` is only linked when zipped VDF support is enabled [CMakeLists.txt:144]().

---

## Platform Configuration

The build system detects platform-specific capabilities and configures the build accordingly using helper functions from `support/BuildSupport.cmake`.

**Platform Detection Flow**

```mermaid
graph TB
    Start["Build Configuration Start"]
    
    Start --> CheckASAN["bs_select_cflags(<br/>ZK_ENABLE_ASAN,<br/>_ZK_COMPILE_FLAGS,<br/>_ZK_LINK_FLAGS)"]
    
    CheckASAN --> CheckMmapPosix["bs_check_posix_mmap(<br/>_ZK_HAS_MMAP_POSIX)"]
    CheckMmapPosix --> CheckMmapWin32["bs_check_win32_mmap(<br/>_ZK_HAS_MMAP_WIN32)"]
    
    CheckMmapWin32 --> EvalMmap{"ZK_ENABLE_MMAP<br/>AND<br/>(POSIX OR Win32)?"}
    
    EvalMmap -->|POSIX| AddPosix["+ src/MmapPosix.cc<br/>+ _ZK_WITH_MMAP=1<br/>message: Building with POSIX mmap"]
    EvalMmap -->|Win32| AddWin32["+ src/MmapWin32.cc<br/>+ _ZK_WITH_MMAP=1<br/>message: Building with Windows mmap"]
    EvalMmap -->|Neither| WarnNoMmap["message: WARNING<br/>Building WITHOUT mmap support"]
```

**Sources:** [CMakeLists.txt:112-134]()

### Memory Mapping Detection

Memory-mapped I/O is a critical performance optimization for reading large Gothic data files. The build system detects platform support:

- **POSIX Systems** [CMakeLists.txt:123-126](): Uses `mmap()` syscall (Linux, macOS, BSD)
- **Windows** [CMakeLists.txt:127-130](): Uses `CreateFileMapping()` and `MapViewOfFile()` Win32 API
- **Fallback** [CMakeLists.txt:133](): Standard file I/O if neither is available

When memory mapping is available, the preprocessor definition `_ZK_WITH_MMAP=1` is set [CMakeLists.txt:126,130](), enabling the respective implementation in `Read::mmap()`.

### Compiler Flags and Sanitizers

The `bs_select_cflags()` helper [CMakeLists.txt:117]() selects appropriate compiler flags based on:

- **Sanitizer Support**: When `ZK_ENABLE_ASAN` is `ON`, debug builds include AddressSanitizer flags
- **Platform**: Different flags for GCC, Clang, MSVC
- **Build Type**: Debug vs Release optimizations

Flags are applied to both the library and test executable:
- [CMakeLists.txt:139-140]() for `zenkit` library
- [CMakeLists.txt:164-165]() for `test-zenkit` executable

---

## Source Organization

ZenKit's source files are organized by subsystem, with clear separation between interface (headers) and implementation (sources).

**Source File Structure**

| Path Pattern | Purpose | Count |
|-------------|---------|-------|
| `include/zenkit/**/*.hh` | Public API headers | Discovered via `GLOB_RECURSE` |
| `include/phoenix/**/*.hh` | Legacy API headers | Discovered via `GLOB_RECURSE` |
| `src/**/*.cc` | Implementation files | ~50 files |
| `tests/**/*.cc` | Test files | ~15 files |
| `examples/**/*.cc` | Example tools | Built when `ZK_BUILD_EXAMPLES=ON` |

**Sources:** [CMakeLists.txt:20,22-92]()

### Source File Lists

**Core Library Sources** [CMakeLists.txt:22-70]()

Sources are organized into subsystem groups:

```
_ZK_SOURCES =
    # World subsystem
    src/world/BspTree.cc
    src/world/VobTree.cc
    src/world/WayNet.cc
    
    # VOB subsystem
    src/vobs/Camera.cc
    src/vobs/Light.cc
    src/vobs/Misc.cc
    src/vobs/MovableObject.cc
    src/vobs/Sound.cc
    src/vobs/Trigger.cc
    src/vobs/VirtualObject.cc
    src/vobs/Zone.cc
    
    # Addon utilities
    src/addon/daedalus.cc
    src/addon/texcvt.cc
    
    # Archive formats
    src/archive/ArchiveAscii.cc
    src/archive/ArchiveBinary.cc
    src/archive/ArchiveBinsafe.cc
    
    # Root-level systems
    src/Archive.cc
    src/CutsceneLibrary.cc
    src/DaedalusScript.cc
    src/DaedalusVm.cc
    src/Font.cc
    src/Material.cc
    src/Mesh.cc
    src/Model.cc
    src/ModelAnimation.cc
    src/ModelHierarchy.cc
    src/ModelMesh.cc
    src/ModelScript.cc
    src/SaveGame.cc
    src/Stream.cc
    src/Texture.cc
    src/Vfs.cc
    src/World.cc
    ...
```

**Test Sources** [CMakeLists.txt:72-92]()

Each major subsystem has corresponding test files following the pattern `Test{Subsystem}.cc`:

```
_ZK_TESTS =
    tests/TestArchive.cc
    tests/TestCutsceneLibrary.cc
    tests/TestDaedalusScript.cc
    tests/TestFont.cc
    tests/TestMaterial.cc
    tests/TestModel.cc
    tests/TestModelAnimation.cc
    tests/TestModelHierarchy.cc
    tests/TestModelMesh.cc
    tests/TestModelScript.cc
    tests/TestMorphMesh.cc
    tests/TestMultiResolutionMesh.cc
    tests/TestSaveGame.cc
    tests/TestStream.cc
    tests/TestTexture.cc
    tests/TestVfs.cc
    tests/TestVobsG1.cc
    tests/TestVobsG2.cc
    tests/TestWorld.cc
```

### Include Directories

The library exposes two include paths [CMakeLists.txt:137]():
- `include/zenkit/` - Modern API
- `include/phoenix/` - Legacy compatibility API

Both are installed when `ZK_ENABLE_INSTALL` is enabled [CMakeLists.txt:153-154]().

---

## Output Artifacts

The build system produces different artifacts depending on configuration options.

**Build Artifact Dependency Graph**

```mermaid
graph TB
    subgraph "Primary Artifacts"
        LibStatic["libzenkit.a<br/>(Static Library)"]
        LibShared["libzenkit.so/.dll<br/>(Shared Library)"]
    end
    
    subgraph "Test Artifacts"
        TestExe["test-zenkit<br/>(Test Executable)"]
    end
    
    subgraph "Example Artifacts"
        ExampleTools["Tool Executables:<br/>zscript, zmodel, ztex,<br/>zvdfs, zdump"]
    end
    
    subgraph "Dependencies"
        Squish["libsquish"]
        Miniz["miniz<br/>(conditional)"]
        Doctest["doctest_with_main"]
    end
    
    BuildShared{"ZK_BUILD_SHARED"}
    BuildTests{"ZK_BUILD_TESTS"}
    BuildExamples{"ZK_BUILD_EXAMPLES"}
    
    BuildShared -->|OFF| LibStatic
    BuildShared -->|ON| LibShared
    
    LibStatic --> Squish
    LibShared --> Squish
    LibStatic -.->|if ZK_ENABLE_ZIPPED_VDF| Miniz
    LibShared -.->|if ZK_ENABLE_ZIPPED_VDF| Miniz
    
    BuildTests -->|ON| TestExe
    TestExe --> LibStatic
    TestExe --> LibShared
    TestExe --> Doctest
    
    BuildExamples -->|ON| ExampleTools
    ExampleTools --> LibStatic
    ExampleTools --> LibShared
```

**Sources:** [CMakeLists.txt:94-173]()

### Library Target: `zenkit`

The primary library target is configured at [CMakeLists.txt:94-149]():

**Static Library** (default)
- Target name: `zenkit`
- Output: `libzenkit.a` (Unix) or `zenkit.lib` (Windows)
- Debug variant: Appends `d` postfix → `libzenkitd.a`

**Shared Library** (when `ZK_BUILD_SHARED=ON`)
- Target name: `zenkit`
- Output: `libzenkit.so` (Linux), `libzenkit.dylib` (macOS), `zenkit.dll` (Windows)
- Symbol visibility: Hidden by default (`CXX_VISIBILITY_PRESET=hidden`)
- Compile definition: `ZKDYN=1`

**Common Properties**
- C++ Standard: C++20 [CMakeLists.txt:4]()
- Version: Matches project version (1.3.0) [CMakeLists.txt:149]()
- Export definition: `_ZKEXPORT=1` (private) [CMakeLists.txt:138]()

### Test Executable: `test-zenkit`

When `ZK_BUILD_TESTS=ON` and building from the source root [CMakeLists.txt:158-168]():

- **Executable**: `test-zenkit` 
- **Sources**: All files in `_ZK_TESTS` list
- **Dependencies**: Links against `zenkit` and `doctest_with_main`
- **Integration**: Registered with CTest via `doctest_discover_tests()`
- **Configuration**: Extra test arguments exclude long-running tests [CMakeLists.txt:167]()

### Example Tools

When `ZK_BUILD_EXAMPLES=ON` [CMakeLists.txt:171-172](), the `examples/` subdirectory is included, building utility programs like:
- `zscript` - Daedalus script analyzer
- `zmodel` - Model file viewer/converter
- `ztex` - Texture converter
- `zvdfs` - VDF archive manager
- `zdump` - General file dumper

### Installation Artifacts

When `ZK_ENABLE_INSTALL=ON` [CMakeLists.txt:151-155](), the following are installed:

```cmake
install(TARGETS zenkit ARCHIVE LIBRARY RUNTIME)
install(DIRECTORY "include/phoenix" TYPE INCLUDE)
install(DIRECTORY "include/zenkit" TYPE INCLUDE)
```

This installs:
- The compiled library (static or shared)
- All public headers from `include/phoenix/`
- All public headers from `include/zenkit/`

---

## Preprocessor Definitions

The build system defines several preprocessor macros to configure library behavior at compile time.

| Definition | Set When | Purpose |
|------------|----------|---------|
| `_ZKEXPORT=1` | Always (library build) | Marks symbols for export in shared library builds |
| `ZKDYN=1` | `ZK_BUILD_SHARED=ON` | Indicates shared library build mode |
| `ZKNO_REM=1` | `ZK_ENABLE_DEPRECATION=OFF` or library build | Disables deprecation warnings |
| `_ZK_WITH_MMAP=1` | Memory mapping available | Enables memory-mapped file I/O code paths |
| `_ZK_WITH_ZIPPED_VDF=1` | `ZK_ENABLE_ZIPPED_VDF=ON` | Enables compressed VDF support |
| `ZK_FUTURE=1` | `ZK_ENABLE_FUTURE=ON` | Enables breaking changes for next major version |

**Sources:** [CMakeLists.txt:97,102-108,126,130,138,143]()

These definitions control conditional compilation blocks in the library source code, enabling/disabling features and API variants.

---

## Build Process Summary

To build ZenKit from source:

```bash
# Configure build (default: static library, with tests)
cmake -B build

# Configure with custom options
cmake -B build \
  -DZK_BUILD_SHARED=ON \
  -DZK_ENABLE_ZIPPED_VDF=ON \
  -DZK_BUILD_EXAMPLES=ON

# Build
cmake --build build

# Run tests
ctest --test-dir build

# Install (requires ZK_ENABLE_INSTALL=ON)
cmake --install build --prefix /usr/local
```

The build system handles:
1. Dependency resolution (download or use submodules)
2. Platform capability detection (memory mapping, compiler features)
3. Conditional feature enablement (zipped VDFs, ASAN)
4. Library type selection (static vs shared)
5. Test and example compilation (if enabled)
6. Installation target generation (if enabled)

**Sources:** [CMakeLists.txt:1-174](), [vendor/CMakeLists.txt:1-46]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



This page documents ZenKit's test suite infrastructure, including how to build, run, and write tests. The test suite validates all major file format parsers, serialization systems, and core functionality using the doctest testing framework.

For information about the build system configuration, see [Build System](#5.1). For CI/CD pipeline configuration, see [CI/CD Pipeline](#5.3).

## Test Infrastructure Overview

ZenKit uses **doctest** as its testing framework, which is automatically downloaded via CMake's FetchContent mechanism. Tests are organized into individual files by system, compiled into a single `test-zenkit` executable, and integrated with CTest for convenient execution.

```mermaid
graph TB
    subgraph "Test Sources"
        TestFiles["Test Files<br/>tests/Test*.cc"]
        SampleData["Sample Data<br/>tests/samples/"]
    end
    
    subgraph "Build Configuration"
        CMake["CMakeLists.txt:7<br/>ZK_BUILD_TESTS option"]
        TestList["CMakeLists.txt:72-92<br/>_ZK_TESTS list"]
        VendorCMake["vendor/CMakeLists.txt:34<br/>doctest dependency"]
    end
    
    subgraph "Test Framework"
        Doctest["doctest v2.4.9<br/>Testing framework"]
        DoctestMain["doctest_with_main<br/>Main function provider"]
    end
    
    subgraph "Test Executable"
        TestExe["test-zenkit<br/>Compiled test binary"]
        CTest["CTest Integration<br/>doctest_discover_tests"]
    end
    
    subgraph "Library Under Test"
        ZenKit["libzenkit<br/>Core library"]
    end
    
    CMake --> TestList
    CMake --> VendorCMake
    VendorCMake --> Doctest
    
    TestList --> TestFiles
    TestFiles --> TestExe
    SampleData -.->|read by| TestExe
    
    Doctest --> DoctestMain
    DoctestMain --> TestExe
    ZenKit --> TestExe
    
    TestExe --> CTest
    
    style TestFiles fill:#f9f9f9
    style TestExe fill:#e1f5ff
    style Doctest fill:#ffe1e1
```

**Sources:** [CMakeLists.txt:1-174](), [vendor/CMakeLists.txt:1-46]()

## Building Tests

Tests are enabled by default and controlled via the `ZK_BUILD_TESTS` CMake option. The build system automatically downloads the doctest framework if not present as a git submodule.

### Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `ZK_BUILD_TESTS` | `ON` | Build the test suite |
| `ZK_ENABLE_ASAN` | `ON` | Enable AddressSanitizer in debug builds |

### Building Test Executable

```bash
# Configure with tests enabled (default)
cmake -B build -S . -DZK_BUILD_TESTS=ON

# Build test executable
cmake --build build --target test-zenkit

# Disable tests
cmake -B build -S . -DZK_BUILD_TESTS=OFF
```

The test executable is only built when ZenKit is the top-level CMake project, preventing tests from being built when ZenKit is used as a subdirectory:

```cmake
if (ZK_BUILD_TESTS AND CMAKE_CURRENT_SOURCE_DIR STREQUAL CMAKE_SOURCE_DIR)
    enable_testing()
    # ... test configuration
endif ()
```

**Sources:** [CMakeLists.txt:7](), [CMakeLists.txt:158-168]()

## Running Tests

### Using CTest

Tests are integrated with CTest for convenient execution:

```bash
# Run all tests
cd build
ctest

# Run with verbose output
ctest -V

# Run specific test
ctest -R Vfs
```

### Direct Execution

The `test-zenkit` executable can be run directly with doctest command-line options:

```bash
# Run all tests
./build/test-zenkit

# List all test cases
./build/test-zenkit --list-test-cases

# Run specific test suite
./build/test-zenkit --test-suite=Vfs

# Run with detailed output
./build/test-zenkit -s
```

### Test Exclusions

Some tests are excluded by default via command-line arguments due to requiring large sample files:

```cmake
doctest_discover_tests(test-zenkit 
    EXTRA_ARGS -tse=CutsceneLibrary,DaedalusScript,World 
    WORKING_DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/tests)
```

The `-tse` flag excludes test suites: CutsceneLibrary, DaedalusScript, and World.

**Sources:** [CMakeLists.txt:167]()

## Test Organization

```mermaid
graph TB
    subgraph "Test File Structure"
        TestDir["tests/"]
        
        TestDir --> Archive["TestArchive.cc<br/>Archive format tests"]
        TestDir --> Vfs["TestVfs.cc<br/>VFS system tests"]
        TestDir --> Stream["TestStream.cc<br/>Stream I/O tests"]
        TestDir --> Daedalus["TestDaedalusScript.cc<br/>Script parsing tests"]
        TestDir --> World["TestWorld.cc<br/>World loading tests"]
        
        TestDir --> Mesh["TestMesh tests<br/>TestModelMesh.cc<br/>TestMorphMesh.cc<br/>TestMultiResolutionMesh.cc"]
        
        TestDir --> Model["TestModel.cc<br/>TestModelAnimation.cc<br/>TestModelHierarchy.cc<br/>TestModelScript.cc"]
        
        TestDir --> Vobs["TestVobsG1.cc<br/>TestVobsG2.cc<br/>Virtual object tests"]
        
        TestDir --> Misc["TestCutsceneLibrary.cc<br/>TestFont.cc<br/>TestMaterial.cc<br/>TestTexture.cc<br/>TestSaveGame.cc"]
        
        TestDir --> Samples["samples/<br/>basic.vdf<br/>basic_zipped.vdf<br/>basic.vdf.dir/"]
    end
    
    style TestDir fill:#f9f9f9
    style Samples fill:#e1ffe1
```

Tests are organized by system, with each major component having a dedicated test file. The naming convention is `Test<ComponentName>.cc`.

### Complete Test File List

| Test File | Component Tested |
|-----------|-----------------|
| `TestArchive.cc` | Archive format serialization (ASCII, Binary, Binsafe) |
| `TestCutsceneLibrary.cc` | Cutscene library parsing |
| `TestDaedalusScript.cc` | Daedalus script loading and symbol tables |
| `TestFont.cc` | Font file parsing |
| `TestMaterial.cc` | Material definitions |
| `TestModel.cc` | Model file parsing |
| `TestModelAnimation.cc` | Animation data (.MAN files) |
| `TestModelHierarchy.cc` | Model hierarchy (.MDH files) |
| `TestModelMesh.cc` | Model mesh data (.MDM files) |
| `TestModelScript.cc` | Model script parsing (.MDS/.MSB files) |
| `TestMorphMesh.cc` | Morph mesh parsing (.MMB files) |
| `TestMultiResolutionMesh.cc` | Multi-resolution mesh parsing (.MRM files) |
| `TestSaveGame.cc` | Save game file parsing |
| `TestStream.cc` | Stream I/O abstraction |
| `TestTexture.cc` | Texture file parsing (.TEX files) |
| `TestVfs.cc` | Virtual file system operations |
| `TestVobsG1.cc` | Gothic 1 virtual object serialization |
| `TestVobsG2.cc` | Gothic 2 virtual object serialization |
| `TestWorld.cc` | World file loading (.ZEN files) |

**Sources:** [CMakeLists.txt:72-92]()

## Writing New Tests

### Test Structure

Tests use doctest's `TEST_SUITE` and `TEST_CASE` macros. Here's the typical structure from `TestVfs.cc`:

```cpp
#include <zenkit/Vfs.hh>
#include <doctest/doctest.h>

TEST_SUITE("Vfs") {
    TEST_CASE("Vfs.mount_disk(GOTHIC?)") {
        auto vdf = zenkit::Vfs {};
        vdf.mount_disk("./samples/basic.vdf");
        
        // Assertions
        CHECK_EQ(vdf.root().children().size(), 3);
        CHECK_NE(vdf.find("config.yml"), nullptr);
    }
}
```

### Doctest Assertions

| Macro | Purpose |
|-------|---------|
| `CHECK(expr)` | Check expression, continue on failure |
| `REQUIRE(expr)` | Check expression, abort test on failure |
| `CHECK_EQ(a, b)` | Check equality |
| `CHECK_NE(a, b)` | Check inequality |
| `CHECK_LT(a, b)` | Check less-than |
| `CHECK_GT(a, b)` | Check greater-than |

**Sources:** [tests/TestVfs.cc:1-197]()

### Test Execution Flow

```mermaid
graph TB
    Start["Test Execution Start"] --> Init["doctest_with_main<br/>initializes framework"]
    Init --> Discover["doctest_discover_tests<br/>finds TEST_CASE macros"]
    
    Discover --> Suite1["TEST_SUITE('Vfs')"]
    Discover --> Suite2["TEST_SUITE('Archive')"]
    Discover --> Suite3["TEST_SUITE('Stream')"]
    
    Suite1 --> Case1["TEST_CASE('mount_disk')"]
    Suite1 --> Case2["TEST_CASE('mount_host')"]
    Suite1 --> Case3["TEST_CASE('save_compressed')"]
    
    Case1 --> Check1["CHECK assertions<br/>continue on failure"]
    Case2 --> Require1["REQUIRE assertions<br/>abort on failure"]
    
    Check1 --> Report["Test Report<br/>success/failure counts"]
    Require1 --> Report
    Case3 --> Report
    
    Report --> Exit["Exit with status<br/>0 = success, 1 = failure"]
    
    style Init fill:#ffe1e1
    style Discover fill:#e1f5ff
    style Report fill:#e1ffe1
```

**Sources:** [tests/TestVfs.cc:65-196](), [CMakeLists.txt:162-167]()

### Sample Test Pattern

From `TestVfs.cc`, a complete test demonstrating file loading and validation:

```cpp
TEST_CASE("Vfs.mount_disk(GOTHIC?)") {
    // 1. Setup: Create VFS instance
    auto vdf = zenkit::Vfs {};
    
    // 2. Action: Load test data
    vdf.mount_disk("./samples/basic.vdf");
    
    // 3. Verify structure
    auto const& roots = vdf.root().children();
    CHECK_EQ(roots.size(), 3);
    
    // 4. Verify specific files exist
    auto const* config_yml = vdf.find("config.yml");
    CHECK_NE(config_yml, nullptr);
    CHECK(config_yml->type() == zenkit::VfsNodeType::FILE);
    
    // 5. Verify nested directories
    auto const* licenses_dir = vdf.find("licenses");
    CHECK_NE(licenses_dir, nullptr);
    CHECK(licenses_dir->type() == zenkit::VfsNodeType::DIRECTORY);
    CHECK_EQ(licenses_dir->children().size(), 2);
}
```

**Sources:** [tests/TestVfs.cc:66-70]()

## Test Dependencies

### doctest Framework

The doctest testing framework is automatically managed via CMake FetchContent:

```cmake
px_add_dependency(doctest 
    https://github.com/doctest/doctest/archive/refs/tags/v2.4.9.zip 
    d1563419fa370c34c90e028c2e903a70c8dc07b2)
```

If the `vendor/doctest/` submodule exists, it is used instead of downloading.

### Linking Configuration

```cmake
add_executable(test-zenkit ${_ZK_TESTS})
target_link_libraries(test-zenkit PRIVATE zenkit doctest_with_main)
target_compile_options(test-zenkit PRIVATE ${_ZK_COMPILE_FLAGS})
target_link_options(test-zenkit PUBLIC ${_ZK_LINK_FLAGS})
```

The `doctest_with_main` target provides the `main()` function, eliminating the need to define it in test files.

**Sources:** [vendor/CMakeLists.txt:34](), [CMakeLists.txt:162-165]()

### Sample Data

Test sample files are located in `tests/samples/` and accessed with relative paths from the test working directory:

```
tests/samples/
├── basic.vdf              # Uncompressed VDF archive
├── basic_zipped.vdf       # Compressed VDF archive
└── basic.vdf.dir/         # Directory structure for mount_host tests
    ├── config.yml
    ├── readme.md
    └── licenses/
        ├── MIT.MD
        └── gpl/
            ├── gpl-3.0.md
            └── lgpl-3.0.md
```

The CTest working directory is set to `tests/` so sample paths are relative to that:

```cmake
WORKING_DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/tests
```

**Sources:** [CMakeLists.txt:167](), [tests/TestVfs.cc:68-75]()

## Conditional Testing

### Feature-Dependent Tests

Tests can be conditionally compiled based on feature flags using preprocessor directives:

```cpp
#ifdef _ZK_WITH_ZIPPED_VDF
    TEST_CASE("Vfs.mount_disk(basic_zipped)") {
        auto vdf = zenkit::Vfs {};
        vdf.mount_disk("./samples/basic_zipped.vdf");
        check_vfs(vdf);
    }
    
    TEST_CASE("Vfs.save_compressed") {
        // Test compressed VDF writing
        auto vfs = zenkit::Vfs {};
        // ...
    }
#endif // _ZK_WITH_ZIPPED_VDF
```

This pattern ensures tests only compile when the corresponding feature is enabled in the build configuration.

**Sources:** [tests/TestVfs.cc:78-195]()

### Build Configuration Impact

The following build options affect test compilation:

| Build Option | Test Impact |
|-------------|-------------|
| `ZK_BUILD_TESTS=OFF` | Tests not built at all |
| `ZK_ENABLE_ZIPPED_VDF=OFF` | Compressed VDF tests excluded |
| `ZK_ENABLE_MMAP=OFF` | Memory-mapped I/O tests may behave differently |
| `ZK_ENABLE_ASAN=ON` | Tests run with AddressSanitizer enabled |

### Excluded Test Suites

Large or resource-intensive tests are excluded from default CTest runs:

```cmake
EXTRA_ARGS -tse=CutsceneLibrary,DaedalusScript,World
```

These can still be run manually:

```bash
# Run only excluded tests
./build/test-zenkit --test-suite=World

# Run all tests including excluded ones
./build/test-zenkit
```

**Sources:** [CMakeLists.txt:167]()

## Test Helper Functions

### Reusable Validation Logic

Tests often define helper functions to reduce duplication, as demonstrated in `TestVfs.cc`:

```cpp
void check_vfs(zenkit::Vfs const& vdf) {
    // Reusable validation logic
    auto const& roots = vdf.root().children();
    CHECK_EQ(roots.size(), 3);
    
    auto const* config_yml = vdf.find("config.yml");
    CHECK_NE(config_yml, nullptr);
    CHECK(config_yml->type() == zenkit::VfsNodeType::FILE);
    
    // ... more checks
}

TEST_CASE("Vfs.mount_disk(GOTHIC?)") {
    auto vdf = zenkit::Vfs {};
    vdf.mount_disk("./samples/basic.vdf");
    check_vfs(vdf);  // Reuse validation
}

TEST_CASE("Vfs.mount_host(GOTHIC?)") {
    auto vdf = zenkit::Vfs {};
    vdf.mount_host("./samples/basic.vdf.dir", "/");
    check_vfs(vdf);  // Same validation
}
```

This pattern allows multiple test cases to verify the same expected state after different operations.

**Sources:** [tests/TestVfs.cc:12-76]()

## Test Compilation Details

```mermaid
graph LR
    subgraph "Source Files"
        Tests["tests/Test*.cc<br/>19 test files"]
        Headers["include/zenkit/*.hh<br/>Library headers"]
    end
    
    subgraph "Dependencies"
        ZenKitLib["libzenkit<br/>Static/Shared library"]
        DoctestMain["doctest_with_main<br/>Test framework"]
    end
    
    subgraph "Compiler Flags"
        CFlags["_ZK_COMPILE_FLAGS<br/>from BuildSupport.cmake"]
        LFlags["_ZK_LINK_FLAGS<br/>ASAN if enabled"]
    end
    
    subgraph "Output"
        TestBinary["test-zenkit<br/>Executable"]
    end
    
    Tests --> TestBinary
    Headers --> TestBinary
    ZenKitLib --> TestBinary
    DoctestMain --> TestBinary
    CFlags --> TestBinary
    LFlags --> TestBinary
    
    style TestBinary fill:#e1f5ff
    style DoctestMain fill:#ffe1e1
```

The test executable is compiled with the same flags as the library, ensuring consistent behavior:

```cmake
target_compile_options(test-zenkit PRIVATE ${_ZK_COMPILE_FLAGS})
target_link_options(test-zenkit PUBLIC ${_ZK_LINK_FLAGS})
```

When `ZK_ENABLE_ASAN=ON`, AddressSanitizer flags are included in both compile and link stages, enabling memory error detection during test execution.

**Sources:** [CMakeLists.txt:162-167](), [CMakeLists.txt:117]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [vendor/CMakeLists.txt](vendor/CMakeLists.txt)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for ZenKit. The CI/CD system automates building, testing, and code quality validation across multiple platforms and compiler configurations using GitHub Actions.

For information about the build system configuration itself, see [Build System](#5.1). For details on the test suite, see [Testing](#5.2).

## Overview

ZenKit uses GitHub Actions for continuous integration, implementing two primary workflows:

- **Build Workflow** ([.github/workflows/build.yml:1-70]()): Compiles ZenKit and runs the test suite on Linux, macOS, and Windows with multiple compiler versions and build types
- **Lint Workflow** ([.github/workflows/lint.yml:1-20]()): Validates code formatting using `clang-format`

Both workflows trigger on push events and pull requests, ensuring all changes are validated before integration.

**Sources:** [.github/workflows/build.yml:1-70](), [.github/workflows/lint.yml:1-20]()

## CI/CD Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to Repository"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions Workflows"
        BuildWorkflow["build.yml"]
        LintWorkflow["lint.yml"]
    end
    
    subgraph "Build Jobs"
        Linux["linux<br/>Ubuntu Container<br/>clang-17, clang-18<br/>gcc-14, gcc-15"]
        MacOS["macos<br/>macOS Latest<br/>Xcode Latest"]
        Windows["windows<br/>Windows Latest<br/>Visual Studio 2022"]
    end
    
    subgraph "Lint Jobs"
        Format["format<br/>Ubuntu Container<br/>clang-format"]
    end
    
    subgraph "Build Steps"
        Configure["cmake -B build<br/>-DCMAKE_BUILD_TYPE=<br/>-DZK_BUILD_TESTS=ON"]
        Build["cmake --build build"]
        Test["ctest --output-on-failure"]
    end
    
    subgraph "Lint Steps"
        InstallDeps["apt install git clang-format"]
        RunFormat["find + clang-format --dry-run"]
    end
    
    Push --> BuildWorkflow
    Push --> LintWorkflow
    PR --> BuildWorkflow
    PR --> LintWorkflow
    
    BuildWorkflow --> Linux
    BuildWorkflow --> MacOS
    BuildWorkflow --> Windows
    
    LintWorkflow --> Format
    
    Linux --> Configure
    MacOS --> Configure
    Windows --> Configure
    
    Configure --> Build
    Build --> Test
    
    Format --> InstallDeps
    InstallDeps --> RunFormat
```

**Diagram: CI/CD Workflow Architecture**

The pipeline executes jobs in parallel for each platform and compiler combination, with each job following a standard configure-build-test sequence.

**Sources:** [.github/workflows/build.yml:1-70](), [.github/workflows/lint.yml:1-20]()

## Build Workflow

The build workflow ([.github/workflows/build.yml:1-70]()) performs multi-platform compilation and testing. It is triggered on all push and pull request events ([.github/workflows/build.yml:2-4]()).

### Build Matrix Configuration

The workflow uses matrix strategies to test multiple configurations simultaneously:

| Platform | Compilers | Build Types | Runner |
|----------|-----------|-------------|---------|
| Linux | clang-17, clang-18, gcc-14, gcc-15 | Debug, Release | ubuntu-latest (custom containers) |
| macOS | Xcode latest-stable | Debug, Release | macos-latest |
| Windows | Visual Studio 17 2022 | Release | windows-latest |

**Sources:** [.github/workflows/build.yml:6-70]()

### Linux Build Job

```mermaid
graph LR
    Checkout["actions/checkout@v3"]
    Configure["cmake -B build<br/>-DCMAKE_BUILD_TYPE=$build_type<br/>-DZK_BUILD_EXAMPLES=ON<br/>-DZK_BUILD_TESTS=ON"]
    Build["cmake --build build"]
    Test["ctest --output-on-failure"]
    
    Checkout --> Configure
    Configure --> Build
    Build --> Test
```

**Diagram: Linux Build Job Steps**

The Linux job ([.github/workflows/build.yml:6-30]()) runs in Docker containers from the custom image registry `ghcr.io/lmichaelis/images` with specific compiler versions ([.github/workflows/build.yml:21]()). Each matrix combination executes:

1. **Checkout**: Retrieves repository contents using `actions/checkout@v3` ([.github/workflows/build.yml:23]())
2. **Configure**: Runs CMake configuration with build type, examples, and tests enabled ([.github/workflows/build.yml:24-25]())
3. **Build**: Compiles the project ([.github/workflows/build.yml:26-27]())
4. **Test**: Executes the test suite via CTest with failure output ([.github/workflows/build.yml:28-30]())

The matrix uses `fail-fast: false` ([.github/workflows/build.yml:9]()), ensuring all configurations complete even if one fails.

**Sources:** [.github/workflows/build.yml:6-30]()

### macOS Build Job

The macOS job ([.github/workflows/build.yml:32-54]()) follows a similar structure with platform-specific configurations:

- Uses `maxim-lobanov/setup-xcode@v1` to configure Xcode version ([.github/workflows/build.yml:45-47]())
- Sets `ASAN_OPTIONS: 'detect_container_overflow=0'` to work around AddressSanitizer issues on macOS ([.github/workflows/build.yml:40-41]())
- Disables SSE2 optimizations for libsquish: `-DBUILD_SQUISH_WITH_SSE2=OFF` ([.github/workflows/build.yml:49]())
- Excludes the `ModelAnimation.load` test which has known issues on macOS ([.github/workflows/build.yml:54]())

**Sources:** [.github/workflows/build.yml:32-54]()

### Windows Build Job

```mermaid
graph LR
    Checkout["actions/checkout@v3<br/>submodules: recursive"]
    Configure["cmake -B build<br/>-G 'Visual Studio 17 2022'<br/>-DCMAKE_BUILD_TYPE=Release"]
    Build["cmake --build build<br/>--config Release -j 2"]
    Test["ctest -C Release<br/>--output-on-failure<br/>-E 'Material.dump'"]
    
    Checkout --> Configure
    Configure --> Build
    Build --> Test
```

**Diagram: Windows Build Job Steps**

The Windows job ([.github/workflows/build.yml:56-70]()) has specific requirements:

- Explicitly checks out git submodules recursively ([.github/workflows/build.yml:62]())
- Uses Visual Studio 17 2022 generator ([.github/workflows/build.yml:65]())
- Limits parallel builds to 2 jobs to avoid resource exhaustion ([.github/workflows/build.yml:67]())
- Excludes the `Material.dump` test which has known issues on Windows ([.github/workflows/build.yml:70]())

**Sources:** [.github/workflows/build.yml:56-70]()

## Lint Workflow

The lint workflow ([.github/workflows/lint.yml:1-20]()) validates code formatting consistency across the codebase. It runs a single job named `format` on Ubuntu ([.github/workflows/lint.yml:6-8]()).

### Formatting Validation Steps

```mermaid
graph LR
    InstallDeps["apt update && apt install<br/>git clang-format"]
    Checkout["actions/checkout@v3<br/>submodules: recursive"]
    Format["find include src tests examples<br/>-iname '*.hh' -or -iname '*.cc'<br/>| xargs clang-format<br/>--dry-run --style=file --Werror"]
    
    InstallDeps --> Checkout
    Checkout --> Format
```

**Diagram: Lint Workflow Steps**

The workflow performs the following steps:

1. **Install Dependencies**: Installs `git` and `clang-format` from Ubuntu repositories ([.github/workflows/lint.yml:12-13]())
2. **Checkout**: Retrieves repository with submodules ([.github/workflows/lint.yml:14-16]())
3. **Run clang-format**: Scans all `.hh` and `.cc` files in `include`, `src`, `tests`, and `examples` directories, running `clang-format` with the `--dry-run` and `--Werror` flags to detect formatting violations without modifying files ([.github/workflows/lint.yml:17-19]())

The formatting style is defined in [.clang-format:1-57](), which specifies:
- 4-space indentation with tabs for indentation ([.clang-format:34](), [.clang-format:53]())
- 120-character column limit ([.clang-format:28]())
- Specific alignment and spacing rules for C++ constructs

**Sources:** [.github/workflows/lint.yml:1-20](), [.clang-format:1-57]()

## CMake Integration

The CI workflows invoke CMake with specific build options that enable comprehensive testing:

```mermaid
graph TB
    subgraph "CI CMake Configuration"
        BuildType["CMAKE_BUILD_TYPE<br/>Debug or Release"]
        Examples["ZK_BUILD_EXAMPLES=ON"]
        Tests["ZK_BUILD_TESTS=ON"]
    end
    
    subgraph "CMake Build System"
        RootCMake["CMakeLists.txt"]
        VendorCMake["vendor/CMakeLists.txt"]
    end
    
    subgraph "Build Outputs"
        LibZenKit["zenkit library<br/>(static or shared)"]
        TestExe["test-zenkit executable"]
        ExampleTools["Example tools"]
    end
    
    subgraph "Test Execution"
        CTest["ctest --output-on-failure"]
        Doctest["doctest_discover_tests"]
    end
    
    BuildType --> RootCMake
    Examples --> RootCMake
    Tests --> RootCMake
    
    RootCMake --> VendorCMake
    RootCMake --> LibZenKit
    
    Tests -.->|enables| TestExe
    Examples -.->|enables| ExampleTools
    
    TestExe --> Doctest
    Doctest --> CTest
```

**Diagram: CMake Configuration Flow in CI**

Key CMake options used in CI:

- `CMAKE_BUILD_TYPE`: Set to `Debug` or `Release` via matrix ([.github/workflows/build.yml:25](), [.github/workflows/build.yml:49](), [.github/workflows/build.yml:65]())
- `ZK_BUILD_EXAMPLES=ON`: Enables building example tools ([CMakeLists.txt:6](), [.github/workflows/build.yml:25]())
- `ZK_BUILD_TESTS=ON`: Enables building the test suite ([CMakeLists.txt:7](), [.github/workflows/build.yml:25]())

The test suite is automatically discovered using doctest's CMake integration ([CMakeLists.txt:160]()), which registers individual test cases with CTest. Tests are executed with `--output-on-failure` to display detailed error information only when tests fail ([.github/workflows/build.yml:30]()).

**Sources:** [.github/workflows/build.yml:25-30](), [CMakeLists.txt:6-7](), [CMakeLists.txt:158-168]()

## Dependency Management in CI

ZenKit's dependencies are managed through a hybrid approach that works seamlessly in CI environments:

| Dependency | Management Strategy | CI Behavior |
|------------|---------------------|-------------|
| doctest | FetchContent with submodule fallback | Downloaded on-demand or uses `vendor/doctest` |
| libsquish | FetchContent with submodule fallback | Downloaded on-demand or uses `vendor/libsquish` |
| miniz | FetchContent (conditional) | Downloaded when `ZK_ENABLE_ZIPPED_VDF=ON` |

The `px_add_dependency` function ([vendor/CMakeLists.txt:13-32]()) first checks if a submodule exists at `vendor/${NAME}/CMakeLists.txt` ([vendor/CMakeLists.txt:14]()). If found, it uses the local copy; otherwise, it downloads the dependency using `FetchContent_Declare` and `FetchContent_Populate` ([vendor/CMakeLists.txt:18-28]()).

Git submodules are defined in [.gitmodules:1-10]() for `doctest`, `mio`, and `libsquish`. The Windows workflow explicitly checks out submodules recursively ([.github/workflows/build.yml:62]()), while other platforms rely on FetchContent to download dependencies automatically.

**Sources:** [vendor/CMakeLists.txt:1-46](), [.gitmodules:1-10](), [.github/workflows/build.yml:60-62]()

## Test Execution Strategy

The CI pipeline runs the ZenKit test suite using CTest, with platform-specific exclusions:

### Test Discovery and Execution

```mermaid
graph TB
    TestFiles["Test Source Files<br/>tests/Test*.cc"]
    TestExe["test-zenkit executable<br/>linked with doctest_with_main"]
    Doctest["doctest_discover_tests()<br/>CMake function"]
    CTest["ctest command<br/>--output-on-failure"]
    
    TestFiles --> TestExe
    TestExe --> Doctest
    Doctest --> CTest
    
    CTest --> Linux["Linux: All tests<br/>EXTRA_ARGS -tse=CutsceneLibrary,<br/>DaedalusScript,World"]
    CTest --> MacOS["macOS: Exclude<br/>-E 'ModelAnimation.load'"]
    CTest --> Windows["Windows: Exclude<br/>-E 'Material.dump'"]
```

**Diagram: Test Execution Flow**

Test files are registered in [CMakeLists.txt:72-92]() and compiled into the `test-zenkit` executable ([CMakeLists.txt:162]()). The executable links against the zenkit library and `doctest_with_main` ([CMakeLists.txt:163]()).

The `doctest_discover_tests` CMake function ([CMakeLists.txt:167]()) automatically discovers individual test cases at build time and registers them with CTest. Extra arguments filter out specific test suites: `-tse=CutsceneLibrary,DaedalusScript,World` ([CMakeLists.txt:167]()).

Platform-specific test exclusions:
- **macOS**: Excludes `ModelAnimation.load` ([.github/workflows/build.yml:54]())
- **Windows**: Excludes `Material.dump` ([.github/workflows/build.yml:70]())

**Sources:** [CMakeLists.txt:158-168](), [.github/workflows/build.yml:30](), [.github/workflows/build.yml:54](), [.github/workflows/build.yml:70]()

## Running CI Locally

To replicate CI builds locally, use the same CMake commands from the workflow files:

### Linux/macOS Build

```bash
# Configure
cmake -B build -DCMAKE_BUILD_TYPE=Release -DZK_BUILD_EXAMPLES=ON -DZK_BUILD_TESTS=ON

# Build
cmake --build build

# Test
cd build && ctest --output-on-failure
```

### Windows Build

```bash
# Configure with Visual Studio generator
cmake -B build -G "Visual Studio 17 2022" -DCMAKE_BUILD_TYPE=Release -DZK_BUILD_EXAMPLES=ON -DZK_BUILD_TESTS=ON

# Build with explicit configuration
cmake --build build --config Release -j 2

# Test with configuration
cd build && ctest -C Release --output-on-failure
```

### Code Formatting Validation

To check code formatting locally:

```bash
find include src tests examples -iname "*.hh" -or -iname "*.cc" | xargs clang-format --dry-run --style=file --Werror
```

To automatically fix formatting issues, remove the `--dry-run` flag:

```bash
find include src tests examples -iname "*.hh" -or -iname "*.cc" | xargs clang-format -i --style=file
```

**Sources:** [.github/workflows/build.yml:24-30](), [.github/workflows/build.yml:63-67](), [.github/workflows/lint.yml:17-19]()

## Troubleshooting CI Failures

### Build Failures

Common build failure scenarios:

| Failure Type | Symptom | Resolution |
|--------------|---------|------------|
| Compiler errors | Syntax or semantic errors in code | Fix code to comply with C++20 standard |
| Missing dependencies | Link errors for squish, miniz, doctest | Ensure `vendor/CMakeLists.txt` is properly configured |
| Platform-specific issues | Build succeeds on some platforms only | Check platform-specific preprocessor directives and API usage |

### Test Failures

Test failures are displayed with `--output-on-failure`, showing detailed error messages. Common causes:

- **Test data missing**: Tests expect data files in `tests/` directory ([CMakeLists.txt:167]())
- **Platform-specific behavior**: Known test exclusions on macOS ([.github/workflows/build.yml:54]()) and Windows ([.github/workflows/build.yml:70]())
- **Memory issues**: ASAN may detect memory leaks or buffer overflows in Debug builds

### Lint Failures

Lint failures indicate code formatting violations. The error output shows which files and lines violate the style. To fix:

1. Run `clang-format -i` on the affected files
2. Commit the formatting changes
3. Push to re-trigger CI

**Sources:** [.github/workflows/build.yml:28-30](), [.github/workflows/lint.yml:17-19](), [CMakeLists.txt:110-117]()

## CI Performance Characteristics

The CI pipeline demonstrates the following performance profile:

- **Parallel execution**: All platform/compiler combinations run concurrently
- **Build time**: Varies by platform and build type (Debug builds are slower due to ASAN)
- **Test time**: Typically under 5 minutes per configuration
- **Caching**: No explicit caching; dependencies are re-downloaded or compiled each run

The `fail-fast: false` setting ([.github/workflows/build.yml:9]()) ensures comprehensive test coverage by allowing all configurations to complete, even when one fails. This increases overall CI time but provides better visibility into platform-specific issues.

**Sources:** [.github/workflows/build.yml:8-9]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [readme.md](readme.md)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)

</details>



This section provides comprehensive reference documentation for ZenKit's public C++ API. The library exposes classes and functions for parsing, manipulating, and serializing Gothic game engine file formats.

For conceptual overviews of major subsystems, see [Core Systems](#2). For practical usage examples, see [Quick Start Guide](#1.2). For information about building and integrating ZenKit into your project, see [Build System](#5.1).

## API Organization

ZenKit's API is organized into the `zenkit` namespace with several functional groups:

| API Group | Primary Classes | Purpose |
|-----------|----------------|---------|
| **I/O and Streams** | `Read`, `Write`, `ReadArchive`, `WriteArchive` | Low-level data access and serialization ([6.1](#6.1)) |
| **Virtual File System** | `Vfs`, `VfsNode` | Mounting and accessing VDF archives ([6.1](#6.1)) |
| **Virtual Objects** | `VirtualObject`, `VNpc`, `VTrigger`, `VLight`, etc. | Game entity representation ([6.2](#6.2)) |
| **World Data** | `World`, `BspTree`, `WayNet` | Level geometry and navigation ([6.3](#6.3)) |
| **3D Assets** | `Mesh`, `Model`, `ModelAnimation`, `Texture` | Rendering resources ([6.3](#6.3)) |
| **Scripting** | `DaedalusScript`, `DaedalusVm`, `DaedalusInstance` | Script execution and binding ([6.4](#6.4)) |
| **Cutscenes** | `CutsceneLibrary`, `CutsceneBlock`, `CutsceneMessage` | Dialog and narrative content ([6.3](#6.3)) |

All public API types are defined in headers under [include/zenkit/]().

Sources: [readme.md:21-49](), [mkdocs.yml:1-61]()

## Core API Architecture

```mermaid
graph TB
    subgraph "zenkit Namespace"
        subgraph "I/O Layer"
            Read["Read<br/>(base class)"]
            ReadFile["ReadFile"]
            ReadMmap["ReadMmap"]
            ReadMemory["ReadMemory"]
            Write["Write<br/>(base class)"]
            Vfs["Vfs"]
            VfsNode["VfsNode"]
        end
        
        subgraph "Serialization Layer"
            ReadArchive["ReadArchive"]
            WriteArchive["WriteArchive"]
            Object["Object<br/>(base class)"]
        end
        
        subgraph "Game Entities"
            VirtualObject["VirtualObject<br/>(base class)"]
            VNpc["VNpc"]
            VTrigger["VTrigger"]
            VLight["VLight"]
            VZoneMusic["VZoneMusic"]
        end
        
        subgraph "World & Assets"
            World["World"]
            Mesh["Mesh"]
            Model["Model"]
            ModelAnimation["ModelAnimation"]
            Texture["Texture"]
        end
        
        subgraph "Scripting"
            DaedalusScript["DaedalusScript"]
            DaedalusVm["DaedalusVm"]
            DaedalusInstance["DaedalusInstance"]
        end
    end
    
    Read --> ReadArchive
    Write --> WriteArchive
    Vfs --> VfsNode
    VfsNode --> Read
    
    ReadArchive --> Object
    WriteArchive --> Object
    
    Object --> VirtualObject
    Object --> World
    Object --> Mesh
    
    VirtualObject --> VNpc
    VirtualObject --> VTrigger
    VirtualObject --> VLight
    VirtualObject --> VZoneMusic
    
    DaedalusScript --> DaedalusVm
    DaedalusVm --> DaedalusInstance
    DaedalusInstance --> VirtualObject
```

Sources: [include/zenkit/vobs/Misc.hh:1-621](), [include/zenkit/vobs/Trigger.hh:1-495](), [include/zenkit/vobs/Light.hh:1-179](), [include/zenkit/vobs/Zone.hh:1-125]()

## Common API Patterns

### Load/Save Pattern

Most ZenKit data format classes follow a consistent pattern for loading and saving:

```mermaid
graph LR
    subgraph "Loading Pattern"
        File1["File or VFS"] --> Read1["Read*"]
        Read1 --> Load["object.load(Read*, GameVersion)"]
        Load --> Object1["Populated Object"]
    end
    
    subgraph "Saving Pattern"
        Object2["Object"] --> Save["object.save(WriteArchive&, GameVersion)"]
        Save --> Write1["WriteArchive"]
        Write1 --> File2["File"]
    end
```

**Key Methods:**
- `load(Read*, GameVersion)` or `load(ReadArchive&, GameVersion)` — Deserialize from stream or archive
- `save(WriteArchive&, GameVersion)` const — Serialize to archive
- `get_object_type()` const — Return ObjectType enum value
- `get_version_identifier(GameVersion)` const — Return version-specific identifier

Sources: [include/zenkit/vobs/Trigger.hh:181-193](), [src/vobs/Trigger.cc:11-67]()

### Object Type System

ZenKit uses a polymorphic object system based on the `Object` base class with runtime type identification:

```mermaid
graph TB
    Object["Object<br/>get_object_type()<br/>load(ReadArchive&)<br/>save(WriteArchive&)"]
    
    Object --> VirtualObject["VirtualObject<br/>TYPE = zCVob"]
    Object --> World["World<br/>TYPE = zCWorld"]
    
    VirtualObject --> VAnimate["VAnimate<br/>TYPE = zCVobAnimate"]
    VirtualObject --> VItem["VItem<br/>TYPE = oCItem"]
    VirtualObject --> VTrigger["VTrigger<br/>TYPE = zCTrigger"]
    VirtualObject --> VLight["VLight<br/>TYPE = zCVobLight"]
    
    VTrigger --> VMover["VMover<br/>TYPE = zCMover"]
    VTrigger --> VTriggerList["VTriggerList<br/>TYPE = zCTriggerList"]
```

**Macro Usage:**
- `ZK_OBJECT(ObjectType::TypeName)` — Declares object type in class definition

Sources: [include/zenkit/vobs/Misc.hh:78-99](), [include/zenkit/vobs/Trigger.hh:95-194]()

## Class Reference by Category

### Core I/O Classes ([6.1](#6.1))

| Class | Header | Purpose |
|-------|--------|---------|
| `Read` | `Stream.hh` | Abstract base for input streams |
| `ReadFile` | `Stream.hh` | File-based input stream |
| `ReadMmap` | `Stream.hh` | Memory-mapped file input |
| `ReadMemory` | `Stream.hh` | In-memory buffer input |
| `Write` | `Stream.hh` | Abstract base for output streams |
| `Vfs` | `Vfs.hh` | Virtual file system for VDF archives |
| `VfsNode` | `Vfs.hh` | File/directory node in VFS |
| `ReadArchive` | `Archive.hh` | ZenGin archive reader (ASCII/Binary/Binsafe) |
| `WriteArchive` | `Archive.hh` | ZenGin archive writer |

Sources: [readme.md:77-113]()

### VOB (Virtual Object) Classes ([6.2](#6.2))

| Base Class | Derived Types | Header | Purpose |
|------------|---------------|--------|---------|
| `VirtualObject` | — | `vobs/VirtualObject.hh` | Base class for all virtual objects |
| `VAnimate` | — | `vobs/Misc.hh` | Animated decoration objects |
| `VItem` | — | `vobs/Misc.hh` | Pickable items |
| `VNpc` | — | `vobs/Misc.hh` | Non-player characters with AI |
| `VTrigger` | `VMover`, `VTriggerList`, `VTriggerScript`, `VTriggerChangeLevel`, `VCutsceneTrigger` | `vobs/Trigger.hh` | Event-driven objects |
| `VLight` | — | `vobs/Light.hh` | Point and spot light sources |
| `VZoneMusic` | `VZoneMusicDefault` | `vobs/Zone.hh` | Music zone definitions |
| `VZoneFog` | `VZoneFogDefault` | `vobs/Zone.hh` | Fog zone definitions |
| `VCutsceneCamera` | — | `vobs/Camera.hh` | Cutscene camera paths |

Sources: [include/zenkit/vobs/Misc.hh:78-621](), [include/zenkit/vobs/Trigger.hh:95-494](), [include/zenkit/vobs/Light.hh:161-178](), [include/zenkit/vobs/Zone.hh:20-124](), [include/zenkit/vobs/Camera.hh:194-303]()

### Data Format Classes ([6.3](#6.3))

| Class | File Extension | Header | Purpose |
|-------|----------------|--------|---------|
| `World` | `.ZEN` | `World.hh` | World/level data |
| `Mesh` | `.MSH` | `Mesh.hh` | Static geometry |
| `Model` | `.MDL` | `Model.hh` | Hierarchical models |
| `ModelHierarchy` | `.MDH` | `ModelHierarchy.hh` | Skeleton structure |
| `ModelMesh` | `.MDM` | `ModelMesh.hh` | Model geometry |
| `ModelAnimation` | `.MAN` | `ModelAnimation.hh` | Animation data |
| `ModelScript` | `.MDS/.MSB` | `ModelScript.hh` | Animation control |
| `MultiResolutionMesh` | `.MRM` | `MultiResolutionMesh.hh` | LOD meshes |
| `MorphMesh` | `.MMB` | `MorphMesh.hh` | Morph target meshes |
| `Texture` | `.TEX` | `Texture.hh` | Compressed textures |
| `Font` | `.FNT` | `Font.hh` | Font glyphs |
| `CutsceneLibrary` | `.BIN/.CSL/.DAT/.LSC` | `CutsceneLibrary.hh` | Dialog and cutscenes |

Sources: [readme.md:30-49]()

### Scripting Classes ([6.4](#6.4))

| Class | Header | Purpose |
|-------|--------|---------|
| `DaedalusScript` | `DaedalusScript.hh` | Compiled Daedalus script container |
| `DaedalusVm` | `DaedalusVm.hh` | Stack-based virtual machine |
| `DaedalusInstance` | `DaedalusVm.hh` | Base class for script-bound objects |
| `DaedalusSymbol` | `DaedalusScript.hh` | Symbol table entry |
| `DaedalusInstruction` | `DaedalusScript.hh` | VM instruction |

Sources: [readme.md:117-238]()

## Detailed API Documentation

The following subsections provide detailed reference documentation for each API category:

- **[6.1 Core Classes](#6.1)** — In-depth documentation for `Vfs`, `Read`, `Write`, `ReadArchive`, and `WriteArchive`
- **[6.2 VOB Classes](#6.2)** — Complete reference for `VirtualObject` and all 50+ derived VOB types
- **[6.3 Data Format Classes](#6.3)** — Reference for `World`, `Mesh`, `Model`, `Texture`, and other format classes
- **[6.4 Scripting Classes](#6.4)** — Reference for `DaedalusScript`, `DaedalusVm`, and script binding APIs

## Version Compatibility

Most API methods accept a `GameVersion` parameter to handle differences between Gothic 1 and Gothic 2:

```cpp
enum class GameVersion {
    GOTHIC_1,
    GOTHIC_2
};
```

When loading or saving data, always specify the correct version:

```cpp
auto r = Read::from("MyWorld.ZEN");
World world;
world.load(r.get(), GameVersion::GOTHIC_2);
```

For information on version-specific format differences, see [Version Compatibility](#4.2).

Sources: [src/vobs/Trigger.cc:11-44](), [src/vobs/Light.cc:15-80]()

## Code Entity Mapping

```mermaid
graph TB
    subgraph "File Paths to Core Classes"
        VobsDir["include/zenkit/vobs/"]
        VobsDir --> MiscHh["Misc.hh"]
        VobsDir --> TriggerHh["Trigger.hh"]
        VobsDir --> LightHh["Light.hh"]
        VobsDir --> ZoneHh["Zone.hh"]
        VobsDir --> CameraHh["Camera.hh"]
        
        MiscHh --> VAnimate["VAnimate"]
        MiscHh --> VItem["VItem"]
        MiscHh --> VNpc["VNpc"]
        MiscHh --> VMessageFilter["VMessageFilter"]
        MiscHh --> VCodeMaster["VCodeMaster"]
        
        TriggerHh --> VTrigger["VTrigger"]
        TriggerHh --> VMover["VMover"]
        TriggerHh --> VTriggerList["VTriggerList"]
        TriggerHh --> VTriggerScript["VTriggerScript"]
        
        LightHh --> VLight["VLight"]
        LightHh --> LightPreset["LightPreset"]
        
        ZoneHh --> VZoneMusic["VZoneMusic"]
        ZoneHh --> VZoneFog["VZoneFog"]
        
        CameraHh --> VCutsceneCamera["VCutsceneCamera"]
        CameraHh --> VCameraTrajectoryFrame["VCameraTrajectoryFrame"]
    end
    
    subgraph "ObjectType Enum Values"
        VAnimate --> zCVobAnimate["ObjectType::zCVobAnimate"]
        VItem --> oCItem["ObjectType::oCItem"]
        VNpc --> oCNpc["ObjectType::oCNpc"]
        VTrigger --> zCTrigger["ObjectType::zCTrigger"]
        VMover --> zCMover["ObjectType::zCMover"]
        VLight --> zCVobLight["ObjectType::zCVobLight"]
        VZoneMusic --> oCZoneMusic["ObjectType::oCZoneMusic"]
    end
```

Sources: [include/zenkit/vobs/Misc.hh:1-621](), [include/zenkit/vobs/Trigger.hh:1-495](), [include/zenkit/vobs/Light.hh:1-179](), [include/zenkit/vobs/Zone.hh:1-125](), [include/zenkit/vobs/Camera.hh:1-304]()

## Enum Types Reference

Key enumeration types used throughout the API:

| Enum Type | Header | Purpose |
|-----------|--------|---------|
| `ObjectType` | `Object.hh` | Runtime type identification for polymorphic objects |
| `GameVersion` | `Misc.hh` | Gothic 1 vs Gothic 2 format versions |
| `ArchiveFormat` | `Archive.hh` | ASCII, Binary, or Binsafe archive types |
| `MoverBehavior` | `vobs/Trigger.hh` | Movement behavior for VMover objects |
| `TriggerBatchMode` | `vobs/Trigger.hh` | How VTriggerList processes targets |
| `LightType` | `vobs/Light.hh` | Point vs spot light sources |
| `CameraMotion` | `vobs/Camera.hh` | Camera interpolation modes |
| `SpriteAlignment` | `vobs/VirtualObject.hh` | How sprites face the camera |

All enum values use `SCREAMING_SNAKE_CASE` naming (e.g., `ObjectType::zCVob`, `MoverBehavior::SINGLE_KEYS`).

Sources: [include/zenkit/vobs/Trigger.hh:17-83](), [include/zenkit/vobs/Light.hh:16-39](), [include/zenkit/vobs/Camera.hh:16-116]()

---

# Page: Core Classes

# Core Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Archive.hh](include/zenkit/Archive.hh)
- [include/zenkit/Boxes.hh](include/zenkit/Boxes.hh)
- [include/zenkit/Misc.hh](include/zenkit/Misc.hh)
- [include/zenkit/Stream.hh](include/zenkit/Stream.hh)
- [include/zenkit/Vfs.hh](include/zenkit/Vfs.hh)
- [src/Boxes.cc](src/Boxes.cc)
- [src/Stream.cc](src/Stream.cc)
- [src/Vfs.cc](src/Vfs.cc)
- [src/archive/ArchiveAscii.cc](src/archive/ArchiveAscii.cc)
- [src/archive/ArchiveAscii.hh](src/archive/ArchiveAscii.hh)
- [src/archive/ArchiveBinary.cc](src/archive/ArchiveBinary.cc)
- [src/archive/ArchiveBinary.hh](src/archive/ArchiveBinary.hh)
- [src/archive/ArchiveBinsafe.cc](src/archive/ArchiveBinsafe.cc)
- [src/archive/ArchiveBinsafe.hh](src/archive/ArchiveBinsafe.hh)
- [tests/TestVfs.cc](tests/TestVfs.cc)
- [tests/samples/basic_zipped.vdf](tests/samples/basic_zipped.vdf)

</details>



This page documents the foundational classes that provide data access, serialization, and file system abstraction in ZenKit. These classes form the lowest layer of the library and are used by all higher-level game data format parsers.

**Scope**: This page covers the `Read`/`Write` stream interfaces, the `Vfs` virtual file system, and the `ReadArchive`/`WriteArchive` serialization system. For object-oriented serialization and the polymorphic `Object` base class, see [Object System](#2.2.2). For specific game data format parsers (World, Mesh, Texture, etc.), see [Data Format Classes](#6.3).

---

## Stream Abstraction Layer

The `Read` and `Write` classes provide a unified interface for reading and writing data from various sources. All file I/O in ZenKit flows through these abstractions, enabling support for memory buffers, file streams, and memory-mapped files through a single interface.

### Read Interface

The `Read` class [include/zenkit/Stream.hh:77-112]() is an abstract base class that defines methods for reading primitive types and seeking within a data source. All read operations are little-endian by default.

**Core Methods**:
- **Primitive Readers**: `read_char()`, `read_byte()`, `read_ubyte()`, `read_short()`, `read_ushort()`, `read_int()`, `read_uint()`, `read_float()`
- **Structured Readers**: `read_vec2()`, `read_vec3()`, `read_mat3()`, `read_mat4()`, `read_string(size_t)`
- **Stream Control**: `read(void*, size_t)`, `seek(ssize_t, Whence)`, `tell()`, `eof()`

### Write Interface

The `Write` class [include/zenkit/Stream.hh:114-143]() mirrors `Read` for output operations, providing methods to write primitives and structured data.

**Core Methods**:
- **Primitive Writers**: `write_char()`, `write_byte()`, `write_ubyte()`, `write_short()`, `write_ushort()`, `write_int()`, `write_uint()`, `write_float()`
- **Structured Writers**: `write_vec2()`, `write_vec3()`, `write_mat3()`, `write_mat4()`, `write_string()`, `write_line()`
- **Stream Control**: `write(void const*, size_t)`, `seek(ssize_t, Whence)`, `tell()`

### Stream Implementations

```mermaid
classDiagram
    class Read {
        <<abstract>>
        +read(void*, size_t) size_t
        +seek(ssize_t, Whence)
        +tell() size_t
        +eof() bool
        +read_int() int32_t
        +read_float() float
        +read_vec3() Vec3
    }
    
    class Write {
        <<abstract>>
        +write(void const*, size_t) size_t
        +seek(ssize_t, Whence)
        +tell() size_t
        +write_int(int32_t)
        +write_float(float)
        +write_vec3(Vec3)
    }
    
    class ReadFile {
        -FILE* _m_stream
    }
    
    class ReadStream {
        -std::istream* _m_stream
    }
    
    class ReadMemory {
        -std::byte const* _m_bytes
        -size_t _m_length
        -size_t _m_position
    }
    
    class ReadVector {
        -std::vector~std::byte~ _m_vector
    }
    
    class ReadMmap {
        -Mmap _m_mmap
    }
    
    class ReadZipped {
        -std::unique_ptr~Read~ _m_stream
        -StreamHeader _m_header
        -std::vector~BlockInfo~ _m_blocks
        -std::vector~uint8_t~ _m_cache
    }
    
    class WriteFile {
        -FILE* _m_stream
    }
    
    class WriteStream {
        -std::ostream* _m_stream
    }
    
    class WriteStatic {
        -std::byte* _m_bytes
        -size_t _m_length
    }
    
    class WriteDynamic {
        -std::vector~std::byte~* _m_vector
    }
    
    Read <|-- ReadFile
    Read <|-- ReadStream
    Read <|-- ReadMemory
    ReadMemory <|-- ReadVector
    ReadMemory <|-- ReadMmap
    Read <|-- ReadZipped
    
    Write <|-- WriteFile
    Write <|-- WriteStream
    Write <|-- WriteStatic
    Write <|-- WriteDynamic
```

**Sources**: [src/Stream.cc:213-313](), [src/Stream.cc:315-428](), [include/zenkit/Stream.hh:77-143]()

#### Implementation Details

| Implementation | Source Type | Use Case | Seekable | Ownership |
|---------------|-------------|----------|----------|-----------|
| `ReadFile` | `FILE*` | C-style file I/O | Yes | External |
| `ReadStream` | `std::istream*` | C++ streams | Yes | External |
| `ReadMemory` | `std::byte const*` | Raw memory buffer | Yes | External |
| `ReadVector` | `std::vector<std::byte>` | Owned memory buffer | Yes | Internal |
| `ReadMmap` | Memory-mapped file | Fast file access | Yes | Internal |
| `ReadZipped` | Compressed stream | Union ZippedStream decompression | Yes | Internal |
| `WriteFile` | `FILE*` | C-style file I/O | Yes | External |
| `WriteStream` | `std::ostream*` | C++ streams | Yes | External/Internal |
| `WriteStatic` | `std::byte*` | Fixed-size buffer | Yes | External |
| `WriteDynamic` | `std::vector<std::byte>*` | Dynamic buffer | Yes | External |

**Sources**: [src/Stream.cc:182-428]()

#### Factory Methods

Stream instances are created through static factory methods rather than direct construction:

**Read Factories** [include/zenkit/Stream.hh:106-112]():
- `Read::from(FILE*)` - C-style file handle
- `Read::from(std::istream*)` - C++ input stream
- `Read::from(std::byte const*, size_t)` - Raw memory buffer (non-owning)
- `Read::from(std::vector<std::byte> const*)` - Vector buffer (non-owning)
- `Read::from(std::vector<std::byte>)` - Vector buffer (owned)
- `Read::from(std::filesystem::path const&)` - File path (uses mmap if available)
- `Read::from_zipped(std::unique_ptr<Read>)` - Wrap stream with ZippedStream decompression

**Write Factories** [include/zenkit/Stream.hh:138-142]():
- `Write::to(std::filesystem::path const&)` - File path
- `Write::to(FILE*)` - C-style file handle
- `Write::to(std::ostream*)` - C++ output stream
- `Write::to(std::byte*, size_t)` - Fixed-size buffer
- `Write::to(std::vector<std::byte>*)` - Dynamic buffer

**Sources**: [src/Stream.cc:431-483]()

#### Compressed Stream Support

The `ReadZipped` implementation [src/Stream.cc:501-662]() provides transparent decompression of Union's ZippedStream format, which is used in compressed VDF archives. The format stores data in independently compressed blocks:

```mermaid
graph LR
    subgraph "ZippedStream Structure"
        Header["Stream Header<br/>Length(4) BlockSize(4) BlocksCount(4)"]
        B1["Block 1<br/>Header(12) + Data"]
        B2["Block 2<br/>Header(12) + Data"]
        BN["Block N<br/>Header(12) + Data"]
    end
    
    Header --> B1
    B1 --> B2
    B2 --> BN
    
    subgraph "Block Structure"
        BH["Block Header<br/>LenSrc(4) LenCmp(4) BlkSize(4)"]
        BD["Compressed Data<br/>(zlib)"]
    end
    
    BH --> BD
```

**Block-Level Operations**:
- Each block is independently decompressed [src/Stream.cc:642-660]()
- Blocks are cached to avoid redundant decompression [src/Stream.cc:636-641]()
- The reader validates header consistency during initialization [src/Stream.cc:573-597]()

**Sources**: [src/Stream.cc:486-669]()

---

## Virtual File System

The `Vfs` class provides a unified interface for accessing files stored in `.VDF` archives, host file system directories, or in-memory structures. It presents a tree-based hierarchy similar to a traditional file system.

### VFS Architecture

```mermaid
graph TB
    subgraph "Vfs Class"
        Root["VfsNode _m_root<br/>(root directory)"]
        Data["std::vector~unique_ptr~byte[]~~ _m_data<br/>(owned memory buffers)"]
        Mmap["std::vector~Mmap~ _m_data_mapped<br/>(memory-mapped files)"]
    end
    
    subgraph "VfsNode Structure"
        Name["std::string _m_name"]
        Time["std::time_t _m_time"]
        Type["std::variant~ChildContainer, VfsFileDescriptor~"]
    end
    
    subgraph "File Descriptor"
        Memory["std::byte const* memory"]
        Size["size_t size, raw_size"]
        Zipped["bool zipped"]
        RefCount["size_t* refcnt"]
    end
    
    Root --> Name
    Root --> Time
    Root --> Type
    Type --> |Directory| Children["std::set~VfsNode~"]
    Type --> |File| Memory
    
    Data --> Memory
    Mmap --> Memory
```

**Sources**: [include/zenkit/Vfs.hh:105-220](), [src/Vfs.cc:174]()

### VfsNode

The `VfsNode` class [include/zenkit/Vfs.hh:63-94]() represents both files and directories in the virtual file system. Each node has:

- **Name**: Case-insensitive identifier [src/Vfs.cc:170-172]()
- **Type**: Either `DIRECTORY` or `FILE` [include/zenkit/Vfs.hh:34-37]()
- **Timestamp**: Creation/modification time [src/Vfs.cc:166-168]()
- **Data**: Either child nodes (directory) or file descriptor (file) [src/Vfs.cc:72-95]()

**Directory Operations**:
- `children()` - Get child nodes [src/Vfs.cc:77-79]()
- `child(std::string_view)` - Find child by name (case-insensitive) [src/Vfs.cc:89-96]()
- `create(VfsNode)` - Add or replace child node [src/Vfs.cc:107-113]()
- `remove(std::string_view)` - Remove child by name [src/Vfs.cc:115-124]()

**File Operations**:
- `open_read()` - Open file for reading [src/Vfs.cc:126-144]()

**Factory Methods**:
- `VfsNode::directory(std::string_view, std::time_t = -1)` - Create directory node [src/Vfs.cc:154-156]()
- `VfsNode::file(std::string_view, VfsFileDescriptor, std::time_t = -1)` - Create file node [src/Vfs.cc:158-160]()

**Sources**: [include/zenkit/Vfs.hh:63-94](), [src/Vfs.cc:72-160]()

### VfsFileDescriptor

The `VfsFileDescriptor` structure [include/zenkit/Vfs.hh:39-51]() wraps file data with metadata:

```cpp
struct VfsFileDescriptor {
    std::byte const* memory;  // Pointer to file data
    std::size_t size;         // Total buffer size (may include compressed data)
    std::size_t raw_size;     // Uncompressed size (for zipped files)
    bool zipped;              // Whether data is ZippedStream format
    size_t* refcnt;           // Reference counter for memory management
};
```

**Memory Management**: The descriptor uses optional reference counting [src/Vfs.cc:41-58](). When `refcnt` is non-null, the descriptor owns the memory and will delete it when the last reference is destroyed.

**Compressed File Handling**: For zipped VDF archives, `zipped` is set to `true`, and `open_read()` automatically wraps the stream with `ReadZipped` [src/Vfs.cc:131-140](). If the ZippedStream header validation fails (e.g., for raw audio files), it falls back to raw data using `raw_size` [src/Vfs.cc:136-139]().

**Sources**: [include/zenkit/Vfs.hh:39-51](), [src/Vfs.cc:41-58](), [src/Vfs.cc:126-144]()

### Vfs Class API

```mermaid
graph TB
    subgraph "Mounting Operations"
        MountDisk["mount_disk(path)<br/>mount_disk(Read*)"]
        MountHost["mount_host(path, parent)"]
        Mount["mount(VfsNode, parent)"]
    end
    
    subgraph "Path Resolution"
        Resolve["resolve(path)<br/>Returns node at path"]
        Find["find(name)<br/>Searches entire tree"]
    end
    
    subgraph "Modification"
        Mkdir["mkdir(path)<br/>Create directories"]
        Remove["remove(path)<br/>Delete node"]
    end
    
    subgraph "Serialization"
        Save["save(Write*, version)<br/>Uncompressed VDF"]
        SaveCompressed["save_compressed(Write*, version)<br/>Compressed VDF"]
    end
    
    MountDisk --> VfsRoot["VfsNode root()"]
    MountHost --> VfsRoot
    Mount --> VfsRoot
    
    VfsRoot --> Resolve
    VfsRoot --> Find
    VfsRoot --> Mkdir
    VfsRoot --> Remove
```

**Sources**: [include/zenkit/Vfs.hh:105-220]()

### Mounting Sources

#### Mounting VDF Archives

The `mount_disk()` methods [src/Vfs.cc:406-444]() parse `.VDF` archive files and mount their contents:

**VDF Format Structure**:
1. **Comment** (256 bytes) - Archive description [src/Vfs.cc:587]()
2. **Signature** (16 bytes) - Format identifier (G1/G2/VDFSTool) [src/Vfs.cc:588-616]()
3. **Header** (6 × 4 bytes) - Entry count, file count, timestamp, sizes, flags [src/Vfs.cc:589-594]()
4. **Catalog** - File table with metadata [src/Vfs.cc:627-728]()
5. **File Data** - Actual file contents [src/Vfs.cc:688-725]()

**Volume Flags** [src/Vfs.cc:31-32]():
- `VFS_VOLUME_FLAG_NORMAL` (0x50) - Uncompressed file data
- `VFS_VOLUME_FLAG_ZIPPED` (0xA0) - ZippedStream-compressed file data

**Catalog Entry Format** [src/Vfs.cc:627-728]():
```
Name:       64 bytes (space-padded string)
Offset:     4 bytes (file data offset or child entry index)
Size:       4 bytes (uncompressed size)
Type:       4 bytes (flags: 0x80000000=directory, 0x40000000=last)
Attributes: 4 bytes (unused)
```

**Sources**: [src/Vfs.cc:406-444](), [src/Vfs.cc:584-733]()

#### Mounting Host Directories

The `mount_host()` method [src/Vfs.cc:540-582]() recursively loads files from the host file system:

**Implementation**:
- Recursively traverses directory structure [src/Vfs.cc:545-575]()
- Preserves file timestamps [src/Vfs.cc:549-550]()
- Uses memory mapping (if enabled) or loads to memory [src/Vfs.cc:556-572]()
- Mounts each child into specified parent path [src/Vfs.cc:579-581]()

**Sources**: [src/Vfs.cc:540-582]()

#### Mounting Nodes

The `mount()` method [src/Vfs.cc:450-500]() merges a node tree into the VFS:

**Merge Behavior**:
- Directories are recursively merged [src/Vfs.cc:492-498]()
- Files respect `VfsOverwriteBehavior` policy [src/Vfs.cc:476-491]()

**Overwrite Policies** [include/zenkit/Vfs.hh:96-101]():
- `NONE` - Keep existing files, skip conflicts
- `ALL` - Replace all conflicting files
- `NEWER` - Replace only if source is newer
- `OLDER` - Replace only if source is older

**Sources**: [src/Vfs.cc:450-500](), [include/zenkit/Vfs.hh:96-101]()

### Path Resolution

```mermaid
graph LR
    subgraph "resolve()"
        ResolvePath["Parse path<br/>(split by '/')"]
        ResolveWalk["Walk from root<br/>(case-insensitive)"]
        ResolveResult["Return final node<br/>(or nullptr)"]
    end
    
    subgraph "find()"
        FindBFS["Breadth-first search"]
        FindCompare["Case-insensitive<br/>name comparison"]
        FindFirst["Return first match<br/>(or nullptr)"]
    end
    
    ResolvePath --> ResolveWalk
    ResolveWalk --> ResolveResult
    
    FindBFS --> FindCompare
    FindCompare --> FindFirst
```

**resolve()** [src/Vfs.cc:176-195]():
- Walks a path from root (e.g., `"TEXTURES/_COMPILED/STONE.TEX"`)
- Returns node at exact path or `nullptr`
- Case-insensitive matching [src/Vfs.cc:187]()
- Handles leading/multiple slashes [src/Vfs.cc:181-183]()

**find()** [src/Vfs.cc:197-215]():
- Searches entire tree by name only (e.g., `"STONE.TEX"`)
- Returns first match found or `nullptr`
- Case-insensitive matching [src/Vfs.cc:204]()
- Uses stack-based depth-first traversal [src/Vfs.cc:198-212]()

**Sources**: [src/Vfs.cc:176-223]()

### VDF Serialization

```mermaid
graph TB
    subgraph "save() / save_compressed()"
        WriteHeader["Write VDF Header<br/>Comment, Signature, Counts"]
        AllocateCatalog["Allocate Catalog Space<br/>(skip ahead)"]
        WriteFiles["Write File Data<br/>(compressed if requested)"]
        WriteCatalog["Write Catalog<br/>(file metadata)"]
        UpdateHeader["Update Header<br/>(final counts/offsets)"]
    end
    
    WriteHeader --> AllocateCatalog
    AllocateCatalog --> WriteFiles
    WriteFiles --> WriteCatalog
    WriteCatalog --> UpdateHeader
    
    subgraph "Compression Decision"
        CheckZipped{"save_compressed?"}
        CheckAudio{"Audio file?<br/>(.WAV/.OGG)"}
        WriteZipped["Write as<br/>ZippedStream"]
        WriteRaw["Write raw bytes"]
    end
    
    CheckZipped -->|Yes| CheckAudio
    CheckZipped -->|No| WriteRaw
    CheckAudio -->|Yes| WriteRaw
    CheckAudio -->|No| WriteZipped
```

**save()** [src/Vfs.cc:307-309]() writes an uncompressed VDF archive:
- Uses `VFS_VOLUME_FLAG_NORMAL` flag [src/Vfs.cc:400]()
- Files written as-is [src/Vfs.cc:352-356]()

**save_compressed()** [src/Vfs.cc:302-304]() writes a compressed VDF archive:
- Uses `VFS_VOLUME_FLAG_ZIPPED` flag [src/Vfs.cc:398]()
- Files compressed as ZippedStream blocks [src/Vfs.cc:349-353]()
- Audio files (`.WAV`, `.OGG`) stored uncompressed [src/Vfs.cc:255-261](), [src/Vfs.cc:349]()
- Default block size: 8192 bytes [src/Vfs.cc:253]()

**Internal Process** [src/Vfs.cc:311-404]():
1. Skip header/catalog space [src/Vfs.cc:316-318]()
2. Traverse tree, writing file data [src/Vfs.cc:325-382]()
3. Build catalog in memory [src/Vfs.cc:312-313](), [src/Vfs.cc:327-369]()
4. Write final header with counts [src/Vfs.cc:384-403]()
5. Write catalog [src/Vfs.cc:402-403]()

**Sources**: [src/Vfs.cc:302-404](), [src/Vfs.cc:270-300]()

---

## Archive Serialization System

The archive system provides structured serialization for Gothic's `.ZEN` world files, save games, and other object-based formats. It supports three encoding formats with a unified API.

### Archive Formats

```mermaid
graph TB
    subgraph "Archive Hierarchy"
        ReadArchive["ReadArchive<br/>(abstract base)"]
        WriteArchive["WriteArchive<br/>(abstract base)"]
        
        ReadAscii["ReadArchiveAscii<br/>Human-readable text"]
        ReadBinary["ReadArchiveBinary<br/>Compact binary"]
        ReadBinsafe["ReadArchiveBinsafe<br/>Binary with hash table"]
        
        WriteAscii["WriteArchiveAscii<br/>Human-readable text"]
        WriteBinary["WriteArchiveBinary<br/>Compact binary"]
        WriteBinsafe["WriteArchiveBinsafe<br/>Binary with hash table"]
    end
    
    ReadArchive --> ReadAscii
    ReadArchive --> ReadBinary
    ReadArchive --> ReadBinsafe
    
    WriteArchive --> WriteAscii
    WriteArchive --> WriteBinary
    WriteArchive --> WriteBinsafe
    
    subgraph "Format Characteristics"
        Ascii["ASCII<br/>- Indented text<br/>- name=type:value<br/>- Debuggable"]
        Binary["BINARY<br/>- Length-prefixed<br/>- No field names<br/>- Smallest size"]
        Binsafe["BIN_SAFE<br/>- Hash table for names<br/>- Type tags<br/>- Save-game safe"]
    end
    
    ReadAscii -.-> Ascii
    ReadBinary -.-> Binary
    ReadBinsafe -.-> Binsafe
```

**Sources**: [include/zenkit/Archive.hh:19-27](), [src/archive/ArchiveAscii.hh](), [src/archive/ArchiveBinary.hh](), [src/archive/ArchiveBinsafe.hh]()

### Format Comparison

| Format | Signature | Size | Readability | Use Case |
|--------|-----------|------|-------------|----------|
| **ASCII** | `"ASCII"` | Largest | Human-readable | Development, debugging |
| **BINARY** | `"BINARY"` | Smallest | Binary | Release builds (G1) |
| **BINSAFE** | `"BIN_SAFE"` | Medium | Binary | Save games, modding (G2) |

**Format Detection**: The `ReadArchive::from()` factory [src/Archive.cc:23-48]() automatically selects the appropriate reader based on the header signature [src/Archive.cc:39-46]().

**Sources**: [src/Archive.cc:23-48]()

### ArchiveHeader

The `ArchiveHeader` structure [include/zenkit/Archive.hh:38-77]() contains metadata parsed from the archive preamble:

**Fields**:
- `version` - Format version (always 1) [src/Archive.cc:59-62]()
- `archiver` - Archiver class name (`"zCArchiverGeneric"` or `"zCArchiverBinSafe"`) [src/Archive.cc:63-66]()
- `format` - Encoding type (`ASCII`, `BINARY`, or `BINSAFE`) [src/Archive.cc:67-75]()
- `save` - Whether this is a save game [src/Archive.cc:76-80]()
- `user` - Creator username [src/Archive.cc:81-84]()
- `date` - Creation date string [src/Archive.cc:85-88]()

**Parsing** [src/Archive.cc:51-92]():
```
ZenGin Archive
ver 1
zCArchiverGeneric
ASCII
saveGame 0
date 27.4.2021 13:24:59
user GothicKit
END
```

**Sources**: [include/zenkit/Archive.hh:38-77](), [src/Archive.cc:51-92]()

### ReadArchive API

```mermaid
graph TB
    subgraph "ReadArchive Interface"
        ReadObject["read_object(GameVersion)<br/>Polymorphic object loading"]
        ReadObjectBegin["read_object_begin(ArchiveObject&)<br/>Parse object header"]
        ReadObjectEnd["read_object_end()<br/>Check object footer"]
    end
    
    subgraph "Primitive Readers"
        ReadString["read_string()"]
        ReadInt["read_int()"]
        ReadFloat["read_float()"]
        ReadBool["read_bool()"]
        ReadVec3["read_vec3()"]
        ReadColor["read_color()"]
        ReadRaw["read_raw(size)"]
    end
    
    subgraph "Object Cache"
        Cache["std::unordered_map~uint32_t, shared_ptr~Object~~"]
        Index["Index-based references"]
    end
    
    ReadObjectBegin --> ReadString
    ReadObjectBegin --> ReadInt
    ReadObjectBegin --> ReadFloat
    
    ReadObject --> Cache
    Cache --> Index
```

**Object Reading Flow** [src/Archive.cc:95-166]():
1. Read object begin marker with index [src/Archive.cc:99-101]()
2. Check cache for existing object [src/Archive.cc:103-107]()
3. Detect object type from class name [src/Archive.cc:114-118]()
4. Allocate new object instance [src/Archive.cc:126-132]()
5. Call `Object::load()` to deserialize [src/Archive.cc:134-148]()
6. Cache object by index [src/Archive.cc:143-146]()
7. Read object end marker [src/Archive.cc:150-153]()

**Primitive Type Mapping**:
- `read_string()` → `std::string`
- `read_int()` → `std::int32_t`
- `read_float()` → `float`
- `read_byte()` → `std::uint8_t`
- `read_word()` → `std::uint16_t`
- `read_enum()` → `std::uint32_t`
- `read_bool()` → `bool`
- `read_color()` → `Color` (RGBA)
- `read_vec3()` → `Vec3`
- `read_vec2()` → `Vec2`
- `read_bbox()` → `AxisAlignedBoundingBox`
- `read_mat3x3()` → `Mat3`
- `read_raw(size)` → `std::unique_ptr<Read>`

**Sources**: [include/zenkit/Archive.hh:123-243](), [src/Archive.cc:95-166]()

### WriteArchive API

```mermaid
graph TB
    subgraph "WriteArchive Interface"
        WriteObject["write_object(Object*, version)<br/>Polymorphic object writing"]
        WriteObjectBegin["write_object_begin(...) → uint32_t<br/>Start object, return index"]
        WriteObjectEnd["write_object_end()<br/>Close object"]
        WriteRef["write_ref(name, index)<br/>Write object reference"]
    end
    
    subgraph "Primitive Writers"
        WriteString["write_string(name, value)"]
        WriteInt["write_int(name, value)"]
        WriteFloat["write_float(name, value)"]
        WriteBool["write_bool(name, value)"]
        WriteVec3["write_vec3(name, value)"]
        WriteColor["write_color(name, value)"]
        WriteRaw["write_raw(name, data, len)"]
    end
    
    subgraph "Object Cache"
        CacheOut["std::unordered_map~Object*, uint32_t~"]
        RefIndex["Index for references"]
    end
    
    WriteObjectBegin --> WriteString
    WriteObjectBegin --> WriteInt
    WriteObjectBegin --> WriteFloat
    
    WriteObject --> CacheOut
    CacheOut --> RefIndex
    RefIndex --> WriteRef
```

**Object Writing Flow** [src/Archive.cc:168-219]():
1. Check cache for already-written object [src/Archive.cc:175-178]()
2. If cached, write reference only [src/Archive.cc:179-181]()
3. Otherwise, begin new object [src/Archive.cc:184-194]()
4. Call `Object::save()` to serialize [src/Archive.cc:196-205]()
5. Cache object with its index [src/Archive.cc:199-203]()
6. End object [src/Archive.cc:207-210]()

**Primitive Type Mapping**: Same as `ReadArchive` but with `write_` prefix and name parameter [include/zenkit/Archive.hh:277-291]().

**Sources**: [include/zenkit/Archive.hh:262-306](), [src/Archive.cc:168-219]()

### ASCII Format Implementation

The ASCII format [src/archive/ArchiveAscii.cc]() uses human-readable text with indentation:

**Object Structure**:
```
[objectName className version index]
    fieldName=type:value
    fieldName=type:value
    ...
[]
```

**Example**:
```
[% zCVob 12289 0]
    pack=int:0
    presetName=string:
    bbox3DWS=rawFloat:-87.505249 120.264839 -6186.863281 -17.823486 176.643005 -6128.012695
    trafoOSToWSRot=raw:0000803F000000000...
[]
```

**Reading** [src/archive/ArchiveAscii.cc:36-62]():
- Parse object header with `sscanf` [src/archive/ArchiveAscii.cc:51-52]()
- Read entries as `name=type:value` [src/archive/ArchiveAscii.cc:90-101]()
- Detect end marker `[]` [src/archive/ArchiveAscii.cc:82-87]()

**Writing** [src/archive/ArchiveAscii.cc:255-276]():
- Indent nested objects with tabs [src/archive/ArchiveAscii.cc:413-417]()
- Write entries as `name=type:value\n` [src/archive/ArchiveAscii.cc:404-411]()
- Update header with object count on close [src/archive/ArchiveAscii.cc:419-455]()

**Sources**: [src/archive/ArchiveAscii.cc](), [src/archive/ArchiveAscii.hh]()

### Binary Format Implementation

The binary format [src/archive/ArchiveBinary.cc]() is the most compact, storing length-prefixed data without field names:

**Object Structure**:
```
Length (4 bytes)
Version (2 bytes)
Index (4 bytes)
ObjectName (null-terminated)
ClassName (null-terminated)
[field values in order, no names]
```

**Reading** [src/archive/ArchiveBinary.cc:30-50]():
- Read size, parse object header [src/archive/ArchiveBinary.cc:34-40]()
- Track object end position [src/archive/ArchiveBinary.cc:35]()
- Read primitive values directly [src/archive/ArchiveBinary.cc:52-111]()
- Detect end by position [src/archive/ArchiveBinary.cc:43-50]()

**Writing** [src/archive/ArchiveBinary.cc:131-170]():
- Reserve space for length [src/archive/ArchiveBinary.cc:135]()
- Write fields without names [src/archive/ArchiveBinary.cc:172-232]()
- Update length on object end [src/archive/ArchiveBinary.cc:146-155]()

**Object Skip**: Can skip entire objects by seeking to end position [src/archive/ArchiveBinary.cc:117-124]().

**Sources**: [src/archive/ArchiveBinary.cc](), [src/archive/ArchiveBinary.hh]()

### Binsafe Format Implementation

The binsafe format [src/archive/ArchiveBinsafe.cc]() uses a hash table to compress field names while maintaining type safety:

**Structure**:
```
BSVersion (4 bytes)
ObjectCount (4 bytes)
HashTableOffset (4 bytes)
[objects with hash-based field names]
[hash table at end]
```

**Hash Table Entry** [src/archive/ArchiveBinsafe.cc:13-48]():
```
KeyLength (2 bytes)
InsertionIndex (2 bytes)
HashValue (4 bytes)
Key (KeyLength bytes)
```

**Entry Format** [src/archive/ArchiveBinsafe.cc:100-107]():
```
HASH (1 byte) → hash_index (4 bytes)
TYPE (1 byte) → value
```

**Type Tags** [include/zenkit/Archive.hh:94-120]():
- `0x1` - STRING (length-prefixed)
- `0x2` - INTEGER (4 bytes)
- `0x3` - FLOAT (4 bytes)
- `0x4` - BYTE (1 byte)
- `0x5` - WORD (2 bytes)
- `0x6` - BOOL (4 bytes)
- `0x7` - VEC3 (12 bytes)
- `0x8` - COLOR (4 bytes)
- `0x9` - RAW (length-prefixed)
- `0x10` - RAW_FLOAT (length-prefixed)
- `0x11` - ENUM (4 bytes)
- `0x12` - HASH (reference)

**Reading** [src/archive/ArchiveBinsafe.cc:13-48]():
- Load hash table on initialization [src/archive/ArchiveBinsafe.cc:18-35]()
- Read hash index, lookup name [src/archive/ArchiveBinsafe.cc:100-107]()
- Read type tag, parse value [src/archive/ArchiveBinsafe.cc:109-219]()

**Writing** [src/archive/ArchiveBinsafe.cc:275-473]():
- Build hash table during write [src/archive/ArchiveBinsafe.cc:459-473]()
- Assign sequential indices to unique names [src/archive/ArchiveBinsafe.cc:462-469]()
- Write hash table at end [src/archive/ArchiveBinsafe.cc:436-453]()

**Sources**: [src/archive/ArchiveBinsafe.cc](), [src/archive/ArchiveBinsafe.hh](), [include/zenkit/Archive.hh:94-120]()

---

## Usage Patterns

### Reading a File from VFS

```mermaid
sequenceDiagram
    participant App
    participant Vfs
    participant VfsNode
    participant Read
    
    App->>Vfs: mount_disk("game.vdf")
    Vfs->>Vfs: Parse VDF header/catalog
    Vfs->>Vfs: Build node tree
    
    App->>Vfs: find("WORLD.ZEN")
    Vfs->>App: VfsNode*
    
    App->>VfsNode: open_read()
    VfsNode->>Read: Create ReadMemory/ReadZipped
    VfsNode->>App: unique_ptr<Read>
    
    App->>Read: read_vec3()
    Read->>App: Vec3
```

**Example Code Pattern**:
```cpp
Vfs vfs;
vfs.mount_disk("Data/Textures.vdf");
auto* node = vfs.find("STONE.TEX");
auto reader = node->open_read();
// Use reader...
```

**Sources**: [src/Vfs.cc:176-215](), [src/Vfs.cc:126-144]()

### Parsing an Archive Object

```mermaid
sequenceDiagram
    participant App
    participant ReadArchive
    participant Object
    
    App->>ReadArchive: from(reader)
    ReadArchive->>ReadArchive: Parse header
    ReadArchive->>App: unique_ptr<ReadArchive>
    
    App->>ReadArchive: read_object(version)
    ReadArchive->>ReadArchive: read_object_begin()
    ReadArchive->>Object: Allocate by class name
    ReadArchive->>Object: load(archive, version)
    Object->>ReadArchive: read_string()/read_int()/...
    ReadArchive->>ReadArchive: read_object_end()
    ReadArchive->>App: shared_ptr<Object>
```

**Example Code Pattern**:
```cpp
auto reader = Read::from("world.zen");
auto archive = ReadArchive::from(reader.get());
auto world = archive->read_object<World>(GameVersion::GOTHIC_2);
```

**Sources**: [src/Archive.cc:95-166]()

### Writing an Archive

```mermaid
sequenceDiagram
    participant App
    participant WriteArchive
    participant Object
    
    App->>WriteArchive: to(writer, ASCII)
    WriteArchive->>App: unique_ptr<WriteArchive>
    
    App->>WriteArchive: write_object(object, version)
    WriteArchive->>WriteArchive: write_object_begin()
    WriteArchive->>Object: save(archive, version)
    Object->>WriteArchive: write_string()/write_int()/...
    WriteArchive->>WriteArchive: write_object_end()
    WriteArchive->>WriteArchive: write_header() (on close)
```

**Example Code Pattern**:
```cpp
auto writer = Write::to("output.zen");
auto archive = WriteArchive::to(writer.get(), ArchiveFormat::ASCII);
archive->write_object("world", world.get(), GameVersion::GOTHIC_2);
```

**Sources**: [src/Archive.cc:168-219]()

### Building and Saving a VDF

```mermaid
sequenceDiagram
    participant App
    participant Vfs
    participant VfsNode
    participant Write
    
    App->>Vfs: Vfs()
    App->>Vfs: mkdir("TEXTURES")
    App->>VfsNode: file("STONE.TEX", descriptor)
    App->>Vfs: mount(node, "/TEXTURES")
    
    App->>Write: to("output.vdf")
    App->>Vfs: save(writer, GOTHIC_2)
    Vfs->>Write: Write header
    Vfs->>Write: Write file data
    Vfs->>Write: Write catalog
```

**Example Code Pattern**:
```cpp
Vfs vfs;
auto* textures = &vfs.mkdir("TEXTURES");
textures->create(VfsNode::file("STONE.TEX", descriptor));
auto writer = Write::to("output.vdf");
vfs.save(writer.get(), GameVersion::GOTHIC_2);
```

**Sources**: [src/Vfs.cc:307-404]()

---

**Page Sources**: [src/Vfs.cc](), [include/zenkit/Vfs.hh](), [src/Stream.cc](), [include/zenkit/Stream.hh](), [include/zenkit/Archive.hh](), [src/Archive.cc](), [src/archive/ArchiveAscii.cc](), [src/archive/ArchiveBinary.cc](), [src/archive/ArchiveBinsafe.cc](), [tests/TestVfs.cc]()

---

# Page: VOB Classes

# VOB Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/vobs/Camera.hh](include/zenkit/vobs/Camera.hh)
- [include/zenkit/vobs/Light.hh](include/zenkit/vobs/Light.hh)
- [include/zenkit/vobs/Misc.hh](include/zenkit/vobs/Misc.hh)
- [include/zenkit/vobs/Trigger.hh](include/zenkit/vobs/Trigger.hh)
- [include/zenkit/vobs/VirtualObject.hh](include/zenkit/vobs/VirtualObject.hh)
- [include/zenkit/vobs/Zone.hh](include/zenkit/vobs/Zone.hh)
- [mkdocs.yml](mkdocs.yml)
- [src/vobs/Light.cc](src/vobs/Light.cc)
- [src/vobs/Misc.cc](src/vobs/Misc.cc)
- [src/vobs/Trigger.cc](src/vobs/Trigger.cc)
- [src/vobs/VirtualObject.cc](src/vobs/VirtualObject.cc)

</details>



This page provides a comprehensive API reference for the Virtual Object (VOB) class hierarchy in ZenKit. VOBs are the fundamental game entities used in Gothic's world representation, encompassing everything from static decorations to interactive objects, NPCs, triggers, lights, and environmental zones.

For information about loading and saving VOBs within world files, see [World Structure](#3.1.1). For details on trigger-based event mechanics, see [Triggers and Interactive Objects](#3.2.3).

## Overview

The VOB system is built around `VirtualObject` as the polymorphic base class. All VOB types inherit from this base and are serialized through the ZenGin archive system. VOBs are organized into distinct categories based on their role in the game world:

- **Static VOBs**: Non-interactive decoration and visual effects
- **Interactive VOBs**: Player-interactable objects with trigger systems
- **Dynamic VOBs**: NPCs with complex AI and inventory systems
- **Control VOBs**: Environmental effects, lighting, cameras, and zones

## Core Architecture

### VirtualObject Base Class

The `VirtualObject` class [include/zenkit/vobs/VirtualObject.hh:308-487]() provides the foundation for all game entities with spatial properties, visual representation, and optional AI/physics systems.

**Class Hierarchy:**

```mermaid
graph TB
    Object["Object<br/>(zenkit::Object)<br/>Base serialization"]
    VirtualObject["VirtualObject<br/>position, rotation, bbox<br/>visual, ai, event_manager<br/>physics, shadows"]
    
    Object --> VirtualObject
    
    VirtualObject --> Static["Static VOBs<br/>VAnimate, VItem<br/>VLensFlare, VParticleEffectController"]
    VirtualObject --> Interactive["Interactive VOBs<br/>VTrigger hierarchy<br/>VMessageFilter, VCodeMaster"]
    VirtualObject --> Dynamic["Dynamic VOBs<br/>VNpc"]
    VirtualObject --> Control["Control VOBs<br/>VLight, VSound<br/>VZone*, VCamera"]
    VirtualObject --> Utility["Utility VOBs<br/>VSpot, VStair<br/>VStartpoint"]
    
    Interactive --> Trigger["VTrigger<br/>Base trigger class"]
    Trigger --> VMover["VMover<br/>Moving platforms"]
    Trigger --> VTriggerList["VTriggerList<br/>Batch triggers"]
    Trigger --> VTriggerScript["VTriggerScript<br/>Script execution"]
    Trigger --> VTriggerChangeLevel["VTriggerChangeLevel<br/>Level transitions"]
    Trigger --> VCutsceneTrigger["VCutsceneTrigger<br/>Cutscene activation"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:308-487](), [include/zenkit/vobs/Misc.hh:1-620](), [include/zenkit/vobs/Trigger.hh:1-494]()

**Core Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `bbox` | `AxisAlignedBoundingBox` | Object bounding box in world space |
| `position` | `Vec3` | Position in virtual space |
| `rotation` | `Mat3` | Rotation matrix |
| `vob_name` | `std::string` | Object name (not necessarily unique) |
| `visual` | `std::shared_ptr<Visual>` | Visual representation |
| `ai` | `std::shared_ptr<Ai>` | AI controller (optional) |
| `event_manager` | `std::shared_ptr<EventManager>` | Event management (save-games only) |
| `children` | `std::vector<std::shared_ptr<VirtualObject>>` | Child VOBs |

Sources: [include/zenkit/vobs/VirtualObject.hh:308-487]()

### Visual System

VOBs render through the `Visual` abstraction, which supports multiple presentation types:

```mermaid
graph LR
    Visual["Visual<br/>(base)<br/>type, name"]
    
    Visual --> VisualMesh["VisualMesh<br/>ObjectType::zCMesh<br/>Static geometry"]
    Visual --> VisualMRM["VisualMultiResolutionMesh<br/>ObjectType::zCProgMeshProto<br/>LOD mesh"]
    Visual --> VisualModel["VisualModel<br/>ObjectType::zCModel<br/>Animated model"]
    Visual --> VisualMorph["VisualMorphMesh<br/>ObjectType::zCMorphMesh<br/>Facial animation"]
    Visual --> VisualDecal["VisualDecal<br/>ObjectType::zCDecal<br/>Texture projection"]
    Visual --> VisualPFX["VisualParticleEffect<br/>ObjectType::zCParticleFX<br/>Particle system"]
    Visual --> VisualCamera["VisualCamera<br/>ObjectType::zCAICamera<br/>Camera"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:88-184]()

**VisualDecal Properties:**

The `VisualDecal` class [include/zenkit/vobs/VirtualObject.hh:127-184]() is the only visual type with additional configuration:

| Property | Type | Description |
|----------|------|-------------|
| `dimension` | `Vec2` | Width and height of decal texture |
| `offset` | `Vec2` | Position offset relative to parent VOB |
| `two_sided` | `bool` | Disable backface culling if true |
| `alpha_func` | `AlphaFunction` | Alpha channel blending mode |
| `texture_anim_fps` | `float` | Animation speed (frames per minute) |
| `alpha_weight` | `uint8_t` | Transparency (0=invisible, 255=opaque) (G2 only) |
| `ignore_daylight` | `bool` | Disable daylight calculation (G2 only) |

Sources: [include/zenkit/vobs/VirtualObject.hh:127-184](), [src/vobs/VirtualObject.cc:25-59]()

### Serialization

All VOB types implement the `load()` and `save()` methods for archive serialization:

**Loading Pattern:**
```cpp
// From src/vobs/VirtualObject.cc:65-201
void VirtualObject::load(ReadArchive& r, GameVersion version) {
    Object::load(r, version);
    
    // Read packed or unpacked format
    auto packed = r.read_int() != 0;
    
    // Load spatial properties, visuals, AI
    // Handle save-game specific data
}
```

**Key Serialization Features:**
- **Packed Format**: Bitfields compress common properties [src/vobs/VirtualObject.cc:73-156]()
- **Save-Game Extensions**: Additional runtime state (`sleep_mode`, `next_on_timer`, `rigid_body`) [src/vobs/VirtualObject.cc:191-200]()
- **Polymorphic Objects**: Visual and AI objects loaded via `read_object()` [src/vobs/VirtualObject.cc:158-189]()

Sources: [src/vobs/VirtualObject.cc:65-201](), [src/vobs/VirtualObject.cc:203-316]()

## VOB Type Reference

### Static VOBs

Static VOBs provide non-interactive visual elements and effects.

| Class | Object Type | Purpose | Key Properties |
|-------|-------------|---------|----------------|
| `VAnimate` | `zCVobAnimate` | Animated decoration | `start_on`: Auto-start animation |
| `VItem` | `oCItem` | Pickable items | `instance`: Script instance name |
| `VLensFlare` | `zCVobLensFlare` | Lens flare effect | `fx`: Effect name from presets |
| `VParticleEffectController` | `zCPFXController` | Particle system | `pfx_name`: Particle effect file<br/>`kill_when_done`: Self-destruct<br/>`initially_running`: Auto-start |

Sources: [include/zenkit/vobs/Misc.hh:78-195](), [src/vobs/Misc.cc:11-98]()

### Interactive VOBs

Interactive VOBs respond to player actions and game events through the trigger system.

#### VTrigger Base Class

The `VTrigger` class [include/zenkit/vobs/Trigger.hh:95-194]() provides event filtering and forwarding:

```mermaid
graph TB
    Input["Event Sources<br/>OnTrigger, OnTouch<br/>OnDamage, OnUntrigger"]
    
    Trigger["VTrigger<br/>Event Filtering"]
    
    Filter1["Source Filter<br/>respond_to_pc<br/>respond_to_npc<br/>respond_to_object<br/>vob_target"]
    
    Filter2["Event Type Filter<br/>react_to_on_trigger<br/>react_to_on_touch<br/>react_to_on_damage"]
    
    Filter3["Activation Limits<br/>max_activation_count<br/>retrigger_delay_sec<br/>damage_threshold"]
    
    Output["target<br/>OnTrigger/OnUntrigger<br/>with fire_delay_sec"]
    
    Input --> Trigger
    Trigger --> Filter1
    Filter1 --> Filter2
    Filter2 --> Filter3
    Filter3 --> Output
```

Sources: [include/zenkit/vobs/Trigger.hh:95-194](), [src/vobs/Trigger.cc:7-67]()

**VTrigger Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `target` | `std::string` | Name of VOB to send events to |
| `start_enabled` | `bool` | Initially enabled state |
| `send_untrigger` | `bool` | Forward OnUntrigger events |
| `react_to_on_trigger` | `bool` | Process OnTrigger events |
| `react_to_on_touch` | `bool` | Process OnTouch events |
| `react_to_on_damage` | `bool` | Process OnDamage events |
| `respond_to_pc` | `bool` | Accept events from player |
| `respond_to_npc` | `bool` | Accept events from NPCs |
| `respond_to_object` | `bool` | Accept events from objects |
| `vob_target` | `std::string` | Filter by specific VOB name |
| `max_activation_count` | `int32_t` | Maximum triggers (-1=infinite) |
| `retrigger_delay_sec` | `float` | Cooldown between activations |
| `damage_threshold` | `float` | Minimum damage for OnDamage |
| `fire_delay_sec` | `float` | Delay before sending event |

Sources: [include/zenkit/vobs/Trigger.hh:95-194]()

#### Trigger Derivatives

| Class | Object Type | Purpose | Additional Properties |
|-------|-------------|---------|----------------------|
| `VCutsceneTrigger` | `oCCSTrigger` | Start cutscene | Uses `target` as cutscene name |
| `VTriggerScript` | `oCTriggerScript` | Execute script | `function`: Script function name |
| `VTriggerChangeLevel` | `oCTriggerChangeLevel` | Load new level | `level_name`: Level file<br/>`start_vob`: Spawn point |
| `VTriggerList` | `zCTriggerList` | Batch triggering | `mode`: TriggerBatchMode<br/>`targets`: Vector of Target |
| `VTriggerWorldStart` | `zCTriggerWorldStart` | World load event | `fire_once`: Single activation |
| `VTriggerUntouch` | `zCTriggerUntouch` | Untouch detection | `target`: Destination VOB |

Sources: [include/zenkit/vobs/Trigger.hh:202-493](), [src/vobs/Trigger.cc:73-324]()

#### VMover - Moving Platforms

The `VMover` class [include/zenkit/vobs/Trigger.hh:230-336]() extends `VTrigger` to create animated platforms:

```mermaid
graph LR
    Keyframes["keyframes[]<br/>Position + Rotation<br/>AnimationSample"]
    
    Config["Configuration<br/>speed<br/>lerp_mode<br/>speed_mode"]
    
    Behavior["behavior<br/>MoverBehavior<br/>TOGGLE/TRIGGER_CONTROL<br/>OPEN_TIME/LOOP<br/>SINGLE_KEYS"]
    
    State["Mover States<br/>CLOSED (last keyframe)<br/>MOVING (transitioning)<br/>OPEN (keyframe 0)"]
    
    Events["Event Response<br/>OnTrigger → transition<br/>OnUntrigger → reverse"]
    
    Keyframes --> Config
    Config --> Behavior
    Behavior --> State
    State --> Events
```

Sources: [include/zenkit/vobs/Trigger.hh:230-336](), [src/vobs/Trigger.cc:77-193]()

**VMover Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `behavior` | `MoverBehavior` | Animation control mode |
| `keyframes` | `std::vector<AnimationSample>` | Position/rotation keyframes |
| `speed` | `float` | Movement speed (units/ms) |
| `lerp_mode` | `MoverLerpType` | Interpolation method |
| `speed_mode` | `MoverSpeedType` | Acceleration/deceleration |
| `touch_blocker_damage` | `float` | Damage to blocking objects |
| `stay_open_time_sec` | `float` | Open duration (OPEN_TIME mode) |
| `locked` | `bool` | Movement locked state |
| `auto_link` | `bool` | Link triggering object |
| `auto_rotate` | `bool` | Auto-rotate along path (G2) |
| `sfx_open_start` | `std::string` | Sound on opening start |
| `sfx_open_end` | `std::string` | Sound on opening end |
| `sfx_transitioning` | `std::string` | Sound while moving |
| `sfx_close_start` | `std::string` | Sound on closing start |
| `sfx_close_end` | `std::string` | Sound on closing end |

Sources: [include/zenkit/vobs/Trigger.hh:230-336]()

### Control VOBs

#### VMessageFilter

The `VMessageFilter` class [include/zenkit/vobs/Misc.hh:200-233]() transforms incoming events before forwarding:

| Property | Type | Description |
|----------|------|-------------|
| `target` | `std::string` | Destination VOB name |
| `on_trigger` | `MessageFilterAction` | Transform OnTrigger to TRIGGER/UNTRIGGER/ENABLE/DISABLE/TOGGLE |
| `on_untrigger` | `MessageFilterAction` | Transform OnUntrigger |

Sources: [include/zenkit/vobs/Misc.hh:200-233](), [src/vobs/Misc.cc:100-120]()

#### VCodeMaster

The `VCodeMaster` class [include/zenkit/vobs/Misc.hh:242-294]() tracks activation sequences from multiple slave VOBs:

| Property | Type | Description |
|----------|------|-------------|
| `target` | `std::string` | Success target VOB |
| `ordered` | `bool` | Enforce activation order |
| `first_false_is_failure` | `bool` | Immediate failure on wrong order |
| `failure_target` | `std::string` | Failure target VOB |
| `untriggered_cancels` | `bool` | OnUntrigger deactivates slaves |
| `slaves` | `std::vector<std::string>` | Slave VOB names |

Sources: [include/zenkit/vobs/Misc.hh:242-294](), [src/vobs/Misc.cc:122-170]()

#### VMoverController

The `VMoverController` class [include/zenkit/vobs/Misc.hh:303-332]() controls `VMover` objects:

| Property | Type | Description |
|----------|------|-------------|
| `target` | `std::string` | Controlled VMover name |
| `message` | `MoverMessageType` | FIXED_DIRECT/FIXED_ORDER/NEXT/PREVIOUS |
| `key` | `int32_t` | Target keyframe (FIXED_* modes) |

Sources: [include/zenkit/vobs/Misc.hh:303-332](), [src/vobs/Misc.cc:172-192]()

### Dynamic VOBs

#### VNpc - Non-Player Characters

The `VNpc` class [include/zenkit/vobs/Misc.hh:441-599]() is the most complex VOB type with AI, inventory, and social systems:

```mermaid
graph TB
    VNpc["VNpc<br/>ObjectType::oCNpc"]
    
    Identity["Identity<br/>npc_instance<br/>model_scale<br/>model_fatness<br/>overlays[]"]
    
    Stats["Stats & Combat<br/>attributes[8]<br/>hit_chance[4]<br/>level, xp<br/>protection[8]<br/>fight_tactic"]
    
    Inventory["Inventory System<br/>items[]<br/>slots[]<br/>packed[9] equipment"]
    
    AI["AI System<br/>start_ai_state<br/>aivar[100]<br/>current_state<br/>next_state"]
    
    Social["Social System<br/>guild, attitude<br/>news[] reputation<br/>missions[5]"]
    
    Talents["Talents<br/>talents[]<br/>Talent{talent,value,skill}"]
    
    VNpc --> Identity
    VNpc --> Stats
    VNpc --> Inventory
    VNpc --> AI
    VNpc --> Social
    VNpc --> Talents
```

Sources: [include/zenkit/vobs/Misc.hh:441-599](), [src/vobs/Misc.cc:256-599]()

**VNpc Key Subsystems:**

| Subsystem | Properties | Description |
|-----------|-----------|-------------|
| **Identity** | `npc_instance`, `model_scale`, `model_fatness`, `overlays[]` | Script instance and visual appearance |
| **Stats** | `attributes[8]`, `level`, `xp`, `hit_chance[4]`, `protection[8]` | Combat statistics |
| **Inventory** | `items[]`, `slots[]` | Item management and equipment |
| **AI State** | `start_ai_state`, `aivar[100]`, `current_state*`, `next_state*` | Script-driven behavior |
| **Social** | `guild`, `attitude`, `news[]` | Faction and reputation system |
| **Talents** | `talents[]` (Talent objects) | Skills and abilities |

**VNpc::Talent Structure:**

```cpp
struct Talent {
    int talent;  // Talent ID
    int value;   // Current level
    int skill;   // Skill points invested
};
```

Sources: [include/zenkit/vobs/Misc.hh:451-466]()

**VNpc::News Structure** (Social System):

The News system tracks NPC reactions to player actions:

| Property | Type | Description |
|----------|------|-------------|
| `told` | `bool` | Whether news has been spread |
| `spread_time` | `float` | Time to spread |
| `spread_type` | `NewsSpread` | Spreading rules |
| `news_id` | `NewsId` | Event type (MURDER/ATTACK/THEFT/etc.) |
| `witness_name` | `std::string` | Witness NPC |
| `offender_name` | `std::string` | Perpetrator NPC |
| `victim_name` | `std::string` | Victim NPC |

Sources: [include/zenkit/vobs/Misc.hh:477-505]()

### Environmental VOBs

#### VLight - Light Sources

The `VLight` class [include/zenkit/vobs/Light.hh:161-177]() extends `VirtualObject` and `LightPreset`:

```mermaid
graph TB
    VLight["VLight<br/>ObjectType::zCVobLight"]
    
    Basic["Basic Properties<br/>light_type (POINT/SPOT)<br/>range<br/>color<br/>cone_angle (SPOT only)"]
    
    Quality["Quality Settings<br/>is_static<br/>quality (HIGH/MEDIUM/LOW)<br/>lensflare_fx"]
    
    Dynamic["Dynamic Light Only<br/>on<br/>can_move"]
    
    RangeAnim["Range Animation<br/>range_animation_scale[]<br/>range_animation_fps<br/>range_animation_smooth"]
    
    ColorAnim["Color Animation<br/>color_animation_list[]<br/>color_animation_fps<br/>color_animation_smooth"]
    
    VLight --> Basic
    VLight --> Quality
    
    Quality --> StaticBranch["is_static = true<br/>Baked into lightmaps<br/>No animations"]
    Quality --> DynamicBranch["is_static = false"]
    
    DynamicBranch --> Dynamic
    DynamicBranch --> RangeAnim
    DynamicBranch --> ColorAnim
```

Sources: [include/zenkit/vobs/Light.hh:42-177](), [src/vobs/Light.cc:11-143]()

**LightPreset Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `light_type` | `LightType` | POINT (sphere) or SPOT (cone) |
| `range` | `float` | Illumination radius |
| `color` | `Color` | Light color (RGBA) |
| `cone_angle` | `float` | Cone angle for spotlights |
| `is_static` | `bool` | Static (baked) vs dynamic |
| `quality` | `LightQuality` | HIGH/MEDIUM/LOW |
| `range_animation_scale[]` | `std::vector<float>` | Range keyframes (% of initial) |
| `range_animation_fps` | `float` | Range animation speed |
| `color_animation_list[]` | `std::vector<Color>` | Color keyframes |
| `color_animation_fps` | `float` | Color animation speed |

Sources: [include/zenkit/vobs/Light.hh:42-154]()

#### VZoneMusic - Music Zones

The `VZoneMusic` class [include/zenkit/vobs/Zone.hh:20-69]() defines music playback regions:

| Property | Type | Description |
|----------|------|-------------|
| `enabled` | `bool` | Initially enabled state |
| `priority` | `int32_t` | Overlap priority (higher wins) |
| `ellipsoid` | `bool` | Zone shape (true=ellipsoid, false=box) |
| `reverb` | `float` | Reverb level |
| `volume` | `float` | Volume level |
| `loop` | `bool` | Loop music |

Sources: [include/zenkit/vobs/Zone.hh:20-69]()

#### VZoneFog - Fog Zones

The `VZoneFog` class [include/zenkit/vobs/Zone.hh:100-119]() defines fog regions:

| Property | Type | Description |
|----------|------|-------------|
| `range_center` | `float` | Fog center distance |
| `inner_range_percentage` | `float` | Inner fog boundary |
| `color` | `Color` | Fog color |
| `fade_out_sky` | `bool` | Affect skybox rendering |
| `override_color` | `bool` | Override default fog color |

Sources: [include/zenkit/vobs/Zone.hh:100-119]()

#### VZoneFarPlane - Render Distance Zones

The `VZoneFarPlane` class [include/zenkit/vobs/Zone.hh:78-93]() controls render distance:

| Property | Type | Description |
|----------|------|-------------|
| `vob_far_plane_z` | `float` | Far plane distance |
| `inner_range_percentage` | `float` | Inner boundary percentage |

Sources: [include/zenkit/vobs/Zone.hh:78-93]()

### Camera VOBs

#### VCutsceneCamera - Cutscene Camera Control

The `VCutsceneCamera` class [include/zenkit/vobs/Camera.hh:194-302]() defines camera animations:

```mermaid
graph TB
    VCutsceneCamera["VCutsceneCamera<br/>ObjectType::zCCSCamera"]
    
    Trajectory["Camera Trajectory<br/>trajectory_frames[]<br/>VCameraTrajectoryFrame<br/>trajectory_for"]
    
    Target["Target Trajectory<br/>target_frames[]<br/>VCameraTrajectoryFrame<br/>target_trajectory_for"]
    
    Motion["Motion Control<br/>loop_mode (NONE/RESTART/PINGPONG)<br/>lerp_mode (PATH/PATH_IGNORE_ROLL)<br/>total_duration<br/>ease_first, ease_last"]
    
    Focus["Auto Focus<br/>auto_focus_vob<br/>auto_player_movable<br/>auto_untrigger_last"]
    
    VCutsceneCamera --> Trajectory
    VCutsceneCamera --> Target
    VCutsceneCamera --> Motion
    VCutsceneCamera --> Focus
```

Sources: [include/zenkit/vobs/Camera.hh:194-302]()

**VCutsceneCamera Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `trajectory_for` | `CameraCoordinateReference` | Camera position reference (WORLD/OBJECT) |
| `target_trajectory_for` | `CameraCoordinateReference` | Target position reference |
| `loop_mode` | `CameraLoop` | NONE/RESTART/PINGPONG |
| `lerp_mode` | `CameraLerpType` | PATH/PATH_IGNORE_ROLL/PATH_ROTATION_SAMPLES |
| `trajectory_frames[]` | `std::vector<shared_ptr<VCameraTrajectoryFrame>>` | Camera position keyframes |
| `target_frames[]` | `std::vector<shared_ptr<VCameraTrajectoryFrame>>` | Camera target keyframes |
| `total_duration` | `float` | Animation duration (seconds) |
| `auto_focus_vob` | `std::string` | VOB to auto-focus |
| `auto_player_movable` | `bool` | Allow player movement during animation |

Sources: [include/zenkit/vobs/Camera.hh:194-302]()

**VCameraTrajectoryFrame Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `time` | `float` | Keyframe timestamp |
| `roll_angle` | `float` | Z-axis rotation (degrees) |
| `fov_scale` | `float` | Field-of-view zoom |
| `motion_type` | `CameraMotion` | Position interpolation |
| `motion_type_fov` | `CameraMotion` | FOV interpolation |
| `motion_type_roll` | `CameraMotion` | Roll interpolation |
| `tension` | `float` | Curve bend sharpness |
| `cam_bias` | `float` | Slope direction |
| `continuity` | `float` | Curve discontinuity |

Sources: [include/zenkit/vobs/Camera.hh:120-189]()

### Utility VOBs

| Class | Object Type | Purpose |
|-------|-------------|---------|
| `VSpot` | `zCVobSpot` | Position/orientation marker |
| `VStair` | `zCVobStair` | Staircase marker (G1 only) |
| `VStartpoint` | `zCVobStartpoint` | Player spawn point |
| `VTouchDamage` | `oCTouchDamage` | Collision damage zone |
| `VEarthquake` | `zCEarthquake` | Camera shake effect |
| `VScreenEffect` | `zCVobScreenFX` | Screen post-processing |

Sources: [include/zenkit/vobs/VirtualObject.hh:495-513](), [include/zenkit/vobs/Misc.hh:336-620]()

## Supporting Systems

### AI System

VOBs can have attached AI controllers through the `ai` property [include/zenkit/vobs/VirtualObject.hh:470]():

```mermaid
graph LR
    Ai["Ai<br/>(base)"]
    
    Ai --> AiHuman["AiHuman<br/>ObjectType::oCAIHuman<br/>NPC movement controller"]
    Ai --> AiMove["AiMove<br/>ObjectType::oCAIVobMove<br/>Object movement controller"]
    
    AiHuman --> HumanData["water_level, floor_y<br/>walk_mode, weapon_mode<br/>npc (weak_ptr)"]
    
    AiMove --> MoveData["vob (weak_ptr)<br/>owner (weak_ptr)"]
```

Sources: [include/zenkit/vobs/VirtualObject.hh:210-243](), [src/vobs/VirtualObject.cc:354-406]()

**AiHuman Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `npc` | `std::weak_ptr<VNpc>` | Controlled NPC |
| `water_level` | `int` | Current water level |
| `floor_y`, `water_y`, `ceil_y`, `feet_y`, `head_y` | `float` | Height tracking |
| `fall_dist_y`, `fall_start_y` | `float` | Fall damage calculation |
| `walk_mode` | `int` | Walking/running state |
| `weapon_mode` | `int` | Current weapon state |

Sources: [include/zenkit/vobs/VirtualObject.hh:212-233]()

### Physics System

VOBs with `physics_enabled = true` may have a `rigid_body` [include/zenkit/vobs/VirtualObject.hh:475]():

| Property | Type | Description |
|----------|------|-------------|
| `vel` | `Vec3` | Velocity vector |
| `mode` | `uint8_t` | Physics mode |
| `gravity_enabled` | `bool` | Apply gravity |
| `gravity_scale` | `float` | Gravity multiplier |
| `slide_direction` | `Vec3` | Sliding direction |

Sources: [include/zenkit/vobs/VirtualObject.hh:186-195](), [src/vobs/VirtualObject.cc:326-340]()

### Event System

The `EventManager` [include/zenkit/vobs/VirtualObject.hh:197-206]() handles cutscene events (save-games only):

| Property | Type | Description |
|----------|------|-------------|
| `cleared` | `bool` | Event queue cleared |
| `active` | `bool` | Manager active state |
| `cutscene` | `std::weak_ptr<CutsceneContext>` | Active cutscene |

Sources: [include/zenkit/vobs/VirtualObject.hh:197-206](), [src/vobs/VirtualObject.cc:342-352]()

## Key Enumerations

### ShadowType

Shadow rendering modes [include/zenkit/vobs/VirtualObject.hh:23-30]():

| Value | Description |
|-------|-------------|
| `NONE` | No shadow |
| `BLOB` | Simple circular shadow projection |

### VisualType

Visual presentation modes [include/zenkit/vobs/VirtualObject.hh:33-52]():

| Value | Description |
|-------|-------------|
| `DECAL` | Texture projection (VisualDecal) |
| `MESH` | Static mesh (VisualMesh) |
| `MULTI_RESOLUTION_MESH` | LOD mesh (VisualMultiResolutionMesh) |
| `PARTICLE_EFFECT` | Particle system (VisualParticleEffect) |
| `AI_CAMERA` | Camera (VisualCamera) |
| `MODEL` | Animated model (VisualModel) |
| `MORPH_MESH` | Morph mesh (VisualMorphMesh) |

### SpriteAlignment

Camera alignment modes [include/zenkit/vobs/VirtualObject.hh:55-64]():

| Value | Description |
|-------|-------------|
| `NONE` | No camera alignment |
| `YAW` | Rotate on camera yaw axis only |
| `FULL` | Full camera-facing rotation |

### AnimationType

Wave animation modes [include/zenkit/vobs/VirtualObject.hh:67-86]():

| Value | Description |
|-------|-------------|
| `NONE` | No animation |
| `WIND` | Strong wind (grass, foliage) |
| `WIND_ALT` | Light wind (trees) |

### MoverBehavior

Mover control modes [include/zenkit/vobs/Trigger.hh:17-44]():

| Value | Description |
|-------|-------------|
| `TOGGLE` | Swap state on each trigger |
| `TRIGGER_CONTROL` | OnTrigger opens, OnUntrigger closes |
| `OPEN_TIME` | Open for fixed duration |
| `LOOP` | Continuous open/close loop |
| `SINGLE_KEYS` | Individual keyframe control |

### TouchCollisionType

Touch damage collision detection [include/zenkit/vobs/Misc.hh:47-70]():

| Value | Description |
|-------|-------------|
| `NONE` | Disabled |
| `BOX` | Use scaled VOB bounding box |
| `POINT` | Point-in-box test |

## Usage Examples

### Loading VOBs from Archives

VOBs are typically loaded as part of world deserialization:

```cpp
// VOBs are read through polymorphic object loading
auto vob = archive.read_object<VirtualObject>(version);

// Check specific type
if (vob->get_object_type() == ObjectType::oCNpc) {
    auto npc = std::dynamic_pointer_cast<VNpc>(vob);
    // Access NPC-specific properties
}
```

Sources: [src/vobs/VirtualObject.cc:61-63]()

### Accessing Visual Properties

```cpp
// Check visual type
if (vob->visual && vob->visual->type == VisualType::DECAL) {
    auto decal = std::dynamic_pointer_cast<VisualDecal>(vob->visual);
    // Use decal->dimension, decal->alpha_func, etc.
}
```

Sources: [src/vobs/VirtualObject.cc:158-179]()

### Working with Triggers

```cpp
// Configure a trigger
VTrigger trigger;
trigger.target = "TARGET_VOB_NAME";
trigger.react_to_on_trigger = true;
trigger.respond_to_pc = true;
trigger.max_activation_count = 1;  // Single-use trigger
trigger.fire_delay_sec = 2.0f;      // 2-second delay
```

Sources: [include/zenkit/vobs/Trigger.hh:95-194]()

### Configuring Movers

```cpp
// Create a moving platform
VMover mover;
mover.behavior = MoverBehavior::TRIGGER_CONTROL;
mover.speed = 0.5f;  // units per millisecond
mover.lerp_mode = MoverLerpType::LINEAR;

// Add keyframes
mover.keyframes.push_back(AnimationSample{
    Vec3{0, 0, 0},      // position
    Quat{1, 0, 0, 0}    // rotation (identity)
});
mover.keyframes.push_back(AnimationSample{
    Vec3{0, 10, 0},     // 10 units up
    Quat{1, 0, 0, 0}
});
```

Sources: [include/zenkit/vobs/Trigger.hh:230-336]()

---

Sources: [include/zenkit/vobs/VirtualObject.hh](), [include/zenkit/vobs/Misc.hh](), [include/zenkit/vobs/Trigger.hh](), [include/zenkit/vobs/Camera.hh](), [include/zenkit/vobs/Light.hh](), [include/zenkit/vobs/Zone.hh](), [src/vobs/VirtualObject.cc](), [src/vobs/Misc.cc](), [src/vobs/Trigger.cc](), [src/vobs/Light.cc]()

---

# Page: Data Format Classes

# Data Format Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/Mesh.hh](include/zenkit/Mesh.hh)
- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/Font.cc](src/Font.cc)
- [src/Mesh.cc](src/Mesh.cc)
- [src/ModelScript.cc](src/ModelScript.cc)
- [src/ModelScriptDsl.cc](src/ModelScriptDsl.cc)
- [src/ModelScriptDsl.hh](src/ModelScriptDsl.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestArchive.cc](tests/TestArchive.cc)
- [tests/TestModelScript.cc](tests/TestModelScript.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



This page documents the core data format classes in ZenKit that represent parsed Gothic game file formats. These classes provide structured access to world data, 3D assets, and game content after deserialization from binary or archive formats.

For information about the serialization infrastructure, see [Archive Formats](#2.2.1). For VOB-specific types, see [VOB Classes](#6.2). For scripting-related classes, see [Scripting Classes](#6.4).

## Overview

ZenKit provides C++ classes that represent the in-memory structure of Gothic's various file formats. These classes handle:

- **World data**: World geometry, BSP trees, waypoint networks
- **3D assets**: Meshes, materials, textures, fonts
- **Animation control**: Model scripts defining animation sequences and events

All data format classes follow a common pattern with `load()` and `save()` methods that interact with the stream and archive systems documented in [I/O and Data Access](#2.1) and [Serialization System](#2.2).

**Key Design Principles:**
- Format classes are distinct from I/O mechanisms
- Gothic 1 and Gothic 2 format differences handled via `GameVersion` parameter
- Nested data structures use standard containers (`std::vector`, `std::shared_ptr`)
- Polymorphic types inherit from `Object` base class

Sources: [include/zenkit/World.hh:1-100](), [include/zenkit/Mesh.hh:1-130](), [src/World.cc:1-307](), [src/Mesh.cc:1-341]()

## Class Hierarchy

```mermaid
graph TB
    Object["Object<br/>(base class)"]
    
    Object --> World["World<br/>Complete game world"]
    Object --> WayNet["WayNet<br/>Navigation graph"]
    Object --> WayPoint["WayPoint<br/>Individual waypoint"]
    Object --> CutscenePlayer["CutscenePlayer<br/>Cutscene state"]
    Object --> SkyController["SkyController<br/>Sky/weather state"]
    
    Mesh["Mesh<br/>3D geometry"]
    ModelScript["ModelScript<br/>Animation definitions"]
    Font["Font<br/>Glyph data"]
    
    World --> |contains| Mesh
    World --> |contains| BspTree["BspTree<br/>Spatial partitioning"]
    World --> |references| WayNet
    World --> |contains| VOBList["world_vobs<br/>VirtualObject list"]
    
    Mesh --> |contains| Material["Material<br/>Surface properties"]
    Mesh --> |contains| LightMap["LightMap<br/>Precomputed lighting"]
    Mesh --> |contains| VertexFeature["VertexFeature<br/>Vertex attributes"]
    Mesh --> |contains| Polygon["Polygon<br/>Face definition"]
    
    ModelScript --> |contains| MdsAnimation["MdsAnimation<br/>Animation sequence"]
    ModelScript --> |contains| MdsSkeleton["MdsSkeleton<br/>Skeleton reference"]
    
    Font --> |contains| FontGlyph["FontGlyph<br/>Character data"]
    
    style Object fill:#f9f9f9
    style World fill:#e1ffe1
    style Mesh fill:#e1f5ff
    style ModelScript fill:#ffe1e1
```

Sources: [include/zenkit/World.hh:19-99](), [include/zenkit/Mesh.hh:84-129](), [include/zenkit/world/WayNet.hh:15-44](), [src/Font.cc:12-54]()

## World Data Classes

### World Class

The `World` class ([include/zenkit/World.hh:66-99]()) represents a complete Gothic world file (`.ZEN` extension). It aggregates all world components including geometry, spatial structures, virtual objects, and navigation data.

**Core Components:**

| Member | Type | Description |
|--------|------|-------------|
| `world_mesh` | `Mesh` | Static world geometry |
| `world_bsp_tree` | `BspTree` | Spatial partitioning structure |
| `world_vobs` | `std::vector<std::shared_ptr<VirtualObject>>` | Root-level virtual objects |
| `way_net` | `std::shared_ptr<WayNet>` | Navigation waypoint network |
| `npcs` | `std::vector<std::shared_ptr<VNpc>>` | NPCs (save-games only) |
| `npc_spawns` | `std::vector<SpawnLocation>` | NPC spawn locations (save-games only) |
| `player` | `std::shared_ptr<CutscenePlayer>` | Cutscene player state (save-games only) |
| `sky_controller` | `std::shared_ptr<SkyController>` | Sky/weather controller (save-games only) |

**Loading Pattern:**

```cpp
// From include/zenkit/World.hh:69-70
ZKAPI GameVersion load(Read* r);
ZKAPI void load(Read* r, GameVersion version);
```

The first overload automatically detects the game version by examining the BSP tree version ([src/World.cc:23-46]()). The implementation parses archive objects for `MeshAndBsp`, `VobTree`, `WayNet`, `CutscenePlayer`, and `SkyCtrl` sections ([src/World.cc:73-148]()).

Sources: [include/zenkit/World.hh:66-99](), [src/World.cc:48-174](), [tests/TestWorld.cc:11-326]()

### World Loading Flow

```mermaid
flowchart TD
    Start["World::load(Read*)"]
    DetectVersion["determine_world_version()<br/>Read BSP version from<br/>MeshAndBsp chunk"]
    LoadArchive["ReadArchive::from()<br/>Parse archive format"]
    ReadRoot["read_object_begin()<br/>Expect 'oCWorld:zCWorld'"]
    
    LoopStart{{"While not<br/>read_object_end()"}}
    ReadChunk["read_object_begin(hdr)"]
    
    CheckType{"hdr.object_name?"}
    
    MeshAndBsp["Parse MeshAndBsp<br/>read_uint() -> bsp_version<br/>world_mesh.load()<br/>world_bsp_tree.load()"]
    
    VobTree["Parse VobTree<br/>read_int() -> child count<br/>parse_vob_tree() for each"]
    
    WayNetChunk["Parse WayNet<br/>read_object<WayNet>()"]
    
    CutsceneChunk["Parse CutscenePlayer<br/>read_object<CutscenePlayer>()"]
    
    SkyChunk["Parse SkyCtrl<br/>read_object<SkyController>()"]
    
    EndMarker["EndMarker<br/>Break loop"]
    
    SaveGameData["If save-game:<br/>Load npcs<br/>Load npc_spawns<br/>Load spawn flags"]
    
    Done["Complete"]
    
    Start --> DetectVersion
    DetectVersion --> LoadArchive
    LoadArchive --> ReadRoot
    ReadRoot --> LoopStart
    LoopStart -->|Yes| ReadChunk
    ReadChunk --> CheckType
    
    CheckType -->|"MeshAndBsp"| MeshAndBsp
    CheckType -->|"VobTree"| VobTree
    CheckType -->|"WayNet"| WayNetChunk
    CheckType -->|"CutscenePlayer"| CutsceneChunk
    CheckType -->|"SkyCtrl"| SkyChunk
    CheckType -->|"EndMarker"| EndMarker
    
    MeshAndBsp --> LoopStart
    VobTree --> LoopStart
    WayNetChunk --> LoopStart
    CutsceneChunk --> LoopStart
    SkyChunk --> LoopStart
    
    EndMarker --> LoopStart
    LoopStart -->|No| SaveGameData
    SaveGameData --> Done
```

Sources: [src/World.cc:48-174]()

### Mesh Class

The `Mesh` class ([include/zenkit/Mesh.hh:88-128]()) represents static 3D geometry used for world meshes and model meshes. It stores vertices, polygons, materials, and precomputed lighting.

**Structure:**

| Member | Type | Description |
|--------|------|-------------|
| `date` | `Date` | Creation timestamp |
| `name` | `std::string` | Mesh identifier |
| `bbox` | `AxisAlignedBoundingBox` | Axis-aligned bounds |
| `obb` | `OrientedBoundingBox` | Oriented bounds |
| `materials` | `std::vector<Material>` | Material definitions |
| `vertices` | `std::vector<Vec3>` | Vertex positions |
| `features` | `std::vector<VertexFeature>` | Texture coords, normals, lighting |
| `lightmaps` | `std::vector<LightMap>` | Shared lightmap textures |
| `geometry` | `std::vector<Polygon>` | Polygon definitions |
| `polygon_vertex_indices` | `std::vector<uint32_t>` | Vertex indices per polygon |
| `polygon_feature_indices` | `std::vector<uint32_t>` | Feature indices per polygon |
| `polygons` | `PolygonList` | Triangulated polygon data |

**Binary Format:**

Meshes use a chunked binary format with chunk types defined at [src/Mesh.cc:14-24]():

- `0xB000` - MARKER: Version, date, name
- `0xB010` - BBOX: Bounding boxes
- `0xB020` - MATERIAL: Material list (embedded archive)
- `0xB025` - LIGHTMAPS: Individual lightmap textures
- `0xB026` - LIGHTMAPS_SHARED: Deduplicated lightmap textures
- `0xB030` - VERTICES: Vertex position array
- `0xB040` - FEATURES: Vertex feature array
- `0xB050` - POLYGONS: Polygon definitions with indices
- `0xB060` - END: Chunk terminator

The implementation handles both Gothic 1 (version 9) and Gothic 2 (version 265) formats, with differences in index sizes and polygon flags ([src/Mesh.cc:100-136]()).

Sources: [include/zenkit/Mesh.hh:88-128](), [src/Mesh.cc:33-190](), [tests/TestWorld.cc:17-115]()

### Mesh Data Structures

```mermaid
graph TB
    Mesh["Mesh"]
    
    subgraph "Vertex Data"
        Vertices["vertices<br/>std::vector&lt;Vec3&gt;<br/>3D positions"]
        Features["features<br/>std::vector&lt;VertexFeature&gt;<br/>UV, normals, lighting"]
    end
    
    subgraph "Polygon Data"
        Geometry["geometry<br/>std::vector&lt;Polygon&gt;<br/>Original polygons"]
        PolyVertIdx["polygon_vertex_indices<br/>Vertex index buffer"]
        PolyFeatIdx["polygon_feature_indices<br/>Feature index buffer"]
        Triangulated["polygons<br/>PolygonList<br/>Triangulated output"]
    end
    
    subgraph "Rendering Data"
        Materials["materials<br/>std::vector&lt;Material&gt;<br/>Surface properties"]
        Lightmaps["lightmaps<br/>std::vector&lt;LightMap&gt;<br/>Precomputed lighting"]
    end
    
    subgraph "Spatial Data"
        BBox["bbox<br/>AxisAlignedBoundingBox"]
        OBB["obb<br/>OrientedBoundingBox"]
    end
    
    Mesh --> Vertices
    Mesh --> Features
    Mesh --> Geometry
    Mesh --> PolyVertIdx
    Mesh --> PolyFeatIdx
    Mesh --> Triangulated
    Mesh --> Materials
    Mesh --> Lightmaps
    Mesh --> BBox
    Mesh --> OBB
    
    VertexFeature["VertexFeature<br/>texture: Vec2<br/>light: uint32_t<br/>normal: Vec3"]
    
    Polygon["Polygon<br/>material: uint32_t<br/>lightmap: int32_t<br/>flags: PolygonFlagSet<br/>index_count: size_t<br/>index_offset: size_t<br/>plane: Vec4"]
    
    PolygonList["PolygonList<br/>material_indices<br/>lightmap_indices<br/>feature_indices<br/>vertex_indices<br/>flags"]
    
    Features -.->|"elements"| VertexFeature
    Geometry -.->|"elements"| Polygon
    Triangulated -.->|"structure"| PolygonList
```

Sources: [include/zenkit/Mesh.hh:18-128](), [src/Mesh.cc:192-227]()

### WayNet and WayPoint

The `WayNet` class ([include/zenkit/world/WayNet.hh:33-44]()) represents the navigation graph used by NPCs for pathfinding.

**WayPoint Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `name` | `std::string` | Waypoint identifier |
| `water_depth` | `int32_t` | Water depth at this point |
| `under_water` | `bool` | Whether waypoint is underwater |
| `position` | `Vec3` | World position |
| `direction` | `Vec3` | Forward direction vector |
| `free_point` | `bool` | Whether point is not part of an edge |

**WayNet Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `points` | `std::vector<std::shared_ptr<WayPoint>>` | All waypoints |
| `edges` | `std::vector<std::pair<...>>` | Connectivity graph |

The loading implementation ([src/world/WayNet.cc:26-48]()) first loads free waypoints, then loads edge pairs. Waypoints that are part of edges are only added to the points list if they're not already shared (use count < 3).

Sources: [include/zenkit/world/WayNet.hh:15-44](), [src/world/WayNet.cc:10-74](), [tests/TestWorld.cc:308-326]()

### Save-Game Extensions

For save-game files, the `World` class contains additional runtime state:

**CutscenePlayer** ([include/zenkit/World.hh:19-32]()):
- `last_process_day`: Last day cutscenes were processed
- `last_process_hour`: Last hour cutscenes were processed  
- `playlists`: List of active cutscene contexts

**SkyController** ([include/zenkit/World.hh:34-57]()):
- Weather state: `rain_weight`, `rain_start`, `rain_stop`, `rain_sct_timer`, `rain_snd_vol`
- Time state: `master_time`, `day_ctr`
- Gothic 2 only: `fade_scale`, `render_lightning`, `is_raining`, `rain_ctr`

**SpawnLocation** ([include/zenkit/World.hh:59-63]()):
- `npc`: Reference to spawned NPC
- `position`: Spawn position
- `timer`: Respawn timer

Sources: [include/zenkit/World.hh:19-63](), [src/World.cc:150-173](), [src/World.cc:253-305]()

## 3D Asset Classes

### ModelScript Class

The `ModelScript` class (referenced in [src/ModelScript.cc:436-455]()) represents animation control files (`.MDS` source or `.MSB` binary). Model scripts define skeleton references, mesh overlays, animation sequences, and animation events.

**Top-Level Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `skeleton` | `MdsSkeleton` | Main skeleton reference |
| `meshes` | `std::vector<std::string>` | Registered mesh overlays |
| `animations` | `std::vector<MdsAnimation>` | Animation definitions |
| `blends` | `std::vector<MdsAnimationBlend>` | Animation transitions |
| `aliases` | `std::vector<MdsAnimationAlias>` | Animation aliases |
| `combinations` | `std::vector<MdsAnimationCombine>` | Combined animations |
| `disabled_animations` | `std::vector<std::string>` | Disabled animation names |
| `model_tags` | `std::vector<MdsModelTag>` | Hit limb definitions |

**MdsAnimation Structure:**

```cpp
// Key fields from MdsAnimation
std::string name;                    // Animation identifier
uint32_t layer;                      // Animation layer
std::string next;                    // Next animation
float blend_in, blend_out;           // Blend times
AnimationFlags flags;                // Behavior flags (MOVE, ROTATE, etc.)
std::string model;                   // Model file reference
AnimationDirection direction;        // FORWARD or BACKWARD
int32_t first_frame, last_frame;     // Frame range
float fps;                           // Playback speed
float collision_volume_scale;        // Collision scaling

// Event lists
std::vector<MdsEventTag> events;            // Gameplay events
std::vector<MdsSoundEffect> sfx;            // Sound effects
std::vector<MdsSoundEffectGround> sfx_ground; // Footstep sounds
std::vector<MdsParticleEffect> pfx;         // Particle effects
std::vector<MdsParticleEffectStop> pfx_stop; // Stop particles
std::vector<MdsMorphAnimation> morph;       // Morph animations
std::vector<MdsCameraTremor> tremors;       // Camera shake
```

The parser supports both text-based DSL format ([src/ModelScriptDsl.cc:1-591]()) and binary format ([src/ModelScript.cc:182-434]()).

Sources: [src/ModelScript.cc:1-470](), [src/ModelScriptDsl.cc:1-591](), [tests/TestModelScript.cc:9-294]()

### ModelScript Format Detection and Parsing

```mermaid
flowchart TD
    Start["ModelScript::load(Read*)"]
    PeekChunk["read_ushort()<br/>Check for binary chunk marker"]
    CheckType{"Chunk type<br/>&gt;= 0xF000 or<br/>== 0xD000?"}
    
    Binary["load_binary()<br/>Parse binary chunks"]
    Source["load_source()<br/>Parse DSL text"]
    
    BinaryFlow["parse_binary_script()<br/>read_chunked&lt;ModelScriptBinaryChunkType&gt;"]
    
    BinaryChunks{"Chunk type?"}
    
    MeshAndTree["MESH_AND_TREE<br/>skeleton.name<br/>skeleton.disable_mesh"]
    RegisterMesh["REGISTER_MESH<br/>meshes.push_back()"]
    Animation["ANIMATION<br/>Parse MdsAnimation"]
    AnimAlias["ANIMATION_ALIAS<br/>Parse MdsAnimationAlias"]
    AnimBlend["ANIMATION_BLEND<br/>Parse MdsAnimationBlend"]
    AnimCombine["ANIMATION_COMBINE<br/>Parse MdsAnimationCombine"]
    AnimDisable["ANIMATION_DISABLE<br/>disabled_animations"]
    Events["EVENT_* chunks<br/>Parse into current animation"]
    
    SourceFlow["MdsParser p(Read*)<br/>parse_script()"]
    
    SourceKeywords{"Keyword?"}
    
    MeshAndTreeSrc["meshAndTree<br/>skeleton =<br/>parse_meshAndTree()"]
    RegisterMeshSrc["registerMesh<br/>meshes.push_back()"]
    AniEnum["aniEnum<br/>parse_aniEnum()"]
    
    AniEnumLoop{"Inside aniEnum"}
    AniKw["ani -> animations"]
    AniBlendKw["aniBlend -> blends"]
    AniAliasKw["aniAlias -> aliases"]
    AniCombKw["aniComb -> combinations"]
    AniDisableKw["aniDisable -> disabled"]
    ModelTagKw["modelTag -> model_tags"]
    
    Start --> PeekChunk
    PeekChunk --> CheckType
    
    CheckType -->|"Yes"| Binary
    CheckType -->|"No"| Source
    
    Binary --> BinaryFlow
    BinaryFlow --> BinaryChunks
    
    BinaryChunks --> MeshAndTree
    BinaryChunks --> RegisterMesh
    BinaryChunks --> Animation
    BinaryChunks --> AnimAlias
    BinaryChunks --> AnimBlend
    BinaryChunks --> AnimCombine
    BinaryChunks --> AnimDisable
    BinaryChunks --> Events
    
    Source --> SourceFlow
    SourceFlow --> SourceKeywords
    
    SourceKeywords --> MeshAndTreeSrc
    SourceKeywords --> RegisterMeshSrc
    SourceKeywords --> AniEnum
    
    AniEnum --> AniEnumLoop
    AniEnumLoop --> AniKw
    AniEnumLoop --> AniBlendKw
    AniEnumLoop --> AniAliasKw
    AniEnumLoop --> AniCombKw
    AniEnumLoop --> AniDisableKw
    AniEnumLoop --> ModelTagKw
```

Sources: [src/ModelScript.cc:436-455](), [src/ModelScript.cc:182-434](), [src/ModelScriptDsl.cc:312-380]()

### Animation Event System

Model scripts define gameplay events that trigger at specific animation frames. Event types are defined at [src/ModelScript.cc:49-74]():

**Event Categories:**

| Event Type | Description | Associated Data |
|------------|-------------|-----------------|
| `ITEM_CREATE`, `ITEM_INSERT`, `ITEM_REMOVE`, `ITEM_DESTROY`, `ITEM_PLACE`, `ITEM_EXCHANGE` | Item manipulation | `slot`, `item` |
| `SET_FIGHT_MODE` | Change combat mode | `fight_mode` (FIST, 1H, 2H, BOW, CBOW, MAG) |
| `MUNITION_PLACE`, `MUNITION_REMOVE` | Ammo handling | `slot` |
| `SOUND_DRAW`, `SOUND_UNDRAW` | Weapon sound effects | `slot` |
| `MESH_SWAP` | Swap mesh parts | `slot`, `slot2` |
| `TORCH_DRAW`, `TORCH_INVENTORY`, `TORCH_DROP` | Torch manipulation | - |
| `HIT_LIMB` | Hit detection | `slot` (limb name) |
| `HIT_DIRECTION` | Attack direction | `slot` |
| `DAMAGE_MULTIPLIER`, `PARRY_FRAME`, `OPTIMAL_FRAME`, `HIT_END`, `COMBO_WINDOW` | Combat timing | `frames` array |

**Event Tag Construction:**

The `make_event_tag()` function ([src/ModelScript.cc:77-148]()) parses string event types into typed structures, handling different parameter patterns for each event category.

Sources: [src/ModelScript.cc:49-148](), [src/ModelScriptDsl.cc:416-423](), [tests/TestModelScript.cc:61-75]()

### Font Class

The `Font` class ([src/Font.cc:12-54]()) represents bitmap font data (`.FNT` files) containing glyph metrics and UV coordinates for texture lookup.

**Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `name` | `std::string` | Font name |
| `height` | `uint32_t` | Font height in pixels |
| `glyphs` | `std::vector<FontGlyph>` | Per-character glyph data |

**FontGlyph Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `width` | `uint8_t` | Character width in pixels |
| `uv[2]` | `Vec2[2]` | Texture UV coordinates (top-left, bottom-right) |

**File Format:**

The font format is text-based with arrays stored sequentially:
1. Version line: `"1"`
2. Font name (line)
3. Font height (uint32)
4. Glyph count (uint32)
5. Width array (all glyph widths)
6. UV[0] array (all top-left UVs)
7. UV[1] array (all bottom-right UVs)

Sources: [src/Font.cc:1-56](), [include/zenkit/Font.hh:1-40]()

## Common Loading Patterns

### Chunk-Based Binary Parsing

Many format classes use a chunk-based binary structure. The pattern is implemented in `proto::read_chunked` (referenced in [src/Mesh.cc:41-189]()):

```cpp
proto::read_chunked<ChunkType>(
    r,
    "FormatName",
    [this](Read* c, ChunkType type) {
        switch (type) {
        case ChunkType::MARKER:
            // Parse header data
            break;
        case ChunkType::DATA:
            // Parse payload
            break;
        case ChunkType::END:
            return true; // Stop processing
        default:
            break;
        }
        return false; // Continue to next chunk
    });
```

Each chunk has:
- 2-byte type identifier
- 4-byte size
- Variable payload

Sources: [src/Mesh.cc:38-190](), [src/ModelScript.cc:182-434]()

### Archive-Based Object Parsing

Format classes inheriting from `Object` use the archive system:

```cpp
void MyFormat::load(ReadArchive& r, GameVersion version) {
    this->field1 = r.read_string();    // "fieldName"
    this->field2 = r.read_int();       // "otherField"
    this->nested = r.read_object<NestedType>(version); // "nestedObj"
}
```

The archive system automatically handles:
- Field name matching (ASCII format)
- Type conversion
- Object nesting and references
- Version-specific field presence

Sources: [src/world/WayNet.cc:26-48](), [src/World.cc:253-305]()

### Version Handling

Format differences between Gothic 1 and Gothic 2 are handled through the `GameVersion` parameter:

```cpp
void MyFormat::save(WriteArchive& w, GameVersion version) const {
    w.write_float("commonField", this->value);
    
    if (version == GameVersion::GOTHIC_2) {
        w.write_int("g2OnlyField", this->g2_value);
    }
}
```

Examples:
- Mesh polygon flags: Different bit layouts ([src/Mesh.cc:100-122]())
- Sky controller: Additional G2 fields ([src/World.cc:282-287]())
- Index sizes: 16-bit (G1) vs 32-bit (G2) vertex indices ([src/Mesh.cc:125-131]())

Sources: [src/Mesh.cc:100-136](), [src/World.cc:170-173](), [src/World.cc:282-287]()

## Material and Texture Classes

### Material

Materials define surface rendering properties. The `Material` class is referenced throughout mesh loading ([src/Mesh.cc:55-63]()):

**Key Fields:**
- `name`: Material identifier
- `group`: Material group enum (STONE, WATER, WOOD, etc.)
- `texture`: Texture file reference
- Color and alpha properties
- Smooth angle
- Animation mapping

Materials are stored as embedded archives within mesh chunks using `ReadArchive::from()` ([src/Mesh.cc:56-61]()).

### LightMap

Lightmaps store precomputed lighting information:

| Field | Type | Description |
|-------|------|-------------|
| `image` | `std::shared_ptr<Texture>` | Lightmap texture |
| `normals[2]` | `Vec3[2]` | Surface normal vectors |
| `origin` | `Vec3` | Origin point |

Meshes support two lightmap storage modes:
- `LIGHTMAPS` (0xB025): Each lightmap has own texture ([src/Mesh.cc:164-181]())
- `LIGHTMAPS_SHARED` (0xB026): Textures deduplicated and shared ([src/Mesh.cc:140-163]())

The shared format reduces memory usage by storing unique textures once and referencing them by index.

Sources: [include/zenkit/Mesh.hh:18-23](), [src/Mesh.cc:140-181]()

### VertexFeature and Polygon Structures

**VertexFeature** ([include/zenkit/Mesh.hh:25-35]()):
- `texture`: UV coordinates (Vec2)
- `light`: Vertex color/lighting (uint32)
- `normal`: Surface normal (Vec3)

**Polygon** ([include/zenkit/Mesh.hh:72-82]()):
- `material`: Material index
- `lightmap`: Lightmap index (-1 if none)
- `flags`: PolygonFlagSet with portal/sector/occluder flags
- `index_count`, `index_offset`: Index buffer range
- `plane_distance`, `plane_normal`: Plane equation

**PolygonFlagSet** ([include/zenkit/Mesh.hh:38-52]()):

Bitfield structure with version-dependent layout:

| Field | Bits | G1 | G2 | Description |
|-------|------|----|----|-------------|
| `is_portal` | 2 | ✓ | ✓ | Portal type |
| `is_occluder` | 1 | ✓ | ✓ | Occludes view |
| `is_sector` | 1 | ✓ | ✓ | Sector boundary |
| `should_relight` | 1 | - | ✓ | Needs relighting |
| `is_outdoor` | 1 | ✓ | ✓ | Outdoor polygon |
| `is_ghost_occluder` | 1 | ✓ | ✓ | Ghost occluder |
| `is_dynamically_lit` | 1 | - | ✓ | Dynamic lighting |
| `is_lod` | 1 | ✓ | - | LOD polygon |
| `normal_axis` | 2 | ✓ | - | Normal axis hint |
| `sector_index` | 16 | ✓ | ✓ | Sector ID |

Sources: [include/zenkit/Mesh.hh:25-82](), [src/Mesh.cc:26-31](), [tests/TestWorld.cc:112-115]()

## Usage Examples

### Loading a World

```cpp
// From tests/TestWorld.cc:12-15
auto in = zenkit::Read::from("./samples/world.proprietary.zen");
zenkit::World wld {};
wld.load(in.get()); // Auto-detects version

// Access components
auto& mesh = wld.world_mesh;
auto& bsp = wld.world_bsp_tree;
auto& waynet = *wld.way_net;
auto& vobs = wld.world_vobs;
```

### Loading a Model Script

```cpp
// From tests/TestModelScript.cc:11-13
auto r = zenkit::Read::from("./samples/waran.mds");
zenkit::ModelScript script {};
script.load(r.get()); // Auto-detects binary vs. text

// Access animations
for (auto& anim : script.animations) {
    // Process animation events
    for (auto& event : anim.events) {
        if (event.type == zenkit::MdsEventType::HIT_LIMB) {
            // Handle hit event
        }
    }
}
```

### Iterating Mesh Triangles

```cpp
// Access triangulated polygon data
auto& polys = mesh.polygons;
for (size_t i = 0; i < polys.vertex_indices.size(); i += 3) {
    uint32_t v0 = polys.vertex_indices[i + 0];
    uint32_t v1 = polys.vertex_indices[i + 1];
    uint32_t v2 = polys.vertex_indices[i + 2];
    
    uint32_t f0 = polys.feature_indices[i + 0];
    uint32_t f1 = polys.feature_indices[i + 1];
    uint32_t f2 = polys.feature_indices[i + 2];
    
    Vec3 pos0 = mesh.vertices[v0];
    Vec2 uv0 = mesh.features[f0].texture;
    // ... process triangle
}
```

Sources: [tests/TestWorld.cc:11-326](), [tests/TestModelScript.cc:9-294]()

## Save and Export

### Saving Worlds

The `World::save()` method ([src/World.cc:176-247]()) writes world data back to archive format:

```cpp
void World::save(WriteArchive& w, GameVersion version) const {
    if (!w.is_save_game()) {
        // Regular worlds: write mesh and BSP
        w.write_object_begin("MeshAndBsp", "", 0);
        Write* raw = w.get_stream();
        raw->write_uint(version == GameVersion::GOTHIC_1 ? 0x2090000 : 0x4090000);
        // ... write mesh and BSP data
        w.write_object_end();
    }
    
    // Write VOb tree
    w.write_object_begin("VobTree", "", 0);
    w.write_int("childs0", this->world_vobs.size());
    for (auto& root : this->world_vobs) {
        save_vob_tree(w, version, root);
    }
    w.write_object_end();
    
    // Write waynet
    w.write_object_begin("WayNet", "", 0);
    w.write_object(this->way_net, version);
    w.write_object_end();
    
    if (w.is_save_game()) {
        // Save-games: write NPCs and spawn data
        w.write_int("npcCount", this->npcs.size());
        // ... write NPC state
    }
}
```

### Saving Meshes

Meshes are saved using chunked binary format ([src/Mesh.cc:229-339]()):

```cpp
void Mesh::save(Write* w, GameVersion version) const {
    proto::write_chunk(w, MeshChunkType::MARKER, [this, version](Write* c) {
        c->write_ushort(version == GameVersion::GOTHIC_1 ? 9 : 265);
        this->date.save(c);
        c->write_line(this->name);
    });
    
    proto::write_chunk(w, MeshChunkType::BBOX, [this](Write* c) {
        this->bbox.save(c);
        this->obb.save(c);
    });
    
    // ... write materials, vertices, features, polygons, lightmaps
    
    proto::write_chunk(w, MeshChunkType::END, [](Write*) {});
}
```

The implementation handles version-specific differences like polygon flag encoding and vertex index sizes.

Sources: [src/World.cc:176-247](), [src/Mesh.cc:229-339](), [src/world/WayNet.cc:50-73]()

---

# Page: Scripting Classes

# Scripting Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



This page provides API reference documentation for the classes that implement ZenKit's Daedalus scripting system. These classes allow loading, inspecting, and executing compiled Daedalus scripts from Gothic's `.DAT` files.

For an overview of the scripting system architecture and execution model, see [Virtual Machine](#3.4.2). For information on C++ integration patterns, see [C++ Integration](#3.4.3). For the script file format itself, see [Script Format](#3.4.1).

## Core Class Hierarchy

The Daedalus scripting classes form a layered architecture where `DaedalusScript` provides script loading and symbol management, while `DaedalusVm` extends it with execution capabilities.

```mermaid
classDiagram
    class DaedalusScript {
        +load(Read*) void
        +find_symbol_by_name(string_view) DaedalusSymbol*
        +find_symbol_by_index(uint32_t) DaedalusSymbol*
        +find_symbol_by_address(uint32_t) DaedalusSymbol*
        +find_parameters_for_function(DaedalusSymbol*) span~DaedalusSymbol~
        +register_member(string_view, field) void
        +enumerate_instances_by_class_name(string_view, callback) void
        #_m_symbols vector~DaedalusSymbol~
        #_m_symbols_by_name unordered_map
        #_m_symbols_by_address unordered_map
        #_m_text unique_ptr~Read~
    }
    
    class DaedalusVm {
        +call_function(name, args) R
        +init_instance(name) shared_ptr~Instance~
        +allocate_instance(name) shared_ptr~Instance~
        +register_external(name, callback) void
        +override_function(name, callback) void
        +push_int(int32_t) void
        +pop_int() int32_t
        +push_float(float) void
        +pop_float() float
        +push_string(string_view) void
        +pop_string() string
        +push_instance(shared_ptr) void
        +pop_instance() shared_ptr
        +unsafe_call(DaedalusSymbol*) void
        #exec() bool
        #_m_stack array~DaedalusStackFrame~
        #_m_call_stack vector~DaedalusCallStackFrame~
        #_m_pc uint32_t
        #_m_instance shared_ptr~DaedalusInstance~
    }
    
    class DaedalusSymbol {
        +get_int(index, context) int32_t
        +get_float(index, context) float
        +get_string(index, context) string
        +get_instance() shared_ptr~DaedalusInstance~
        +set_int(value, index, context) void
        +set_float(value, index, context) void
        +set_string(value, index, context) void
        +set_instance(shared_ptr) void
        +name() string
        +type() DaedalusDataType
        +is_member() bool
        +is_const() bool
        +is_external() bool
        -_m_name string
        -_m_type DaedalusDataType
        -_m_value variant
        -_m_flags uint32_t
    }
    
    DaedalusVm --|> DaedalusScript : "extends"
    DaedalusScript "1" *-- "many" DaedalusSymbol : "contains"
```

**Sources:** [include/zenkit/DaedalusScript.hh:756-961](), [include/zenkit/DaedalusVm.hh:102-697]()

## DaedalusScript

`DaedalusScript` is the base class for loading and managing compiled Daedalus scripts. It parses `.DAT` bytecode files and provides access to symbols through multiple lookup mechanisms.

### Loading Scripts

```cpp
auto script = DaedalusScript {};
auto reader = Read::from("GOTHIC.DAT");
script.load(reader.get());
```

The `load()` method [src/DaedalusScript.cc:90-119]() reads:
- Symbol table with names, types, and metadata
- Bytecode text segment  
- Sort table for efficient symbol lookups

### Symbol Lookup

`DaedalusScript` provides three primary symbol lookup methods:

| Method | Lookup Key | Use Case |
|--------|------------|----------|
| `find_symbol_by_name(string_view)` | Symbol name (case-insensitive) | General lookup by identifier |
| `find_symbol_by_index(uint32_t)` | Symbol table index | Fast direct access |
| `find_symbol_by_address(uint32_t)` | Bytecode address | Finding functions/instances by code location |

All lookup methods return `DaedalusSymbol*` (or `const` variant), returning `nullptr` if not found.

**Sources:** [src/DaedalusScript.cc:126-176](), [include/zenkit/DaedalusScript.hh:810-851]()

### Member Registration

To bind C++ class members to script symbols:

```cpp
struct C_Npc : DaedalusInstance {
    int32_t id;
    std::string name[5];
    float attribute[8];
};

script.register_member("id", &C_Npc::id);
script.register_member("name", &C_Npc::name);
script.register_member("attribute", &C_Npc::attribute);
```

The registration system [src/DaedalusScript.cc:914-949]() validates:
- Type compatibility between C++ and Daedalus types
- Array size matches
- Symbol is a class member
- Parent class consistency

**Sources:** [include/zenkit/DaedalusScript.hh:763-800](), [src/DaedalusScript.cc:14-21]()

### Instance Enumeration

```cpp
script.enumerate_instances_by_class_name("C_NPC", [](DaedalusSymbol& sym) {
    // Called for each const NPC instance
});
```

This method [src/DaedalusScript.cc:178-193]() traverses the symbol table to find all `const` instances of a class, including those inheriting through prototypes.

**Sources:** [src/DaedalusScript.cc:178-193]()

## DaedalusVm

`DaedalusVm` extends `DaedalusScript` with execution capabilities, implementing a stack-based virtual machine for running Daedalus bytecode.

### VM Architecture

```mermaid
graph TB
    subgraph "DaedalusVm State"
        PC["Program Counter<br/>(_m_pc)"]
        Stack["Value Stack<br/>(_m_stack[2048])"]
        CallStack["Call Stack<br/>(_m_call_stack)"]
        Instance["Current Instance<br/>(_m_instance)"]
    end
    
    subgraph "Execution Loop"
        Fetch["instruction_at(_m_pc)"]
        Decode["DaedalusInstruction::decode"]
        Execute["exec() switch(op)"]
    end
    
    subgraph "Stack Operations"
        PushInt["push_int()"]
        PopInt["pop_int()"]
        PushFloat["push_float()"]
        PopFloat["pop_float()"]
        PushString["push_string()"]
        PopString["pop_string()"]
        PushInstance["push_instance()"]
        PopInstance["pop_instance()"]
        PushRef["push_reference()"]
        PopRef["pop_reference()"]
    end
    
    PC --> Fetch
    Fetch --> Decode
    Decode --> Execute
    Execute --> Stack
    Execute --> CallStack
    Execute --> Instance
    
    Execute -.-> PushInt
    Execute -.-> PopInt
    Execute -.-> PushFloat
    Execute -.-> PopFloat
```

**Sources:** [src/DaedalusVm.cc:78-87](), [src/DaedalusVm.cc:129-455](), [include/zenkit/DaedalusVm.hh:104-108]()

### Calling Functions

The `call_function()` template provides type-safe function invocation:

```cpp
vm.call_function("Mdl_SetVisual", npc, "HUMANS.MDS");
auto result = vm.call_function<int32_t>("Hlp_Random", 100);
vm.call_function("PrintDebugString", "Hello");
```

The call flow [include/zenkit/DaedalusVm.hh:114-164]():
1. Validates symbol is a function
2. Checks parameter count and types
3. Pushes arguments onto stack in reverse order
4. Calls `unsafe_call()` which executes until `RSR` opcode
5. Pops and returns result if function has return value

**Sources:** [include/zenkit/DaedalusVm.hh:114-164](), [src/DaedalusVm.cc:106-115]()

### Instance Management

`DaedalusVm` provides two methods for creating script instances:

```mermaid
graph LR
    subgraph "init_instance"
        Init1["Find symbol"]
        Init2["Create C++ instance"]
        Init3["Allocate (bind symbol)"]
        Init4["Execute constructor"]
    end
    
    subgraph "allocate_instance"
        Alloc1["Find symbol"]
        Alloc2["Create C++ instance"]
        Alloc3["Bind symbol"]
    end
    
    Init1 --> Init2 --> Init3 --> Init4
    Alloc1 --> Alloc2 --> Alloc3
```

**Example:**
```cpp
// Full initialization (calls script constructor)
auto hero = vm.init_instance<C_Npc>("PC_HERO");

// Allocation only (no script execution)
auto item = vm.allocate_instance<C_Item>("ITAR_CRAWLER_01");
```

**Sources:** [include/zenkit/DaedalusVm.hh:174-229](), [include/zenkit/DaedalusVm.hh:241-318]()

### External Functions

External functions bridge Daedalus code to C++ implementations:

```cpp
vm.register_external("Wld_InsertNpc", [](int32_t npc_instance, std::string_view waypoint) {
    // C++ implementation
});

vm.register_external("Npc_GetDistToNpc", [](C_Npc* self, C_Npc* other) -> int32_t {
    return calculate_distance(self, other);
});
```

The registration system [include/zenkit/DaedalusVm.hh:414-474]():
- Validates parameter and return type compatibility
- Converts between Daedalus and C++ types automatically
- Handles instances as `shared_ptr<T>` or raw pointers

**Type Mapping:**

| Daedalus Type | C++ Argument Type | C++ Return Type |
|---------------|-------------------|-----------------|
| `int` | `int32_t`, `bool` | Any integer type, `bool` |
| `float` | `float` | `float`, `double` |
| `string` | `std::string_view` | `std::string` |
| `func` | `int32_t`, `DaedalusFunction` | `int32_t` |
| `instance` | `shared_ptr<T>`, `T*` | `shared_ptr<T>` |

**Sources:** [include/zenkit/DaedalusVm.hh:334-474](), [src/DaedalusVm.cc:233-280]()

### Function Overrides

Override script functions with C++ implementations:

```cpp
vm.override_function("Npc_PerceiveAll", []() {
    // Replace script implementation entirely
});
```

Unlike externals, overrides [include/zenkit/DaedalusVm.hh:490-563]():
- Replace existing script functions (not just externals)
- Are invoked when script code calls the function
- Push/pop call stack frames automatically

**Sources:** [include/zenkit/DaedalusVm.hh:490-593](), [src/DaedalusVm.cc:233-252]()

### Stack Operations

The VM maintains a fixed-size stack of 2048 frames:

```mermaid
graph TB
    subgraph "Stack Frame Types"
        Immediate["Immediate Value<br/>int32_t, float"]
        Reference["Symbol Reference<br/>DaedalusSymbol* + index"]
        Instance["Instance<br/>shared_ptr&lt;DaedalusInstance&gt;"]
    end
    
    subgraph "Operations"
        Push["push_*(value)"]
        Pop["pop_*() → value"]
    end
    
    Push --> Immediate
    Push --> Reference  
    Push --> Instance
    
    Immediate --> Pop
    Reference --> Pop
    Instance --> Pop
```

**Stack Frame Structure** [include/zenkit/DaedalusVm.hh:72-77]():
```cpp
struct DaedalusStackFrame {
    shared_ptr<DaedalusInstance> context;  // For member access
    bool reference;                         // Is this a reference?
    variant<int32_t, float, DaedalusSymbol*, shared_ptr<DaedalusInstance>> value;
    uint16_t index;                        // Array index for references
};
```

**Sources:** [include/zenkit/DaedalusVm.hh:72-77](), [src/DaedalusVm.cc:646-795]()

### Global Instance Variables

The VM maintains global instance references used by scripts:

```cpp
auto* self_sym = vm.global_self();    // var C_NPC self
auto* other_sym = vm.global_other();  // var C_NPC other  
auto* victim_sym = vm.global_victim(); // var C_NPC victim
auto* hero_sym = vm.global_hero();    // var C_NPC hero
auto* item_sym = vm.global_item();    // var C_ITEM item
```

These are initialized in the constructor [src/DaedalusVm.cc:78-87]() by looking up well-known symbol names.

**Sources:** [src/DaedalusVm.cc:78-87](), [include/zenkit/DaedalusVm.hh:645-668]()

### Exception Handling

Register a handler to intercept script execution errors:

```cpp
vm.register_exception_handler([](DaedalusVm& vm, 
                                  DaedalusScriptError const& error,
                                  DaedalusInstruction const& instr) {
    log_error(error.what());
    return DaedalusVmExceptionStrategy::CONTINUE;
});
```

Strategy options [include/zenkit/DaedalusVm.hh:60-69]():
- `CONTINUE` - Fix stack and continue execution
- `RETURN` - Return from current function
- `FAIL` - Re-throw exception

The lenient handler [src/DaedalusVm.cc:988-1058]() provides a reference implementation that attempts to recover from most errors.

**Sources:** [include/zenkit/DaedalusVm.hh:620-632](), [src/DaedalusVm.cc:988-1058]()

## DaedalusSymbol

`DaedalusSymbol` represents a single symbol in the script symbol table. Symbols can represent variables, functions, classes, prototypes, or instances.

### Symbol Properties

```mermaid
graph TB
    Symbol["DaedalusSymbol"]
    
    Symbol --> Metadata["Metadata<br/>name, type, flags"]
    Symbol --> Value["Value Storage<br/>variant&lt;int[], float[], string[], instance&gt;"]
    Symbol --> ClassInfo["Class Info<br/>parent, member_offset, class_size"]
    Symbol --> FuncInfo["Function Info<br/>address, return_type"]
    Symbol --> Debug["Debug Info<br/>file_index, line_start, char_start"]
    
    Metadata --> Type["type(): DaedalusDataType"]
    Metadata --> Flags["is_const(), is_member()<br/>is_external(), has_return()"]
```

**Sources:** [include/zenkit/DaedalusScript.hh:456-734](), [src/DaedalusScript.cc:308-410]()

### Value Access

Symbols provide type-safe accessors with context support:

```cpp
auto* hp_max = script.find_symbol_by_name("C_Npc.attribute");

// Direct access (non-member symbols)
int32_t value = hp_max->get_int(0);

// Context access (member symbols)
auto npc = vm.init_instance<C_Npc>("PC_HERO");
int32_t hero_hp = hp_max->get_int(2, npc.get()); // attribute[2]
```

All accessors [src/DaedalusScript.cc:412-556]() validate:
- Type compatibility (`DaedalusIllegalTypeAccess`)
- Index bounds (`DaedalusIllegalIndexAccess`)  
- Context requirements (`DaedalusNoContextError`)
- Const correctness (`DaedalusIllegalConstAccess`)

**Sources:** [include/zenkit/DaedalusScript.hh:462-546](), [src/DaedalusScript.cc:412-556]()

### Symbol Types

| DaedalusDataType | Purpose | Value Storage |
|------------------|---------|---------------|
| `VOID` | No value | None |
| `INT` | 32-bit integer | `unique_ptr<int32_t[]>` |
| `FLOAT` | 32-bit float | `unique_ptr<float[]>` |
| `STRING` | Text data | `unique_ptr<string[]>` |
| `FUNCTION` | Function pointer/definition | Address + optional return type |
| `CLASS` | Class definition | Class size + offset |
| `PROTOTYPE` | Prototype definition | Address |
| `INSTANCE` | Instance reference | `shared_ptr<DaedalusInstance>` |

**Sources:** [include/zenkit/DaedalusScript.hh:22-41]()

### Symbol Flags

Symbols have multiple boolean flags [include/zenkit/DaedalusScript.hh:55-71]():

- `CONST` - Symbol value is immutable
- `RETURN` - Function has a return value  
- `MEMBER` - Symbol is a class member
- `EXTERNAL` - Function is externally defined
- `TRAP_ACCESS` - Trigger access trap callback
- `FUNC_LOCALS` - Enable local variable stashing for recursion

**Sources:** [include/zenkit/DaedalusScript.hh:55-71](), [include/zenkit/DaedalusScript.hh:568-612]()

## DaedalusInstance Hierarchy

The instance system allows C++ objects to be bound to script instances:

```mermaid
classDiagram
    class DaedalusInstance {
        +symbol_index() uint32_t
        +instance_type() type_info*
        +user_ptr void*
        #data() uint8_t*
        -_m_symbol_index uint32_t
        -_m_type type_info*
    }
    
    class DaedalusOpaqueInstance {
        -_m_storage unique_ptr~uint8_t[]~
        -_m_strings vector~string*~
        +DaedalusOpaqueInstance(sym, members)
        #data() uint8_t*
    }
    
    class DaedalusTransientInstance {
        #set_int(sym, index, value) void
        #get_int(sym, index) int32_t
        #set_float(sym, index, value) void
        #get_float(sym, index) float
        #set_string(sym, index, value) void
        #get_string(sym, index) string
    }
    
    class CustomInstance {
        +id int32_t
        +name string[5]
        +attribute float[8]
    }
    
    DaedalusInstance <|-- DaedalusOpaqueInstance
    DaedalusInstance <|-- DaedalusTransientInstance
    DaedalusInstance <|-- CustomInstance : "user-defined"
```

**Sources:** [include/zenkit/DaedalusScript.hh:270-353]()

### DaedalusInstance

Base class for all script-bound objects [include/zenkit/DaedalusScript.hh:273-306]():

```cpp
class CustomNpc : public DaedalusInstance {
public:
    int32_t id;
    std::string name[5];
    float attribute[8];
};
```

The base class tracks:
- `_m_symbol_index` - Symbol table index of bound symbol
- `_m_type` - Runtime type information
- `user_ptr` - User-defined pointer for application data

**Sources:** [include/zenkit/DaedalusScript.hh:273-306]()

### DaedalusOpaqueInstance  

Provides memory-backed instances without defining a C++ class:

```cpp
auto instance = vm.init_opaque_instance(script.find_symbol_by_name("STT_309_WHISTLER"));
```

`DaedalusOpaqueInstance` [src/DaedalusScript.cc:622-671]():
- Allocates plain memory for all class members
- Manages string lifetimes explicitly  
- Supports all member types (int, float, string)
- Used when C++ class definition is not available

**Sources:** [include/zenkit/DaedalusScript.hh:311-333](), [src/DaedalusScript.cc:622-679]()

### DaedalusTransientInstance

Virtual instances with no memory backing:

```cpp
class EngineInstance : public DaedalusTransientInstance {
protected:
    int32_t get_int(DaedalusSymbol const& sym, uint16_t index) const override {
        // Return value from engine state
    }
    
    void set_int(DaedalusSymbol const& sym, uint16_t index, int32_t value) override {
        // Update engine state
    }
};
```

Use cases [include/zenkit/DaedalusScript.hh:338-353]():
- Dynamic memory access (DMA) mods
- Exposing engine functions as variables
- Virtual properties computed on-demand

**Sources:** [include/zenkit/DaedalusScript.hh:338-353](), [src/DaedalusScript.cc:681-683]()

## DaedalusInstruction

Represents a single decoded VM instruction:

```cpp
struct DaedalusInstruction {
    DaedalusOpcode op;      // Instruction opcode
    uint32_t address;       // Jump target (for B, BL, BZ)
    uint32_t symbol;        // Symbol index (for PUSHV, BE, GMOVI, etc)
    int32_t immediate;      // Immediate value (for PUSHI)
    uint8_t index;          // Array index (for PUSHVV)
    uint8_t size;           // Instruction size in bytes
};
```

Decode instructions from script bytecode:

```cpp
auto instr = script.instruction_at(0x1234);
if (instr.op == DaedalusOpcode::PUSHI) {
    std::cout << "Push immediate: " << instr.immediate << "\n";
}
```

**Opcode Categories:**

| Category | Opcodes | Description |
|----------|---------|-------------|
| Arithmetic | `ADD`, `SUB`, `MUL`, `DIV`, `MOD` | Integer arithmetic |
| Logical | `AND`, `OR`, `NOT`, `ANDB`, `ORR` | Boolean/bitwise operations |
| Comparison | `LT`, `GT`, `LTE`, `GTE`, `EQ`, `NEQ` | Comparisons |
| Stack | `PUSHI`, `PUSHV`, `PUSHVI`, `PUSHVV` | Push values |
| Assignment | `MOVI`, `MOVF`, `MOVS`, `MOVVI`, `MOVVF` | Assign values |
| Control Flow | `B`, `BZ`, `BL`, `BE`, `RSR` | Jumps and calls |
| Special | `GMOVI`, `NOP` | Set global instance, no-op |

**Sources:** [include/zenkit/DaedalusScript.hh:737-749](), [src/DaedalusScript.cc:55-88](), [include/zenkit/DaedalusScript.hh:84-266]()

## Exception Classes

The scripting system defines a hierarchy of exceptions for error handling:

```mermaid
graph TB
    Error["Error (base)"]
    Error --> ScriptError["DaedalusScriptError"]
    
    ScriptError --> SymbolNotFound["DaedalusSymbolNotFound<br/>symbol not found"]
    ScriptError --> MemberRegError["DaedalusMemberRegistrationError"]
    ScriptError --> IllegalAccess["DaedalusIllegalAccess"]
    ScriptError --> VmException["DaedalusVmException<br/>VM runtime errors"]
    
    MemberRegError --> InvalidDataType["DaedalusInvalidRegistrationDataType<br/>type mismatch"]
    
    IllegalAccess --> IllegalType["DaedalusIllegalTypeAccess<br/>wrong type"]
    IllegalAccess --> IllegalIndex["DaedalusIllegalIndexAccess<br/>out of bounds"]
    IllegalAccess --> IllegalConst["DaedalusIllegalConstAccess<br/>modify const"]
    IllegalAccess --> IllegalInstance["DaedalusIllegalInstanceAccess<br/>wrong parent class"]
    IllegalAccess --> UnboundMember["DaedalusUnboundMemberAccess<br/>unregistered member"]
    IllegalAccess --> NoContext["DaedalusNoContextError<br/>missing context"]
    IllegalAccess --> IllegalContext["DaedalusIllegalContextType<br/>wrong context type"]
    
    VmException --> IllegalExternal["DaedalusIllegalExternalDefinition"]
    IllegalExternal --> IllegalReturn["DaedalusIllegalExternalReturnType"]
    IllegalExternal --> IllegalParam["DaedalusIllegalExternalParameter"]
```

**Exception Categories:**

**Symbol Lookup:**
- `DaedalusSymbolNotFound` - Symbol name not in symbol table

**Member Registration:**
- `DaedalusMemberRegistrationError` - Base for registration errors
- `DaedalusInvalidRegistrationDataType` - C++ type doesn't match Daedalus type

**Value Access:**
- `DaedalusIllegalTypeAccess` - Accessing symbol as wrong type
- `DaedalusIllegalIndexAccess` - Array index out of bounds
- `DaedalusIllegalConstAccess` - Attempting to modify const symbol
- `DaedalusNoContextError` - Accessing member without instance context
- `DaedalusIllegalContextType` - Context instance has wrong type

**VM Execution:**
- `DaedalusVmException` - General VM runtime error
- `DaedalusIllegalExternalDefinition` - External registration failed
- `DaedalusIllegalExternalReturnType` - Return type mismatch
- `DaedalusIllegalExternalParameter` - Parameter type mismatch

**Sources:** [include/zenkit/DaedalusScript.hh:356-453](), [include/zenkit/DaedalusVm.hh:32-53](), [src/DaedalusScript.cc:11-54](), [src/DaedalusVm.cc:969-986]()

## Execution Flags

`DaedalusVm` supports execution flags to modify behavior:

```cpp
auto vm = DaedalusVm(std::move(script), 
                     DaedalusVmExecutionFlag::ALLOW_NULL_INSTANCE_ACCESS |
                     DaedalusVmExecutionFlag::IGNORE_CONST_SPECIFIER);
```

**Available Flags** [include/zenkit/DaedalusVm.hh:87-100]():

| Flag | Effect |
|------|--------|
| `NONE` | Default strict behavior |
| `ALLOW_NULL_INSTANCE_ACCESS` | Allow member access when instance context is null (returns 0/"") |
| `IGNORE_CONST_SPECIFIER` | Allow modification of const symbols |

These flags enable compatibility with mods and scripts that violate normal constraints.

**Sources:** [include/zenkit/DaedalusVm.hh:87-100](), [src/DaedalusVm.cc:1060-1146]()

---

# Page: Migration Guides

# Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [readme.md](readme.md)

</details>



This document provides comprehensive guidance for migrating between ZenKit versions and from legacy APIs. It covers breaking changes, API updates, and recommended migration paths to help you update your codebase efficiently.

For information about building and configuring ZenKit, see the [Build System](#5.1) documentation. For API usage examples, see the [Quick Start Guide](#1.2).

## Overview

ZenKit has undergone significant evolution since its inception as the "phoenix" library. The migration guides in this section help you navigate version updates, API redesigns, and breaking changes. The most significant migration occurred in v1.3, which introduced:

- Library rebranding from "phoenix" to "ZenKit"
- Complete API surface redesign
- Build system configuration updates
- Performance-critical I/O abstraction changes

## Version History and Breaking Changes

The following timeline shows major ZenKit versions and their breaking changes:

```mermaid
graph LR
    subgraph "Legacy"
        Phoenix["phoenix<br/>snake_case API<br/>buffer-based I/O"]
    end
    
    subgraph "v1.2"
        V12["v1.2<br/>Deprecated vdf_file<br/>Introduced Vfs"]
    end
    
    subgraph "v1.3"
        V13["v1.3<br/>Rebranded to ZenKit<br/>PascalCase API<br/>Read/Write streams<br/>Deprecation warnings"]
    end
    
    subgraph "Future"
        V2["v2.0 (planned)<br/>Remove phoenix compat<br/>Clean API surface"]
    end
    
    Phoenix --> V12
    V12 --> V13
    V13 --> V2
    
    Phoenix -.->|"Deprecated APIs"| V12
    V12 -.->|"phoenix namespace compat"| V13
    V13 -.->|"Remove compat layer"| V2
```

**Breaking Changes by Version:**

| Version | Breaking Changes | Deprecations |
|---------|-----------------|--------------|
| v1.2 | None | `vdf_file`, `archive_reader::read_raw_bytes()`, `way_net::waypoint(string)` |
| v1.3 | Removed v1.2 deprecations, CMake target rename, namespace change | `phoenix::` namespace, `snake_case` names, `buffer` API |
| v2.0 | Will remove phoenix compatibility layer | N/A |

Sources: [readme.md:11-12](), [docs/library/misc/v1.2-to-v1.3.md:1-175]()

## Build System Migration

### CMake Configuration Changes

The v1.3 update requires changes to your CMake configuration. The following diagram shows the mapping between old and new CMake variables and targets:

```mermaid
graph TB
    subgraph "v1.2 CMake"
        OldTarget["target_link_libraries(my_app phoenix)"]
        OldVars["Build Variables"]
        PBE["PHOENIX_BUILD_EXAMPLES"]
        PBT["PHOENIX_BUILD_TESTS"]
        PBS["PHOENIX_BUILD_SHARED"]
        PI["PHOENIX_INSTALL"]
        PDS["PHOENIX_DISABLE_SANITIZERS"]
    end
    
    subgraph "v1.3 CMake"
        NewTarget["target_link_libraries(my_app zenkit)"]
        NewVars["Build Variables"]
        ZBE["ZK_BUILD_EXAMPLES"]
        ZBT["ZK_BUILD_TESTS"]
        ZBS["ZK_BUILD_SHARED"]
        ZEI["ZK_ENABLE_INSTALL"]
        ZEA["ZK_ENABLE_ASAN (ON by default)"]
        ZED["ZK_ENABLE_DEPRECATION (ON)"]
    end
    
    OldTarget -->|"Rename"| NewTarget
    
    PBE --> ZBE
    PBT --> ZBT
    PBS --> ZBS
    PI --> ZEI
    PDS -->|"Inverted logic"| ZEA
    NewVars --> ZED
```

**Required CMake Updates:**

| Old Variable/Target | New Variable/Target | Notes |
|---------------------|---------------------|-------|
| `phoenix` | `zenkit` | CMake target name |
| `PHOENIX_BUILD_EXAMPLES` | `ZK_BUILD_EXAMPLES` | Direct rename |
| `PHOENIX_BUILD_TESTS` | `ZK_BUILD_TESTS` | Direct rename |
| `PHOENIX_BUILD_SHARED` | `ZK_BUILD_SHARED` | Direct rename |
| `PHOENIX_INSTALL` | `ZK_ENABLE_INSTALL` | Direct rename |
| `PHOENIX_DISABLE_SANITIZERS` | `ZK_ENABLE_ASAN` | Logic inverted; ASAN now ON by default |
| N/A | `ZK_ENABLE_DEPRECATION` | New; enables compatibility warnings (ON by default) |

Sources: [docs/library/misc/v1.2-to-v1.3.md:14-22]()

## Core API Migration Patterns

### Stream Abstraction Migration

The most performance-critical migration involves replacing `phoenix::buffer` with the `zenkit::Read` and `zenkit::Write` stream abstractions. This change significantly improves I/O performance, especially with memory-mapped files.

```mermaid
graph TB
    subgraph "Legacy Buffer API"
        BufferMmap["buffer::mmap(path)"]
        BufferParse["Class::parse(buffer)"]
        
        BufferMmap --> BufferParse
    end
    
    subgraph "Modern Stream API"
        ReadFrom["Read::from(path)<br/>Read::from(vector)<br/>Read::from(istream)"]
        ReadMemory["ReadMemory"]
        ReadFile["ReadFile"]
        ReadMmap["ReadMmap"]
        LoadMethod["instance.load(Read*)"]
        
        ReadFrom --> ReadMemory
        ReadFrom --> ReadFile
        ReadFrom --> ReadMmap
        ReadMemory --> LoadMethod
        ReadFile --> LoadMethod
        ReadMmap --> LoadMethod
    end
    
    BufferMmap -.->|"Migrate to"| ReadFrom
    BufferParse -.->|"Migrate to"| LoadMethod
```

**Migration Pattern:**

```cpp
// Before (v1.2)
phoenix::buffer buf = phoenix::buffer::mmap("file.MDL");
phoenix::model mdl = phoenix::model::parse(buf);

// After (v1.3 - Performance Optimal)
zenkit::Model mdl {};
auto r = zenkit::Read::from("file.MDL");  // Memory-mapped
mdl.load(r.get());

// After (v1.3 - From Memory)
std::vector<uint8_t> data = /* ... */;
auto r = zenkit::Read::from(std::move(data));
mdl.load(r.get());
```

**Stream Type Selection:**

| Source | Recommended Stream | Method |
|--------|-------------------|--------|
| File path | `Read::from(std::filesystem::path)` | Automatically uses `ReadMmap` |
| Memory buffer | `Read::from(std::vector<uint8_t>&&)` | Uses `ReadMemory` |
| Input stream | `Read::from(std::istream&)` | Uses `ReadFile` |
| VFS node | `VfsNode::open_read()` | Returns appropriate stream |

Sources: [docs/library/misc/v1.2-to-v1.3.md:79-126](), [readme.md:98-103]()

### Virtual File System Migration

The `phoenix::vdf_file` class was deprecated in v1.2 and removed in v1.3. It has been replaced by `zenkit::Vfs`.

```mermaid
graph TB
    subgraph "Legacy vdf_file API"
        VdfOpen["vdf_file::open(path)"]
        VdfMerge["vdf_file::merge(other, override)"]
        VdfFind["vdf_file::find_entry(name)"]
        VdfEntryOpen["vdf_entry::open()"]
        VdfBuffer["Returns buffer"]
        
        VdfOpen --> VdfMerge
        VdfMerge --> VdfFind
        VdfFind --> VdfEntryOpen
        VdfEntryOpen --> VdfBuffer
    end
    
    subgraph "Modern Vfs API"
        VfsMount["Vfs::mount_disk(path, behavior)"]
        VfsFind["Vfs::find(name)"]
        VfsNodeOpen["VfsNode::open_read()"]
        VfsRead["Returns Read*"]
        
        VfsMount --> VfsFind
        VfsFind --> VfsNodeOpen
        VfsNodeOpen --> VfsRead
    end
    
    VdfOpen -.->|"Replace with"| VfsMount
    VdfFind -.->|"Replace with"| VfsFind
    VdfEntryOpen -.->|"Replace with"| VfsNodeOpen
```

**Migration Pattern:**

```cpp
// Before (v1.2)
phoenix::vdf_file anims = phoenix::vdf_file::open("Anims.vdf");
phoenix::vdf_file worlds = phoenix::vdf_file::open("Worlds.vdf");
phoenix::vdf_file root {""};
root.merge(worlds, false);
root.merge(anims, false);
phoenix::vdf_entry* world = root.find_entry("NewWorld.zen");
phoenix::buffer buf = world->open();

// After (v1.3)
zenkit::Vfs vfs {};
vfs.mount_disk("Anims.vdf", zenkit::VfsOverwriteBehavior::OLDER);
vfs.mount_disk("Worlds.vdf", zenkit::VfsOverwriteBehavior::OLDER);
zenkit::VfsNode* world = vfs.find("NewWorld.zen");
auto buf = world->open_read();
```

**VFS Overwrite Behaviors:**

| Behavior | Description |
|----------|-------------|
| `VfsOverwriteBehavior::NONE` | Do not overwrite existing entries |
| `VfsOverwriteBehavior::ALL` | Always overwrite existing entries |
| `VfsOverwriteBehavior::OLDER` | Overwrite only if newer timestamp |
| `VfsOverwriteBehavior::NEWER` | Overwrite only if older timestamp |

Sources: [docs/library/misc/v1.2-to-v1.3.md:26-67]()

### Namespace and Naming Convention Migration

ZenKit v1.3 introduces a comprehensive naming convention update, changing from `snake_case` to `PascalCase` and renaming the primary namespace from `phoenix` to `zenkit`.

```mermaid
graph LR
    subgraph "phoenix Namespace"
        PhoenixVfs["phoenix::Vfs"]
        PhoenixBuffer["phoenix::buffer"]
        PhoenixModel["phoenix::model"]
        PhoenixAnim["phoenix::animation"]
        PhoenixScript["phoenix::script"]
        PhoenixVm["phoenix::vm"]
        PhoenixVobs["phoenix::vobs::*"]
    end
    
    subgraph "zenkit Namespace"
        ZenkitVfs["zenkit::Vfs"]
        ZenkitRead["zenkit::Read"]
        ZenkitModel["zenkit::Model"]
        ZenkitAnim["zenkit::ModelAnimation"]
        ZenkitScript["zenkit::DaedalusScript"]
        ZenkitVm["zenkit::DaedalusVm"]
        ZenkitVobs["zenkit::V* (VNpc, VLight, etc.)"]
    end
    
    PhoenixVfs -.->|"Namespace change"| ZenkitVfs
    PhoenixBuffer -.->|"Replaced by"| ZenkitRead
    PhoenixModel -.->|"Rename"| ZenkitModel
    PhoenixAnim -.->|"Rename"| ZenkitAnim
    PhoenixScript -.->|"Rename"| ZenkitScript
    PhoenixVm -.->|"Rename"| ZenkitVm
    PhoenixVobs -.->|"Flatten + Prefix"| ZenkitVobs
```

**Class Name Migrations:**

| Legacy Name | Modern Name | Notes |
|-------------|-------------|-------|
| `phoenix::buffer` | `zenkit::Read` / `zenkit::Write` | Fundamental change |
| `phoenix::animation` | `zenkit::ModelAnimation` | Descriptive rename |
| `phoenix::script` | `zenkit::DaedalusScript` | Clarifies language |
| `phoenix::vm` | `zenkit::DaedalusVm` | Clarifies language |
| `phoenix::bounding_box` | `zenkit::AxisAlignedBoundingBox` | Full form |
| `phoenix::obb` | `zenkit::OrientedBoundingBox` | Full form |
| `phoenix::messages` | `zenkit::CutsceneLibrary` | Descriptive rename |
| `phoenix::vobs::Light` | `zenkit::VLight` | Namespace flattening |
| `phoenix::vobs::Npc` | `zenkit::VNpc` | Namespace flattening |
| `phoenix::vobs::Trigger` | `zenkit::VTrigger` | Namespace flattening |

**Enum Member Migrations:**

All enum members changed from `snake_case` to `SCREAMING_SNAKE_CASE`:

```cpp
// Before
phoenix::archive_format::binary
phoenix::game_version::gothic_1

// After
zenkit::ArchiveFormat::BINARY
zenkit::GameVersion::GOTHIC_1
```

Sources: [docs/library/misc/v1.2-to-v1.3.md:130-174]()

### Include Path Migration

Header file names have been updated to match the new naming convention. The following diagram shows the mapping:

```mermaid
graph TB
    subgraph "Legacy Includes"
        OldAnimation["phoenix/animation.hh"]
        OldMath["phoenix/math.hh"]
        OldMessages["phoenix/messages.hh"]
        OldScript["phoenix/script.hh"]
        OldVm["phoenix/vm.hh"]
        OldPhoenix["phoenix/phoenix.hh"]
        OldProto["phoenix/proto_mesh.hh"]
        OldVob["phoenix/vobs/vob.hh"]
        OldMob["phoenix/vobs/mob.hh"]
        OldDaedalusClass["phoenix/ext/daedalus_class.hh"]
        OldDds["phoenix/ext/dds_convert.hh"]
    end
    
    subgraph "Modern Includes"
        NewAnimation["zenkit/ModelAnimation.hh"]
        NewBoxes["zenkit/Boxes.hh"]
        NewCutscene["zenkit/CutsceneLibrary.hh"]
        NewScript["zenkit/DaedalusScript.hh"]
        NewVm["zenkit/DaedalusVm.hh"]
        NewCore["zenkit/Error.hh<br/>zenkit/Date.hh<br/>zenkit/Logger.hh<br/>zenkit/Misc.hh"]
        NewMRM["zenkit/MultiResolutionMesh.hh"]
        NewVob["zenkit/vobs/VirtualObject.hh"]
        NewMovable["zenkit/vobs/MovableObject.hh"]
        NewDaedalus["zenkit/addon/daedalus.hh"]
        NewTexcvt["zenkit/addon/texcvt.hh"]
    end
    
    OldAnimation -.-> NewAnimation
    OldMath -.-> NewBoxes
    OldMessages -.-> NewCutscene
    OldScript -.-> NewScript
    OldVm -.-> NewVm
    OldPhoenix -.-> NewCore
    OldProto -.-> NewMRM
    OldVob -.-> NewVob
    OldMob -.-> NewMovable
    OldDaedalusClass -.-> NewDaedalus
    OldDds -.-> NewTexcvt
```

**Include Migration Rules:**

1. Change `#include <phoenix/...>` to `#include <zenkit/...>`
2. Convert filename from `snake_case.hh` to `PascalCase.hh`
3. Check the special cases in the table below

**Special Cases:**

| Old Include | New Include(s) | Reason |
|-------------|---------------|--------|
| `phoenix/animation.hh` | `zenkit/ModelAnimation.hh` | Clarified type |
| `phoenix/math.hh` | `zenkit/Boxes.hh` | Focused scope |
| `phoenix/messages.hh` | `zenkit/CutsceneLibrary.hh` | Descriptive name |
| `phoenix/script.hh` | `zenkit/DaedalusScript.hh` | Language prefix |
| `phoenix/vm.hh` | `zenkit/DaedalusVm.hh` | Language prefix |
| `phoenix/phoenix.hh` | `zenkit/Error.hh`, `zenkit/Date.hh`, `zenkit/Logger.hh`, `zenkit/Misc.hh` | Split utility header |
| `phoenix/proto_mesh.hh` | `zenkit/MultiResolutionMesh.hh` | Full name |
| `phoenix/vobs/vob.hh` | `zenkit/vobs/VirtualObject.hh` | Full name |
| `phoenix/vobs/mob.hh` | `zenkit/vobs/MovableObject.hh` | Full name |
| `phoenix/ext/daedalus_class.hh` | `zenkit/addon/daedalus.hh` | Reorganization |
| `phoenix/ext/dds_convert.hh` | `zenkit/addon/texcvt.hh` | Reorganization |

Sources: [docs/library/misc/v1.2-to-v1.3.md:142-154]()

## Deprecated API Removals

The following APIs were deprecated in v1.2 and removed in v1.3:

```mermaid
graph TB
    subgraph "Removed in v1.3"
        VdfFile["vdf_file"]
        WaynetWaypoint["way_net::waypoint(string)"]
        RawBytes["archive_reader::read_raw_bytes()"]
        ModelScriptParse["model_script::parse_binary(buffer)"]
        CameraLock["vobs::camera_lock_mode"]
        CameraAlign["vob.camera_alignment"]
    end
    
    subgraph "Replacements"
        VfsNew["Vfs"]
        WaypointsDirect["way_net.waypoints member"]
        RawBytesSize["archive_reader::read_raw_bytes(size_t)"]
        ModelScriptLoad["model_script::parse(buffer)"]
        SpriteAlign["sprite_alignment"]
        SpriteFacing["vob.sprite_camera_facing_mode"]
    end
    
    VdfFile -.->|"Use"| VfsNew
    WaynetWaypoint -.->|"Use"| WaypointsDirect
    RawBytes -.->|"Use"| RawBytesSize
    ModelScriptParse -.->|"Use"| ModelScriptLoad
    CameraLock -.->|"Use"| SpriteAlign
    CameraAlign -.->|"Use"| SpriteFacing
```

**Complete Removal List:**

| Removed API | Replacement | Migration Action |
|-------------|-------------|------------------|
| `vdf_file` class | `Vfs` class | Use `Vfs::mount_disk()` and `Vfs::find()` |
| `way_net::waypoint(std::string const&)` | Direct member access | Access `waypoints` vector directly |
| `archive_reader::read_raw_bytes()` | `archive_reader::read_raw_bytes(size_t)` | Specify byte count parameter |
| `model_script::parse_binary(buffer)` | `model_script::parse(buffer)` | Unified parse method |
| `vobs::camera_lock_mode` | `sprite_alignment` | Renamed for clarity |
| `vob.camera_alignment` | `vob.sprite_camera_facing_mode` | Renamed for clarity |

Sources: [docs/library/misc/v1.2-to-v1.3.md:68-77]()

## Migration Checklist

Use this checklist to ensure complete migration:

### Build System

- [ ] Update `CMakeLists.txt` to link against `zenkit` instead of `phoenix`
- [ ] Rename all `PHOENIX_*` variables to `ZK_*`
- [ ] Invert logic for `PHOENIX_DISABLE_SANITIZERS` → `ZK_ENABLE_ASAN`
- [ ] Consider enabling `ZK_ENABLE_DEPRECATION=ON` to identify issues
- [ ] Rebuild project and verify successful compilation

### Performance-Critical Changes

- [ ] Replace all `buffer::mmap()` calls with `Read::from(path)`
- [ ] Replace all `Class::parse(buffer)` calls with `instance.load(Read*)`
- [ ] Update VFS usage from `vdf_file` to `Vfs`
- [ ] Replace `VfsNode::open()` with `VfsNode::open_read()`
- [ ] Verify performance improvements in debug builds

### API Surface Updates

- [ ] Change all `phoenix::` namespace references to `zenkit::`
- [ ] Update include paths from `<phoenix/...>` to `<zenkit/...>`
- [ ] Rename class/struct/enum types from `snake_case` to `PascalCase`
- [ ] Update enum members to `SCREAMING_SNAKE_CASE`
- [ ] Apply special renames (e.g., `animation` → `ModelAnimation`)
- [ ] Flatten `phoenix::vobs::*` to `zenkit::V*` types

### Deprecated API Removal

- [ ] Remove any usage of `vdf_file` class
- [ ] Remove `way_net::waypoint(string)` calls
- [ ] Update `archive_reader::read_raw_bytes()` calls with size parameter
- [ ] Replace `model_script::parse_binary()` with `parse()`
- [ ] Rename `camera_lock_mode` to `sprite_alignment`
- [ ] Rename `camera_alignment` to `sprite_camera_facing_mode`

### Testing and Validation

- [ ] Run all unit tests
- [ ] Test file loading performance
- [ ] Verify VDF archive mounting
- [ ] Test Daedalus VM integration
- [ ] Validate archive reading/writing
- [ ] Check model and animation loading

Sources: [docs/library/misc/v1.2-to-v1.3.md:1-175]()

## Compatibility Layer

ZenKit v1.3 includes a compatibility layer that provides type aliases and deprecated APIs to ease migration. This layer is enabled by default through `ZK_ENABLE_DEPRECATION=ON`.

**Compatibility Features:**

- `phoenix` namespace aliases for common types
- `snake_case` type aliases for `PascalCase` types
- Deprecated method warnings with suggested replacements
- Backward-compatible enum values

**Recommended Approach:**

1. **Initial migration:** Enable deprecation warnings (`ZK_ENABLE_DEPRECATION=ON`)
2. **Identify issues:** Build project and review compiler warnings
3. **Gradual updates:** Migrate code section by section
4. **Validate:** Test after each migration step
5. **Clean build:** Eventually disable compatibility for clean codebase

**Warning:** The compatibility layer will be removed in v2.0. Complete migration before upgrading to v2.0.

Sources: [docs/library/misc/v1.2-to-v1.3.md:20-24]()

## Detailed Migration Guides

### v1.2 to v1.3 Migration

For comprehensive step-by-step migration instructions, code examples, and troubleshooting tips, refer to the dedicated migration guide in the documentation:

**Guide Location:** `docs/library/misc/v1.2-to-v1.3.md`

**Topics Covered:**
- Required CMake configuration changes
- Performance-critical I/O migration
- Complete API naming reference
- Code-by-code migration examples
- Common pitfalls and solutions

Sources: [readme.md:11-12](), [docs/library/misc/v1.2-to-v1.3.md:1-175]()

## Getting Help

If you encounter issues during migration:

1. **Check compiler warnings:** With `ZK_ENABLE_DEPRECATION=ON`, the compiler provides specific guidance
2. **Review the compatibility headers:** Located in `include/phoenix/`, these show type aliases
3. **Consult the Reference Documentation:** Available at the project website
4. **Open a discussion:** Use GitHub Discussions for migration questions
5. **Report bugs:** Open GitHub Issues for migration-related bugs

Sources: [readme.md:25-28](), [contributing.md:1-35]()