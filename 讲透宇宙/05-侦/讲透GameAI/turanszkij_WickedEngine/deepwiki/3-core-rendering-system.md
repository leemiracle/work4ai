<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 3 Core Rendering System · fetched 2026-11-12 -->

# Core Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- WickedEngine/offlineshadercompiler.cpp
- WickedEngine/shaders/Shaders_SOURCE.vcxitems
- WickedEngine/shaders/Shaders_SOURCE.vcxitems.filters
- WickedEngine/wiEnums.h
- WickedEngine/wiRenderer.cpp
- WickedEngine/wiRenderer.h
- WickedEngine/wiVersion.cpp

</details>



The `wi::renderer` namespace is the heart of WickedEngine's rendering system, with the highest importance score (2726.69) in the codebase. It serves as the central coordinator that translates scene data into GPU commands, managing the entire rendering pipeline from initialization through frame rendering.

## Namespace Overview

The `wi::renderer` namespace is defined in [WickedEngine/wiRenderer.h]() and implemented in [WickedEngine/wiRenderer.cpp](). It provides a comprehensive set of functions and global state for all rendering operations.

### Namespace Organization

```mermaid
graph TB
    subgraph "wi::renderer Namespace"
        Device["GraphicsDevice* device<br/>GPU abstraction"]
        
        subgraph "Global Arrays"
            Shaders["Shader shaders[SHADERTYPE_COUNT]<br/>~400+ shader objects"]
            Textures["Texture textures[TEXTYPE_COUNT]<br/>Global texture resources"]
            Buffers["GPUBuffer buffers[BUFFERTYPE_COUNT]<br/>Shared GPU buffers"]
            Samplers["Sampler samplers[SAMPLER_COUNT]<br/>Texture samplers"]
            States["RasterizerState, DepthStencilState<br/>BlendState arrays"]
        end
        
        subgraph "Core Functions"
            Init["Initialize()<br/>Setup renderer"]
            Draw["DrawScene()<br/>Main rendering"]
            Update["UpdatePerFrameData()<br/>UpdateRenderData()"]
            Vis["UpdateVisibility()<br/>Culling"]
        end
        
        subgraph "Specialized Rendering"
            Shadows["DrawShadowmaps()"]
            PostProc["Post-processing functions"]
            Debug["DrawDebugWorld()"]
            Effects["DrawLensFlares(), DrawVolumeLights()"]
        end
    end
    
    Device --> Init
    Init --> Shaders
    Init --> Textures
    Init --> Buffers
    Init --> Samplers
    Init --> States
    
    Vis --> Draw
    Update --> Draw
    Draw --> Shadows
    Draw --> PostProc
    Draw --> Debug
    Draw --> Effects
```

Sources: [WickedEngine/wiRenderer.h:53-68](), [WickedEngine/wiRenderer.cpp:53-62]()

The renderer manages global arrays of GPU resources that are accessible throughout the rendering pipeline. These include:

| Global Array | Size | Purpose |
|--------------|------|---------|
| `shaders[]` | `SHADERTYPE_COUNT` (~428) | All compiled shaders (VS, PS, CS, etc.) |
| `textures[]` | `TEXTYPE_COUNT` (11) | Global textures (sky atmosphere LUTs, etc.) |
| `buffers[]` | `BUFFERTYPE_COUNT` (3) | Shared GPU buffers (frame CB, debug) |
| `samplers[]` | `SAMPLER_COUNT` (11) | Standard texture samplers |
| `rasterizers[]` | `RSTYPE_COUNT` (13) | Rasterizer state objects |
| `depthStencils[]` | `DSSTYPE_COUNT` (32) | Depth-stencil state objects |
| `blendStates[]` | `BSTYPE_COUNT` (8) | Blend state objects |

Sources: [WickedEngine/wiRenderer.cpp:55-62](), [WickedEngine/wiEnums.h:83-521]()

## Core Responsibilities

The renderer orchestrates the entire rendering pipeline, coordinating between multiple engine systems:

### System Integration

```mermaid
graph LR
    Scene["wi::scene::Scene<br/>ECS data"]
    Renderer["wi::renderer<br/>Central coordinator"]
    Device["wi::graphics::GraphicsDevice<br/>API abstraction"]
    Shaders["Shader System<br/>HLSL/SPIRV"]
    Resources["Resource Manager<br/>Textures, meshes"]
    
    Scene -->|"Component data"| Renderer
    Resources -->|"Loaded assets"| Renderer
    Renderer -->|"GPU commands"| Device
    Renderer -->|"Shader selection"| Shaders
    
    Device -->|"DX12 / Vulkan / Metal"| GPU["GPU Hardware"]
```

