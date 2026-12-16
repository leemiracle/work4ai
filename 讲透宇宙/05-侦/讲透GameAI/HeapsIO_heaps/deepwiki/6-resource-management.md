<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 6 Resource Management · fetched 2026-11-12 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/col/Cylinder.hx
- h3d/prim/ColliderData.hx
- hxd/Res.hx
- hxd/Save.hx
- hxd/fmt/fbx/BaseLibrary.hx
- hxd/fmt/fbx/HMDOut.hx
- hxd/fmt/hmd/Data.hx
- hxd/fmt/hmd/Dump.hx
- hxd/fmt/hmd/Reader.hx
- hxd/fmt/hmd/Writer.hx
- hxd/fmt/pak/FileSystem.hx
- hxd/fs/BytesFileSystem.hx
- hxd/fs/Convert.hx
- hxd/fs/EmbedFileSystem.hx
- hxd/fs/FileConverter.hx
- hxd/fs/FileEntry.hx
- hxd/fs/FileInput.hx
- hxd/fs/FileSystem.hx
- hxd/fs/LoadedBitmap.hx
- hxd/fs/LocalFileSystem.hx
- hxd/fs/MultiFileSystem.hx
- hxd/res/Any.hx
- hxd/res/EmbedOptions.hx
- hxd/res/FileTree.hx
- hxd/res/Gradients.hx
- hxd/res/Loader.hx
- hxd/res/Model.hx
- hxd/res/Resource.hx

</details>



Resource Management in the Heaps engine provides a unified system for loading, manipulating, and caching game assets such as textures, models, sounds, and other file-based resources. This system handles resource loading from various sources, automatic conversion between formats, and efficient resource caching.

## Overview

The Heaps resource management system provides a layer of abstraction that allows game code to work with assets regardless of their source location (filesystem, embedded resources, package files) or original format. It consists of several interconnected components:

```mermaid
flowchart TD
    subgraph "Resource Management System"
        FS["FileSystem Interface"] --> Entry["FileEntry Class"]
        Entry --> FI["FileInput"]
        FS --> Loader["Loader Class"]
        Loader --> Resource["Resource Classes"]
        FS --> FC["FileConverter"]
        FC --> Conv["Convert System"]
    end

    Game["Game Code"] --> Loader
    Game --> Resource
    
    subgraph "File Sources"
        Local["Local Files"]
        Embed["Embedded Resources"]
        Pak["Pak Archives"]
        Bytes["Memory/Bytes"]
    end
    
    Local --> FS
    Embed --> FS
    Pak --> FS
    Bytes --> FS
```

Sources: [hxd/fs/FileSystem.hx:1-18](), [hxd/fs/FileEntry.hx:3-84](), [hxd/res/Loader.hx:12-100](), [hxd/fs/FileConverter.hx:27-111](), [hxd/fs/Convert.hx:4-104]()

## File System Abstraction

At the core of resource management is the `FileSystem` interface, which provides a unified way to access resources regardless of their source. Multiple implementations are available for different use cases:

```mermaid
classDiagram
    class FileSystem {
        <<interface>>
        +getRoot() FileEntry
        +get(path: String) FileEntry
        +exists(path: String) Bool
        +dispose() Void
        +dir(path: String) Array~FileEntry~
    }
    
    FileSystem <|-- LocalFileSystem
    FileSystem <|-- EmbedFileSystem
    FileSystem <|-- BytesFileSystem
    FileSystem <|-- MultiFileSystem
    FileSystem <|-- PakFileSystem
    
    class FileEntry {
        +name: String
        +path: String
        +isDirectory: Bool
        +size: Int
        +getBytes() Bytes
        +readBytes(out, outPos, pos, len) Int
        +load(onReady) Void
        +iterator() Iterator~FileEntry~
    }
    
    FileEntry <|-- LocalEntry
    FileEntry <|-- EmbedEntry
    FileEntry <|-- BytesFileEntry
    FileEntry <|-- MultiFileEntry
    FileEntry <|-- PakEntry
    
    LocalFileSystem --> LocalEntry
    EmbedFileSystem --> EmbedEntry
    BytesFileSystem --> BytesFileEntry
    MultiFileSystem --> MultiFileEntry
    PakFileSystem --> PakEntry
```

Sources: [hxd/fs/FileSystem.hx:1-18](), [hxd/fs/LocalFileSystem.hx:8-32](), [hxd/fs/EmbedFileSystem.hx:5-15](), [hxd/fs/BytesFileSystem.hx:4-12](), [hxd/fs/MultiFileSystem.hx:5-15](), [hxd/fmt/pak/FileSystem.hx:135-159]()

### FileSystem Implementations

1. **LocalFileSystem**: Accesses files from the local file system. [hxd/fs/LocalFileSystem.hx:313-350]().
   - Supports file watching for hot-reloading via `watch()`. [hxd/fs/LocalFileSystem.hx:193-292]().
   - Integrates with the conversion system through `FileConverter`. [hxd/fs/LocalFileSystem.hx:316-320]().

2. **EmbedFileSystem**: Accesses resources embedded in the application at compile-time. [hxd/fs/EmbedFileSystem.hx:5-15]().
   - Used for shipping resources within the compiled binary.

3. **BytesFileSystem**: Accesses resources from in-memory binary data. [hxd/fs/BytesFileSystem.hx:4-12]().
   - Useful for dynamically generated resources.

