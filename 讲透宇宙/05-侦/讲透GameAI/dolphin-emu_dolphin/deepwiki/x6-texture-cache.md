<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · extra page Texture Cache · fetched 2026-11-12 -->

# Texture Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/Common/FileSearch.cpp
- Source/Core/Common/FileSearch.h
- Source/Core/VideoBackends/Software/TextureEncoder.cpp
- Source/Core/VideoBackends/Software/TextureSampler.cpp
- Source/Core/VideoCommon/BPFunctions.cpp
- Source/Core/VideoCommon/BPFunctions.h
- Source/Core/VideoCommon/BPMemory.cpp
- Source/Core/VideoCommon/BPMemory.h
- Source/Core/VideoCommon/BPStructs.cpp
- Source/Core/VideoCommon/FramebufferManager.cpp
- Source/Core/VideoCommon/FramebufferManager.h
- Source/Core/VideoCommon/HiresTextures.cpp
- Source/Core/VideoCommon/HiresTextures.h
- Source/Core/VideoCommon/TextureCacheBase.cpp
- Source/Core/VideoCommon/TextureCacheBase.h
- Source/Core/VideoCommon/TextureDecoder.h
- Source/Core/VideoCommon/TextureDecoder_Common.cpp
- Source/Core/VideoCommon/TextureDecoder_Generic.cpp
- Source/Core/VideoCommon/TextureDecoder_x64.cpp
- Source/Core/VideoCommon/TextureInfo.cpp
- Source/Core/VideoCommon/TextureInfo.h
- Source/Core/VideoCommon/VertexManagerBase.cpp
- Source/Core/VideoCommon/VertexManagerBase.h
- Source/Core/VideoCommon/sfont.inc

</details>



## Purpose and Scope

The texture cache system manages all texture resources used during GameCube and Wii emulation. It handles loading textures from emulated memory, caching them on the host GPU, managing EFB (Embedded Frame Buffer) and XFB (External Frame Buffer) copies, supporting custom hi-res texture replacements, and performing format conversions. The texture cache uses a dual-map caching strategy to efficiently locate textures by both memory address and content hash, while implementing memory management policies to prevent unbounded growth.

For information about shader generation for texture operations, see [3.2](). For details on video backend implementations, see [3.1](). For custom texture asset management, see [3.3.2]().

## Architecture Overview

The texture cache is centered around the `TextureCacheBase` class, which maintains multiple data structures for efficient texture lookup and management. The system uses a dual-map approach where textures can be located either by their memory address or by their content hash.

### Dual-Map Caching System

```mermaid
graph TB
    subgraph "Cache Data Structures"
        AddrMap["m_textures_by_address<br/>TexAddrCache (std::multimap&lt;u32, std::shared_ptr&lt;TCacheEntry&gt;&gt;)<br/>Address → Entry"]
        HashMap["m_textures_by_hash<br/>TexHashCache (std::multimap&lt;u64, std::shared_ptr&lt;TCacheEntry&gt;&gt;)<br/>Hash → Entry"]
        BoundTex["m_bound_textures<br/>std::array&lt;std::shared_ptr&lt;TCacheEntry&gt;, 8&gt;<br/>Active Textures"]
        TexPool["m_texture_pool<br/>TexPool (std::unordered_multimap)<br/>Reusable Textures"]
    end
    
    subgraph "TCacheEntry"
        Entry["TCacheEntry<br/>texture: AbstractTexture<br/>framebuffer: AbstractFramebuffer"]
        EntryData["addr: u32<br/>size_in_bytes: u32<br/>hash: u64<br/>base_hash: u64<br/>format: TextureAndTLUTFormat"]
        EntryState["is_efb_copy: bool<br/>is_xfb_copy: bool<br/>frameCount: int<br/>references: unordered_set"]
    end
    
    subgraph "Lookup Operations"
        AddrLookup["FindOverlappingTextures()<br/>Address Range Query"]
        HashLookup["GetTexture()<br/>Hash-Based Lookup"]
        LoadOp["Load(u32 stage)<br/>Bind Texture"]
    end
    
    AddrLookup --> AddrMap
    HashLookup --> HashMap
    LoadOp --> AddrMap
    LoadOp --> HashMap
    
    AddrMap --> Entry
    HashMap --> Entry
    BoundTex --> Entry
    Entry --> EntryData
    Entry --> EntryState
    
    Entry -->|"Released"| TexPool
    TexPool -->|"Reused"| Entry
```

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.h:121-240](), [Source/Core/VideoCommon/TextureCacheBase.h:410-457]()