Sources: [WickedEngine/wiRenderer.h:1-68]()

**Primary Responsibilities**:

1. **Initialization**: Set up shaders, resources, and GPU state ([wiRenderer.cpp:863-1500]())
2. **Visibility Management**: Determine which objects are visible to cameras ([wiRenderer.h:122-209]())
3. **GPU Data Preparation**: Upload scene data to GPU buffers (delegated to Scene, coordinated by renderer)
4. **Draw Call Generation**: Issue optimized rendering commands ([wiRenderer.h:279-284]())
5. **Render Pass Orchestration**: Manage depth prepass, shadows, main rendering, post-processing
6. **Resource Binding**: Bind common resources and samplers ([wiRenderer.h:251-260]())
7. **Effect Rendering**: Coordinate specialized effects (volumetric lights, lens flares, particles)

## High-Level Rendering Flow

The renderer coordinates a multi-stage pipeline that executes each frame:

### Per-Frame Rendering Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Scene as "wi::scene::Scene"
    participant Renderer as "wi::renderer"
    participant Device as "GraphicsDevice"
    
    App->>Scene: Update(dt)
    Note over Scene: Transform hierarchy<br/>Animation<br/>Physics
    
    App->>Renderer: UpdateVisibility(vis)
    Note over Renderer: Frustum culling<br/>Occlusion culling<br/>Shadow packing
    
    App->>Renderer: UpdatePerFrameData(scene, vis, frameCB, dt)
    Note over Renderer: Prepare frame constants<br/>Update camera data
    
    App->>Renderer: UpdateRenderData(vis, frameCB, cmd)
    Note over Renderer: Upload GPU buffers<br/>Update acceleration structures
    
    Renderer->>Device: BindCommonResources(cmd)
    Renderer->>Device: BindCameraCB(cmd)
    
    App->>Renderer: DrawShadowmaps(vis, cmd)
    Renderer->>Device: Shadow render passes
    
    App->>Renderer: DrawScene(vis, RENDERPASS_MAIN, cmd)
    Renderer->>Device: Main render passes
    
    App->>Renderer: Post-processing functions
    Renderer->>Device: Compute passes
