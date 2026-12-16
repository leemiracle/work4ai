<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 7 Asset Pipeline · fetched 2026-11-12 -->

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Editor/ModelImporter_GLTF.cpp
- Editor/ModelImporter_OBJ.cpp
- WickedEngine/wiECS.h
- WickedEngine/wiHelper.cpp
- WickedEngine/wiHelper.h
- WickedEngine/wiResourceManager.cpp
- WickedEngine/wiResourceManager.h

</details>



The Asset Pipeline encompasses all systems responsible for loading, processing, and managing external assets in WickedEngine. This includes images, models, sounds, scripts, videos, and fonts. The pipeline handles format conversion, memory management, streaming, caching, and hot-reloading.

For information about how resources are serialized with scenes, see [Scene System](#2). For GPU resource management and texture uploading, see [Graphics Device Abstraction](#3.1).

## Overview and Architecture

The asset pipeline is centered around the `wi::resourcemanager` namespace, which provides a unified interface for loading all asset types. Resources are identified by filename and cached using weak pointers to allow automatic cleanup when no longer referenced. The system supports streaming for large textures, hot-reloading for iterative development, and optional embedding of file data for serialization.

```mermaid
graph TB
    subgraph "Asset Sources"
        FILES["File System<br/>Images, Models, Audio, etc."]
        MEMORY["Memory Buffers<br/>Embedded Data"]
        CONTAINER["Container Files<br/>Multiple Resources"]
    end
    
    subgraph "Resource Manager"
        LOAD["resourcemanager::Load()"]
        CACHE["Resource Cache<br/>unordered_map<string, weak_ptr>"]
        OUTDATED["CheckResourcesOutdated()<br/>ReloadOutdatedResources()"]
    end
    
    subgraph "Type Handlers"
        IMAGE_HANDLER["Image Loader<br/>DDS/STB/HDR"]
        MODEL_HANDLER["Model Importers<br/>GLTF/OBJ"]
        SOUND_HANDLER["Sound Loader<br/>WAV/OGG"]
        SCRIPT_HANDLER["Script Loader<br/>LUA"]
        VIDEO_HANDLER["Video Loader<br/>MP4/H264"]
        FONT_HANDLER["Font Loader<br/>TTF"]
    end
    
    subgraph "Resource Processing"
        DECODE["Decode/Parse"]
        CONVERT["Format Conversion<br/>Block Compression"]
        MIPGEN["Mip Generation"]
        STREAMING["Streaming Setup<br/>LOD Management"]
    end
    
    subgraph "GPU Upload"
        CREATE_TEX["CreateTexture()"]
        CREATE_SUBRES["CreateSubresource()<br/>SRGB Views"]
        DEFERRED["Deferred Operations<br/>Mip Gen, Compression"]
    end
    
    subgraph "Scene Population"
        ENTITIES["Entity Creation"]
        COMPONENTS["Component Attachment<br/>Material, Mesh, etc."]
        HIERARCHY["Hierarchy Building"]
    end
    
    FILES --> LOAD
    MEMORY --> LOAD
    CONTAINER --> LOAD
    
    LOAD --> CACHE
    CACHE --> OUTDATED
    
    LOAD --> IMAGE_HANDLER
    LOAD --> MODEL_HANDLER
    LOAD --> SOUND_HANDLER
    LOAD --> SCRIPT_HANDLER
    LOAD --> VIDEO_HANDLER
    LOAD --> FONT_HANDLER
    
    IMAGE_HANDLER --> DECODE
    DECODE --> CONVERT
    CONVERT --> MIPGEN
    MIPGEN --> STREAMING
    
    STREAMING --> CREATE_TEX
    CREATE_TEX --> CREATE_SUBRES
    CREATE_SUBRES --> DEFERRED
    
    MODEL_HANDLER --> ENTITIES
    ENTITIES --> COMPONENTS
    COMPONENTS --> HIERARCHY
    
    MODEL_HANDLER --> IMAGE_HANDLER
```

**Sources:** [WickedEngine/wiResourceManager.cpp:1-1200](), [WickedEngine/wiResourceManager.h:1-132]()

## Resource Class

The `Resource` class is the public interface for all loaded assets. It holds an opaque `internal_state` pointer to a `ResourceInternal` structure that contains the actual asset data. Resources are reference-counted via `shared_ptr` and automatically cleaned up when no longer used.

| Method | Purpose |
|--------|---------|
| `IsValid()` | Check if resource was successfully loaded |
| `GetFileData()` | Access raw file bytes (if retained) |
| `GetTexture()` | Access GPU texture resource |
| `GetSound()` | Access audio data |
| `GetScript()` | Access script text |
| `GetVideo()` | Access video stream |
| `GetFontStyle()` | Access font handle |
| `GetTextureSRGBSubresource()` | Access SRGB view of texture |
| `SetOutdated()` | Mark for reload on next Load() |
| `StreamingRequestResolution()` | Request higher LOD for streaming |

**Sources:** [WickedEngine/wiResourceManager.h:16-47](), [WickedEngine/wiResourceManager.cpp:68-196]()

## Resource Manager

The `resourcemanager` namespace provides the central loading and management system. All resources are loaded through the `Load()` function, which handles caching, format detection, and processing.

### Loading Flags

```mermaid
graph LR
    FLAGS["resourcemanager::Flags"]
    
    FLAGS --> COLORGRADING["IMPORT_COLORGRADINGLUT<br/>Convert 256x16 to 16x16x16 LUT"]
    FLAGS --> RETAIN["IMPORT_RETAIN_FILEDATA<br/>Keep file bytes in memory"]
    FLAGS --> NORMALMAP["IMPORT_NORMALMAP<br/>Optimize for normal data"]
    FLAGS --> BC["IMPORT_BLOCK_COMPRESSED<br/>Compress to BC format"]
    FLAGS --> DELAY["IMPORT_DELAY<br/>Defer processing"]
    FLAGS --> STREAM["STREAMING<br/>Enable LOD streaming"]
```

**Sources:** [WickedEngine/wiResourceManager.h:69-79](), [WickedEngine/wiResourceManager.cpp:298-898]()

## Resource Type Detection and Dispatch

The resource manager determines the appropriate handler based on file extension. This table maps extensions to internal data types:

| Extension | DataType | Handler | Description |
|-----------|----------|---------|-------------|
| JPG, JPEG, PNG, BMP, TGA | IMAGE | Image Loader | Common image formats via stb_image |
| DDS | IMAGE | DDS Parser | DirectDraw Surface with block compression |
| HDR | IMAGE | HDR Loader | High dynamic range via stb_image |
| WAV, OGG | SOUND | Audio System | Waveform audio |
| LUA | SCRIPT | Script Loader | Lua script text |
| MP4, H264 | VIDEO | Video Decoder | Video streams |
| TTF | FONTSTYLE | Font System | TrueType fonts |

**Sources:** [WickedEngine/wiResourceManager.cpp:213-236]()

## Resource Loading Pipeline

The loading process follows this sequence:

```mermaid
flowchart TD
    START["resourcemanager::Load(name, flags)"]
    LOCK["Acquire resource lock"]
    CHECK_CACHE["Check cache:<br/>resources[name]"]
    TIMESTAMP["Check file timestamp"]
    CACHED{"Resource valid<br/>and up-to-date?"}
    
    READ_FILE["Read file data<br/>wi::helper::FileRead()"]
    DETECT["Detect type by extension"]
    DISPATCH["LoadResourceDirectly()"]
    
    IMAGE_PATH["Image Loading"]
    DDS_PARSE["DDS Header Parsing<br/>dds::read_header()"]
    STB_DECODE["stb_image decode<br/>stbi_load_from_memory()"]
    HDR_DECODE["HDR decode<br/>stbi_loadf_from_memory()"]
    
    SOUND_PATH["wi::audio::CreateSound()"]
    SCRIPT_PATH["Store script text"]
    VIDEO_PATH["wi::video::CreateVideo()"]
    FONT_PATH["wi::font::AddFontStyle()"]
    
    PROCESS["Format conversion<br/>Mip generation<br/>Compression"]
    GPU_UPLOAD["CreateTexture()<br/>Upload to GPU"]
    STORE_CACHE["Store in cache<br/>Update timestamp"]
    RETURN["Return Resource"]
    
    START --> LOCK
    LOCK --> CHECK_CACHE
    CHECK_CACHE --> TIMESTAMP
    TIMESTAMP --> CACHED
    
    CACHED -->|Yes| RETURN
    CACHED -->|No| READ_FILE
    
    READ_FILE --> DETECT
    DETECT --> DISPATCH
    
    DISPATCH --> IMAGE_PATH
    DISPATCH --> SOUND_PATH
    DISPATCH --> SCRIPT_PATH
    DISPATCH --> VIDEO_PATH
    DISPATCH --> FONT_PATH
    
    IMAGE_PATH --> DDS_PARSE
    IMAGE_PATH --> STB_DECODE
    IMAGE_PATH --> HDR_DECODE
    
    DDS_PARSE --> PROCESS
    STB_DECODE --> PROCESS
    HDR_DECODE --> PROCESS
    
    PROCESS --> GPU_UPLOAD
    GPU_UPLOAD --> STORE_CACHE
    
    SOUND_PATH --> STORE_CACHE
    SCRIPT_PATH --> STORE_CACHE
    VIDEO_PATH --> STORE_CACHE
    FONT_PATH --> STORE_CACHE
    
    STORE_CACHE --> RETURN
```

**Sources:** [WickedEngine/wiResourceManager.cpp:900-1006]()

## Texture Processing

Texture loading involves multiple stages of processing depending on the source format and import flags.

### DDS Texture Loading

DDS files are parsed to extract format, dimensions, mip levels, and array size. The engine supports a wide range of DXGI formats including block-compressed formats (BC1-BC7).

```mermaid
flowchart LR
    DDS["DDS File Data"]
    HEADER["dds::read_header()"]
    VALIDATE["Validate header"]
    
    DESC["Build TextureDesc<br/>width, height, depth<br/>mip_levels, array_size<br/>format, flags"]
    
    FORMATS["Format mapping:<br/>DXGI_FORMAT → Format enum"]
    SWIZZLE["Component swizzle<br/>BC4 → R,R,R,1<br/>BC5 → R,G,1,1"]
    
    SUBRES["Build SubresourceData[]<br/>mip_offset(), row_pitch()<br/>slice_pitch()"]
    
    STREAM_CHECK{"Streaming<br/>enabled?"}
    REDUCE_MIPS["Reduce mip count<br/>to streaming_texture_min_size"]
    FULL_MIPS["Use all mip levels"]
    
    CREATE["device->CreateTexture()"]
    SRGB["Create SRGB subresource<br/>if format supports SRGB"]
    
    DDS --> HEADER
    HEADER --> VALIDATE
    VALIDATE --> DESC
    DESC --> FORMATS
    FORMATS --> SWIZZLE
    SWIZZLE --> SUBRES
    
    SUBRES --> STREAM_CHECK
    STREAM_CHECK -->|Yes| REDUCE_MIPS
    STREAM_CHECK -->|No| FULL_MIPS
    
    REDUCE_MIPS --> CREATE
    FULL_MIPS --> CREATE
    CREATE --> SRGB
```

**Sources:** [WickedEngine/wiResourceManager.cpp:326-528]()

### Standard Image Loading (PNG, JPG, etc.)

Non-DDS images are decoded via stb_image and optionally block-compressed for GPU efficiency.

```mermaid
flowchart TD
    IMAGE["Image File"]
    BIT_CHECK["stbi_is_16_bit_from_memory()"]
    
    DECODE_16["stbi_load_16_from_memory()<br/>16-bit per channel"]
    DECODE_8["stbi_load_from_memory()<br/>8-bit per channel"]
    
    EXPAND_RGB["Expand RGB to RGBA<br/>Graphics APIs require 4 channels"]
    
    FORMAT_8["R8/RG8/RGBA8_UNORM"]
    FORMAT_16["R16/RG16/RGBA16_UNORM"]
    
    BC_FORMAT["BC format selection:<br/>1ch → BC4_UNORM<br/>2ch → BC5_UNORM<br/>3ch → BC1_UNORM<br/>4ch → BC3_UNORM"]
    
    CREATE_TEMP["CreateTexture()<br/>with mip chain"]
    MIPGEN["AddDeferredMIPGen()<br/>Compute shader mip generation"]
    
    BC_CHECK{"Block compression<br/>requested?"}
    COMPRESS["AddDeferredBlockCompression()<br/>Compute shader BC encode"]
    CREATE_BC["CreateTexture()<br/>with BC format"]
    
    SRGB_SUB["Create SRGB subresource"]
    
    IMAGE --> BIT_CHECK
    BIT_CHECK -->|16-bit| DECODE_16
    BIT_CHECK -->|8-bit| DECODE_8
    
    DECODE_16 --> EXPAND_RGB
    DECODE_8 --> EXPAND_RGB
    
    EXPAND_RGB --> FORMAT_16
    EXPAND_RGB --> FORMAT_8
    
    FORMAT_16 --> CREATE_TEMP
    FORMAT_8 --> CREATE_TEMP
    
    CREATE_TEMP --> MIPGEN
    MIPGEN --> BC_CHECK
    
    BC_CHECK -->|Yes| BC_FORMAT
    BC_CHECK -->|No| SRGB_SUB
    
    BC_FORMAT --> COMPRESS
    COMPRESS --> CREATE_BC
    CREATE_BC --> SRGB_SUB
```

**Sources:** [WickedEngine/wiResourceManager.cpp:620-850]()

### HDR Image Loading

HDR images are loaded as floating-point data and optionally packed to half-precision formats to save memory.

| Channels | Full Precision | Packed Format |
|----------|----------------|---------------|
| 1 | R32_FLOAT | R16_FLOAT |
| 2 | R32G32_FLOAT | R16G16_FLOAT |
| 3 | R32G32B32_FLOAT | R9G9B9E5_SHAREDEXP |
| 4 | R32G32B32A32_FLOAT | R16G16B16A16_FLOAT |

**Sources:** [WickedEngine/wiResourceManager.cpp:530-618]()

## Texture Streaming System

The streaming system progressively loads higher-quality mip levels for textures based on runtime demand. This reduces initial load times and memory usage for large textures.

### Streaming Architecture

```mermaid
graph TB
    subgraph "Resource Internal State"
        STREAMING_TEX["StreamingTexture struct"]
        MIP_COUNT["mip_count<br/>Total mips in file"]
        MIN_LOD["min_lod_clamp_absolute<br/>Current lowest loaded mip"]
        STREAMING_DATA["streaming_data[16]<br/>Mip offset, pitch per level"]
        RESOLUTION_REQ["streaming_resolution<br/>atomic uint32"]
    end
    
    subgraph "Runtime Requests"
        RENDERER["Renderer/Materials<br/>StreamingRequestResolution()"]
        AGGREGATION["OR-combine requests<br/>atomic fetch_or"]
    end
    
    subgraph "Streaming Update"
        UPDATE["UpdateStreamingResources(dt)"]
        BUDGET["Memory budget check<br/>streaming_threshold"]
        FADE["Smooth LOD transition<br/>min_lod_clamp -= dt * fade_speed"]
        CLAMP_UPDATE["Update texture min LOD clamp<br/>device->CreateSubresource()"]
    end
    
    subgraph "Background Jobs"
        STREAM_JOBS["streaming_texture_jobs"]
        FILE_READ["Read mip data from file<br/>container_filename + offset"]
        DECODE["Decode DDS mip levels"]
        CREATE_NEW["CreateTexture() with more mips"]
        REPLACE_QUEUE["streaming_texture_replacements"]
    end
    
    subgraph "Main Thread Finalize"
        REPLACE["Replace resource texture<br/>Atomic swap on main thread"]
    end
    
    RENDERER --> AGGREGATION
    AGGREGATION --> RESOLUTION_REQ
    
    RESOLUTION_REQ --> UPDATE
    UPDATE --> BUDGET
    BUDGET --> FADE
    FADE --> CLAMP_UPDATE
    
    UPDATE --> STREAM_JOBS
    STREAM_JOBS --> FILE_READ
    FILE_READ --> DECODE
    DECODE --> CREATE_NEW
    CREATE_NEW --> REPLACE_QUEUE
    
    REPLACE_QUEUE --> REPLACE
    REPLACE --> STREAMING_TEX
```

**Sources:** [WickedEngine/wiResourceManager.cpp:20-66](), [WickedEngine/wiResourceManager.cpp:1029-1200]()

### Streaming Initialization

During DDS loading, if `Flags::STREAMING` is set, the loader:
1. Stores the full mip count in `StreamingTexture::mip_count`
2. Records file offsets and pitches for each mip level
3. Reduces initial GPU upload to only the smallest mips (up to `streaming_texture_min_size` = 64KB)
4. Sets `min_lod_clamp_absolute` to the starting mip offset

**Sources:** [WickedEngine/wiResourceManager.cpp:32-33](), [WickedEngine/wiResourceManager.cpp:486-510]()

### Streaming Updates

The `UpdateStreamingResources()` function is called once per frame on the main thread:

1. **Finalize Replacements**: Apply any texture replacements that were prepared by background jobs
2. **Update LOD Clamps**: Smoothly transition `min_lod_clamp` values based on requests and memory budget
3. **Launch Jobs**: Queue background jobs to load higher-resolution mips when needed
4. **Memory Management**: Unload high-resolution mips if memory pressure exceeds threshold

**Sources:** [WickedEngine/wiResourceManager.cpp:1054-1200]()

## Model Importing

The engine supports importing 3D models from GLTF/GLB and OBJ formats. Model importers create entities and components in the scene, converting external model data into the engine's ECS representation.

### GLTF Import Pipeline

```mermaid
flowchart TD
    START["ImportModel_GLTF(fileName, scene)"]
    
    SETUP["Setup tinygltf callbacks<br/>ReadWholeFile, FileExists<br/>GetFileSizeInBytes"]
    LOADER["TinyGLTF::LoadASCIIFromString()<br/>or LoadBinaryFromMemory()"]
    
    VALIDATE["Check required extensions<br/>SUPPORTED_EXTENSIONS set"]
    
    ROOT["Create root entity<br/>scene.transforms.Create()"]
    
    MATERIALS["For each gltfModel.materials:<br/>Create MaterialComponent"]
    MAT_PBR["Parse PBR properties<br/>baseColor, metallic, roughness"]
    MAT_TEX["Parse texture references<br/>baseColorTexture, normalTexture, etc."]
    MAT_EXT["Parse extensions:<br/>KHR_materials_*<br/>VRMC_materials_mtoon"]
    
    MESHES["For each gltfModel.meshes:<br/>Create MeshComponent"]
    MESH_GEOM["Parse geometry data<br/>positions, normals, uvs, indices"]
    MESH_SKIN["Parse skinning data<br/>weights, bone indices"]
    MESH_MORPH["Parse morph targets<br/>blend shapes"]
    
    NODES["For each gltfModel.nodes:<br/>LoadNode() recursively"]
    NODE_TRANS["Parse transform<br/>translation, rotation, scale"]
    NODE_MESH["Attach mesh instance<br/>Create ObjectComponent"]
    NODE_SKIN["Attach armature<br/>Create ArmatureComponent"]
    NODE_LIGHT["Attach light<br/>KHR_lights_punctual"]
    NODE_CAMERA["Attach camera"]
    
    HIERARCHY["Build parent-child hierarchy<br/>Component_Attach()"]
    
    FLIP["FlipZAxis()<br/>Convert right-handed to left-handed"]
    FLIP_MESH["Flip mesh z-coordinates<br/>Flip normals, tangents"]
    FLIP_TRANS["Flip transform data<br/>Quaternion adjustment"]
    FLIP_ANIM["Flip animation data<br/>Translation, rotation"]
    
    IMAGES["Load textures via resourcemanager<br/>LoadImageData callback"]
    
    EXTENSIONS["Import extensions:<br/>VRM, VRMC_springBone, etc."]
    
    START --> SETUP
    SETUP --> LOADER
    LOADER --> VALIDATE
    VALIDATE --> ROOT
    
    ROOT --> MATERIALS
    MATERIALS --> MAT_PBR
    MAT_PBR --> MAT_TEX
    MAT_TEX --> MAT_EXT
    
    MAT_EXT --> MESHES
    MESHES --> MESH_GEOM
    MESH_GEOM --> MESH_SKIN
    MESH_SKIN --> MESH_MORPH
    
    MESH_MORPH --> NODES
    NODES --> NODE_TRANS
    NODE_TRANS --> NODE_MESH
    NODE_TRANS --> NODE_SKIN
    NODE_TRANS --> NODE_LIGHT
    NODE_TRANS --> NODE_CAMERA
    
    NODE_CAMERA --> HIERARCHY
    HIERARCHY --> FLIP
    
    FLIP --> FLIP_MESH
    FLIP --> FLIP_TRANS
    FLIP --> FLIP_ANIM
    
    MATERIALS --> IMAGES
    
    FLIP_ANIM --> EXTENSIONS
```

**Sources:** [Editor/ModelImporter_GLTF.cpp:514-1220]()

### GLTF Extension Support

The GLTF importer supports numerous Khronos and vendor extensions:

| Extension | Purpose |
|-----------|---------|
| `KHR_materials_pbrSpecularGlossiness` | Specular-glossiness workflow |
| `KHR_materials_unlit` | Unlit materials |
| `KHR_materials_transmission` | Glass/transparent materials |
| `KHR_materials_clearcoat` | Clear coat layer |
| `KHR_materials_sheen` | Cloth sheen |
| `KHR_materials_specular` | Specular color control |
| `KHR_materials_ior` | Index of refraction |
| `KHR_materials_anisotropy` | Anisotropic reflections |
| `KHR_materials_emissive_strength` | HDR emission |
| `KHR_lights_punctual` | Lights (point, spot, directional) |
| `VRM` | VR avatars |
| `VRMC_materials_mtoon` | Toon shading |
| `VRMC_springBone` | Physics simulation |

**Sources:** [Editor/ModelImporter_GLTF.cpp:494-512](), [Editor/ModelImporter_GLTF.cpp:705-1021]()

### GLTF Node Loading

The `LoadNode()` function recursively processes the GLTF scene graph:

1. **Check Entity Map**: Skip if node already processed
2. **Determine Node Type**: Mesh instance, armature, camera, or light
3. **Create Entity**: Create appropriate entity with components
4. **Parse Transform**: Extract translation, rotation, scale, or matrix
5. **Parse Metadata**: Import extras as MetadataComponent
6. **Attach to Parent**: Build hierarchy via `Component_Attach()`
7. **Process Children**: Recursively load child nodes

**Sources:** [Editor/ModelImporter_GLTF.cpp:196-331]()

### Coordinate System Conversion

GLTF uses a right-handed Y-up coordinate system, while WickedEngine uses a left-handed Y-up system. The `FlipZAxis()` function converts between them:

- Negate Z component of positions, normals, tangents
- Negate Z translation and flip X/Y rotation components
- Flip animation keyframe data for translations and rotations
- Flip mesh winding order via `FlipCulling()`
- Store original transforms for potential restoration

**Sources:** [Editor/ModelImporter_GLTF.cpp:333-492]()

### OBJ Import Pipeline

OBJ importing is simpler than GLTF, as OBJ files contain only static geometry and materials without hierarchy or animation.

```mermaid
flowchart TD
    START["ImportModel_OBJ(fileName, scene)"]
    
    READER["Custom MaterialFileReader"]
    LOAD["tinyobj::LoadObj()<br/>Parse OBJ data"]
    
    ROOT["Create root entity"]
    
    MATERIALS["For each obj_materials:<br/>Create MaterialComponent"]
    MAT_PROPS["Parse material properties<br/>diffuse, specular, emission<br/>metallic, roughness, ior"]
    MAT_TEX["Parse texture paths<br/>diffuse_texname, normal_texname<br/>specular_texname, bump_texname"]
    MAT_PATHS["Prepend directory to paths"]
    
    SHAPES["For each shape:<br/>Create Object + Mesh"]
    SHAPE_VERTS["Parse vertices<br/>positions, normals, texcoords"]
    SHAPE_HASH["Deduplicate vertices<br/>Hash by indices + material"]
    SHAPE_SUBSETS["Create MeshSubsets<br/>by material_ids"]
    SHAPE_TRANSFORM["Apply coordinate transform<br/>flip Z if transform_to_LH"]
    
    RENDER_DATA["mesh.CreateRenderData()"]
    
    START --> READER
    READER --> LOAD
    LOAD --> ROOT
    
    ROOT --> MATERIALS
    MATERIALS --> MAT_PROPS
    MAT_PROPS --> MAT_TEX
    MAT_TEX --> MAT_PATHS
    
    MAT_PATHS --> SHAPES
    SHAPES --> SHAPE_VERTS
    SHAPE_VERTS --> SHAPE_HASH
    SHAPE_HASH --> SHAPE_SUBSETS
    SHAPE_SUBSETS --> SHAPE_TRANSFORM
    SHAPE_TRANSFORM --> RENDER_DATA
```

**Sources:** [Editor/ModelImporter_OBJ.cpp:78-265]()

## Resource Caching and Hot-Reloading

The resource manager maintains a cache using weak pointers, allowing automatic cleanup while still enabling reuse of recently loaded resources.

### Cache Management

```mermaid
graph TB
    subgraph "Cache Structure"
        CACHE_MAP["std::unordered_map<<br/>std::string,<br/>std::weak_ptr<ResourceInternal>>"]
        LOCKER["std::mutex locker<br/>Thread-safe access"]
    end
    
    subgraph "Resource Lifecycle"
        LOAD_REQ["Load Request"]
        CHECK["Check cache[name]"]
        WEAK_LOCK["weak_ptr.lock()"]
        
        VALID{"Resource<br/>valid?"}
        TIMESTAMP{"Timestamp<br/>current?"}
        
        RETURN_CACHED["Return cached resource"]
        LOAD_NEW["Load from file/memory"]
        UPDATE_CACHE["Update cache entry<br/>Update timestamp"]
        
        NO_REFS["No external references"]
        CLEANUP["weak_ptr expires<br/>ResourceInternal deleted"]
    end
    
    LOAD_REQ --> LOCKER
    LOCKER --> CHECK
    CHECK --> WEAK_LOCK
    WEAK_LOCK --> VALID
    
    VALID -->|Yes| TIMESTAMP
    VALID -->|No| LOAD_NEW
    
    TIMESTAMP -->|Current| RETURN_CACHED
    TIMESTAMP -->|Outdated| LOAD_NEW
    
    LOAD_NEW --> UPDATE_CACHE
    UPDATE_CACHE --> LOCKER
    
    RETURN_CACHED --> NO_REFS
    NO_REFS --> CLEANUP
```

**Sources:** [WickedEngine/wiResourceManager.cpp:200-201](), [WickedEngine/wiResourceManager.cpp:909-966]()

### Hot-Reloading System

Hot-reloading allows resources to be updated without restarting the application:

1. **Timestamp Tracking**: Each `ResourceInternal` stores the file modification timestamp
2. **Outdated Check**: `CheckResourcesOutdated()` compares cached timestamps with current file timestamps
3. **Reload Trigger**: `ReloadOutdatedResources()` marks outdated resources for reload
4. **Lazy Reload**: Resources are reloaded on next `Load()` call when timestamp mismatch detected

**Sources:** [WickedEngine/wiResourceManager.cpp:54-55](), [WickedEngine/wiResourceManager.cpp:913-923]()

### File Data Retention

The `IMPORT_RETAIN_FILEDATA` flag controls whether the raw file bytes are kept in memory after processing:

| Mode | Memory Usage | Serialization | Use Case |
|------|--------------|---------------|----------|
| Default (discard) | Lower | Cannot embed | Runtime-only resources |
| `IMPORT_RETAIN_FILEDATA` | Higher | Can embed | Resources needing serialization |

When file data is retained, the `Resource::GetFileData()` accessor provides access to the original bytes.

**Sources:** [WickedEngine/wiResourceManager.cpp:890-895](), [WickedEngine/wiResourceManager.cpp:942-948]()

## Resource Serialization

Resources can be embedded into scene files for self-contained distribution.

### Serialization Modes

The `resourcemanager::Mode` enum controls global serialization behavior:

```mermaid
graph LR
    MODE["SetMode()"]
    
    MODE --> NO_EMBED["NO_EMBEDDING<br/>Default: Don't embed resources"]
    MODE --> EMBED["EMBED_FILE_DATA<br/>Embed resources in archive"]
    
    NO_EMBED --> SMALLER["Smaller archives<br/>External file references"]
    EMBED --> PORTABLE["Portable archives<br/>Self-contained"]
```

**Sources:** [WickedEngine/wiResourceManager.h:51-60](), [WickedEngine/wiResourceManager.cpp:204-211]()

### Serialization Process

Resource serialization is handled by `ResourceSerializer`:

1. **Collection Phase**: Gather set of resource names used by scene
2. **Write Phase**: For each resource, write name, flags, and file data
3. **Read Phase**: Load resources from archive, reconstruct cache
4. **Registration**: Track loaded resources for proper lifetime management

**Sources:** [WickedEngine/wiResourceManager.h:117-123]()

### Container Files

Resources can be loaded from within larger container files by specifying:
- `container_filename`: The actual file containing the data
- `container_fileoffset`: Byte offset within the container
- `container_filesize`: Size of the resource data

This enables embedding multiple resources in a single archive file.

**Sources:** [WickedEngine/wiResourceManager.cpp:51-54](), [WickedEngine/wiResourceManager.cpp:929-940]()

## Image Loading Implementation Details

### Image Data Callback (GLTF)

The GLTF importer uses a custom image loading callback that integrates with the resource manager:

```cpp
bool LoadImageData(Image *image, const int image_idx, ...) {
    // Generate resource name from hash if URI empty
    if (image->uri.empty()) {
        image->uri = "gltfimport_" + hash + ".png";
    }
    
    // Load via resource manager with special flags
    auto resource = wi::resourcemanager::Load(
        image->uri,
        IMPORT_RETAIN_FILEDATA | IMPORT_DELAY,
        bytes, size
    );
    
    // Store in ResourceSerializer for lifetime management
    seri->resources.push_back(resource);
}
```

The `IMPORT_DELAY` flag defers actual GPU upload, allowing the importer to gather all resources before processing. This enables proper flag determination (normal maps, compression, etc.) based on material usage.

**Sources:** [Editor/ModelImporter_GLTF.cpp:99-127]()

### Special Image Processing

#### Color Grading LUT

When `IMPORT_COLORGRADINGLUT` is set, a 256×16 2D texture is converted to a 16×16×16 3D LUT:

1. Validate dimensions (must be exactly 256×16 RGBA)
2. Remap pixels from horizontal strip to 3D volume
3. Create 3D texture suitable for color grading lookup

**Sources:** [WickedEngine/wiResourceManager.cpp:734-771]()

#### Deferred Operations

Some operations are deferred to compute shaders for efficiency:

- **Mip Generation**: `wi::renderer::AddDeferredMIPGen()` schedules compute shader mip generation
- **Block Compression**: `wi::renderer::AddDeferredBlockCompression()` schedules BC format encoding

These operations run asynchronously on the GPU without blocking the main thread.

**Sources:** [WickedEngine/wiResourceManager.cpp:806-846]()

## Memory and Performance Considerations

### Streaming Memory Budget

The streaming system respects a memory budget threshold:

- **Below Threshold**: Normal streaming operation, load higher LODs on demand
- **Above Threshold**: Aggressive unloading, reduced quality to stay within budget
- **Configurable**: `SetStreamingMemoryThreshold()` sets threshold as fraction (default 0.8)

**Sources:** [WickedEngine/wiResourceManager.cpp:1039-1046]()

### Texture Memory Alignment

Streaming textures must meet minimum size requirements for GPU memory alignment:

- `streaming_texture_min_size` = 64 KB (typical GPU memory alignment)
- Initial upload loads mips until total size exceeds this threshold
- Prevents excessive fragmentation and driver overhead

**Sources:** [WickedEngine/wiResourceManager.cpp:32-33]()

### Resource Cleanup

Resources are automatically cleaned up when all references are dropped:

1. Application releases `Resource` handle
2. `shared_ptr` reference count reaches zero
3. `ResourceInternal` destructor called, freeing GPU resources
4. Weak pointer in cache becomes expired
5. Cache entry automatically removed on next cleanup pass

This design enables automatic memory management without manual cleanup code.

**Sources:** [WickedEngine/wiResourceManager.cpp:200-201]()

---

