<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · extra page Hi-Res Textures and Custom Assets · fetched 2026-11-12 -->

# Hi-Res Textures and Custom Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/FileSearch.cpp
- Source/Core/Common/FileSearch.h
- Source/Core/Common/JsonUtil.cpp
- Source/Core/Common/JsonUtil.h
- Source/Core/VideoCommon/Assets/CustomAsset.cpp
- Source/Core/VideoCommon/Assets/CustomAsset.h
- Source/Core/VideoCommon/Assets/CustomAssetLibrary.h
- Source/Core/VideoCommon/Assets/CustomAssetLoader.cpp
- Source/Core/VideoCommon/Assets/CustomAssetLoader.h
- Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp
- Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.h
- Source/Core/VideoCommon/Assets/MeshAsset.cpp
- Source/Core/VideoCommon/Assets/MeshAsset.h
- Source/Core/VideoCommon/Assets/ShaderAsset.cpp
- Source/Core/VideoCommon/Assets/ShaderAsset.h
- Source/Core/VideoCommon/Assets/TextureAsset.cpp
- Source/Core/VideoCommon/Assets/TextureAsset.h
- Source/Core/VideoCommon/Assets/TextureAssetUtils.cpp
- Source/Core/VideoCommon/Assets/TextureAssetUtils.h
- Source/Core/VideoCommon/BPFunctions.cpp
- Source/Core/VideoCommon/BPFunctions.h
- Source/Core/VideoCommon/BPMemory.cpp
- Source/Core/VideoCommon/BPMemory.h
- Source/Core/VideoCommon/BPStructs.cpp
- Source/Core/VideoCommon/HiresTextures.cpp
- Source/Core/VideoCommon/HiresTextures.h
- Source/Core/VideoCommon/TextureCacheBase.cpp
- Source/Core/VideoCommon/TextureCacheBase.h
- Source/Core/VideoCommon/VertexManagerBase.cpp
- Source/Core/VideoCommon/VertexManagerBase.h

</details>



## Overview

This document describes Dolphin's system for loading and managing custom textures and other visual assets that replace the original GameCube and Wii textures with higher-resolution alternatives. The system supports automatic discovery of custom texture packs, memory-aware asset loading with priority queuing, and hot-reloading when files change on disk.

