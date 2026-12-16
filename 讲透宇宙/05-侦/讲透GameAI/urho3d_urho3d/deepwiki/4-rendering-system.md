<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 4 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Urho3D/Graphics/Batch.cpp
- Source/Urho3D/Graphics/Batch.h
- Source/Urho3D/Graphics/Graphics.cpp
- Source/Urho3D/Graphics/Graphics.h
- Source/Urho3D/Graphics/Material.cpp
- Source/Urho3D/Graphics/Material.h
- Source/Urho3D/Graphics/Renderer.cpp
- Source/Urho3D/Graphics/Renderer.h
- Source/Urho3D/Graphics/View.cpp
- Source/Urho3D/Graphics/View.h
- Source/Urho3D/GraphicsAPI/ForceDiscreteGPU.cpp
- bin/CoreData/Shaders/GLSL/Uniforms.glsl
- bin/CoreData/Shaders/HLSL/Uniforms.hlsl
- bin/Data/Scripts/Editor/EditorMaterial.as
- bin/Data/UI/EditorMaterialWindow.xml

</details>



The Urho3D rendering system provides a comprehensive framework for 3D graphics rendering. It handles scene traversal, culling, batching, material management, lighting, shadows, and rendering using multiple graphics APIs. This page describes the architecture and components of the rendering system and how they interact to produce the final rendered output.