The texture cache maintains:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `m_textures_by_address` | `TexAddrCache` | Primary lookup by GameCube memory address [Source/Core/VideoCommon/TextureCacheBase.h:448]() |
| `m_textures_by_hash` | `TexHashCache` | Secondary lookup by content hash [Source/Core/VideoCommon/TextureCacheBase.h:451]() |
| `m_bound_textures` | `std::array<std::shared_ptr<TCacheEntry>, 8>` | Currently bound textures for the active draw [Source/Core/VideoCommon/TextureCacheBase.h:412]() |
| `m_texture_pool` | `TexPool` | Pool of reusable texture objects [Source/Core/VideoCommon/TextureCacheBase.h:454]() |
| `m_pending_efb_copies` | `std::vector<std::shared_ptr<TCacheEntry>>` | EFB copies awaiting flush to RAM [Source/Core/VideoCommon/TextureCacheBase.h:457]() |

## Texture Lookup and Loading

The texture cache uses a multi-stage lookup process to find or create textures as needed by the emulated GPU.

### Texture Load Pipeline

```mermaid
graph TB
    Start["Load(u32 stage)"]
    GetInfo["Extract TextureInfo<br/>from BP/XF Memory"]
    CalcHash["Calculate Hashes<br/>base_hash, full_hash"]
    
    CheckAddr{"Address<br/>Lookup"}
    CheckHash{"Hash<br/>Match?"}
    
    CheckCustom{"Custom<br/>Texture?"}
    LoadCustom["HiresTexture::Search()<br/>Load Custom Asset"]
    
    Decode{"GPU<br/>Decode?"}
    DecodeGPU["DecodeTextureOnGPU()"]
    DecodeCPU["CPU Decode<br/>TexDecoder"]
    
    CreateEntry["CreateTextureEntry()<br/>Allocate Texture"]
    ApplyPalette{"Palette<br/>Format?"}
    PaletteConv["ApplyPaletteToEntry()"]
    
    PartialUpdate["DoPartialTextureUpdates()<br/>Check EFB Overlaps"]
    
    BindTexture["Bind to Stage<br/>m_bound_textures[stage]"]
    Return["Return TCacheEntry"]
    
    Start --> GetInfo
    GetInfo --> CalcHash
    CalcHash --> CheckAddr
    
    CheckAddr -->|"Found"| CheckHash
    CheckAddr -->|"Not Found"| CheckCustom
    
    CheckHash -->|"Match"| PartialUpdate
    CheckHash -->|"Mismatch"| CheckCustom
    
    CheckCustom -->|"Yes"| LoadCustom
    CheckCustom -->|"No"| Decode
    LoadCustom --> CreateEntry
    
    Decode -->|"Yes"| DecodeGPU
    Decode -->|"No"| DecodeCPU
    DecodeGPU --> CreateEntry
    DecodeCPU --> CreateEntry
    
    CreateEntry --> ApplyPalette
    ApplyPalette -->|"Yes"| PaletteConv
    ApplyPalette -->|"No"| PartialUpdate
    PaletteConv --> PartialUpdate
    
    PartialUpdate --> BindTexture
    BindTexture --> Return
```

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.cpp:1197-1485]() (Note: Reference from truncated file content logic)

The `Load()` function performs the following steps:
1. **Extract parameters** from BP memory (e.g., `bpmem.tex_image0`). [Source/Core/VideoCommon/BPMemory.h:84-95]()
2. **Calculate hashes** - A `base_hash` for the raw data and a combined `hash` including palette state. [Source/Core/VideoCommon/TextureCacheBase.h:198-202]()
3. **Address lookup** - Search `m_textures_by_address` for the memory range. [Source/Core/VideoCommon/TextureCacheBase.cpp:179]()
4. **Custom texture check** - Call `HiresTexture::Search(texture_info)`. [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()
5. **Partial updates** - Apply overlapping EFB copies via `DoPartialTextureUpdates()`. [Source/Core/VideoCommon/TextureCacheBase.cpp:808]()

## EFB and XFB Copy Operations

EFB copies are triggered by writes to the `BPMEM_TRIGGER_EFB_COPY` register. [Source/Core/VideoCommon/BPStructs.cpp:180-190]()

### EFB Copy Pipeline

```mermaid
graph TB
    Trigger["BPWritten(BPMEM_TRIGGER_EFB_COPY)"]
    FlushP["FlushPipeline()"]
    CacheEFB["g_texture_cache-&gt;FlushEFBCopies()"]
    
    subgraph "TextureCacheBase::CopyRenderTargetToTexture"
        Params["EFBCopyParams<br/>Format, Dimensions, Filters"]
        CheckVRAM{"Copy to<br/>VRAM?"}
        
        AllocEntry["AllocateCacheEntry()<br/>Create TCacheEntry"]
        MarkEFB["SetEfbCopy()<br/>is_efb_copy = true"]
        
        AllocStaging["GetEFBCopyStagingTexture()"]
        AddPending["Add to<br/>m_pending_efb_copies"]
    end
    
    Trigger --> FlushP
    FlushP --> CacheEFB
    CacheEFB --> Params
    Params --> CheckVRAM
    
    CheckVRAM -->|"Yes"| AllocEntry
    AllocEntry --> MarkEFB
    
    CheckVRAM -->|"No"| AllocStaging
    AllocStaging --> AddPending
```

**Sources:** [Source/Core/VideoCommon/BPStructs.cpp:180-190](), [Source/Core/VideoCommon/TextureCacheBase.cpp:619-771]()

### Deferred EFB Copy Flushing

EFB copies to RAM are deferred and batched. The `m_pending_efb_copies` list is processed during `FlushEFBCopies()`. [Source/Core/VideoCommon/TextureCacheBase.cpp:137]()

## Partial Texture Updates

This system handles cases where a game draws to the EFB and then uses that memory region as a texture.

### Partial Update Logic

```mermaid
graph TB
    Start["DoPartialTextureUpdates()"]
    FindOverlap["FindOverlappingTextures()"]
    Iterate["Iterate Overlapping TCacheEntry"]
    
    CheckStride{"memory_stride Match?"}
    CheckHash{"CalculateHash() Valid?"}
    
    CopyRect["CopyRectangleFromTexture()"]
    CreateRef["CreateReference()"]
    
    Start --> FindOverlap
    FindOverlap --> Iterate
    Iterate --> CheckStride
    CheckStride -->|"Yes"| CheckHash
    CheckHash -->|"Match"| CopyRect
    CopyRect --> CreateRef
```

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.cpp:808-988](), [Source/Core/VideoCommon/TextureCacheBase.h:205-210]()

