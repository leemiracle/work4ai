<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 4 Resource Management · fetched 2026-11-12 -->

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/ModuleDef.ts
- src/layaAir/laya/d3/ModuleDef.ts
- src/layaAir/laya/d3/loaders/CubemapLoader.ts
- src/layaAir/laya/loaders/ScriptableObjectLoader.ts
- src/layaAir/laya/loaders/TextureLoader.ts
- src/layaAir/laya/net/Loader.ts
- src/layaAir/laya/net/URL.ts
- src/layaAir/laya/resource/AssetDb.ts
- src/layaAir/laya/resource/BaseTexture.ts
- src/layaAir/laya/resource/Resource.ts
- src/layaAir/laya/resource/ScriptableObject.ts
- src/layaAir/laya/resource/Texture.ts
- src/layaAir/laya/resource/Texture2D.ts
- src/layaAir/laya/ui/ModuleDef.ts

</details>



The LayaAir resource management system handles the loading, caching, lifecycle management, and disposal of game assets including textures, models, audio, animations, and prefabs. This system provides a unified interface for loading different resource types while managing memory usage and handling dependencies between assets.

For information about 2D rendering textures specifically, see [Texture Management](#4.1). For 3D scene and material management, see [3D Asset Loaders and glTF](#4.2).

## Core Architecture

The resource management system is built around the `Loader` class and specialized `IResourceLoader` implementations that handle different asset types. The `Loader` acts as a central dispatcher, managing task priority, concurrency, and caching.

**Core Entities and Systems**

| Entity | Role | File Reference |
|:---|:---|:---|
| `Loader` | Main entry point for loading; manages task queues and caching. | [src/layaAir/laya/net/Loader.ts:143-143]() |
| `IResourceLoader` | Interface for specialized loaders (Texture, glTF, Hierarchy). | [src/layaAir/laya/net/Loader.ts:37-40]() |
| `AssetDb` | Manages asset metadata, UUID-to-URL mapping, and sub-asset resolution. | [src/layaAir/laya/resource/AssetDb.ts:6-11]() |
| `URL` | Handles path normalization, base path joining, and versioning. | [src/layaAir/laya/net/URL.ts:16-16]() |
| `Resource` | Base class for all managed assets; handles reference counting and memory tracking. | [src/layaAir/laya/resource/Resource.ts:14-14]() |

### System Relationship Diagram

Title: Resource Management System Architecture
```mermaid
graph TB
    subgraph "Laya.loader (Loader)"
        L["Loader Instance"]
        L_Cache["loadedMap<br/>URL -> Resource"]
        L_Tasks["_loadings<br/>Map<URL, LoadTask>"]
    end
    
    subgraph "Asset Identification"
        ADB["AssetDb.inst"]
        URL_SYS["URL Class"]
    end

    subgraph "Specialized Loaders"
        T2DL["Texture2DLoader"]
        SL["ScriptableObjectLoader"]
        CL["CubemapLoader"]
    end

    subgraph "Resources (Code Entities)"
        R_BASE["Resource (Base)"]
        R_TEX["Texture2D"]
        R_TCUBE["TextureCube"]
        R_SCO["ScriptableObject"]
    end

    L --> ADB
    L --> URL_SYS
    L --> T2DL
    L --> SL
    L --> CL

    T2DL -- "produces" --> R_TEX
    CL -- "produces" --> R_TCUBE
    SL -- "produces" --> R_SCO

    R_TEX -- "inherits" --> R_BASE
    R_TCUBE -- "inherits" --> R_BASE
    R_SCO -- "inherits" --> R_BASE
```
Sources: [src/layaAir/laya/net/Loader.ts:143-184](), [src/layaAir/laya/loaders/TextureLoader.ts:24-54](), [src/layaAir/laya/resource/Resource.ts:14-15](), [src/layaAir/laya/resource/AssetDb.ts:6-12]()

## Loading Pipeline

The resource loading follows a multi-stage pipeline. When loading is initiated, the engine resolves the URL (handling UUIDs via `AssetDb`), identifies the correct `IResourceLoader` based on file extension or provided type, and executes the fetch/parse sequence.

### Execution Flow (Natural Language to Code)

Title: Resource Loading Pipeline Flow
```mermaid
flowchart TD
    Start["Request: Loader.load(url)"]
    
    subgraph "Phase 1: Identification"
        U1["URL.formatURL(url)"]
        U2["AssetDb.UUID_to_URL(uuid)"]
        U3["AssetDb.resolveURL(url)"]
    end

    subgraph "Phase 2: Task Management"
        T1["Check Cache / loadedMap"]
        T2["Create ILoadTask"]
        T3["Instantiate IResourceLoader"]
    end

    subgraph "Phase 3: Processing"
        P1["Loader.fetch(url, type)"]
        P2["IResourceLoader.load(task)"]
        P3["IResourceLoader.postLoad(task, content)"]
    end

    Start --> U1
    U1 --> U2
    U2 --> U3
    U3 --> T1
    T1 -- "Miss" --> T2
    T2 --> T3
    T3 --> P1
    P1 --> P2
    P2 --> P3
    P3 -- "Success" --> Final["Resource Cached & Returned"]
```
Sources: [src/layaAir/laya/net/URL.ts:130-185](), [src/layaAir/laya/resource/AssetDb.ts:83-97](), [src/layaAir/laya/net/Loader.ts:26-35]()

## URL Resolution and Asset Database

The system supports flexible URL resolution. The `AssetDb` allows the engine to refer to assets by a stable UUID (`res://<uuid>`), which is then mapped to a physical path.

- **UUID Resolution**: `AssetDb.inst.UUID_to_URL` converts unique identifiers to project paths [src/layaAir/laya/resource/AssetDb.ts:45-47]().
- **Path Formatting**: `URL.formatURL` joins base paths and handles versioning strings for cache busting [src/layaAir/laya/net/URL.ts:130-185]().
- **Safe Extensions**: Mini-game platforms often require converting engine extensions to standard ones via `URL.initMiniGameExtensionOverrides` using the `safeFileExtConversionMap` [src/layaAir/laya/net/URL.ts:70-77]().

Sources: [src/layaAir/laya/net/URL.ts:47-77](), [src/layaAir/laya/resource/AssetDb.ts:45-97]()

## Resource Lifecycle Management

Resources implement reference counting through the `Resource` base class. This ensures that assets are only kept in memory while they are being used by nodes or components in the scene.

- **Reference Counting**: The engine tracks usage via `_referenceCount`. When it reaches zero, resources become candidates for destruction [src/layaAir/laya/resource/Resource.ts:205-207]().
- **Automatic Cleanup**: `Resource.destroyUnusedResources()` iterates through `_idResourcesMap` and calls `destroy()` on those with zero references that are not locked [src/layaAir/laya/resource/Resource.ts:69-101]().
- **Memory Tracking**: The `Resource` class tracks both `cpuMemory` and `gpuMemory` globally and per-instance via `_setCPUMemory` and `_setGPUMemory` [src/layaAir/laya/resource/Resource.ts:46-63]().
- **Locking**: Critical resources can be "locked" by setting `resource.lock = true`, preventing them from being automatically released [src/layaAir/laya/resource/Resource.ts:117-117](). For example, `Texture2D.whiteTexture` is locked during initialization [src/layaAir/laya/resource/Texture2D.ts:114-114]().

Sources: [src/layaAir/laya/resource/Resource.ts:46-207](), [src/layaAir/laya/resource/Texture2D.ts:114-114]()

## Specialized Loading Systems

### Texture and Image Management
The `Texture2DLoader` handles standard image formats and compressed textures (DDS, KTX, PVR, HDR). It utilizes `AssetDb` metadata to determine if a platform-specific compressed format should be loaded instead of the original source [src/layaAir/laya/loaders/TextureLoader.ts:43-90]().
For details, see [Texture Management](#4.1).

### 3D Assets and Cubemaps
The `CubemapLoader` processes cubemap textures and KTX container files, setting up filtering and mipmapping parameters [src/layaAir/laya/d3/loaders/CubemapLoader.ts:47-86]().
For details, see [3D Asset Loaders and glTF](#4.2).

### Scriptable Objects and Serialization
Scriptable objects and configuration assets are processed via `ScriptableObjectLoader`, which handles dependency collection and JSON deserialization [src/layaAir/laya/loaders/ScriptableObjectLoader.ts:10-60]().

Sources: [src/layaAir/laya/loaders/TextureLoader.ts:43-90](), [src/layaAir/laya/d3/loaders/CubemapLoader.ts:47-86](), [src/layaAir/laya/loaders/ScriptableObjectLoader.ts:10-60]()

---