For information about specific graphics APIs implementation details, see [Graphics API](#4.1).

## Core Architecture

The rendering system consists of several key components that work together to render a scene:

```mermaid
flowchart TD
    subgraph "Rendering System"
        Graphics["Graphics"]
        Renderer["Renderer"]
        View["View"]
        Batch["Batch"]
        Material["Material"]
        RenderPath["RenderPath"]
        
        Renderer --> Graphics
        Renderer --> View
        View --> Batch
        View --> RenderPath
        Batch --> Material
    end
    
    subgraph "Scene System"
        Octree["Octree"]
        Drawable["Drawable"]
        Camera["Camera"]
        Light["Light"]
        
        Octree --> Drawable
    end
    
    View --> Octree
    View --> Camera
    Batch --> Drawable
    View --> Light
```

Sources: [Source/Urho3D/Graphics/View.h:90-417](), [Source/Urho3D/Graphics/Renderer.h:156-636](), [Source/Urho3D/Graphics/Graphics.h:136-798]()

## Main Components

### Graphics Subsystem

The `Graphics` class is responsible for abstracting the graphics API (OpenGL, Direct3D) and managing the application window, rendering states, and GPU resources. It handles:

- Window creation and management
- Rendering state management (blend modes, depth testing, etc.)
- Shader parameter setting
- Texture and buffer binding
- Low-level draw calls

Sources: [Source/Urho3D/Graphics/Graphics.h:136-798](), [Source/Urho3D/Graphics/Graphics.cpp:44-441]()

### Renderer

The `Renderer` is a high-level subsystem that orchestrates the rendering process. It manages:

- Multiple viewports
- Default render paths and materials
- Shadow mapping
- Occlusion culling
- Quality settings (material, texture, shadows)
- Dynamic instancing
- Screen buffers and auxiliary textures

```mermaid
classDiagram
    class Renderer {
        -viewports_ : Vector~Viewport*~
        -views_ : Vector~View*~
        -defaultRenderPath_ : SharedPtr~RenderPath~
        -defaultTechnique_ : SharedPtr~Technique~
        +SetViewport(index, viewport)
        +SetDefaultRenderPath(renderPath)
        +SetShadowQuality(quality)
        +SetMaterialQuality(quality)
        +Render()
        +Update(timeStep)
        +GetShadowMap(light, camera, viewWidth, viewHeight)
    }
    class View {
        -camera_ : Camera*
        -octree_ : Octree*
        -renderPath_ : RenderPath*
        -geometries_ : Vector~Drawable*~
        -lights_ : Vector~Light*~
        -batchQueues_ : HashMap~int, BatchQueue~
        +Define(renderTarget, viewport)
        +Update(frame)
        +Render()
        +GetDrawables()
        +GetBatches()
    }
    Renderer --> View : creates
```

Sources: [Source/Urho3D/Graphics/Renderer.h:156-636](), [Source/Urho3D/Graphics/Renderer.cpp:245-986]()

### View

The `View` class handles the rendering of a specific view (camera + scene + render target). It's responsible for:

1. Collecting visible scene objects through octree traversal
2. Culling objects outside the camera frustum
3. Processing lights and their influence on geometry
4. Creating and sorting batches for rendering
5. Executing render path commands

```mermaid
flowchart TD
    subgraph "View Processing"
        Define["Define(renderTarget, viewport)"]
        Update["Update(frame)"]
        Render["Render()"]
        
        Define --> Update
        Update --> Render
        
        subgraph "Update"
            GetDrawables["GetDrawables()"]
            GetBatches["GetBatches()"]
            
            GetDrawables --> GetBatches
        end
        
        subgraph "Render"
            ExecuteCommands["ExecuteRenderPathCommands()"]
        end
        
        Update --> Render
    end
```

Sources: [Source/Urho3D/Graphics/View.h:90-417](), [Source/Urho3D/Graphics/View.cpp:40-2062]()

### Render Path

A `RenderPath` defines a sequence of rendering commands that together implement a rendering technique (forward rendering, deferred rendering, etc.). It consists of:

- Render targets definitions
- Multiple commands (scene passes, post-processing, etc.)
- Command parameters and shaders

```mermaid
classDiagram
    class RenderPathCommand {
        +type_ : RenderCommandType
        +tag_ : String
        +sortMode_ : RenderCommandSortMode
        +pass_ : String
        +passIndex_ : unsigned
        +metadata_ : String
        +vertexLights_ : bool
        +markToStencil_ : bool
        +useLitBase_ : bool
        +outputs_ : Vector~Pair~
        +depthStencilName_ : String
        +shaderParameters_ : HashMap~StringHash, Variant~
    }
    class RenderPath {
        -commands_ : Vector~RenderPathCommand~
        -renderTargets_ : Vector~RenderTargetInfo~
        +Load(XMLFile* file)
        +AddCommand(RenderPathCommand)
        +AddRenderTarget(RenderTargetInfo)
        +RemoveCommands(tag)
        +RemoveRenderTargets(tag)
    }
    RenderPath --> "0..*" RenderPathCommand : contains
```

Sources: [Source/Urho3D/Graphics/View.cpp:444-528]()

## Rendering Pipeline

The core rendering process can be broken down into these steps:

### 1. View Preparation

When a view is defined with `View::Define()`, it sets up:
- The render target
- The viewport dimensions
- The scene and camera to render
- The render path to use

### 2. Scene Traversal and Culling

During `View::Update()`:
1. The view queries the scene's octree for visible objects
2. Objects outside the view frustum are culled
3. Visible objects are categorized (geometry, lights, zones)
4. Occlusion testing is performed if enabled

```mermaid
flowchart TB
    subgraph "Scene Traversal"
        OctreeQuery["Query Octree"]
        Frustum["Frustum Culling"]
        Occlusion["Occlusion Culling"]
        Collect["Collect Drawables"]
        
        OctreeQuery --> Frustum
        Frustum --> Occlusion
        Occlusion --> Collect
    end
    
    subgraph "Results"
        Geometries["Geometries"]
        Lights["Lights"]
        Zones["Zones"]
        
        Collect --> Geometries
        Collect --> Lights
        Collect --> Zones
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:778-934]()

### 3. Light Processing and Batch Creation

The view:
1. Processes lights and their influence on geometries
2. Creates shadow maps for shadow-casting lights
3. Forms batches for rendering
4. Sorts batches according to material properties and rendering order

```mermaid
flowchart TB
    subgraph "Batch Creation"
        ProcessLights["Process Lights"]
        GetLightBatches["Get Light Batches"]
        GetBaseBatches["Get Base Batches"]
        
        ProcessLights --> GetLightBatches
        ProcessLights --> GetBaseBatches
    end
    
    subgraph "Batch Processing"
        LightBatches["Light Batches"]
        BaseBatches["Base Batches"]
        ShadowBatches["Shadow Batches"]
        Sort["Sort Batches"]
        
        GetLightBatches --> LightBatches
        GetBaseBatches --> BaseBatches
        ProcessLights --> ShadowBatches
        
        LightBatches --> Sort
        BaseBatches --> Sort
        ShadowBatches --> Sort
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:947-957](), [Source/Urho3D/Graphics/View.cpp:959-1146]()

### 4. Rendering Execution

During `View::Render()`:
1. The view executes render path commands
2. For scene pass commands, geometry batches are rendered
3. For post-processing commands, screen quads are rendered with shaders
4. Final output is written to the render target or backbuffer

