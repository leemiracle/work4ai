<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Textures and Materials · fetched 2026-11-16 -->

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