For information about the base texture cache system that manages emulated textures, see [Texture Cache](#3.3.1).

## Architecture Overview

The custom asset system consists of several cooperating subsystems: asset discovery and file watching, memory-managed loading with priority queuing, and integration with the texture cache.

```mermaid
graph TB
    subgraph "Discovery & File Watching"
        HiresUpdate["HiresTexture::Update()"]
        FileLib["DirectFilesystemAssetLibrary<br/>s_file_library"]
        FileWatch["File System Watching"]
    end
    
    subgraph "Asset Management"
        AssetCache["CustomAssetCache"]
        PriorityQueue["AssetPriorityQueue<br/>m_active_assets<br/>m_pending_assets"]
        AssetLoader["CustomAssetLoader<br/>m_asset_loader"]
        AssetData["AssetData<br/>m_asset_handle_to_data"]
    end
    
    subgraph "Texture Cache Integration"
        TCacheEntry["TCacheEntry<br/>hires_texture<br/>last_load_time"]
        TexCache["TextureCacheBase"]
        DidChange["DidLinkedAssetsChange()"]
    end
    
    subgraph "Resource Loading"
        CustomResMgr["CustomResourceManager"]
        TexDataRes["TextureDataResource"]
    end
    
    HiresUpdate --> FileLib
    FileLib --> FileWatch
    FileWatch --> AssetCache
    
    AssetCache --> PriorityQueue
    AssetCache --> AssetLoader
    AssetCache --> AssetData
    
    TexCache --> TCacheEntry
    TexCache --> DidChange
    DidChange --> TCacheEntry
    
    TCacheEntry --> AssetCache
    AssetCache --> CustomResMgr
    CustomResMgr --> TexDataRes
    
    AssetLoader --> TexDataRes
```

**Sources:**
- [Source/Core/VideoCommon/HiresTextures.h:23-40]()
- [Source/Core/VideoCommon/Assets/CustomAssetCache.h:26-48]()
- [Source/Core/VideoCommon/TextureCacheBase.h:120-173]()

## Texture Directory Structure and Discovery

Custom textures are organized in directories under the user's `Load/Textures/` folder, with subdirectories named by game ID. The `HiresTexture` class scans these directories on initialization and when configuration changes.

### Directory Resolution

The system searches for textures in the following priority order:

| Priority | Directory Pattern | Example |
|----------|------------------|---------|
| 1 | Game-specific (6-char ID) | `Load/Textures/GALE01/` |
| 2 | Region-free (3-char ID) | `Load/Textures/GAL/` |

The `GetTextureDirectoriesWithGameId` function [Source/Core/VideoCommon/HiresTextures.cpp:196-216]() implements this logic, first checking for the full ID and falling back to the 3-character prefix if the specific directory does not exist.

### Texture Naming Convention

Custom textures follow a specific naming scheme to match game textures:

```
tex1_<width>x<height>_<texturehash>_<tluthash>_<format>[_arb].png
```

- `tex1_` - Required prefix constant [Source/Core/VideoCommon/HiresTextures.cpp:27]()
- `<texturehash>` - Hash of the texture data, or `$` for wildcard
- `<tluthash>` - Hash of palette data (for indexed formats), or `$` for wildcard
- `<format>` - Texture format identifier
- `_arb` - Optional suffix indicating arbitrary mipmaps (non-downscaled) [Source/Core/VideoCommon/HiresTextures.cpp:108-111]()

```mermaid
graph LR
    Scan["HiresTexture::Update()"]
    GetDirs["GetTextureDirectoriesWithGameId()"]
    DoFileSearch["Common::DoFileSearch()<br/>.png, .dds files"]
    ParseName["Parse 'tex1_' prefix<br/>Extract _arb suffix"]
    MapStore["s_hires_texture_id_to_arbmipmap<br/>&lt;filename, has_arb&gt;"]
    FileLibMap["s_file_library-&gt;SetAssetIDMapData()<br/>filename → filepath"]
    
    Scan --> GetDirs
    GetDirs --> DoFileSearch
    DoFileSearch --> ParseName
    ParseName --> MapStore
    ParseName --> FileLibMap
```

**Sources:**
- [Source/Core/VideoCommon/HiresTextures.cpp:79-154]()
- [Source/Core/VideoCommon/HiresTextures.cpp:196-216]()
- [Source/Core/VideoCommon/HiresTextures.cpp:27]()

## Graphics Mod Pipeline

Dolphin supports a graphics mod system that allows for custom shaders, materials, and meshes in addition to textures.

### Asset Library and Loading
The `DirectFilesystemAssetLibrary` [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.h:17-38]() provides the interface for loading these complex assets from the filesystem. It handles:
- **Raster Surface Shaders**: Loading vertex/pixel source and JSON metadata [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:43-160]().
- **Materials**: Parsing JSON material definitions [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:162-218]().
- **Meshes**: Loading custom geometry data [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:220-234]().

### Shader Property Parsing
Custom shaders can define properties (uniforms) in their JSON metadata. The `ShaderAsset.cpp` [Source/Core/VideoCommon/Assets/ShaderAsset.cpp:78-142]() file contains the logic for parsing these properties into types like `int`, `float`, `rgb`, and `rgba`.

```mermaid
graph TD
    JSON["JSON Metadata"]
    Parse["ParseShaderProperties"]
    Val["ParseShaderValue"]
    
    JSON --> Parse
    Parse --> Val
    Val --> TypeInt["int/int2/int3/int4"]
    Val --> TypeFloat["float/float2/float3/float4"]
    Val --> TypeColor["rgb/rgba"]
    Val --> TypeBool["bool"]
```
**Sources:**
- [Source/Core/VideoCommon/Assets/ShaderAsset.cpp:78-142]()
- [Source/Core/VideoCommon/Assets/DirectFilesystemAssetLibrary.cpp:129-151]()

## Custom Asset Cache System

The `CustomAssetCache` manages asset lifecycle, memory usage, and loading priorities using a priority queue system.

### Asset Priority Queue
The `AssetPriorityQueue` uses a doubly-linked list with iterator lookup for O(1) priority updates. This is used to maintain LRU (Least Recently Used) ordering for eviction.

**Sources:**
- [Source/Core/VideoCommon/Assets/CustomAssetCache.h:106-174]()

## Integration with Texture Cache

The texture cache queries for custom textures during texture loading and checks for changes to invalidate stale entries.

### Custom Texture Lookup
When the `TextureCacheBase` identifies a texture that needs to be loaded, it calls `HiresTexture::Search()` [Source/Core/VideoCommon/HiresTextures.cpp:163-182]().

```mermaid
sequenceDiagram
    participant TC as TextureCacheBase
    participant HT as HiresTexture
    participant Lib as DirectFilesystemAssetLibrary
    participant Res as CustomResourceManager
    
    TC->>HT: Search(texture_info)
    HT->>HT: GetNameArbPair()
    HT-->>TC: Return HiresTexture Object
    
    TC->>HT: LoadTexture()
    HT->>Res: GetTextureDataFromAsset(id, s_file_library)
    Res->>Lib: Load asset data
    Res-->>TC: Return TextureDataResource
```

**Sources:**
- [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()
- [Source/Core/VideoCommon/HiresTextures.cpp:189-194]()
- [Source/Core/VideoCommon/TextureCacheBase.h:171-173]()

### Change Detection
The `TextureCacheBase` periodically checks if custom assets have changed on disk. If `DidLinkedAssetsChange()` returns true, the texture is invalidated.

```cpp
// Source/Core/VideoCommon/TextureCacheBase.cpp:264-272
bool TextureCacheBase::DidLinkedAssetsChange(const TCacheEntry* entry) const
{
  if (!entry->hires_texture)
    return false;

  const VideoCommon::TextureDataResource* resource = entry->hires_texture->LoadTexture();
  return resource && resource->GetLoadTime() > entry->last_load_time;
}
```

**Sources:**
- [Source/Core/VideoCommon/TextureCacheBase.cpp:264-272]()

## Configuration and Lifecycle

The system reacts to changes in `VideoConfig`. If `bHiresTextures` or `bCacheHiresTextures` are toggled, `HiresTexture::Update()` is called to re-scan directories [Source/Core/VideoCommon/TextureCacheBase.cpp:148-154]().

### Cleanup
The `TextureCacheBase::Cleanup()` function [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]() runs every frame to remove textures that haven't been used for `TEXTURE_KILL_THRESHOLD` (64 frames). This prevents memory bloat from custom textures that are no longer active.

**Sources:**
- [Source/Core/VideoCommon/TextureCacheBase.cpp:62-64]()
- [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]()
- [Source/Core/VideoCommon/HiresTextures.cpp:74-77]()

---