```mermaid
flowchart TB
    subgraph "Render Path Execution"
        ExecuteCommands["Execute RenderPath Commands"]
        
        subgraph "Command Types"
            ScenePass["Scene Pass"]
            QuadCommand["Quad Command"]
            LightVolume["Light Volume"]
            Clear["Clear Command"]
        end
        
        ExecuteCommands --> ScenePass
        ExecuteCommands --> QuadCommand
        ExecuteCommands --> LightVolume
        ExecuteCommands --> Clear
    end
    
    subgraph "Rendering"
        SetRenderTargets["Set Render Targets"]
        SetTextures["Set Textures"]
        DrawBatches["Draw Batches"]
        DrawQuad["Draw Quad"]
        
        ScenePass --> DrawBatches
        QuadCommand --> DrawQuad
        LightVolume --> DrawQuad
        
        SetRenderTargets --> SetTextures
        SetTextures --> DrawBatches
        SetTextures --> DrawQuad
    end
```

Sources: [Source/Urho3D/Graphics/View.cpp:541-646]()

## Batch Rendering

Batches represent draw calls to the graphics API. The system optimizes rendering by:

1. Grouping similar geometry with the same material
2. Sorting batches to minimize state changes
3. Using instancing for drawing multiple instances efficiently

```mermaid
classDiagram
    class Batch {
        +sortKey_ : hash64
        +distance_ : float
        +renderOrder_ : byte
        +geometry_ : Geometry*
        +material_ : Material*
        +worldTransform_ : Matrix3x4*
        +zone_ : Zone*
        +lightQueue_ : LightBatchQueue*
        +CalculateSortKey()
        +Prepare(view, camera, ...)
        +Draw(view, camera, ...)
    }
    class BatchQueue {
        -batches_ : PODVector~Batch*~
        -batchGroups_ : HashMap~BatchGroupKey, BatchGroup~
        +AddBatch(batch, ...)
        +Sort()
        +SortFrontToBack()
        +SortBackToFront()
        +Draw(...)
    }
    class BatchGroup {
        +instances_ : Vector~InstanceData~
        +startIndex_ : int
        +AddTransforms(batch)
        +SetInstancingData()
        +Draw()
    }
    Batch <-- BatchQueue : contains
    BatchGroup <-- BatchQueue : contains
```

Sources: [Source/Urho3D/Graphics/Batch.h:32-90](), [Source/Urho3D/Graphics/Batch.cpp:25-219]()

## Material System

Materials define how objects are rendered. A material consists of:

1. Techniques (combinations of passes for different quality levels and LOD distances)
2. Shader parameters
3. Textures assigned to texture units
4. Rendering properties (culling, depth bias, etc.)

```mermaid
classDiagram
    class Material {
        -techniques_ : Vector~TechniqueEntry~
        -textures_ : HashMap~TextureUnit, Texture*~
        -shaderParameters_ : HashMap~StringHash, Variant~
        -vertexShaderDefines_ : String
        -pixelShaderDefines_ : String
        -cullMode_ : CullMode
        -shadowCullMode_ : CullMode
        -fillMode_ : FillMode
        +SetTechnique(index, technique, ...)
        +SetTexture(unit, texture)
        +SetShaderParameter(name, value)
        +SetCullMode(mode)
        +GetTechnique(index)
        +GetTexture(unit)
    }
    class TechniqueEntry {
        +technique_ : SharedPtr~Technique~
        +original_ : SharedPtr~Technique~
        +qualityLevel_ : MaterialQuality
        +lodDistance_ : float
    }
    class Technique {
        -passes_ : HashMap~StringHash, SharedPtr~Pass~~
        +IsSupported() : bool
        +CreatePass(name, ...)
        +GetPass(name)
        +GetSupportedPass(name)
    }
    class Pass {
        -vertexShader_ : String
        -pixelShader_ : String
        -blendMode_ : BlendMode
        -depthTestMode_ : CompareMode
        -lightingMode_ : PassLightingMode
        -cullMode_ : CullMode
        -depthWrite_ : bool
        +GetVertexShader() : String
        +GetPixelShader() : String
        +GetBlendMode() : BlendMode
    }
    Material --> "0..*" TechniqueEntry : contains
    TechniqueEntry --> Technique : references
    Technique --> "0..*" Pass : contains
```

