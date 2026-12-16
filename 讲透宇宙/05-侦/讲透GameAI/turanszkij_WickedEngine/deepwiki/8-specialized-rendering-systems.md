<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 8 Specialized Rendering Systems · fetched 2026-11-12 -->

# Specialized Rendering Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- WickedEngine/wiEmittedParticle.cpp
- WickedEngine/wiEmittedParticle.h
- WickedEngine/wiFont.cpp
- WickedEngine/wiFont.h
- WickedEngine/wiHairParticle.cpp
- WickedEngine/wiHairParticle.h
- WickedEngine/wiImage.cpp
- WickedEngine/wiImage.h

</details>



This page provides an overview of WickedEngine's specialized rendering systems that handle specific visual elements beyond standard mesh rendering. These systems—terrain generation, particle simulation, and 2D rendering—operate independently but integrate seamlessly with the core rendering pipeline described in [Rendering System](#3).

For detailed documentation on each subsystem, see:
- [Terrain System](#7.1) - Procedural terrain generation with virtual texturing
- [Particle Systems](#7.2) - GPU-driven emitted particles and hair simulation
- [2D Rendering](#7.3) - Font rendering with SDF support and sprite/image drawing

**Scope**: This page covers the architecture and integration patterns common to all specialized rendering systems. Implementation details for each system are documented in their respective child pages.

---

## System Architecture

The specialized rendering systems share common architectural patterns while maintaining independence from each other. Each system provides its own component types, GPU resources, shaders, and rendering logic.

### Specialized Rendering Systems Overview

```mermaid
graph TB
    subgraph "Core Engine"
        SCENE["wi::scene::Scene<br/>ECS Component Storage"]
        RENDERER["wi::renderer<br/>Core Rendering System"]
        GRAPHICS["wi::graphics::GraphicsDevice<br/>GPU Abstraction"]
    end
    
    subgraph "Terrain System"
        TERRAIN["wi::terrain::Terrain<br/>Procedural Generation"]
        TERRAIN_COMP["TerrainComponent<br/>(Scene Component)"]
        TERRAIN_VT["VirtualTexture<br/>Streaming Texture Atlas"]
        TERRAIN_GEN["Generator Thread<br/>Background Chunk Creation"]
    end
    
    subgraph "Particle Systems"
        EMITTED["EmittedParticleSystem<br/>GPU-Driven Billboards"]
        HAIR["HairParticleSystem<br/>Strand Simulation"]
        EMITTED_COMP["EmitterComponent<br/>(Scene Component)"]
        HAIR_COMP["HairParticleComponent<br/>(Scene Component)"]
        SPH["SPH Fluid Simulation<br/>Pressure Forces"]
    end
    
    subgraph "2D Rendering"
        FONT["wi::font<br/>Text Rendering"]
        IMAGE["wi::image<br/>Sprite/UI Rendering"]
        GLYPH["Glyph Atlas<br/>Dynamic Font Cache"]
        CANVAS["wi::Canvas<br/>DPI-Aware Coordinate System"]
    end
    
    SCENE --> TERRAIN_COMP
    SCENE --> EMITTED_COMP
    SCENE --> HAIR_COMP
    
    TERRAIN_COMP --> TERRAIN
    EMITTED_COMP --> EMITTED
    HAIR_COMP --> HAIR
    
    TERRAIN --> TERRAIN_VT
    TERRAIN --> TERRAIN_GEN
    EMITTED --> SPH
    
    RENDERER --> TERRAIN
    RENDERER --> EMITTED
    RENDERER --> HAIR
    RENDERER --> FONT
    RENDERER --> IMAGE
    
    TERRAIN --> GRAPHICS
    EMITTED --> GRAPHICS
    HAIR --> GRAPHICS
    FONT --> GRAPHICS
    IMAGE --> GRAPHICS
    
    FONT --> GLYPH
    FONT --> CANVAS
    IMAGE --> CANVAS
    
    style SCENE fill:#ff9999
    style RENDERER fill:#ff9999
    style TERRAIN fill:#99ff99
    style EMITTED fill:#99ff99
    style HAIR fill:#99ff99
    style FONT fill:#ffff99
    style IMAGE fill:#ffff99
```

**Key Integration Patterns:**
- **Component-Based**: All scene-integrated systems (terrain, particles) use ECS components stored in `Scene`
- **Dedicated Buffers**: Each system manages its own GPU buffers and resources
- **Specialized Shaders**: Custom shader pipelines optimized for each rendering type
- **Independent Update**: Systems update independently during the frame update cycle

Sources: [WickedEngine/wiTerrain.h:267-289](), [WickedEngine/wiEmittedParticle.h:19-178](), [WickedEngine/wiHairParticle.h:19-138](), [WickedEngine/wiFont.h:10-11](), [WickedEngine/wiImage.h:9]()

---

## Integration with Core Rendering Pipeline

### Rendering Pass Integration

```mermaid
graph LR
    subgraph "Scene Update"
        UPDATE["Scene::Update<br/>Transform + Animation"]
    end
    
    subgraph "Specialized Updates"
        TERRAIN_UPDATE["Terrain::Generation_Update<br/>Background Thread"]
        EMITTED_UPDATE["EmittedParticleSystem::UpdateGPU<br/>Compute Shaders"]
        HAIR_UPDATE["HairParticleSystem::UpdateGPU<br/>Simulation Compute"]
    end
    
    subgraph "Main Rendering Passes"
        PREPASS["Depth Prepass"]
        SHADOW["Shadow Maps"]
        MAIN["Opaque Pass"]
        TRANSPARENT["Transparent Pass"]
    end
    
    subgraph "Specialized Rendering"
        TERRAIN_DRAW["Terrain Chunks<br/>Virtual Textures"]
        EMITTED_DRAW["EmittedParticleSystem::Draw<br/>Indirect Draw"]
        HAIR_DRAW["HairParticleSystem::Draw<br/>Strand Billboards"]
        FONT_DRAW["wi::font::Draw<br/>Glyph Quads"]
        IMAGE_DRAW["wi::image::Draw<br/>Sprite Quads"]
    end
    
    UPDATE --> TERRAIN_UPDATE
    UPDATE --> EMITTED_UPDATE
    UPDATE --> HAIR_UPDATE
    
    TERRAIN_UPDATE --> TERRAIN_DRAW
    EMITTED_UPDATE --> EMITTED_DRAW
    HAIR_UPDATE --> HAIR_DRAW
    
    PREPASS --> TERRAIN_DRAW
    PREPASS --> HAIR_DRAW
    SHADOW --> TERRAIN_DRAW
    SHADOW --> HAIR_DRAW
    MAIN --> TERRAIN_DRAW
    MAIN --> HAIR_DRAW
    TRANSPARENT --> EMITTED_DRAW
    
    TRANSPARENT --> FONT_DRAW
    TRANSPARENT --> IMAGE_DRAW
```

**Rendering Pass Participation:**
- **Terrain**: Renders in prepass, shadow, and main passes like standard geometry
- **Hair Particles**: Participates in depth prepass, shadows, and main rendering
- **Emitted Particles**: Renders only in transparent pass with sorting
- **2D Systems**: Render after 3D passes, typically in screen space

Sources: [WickedEngine/wiEmittedParticle.cpp:840-879](), [WickedEngine/wiHairParticle.cpp:572-613](), [WickedEngine/wiFont.cpp:564-691](), [WickedEngine/wiImage.cpp:48-427]()

---

## Common System Patterns

### GPU Buffer Management

All specialized systems follow similar patterns for GPU resource management:

| System | Primary Buffers | Purpose |
|--------|----------------|---------|
| **EmittedParticleSystem** | `particleBuffer`, `aliveList[2]`, `deadList` | Particle data, double-buffered alive indices, recycling pool |
| **HairParticleSystem** | `generalBuffer`, `simulation_view`, `vb_pos[2]` | Combined buffer with multiple views, double-buffered positions |
| **Terrain** | `VirtualTexture`, chunk meshes | Virtual texture atlas, per-chunk geometry |
| **Font** | Dynamic GPU allocation | Per-frame vertex buffer allocation for text quads |
| **Image** | Dynamic GPU allocation | Per-draw vertex buffer for sprite corners |

**Buffer Creation Pattern** (common across systems):
```
1. Check if buffers need creation/recreation
2. Calculate required sizes based on counts
3. Create buffers with appropriate bind flags
4. Create subresource views for complex buffers
5. Initialize with default data if needed
```

Sources: [WickedEngine/wiEmittedParticle.cpp:58-272](), [WickedEngine/wiHairParticle.cpp:113-311](), [WickedEngine/wiTerrain.cpp:325-384]()

---

### Compute-Based Updates

#### Particle System GPU Update Pipeline

```mermaid
graph TB
    subgraph "CPU Preparation"
        CPU_UPDATE["UpdateCPU<br/>Emit Requests"]
        EMIT_LOC["emit_locations<br/>Burst Positions"]
    end
    
    subgraph "GPU Compute Stages"
        KICKOFF["kickoffUpdateCS<br/>Initialize Indirect Args"]
        EMIT["emitCS<br/>Spawn New Particles"]
        SPH_PARTITION["sphpartitionCS<br/>Grid Partitioning"]
        SPH_DENSITY["sphdensityCS<br/>Density Field"]
        SPH_FORCE["sphforceCS<br/>Pressure Forces"]
        SIMULATE["simulateCS<br/>Integration + Collision"]
    end
    
    subgraph "Post-Process"
        SORT["wi::gpusortlib::Sort<br/>Depth Sorting"]
        FINISH["finishUpdateCS<br/>Finalize Indirect Args"]
    end
    
    subgraph "Rendering"
        DRAW["DrawInstancedIndirect<br/>or DispatchMeshIndirect"]
    end
    
    CPU_UPDATE --> EMIT_LOC
    EMIT_LOC --> KICKOFF
    KICKOFF --> EMIT
    EMIT --> SPH_PARTITION
    SPH_PARTITION --> SPH_DENSITY
    SPH_DENSITY --> SPH_FORCE
    SPH_FORCE --> SIMULATE
    SIMULATE --> SORT
    SORT --> FINISH
    FINISH --> DRAW
```

**Compute Shader Pipeline Features:**
- **Indirect Execution**: All GPU work dispatched indirectly based on particle counts
- **Double Buffering**: Alive lists ping-pong to support read-while-write patterns
- **GPU Recycling**: Dead particle indices managed entirely on GPU
- **Optional SPH**: Smoothed Particle Hydrodynamics for fluid simulation

Sources: [WickedEngine/wiEmittedParticle.cpp:427-837](), [WickedEngine/wiHairParticle.cpp:389-570]()

---

### Virtual Texturing Architecture

The terrain system employs a sophisticated virtual texturing system for efficient large-scale rendering:

#### Virtual Texture Structure

```mermaid
graph TB
    subgraph "Physical Atlas"
        ATLAS["VirtualTextureAtlas<br/>Shared Texture Pool"]
        TILES["Physical Tiles<br/>256x256 blocks"]
        BC_COMPRESSED["Block-Compressed<br/>BC1/BC3/BC5"]
    end
    
    subgraph "Virtual Textures"
        VT1["VirtualTexture<br/>Chunk 1"]
        VT2["VirtualTexture<br/>Chunk 2"]
        VTN["VirtualTexture<br/>Chunk N"]
        RESIDENCY["Residency Maps<br/>LOD per Virtual Texture"]
    end
    
    subgraph "Streaming System"
        FEEDBACK["Feedback Buffer<br/>Requested Tiles"]
        ALLOC["Allocation Buffer<br/>GPU → CPU Readback"]
        UPDATE["terrainVirtualTextureUpdateCS<br/>Generate Tile Content"]
    end
    
    subgraph "Materials"
        MAT_BASE["Material Base"]
        MAT_SLOPE["Material Slope"]
        MAT_LOW["Material Low Altitude"]
        MAT_HIGH["Material High Altitude"]
        BLEND["Blendmap<br/>Per-Vertex Weights"]
    end
    
    ATLAS --> TILES
    TILES --> BC_COMPRESSED
    
    VT1 --> RESIDENCY
    VT2 --> RESIDENCY
    VTN --> RESIDENCY
    
    RESIDENCY --> FEEDBACK
    FEEDBACK --> ALLOC
    ALLOC --> UPDATE
    
    MAT_BASE --> UPDATE
    MAT_SLOPE --> UPDATE
    MAT_LOW --> UPDATE
    MAT_HIGH --> UPDATE
    BLEND --> UPDATE
    
    UPDATE --> TILES
```

**Virtual Texture Features:**
- **Tile-Based Streaming**: 256x256 pixel tiles loaded on-demand based on visibility
- **LOD System**: Multiple mipmap levels with packed mip tail for distant tiles
- **GPU Feedback**: Shaders report which tiles are needed via atomic operations
- **Block Compression**: Real-time BC1/BC3/BC5 compression during tile updates
- **Shared Atlas**: Multiple virtual textures share a common physical atlas

Sources: [WickedEngine/wiTerrain.h:63-169](), [WickedEngine/wiTerrain.cpp:205-384](), [WickedEngine/shaders/terrainVirtualTextureUpdateCS.hlsl:1-189]()

---

## Component-Based Integration

### Scene Component Registration

Systems that integrate with the scene use dedicated component types:

| Component Class | System | Storage Location | Update Trigger |
|-----------------|--------|------------------|----------------|
| `TerrainComponent` | Terrain | `Scene::terrains` | Manual via `Terrain::Generation_Update` |
| `EmitterComponent` | Emitted Particles | `Scene::emitters` | `Scene::RunEmitterUpdateSystem` |
| `HairParticleComponent` | Hair | `Scene::hairs` | `Scene::RunHairUpdateSystem` |

**Component Lifecycle:**
1. **Creation**: Component created and attached to entity via `Scene::Component_Attach`
2. **Update**: System-specific update function called during `Scene::Update`
3. **Rendering**: System queries components during rendering passes
4. **Serialization**: Components saved/loaded via `wi::Archive`

Sources: [WickedEngine/wiTerrain.h:267-289](), [WickedEngine/wiEmittedParticle.h:19-178](), [WickedEngine/wiHairParticle.h:19-138]()

---

### Material System Integration

```mermaid
graph LR
    subgraph "Terrain Materials"
        TERRAIN["Terrain"]
        MAT_ENTITIES["materialEntities[MATERIAL_COUNT]"]
        MAT_COMPS["MaterialComponent per Region"]
    end
    
    subgraph "Particle Materials"
        EMITTER["EmittedParticleSystem"]
        HAIR["HairParticleSystem"]
        PARTICLE_MAT["Associated MaterialComponent"]
    end
    
    subgraph "Material Properties"
        TEXTURES["Texture Maps<br/>Base/Normal/Surface/Emissive"]
        BLEND["Blend Mode"]
        SHADING_RATE["Shading Rate"]
        ALPHA_TEST["Alpha Testing"]
    end
    
    TERRAIN --> MAT_ENTITIES
    MAT_ENTITIES --> MAT_COMPS
    EMITTER --> PARTICLE_MAT
    HAIR --> PARTICLE_MAT
    
    MAT_COMPS --> TEXTURES
    MAT_COMPS --> BLEND
    PARTICLE_MAT --> TEXTURES
    PARTICLE_MAT --> BLEND
    PARTICLE_MAT --> SHADING_RATE
    PARTICLE_MAT --> ALPHA_TEST
```

**Material Usage Patterns:**
- **Terrain**: Uses multiple materials blended by region weights (base, slope, altitude)
- **Emitted Particles**: Single material per emitter, supports sprite sheets via texture UV manipulation
- **Hair Particles**: Material applied to all strands, supports texture atlas via `AtlasRect`

Sources: [WickedEngine/wiTerrain.h:284-285](), [WickedEngine/wiEmittedParticle.cpp:840-879](), [WickedEngine/wiHairParticle.cpp:572-613]()

---

## 2D Rendering Architecture

The 2D rendering systems (font and image) operate independently of the scene system and use a simpler immediate-mode rendering model:

### Font Rendering Pipeline

```mermaid
graph TB
    subgraph "Glyph Cache"
        FONT_STYLES["FontStyle[N]<br/>Loaded TTF Data"]
        STB_TT["stbtt_fontinfo<br/>TrueType Parser"]
        GLYPH_LOOKUP["glyph_lookup<br/>Hash → Glyph"]
        PENDING["pendingGlyphs<br/>Needs Rendering"]
    end
    
    subgraph "Atlas Generation"
        RENDER_GLYPHS["Render Glyphs<br/>stbtt_GetGlyphBitmap/SDF"]
        RECT_PACK["wi::rectpacker<br/>Bin Packing"]
        ATLAS_TEX["Texture Atlas<br/>R8_UNORM"]
    end
    
    subgraph "Text Drawing"
        PARSE["ParseText<br/>Layout + Word Wrap"]
        VERTEX_GEN["Generate FontVertex[N]<br/>Quad per Glyph"]
        GPU_ALLOC["AllocateGPU<br/>Transient Buffer"]
        DRAW["DrawInstanced<br/>Triangle Strip"]
    end
    
    FONT_STYLES --> STB_TT
    STB_TT --> RENDER_GLYPHS
    PENDING --> RENDER_GLYPHS
    RENDER_GLYPHS --> RECT_PACK
    RECT_PACK --> ATLAS_TEX
    ATLAS_TEX --> GLYPH_LOOKUP
    
    GLYPH_LOOKUP --> PARSE
    PARSE --> VERTEX_GEN
    VERTEX_GEN --> GPU_ALLOC
    GPU_ALLOC --> DRAW
```

**Font System Features:**
- **Dynamic Atlas**: Glyphs rendered and packed on-demand into growing texture atlas
- **SDF Support**: Signed Distance Field rendering for crisp text at any scale
- **Multi-Style**: Supports multiple TTF fonts with fallback for missing glyphs
- **DPI-Aware**: Uses `wi::Canvas` for resolution-independent logical coordinates

Sources: [WickedEngine/wiFont.cpp:29-279](), [WickedEngine/wiFont.cpp:564-691](), [WickedEngine/wiFont.h:10-136]()

---

### Image/Sprite Rendering

The image system provides flexible 2D sprite rendering with advanced features:

**Image Drawing Pipeline:**
1. **Parameter Setup**: Configure `wi::image::Params` with position, size, rotation, effects
2. **Vertex Generation**: Create 4-vertex quad or multi-segment rounded corners
3. **GPU Upload**: Allocate transient GPU buffer and copy vertices
4. **Pipeline Binding**: Select PSO based on blend mode, stencil, depth test, strip mode
5. **Draw**: Issue draw call (3 verts for fullscreen, 4 for quad, N for rounded corners)

**Advanced Image Features:**
- **Corner Rounding**: Bezier curve-based rounded corners with configurable radius and segments
- **Gradient Support**: Linear, reflected, and circular gradients
- **Angular Softness**: Spotlight-like alpha falloff with directional control
- **Distortion Mask**: Screen-space UV distortion for effects like heat haze
- **Draw Rect**: UV cropping for sprite sheets and texture atlases

Sources: [WickedEngine/wiImage.cpp:48-427](), [WickedEngine/wiImage.h:46-191]()

---

## Performance Considerations

### Memory Management

| System | Memory Strategy | Typical Size |
|--------|----------------|--------------|
| **Terrain** | Virtual textures, streaming chunks | 10-100 MB per terrain |
| **Emitted Particles** | Fixed-size ring buffers | `MAX_PARTICLES × 64 bytes` |
| **Hair Particles** | Dynamic based on strand count | `GetMemorySizeInBytes()` query |
| **Font** | Growing glyph atlas | Dynamic, up to 4096×4096 |
| **Image** | Transient per-frame allocation | Minimal, freed each frame |

**Optimization Techniques:**
- **GPU Culling**: Particles and hair use GPU-driven culling and indirect draws
- **LOD System**: Terrain uses distance-based LOD for chunk meshes
- **Atlas Reuse**: Virtual texture tiles and font glyphs recycled when unused
- **Batch Drawing**: 2D systems can batch multiple draws with same state

Sources: [WickedEngine/wiEmittedParticle.cpp:303-327](), [WickedEngine/wiHairParticle.cpp:36-49](), [WickedEngine/wiTerrain.cpp:325-384]()

---

### GPU-Driven Rendering

Both particle systems extensively use GPU-driven techniques:

**Indirect Drawing Pattern:**
```
1. Compute shaders update particle counts in counterBuffer
2. finishUpdateCS writes IndirectDrawArgs to indirectBuffers  
3. Rendering uses DrawIndirect/DispatchMeshIndirect
4. No CPU readback required for draw call setup
```

**Benefits:**
- Zero CPU-GPU synchronization for draw calls
- Automatic LOD and culling without CPU involvement
- Efficient utilization of GPU resources

Sources: [WickedEngine/wiEmittedParticle.cpp:783-809](), [WickedEngine/wiEmittedParticle.cpp:840-879]()

---

## Editor Integration

The specialized systems integrate with the editor through dedicated UI windows:

| System | Editor Window | Key Features |
|--------|--------------|--------------|
| Terrain | `TerrainWindow` | Material assignment, modifiers, LOD control, procedural generation |
| Terrain Modifiers | `ModifierWindow`, `PerlinModifierWindow`, `VoronoiModifierWindow`, etc. | Height modifiers, blend modes, noise parameters |
| Terrain Props | `PropsWindow`, `PropWindow` | Prop placement, density, region mapping |
| Emitted Particles | Various editor controls | Particle properties, sprite sheets, SPH settings |
| Hair Particles | Various editor controls | Strand parameters, physics tuning |

**Common Editor Patterns:**
- **Live Preview**: Changes immediately trigger regeneration or updates
- **Hot Reload**: Textures and materials can be modified without restart
- **Serialization**: All parameters saved with scene via `wi::Archive`

Sources: [Editor/TerrainWindow.h:4-158](), [Editor/TerrainWindow.cpp:1-225]()

---

## System Dependencies

### Required Core Systems

```mermaid
graph TB
    SPECIALIZED["Specialized Rendering Systems"]
    
    GRAPHICS["wi::graphics::GraphicsDevice<br/>GPU Abstraction"]
    SCENE["wi::scene::Scene<br/>ECS + Components"]
    RENDERER["wi::renderer<br/>Core Rendering"]
    JOBSYSTEM["wi::jobsystem<br/>Threading"]
    RESOURCE["wi::resourcemanager<br/>Asset Loading"]
    
    SPECIALIZED --> GRAPHICS
    SPECIALIZED --> SCENE
    SPECIALIZED --> RENDERER
    SPECIALIZED --> JOBSYSTEM
    SPECIALIZED --> RESOURCE
```

**Dependencies:**
- **GraphicsDevice**: All systems require GPU abstraction for buffer/texture creation
- **Scene** (optional): Terrain and particles integrate with scene, 2D systems don't
- **Renderer**: Systems use shared renderer utilities (bindless descriptors, barriers, etc.)
- **JobSystem**: Terrain uses background threads for chunk generation
- **ResourceManager**: Loading textures, materials, and mesh data

Sources: [WickedEngine/wiEmittedParticle.cpp:1-16](), [WickedEngine/wiHairParticle.cpp:1-13](), [WickedEngine/wiTerrain.cpp:1-11](), [WickedEngine/wiFont.cpp:1-10](), [WickedEngine/wiImage.cpp:1-9]()

---

## Summary

Specialized rendering systems provide domain-specific rendering capabilities optimized for their use cases:

- **Terrain**: Large-scale procedural landscapes with streaming virtual textures
- **Particles**: GPU-driven simulation with optional fluid dynamics (SPH) or strand physics
- **2D Rendering**: Immediate-mode text and sprite drawing with advanced effects

These systems demonstrate key architectural principles:
1. **Separation of Concerns**: Each system is self-contained with minimal coupling
2. **GPU-First Design**: Maximize GPU utilization through compute shaders and indirect drawing
3. **Streaming and LOD**: Manage memory efficiently for large-scale content
4. **Flexible Integration**: Scene-based or standalone usage depending on requirements

For implementation details, shader code, and API reference, consult the child pages for each subsystem.

---

