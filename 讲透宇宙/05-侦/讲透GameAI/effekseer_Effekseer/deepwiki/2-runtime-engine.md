<!-- source: DeepWiki mcp.deepwiki.com · repo effekseer/Effekseer · page 2 Runtime Engine · fetched 2026-11-12 -->

# Runtime Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Effekseer/Effekseer.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeModel.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRibbon.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeRing.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeSprite.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNodeTrack.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp
- Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h
- Dev/Cpp/Viewer/3D/EffectRenderer.cpp
- Dev/Cpp/Viewer/3D/EffectRenderer.h
- Dev/Editor/EffekseerCore/Binary/Exporter.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRecorder.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffectRenderer.cs
- Dev/Editor/EffekseerCoreGUI/swig/ViewerEffectBehavior.cs

</details>



## Purpose and Scope

The Runtime Engine is the C++ core library responsible for playing back and rendering particle effects at runtime. It loads binary effect files (`.efkefc`) exported from the editor, manages the lifecycle of particle instances, and dispatches rendering commands to platform-specific backends.

This page provides an architectural overview of the runtime engine components. For detailed information:
- Effect playback control and resource management: see [Manager and Effect Core](#2.1)
- Particle instance lifecycle and memory pooling: see [Instance Lifecycle and Memory Management](#2.2)
- Effect node types and rendering pipeline: see [EffectNode Types and Rendering Pipeline](#2.3)
- Platform-specific rendering implementations: see [Renderer Backend Implementations](#2.4)
- Graphics abstraction layer for the viewer: see [Graphics Device Abstraction](#2.5)

For information about the editor that produces effect files, see [Editor Applications](#3).

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57]()

## System Architecture

The runtime engine follows a layered architecture separating effect data, playback control, particle instances, and rendering:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Playback Management Layer"
        Manager["Manager<br/>(ManagerImplemented)<br/>Handle: Play/Stop/Update<br/>Files: Effekseer.Manager.cpp/h"]
        Setting["Setting<br/>Resource Loaders<br/>Coordinate System<br/>Files: Effekseer.Setting.cpp/h"]
    end
    
    subgraph "Effect Data Layer"
        Effect["Effect<br/>(EffectImplemented)<br/>Binary loader<br/>Resource container<br/>Files: Effekseer.Effect.cpp/h"]
        EffectNode["EffectNode<br/>(EffectNodeImplemented)<br/>Node tree structure<br/>Files: Effekseer.EffectNode.cpp/h"]
    end
    
    subgraph "Instance Runtime Layer"
        InstanceGlobal["InstanceGlobal<br/>Per-effect state<br/>Dynamic params<br/>Files: Effekseer.InstanceGlobal.cpp/h"]
        InstanceContainer["InstanceContainer<br/>Per-node organization<br/>Files: Effekseer.InstanceContainer.cpp/h"]
        InstanceGroup["InstanceGroup<br/>Timing-based batching<br/>Files: Effekseer.InstanceGroup.cpp/h"]
        Instance["Instance<br/>Individual particle<br/>Transform/Lifecycle<br/>Files: Effekseer.Instance.cpp/h"]
    end
    
    subgraph "Rendering Backends"
        SpriteRenderer["SpriteRenderer"]
        RibbonRenderer["RibbonRenderer"]
        RingRenderer["RingRenderer"]
        ModelRenderer["ModelRenderer"]
        TrackRenderer["TrackRenderer"]
    end
    
    App --> Manager
    Manager --> Setting
    Manager --> Effect
    Manager --> InstanceGlobal
    
    Effect --> EffectNode
    
    InstanceGlobal --> InstanceContainer
    InstanceContainer --> InstanceGroup
    InstanceGroup --> Instance
    
    Manager --> SpriteRenderer
    Manager --> RibbonRenderer
    Manager --> RingRenderer
    Manager --> ModelRenderer
    Manager --> TrackRenderer
```

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:19-489](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:1-490]()

## Core Components

### Manager

`Manager` (implemented as `ManagerImplemented`) is the primary interface for applications. It controls effect playback and maintains active effect instances.

**Key Responsibilities**:
- Loading effects via `Effect::Create()`
- Playing effects via `Play()` returning a `Handle`
- Updating particle simulations via `Update()`
- Dispatching rendering via `Draw()`
- Managing worker threads for parallel updates

**Key Classes**:
- `Manager` - abstract interface [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.h:56-548]()
- `ManagerImplemented` - concrete implementation [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:19-490]()
- `Manager::DrawSet` - internal structure tracking active effects [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:27-116]()

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1-2767](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:1-490]()

### Effect

`Effect` (implemented as `EffectImplemented`) is a container for effect data loaded from binary `.efkefc` files. It stores resource references and the node tree hierarchy.

**Key Responsibilities**:
- Binary format parsing (header 'SKFE' + version)
- Resource path storage (textures, models, materials, curves)
- EffectNode tree construction
- Dynamic parameter definitions

**Loading Pipeline**:
1. `Effect::Create()` calls `EffectFactory::OnLoading()`
2. `EffectImplemented::LoadBody()` parses binary structure
3. `EffectFactory::OnLoadingResource()` loads actual GPU resources

**Key Classes**:
- `Effect` - abstract interface [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:229-478]()
- `EffectImplemented` - concrete implementation [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:100-280]()
- `EffectFactory` - binary loader [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.h:112-222]()

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Effect.cpp:1-1092](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectImplemented.h:1-280]()

### Instance Hierarchy

The instance system uses a five-level hierarchy optimized for memory locality and cache efficiency:

```mermaid
graph TB
    IG["InstanceGlobal<br/>Shared per-effect state<br/>Files: Effekseer.InstanceGlobal.cpp/h"]
    IC["InstanceContainer<br/>Per-node organization<br/>Files: Effekseer.InstanceContainer.cpp/h"]
    IGr["InstanceGroup<br/>Timing-based batch<br/>Linked list<br/>Files: Effekseer.InstanceGroup.cpp/h"]
    I["Instance<br/>Single particle<br/>Transform, color, UV<br/>Files: Effekseer.Instance.cpp/h"]
    ICh["InstanceChunk<br/>Memory pool<br/>Generation 0-19<br/>Files: Effekseer.InstanceChunk.h"]
    
    IG --> |"owns root"| IC
    IC --> |"contains"| IGr
    IC --> |"has children"| IC
    IGr --> |"linked list"| IGr
    IGr --> |"contains"| I
    I --> |"linked list"| I
    ICh --> |"stores 32"| I
    
    Manager["Manager"] --> |"pools by generation"| ICh
```

**Hierarchy Levels**:
1. **InstanceGlobal**: Per-effect shared state (random seed, dynamic parameters, global color)
2. **InstanceContainer**: Per-node organization (matches EffectNode tree structure)
3. **InstanceGroup**: Timing-based batches (instances created in same frame)
4. **Instance**: Individual particle (transform, lifecycle, rendering data)
5. **InstanceChunk**: Memory pool (stores 32 instances, organized by generation 0-19)

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:88-1044](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:1-299](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.InstanceGlobal.h:1-145]()

### EffectNode Hierarchy

Effect nodes define particle behavior and rendering. The node tree is loaded from the binary and mirrors the editor's node hierarchy.

```mermaid
graph TB
    EffectNodeBase["EffectNode<br/>(EffectNodeImplemented)<br/>Abstract base<br/>Files: Effekseer.EffectNode.cpp/h"]
    
    NodeRoot["EffectNodeRoot<br/>Root node"]
    NodeSprite["EffectNodeSprite<br/>Billboard sprites<br/>Files: Effekseer.EffectNodeSprite.cpp/h"]
    NodeRibbon["EffectNodeRibbon<br/>Connected ribbons<br/>Files: Effekseer.EffectNodeRibbon.cpp/h"]
    NodeRing["EffectNodeRing<br/>Ring/disc shapes<br/>Files: Effekseer.EffectNodeRing.cpp/h"]
    NodeModel["EffectNodeModel<br/>3D model instances<br/>Files: Effekseer.EffectNodeModel.cpp/h"]
    NodeTrack["EffectNodeTrack<br/>Smoothed trails<br/>Files: Effekseer.EffectNodeTrack.cpp/h"]
    
    EffectNodeBase <|-- NodeRoot
    EffectNodeBase <|-- NodeSprite
    EffectNodeBase <|-- NodeRibbon
    EffectNodeBase <|-- NodeRing
    EffectNodeBase <|-- NodeModel
    EffectNodeBase <|-- NodeTrack
    
    NodeRoot --> |"children"| EffectNodeBase
```

**Node Parameters** (stored in `EffectNodeImplemented`):
- `CommonValues` - lifecycle, generation, removal timing
- `TranslationParam`, `RotationParam`, `ScalingParam` - transform parameters
- `GenerationLocation` - spawn method (point, line, sphere, circle, model)
- `RendererCommon` - material, textures, UV, fade, custom data
- `Sound` - audio playback parameters

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp:1-730](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.h:1-623]()

## Effect Playback Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Mgr as Manager
    participant Eff as Effect
    participant IG as InstanceGlobal
    participant IC as InstanceContainer
    participant I as Instance
    participant Ren as Renderer
    
    App->>Mgr: Effect::Create(path)
    Mgr->>Eff: LoadBody(binary)
    Note over Eff: Parse node tree<br/>Load resources
    Eff-->>Mgr: EffectRef
    
    App->>Mgr: Play(effect, x, y, z)
    Mgr->>IG: new InstanceGlobal
    Mgr->>IC: CreateInstanceContainer(root)
    Note over IC: Recursively create<br/>child containers
    IC->>I: CreateRootInstance()
    Mgr-->>App: Handle
    
    loop Every Frame
        App->>Mgr: Update(deltaFrame)
        Mgr->>I: Update(deltaFrame)
        Note over I: UpdateTransform<br/>Apply physics<br/>Check lifecycle
        I->>I: GenerateChildrenIfRequired
        
        App->>Mgr: Draw(DrawParameter)
        Mgr->>I: Draw(next, index, userData)
        I->>Ren: Rendering(instance, next)
        Note over Ren: Emit draw calls
    end
    
    App->>Mgr: StopEffect(handle)
    Note over Mgr,I: Mark for removal<br/>GC after 2 frames
```

**Update Pipeline**:
1. `Manager::Update()` - advances time for all active effects [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1408-1584]()
2. `Instance::Update()` - updates individual particles [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:407-596]()
3. `Instance::UpdateTransform()` - computes matrices [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:627-839]()

**Rendering Pipeline**:
1. `Manager::Draw()` - filters visible effects [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1813-2019]()
2. `EffectNode::Rendering()` - dispatches to renderer [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp:550-552]()
3. Type-specific renderer (Sprite/Ribbon/Ring/Model/Track) emits draw calls

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:1-2767](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.cpp:1-1044]()

## File Organization

The runtime engine source is organized under `Dev/Cpp/Effekseer/`:

| Directory/File | Purpose |
|---------------|---------|
| `Effekseer.h` | Main public header aggregating all includes |
| `Effekseer/Effekseer.Manager.cpp/h` | Manager implementation and interface |
| `Effekseer/Effekseer.Effect.cpp/h` | Effect data container and loader |
| `Effekseer/Effekseer.Instance.cpp/h` | Particle instance implementation |
| `Effekseer/Effekseer.InstanceGlobal.cpp/h` | Per-effect shared state |
| `Effekseer/Effekseer.InstanceContainer.cpp/h` | Per-node instance organization |
| `Effekseer/Effekseer.InstanceGroup.cpp/h` | Timing-based instance batching |
| `Effekseer/Effekseer.InstanceChunk.h` | Memory pool for instances |
| `Effekseer/Effekseer.EffectNode.cpp/h` | Base effect node class |
| `Effekseer/Effekseer.EffectNodeSprite.cpp/h` | Sprite node type |
| `Effekseer/Effekseer.EffectNodeRibbon.cpp/h` | Ribbon node type |
| `Effekseer/Effekseer.EffectNodeRing.cpp/h` | Ring node type |
| `Effekseer/Effekseer.EffectNodeModel.cpp/h` | Model node type |
| `Effekseer/Effekseer.EffectNodeTrack.cpp/h` | Track node type |
| `Effekseer/Effekseer.Setting.cpp/h` | Global settings and loaders |
| `Effekseer/Parameter/` | Parameter structures (translation, rotation, UV, etc.) |
| `Effekseer/Renderer/` | Renderer interfaces (SpriteRenderer, RibbonRenderer, etc.) |
| `Effekseer/Backend/` | Graphics device abstraction |
| `Effekseer/SIMD/` | SIMD math library (Vec3f, Mat43f, Quaternionf) |

**Sources**: [Dev/Cpp/Effekseer/Effekseer.h:1-57]()

## Key Data Structures

### Handle

A `Handle` is an integer identifier returned by `Manager::Play()` to reference an active effect instance:

```cpp
typedef int Handle;
```

Used for operations like `StopEffect(handle)`, `SetLocation(handle, x, y, z)`, `GetInstanceCount(handle)`.

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Base.Pre.h:106]()

### Manager::DrawSet

Internal structure tracking each active effect:

- `EffectRef ParameterPointer` - effect data
- `InstanceContainer* InstanceContainerPointer` - root container
- `InstanceGlobal* GlobalPointer` - shared state
- `SIMD::Mat43f GlobalMatrix` - world transform
- `bool IsPaused`, `IsShown`, `IsRemoving` - state flags
- `float Speed`, `TimeScale` - playback control

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:27-116]()

### Instance

Core particle structure (16-byte aligned):

- `TimeSeriesMatrix globalMatrix_` - current and previous transforms for interpolation
- `float livingTime_`, `livedTime_` - lifecycle tracking
- `RandObject m_randObject` - per-instance RNG
- `InstanceTranslationState translation_state_` - physics state
- `RotationState rotation_values`, `ScalingState scaling_values` - transform state
- Union of renderer-specific data (`sprite`, `ribbon`, `ring`, `model`, `track`)
- `InstanceGroup* childrenGroups_` - linked list of child groups

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Instance.h:62-295]()

### Setting

Global configuration and resource loaders:

- `EffectLoaderRef` - loads `.efkefc` files
- `TextureLoaderRef`, `ModelLoaderRef`, `MaterialLoaderRef` - resource loaders
- `SoundLoaderRef`, `CurveLoaderRef` - additional resource types
- `CoordinateSystem` - left-handed or right-handed
- `GpuParticleFactoryRef` - GPU particle system factory

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp:1-277](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.h:1-268]()