Sources: [Source/Urho3D/Graphics/Material.h:87-542](), [Source/Urho3D/Graphics/Material.cpp:179-989]()

## Shader System

Urho3D uses a flexible shader system that supports multiple graphics APIs through shader variations:

1. Shaders are defined with GLSL/HLSL source code
2. Shader variations are created based on defines
3. Shader parameters are set through a uniform interface

The shader system uses a set of standard parameters to pass common data to shaders:

```mermaid
flowchart TB
    subgraph "Shader Parameter Groups"
        Frame["Frame Parameters"]
        Camera["Camera Parameters"]
        Object["Object Parameters"]
        Material["Material Parameters"]
        Light["Light Parameters"]
        Zone["Zone Parameters"]
    end
    
    subgraph "GLSL/HLSL Examples"
        VSParams["VS Parameters:
        - cModel (model matrix)
        - cViewProj (view-projection matrix)
        - cCameraPos (camera position)"]
        
        PSParams["PS Parameters:
        - cMatDiffColor (diffuse color)
        - cLightColor (light color)
        - cLightPos (light position)
        - cFogParams (fog parameters)"]
    end
    
    Frame --> VSParams
    Camera --> VSParams
    Object --> VSParams
    
    Material --> PSParams
    Light --> PSParams
    Zone --> PSParams
```

Sources: [bin/CoreData/Shaders/GLSL/Uniforms.glsl:1-230](), [bin/CoreData/Shaders/HLSL/Uniforms.hlsl:1-126]()

## Forward vs Deferred Rendering

Urho3D supports both forward and deferred rendering paths:

### Forward Rendering

In forward rendering, objects are rendered directly with their materials and lighting is calculated per object:

1. Objects are sorted by distance or material
2. Each object is rendered with its materials
3. Lighting is calculated in the pixel shader for each object

### Deferred Rendering

In deferred rendering, the scene is first rendered to G-buffers (geometry buffers) containing material properties, then lighting is applied in a separate pass:

1. Geometry pass: render material properties to G-buffers (albedo, normal, depth, etc.)
2. Lighting pass: calculate lighting using the G-buffers
3. Final pass: combine the results

```mermaid
flowchart LR
    subgraph "Forward Rendering"
        ForwardGeom["Geometry + Material + Lighting"] --> ForwardResult["Final Output"]
    end
    
    subgraph "Deferred Rendering"
        GBuffer["G-Buffer Pass"] --> LightPass["Light Pass"] --> DeferredResult["Final Output"]
        
        subgraph "G-Buffers"
            Albedo["Albedo"]
            Normal["Normal"]
            Depth["Depth"]
            
            GBuffer --> Albedo
            GBuffer --> Normal
            GBuffer --> Depth
        end
        
        Albedo --> LightPass
        Normal --> LightPass
        Depth --> LightPass
    end
```

The rendering path is defined in XML files and can be customized. The default path is chosen based on hardware capabilities.

Sources: [Source/Urho3D/Graphics/View.cpp:347-470]()

## Shadow Mapping

Urho3D supports shadow mapping for directional, spot, and point lights:

1. For each shadow-casting light, a shadow map is created
2. Shadow casters are rendered from the light's point of view
3. During lighting, the shadow map is sampled to determine shadowing
4. Different shadow qualities are supported (hard, PCF, VSM)

```mermaid
flowchart TB
    subgraph "Shadow Map Generation"
        LightView["Render from Light's View"]
        ShadowMap["Create Shadow Map"]
        
        LightView --> ShadowMap
    end
    
    subgraph "Shadow Application"
        SampleShadow["Sample Shadow Map"]
        CompareDepth["Compare Depths"]
        ApplyShadow["Apply to Lighting"]
        
        SampleShadow --> CompareDepth
        CompareDepth --> ApplyShadow
    end
    
    ShadowMap --> SampleShadow
```

Sources: [Source/Urho3D/Graphics/Renderer.cpp:822-986](), [Source/Urho3D/Graphics/View.cpp:220-236]()

## Conclusion

The Urho3D rendering system provides a flexible and powerful architecture for 3D graphics rendering. It abstracts the graphics API, provides efficient scene traversal and culling, supports both forward and deferred rendering paths, and includes features like shadow mapping, dynamic instancing, and material quality levels.

Understanding how these components interact is key to customizing the rendering process for specific needs, whether creating custom materials, implementing special rendering effects, or optimizing performance.

---