```

Sources: [WickedEngine/wiRenderer.h:208-287]()

This sequence represents a typical frame. Applications may customize the order and selection of rendering functions based on their needs (see page 1.2 for RenderPath system details).

## Main Rendering Functions

The renderer exposes several key functions that applications use to render frames. Understanding these functions and their relationships is essential for using the renderer effectively.

### DrawScene - Primary Rendering Function

The `DrawScene()` function is the main entry point for rendering scene geometry. It processes a visibility set and issues GPU draw calls for the specified render pass.

**Function Signature**:
```cpp
void DrawScene(
    const Visibility& vis,
    wi::enums::RENDERPASS renderPass,
    wi::graphics::CommandList cmd,
    uint32_t flags = DRAWSCENE_OPAQUE
);
```

**DrawScene Flags**:

| Flag | Purpose |
|------|---------|
| `DRAWSCENE_OPAQUE` | Render opaque objects (front-to-back sorted) |
| `DRAWSCENE_TRANSPARENT` | Render transparent objects (back-to-front sorted) |
| `DRAWSCENE_OCCLUSIONCULLING` | Skip objects that failed occlusion queries |
| `DRAWSCENE_TESSELLATION` | Enable hardware tessellation shaders |
| `DRAWSCENE_HAIRPARTICLE` | Include hair particle systems |
| `DRAWSCENE_IMPOSTOR` | Include impostor billboards |
| `DRAWSCENE_OCEAN` | Include ocean surface rendering |
| `DRAWSCENE_SKIP_PLANAR_REFLECTION_OBJECTS` | Exclude objects with planar reflections |
| `DRAWSCENE_FOREGROUND_ONLY` | Render only foreground-tagged objects |
| `DRAWSCENE_MAINCAMERA` | Exclude objects hidden from main camera |
| `DRAWSCENE_WIREFRAME_OVERLAY` | Overlay wireframe on top of solid geometry |

Sources: [WickedEngine/wiRenderer.h:263-276]()

The internal flow of `DrawScene()` involves batching visible objects, sorting by material and distance, and issuing draw calls with appropriate pipeline states. Implementation details are covered in page 3.3.

### UpdateVisibility - Culling System

The `UpdateVisibility()` function performs frustum culling and populates visibility lists for a given camera.

**Function Signature**:
```cpp
void UpdateVisibility(Visibility& vis);
```

The `Visibility` structure must be configured with:
- `scene`: Pointer to the scene to cull
- `camera`: Camera defining the view frustum
- `layerMask`: Layer filtering mask
- `flags`: Control which entity types to process

**Output**: Populates arrays in the `Visibility` structure:
- `visibleObjects`: Indices of visible ObjectComponents
- `visibleLights`: Indices of visible LightComponents
- `visibleDecals`: Indices of visible DecalComponents
- `visibleEnvProbes`: Indices of visible EnvironmentProbeComponents
- `visibleEmitters`: Indices of visible emitters
- `visibleHairs`: Indices of visible hair systems

Sources: [WickedEngine/wiRenderer.h:122-209]()

Detailed culling algorithms and optimization strategies are covered in page 3.2.

### UpdatePerFrameData - Frame Preparation

Prepares per-frame constant buffer data and updates time-based systems.

**Function Signature**:
```cpp
void UpdatePerFrameData(
    wi::scene::Scene& scene,
    const Visibility& vis,
    FrameCB& frameCB,
    float dt
);
```

This function:
- Populates the `FrameCB` constant buffer structure
- Updates frame counter, time, delta time
- Processes weather effects
- Updates wind animation
- Handles camera-specific constants

Sources: [WickedEngine/wiRenderer.h:211-216]()

### UpdateRenderData - GPU Upload

Uploads scene data to GPU buffers and updates GPU-side structures.

**Function Signature**:
```cpp
void UpdateRenderData(
    const Visibility& vis,
    const FrameCB& frameCB,
    wi::graphics::CommandList cmd
);
```

This function:
- Binds the frame constant buffer
- Updates shadow map atlas
- Processes texture streaming requests
- Uploads deferred MIP generation requests

Sources: [WickedEngine/wiRenderer.h:218-222]()

GPU buffer management details (instance buffer, material buffer, geometry buffer) are covered in page 3.4.

### BindCommonResources - Resource Setup

Binds globally-used resources that remain constant across multiple render passes.

**Function Signature**:
```cpp
void BindCommonResources(wi::graphics::CommandList cmd);
```

Binds:
- Frame constant buffer
- Common samplers (linear, point, anisotropic, comparison)
- Global textures (sky atmosphere LUTs, wind, etc.)

Sources: [WickedEngine/wiRenderer.h:251]()

### BindCameraCB - Camera Setup

Binds camera-specific constant buffer for subsequent rendering operations.

**Function Signature**:
```cpp
void BindCameraCB(
    const wi::scene::CameraComponent& camera,
    const wi::scene::CameraComponent& camera_previous,
    const wi::scene::CameraComponent& camera_reflection,
    wi::graphics::CommandList cmd
);
```

Must be called before `DrawScene()` or any rendering that depends on camera parameters. Supports motion vectors (previous camera) and planar reflections (reflection camera).

Sources: [WickedEngine/wiRenderer.h:255-260]()

## Render Pass System

The renderer supports multiple render passes, each configured for different rendering purposes. Render passes control shader selection, pipeline state, and rendering behavior.

### Render Pass Types

```mermaid
graph TB
    subgraph "Render Pass Hierarchy"
        Main["RENDERPASS_MAIN<br/>Full lighting and materials"]
        
        Prepass["RENDERPASS_PREPASS<br/>Depth + normals output"]
        PrepassDepth["RENDERPASS_PREPASS_DEPTHONLY<br/>Depth only, no PS"]
        
        Shadow["RENDERPASS_SHADOW<br/>Shadow map generation"]
        
        EnvCapture["RENDERPASS_ENVMAPCAPTURE<br/>Environment probe rendering"]
        
        Voxelize["RENDERPASS_VOXELIZE<br/>Voxel GI voxelization"]
        
        RainBlocker["RENDERPASS_RAINBLOCKER<br/>Rain occlusion map"]
    end
    
    Main -->|"Reads"| Prepass
    Main -->|"Reads"| Shadow
    Main -->|"Reads"| EnvCapture
    Main -->|"Reads"| Voxelize
