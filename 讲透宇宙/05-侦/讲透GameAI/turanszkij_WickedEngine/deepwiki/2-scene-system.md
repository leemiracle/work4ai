<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 2 Scene System · fetched 2026-11-12 -->

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Content/Documentation/ScriptingAPI-Documentation.md
- WickedEngine/ArchiveVersionHistory.txt
- WickedEngine/wiArchive.cpp
- WickedEngine/wiArchive.h
- WickedEngine/wiScene.cpp
- WickedEngine/wiScene.h
- WickedEngine/wiScene_BindLua.cpp
- WickedEngine/wiScene_BindLua.h
- WickedEngine/wiScene_Components.cpp
- WickedEngine/wiScene_Components.h
- WickedEngine/wiScene_Serializers.cpp

</details>



The Scene System is the core data management layer of WickedEngine, responsible for organizing and maintaining all game entities and their associated components. It provides an Entity-Component-System (ECS) architecture that decouples data from behavior, enabling efficient storage, retrieval, and processing of scene data. The Scene System manages the scene graph hierarchy, coordinates component updates across multiple subsystems (animation, physics, rendering), and handles serialization for scene persistence.

For details on the underlying ECS implementation, see [Entity-Component System](#2.1). For information about the update pipeline that processes component data each frame, see [Scene Update Pipeline](#2.2). For a reference of all available component types, see [Component Types](#2.3). For rendering aspects of the scene, see [Rendering System](#3).

---

## Architecture Overview

The Scene System is organized around a central `Scene` class that owns a `ComponentLibrary`, which in turn manages multiple `ComponentManager<T>` instances. Each component type (Transform, Material, Mesh, Light, etc.) has its own manager that stores components in dense arrays with parallel entity ID arrays.

**Scene System Architecture**

```mermaid
graph TB
    Scene["Scene<br/>(wiScene.h:24)"]
    CompLib["ComponentLibrary<br/>(wiECS.h:35)"]
    CompMgr["ComponentManager&lt;T&gt;<br/>(wiECS.h)"]
    
    Transform["TransformComponent<br/>(45 types total)"]
    Material["MaterialComponent"]
    Mesh["MeshComponent"]
    Light["LightComponent"]
    Object["ObjectComponent"]
    
    Update["Scene::Update(float dt)<br/>(wiScene.cpp:34)"]
    Systems["Update Systems:<br/>Script, Animation, Physics,<br/>Transform, Hierarchy, etc."]
    
    Hierarchy["Hierarchy Management<br/>parent-child relationships"]
    TopDown["topdown_hierarchy<br/>unordered_map"]
    
    GPUData["GPU Data Buffers<br/>instanceBuffer<br/>materialBuffer<br/>geometryBuffer"]
    
    Scene --> CompLib
    CompLib --> CompMgr
    CompMgr --> Transform
    CompMgr --> Material
    CompMgr --> Mesh
    CompMgr --> Light
    CompMgr --> Object
    
    Scene --> Update
    Update --> Systems
    
    Scene --> Hierarchy
    Hierarchy --> TopDown
    
    Scene --> GPUData
```

Sources: [WickedEngine/wiScene.h:24-67](), [WickedEngine/wiScene.cpp:34-475](), [WickedEngine/wiECS.h:35-230]()

---

## Scene Class Structure

The `Scene` class ([WickedEngine/wiScene.h:24]()) is the central container for all scene data. It owns a `ComponentLibrary` that registers and manages 40+ component types through individual `ComponentManager<T>` instances.

| Member | Type | Purpose |
|--------|------|---------|
| `componentLibrary` | `ComponentLibrary` | Central registry for all component managers |
| `names` | `ComponentManager<NameComponent>` | Entity names for identification |
| `transforms` | `ComponentManager<TransformComponent>` | Position, rotation, scale data |
| `hierarchy` | `ComponentManager<HierarchyComponent>` | Parent-child relationships (bottom-up) |
| `materials` | `ComponentManager<MaterialComponent>` | Surface appearance properties (version 11) |
| `meshes` | `ComponentManager<MeshComponent>` | Geometry data (version 4) |
| `objects` | `ComponentManager<ObjectComponent>` | Renderable mesh instances (version 4) |
| `lights` | `ComponentManager<LightComponent>` | Light sources (version 5) |
| `cameras` | `ComponentManager<CameraComponent>` | Camera parameters (version 2) |
| `armatures` | `ComponentManager<ArmatureComponent>` | Skeletal bone hierarchies |
| `animations` | `ComponentManager<AnimationComponent>` | Animation state (version 2) |
| `animation_datas` | `ComponentManager<AnimationDataComponent>` | Animation keyframe data |
| `emitters` | `ComponentManager<EmittedParticleSystem>` | GPU particle systems (version 2) |
| `terrains` | `ComponentManager<wi::terrain::Terrain>` | Terrain generation (version 6) |
| `sprites` | `ComponentManager<wi::Sprite>` | 2D sprite rendering (version 2) |
| `fonts` | `ComponentManager<wi::SpriteFont>` | Text rendering |
| `characters` | `ComponentManager<CharacterComponent>` | Character controllers |
| `constraints` | `ComponentManager<PhysicsConstraintComponent>` | Physics constraints (version 6) |
| `splines` | `ComponentManager<SplineComponent>` | Spline paths (version 4) |

The Scene class also maintains non-serialized runtime state including GPU buffers, acceleration structures, hierarchy maps, and parallel update workload contexts.

**ComponentLibrary Registration Pattern**

```mermaid
graph LR
    Scene["Scene"]
    CompLib["componentLibrary"]
    Register["Register&lt;T&gt;(name, version)"]
    
    TransformMgr["ComponentManager&lt;<br/>TransformComponent&gt;"]
    MaterialMgr["ComponentManager&lt;<br/>MaterialComponent&gt;"]
    MeshMgr["ComponentManager&lt;<br/>MeshComponent&gt;"]
    
    Scene --> CompLib
    CompLib --> Register
    Register --> TransformMgr
    Register --> MaterialMgr
    Register --> MeshMgr
    
    TransformMgr --> DenseArray["Dense Array Storage"]
    MaterialMgr --> DenseArray
    MeshMgr --> DenseArray
```

Sources: [WickedEngine/wiScene.h:28-66](), [WickedEngine/wiECS.h:35-96]()

---

## Entity and Component Management

Entities are represented as 64-bit unsigned integers (`wi::ecs::Entity`), providing unique persistent identifiers. The `CreateEntity()` function generates new entities using an atomic counter ([WickedEngine/wiECS.h:28-32]()).

Components are stored in `ComponentManager<T>` instances, which use a data-oriented design:
- **Dense Array**: Contiguous storage of component data for cache efficiency
- **Entity Array**: Parallel array storing entity IDs
- **Lookup Table**: Hash-based mapping from entity to component index using `BUCKET_HASH` strategy

**Component Lookup Strategy**

The `ComponentManager` uses a bucketed hash table where each bucket contains up to 64 entries, reducing memory overhead compared to per-entity hash entries while maintaining O(1) average lookup time ([WickedEngine/wiECS.h:140-230]()).

Common operations on the Scene:
- `Entity_CreateObject(name)`: Creates an entity with Transform, Name, Object, and Mesh components
- `Entity_CreateLight(name, ...)`: Creates a light entity with appropriate components
- `Entity_Remove(entity, recursive)`: Removes an entity and optionally its children
- `Component_Attach(entity, parent)`: Establishes parent-child hierarchy

Sources: [WickedEngine/wiECS.h:20-32](), [WickedEngine/wiECS.h:97-230](), [WickedEngine/wiScene.h:340-398]()

---

## Scene Graph and Hierarchy

The Scene maintains a hierarchical structure through `HierarchyComponent`, which stores parent entity references. Each frame, the Scene builds a top-down hierarchy map for efficient parent-to-children traversal.

**Hierarchy Management Flow**

```mermaid
graph TB
    HierarchyComp["HierarchyComponent<br/>wi::ecs::Entity parentID<br/>uint32_t layerMask_bind"]
    
    StartBuild["StartBuildTopDownHierarchy()<br/>Async job scheduled"]
    
    BuildJob["topdown_hierarchy_workload job:<br/>Iterate hierarchy components<br/>Build parent->children map"]
    
    TopDownMap["topdown_hierarchy<br/>unordered_map&lt;Entity, vector&lt;Entity&gt;&gt;<br/>Parent to children mapping"]
    
    WaitBuild["WaitBuildTopDownHierarchy()<br/>wi::jobsystem::Wait(topdown_hierarchy_workload)"]
    
    RunHierarchy["RunHierarchyUpdateSystem(ctx)<br/>Parallel dispatch over transforms"]
    
    UpdateParented["transform.UpdateTransform_Parented(<br/>parent_transform)<br/>World = Local * Parent_World"]
    
    PropagateLayer["LayerComponent propagation:<br/>propagationMask = parent.GetLayerMask()"]
    
    HierarchyComp --> StartBuild
    StartBuild --> BuildJob
    BuildJob --> TopDownMap
    WaitBuild --> TopDownMap
    TopDownMap --> RunHierarchy
    RunHierarchy --> UpdateParented
    RunHierarchy --> PropagateLayer
```

The hierarchy system provides dual representations:
- **Bottom-Up**: `HierarchyComponent.parentID` stores parent entity for each child
- **Top-Down**: `topdown_hierarchy` map built asynchronously for parent-to-children queries
- **Layer Mask Propagation**: Parent's effective layer mask (`layerMask & propagationMask`) is propagated to children
- **Transform Hierarchy**: Child world matrices computed via `UpdateTransform_Parented()` which multiplies local matrix by parent world matrix
- **Recursive Operations**: `Entity_Remove(entity, recursive=true)` and `Entity_Serialize(..., RECURSIVE)` use top-down hierarchy for subtree traversal

Sources: [WickedEngine/wiScene.h:94](), [WickedEngine/wiScene.cpp:73-74](), [WickedEngine/wiScene.cpp:261](), [WickedEngine/wiScene.cpp:380](), [WickedEngine/wiScene_Components.h:109-115](), [WickedEngine/wiScene_Components.cpp:123-130]()

---

## Scene Update Pipeline

The `Scene::Update(float dt)` method ([WickedEngine/wiScene.cpp:34-475]()) orchestrates the entire scene update process through multiple system update phases. This is covered in detail in [Scene Update Pipeline](#2.2), but the key phases are:

1. **Script System** (`RunScriptUpdateSystem`) - Executes Lua scripts, can create new entities
2. **Spline System** (`RunSplineUpdateSystem`) - Updates spline paths
3. **Animation Dependency Scan** (`ScanAnimationDependencies`) - Builds animation dependency graph
4. **Terrain Generation** - Kicks off terrain chunk generation
5. **Character System** (`RunCharacterUpdateSystem`) - Updates character controllers
6. **Animation System** (`RunAnimationUpdateSystem`) - Updates skeletal animations and morph targets
7. **Physics System** (`wi::physics::RunPhysicsUpdateSystem`) - Processes rigid bodies, soft bodies, and constraints
8. **Transform System** (`RunTransformUpdateSystem`) - Computes world matrices from local transforms
9. **Hierarchy System** (`RunHierarchyUpdateSystem`) - Propagates parent transforms to children
10. **Procedural Animation** (`RunProceduralAnimationUpdateSystem`) - IK, springs, and procedural modifications
11. **Armature System** (`RunArmatureUpdateSystem`) - Updates bone matrices
12. **Component-Specific Systems** - Meshes, materials, objects, lights, cameras, particles, sounds, etc.

Each system is dispatched as parallel jobs using `wi::jobsystem::Dispatch()` for multi-threaded execution. Dependencies between systems are managed through `wi::jobsystem::Wait()` calls on the `wi::jobsystem::context` object.

**Multi-Phase Update Flow**

```mermaid
graph TB
    Start["Scene::Update(dt)"]
    
    Setup["GPU Buffer Setup<br/>instanceUploadBuffer allocation<br/>materialUploadBuffer allocation<br/>geometryUploadBuffer allocation<br/>queryHeap setup"]
    
    PreTransform["Pre-Transform Phase<br/>RunScriptUpdateSystem(ctx)<br/>RunSplineUpdateSystem(ctx)<br/>ScanAnimationDependencies()<br/>Terrain Generation_Update<br/>StartBuildTopDownHierarchy()"]
    
    Animation["Animation & Physics<br/>RunCharacterUpdateSystem(ctx)<br/>RunAnimationUpdateSystem(ctx)<br/>wi::physics::RunPhysicsUpdateSystem(ctx)<br/>RunTransformUpdateSystem(ctx)"]
    
    Wait1["wi::jobsystem::Wait(ctx)"]
    
    Hierarchy["Hierarchy Processing<br/>RunHierarchyUpdateSystem(ctx)<br/>WaitBuildTopDownHierarchy()"]
    
    Procedural["Procedural Systems<br/>RunProceduralAnimationUpdateSystem(ctx)<br/>RunArmatureUpdateSystem(ctx)<br/>RunWeatherUpdateSystem(ctx)"]
    
    Wait2["wi::jobsystem::Wait(ctx)"]
    
    Components["Component Updates<br/>RunObjectUpdateSystem(ctx)<br/>RunCameraUpdateSystem(ctx)<br/>RunDecalUpdateSystem(ctx)<br/>RunProbeUpdateSystem(ctx)<br/>RunLightUpdateSystem(ctx)<br/>RunParticleUpdateSystem(ctx)"]
    
    Wait3["wi::jobsystem::Wait(ctx)"]
    
    Finalize["Finalization<br/>Merge parallel_bounds<br/>Update TLAS/BVH<br/>Update surfelgi/ddgi/vxgi<br/>Prepare shaderscene"]
    
    Start --> Setup
    Setup --> PreTransform
    PreTransform --> Animation
    Animation --> Wait1
    Wait1 --> Hierarchy
    Hierarchy --> Procedural
    Procedural --> Wait2
    Wait2 --> Components
    Components --> Wait3
    Wait3 --> Finalize
```

Sources: [WickedEngine/wiScene.cpp:34-900]()

---

## GPU Data Preparation

The Scene prepares main GPU buffers for rendering, using a multi-buffering scheme indexed by `GetDevice()->GetBufferIndex()` to avoid synchronization stalls:

| Buffer | Content | Size Calculation | Usage |
|--------|---------|------------------|-------|
| `instanceUploadBuffer[GetBufferCount()]` | `ShaderMeshInstance[]` | `objects.GetCount() + hairs.GetCount() + emitters.GetCount()` + impostors + rain | Upload buffers (CPU-writable) |
| `instanceBuffer` | `ShaderMeshInstance[]` | Same as above | Default buffer (Non-UMA only) |
| `materialUploadBuffer[GetBufferCount()]` | `ShaderMaterial[]` | `materials.GetCount()` + impostors + rain | Upload buffers (CPU-writable) |
| `materialBuffer` | `ShaderMaterial[]` | Same as above | Default buffer (Non-UMA only) |
| `geometryUploadBuffer[GetBufferCount()]` | `ShaderGeometry[]` | `geometryAllocator.load()` + hairs + emitters + impostors + rain | Upload buffers (CPU-writable) |
| `geometryBuffer` | `ShaderGeometry[]` | Same as above | Default buffer (Non-UMA only) |
| `skinningUploadBuffer[GetBufferCount()]` | Bone matrices + morph targets | `skinningAllocator.load()` | Upload buffers (CPU-writable) |
| `skinningBuffer` | Same | Same as above | Default buffer (Non-UMA only) |
| `textureStreamingFeedbackBuffer` | `uint32_t[]` | `materialArraySize` | UAV for texture streaming feedback |

**GPU Buffer Upload Strategy**

```mermaid
graph TB
    CheckUMA["device->CheckCapability(<br/>CACHE_COHERENT_UMA)"]
    
    CreateUpload["Create Upload Buffers<br/>instanceUploadBuffer[GetBufferCount()]<br/>materialUploadBuffer[GetBufferCount()]<br/>geometryUploadBuffer[GetBufferCount()]<br/>skinningUploadBuffer[GetBufferCount()]"]
    
    CreateDefault["Create Default Buffers<br/>(Non-UMA only)<br/>instanceBuffer<br/>materialBuffer<br/>geometryBuffer<br/>skinningBuffer"]
    
    MapMemory["Map Upload Buffer Memory<br/>instanceArrayMapped = mapped_data<br/>materialArrayMapped = mapped_data<br/>geometryArrayMapped = mapped_data<br/>skinningDataMapped = mapped_data"]
    
    CPUWrite["CPU Writes Data<br/>in Scene::Update()<br/>using cpu_gpu_mapped_resource_index"]
    
    UMAPath["UMA Path:<br/>shaderscene.instancebuffer = <br/>GetDescriptorIndex(instanceUploadBuffer)"]
    
    NonUMAPath["Non-UMA Path:<br/>CopyResource in renderer<br/>Upload -> Default<br/>shaderscene.instancebuffer = <br/>GetDescriptorIndex(instanceBuffer)"]
    
    Shaders["GPU Shaders Access<br/>via bindless descriptor indices<br/>shaderscene.instancebuffer<br/>shaderscene.materialbuffer<br/>shaderscene.geometrybuffer"]
    
    CheckUMA -->|UMA| CreateUpload
    CheckUMA -->|Non-UMA| CreateUpload
    CreateUpload --> MapMemory
    CheckUMA -->|Non-UMA| CreateDefault
    MapMemory --> CPUWrite
    CPUWrite -->|UMA| UMAPath
    CPUWrite -->|Non-UMA| NonUMAPath
    UMAPath --> Shaders
    NonUMAPath --> Shaders
```

For UMA (Unified Memory Architecture) devices, the upload buffers are directly accessible by the GPU via `shaderscene.instancebuffer` descriptor pointing to the upload buffer. For non-UMA devices (discrete GPUs), separate default-usage buffers are created and the renderer copies from upload to default buffers, with `shaderscene.instancebuffer` pointing to the default buffer ([WickedEngine/wiScene.cpp:86-110](), [WickedEngine/wiScene.cpp:839-850]()).

The `cpu_gpu_mapped_resource_index` is set to `GetDevice()->GetBufferIndex()` at the start of each `Scene::Update()` call, ensuring the CPU writes to the buffer that the GPU is not currently reading ([WickedEngine/wiScene.cpp:37]()).

Sources: [WickedEngine/wiScene.cpp:86-171](), [WickedEngine/wiScene.cpp:839-850](), [WickedEngine/wiScene.h:96](), [WickedEngine/wiScene.h:118-152]()

---

## Scene Serialization

The Scene supports full serialization through the `wi::Archive` system, allowing scenes to be saved to and loaded from binary files. Each component type implements a `Serialize(Archive&, EntitySerializer&)` method.

**Serialization Architecture**

```mermaid
graph TB
    Archive["wi::Archive<br/>(wiArchive.h)"]
    EntitySerializer["EntitySerializer<br/>Entity ID remapping"]
    ComponentLib["ComponentLibrary<br/>Serialize()"]
    
    ComponentMgr["ComponentManager&lt;T&gt;<br/>Serialize each component"]
    Component["Component::Serialize()<br/>(wiScene_Serializers.cpp)"]
    
    RemapTable["remap table<br/>unordered_map&lt;uint64_t, Entity&gt;"]
    Version["version tracking<br/>per-component version"]
    
    Archive --> EntitySerializer
    EntitySerializer --> RemapTable
    Archive --> ComponentLib
    ComponentLib --> Version
    ComponentLib --> ComponentMgr
    ComponentMgr --> Component
    
    EntitySerialize["Entity_Serialize()<br/>Recursive serialization"]
    Flags["EntitySerializeFlags<br/>RECURSIVE<br/>KEEP_INTERNAL_ENTITY_REFERENCES"]
    
    EntitySerialize --> Flags
    EntitySerialize --> Archive
```

The `EntitySerializer` maintains a remap table to handle entity ID changes across serialization boundaries. When loading, old entity IDs are mapped to newly created entity IDs, ensuring references between components remain valid ([WickedEngine/wiECS.h:37-56]()).

Component versioning allows backward compatibility - each component manager registers with a version number, and serialization code checks the version to handle format changes ([WickedEngine/wiScene.h:34-66]()).

Sources: [WickedEngine/wiScene_Serializers.cpp:20-2000](), [WickedEngine/wiECS.h:37-56](), [WickedEngine/wiArchive.cpp:1-300]()

---

## Scene Merging and Instantiation

The Scene system supports merging multiple scenes together and instantiating prefabs:

**Scene::Merge(Scene& other)**

Moves all entities and components from `other` scene into the current scene. The `other` scene becomes empty after the merge. This is used when loading models or combining multiple scene files ([WickedEngine/wiScene.cpp:500-650]()).

**Scene::Instantiate(Scene& prefab, bool attached)**

Creates a copy of the `prefab` scene and merges it into the current scene. If `attached` is true, all prefab entities are parented to a newly created root entity, allowing the entire prefab to be manipulated as a single unit. Returns the root entity or `INVALID_ENTITY` ([WickedEngine/wiScene.cpp:650-800]()).

The instantiation process:
1. Creates `EntitySerializer` for ID remapping
2. Serializes prefab to temporary archive
3. Deserializes archive into current scene with new entity IDs
4. Optionally creates root entity and attaches all instantiated entities

```mermaid
graph LR
    Prefab["Prefab Scene"]
    Serialize["Serialize to<br/>temporary Archive"]
    Remap["EntitySerializer<br/>generates new IDs"]
    Deserialize["Deserialize into<br/>target Scene"]
    Attach["Optional: attach all<br/>to root entity"]
    
    Prefab --> Serialize
    Serialize --> Remap
    Remap --> Deserialize
    Deserialize --> Attach
```

Sources: [WickedEngine/wiScene.cpp:500-800](), [WickedEngine/wiScene.h:326-336]()

---

## Acceleration Structures

The Scene maintains acceleration structures for ray tracing and collision detection:

| Structure | Type | Purpose |
|-----------|------|---------|
| `TLAS` | `RaytracingAccelerationStructure` | Hardware-accelerated ray tracing (GPU) |
| `BVH` | `wi::GPUBVH` | Software BVH for non-RT-capable GPUs |
| `collider_bvh` | `wi::BVH` | CPU-side BVH for physics collision queries |
| `bounds` | `AABB` | Overall scene bounding box |

The `SetAccelerationStructureUpdateRequested()` flag triggers TLAS/BVH rebuilds during the next update. This happens automatically when:
- Objects are added/removed
- Transforms change significantly
- Lightmap rendering is requested

**Acceleration Structure Update**

```mermaid
graph TB
    Trigger["Trigger Conditions:<br/>Objects added/removed<br/>Transforms changed<br/>IsLightmapUpdateRequested()"]
    
    SetFlag["SetAccelerationStructureUpdateRequested(true)<br/>acceleration_structure_update_requested"]
    
    CheckFlag["if (IsAccelerationStructureUpdateRequested())"]
    
    CheckRT["device->CheckCapability(<br/>RAYTRACING)"]
    
    TLASPath["Hardware RT Path:<br/>Allocate TLAS_instancesUpload buffer<br/>Zero out invalid instances<br/>WriteTopLevelAccelerationStructureInstance()"]
    
    TLASCreate["if TLAS.desc.top_level.count < instanceArraySize:<br/>Create larger TLAS<br/>Create instance_buffer"]
    
    BVHPath["Software BVH Path:<br/>BVH.Update(*this)<br/>Build CPU-side spatial hierarchy"]
    
    RendererUpdate["Renderer fills TLAS instances:<br/>UpdateRaytracingAccelerationStructures()<br/>Builds GPU TLAS from instances"]
    
    ColliderBVH["collider_bvh update:<br/>Built from collider_count_cpu<br/>aabb_colliders_cpu<br/>Used for physics queries"]
    
    Trigger --> SetFlag
    SetFlag --> CheckFlag
    CheckFlag --> CheckRT
    CheckRT -->|true| TLASPath
    CheckRT -->|false| BVHPath
    TLASPath --> TLASCreate
    TLASPath --> RendererUpdate
    BVHPath --> ColliderBVH
```

The TLAS (Top-Level Acceleration Structure) is used for hardware-accelerated ray tracing, while the software BVH (`wi::GPUBVH`) provides a fallback for non-RT-capable GPUs. The `collider_bvh` is a separate CPU-side BVH used for physics collision queries, built from `aabb_colliders_cpu` array during `CountCPUandGPUColliders()` workload.

Sources: [WickedEngine/wiScene.cpp:437-471](), [WickedEngine/wiScene.cpp:67-69](), [WickedEngine/wiScene.h:83-89](), [WickedEngine/wiScene.h:281-283]()

---

## Streaming and Resource Management

The Scene integrates with the resource manager for texture streaming. Material components request texture resolutions based on rendering requirements, which are accumulated in `textureStreamingFeedbackBuffer` and processed by the resource manager.

**Texture Streaming Flow**

```mermaid
graph TB
    Allocate["Scene::Update() allocates:<br/>textureStreamingFeedbackBuffer (UAV)<br/>textureStreamingFeedbackBuffer_readback[]<br/>Size = materialArraySize * sizeof(uint32_t)"]
    
    Shader["shaderscene.texturestreamingbuffer<br/>= descriptor index of UAV"]
    
    Rendering["GPU Rendering:<br/>Shaders write desired mip level<br/>to textureStreamingFeedbackBuffer[materialIndex]"]
    
    CopyBack["Renderer copies:<br/>textureStreamingFeedbackBuffer<br/>-> textureStreamingFeedbackBuffer_readback"]
    
    Map["Scene maps:<br/>textureStreamingFeedbackMapped = <br/>readback[cpu_gpu_mapped_resource_index].mapped_data"]
    
    Process["MaterialComponent::CreateRenderData():<br/>Reads textureStreamingFeedbackMapped<br/>Calls wi::resourcemanager::StreamingRequestResolution()"]
    
    StreamReq["wi::resourcemanager loads/unloads mips:<br/>Adjusts lod_clamp<br/>Updates sparse residency"]
    
    Allocate --> Shader
    Shader --> Rendering
    Rendering --> CopyBack
    CopyBack --> Map
    Map --> Process
    Process --> StreamReq
```

The Scene allocates `textureStreamingFeedbackBuffer` as a UAV buffer sized for `materialArraySize`, along with readback buffers for CPU access. During rendering, shaders write per-material feedback indicating desired mip levels. The renderer copies this to readback buffers, which the Scene maps for CPU reading. `MaterialComponent::CreateRenderData()` processes this feedback by calling `wi::resourcemanager::StreamingRequestResolution()` to adjust texture LOD levels ([WickedEngine/wiScene.cpp:151-171](), [WickedEngine/wiScene.cpp:855]()).

Sources: [WickedEngine/wiScene.cpp:151-171](), [WickedEngine/wiScene.cpp:855](), [WickedEngine/wiScene.h:140-142]()

---

## Component Type Overview

The Scene supports 40+ component types organized by functionality. Each component type is registered with the `ComponentLibrary` and has a dedicated manager. Key categories include:

**Core Components**
- `NameComponent`: String identifier for entities
- `LayerComponent`: Layer mask for visibility filtering
- `TransformComponent`: Position, rotation, scale (local and world)
- `HierarchyComponent`: Parent entity reference

**Rendering Components**
- `MaterialComponent`: Surface appearance (colors, textures, PBR properties)
- `MeshComponent`: Geometry data (vertices, indices, subsets)
- `ObjectComponent`: Mesh instance with render flags
- `ImpostorComponent`: Billboard impostor settings
- `DecalComponent`: Decal projection parameters

**Lighting and Environment**
- `LightComponent`: Point, spot, directional, or area lights
- `CameraComponent`: View and projection parameters
- `EnvironmentProbeComponent`: Reflection probe settings
- `WeatherComponent`: Atmosphere, fog, and weather effects

**Animation and Deformation**
- `AnimationComponent`: Skeletal animation data
- `AnimationDataComponent`: Keyframe data
- `ArmatureComponent`: Bone hierarchy
- `MorphTargetComponent`: Blend shape data (in `MeshComponent`)

**Physics and Simulation**
- `RigidBodyPhysicsComponent`: Rigid body dynamics
- `SoftBodyPhysicsComponent`: Deformable mesh physics
- `ColliderComponent`: Collision shapes
- `ForceFieldComponent`: Force fields affecting particles
- `SpringComponent`: Spring physics constraint

**Particles and Effects**
- `EmittedParticleSystem`: GPU particle system
- `HairParticleSystem`: Hair/fur rendering

**Miscellaneous**
- `SoundComponent`: 3D audio source
- `VideoComponent`: Video playback
- `ScriptComponent`: Lua script attachment
- `MetadataComponent`: User-defined key-value data
- `CharacterComponent`: Character controller
- `HumanoidComponent`: Humanoid rig mapping
- `InverseKinematicsComponent`: IK solver
- `ExpressionComponent`: Facial expressions

For detailed information on each component type, see [Component Types](#2.3).

Sources: [WickedEngine/wiScene.h:28-66](), [WickedEngine/wiScene_Components.h:1-1500]()

---