## Memory Management

The runtime uses object pooling to minimize allocations:

```mermaid
graph LR
    Manager["Manager"] --> |"pools"| PoolChunk["InstancePool&lt;InstanceChunk&gt;<br/>Chunks by generation 0-19"]
    Manager --> |"pools"| PoolGroup["InstancePool&lt;InstanceGroup&gt;<br/>Reusable groups"]
    Manager --> |"pools"| PoolContainer["InstancePool&lt;InstanceContainer&gt;<br/>Reusable containers"]
    
    PoolChunk --> |"32 instances each"| Chunk0["Generation 0 Chunks"]
    PoolChunk --> |"32 instances each"| Chunk1["Generation 1 Chunks"]
    PoolChunk --> |"..."| ChunkN["Generation 19 Chunks"]
```

**Pooling Strategy**:
- Instances are allocated from `InstanceChunk` pools organized by generation (0-19)
- Each chunk stores 32 instances
- `InstanceGroup` and `InstanceContainer` are also pooled
- Objects returned to pool on removal, reused on next allocation

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:484-527](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:137-145]()

## Coordinate Systems

The runtime supports both left-handed (LH) and right-handed (RH) coordinate systems, configured via `Setting::SetCoordinateSystem()`:

- **Left-Handed**: DirectX convention (Z forward, Y up, X right)
- **Right-Handed**: OpenGL convention (-Z forward, Y up, X right)

Parameters are converted during `EffectNode::AdjustSettings()` by negating Z-axis values when switching to LH.

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.EffectNode.cpp:45-138](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.Setting.cpp:1-277]()

## Thread Safety

`Manager` supports multithreaded updates via worker threads:

- `LaunchWorkerThreads(count)` - creates worker threads
- Update processing can be asynchronous when `UpdateParameter::SyncUpdate = false`
- Rendering operations acquire `renderingMutex_` for thread safety
- Effect reloading can occur on render thread with proper locking

**Sources**: [Dev/Cpp/Effekseer/Effekseer/Effekseer.Manager.cpp:529-546](), [Dev/Cpp/Effekseer/Effekseer/Effekseer.ManagerImplemented.h:162-164]()

---