```

Sources: [WickedEngine/wiEnums.h:48-58]()

| Render Pass | Purpose | Shader Configuration |
|-------------|---------|---------------------|
| `RENDERPASS_MAIN` | Primary scene rendering with full lighting | Complete material shaders with all features |
| `RENDERPASS_PREPASS` | Generate depth buffer and G-buffer for deferred techniques | Outputs depth, normals, velocity, surface data |
| `RENDERPASS_PREPASS_DEPTHONLY` | Generate depth buffer only | Minimal or no pixel shader |
| `RENDERPASS_SHADOW` | Generate shadow maps for lights | Simplified depth-only rendering |
| `RENDERPASS_ENVMAPCAPTURE` | Render to environment probe cube maps | Simplified lighting for real-time probes |
| `RENDERPASS_VOXELIZE` | Voxelize geometry for voxel-based GI | Geometry shader outputs to 3D texture |
| `RENDERPASS_RAINBLOCKER` | Render rain occlusion heightmap | Similar to shadow pass |

Sources: [WickedEngine/wiEnums.h:48-58]()

The render pass system enables shader reuse with specialized configurations. The same object may be rendered in multiple passes with different shaders (e.g., shadow pass uses simplified shaders without lighting calculations).

### Shader Selection by Render Pass

The renderer automatically selects appropriate shaders based on the active render pass and material properties:

**Shader Selection Functions**:
- `GetVSTYPE()`: Vertex shader selection based on pass and flags
- `GetPSTYPE()`: Pixel shader selection including material shader type
- `GetHSTYPE()` / `GetDSTYPE()`: Tessellation shaders when enabled
- `GetMSTYPE()` / `GetASTYPE()`: Mesh shaders when supported

Each combination produces a pipeline state variant that is cached for reuse. Details on shader selection and pipeline state caching are covered in page 3.1.

Sources: [WickedEngine/wiRenderer.cpp:395-647]()

## Specialized Rendering Functions

Beyond the main scene rendering, the renderer provides numerous specialized functions for effects, shadows, and post-processing.

### Shadow Rendering

**DrawShadowmaps()**:
Renders shadow maps for all visible lights that cast shadows. Automatically determines shadow map resolution, performs shadow atlas packing, and renders cascaded shadow maps for directional lights.

```cpp
void DrawShadowmaps(
    const Visibility& vis,
    wi::graphics::CommandList cmd
);
```

Sources: [WickedEngine/wiRenderer.h:308-311]()

### Effect Rendering

| Function | Purpose |
|----------|---------|
| `DrawSky()` | Render sky dome using sky atmosphere or texture |
| `DrawSun()` | Render sun disc with bloom |
| `DrawVolumeLights()` | Render volumetric light scattering for visible lights |
| `DrawLensFlares()` | Render lens flare effects for lights |
| `DrawSoftParticles()` | Render emitted particle systems with depth-soft edges |
| `DrawSpritesAndFonts()` | Render 2D sprites and text from the scene |

Sources: [WickedEngine/wiRenderer.h:304-357]()

### Debug Rendering

**DrawDebugWorld()**:
Renders debug visualizations for various engine systems (wireframe, bounding boxes, physics colliders, forces, probes, lights).

Requires enabling specific debug flags:
- `SetToDrawDebugBoneLines()`: Render skeleton bones
- `SetToDrawDebugPartitionTree()`: Render spatial partitioning
- `SetToDrawDebugEnvProbes()`: Render environment probe positions
- `SetToDrawDebugEmitters()`: Render particle emitter gizmos
- `SetToDrawGridHelper()`: Render world grid
- And many others...

Sources: [WickedEngine/wiRenderer.h:312-318]()

### Deferred Operations

The renderer provides functions to defer expensive GPU operations:

**AddDeferredMIPGen()**:
```cpp
void AddDeferredMIPGen(const wi::graphics::Texture& texture, bool preserve_coverage = false);
```
Queues a texture for automatic mipmap generation, executed during `ProcessDeferredTextureRequests()`.

**AddDeferredBlockCompression()**:
```cpp
void AddDeferredBlockCompression(const wi::graphics::Texture& dst, const wi::graphics::Texture& src);
```
Queues texture block compression (BC1-BC6H), useful for runtime texture generation.

**ProcessDeferredTextureRequests()**:
```cpp
void ProcessDeferredTextureRequests(wi::graphics::CommandList cmd);
```
Executes all queued mipmap generation and block compression operations.

Sources: [WickedEngine/wiRenderer.h:287]()

## Global Configuration

The renderer exposes numerous global configuration variables that control rendering behavior. These can be modified at runtime to enable/disable features or adjust quality settings.

### Debug and Visualization Settings

```cpp
// Global variables in wi::renderer namespace
bool wireRender = false;              // Wireframe rendering mode
bool debugBoneLines = false;          // Draw skeleton bones
bool debugPartitionTree = false;      // Draw spatial partition
bool debugEmitters = false;           // Draw particle emitter gizmos
bool debugEnvProbes = false;          // Draw environment probe positions
bool debugForceFields = false;        // Draw force field volumes
bool debugCameras = false;            // Draw camera frustums
bool debugColliders = false;          // Draw physics colliders
bool debugSprings = false;            // Draw spring constraints
bool gridHelper = false;              // Draw world grid
bool debugLightCulling = false;       // Visualize light culling tiles
```

Sources: [WickedEngine/wiRenderer.cpp:111-127]()

### Feature Toggles

```cpp
bool SHADOWS_ENABLED = true;          // Master shadow toggle
bool SCREENSPACESHADOWS = false;      // Screen-space contact shadows
bool occlusionCulling = true;         // GPU occlusion culling
bool tessellationEnabled = true;      // Hardware tessellation
bool advancedLightCulling = true;     // Compute shader light culling
bool raytracedShadows = false;        // Ray traced shadow mode
```

Sources: [WickedEngine/wiRenderer.cpp:128-138]()

### Global Illumination Settings

```cpp
bool SURFELGI = false;                // Surfel-based GI
SURFEL_DEBUG SURFELGI_DEBUG;          // Surfel debug visualization
bool DDGI_ENABLED = false;            // Dynamic Diffuse GI (probe-based)
bool DDGI_DEBUG_ENABLED = false;      // DDGI debug visualization
uint32_t DDGI_RAYCOUNT = 256u;        // Rays per probe
float DDGI_BLEND_SPEED = 0.1f;        // Temporal blending speed
bool VXGI_ENABLED = false;            // Voxel GI
bool VXGI_REFLECTIONS_ENABLED = true; // Voxel GI specular
float GI_BOOST = 1.0f;                // GI intensity multiplier
```

Sources: [WickedEngine/wiRenderer.cpp:140-154]()

### Quality and Performance Settings

```cpp
int max_shadow_resolution_2D = 1024;  // Max shadow map resolution for spot/point lights
int max_shadow_resolution_cube = 256; // Max shadow map resolution for cube maps
uint32_t raytraceBounceCount = 8;     // Max ray tracing bounces
bool MESH_SHADER_ALLOWED = false;     // Enable mesh shaders
bool MESHLET_OCCLUSION_CULLING = false; // Meshlet-level occlusion
```

Sources: [WickedEngine/wiRenderer.cpp:160-164]()

These settings provide fine-grained control over rendering features and can be exposed to users via in-game options menus.

## Initialization and Cleanup

### Initialize Function

The `Initialize()` function sets up the entire rendering system. It must be called once after the graphics device is created.

```cpp
void Initialize();
```

**Initialization Process**:
1. Create global constant buffers
2. Load all shader variants (400+)
3. Create global textures (sky atmosphere LUTs, etc.)
4. Initialize samplers
5. Create rasterizer, depth-stencil, and blend states
6. Pre-generate common pipeline states
7. Initialize helper systems (GPU BVH, sorting library)
8. Pre-compute noise textures for volumetric clouds

Sources: [WickedEngine/wiRenderer.h:90](), [WickedEngine/wiRenderer.cpp:863-1500]()

### ClearWorld Function

The `ClearWorld()` function resets per-scene rendering state without destroying global resources.

```cpp
void ClearWorld(wi::scene::Scene& scene);
```

This is typically called when loading a new scene or resetting the application. It clears:
- Scene-specific render targets
- Cached rendering data
- Deferred operation queues

Sources: [WickedEngine/wiRenderer.h:93]()

## Custom Shader Integration

The renderer supports registering custom shaders that integrate with the material system.

### Custom Shader Registration

```cpp
struct CustomShader {
    std::string name;
    SHADERTYPE target;
    // ... shader properties
};

int RegisterCustomShader(const CustomShader& customShader);
```

Custom shaders receive the same per-frame, per-camera, and per-object data as built-in shaders. They can be assigned to materials via the `MaterialComponent::SetCustomShaderID()` function.

**Use Cases**:
- Specialized rendering effects (holograms, x-ray vision)
- Custom lighting models
- Procedural materials
- Non-photorealistic rendering

Sources: [WickedEngine/wiRenderer.cpp:382-393]()

## Summary

The Wicked Engine's core architecture provides a robust foundation for game and application development. The key architectural components work together to provide:

1. A flexible application lifecycle
2. Efficient multithreaded execution via the job system
3. Modular rendering through the render path system
4. Powerful scripting capabilities with Lua integration
5. Cross-platform support
6. Asynchronous loading capabilities

This architecture allows developers to create high-performance applications while maintaining a clean separation of concerns between different engine systems.

---

