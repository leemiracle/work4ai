<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 1 Overview · fetched 2026-11-16 -->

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