4. **MultiFileSystem**: Combines multiple file systems. [hxd/fs/MultiFileSystem.hx:5-15]().
   - Provides a prioritized layered approach to resource access.

5. **PakFileSystem**: Accesses resources from packed archive files (.pak). [hxd/fmt/pak/FileSystem.hx:135-159]().
   - Efficient for distributing many small files and reduces disk operations. [hxd/fmt/pak/FileSystem.hx:161-171]().

Sources: [hxd/fs/LocalFileSystem.hx:1-401](), [hxd/fmt/pak/FileSystem.hx:135-274](), [hxd/fs/EmbedFileSystem.hx:1-50]()

## Resource Loading

The `Loader` class is the primary interface for loading resources from a file system. It provides caching, type handling, and a unified API for accessing different resource types.

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant Loader as "hxd.res.Loader"
    participant FS as "hxd.fs.FileSystem"
    participant Entry as "hxd.fs.FileEntry"
    participant Resource as "hxd.res.Resource"
    
    Game->>Loader: loadCache(path, resourceType)
    
    alt Cache Hit
        Loader-->>Game: Return cached resource
    else Cache Miss
        Loader->>FS: get(path)
        FS->>Entry: Create/retrieve FileEntry
        FS-->>Loader: Return FileEntry
        Loader->>Resource: Create resource instance with entry
        Loader->>Loader: Add to cache
        Loader-->>Game: Return new resource
    end
```

Sources: [hxd/res/Loader.hx:12-52]()

### Key Loader Methods

```haxe
// Load a resource by path, returns a generic Any resource
var any = loader.load("path/to/resource");

// Load a resource and cast to specific type with caching
var image = loader.loadCache("path/to/image.png", hxd.res.Image);

// Check if a resource exists
if (loader.exists("path/to/resource")) { /* ... */ }
```

Sources: [hxd/res/Loader.hx:35-70]()

## Resource Types

Heaps provides specialized Resource classes for different types of assets:

| Resource Type | Purpose | Common Extensions |
|--------------|---------|-------------------|
| `hxd.res.Image` | 2D images and textures | png, jpg, jpeg, gif, dds |
| `hxd.res.Sound` | Audio resources | wav, mp3, ogg |
| `hxd.res.Model` | 3D model data | hmd, fbx |
| `hxd.res.BitmapFont` | Bitmap font definitions | fnt, bfnt |
| `hxd.res.Gradients` | Color gradient definitions | grd |
| `hxd.res.Any` | Generic resource wrapper | any extension |

The `Any` resource type serves as a versatile wrapper that can dynamically convert to other resource types via methods like `toTexture()`, `toModel()`, and `toSound()`. [hxd/res/Any.hx:30-64]().

Sources: [hxd/res/Any.hx:21-74](), [hxd/res/Model.hx:1-20](), [hxd/res/Gradients.hx:1-10]()

## Resource Conversion

Heaps includes a resource conversion system that automatically processes files from one format to another (e.g., FBX to HMD).

```mermaid
flowchart TD
    subgraph "Conversion System"
        FC["hxd.fs.FileConverter"] --> Config["ConvertConfig"]
        FC --> Cache["Conversion Cache"]
        FC --> Rules["ConvertRule"]
        Rules --> CMD["ConvertCommand"]
        CMD --> Conv["hxd.fs.Convert"]
    end
    
    subgraph "Specific Converters"
        FBX2HMD["ConvertFBX2HMD"]
        FNT2BFNT["FNT to BFNT"]
        SVG2PNG["SVG to PNG"]
    end
    
    Conv --> FBX2HMD
    Conv --> FNT2BFNT
    Conv --> SVG2PNG
```

Sources: [hxd/fs/Convert.hx:4-104](), [hxd/fs/FileConverter.hx:27-147]()

### Asset Pipeline (6.1)
The asset pipeline manages the transformation of source assets into engine-ready formats. It uses `hxd.fs.FileConverter` to apply rules defined in `props.json` files.
For details, see [Asset Pipeline](#6.1).

### Image Loading (6.2)
Handles the decoding of various image formats into `hxd.Pixels` and `h3d.mat.Texture`.
For details, see [Image Loading](#6.2).

### Model Processing (6.3)
Focuses on the conversion of complex 3D formats like FBX into the Heaps-specific HMD format using `hxd.fmt.fbx.HMDOut`. [hxd/fmt/fbx/HMDOut.hx:31-52]().
For details, see [Model Processing](#6.3).

### HMD Format (6.4)
The internal binary format for 3D models, containing geometry, animations, and skinning data. [hxd/fmt/hmd/Data.hx:1-100]().
For details, see [HMD Format](#6.4).

## Usage Patterns

### Macro-based Resource System
The `hxd.res.FileTree` macro generates a type-safe API for accessing resources at compile-time. [hxd/res/FileTree.hx:16-34](). By calling `hxd.Res.initLocal()` or `hxd.Res.initEmbed()`, the engine initializes the appropriate `FileSystem` and `Loader`. [hxd/Res.hx]().

Sources: [hxd/res/FileTree.hx:143-182](), [hxd/res/Loader.hx:110-120]()

### Extending the System
New converters are added by extending `hxd.fs.Convert` and registering them via `Convert.register()`. [hxd/fs/Convert.hx:95-103]().

Sources: [hxd/fs/Convert.hx:4-104](), [hxd/fs/FileConverter.hx:43-64]()

---