## Memory Management and Eviction

The cache uses a frame-counting mechanism to evict unused textures.

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `TEXTURE_KILL_THRESHOLD` | 64 | Frames before a texture is considered for eviction [Source/Core/VideoCommon/TextureCacheBase.cpp:63]() |
| `TEXTURE_POOL_KILL_THRESHOLD` | 3 | Frames before a pooled texture is destroyed [Source/Core/VideoCommon/TextureCacheBase.cpp:64]() |

### Eviction Policy (`Cleanup`)

The `Cleanup(int _frameCount)` function iterates through `m_textures_by_address`.
1. If an entry's `frameCount` is `FRAMECOUNT_INVALID`, it is set to the current frame. [Source/Core/VideoCommon/TextureCacheBase.cpp:183-187]()
2. If the age exceeds `TEXTURE_KILL_THRESHOLD`:
    - Standard textures are removed via `InvalidateTexture()`. [Source/Core/VideoCommon/TextureCacheBase.cpp:208]()
    - EFB copies are only removed if their hash has changed (indicating the RAM content was modified). [Source/Core/VideoCommon/TextureCacheBase.cpp:197-199]()

**Sources:** [Source/Core/VideoCommon/TextureCacheBase.cpp:177-234]()

## Custom Texture Support

The `HiresTexture` class manages high-resolution texture replacements.

### HiresTexture Lifecycle

```mermaid
graph LR
    Update["HiresTexture::Update()"]
    SearchFS["DoFileSearch()<br/>.png, .dds"]
    Library["DirectFilesystemAssetLibrary<br/>Watch()"]
    CacheHT["s_hires_texture_cache"]
    
    Update --> SearchFS
    SearchFS --> Library
    Library --> CacheHT
```

**Sources:** [Source/Core/VideoCommon/HiresTextures.cpp:79-154]()

- **Search**: When a texture is loaded, `HiresTexture::Search(texture_info)` is called to find a matching custom asset by name (e.g., `tex1_...`). [Source/Core/VideoCommon/HiresTextures.cpp:163-182]()
- **Arbitrary Mipmaps**: If a texture filename contains `_arb`, `has_arbitrary_mipmaps` is set to true, preventing the emulator from generating standard mip levels. [Source/Core/VideoCommon/HiresTextures.cpp:108-111]()

## Format Conversion

The system handles conversion from GameCube-specific formats (e.g., CMPR, RGB565, I4) to host formats (RGBA8).

### Decoding Pipeline

- **CPU Decoding**: Uses `TextureDecoder.h` utilities (e.g., `DecodePixel_IA8`, `DecodePixel_RGB565`). [Source/Core/VideoCommon/TextureDecoder_x64.cpp:24-40]()
- **GPU Decoding**: If `bEnableGPUTextureDecoding` is set, specialized shaders perform the conversion. [Source/Core/VideoCommon/TextureCacheBase.cpp:164]()
- **Palette Conversion**: Color-indexed formats (C4, C8, C14X2) use a TLUT (Texture Lookup Table) from TMEM. [Source/Core/VideoCommon/TextureDecoder_x64.cpp:215-240]()

**Sources:** [Source/Core/VideoCommon/TextureDecoder_x64.cpp:1-240](), [Source/Core/VideoCommon/TextureCacheBase.cpp:160-170]()

---

