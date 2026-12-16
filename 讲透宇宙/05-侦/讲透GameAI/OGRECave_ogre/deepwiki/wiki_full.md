# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AUTHORS
- BuildingOgre.md
- CMake/ConfigureBuild.cmake
- CMake/Dependencies.cmake
- CMake/InstallResources.cmake
- CMake/Templates/OgreBuildSettings.h.in
- CMake/Templates/OgreComponents.h.in
- CMake/Templates/plugins.cfg.in
- CMake/Templates/samples.cfg.in
- CMake/Utils/OgreConfigTargets.cmake
- CMakeLists.txt
- Components/Bites/CMakeLists.txt
- Components/Bites/src/OgreStaticPluginLoader.cpp
- Docs/1.10-Notes.md
- Docs/1.11-Notes.md
- Docs/1.12-Notes.md
- Docs/ChangeLog.md
- Docs/CodingStandards.md
- Docs/License.md
- Docs/src/apimainpage.md
- Docs/src/images/cc_licensebutton.png
- OgreMain/CMakeLists.txt
- OgreMain/include/OgreConfig.h
- OgreMain/include/OgrePrerequisites.h
- OgreMain/include/OgreStdHeaders.h
- OgreMain/include/OgreString.h
- OgreMain/include/OgreStringConverter.h
- OgreMain/src/OgreString.cpp
- OgreMain/src/OgreStringConverter.cpp
- Other/screenshots/bullet.webp
- Other/screenshots/bumpmap.webp
- Other/screenshots/compositor.jpg
- Other/screenshots/imgui.jpg
- Other/screenshots/particle.jpg
- Other/screenshots/pbr.webp
- Other/screenshots/shadows.jpg
- Other/screenshots/skeletal.jpg
- Other/screenshots/terrain.jpg
- Other/screenshots/volume.jpg
- PlugIns/CMakeLists.txt
- README.md
- Samples/Browser/CMakeLists.txt
- Samples/CMakeLists.txt
- Tests/Media/Earth-Color10x6.astc
- Tests/Media/Texture.pkm
- Tools/LightwaveConverter/Readme.md
- Tools/LightwaveConverter/include/lwo.h
- Tools/LightwaveConverter/include/lwo2mesh.h
- Tools/LightwaveConverter/src/main.cpp
- Tools/Readme.md

</details>



OGRE (Object-oriented Graphics Rendering Engine) is a scene-oriented, flexible 3D rendering engine designed to abstract the complexities of 3D graphics APIs such as OpenGL, Vulkan, and Direct3D. This page provides a high-level overview of OGRE's architecture, core systems, and how they interact.

OGRE is designed around a modular, object-oriented architecture that separates scene management from rendering, allows for flexible resource management, and provides a powerful material system. This overview will help you understand the foundational concepts and components that make up the engine.

## Core Engine Architecture

```mermaid
graph TD
    Root["Root System
    Ogre::Root"]
    
    RenderSys["Render Systems
    Ogre::RenderSystem"]
    
    SceneMgr["Scene Management
    Ogre::SceneManager"]
    
    ResourceMgr["Resource Management
    Ogre::ResourceGroupManager"]
    
    WorkQueue["Work Queue
    Ogre::DefaultWorkQueue"]
    
    MaterialSys["Material System
    Ogre::MaterialManager"]
    
    Root --> RenderSys
    Root --> SceneMgr
    Root --> ResourceMgr
    Root --> WorkQueue
    
    ResourceMgr --> MaterialSys
    
    SceneMgr --> RenderSys
    MaterialSys --> RenderSys
```

Sources: [OgreMain/include/OgreRoot.h:59-145](), [OgreMain/src/OgreRoot.cpp:98-237](), [OgreMain/include/OgrePrerequisites.h:81-287]().

## The Root System

The `Ogre::Root` class serves as the entry point and central manager for OGRE. It is implemented as a singleton, meaning there is only one instance throughout the application. The Root system:

- Initializes the rendering system via `Root::initialise` [OgreMain/src/OgreRoot.cpp:519-546]().
- Manages scene managers through the `SceneManagerEnumerator`.
- Controls the rendering loop with `Root::renderOneFrame` or `Root::startRendering`.
- Provides access to resource managers and the `Ogre::WorkQueue`.

```mermaid
classDiagram
    class Root {
        -RenderSystem* mActiveRenderer
        -SceneManagerEnumerator* mSceneManagerEnum
        -WorkQueue* mWorkQueue
        -ResourceGroupManager* mResourceGroupManager
        +Root(pluginFileName, configFileName, logFileName)
        +initialise(autoCreateWindow, windowTitle) RenderWindow*
        +createRenderWindow(desc) RenderWindow*
        +renderOneFrame() bool
        +startRendering() void
        +getWorkQueue() WorkQueue*
        +getSceneManager(name) SceneManager*
        +createSceneManager(typeName, instanceName) SceneManager*
    }
```

Sources: [OgreMain/include/OgreRoot.h:211-235](), [OgreMain/src/OgreRoot.cpp:98-237](), [OgreMain/src/OgreRoot.cpp:519-546]().

## Scene Management

The scene management system organizes all objects in the 3D scene. It uses a hierarchical tree structure of `Ogre::SceneNode` objects to organize objects spatially.

```mermaid
graph TD
    SceneMgr["SceneManager
    Ogre::SceneManager"]
    RootNode["Root Scene Node
    Ogre::SceneNode"]
    
    SceneMgr --> RootNode
    
    RootNode --> Node1["Scene Node"]
    RootNode --> Node2["Scene Node"]
    Node1 --> Node1_1["Scene Node"]
    Node1 --> Entity1["Entity
    Ogre::Entity"]
    Node1_1 --> Light["Light
    Ogre::Light"]
    Node2 --> Camera["Camera
    Ogre::Camera"]
```

### Scene Nodes

Scene nodes (`Ogre::Node` and `Ogre::SceneNode`) form the backbone of OGRE's scene graph. They store transformations and act as attachment points for `Ogre::MovableObject` types like Entities, Lights, and Cameras.

```mermaid
classDiagram
    class Node {
        -Node* mParent
        -Vector3 mPosition
        -Quaternion mOrientation
        -Vector3 mScale
        +setPosition(Vector3)
        +setOrientation(Quaternion)
        +setScale(Vector3)
        +translate(Vector3, TransformSpace)
        +rotate(Quaternion, TransformSpace)
        +createChild() Node*
    }
    
    class SceneNode {
        -SceneManager* mCreator
        +attachObject(MovableObject*)
        +detachObject(MovableObject*)
        +createChildSceneNode() SceneNode*
        +_findVisibleObjects(Camera*, RenderQueue*)
    }
    
    Node <|-- SceneNode
```

Sources: [OgreMain/include/OgreNode.h:57-96](), [OgreMain/src/OgreNode.cpp:30-59](), [OgreMain/include/OgreSceneNode.h:60-127](), [OgreMain/src/OgreSceneNode.cpp:32-47]().

## Rendering Pipeline

OGRE's rendering pipeline transforms scene data into rendered images through a series of stages:

```mermaid
flowchart TD
    App["Application"]
    Root["Ogre::Root"]
    SceneMgr["Ogre::SceneManager"]
    RenderQueue["Ogre::RenderQueue"]
    RenderSystem["Ogre::RenderSystem"]
    
    App -->|"renderOneFrame()"| Root
    Root -->|"_updateAllRenderTargets()"| SceneMgr
    SceneMgr -->|"_findVisibleObjects()"| SceneMgr
    SceneMgr -->|"_updateRenderQueue()"| RenderQueue
    RenderQueue -->|"by material/priority"| RenderSystem
    
    RenderSystem -->|"issue draw calls"| GPU["GPU"]
```

Sources: [OgreMain/src/OgreRoot.cpp:779-788](), [OgreMain/include/OgreRoot.h:503-512](), [OgreMain/src/OgreSceneNode.cpp:227-254]().

## Resource Management

OGRE provides a comprehensive resource management system handling textures, meshes, and materials.

```mermaid
classDiagram
    class Resource {
        -ResourceManager* mCreator
        -LoadingState mLoadingState
        +load()
        +unload()
    }
    
    class ResourceManager {
        +createOrRetrieve(name, group) ResourcePtr
        +load(name, group) ResourcePtr
    }
    
    class ResourceGroupManager {
        +initialiseResourceGroup(name)
        +loadResourceGroup(name)
    }
    
    ResourceManager --> Resource : manages
    ResourceGroupManager --> ResourceManager : organizes
```

Sources: [OgreMain/include/OgreResource.h:50-67](), [OgreMain/src/OgreResource.cpp:33-59](), [OgreMain/include/OgreResourceBackgroundQueue.h:49-56]().

## Work Queue System

OGRE implements a work queue system for background processing tasks, such as loading resources asynchronously.

```mermaid
classDiagram
    class WorkQueue {
        +addTask(function) void
        +addMainThreadTask(function) void
        +startup(forceRestart) void
        +shutdown() void
    }
    
    class DefaultWorkQueueBase {
        -mWorkerThreadCount: size_t
        -mTasks: deque
        +_threadMain() void
    }
    
    WorkQueue <|-- DefaultWorkQueueBase
```

Sources: [OgreMain/include/OgreWorkQueue.h:50-72](), [OgreMain/src/OgreWorkQueue.cpp:33-38]().

## Material System

The material system controls the appearance of rendered objects through a hierarchy of `Ogre::Material`, `Ogre::Technique`, and `Ogre::Pass`.

```mermaid
classDiagram
    class Material {
        -TechniqueList mTechniques
        +getBestTechnique() Technique*
    }
    
    class Technique {
        -PassList mPasses
        +createPass() Pass*
    }
    
    class Pass {
        -TextureUnitStateList mTextureUnitStates
        +setAmbient()
        +createTextureUnitState() TextureUnitState*
    }
    
    Material "1" *-- "1..*" Technique
    Technique "1" *-- "1..*" Pass
```

Sources: [OgreMain/include/OgrePrerequisites.h:162-189](), [OgreMain/include/OgreStringConverter.h:61-75]().

## String Handling and Utilities

OGRE provides utility classes for string manipulation and conversion:

1. **Ogre::StringUtil**: Provides string manipulation like `trim()`, `split()`, and `toLowerCase()`.
2. **Ogre::StringConverter**: Converts between strings and OGRE types like `Vector3` or `Quaternion`.

Sources: [OgreMain/include/OgreString.h:49-67](), [OgreMain/src/OgreString.cpp:41-71](), [OgreMain/include/OgreStringConverter.h:76-99](), [OgreMain/src/OgreStringConverter.cpp:84-109]().

## Build System and Platforms

OGRE uses a CMake-based build system [CMakeLists.txt:10-15]() that supports a wide range of platforms including Windows, Linux, macOS, Android, iOS, and Emscripten [OgreMain/CMakeLists.txt:43-73]().

Key configuration options:
- **OGRE_STATIC**: Build as static libraries [CMake/ConfigureBuild.cmake:28-32]().
- **OGRE_BUILD_RENDERSYSTEM_* **: Select which graphics APIs to include (D3D11, GL3Plus, Vulkan, etc.) [CMake/InstallResources.cmake:86-112]().
- **OGRE_CONFIG_THREADS**: Enable multithreading support [CMake/ConfigureBuild.cmake:36-61]().

Sources: [CMakeLists.txt:10-66](), [OgreMain/CMakeLists.txt:43-73](), [CMake/ConfigureBuild.cmake:16-115]().

## Conclusion

OGRE provides a comprehensive, object-oriented 3D rendering engine with a flexible architecture. The modular design separates concerns such as scene management, rendering, and resource handling into distinct components that work together through well-defined interfaces.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/tutorials/background-resource.md
- Media/Main/Shadow.material
- OgreMain/include/OgreAny.h
- OgreMain/include/OgreAxisAlignedBox.h
- OgreMain/include/OgreDeprecated.h
- OgreMain/include/OgreEntity.h
- OgreMain/include/OgreManualObject.h
- OgreMain/include/OgreMemoryAllocatorConfig.h
- OgreMain/include/OgreMovableObject.h
- OgreMain/include/OgreResource.h
- OgreMain/include/OgreResourceBackgroundQueue.h
- OgreMain/include/OgreRoot.h
- OgreMain/include/OgreSceneManager.h
- OgreMain/include/OgreShadowCaster.h
- OgreMain/include/OgreSharedPtr.h
- OgreMain/include/OgreStaticGeometry.h
- OgreMain/include/OgreSubEntity.h
- OgreMain/include/OgreWorkQueue.h
- OgreMain/src/OgreEntity.cpp
- OgreMain/src/OgreManualObject.cpp
- OgreMain/src/OgreMovableObject.cpp
- OgreMain/src/OgreResource.cpp
- OgreMain/src/OgreResourceBackgroundQueue.cpp
- OgreMain/src/OgreRoot.cpp
- OgreMain/src/OgreSceneManager.cpp
- OgreMain/src/OgreSceneManagerEnumerator.cpp
- OgreMain/src/OgreShadowCaster.cpp
- OgreMain/src/OgreShadowTextureManager.cpp
- OgreMain/src/OgreShadowTextureManager.h
- OgreMain/src/OgreShadowVolumeExtrudeProgram.cpp
- OgreMain/src/OgreShadowVolumeExtrudeProgram.h
- OgreMain/src/OgreStaticGeometry.cpp
- OgreMain/src/OgreStencilShadowRenderer.cpp
- OgreMain/src/OgreSubEntity.cpp
- OgreMain/src/OgreTextureShadowRenderer.cpp
- OgreMain/src/OgreWorkQueue.cpp
- PlugIns/OctreeSceneManager/include/OgreOctreeSceneManager.h
- PlugIns/OctreeSceneManager/src/OgreOctreeSceneManager.cpp
- PlugIns/PCZSceneManager/include/OgrePCZSceneManager.h
- PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp

</details>



This page explains the fundamental architectural components of the OGRE (Object-oriented Graphics Rendering Engine) and how they interact with each other. The core architecture provides the foundation for all rendering, scene management, and resource handling in the engine.

For details on specific subsystems, refer to the following pages:
- Root System initialization and management: [Root System](#2.1)
- Scene graph structure and scene management: [Scene Management](#2.2)
- Entity representation and mesh handling: [Entity and Mesh System](#2.3)
- Resource management and lifecycle: [Resource Management](#2.4)
- Math and core utility library: [Math and Utility Library](#2.5)
- Different rendering systems implementations: [Rendering Systems](#3)
- Material definition and management: [Material System](#4)

## Overview

OGRE's architecture follows a modular design with clear separation of concerns between rendering, scene management, and resource handling. At the core is the `Root` object, which serves as the primary entry point and manager for all subsystems. The architecture is designed to be extensible, with abstract interfaces allowing for multiple concrete implementations (such as different scene managers or rendering APIs).

The diagram below illustrates the high-level architecture and key relationships between major systems:

```mermaid
classDiagram
    class Root {
        +initialize()
        +createSceneManager()
        +getSceneManager()
        +getRenderSystem()
        +setRenderSystem()
        +renderOneFrame()
        +_fireFrameStarted()
        +_fireFrameRenderingQueued()
        +_fireFrameEnded()
    }
    
    class SceneManager {
        +createCamera()
        +createLight()
        +createEntity()
        +createSceneNode()
        +getRootSceneNode()
        +_renderScene()
        +_updateRenderQueue()
    }
    
    class RenderSystem {
        +_renderQueueGroupObjects()
        +_setWorldMatrix()
        +_setViewMatrix()
        +_setProjectionMatrix()
        +_setTexture()
        +_setCullingMode()
    }
    
    class ResourceManager {
        +load()
        +unload()
        +create()
        +remove()
    }
    
    class MeshManager {
        +createManual()
        +load()
        +unload()
    }
    
    class MaterialManager {
        +create()
        +getByName()
        +load()
        +getDefaultMaterial()
    }
    
    class SceneNode {
        +attachObject()
        +createChildSceneNode()
        +setPosition()
        +setOrientation()
        +setScale()
        +_update()
    }
    
    class Entity {
        +setMaterial()
        +getMesh()
        +getSubEntity()
        +getAnimationState()
    }
    
    class Mesh {
        +createSubMesh()
        +_setBounds()
        +getSubMesh()
        +hasSkeleton()
    }
    
    class SubEntity {
        +setMaterial()
        +getSubMesh()
    }
    
    class SubMesh {
        +setMaterialName()
        +_getRenderOperation()
    }
    
    Root --> SceneManager : "manages via SceneManagerEnumerator"
    Root --> RenderSystem : "selects/configures"
    SceneManager --> SceneNode : "creates/manages"
    SceneManager --> Entity : "creates/manages"
    Entity --> Mesh : "references"
    Entity --> SubEntity : "contains"
    SubEntity --> SubMesh : "references"
    SceneNode --> Entity : "attaches"
    Root --> ResourceManager : "manages"
    ResourceManager <|-- MeshManager
    ResourceManager <|-- MaterialManager
```

Sources:
- [OgreMain/src/OgreRoot.cpp:98-170]()
- [OgreMain/include/OgreRoot.h:73-132]()
- [OgreMain/src/OgreSceneManager.cpp:56-115]()
- [OgreMain/src/OgreEntity.cpp:75-127]()
- [OgreMain/src/OgreSubEntity.cpp:32-46]()

## Root System

The `Root` class is the central hub of the OGRE engine. It manages the lifecycle of all major managers and provides the main entry point for the application loop. Upon instantiation, it initializes core managers including the `LogManager`, `DynLibManager`, `ArchiveManager`, and `ResourceGroupManager` [OgreMain/src/OgreRoot.cpp:123-142]().

For details, see [Root System](#2.1).

```mermaid
flowchart TD
    Root["Root
    (Ogre::Root)"]
    
    RenderSys["RenderSystem
    (Ogre::RenderSystem)"]
    
    SceneMgr["SceneManager
    (Ogre::SceneManager)"]
    
    ResMgr["ResourceManagers
    (Ogre::MeshManager, Ogre::MaterialManager)"]
    
    PluginMgr["Plugin System
    (Ogre::Plugin)"]
    
    WorkQueue["WorkQueue
    (Ogre::DefaultWorkQueue)"]
    
    Root --> RenderSys
    Root --> SceneMgr
    Root --> ResMgr
    Root --> PluginMgr
    Root --> WorkQueue
    
    subgraph "Initialization Sequence"
        Init1["1. Root::Root()"]
        Init2["2. Root::loadPlugins()"]
        Init3["3. Root::setRenderSystem()"]
        Init4["4. Root::initialise()"]
        Init5["5. Root::createRenderWindow()"]
        Init6["6. Root::createSceneManager()"]
        Init7["7. Root::renderOneFrame()"]
        
        Init1 --> Init2
        Init2 --> Init3
        Init3 --> Init4
        Init4 --> Init5
        Init5 --> Init6
        Init6 --> Init7
    end
```

Sources:
- [OgreMain/src/OgreRoot.cpp:98-170]()
- [OgreMain/include/OgreRoot.h:163-171]()

## Scene Management

The `SceneManager` is responsible for maintaining the structure of the 3D world. It manages a hierarchical graph of `SceneNode` objects and determines which `MovableObject` instances (like `Entity`, `Light`, or `Camera`) are visible for rendering. OGRE provides several specialized implementations, such as the `OctreeSceneManager` for large open areas and the `PCZSceneManager` for portal-based indoor/outdoor transitions [PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp:49-57]().

For details, see [Scene Management](#2.2).

Key components:
- **SceneNode**: Handles spatial transformations (position, rotation, scale) in a parent-child hierarchy.
- **RenderQueue**: Organizes visible objects into groups (e.g., `RENDER_QUEUE_BACKGROUND`, `RENDER_QUEUE_MAIN`, `RENDER_QUEUE_OVERLAY`) to optimize state changes [OgreMain/src/OgreSceneManager.cpp:126-134]().
- **Shadow Sub-systems**: Handles texture-based or stencil-based shadows via `mTextureShadowRenderer` and `mStencilShadowRenderer` [OgreMain/src/OgreSceneManager.cpp:76-78]().

Sources:
- [OgreMain/include/OgreSceneManager.h:402-450]()
- [OgreMain/src/OgreSceneManager.cpp:117-134]()
- [PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp:131-138]()

## Entity and Mesh System

The `Entity` and `Mesh` system separates the definition of geometry from its instances in the scene. A `Mesh` is a resource containing `SubMesh` components, which define the raw vertex and index data [OgreMain/src/OgreEntity.cpp:127-157](). An `Entity` is a `MovableObject` that references a `Mesh` and can be attached to a `SceneNode`.

For details, see [Entity and Mesh System](#2.3).

| Class | Role |
| :--- | :--- |
| `Mesh` | Resource defining geometry, skeletal structure, and LOD levels [OgreMain/src/OgreEntity.cpp:115-124](). |
| `Entity` | Instance of a `Mesh` in the scene, managing animation state and material overrides [OgreMain/include/OgreEntity.h:79-108](). |
| `SubEntity` | Part of an `Entity` corresponding to a `SubMesh`, allowing per-instance material changes [OgreMain/src/OgreSubEntity.cpp:32-46](). |
| `ManualObject` | Utility for creating geometry dynamically via a simple interface (e.g., `begin()`, `position()`, `end()`) [OgreMain/src/OgreManualObject.cpp:139-161](). |
| `StaticGeometry` | Optimization for grouping many static entities into a single renderable batch [OgreMain/src/OgreStaticGeometry.cpp:41-55](). |

Sources:
- [OgreMain/src/OgreEntity.cpp:38-127]()
- [OgreMain/src/OgreSubEntity.cpp:86-99]()
- [OgreMain/src/OgreManualObject.cpp:38-68]()

## Resource Management

OGRE uses a centralized resource management system to handle the loading and lifecycle of assets. The `ResourceGroupManager` coordinates multiple specialized managers like `MeshManager`, `TextureManager`, and `MaterialManager` [OgreMain/src/OgreRoot.cpp:164-167]().

For details, see [Resource Management](#2.4).

- **Resource Groups**: Assets are organized into groups (e.g., "General", "Internal") for bulk loading/unloading.
- **Background Loading**: The `ResourceBackgroundQueue` uses the `WorkQueue` to load assets on background threads to prevent frame stutters [OgreMain/src/OgreRoot.cpp:157-158]().
- **Archives**: Resources can be loaded from various sources via `Archive` factories, including `FileSystem`, `Zip`, and `EmbeddedZip` [OgreMain/src/OgreRoot.cpp:178-184]().

Sources:
- [OgreMain/src/OgreRoot.cpp:141-184]()
- [OgreMain/include/OgreWorkQueue.h:50-81]()

## Math and Utility Library

The foundation of OGRE's spatial calculations is its comprehensive math library, providing types for vectors, matrices, and quaternions. It also includes utility classes for memory management, string manipulation, and platform abstraction.

For details, see [Math and Utility Library](#2.5).

- **Memory Allocation**: OGRE uses a categorized memory allocation system (e.g., `MEMCATEGORY_GEOMETRY`, `MEMCATEGORY_ANIMATION`) to track usage [OgreMain/src/OgreManualObject.cpp:72-73]().
- **Threading**: Platform-independent threading primitives and the `WorkQueue` system for task-based parallelism [OgreMain/include/OgreWorkQueue.h:82-121]().

Sources:
- [OgreMain/include/OgreWorkQueue.h:82-121]()
- [OgreMain/src/OgreManualObject.cpp:70-78]()

---

# Page: Root System

# Root System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/tutorials/background-resource.md
- OgreMain/include/OgreAlignedAllocator.h
- OgreMain/include/OgreAny.h
- OgreMain/include/OgreAxisAlignedBox.h
- OgreMain/include/OgreBitwise.h
- OgreMain/include/OgreConfigDialog.h
- OgreMain/include/OgreDeprecated.h
- OgreMain/include/OgreDynLib.h
- OgreMain/include/OgreLog.h
- OgreMain/include/OgreLogManager.h
- OgreMain/include/OgreMemoryAllocatorConfig.h
- OgreMain/include/OgreOptimisedUtil.h
- OgreMain/include/OgrePlatform.h
- OgreMain/include/OgrePlatformInformation.h
- OgreMain/include/OgreResource.h
- OgreMain/include/OgreResourceBackgroundQueue.h
- OgreMain/include/OgreRoot.h
- OgreMain/include/OgreSharedPtr.h
- OgreMain/include/OgreTimer.h
- OgreMain/include/OgreWorkQueue.h
- OgreMain/src/OgreAlignedAllocator.cpp
- OgreMain/src/OgreDynLib.cpp
- OgreMain/src/OgreLog.cpp
- OgreMain/src/OgreLogManager.cpp
- OgreMain/src/OgreOptimisedUtil.cpp
- OgreMain/src/OgreOptimisedUtilGeneral.cpp
- OgreMain/src/OgreOptimisedUtilSSE.cpp
- OgreMain/src/OgrePlatformInformation.cpp
- OgreMain/src/OgreResource.cpp
- OgreMain/src/OgreResourceBackgroundQueue.cpp
- OgreMain/src/OgreRoot.cpp
- OgreMain/src/OgreSIMDHelper.h
- OgreMain/src/OgreTimer.cpp
- OgreMain/src/OgreWorkQueue.cpp
- OgreMain/src/SSE2NEON.h
- Tests/OgreMain/src/BitwiseTests.cpp

</details>



The Root System is the primary entry point and foundation of the OGRE engine. It serves as the central management hub that initializes the engine, provides access to all major subsystems, and coordinates the rendering process. This document explores how the `Root` class establishes the core framework that ties together rendering systems, resource management, background tasking via `WorkQueue`, and the main rendering loop.

## Overview and Purpose

The `Root` class is implemented as a singleton that serves as the gateway to all OGRE functionality. It handles engine initialization, plugin management, render system configuration, and the main rendering pipeline. An instance of `Root` must be created before any other OGRE operations are called.

```mermaid
graph TD
    subgraph "Root System (Ogre::Root)"
        Root["Root Singleton"]
        Init["Initialization"]
        Config["Configuration"]
        PluginMgmt["Plugin Management"]
        RenderLoop["Rendering Loop"]
    end
    
    Root --> Init
    Root --> Config
    Root --> PluginMgmt
    Root --> RenderLoop
    
    Init --> LogSystem["LogManager"]
    Init --> WorkQueueSystem["WorkQueue"]
    Init --> ResourceSystem["ResourceGroupManager"]
    
    Config --> RenderSystemConfig["RenderSystem Capabilities"]
    Config --> SceneConfig["SceneManagerEnumerator"]
    
    PluginMgmt --> PluginLoading["DynLibManager"]
    PluginMgmt --> PluginInitialization["Ogre::Plugin"]
    
    RenderLoop --> FrameEvents["FrameListener"]
    RenderLoop --> RenderTarget["RenderWindow Updates"]
```

Sources: [OgreMain/include/OgreRoot.h:60-72](), [OgreMain/src/OgreRoot.cpp:84-92](), [OgreMain/src/OgreRoot.cpp:98-110]()

## Initialization Sequence

When an application creates a `Root` instance, it triggers a specific initialization sequence that sets up the engine's core managers. Notably, it creates the `LogManager`, `WorkQueue`, and specialized resource managers for materials, meshes, and skeletons.

```mermaid
sequenceDiagram
    participant App as Application
    participant Root as Ogre::Root
    participant WQ as DefaultWorkQueue
    participant RGM as ResourceGroupManager
    participant SM as SceneManagerEnumerator
    
    App->>Root: Root(pluginFile, configFile, logFile)
    Root->>Root: Create LogManager
    Root->>Root: Create DynLibManager
    Root->>Root: Create ArchiveManager
    Root->>RGM: Create ResourceGroupManager
    Root->>WQ: Create DefaultWorkQueue("Root")
    Note right of WQ: threadCount clamped 1-2 by default
    Root->>SM: Create SceneManagerEnumerator
    Root->>Root: Create MeshManager, MaterialManager, SkeletonManager
    App->>Root: initialise(autoCreateWindow)
    Root->>Root: initialisePlugins()
```

Sources: [OgreMain/src/OgreRoot.cpp:98-170](), [OgreMain/src/OgreRoot.cpp:145-155](), [OgreMain/src/OgreRoot.cpp:519-546]()

## Memory Allocation Categories

OGRE uses a categorized memory allocation system to track and optimize memory usage. The `MemoryCategory` enum defines the purpose of various allocations, which the `Root` class inherits via `RootAlloc`.

| Category | Description | Code Entity |
| :--- | :--- | :--- |
| `MEMCATEGORY_GENERAL` | General purpose allocations | `GeneralAllocatedObject` |
| `MEMCATEGORY_GEOMETRY` | Geometry held in main memory | `VertexDataAlloc`, `IndexDataAlloc` |
| `MEMCATEGORY_ANIMATION` | Tracks, bone matrices | `AnimationAlloc` |
| `MEMCATEGORY_SCENE_CONTROL` | Nodes and scene graph control data | `NodeAlloc`, `SceneMgtAlloc` |
| `MEMCATEGORY_SCENE_OBJECTS` | Scene object instances | `MovableAlloc`, `FXAlloc` |
| `MEMCATEGORY_RESOURCE` | Textures, Meshes, and other assets | `ResourceAlloc` |
| `MEMCATEGORY_RENDERSYS` | GPU-related structures | `RenderSysAlloc`, `BufferAlloc` |

Sources: [OgreMain/include/OgreMemoryAllocatorConfig.h:52-74](), [OgreMain/include/OgreMemoryAllocatorConfig.h:112-156](), [OgreMain/include/OgreRoot.h:73-74]()

## Background Loading and WorkQueue

The `Root` system provides infrastructure for asynchronous processing through the `WorkQueue`. This is primarily utilized by the `ResourceBackgroundQueue` to load assets without stalling the main rendering thread.

### WorkQueue Architecture
The `WorkQueue` distinguishes between:
1.  **Background Tasks**: Processed by worker threads (added via `addTask`).
2.  **Main Thread Tasks**: Processed by the main thread during `renderOneFrame` (added via `addMainThreadTask`).

```mermaid
graph TD
    Root["Ogre::Root"]
    WQ["WorkQueue Interface"]
    DWQ["DefaultWorkQueue"]
    RBQ["ResourceBackgroundQueue"]
    WT["Worker Threads"]
    
    Root -- "owns" --> WQ
    WQ <|-- DWQ
    Root -- "owns" --> RBQ
    RBQ -- "submits tasks" --> DWQ
    
    DWQ -- "dispatches to" --> WT
    WT -- "executes" --> Task["Background Loading Task"]
    Task -- "calls" --> Res["Resource::prepare()"]
    
    DWQ -- "queues for main thread" --> MTQ["mMainThreadTasks"]
    Root -- "renderOneFrame() calls" --> DWQ_PMTT["processMainThreadTasks()"]
    DWQ_PMTT -- "flushes" --> MTQ
```

Sources: [OgreMain/include/OgreWorkQueue.h:50-81](), [OgreMain/src/OgreWorkQueue.cpp:95-117](), [OgreMain/src/OgreWorkQueue.cpp:160-184](), [OgreMain/src/OgreRoot.cpp:145-155]()

## Rendering Loop and Frame Events

`Root` manages the heartbeat of the engine through `renderOneFrame()`. This function coordinates frame listeners and render target updates.

### The Rendering Cycle
1.  **Frame Started**: `_fireFrameStarted()` notifies listeners.
2.  **Update**: `_updateAllRenderTargets()` triggers the `RenderSystem` to draw.
3.  **Frame Queued**: `_fireFrameRenderingQueued()` occurs after commands are sent but before buffers swap.
4.  **Frame Ended**: `_fireFrameEnded()` triggers post-render cleanup and processes `WorkQueue` main thread tasks.

```mermaid
flowchart TD
    Start["Root::renderOneFrame()"] --> ListenStart["_fireFrameStarted()"]
    ListenStart --> UpdateRT["_updateAllRenderTargets()"]
    UpdateRT --> ListenQueued["_fireFrameRenderingQueued()"]
    ListenQueued --> ListenEnd["_fireFrameEnded()"]
    ListenEnd --> WQTasks["WorkQueue::processMainThreadTasks()"]
    WQTasks --> End["Frame Complete"]
```

Sources: [OgreMain/src/OgreRoot.cpp:759-808](), [OgreMain/include/OgreRoot.h:468-512](), [OgreMain/src/OgreWorkQueue.cpp:33-38]()

## Plugin and RenderSystem Management

`Root` acts as a registry for `RenderSystem` implementations and `Plugin` instances. Plugins can be loaded dynamically via `DynLibManager`.

*   **RenderSystem**: Root maintains a `RenderSystemList` and an `mActiveRenderer`. Only one `RenderSystem` can be active at a time.
*   **Plugins**: Plugins provide concrete implementations of `SceneManager`, `RenderSystem`, or `Codec`. They are registered via `Root::installPlugin()`.

Sources: [OgreMain/include/OgreRoot.h:83-84](), [OgreMain/include/OgreRoot.h:145-147](), [OgreMain/src/OgreRoot.cpp:842-938]()

## Key System Classes

| Class | Responsibility | Source |
| :--- | :--- | :--- |
| `Ogre::Root` | Primary entry point and singleton. | [OgreMain/include/OgreRoot.h:73]() |
| `Ogre::WorkQueue` | Task-based background processing. | [OgreMain/include/OgreWorkQueue.h:82]() |
| `Ogre::ResourceGroupManager` | Hub for asset lifecycle and group management. | [OgreMain/src/OgreRoot.cpp:142]() |
| `Ogre::LogManager` | Centralized logging system. | [OgreMain/src/OgreRoot.cpp:123-138]() |
| `Ogre::Timer` | High-resolution timing for frame delta calculation. | [OgreMain/src/OgreRoot.cpp:168]() |

Sources: [OgreMain/src/OgreRoot.cpp:123-170]()

---

# Page: Scene Management

# Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Overlay/include/OgreOverlayProfileSessionListener.h
- Components/Overlay/src/OgreOverlayProfileSessionListener.cpp
- Media/Main/Shadow.material
- OgreMain/include/OgreCamera.h
- OgreMain/include/OgreDefaultDebugDrawer.h
- OgreMain/include/OgreFrustum.h
- OgreMain/include/OgreLight.h
- OgreMain/include/OgreNode.h
- OgreMain/include/OgreProfiler.h
- OgreMain/include/OgreRenderQueue.h
- OgreMain/include/OgreRenderQueueSortingGrouping.h
- OgreMain/include/OgreRenderable.h
- OgreMain/include/OgreSceneManager.h
- OgreMain/include/OgreSceneNode.h
- OgreMain/include/OgreShadowCameraSetup.h
- OgreMain/include/OgreShadowCameraSetupFocused.h
- OgreMain/include/OgreShadowCameraSetupLiSPSM.h
- OgreMain/include/OgreShadowCameraSetupPSSM.h
- OgreMain/include/OgreShadowCameraSetupPlaneOptimal.h
- OgreMain/include/OgreSimpleRenderable.h
- OgreMain/src/OgreCamera.cpp
- OgreMain/src/OgreDefaultDebugDrawer.cpp
- OgreMain/src/OgreFrustum.cpp
- OgreMain/src/OgreLight.cpp
- OgreMain/src/OgreNode.cpp
- OgreMain/src/OgreProfiler.cpp
- OgreMain/src/OgreRenderQueue.cpp
- OgreMain/src/OgreRenderQueueSortingGrouping.cpp
- OgreMain/src/OgreSceneManager.cpp
- OgreMain/src/OgreSceneManagerEnumerator.cpp
- OgreMain/src/OgreSceneNode.cpp
- OgreMain/src/OgreShadowCameraSetup.cpp
- OgreMain/src/OgreShadowCameraSetupFocused.cpp
- OgreMain/src/OgreShadowCameraSetupLiSPSM.cpp
- OgreMain/src/OgreShadowCameraSetupPSSM.cpp
- OgreMain/src/OgreShadowCameraSetupPlaneOptimal.cpp
- OgreMain/src/OgreShadowTextureManager.cpp
- OgreMain/src/OgreShadowTextureManager.h
- OgreMain/src/OgreShadowVolumeExtrudeProgram.cpp
- OgreMain/src/OgreShadowVolumeExtrudeProgram.h
- OgreMain/src/OgreSimpleRenderable.cpp
- OgreMain/src/OgreSkyRenderer.cpp
- OgreMain/src/OgreStencilShadowRenderer.cpp
- OgreMain/src/OgreTextureShadowRenderer.cpp
- PlugIns/BSPSceneManager/include/OgreBspLevel.h
- PlugIns/BSPSceneManager/include/OgreBspNode.h
- PlugIns/BSPSceneManager/include/OgreBspSceneManager.h
- PlugIns/BSPSceneManager/include/OgreBspSceneManagerPlugin.h
- PlugIns/BSPSceneManager/include/OgreQuake3Level.h
- PlugIns/BSPSceneManager/include/OgreQuake3Shader.h
- PlugIns/BSPSceneManager/include/OgreQuake3ShaderManager.h
- PlugIns/BSPSceneManager/src/OgreBspLevel.cpp
- PlugIns/BSPSceneManager/src/OgreBspSceneManager.cpp
- PlugIns/BSPSceneManager/src/OgreBspSceneManagerDll.cpp
- PlugIns/BSPSceneManager/src/OgreBspSceneManagerPlugin.cpp
- PlugIns/BSPSceneManager/src/OgreBspSceneNode.cpp
- PlugIns/BSPSceneManager/src/OgreQuake3Level.cpp
- PlugIns/BSPSceneManager/src/OgreQuake3Shader.cpp
- PlugIns/OctreeSceneManager/include/OgreOctreeSceneManager.h
- PlugIns/OctreeSceneManager/src/OgreOctreeNode.cpp
- PlugIns/OctreeSceneManager/src/OgreOctreeSceneManager.cpp
- PlugIns/PCZSceneManager/include/OgrePCZSceneManager.h
- PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp
- PlugIns/PCZSceneManager/src/OgrePCZSceneNode.cpp

</details>



## Purpose and Scope

This document describes the Scene Management system in OGRE (Object-oriented Graphics Rendering Engine), which is responsible for organizing and rendering scenes composed of 3D objects and world geometry. The Scene Manager handles scene graph organization, visibility determination, and render queue processing.

The Scene Management system serves as a core component of OGRE's architecture, providing a flexible framework for organizing spatial data and rendering it efficiently. Different `SceneManager` implementations offer specialized algorithms for various types of environments and use cases.

Sources: [OgreMain/include/OgreSceneManager.h:405-415](), [OgreMain/src/OgreSceneManager.cpp:48-53]()

## Scene Graph Structure

The scene in OGRE is organized as a hierarchical tree of `Node` and `SceneNode` objects, forming what is called a scene graph. This structure allows for efficient transformation propagation.

### Code Entity Relationship
The following diagram maps the logical scene graph to the actual classes and member variables used to maintain the hierarchy.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SN["SceneNode"]
        N["Node"]
        MO["MovableObject"]
        SM["SceneManager"]
    end

    SM -- "mSceneRoot" --> SN
    SN -- "inherits" --> N
    N -- "mChildren (ChildNodeMap)" --> N
    N -- "mParent" --> N
    SN -- "mObjectsByName (ObjectMap)" --> MO
    MO -- "mParentNode" --> SN
```
Sources: [OgreMain/include/OgreNode.h:100-102](), [OgreMain/include/OgreSceneNode.h:104-106](), [OgreMain/src/OgreSceneNode.cpp:32-43]()

Each `SceneNode` maintains:
- Position, orientation, and scale relative to its parent via the `Node` base class [OgreMain/src/OgreNode.cpp:44-46]().
- References to child nodes in `mChildren` [OgreMain/include/OgreNode.h:102]().
- References to attached `MovableObject` instances (entities, lights, cameras, etc.) [OgreMain/src/OgreSceneNode.cpp:109]().

When a parent node moves, its `needUpdate()` method is called, which marks `mNeedParentUpdate` and `mNeedChildUpdate` flags [OgreMain/src/OgreNode.cpp:55-57](). Transformations are propagated during the `_update()` call [OgreMain/src/OgreNode.cpp:153-164]().

## MovableObjects

`MovableObject` is the base class for all objects that can be attached to the scene graph and rendered.

| Type | Description | Creation Method |
| :--- | :--- | :--- |
| `Entity` | 3D mesh representation | `createEntity()` |
| `Light` | Light source (Point, Directional, Spotlight, Rect) | `createLight()` |
| `Camera` | Viewpoint for rendering; inherits from `Frustum` | `createCamera()` |
| `BillboardSet` | Collection of 2D sprites | `createBillboardSet()` |
| `ParticleSystem` | Emitters and affectors for effects | `createParticleSystem()` |
| `ManualObject` | Interface for defining geometry via code | `createManualObject()` |

Sources: [OgreMain/src/OgreSceneManager.cpp:168-186](), [OgreMain/src/OgreSceneManager.cpp:275-300](), [OgreMain/include/OgreLight.h:103-113](), [OgreMain/include/OgreCamera.h:85-86]()

## Scene Manager Implementations

OGRE uses a plugin-based architecture for specialized Scene Managers.

### OctreeSceneManager
The `OctreeSceneManager` divides space into a hierarchical octree structure. Each `Octree` node contains a bounding box and up to 8 children.
- **Visibility**: Uses `Octree::isWithin()` to quickly cull large portions of the scene [PlugIns/OctreeSceneManager/src/OgreOctreeSceneManager.cpp:531-558]().
- **Data Flow**: Objects are attached to `OctreeNode` instances which track their position within the octree [PlugIns/OctreeSceneManager/src/OgreOctreeNode.cpp:30-45]().

### PCZSceneManager (Portal-Connected Zones)
The `PCZSceneManager` manages scenes as a collection of `PCZone` objects connected by `Portal` instances.
- **Traversal**: Visibility is determined by traversing from the camera's current zone through visible portals into adjacent zones [PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp:479-500]().
- **Anti-Portals**: Supports `AntiPortal` objects to occlude visibility [PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp:210-220]().

### BSPSceneManager
Optimized for indoor environments using Binary Space Partitioning. It loads Quake3-style `.bsp` levels and uses a `BspLevel` to manage the static geometry and PVS (Potentially Visible Set) [PlugIns/BSPSceneManager/src/OgreBspSceneManager.cpp:119-150]().

## Visibility and Rendering Pipeline

Visibility determination is the process of filling the `RenderQueue` with `Renderable` objects.

```mermaid
sequenceDiagram
    participant C as Camera
    participant SM as SceneManager
    participant SN as SceneNode
    participant RQ as RenderQueue

    SM->>SM: _updateSceneGraph()
    SM->>C: _findVisibleObjects(viewport, updateQueues)
    SM->>SM: _findVisibleObjects(cam, ...)
    loop For each SceneNode
        SM->>SN: _findVisibleObjects(cam, RQ, ...)
        SN->>SN: check visibility via cam->isVisible(mWorldAABB)
        SN->>RQ: addVisibleObjects(RQ, ...)
    end
    SM->>SM: renderVisibleObjects()
```
Sources: [OgreMain/src/OgreSceneManager.cpp:925-987](), [OgreMain/src/OgreSceneNode.cpp:56-60](), [OgreMain/src/OgreCamera.cpp:83-84]()

### Render Queue
The `RenderQueue` (defined in `OgreRenderQueue.h`) groups objects to minimize API state changes.
- **Groups**: Organized by `RenderQueueGroupID` (e.g., `RENDER_QUEUE_BACKGROUND`, `RENDER_QUEUE_MAIN`, `RENDER_QUEUE_OVERLAY`) [OgreMain/include/OgreRenderQueue.h:49-75]().
- **Sorting**: Within groups, objects are sorted by material, then by distance (for transparent objects) [OgreMain/src/OgreRenderQueueSortingGrouping.cpp:410-450]().

## Shadow Sub-systems

OGRE supports both Texture and Stencil shadows, managed by specialized renderers within the `SceneManager`.

### Texture Shadows
`TextureShadowRenderer` handles rendering shadow casters into shadow textures from the perspective of the light [OgreMain/src/OgreTextureShadowRenderer.cpp:30-100]().
- **Shadow Camera Setup**: Uses classes like `FocusedShadowCameraSetup` or `PSSMShadowCameraSetup` to calculate the optimal projection for the shadow map [OgreMain/src/OgreShadowCameraSetupFocused.cpp:50-80](), [OgreMain/src/OgreShadowCameraSetupPSSM.cpp:45-70]().

### Stencil Shadows
`StencilShadowRenderer` uses shadow volumes extruded from the silhouette of the geometry [OgreMain/src/OgreSceneManager.cpp:78]().
- **Extrusion**: GPU programs like `Ogre/ShadowExtrudePointLight` are used to extrude vertices to infinity [OgreMain/src/OgreShadowVolumeExtrudeProgram.cpp:48-55]().

Sources: [OgreMain/src/OgreSceneManager.cpp:76-78](), [OgreMain/include/OgreSceneManager.h:61-80](), [OgreMain/src/OgreShadowVolumeExtrudeProgram.cpp:82-92]()

## Scene Queries

The `SceneManager` provides interfaces to query the scene without rendering.

- **RaySceneQuery**: Returns objects intersecting a `Ray` [OgreMain/include/OgreSceneQuery.h:120-150]().
- **Region Queries**: Includes `SphereSceneQuery`, `PlaneBoundedVolumeListSceneQuery`, and `AxisAlignedBoxSceneQuery` [OgreMain/include/OgreSceneQuery.h:200-300]().

Specialized managers override these to use their internal data structures (e.g., `OctreeSceneManager` uses the octree for fast ray intersection) [PlugIns/OctreeSceneManager/include/OgreOctreeSceneManager.h:131-146]().

Sources: [OgreMain/src/OgreSceneManager.cpp:1150-1200](), [PlugIns/PCZSceneManager/src/OgrePCZSceneQuery.cpp:35-50]()

---

# Page: Entity and Mesh System

# Entity and Mesh System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OgreMain/include/OgreAnimation.h
- OgreMain/include/OgreAnimationState.h
- OgreMain/include/OgreAnimationTrack.h
- OgreMain/include/OgreConfigOptionMap.h
- OgreMain/include/OgreController.h
- OgreMain/include/OgreControllerManager.h
- OgreMain/include/OgreConvexBody.h
- OgreMain/include/OgreEdgeListBuilder.h
- OgreMain/include/OgreEntity.h
- OgreMain/include/OgreInstanceBatch.h
- OgreMain/include/OgreInstanceBatchHW.h
- OgreMain/include/OgreInstanceBatchHW_VTF.h
- OgreMain/include/OgreInstanceBatchShader.h
- OgreMain/include/OgreInstanceBatchVTF.h
- OgreMain/include/OgreInstanceManager.h
- OgreMain/include/OgreInstancedEntity.h
- OgreMain/include/OgreKeyFrame.h
- OgreMain/include/OgreLodStrategy.h
- OgreMain/include/OgreManualObject.h
- OgreMain/include/OgreMesh.h
- OgreMain/include/OgreMeshSerializer.h
- OgreMain/include/OgreMovableObject.h
- OgreMain/include/OgreParticleAffectorFactory.h
- OgreMain/include/OgreParticleEmitterFactory.h
- OgreMain/include/OgrePose.h
- OgreMain/include/OgrePredefinedControllers.h
- OgreMain/include/OgreScriptLoader.h
- OgreMain/include/OgreSerializer.h
- OgreMain/include/OgreShadowCaster.h
- OgreMain/include/OgreSkeleton.h
- OgreMain/include/OgreSkeletonFileFormat.h
- OgreMain/include/OgreSkeletonInstance.h
- OgreMain/include/OgreSkeletonSerializer.h
- OgreMain/include/OgreStaticGeometry.h
- OgreMain/include/OgreSubEntity.h
- OgreMain/include/OgreSubMesh.h
- OgreMain/include/OgreTangentSpaceCalc.h
- OgreMain/include/OgreVertexIndexData.h
- OgreMain/src/OgreAnimation.cpp
- OgreMain/src/OgreAnimationState.cpp
- OgreMain/src/OgreAnimationTrack.cpp
- OgreMain/src/OgreControllerManager.cpp
- OgreMain/src/OgreConvexBody.cpp
- OgreMain/src/OgreEdgeListBuilder.cpp
- OgreMain/src/OgreEntity.cpp
- OgreMain/src/OgreInstanceBatch.cpp
- OgreMain/src/OgreInstanceBatchHW.cpp
- OgreMain/src/OgreInstanceBatchHW_VTF.cpp
- OgreMain/src/OgreInstanceBatchShader.cpp
- OgreMain/src/OgreInstanceBatchVTF.cpp
- OgreMain/src/OgreInstanceManager.cpp
- OgreMain/src/OgreInstancedEntity.cpp
- OgreMain/src/OgreKeyFrame.cpp
- OgreMain/src/OgreManualObject.cpp
- OgreMain/src/OgreMesh.cpp
- OgreMain/src/OgreMeshSerializer.cpp
- OgreMain/src/OgreMeshSerializerImpl.cpp
- OgreMain/src/OgreMeshSerializerImpl.h
- OgreMain/src/OgreMovableObject.cpp
- OgreMain/src/OgrePose.cpp
- OgreMain/src/OgrePredefinedControllers.cpp
- OgreMain/src/OgreSerializer.cpp
- OgreMain/src/OgreShadowCaster.cpp
- OgreMain/src/OgreSkeleton.cpp
- OgreMain/src/OgreSkeletonInstance.cpp
- OgreMain/src/OgreSkeletonSerializer.cpp
- OgreMain/src/OgreStaticGeometry.cpp
- OgreMain/src/OgreSubEntity.cpp
- OgreMain/src/OgreSubMesh.cpp
- OgreMain/src/OgreTangentSpaceCalc.cpp
- OgreMain/src/OgreVertexIndexData.cpp
- Tools/MeshUpgrader/src/main.cpp
- Tools/XMLConverter/docs/ogremeshxml.dtd
- Tools/XMLConverter/docs/ogreskeletonxml.dtd
- Tools/XMLConverter/include/OgreXMLMeshSerializer.h
- Tools/XMLConverter/include/OgreXMLPrerequisites.h
- Tools/XMLConverter/include/OgreXMLSkeletonSerializer.h
- Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp
- Tools/XMLConverter/src/OgreXMLSkeletonSerializer.cpp
- Tools/XMLConverter/src/main.cpp

</details>



The Entity and Mesh System is the core framework for representing 3D objects in OGRE. This system handles the creation, management, and rendering of 3D objects in the scene. It provides the foundation for representing both static and animated geometry with efficient rendering capabilities.

## Core Concepts

The system is based on a clear separation between the definition of geometry (`Mesh`) and instances of that geometry in the scene (`Entity`). This architecture allows for efficient memory usage while providing flexibility in rendering and animation.

### Code Entity Relationship Diagram
The following diagram bridges the natural language concepts of "3D Objects" to the specific classes and data structures used in the OGRE codebase.

```mermaid
graph TD
    subgraph "Scene Management (Code Entity Space)"
        SceneNode["Ogre::SceneNode"]
        Entity["Ogre::Entity"]
        SubEntity["Ogre::SubEntity"]
        AnimState["Ogre::AnimationStateSet"]
    end
    
    subgraph "Resource Management (Code Entity Space)"
        Mesh["Ogre::Mesh"]
        SubMesh["Ogre::SubMesh"]
        VertexData["Ogre::VertexData"]
        IndexData["Ogre::IndexData"]
        Skeleton["Ogre::Skeleton"]
    end
    
    SceneNode -->|"attachObject()"| Entity
    Entity -->|"mMesh (MeshPtr)"| Mesh
    Entity -->|"mSubEntityList"| SubEntity
    Entity -->|"mAnimationState"| AnimState
    
    SubEntity -->|"mSubMesh"| SubMesh
    
    Mesh -->|"mSubMeshList"| SubMesh
    Mesh -->|"sharedVertexData"| VertexData
    Mesh -->|"mSkeleton"| Skeleton
    
    SubMesh -->|"indexData"| IndexData
    SubMesh -->|"vertexData"| VertexData
```

Sources:
[OgreMain/include/OgreEntity.h:79-108]()
[OgreMain/include/OgreMesh.h:150-170]()
[OgreMain/include/OgreSubEntity.h:46-61]()
[OgreMain/include/OgreSubMesh.h:60-106]()

### Key Components:

1.  **Mesh** ([OgreMain/src/OgreMesh.cpp:43-73]()): A resource that defines the geometry. It contains `VertexData` and `IndexData`, can be divided into `SubMesh` units, and may link to a `Skeleton`.
2.  **Entity** ([OgreMain/src/OgreEntity.cpp:75-80]()): An instance of a `Mesh`. It handles animation state and is attached to a `SceneNode` for positioning.
3.  **SubMesh/SubEntity**: Parts of a mesh with different materials. `SubMesh` defines the geometry section, while `SubEntity` ([OgreMain/src/OgreSubEntity.cpp:32-47]()) is the scene-side instance that tracks material overrides.

## Mesh System

Meshes are resources managed by the `MeshManager`. They support shared vertex data across submeshes or dedicated vertex data per submesh to optimize memory or flexibility.

### Mesh Data Flow
This diagram illustrates how data flows from a serialized `.mesh` file into the hardware-ready structures.

```mermaid
graph LR
    File[".mesh Binary File"] -->|"MeshSerializer::importMesh"| Serializer["Ogre::MeshSerializerImpl"]
    Serializer -->|"readGeometry"| VData["Ogre::VertexData"]
    Serializer -->|"readSubMesh"| SMesh["Ogre::SubMesh"]
    
    VData -->|"vertexBufferBinding"| HWVBuffer["HardwareVertexBuffer"]
    SMesh -->|"indexData"| HWIBuffer["HardwareIndexBuffer"]
    
    subgraph "GPU Memory"
        HWVBuffer
        HWIBuffer
    end
```

Sources:
[OgreMain/src/OgreMeshSerializerImpl.cpp:103-128]()
[OgreMain/src/OgreMeshSerializerImpl.cpp:130-177]()
[OgreMain/src/OgreMesh.cpp:93-104]()

### Level of Detail (LOD)
Meshes support multiple LOD levels to optimize performance at distance. LODs can be manual (different mesh) or generated (simplified version of the same mesh) ([OgreMain/src/OgreEntity.cpp:128-158]()). The `LodStrategy` determines which level is active based on camera distance or pixel count ([OgreMain/src/OgreMesh.cpp:49-51]()).

## Entity and Animation

Entities manage the runtime state of a mesh, specifically skeletal and vertex animation.

### Skeletal Animation
When an `Entity` is initialized with a mesh that has a skeleton, it creates a `SkeletonInstance` ([OgreMain/src/OgreEntity.cpp:115-124]()). 
- **Software Skinning**: OGRE performs vertex blending on the CPU using `mTempSkelAnimInfo` ([OgreMain/include/OgreEntity.h:143-146]()).
- **Hardware Skinning**: Bone matrices are passed to GPU programs. `Entity` tracks these in `mBoneMatrices` ([OgreMain/src/OgreEntity.cpp:161-167]()).

### Instancing System
For high-performance rendering of many identical objects, OGRE provides `InstanceBatch` ([OgreMain/src/OgreInstanceBatch.cpp:39-60]()).
- **Techniques**: Includes `ShaderBased`, `HWInstancingBasic`, and `VTF` (Vertex Texture Fetch) ([OgreMain/src/OgreInstanceBatchVTF.cpp:40-59]()).
- **InstancedEntity**: A lightweight version of `Entity` that belongs to an `InstanceBatch` ([OgreMain/include/OgreInstancedEntity.h:50-70]()).

## Manual Object and Static Geometry

### ManualObject
The `ManualObject` class ([OgreMain/src/OgreManualObject.cpp:38-46]()) provides an interface similar to OpenGL immediate mode (begin/end) for creating geometry programmatically.
- `begin()`: Starts a new section with a material ([OgreMain/src/OgreManualObject.cpp:139-161]()).
- `position()`, `normal()`, `textureCoord()`: Define vertex attributes.
- `end()`: Finalizes the section and builds hardware buffers.
- `convertToMesh()`: Transforms the dynamic object into a reusable `Mesh` resource ([OgreMain/src/OgreManualObject.cpp:886-900]()).

### Static Geometry
`StaticGeometry` ([OgreMain/src/OgreStaticGeometry.cpp:41-55]()) is used to batch many static meshes into large regions to reduce draw calls. It divides the world into regions ([OgreMain/src/OgreStaticGeometry.cpp:146-169]()) and builds combined hardware buffers for all entities added to a region.

## Serialization and Tools

### Mesh Serialization Format
The binary `.mesh` format is handled by `MeshSerializerImpl`. It uses a chunk-based format ([OgreMain/src/OgreMeshSerializerImpl.cpp:114-128]()):
- `M_MESH`: Main mesh chunk.
- `M_GEOMETRY`: Vertex data.
- `M_SUBMESH`: Sub-mesh definitions and index data.
- `M_SKELETON_LINK`: Link to external `.skeleton` files.

### Content Tools
- **OgreMeshUpgrader**: Upgrades old mesh formats and can generate LODs or tangents ([Tools/MeshUpgrader/src/main.cpp:56-82]()).
- **OgreXMLConverter**: Converts binary `.mesh` to a human-readable XML format and vice versa ([Tools/XMLConverter/src/main.cpp:72-93]()). It uses `XMLMeshSerializer` ([Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp:59-126]()) to parse the XML structure.

Sources:
[OgreMain/src/OgreMeshSerializerImpl.cpp:57-101]()
[OgreMain/src/OgreMeshSerializerImpl.cpp:130-196]()
[OgreMain/src/OgreStaticGeometry.cpp:105-121]()
[OgreMain/src/OgreInstanceBatch.cpp:109-125]()
[OgreMain/src/OgreManualObject.cpp:311-330]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMake/Templates/OgreConfigPaths.h.in
- Components/Overlay/include/OgreFontManager.h
- OgreMain/include/OgreArchive.h
- OgreMain/include/OgreDataStream.h
- OgreMain/include/OgreDeflate.h
- OgreMain/include/OgreFileSystem.h
- OgreMain/include/OgreFileSystemLayer.h
- OgreMain/include/OgreGpuProgramManager.h
- OgreMain/include/OgreHighLevelGpuProgramManager.h
- OgreMain/include/OgreImage.h
- OgreMain/include/OgreMeshManager.h
- OgreMain/include/OgreResourceGroupManager.h
- OgreMain/include/OgreResourceManager.h
- OgreMain/include/OgreSkeletonManager.h
- OgreMain/include/OgreTextureManager.h
- OgreMain/include/OgreZip.h
- OgreMain/src/Android/OgreAPKFileSystemArchive.cpp
- OgreMain/src/Android/OgreAPKZipArchive.cpp
- OgreMain/src/Android/OgreFileSystemLayer.cpp
- OgreMain/src/GLX/OgreFileSystemLayer.cpp
- OgreMain/src/OSX/OgreFileSystemLayer.cpp
- OgreMain/src/OgreASTCCodec.cpp
- OgreMain/src/OgreASTCCodec.h
- OgreMain/src/OgreArchive.cpp
- OgreMain/src/OgreDDSCodec.cpp
- OgreMain/src/OgreDDSCodec.h
- OgreMain/src/OgreDataStream.cpp
- OgreMain/src/OgreDeflate.cpp
- OgreMain/src/OgreETCCodec.cpp
- OgreMain/src/OgreETCCodec.h
- OgreMain/src/OgreFileSystem.cpp
- OgreMain/src/OgreFileSystemLayerNoOp.cpp
- OgreMain/src/OgreGpuProgramManager.cpp
- OgreMain/src/OgreImage.cpp
- OgreMain/src/OgreMeshManager.cpp
- OgreMain/src/OgrePVRTCCodec.cpp
- OgreMain/src/OgrePVRTCCodec.h
- OgreMain/src/OgreResourceGroupManager.cpp
- OgreMain/src/OgreResourceManager.cpp
- OgreMain/src/OgreTextureManager.cpp
- OgreMain/src/OgreZip.cpp
- OgreMain/src/WIN32/OgreFileSystemLayer.cpp
- OgreMain/src/iOS/OgreFileSystemLayer.mm
- OgreMain/src/zip/miniz.h
- OgreMain/src/zip/zip.c
- OgreMain/src/zip/zip.h
- PlugIns/EXRCodec/include/OgreEXRCodec.h
- PlugIns/EXRCodec/src/OgreEXRCodec.cpp

</details>



The Resource Management system in OGRE is a centralized framework responsible for the lifecycle of all heavy-duty data used by the engine, including Meshes, Textures, GPU Programs, and Fonts. It provides an abstraction layer over physical storage (Archives), handles dependency management through Resource Groups, and supports both synchronous and asynchronous loading.

## Manager Hierarchy and Resource Entities

OGRE uses a hierarchical management structure where a specialized `ResourceManager` exists for each resource type. These managers inherit from the base `ResourceManager` class [OgreMain/src/OgreResourceManager.cpp:34-39]().

### Key Resource Managers
*   **`MeshManager`**: Manages `.mesh` files and prefab shapes (Cube, Sphere, Plane) [OgreMain/src/OgreMeshManager.cpp:62-77]().
*   **`TextureManager`**: Manages hardware textures and samplers [OgreMain/include/OgreTextureManager.h:60-61]().
*   **`GpuProgramManager`**: Handles low-level and high-level GPU shaders [OgreMain/src/OgreGpuProgramManager.cpp:127-142]().
*   **`FontManager`**: Manages font definitions and glyph generation [Components/Overlay/include/OgreFontManager.h]().

### Code Entity Relationship
The following diagram illustrates how the `ResourceGroupManager` coordinates with specific `ResourceManager` implementations.

**Resource Management Architecture**
```mermaid
graph TD
    subgraph "Global Singleton"
        RGM["ResourceGroupManager"]
    end

    subgraph "Specialized Managers"
        MM["MeshManager"]
        TM["TextureManager"]
        GPM["GpuProgramManager"]
        FM["FontManager"]
    end

    subgraph "Core Entities"
        R["Resource"]
        A["Archive"]
    end

    RGM -->|Initializes| MM
    RGM -->|Initializes| TM
    RGM -->|Initializes| GPM
    
    MM --|> RM["ResourceManager"]
    TM --|> RM
    GPM --|> RM
    
    RM o-- R : "Manages"
    RGM o-- A : "References"
```
Sources: [OgreMain/src/OgreResourceGroupManager.cpp:57-68](), [OgreMain/src/OgreResourceManager.cpp:34-39](), [OgreMain/src/OgreMeshManager.cpp:74-74](), [OgreMain/include/OgreTextureManager.h:60-61]().

## Resource Group System

Resources are organized into named groups to manage memory and loading scope. This allows developers to load or unload entire levels or UI sets at once.

### Reserved Group Names
*   **`General` (`RGN_DEFAULT`)**: The default pool for resources [OgreMain/src/OgreResourceGroupManager.cpp:44-48]().
*   **`OgreInternal` (`RGN_INTERNAL`)**: Reserved for engine-internal resources like prefabs [OgreMain/src/OgreResourceGroupManager.cpp:45-49]().
*   **`OgreAutodetect` (`RGN_AUTODETECT`)**: Used when the group is unknown; the system searches all groups [OgreMain/src/OgreResourceGroupManager.cpp:46-50]().

### Resource Lifecycle States
A resource transitions through several states during its life:
1.  **`UNINITIALSED`**: Known to the system but no data structure exists.
2.  **`INITIALISING`**: Scripts are being parsed and the resource object is created [OgreMain/src/OgreResourceGroupManager.cpp:110-112]().
3.  **`INITIALISED`**: Resource object exists but heavy data (buffers/textures) may not be in memory [OgreMain/src/OgreResourceGroupManager.cpp:116-117]().
4.  **`PREPARING`**: Data is read from disk into system memory (background-safe) [OgreMain/src/OgreResourceGroupManager.cpp:149-155]().
5.  **`LOADING`**: Data is uploaded to the GPU/Hardware [OgreMain/src/OgreResourceManager.cpp:100-109]().

Sources: [OgreMain/include/OgreResourceGroupManager.h:72-97](), [OgreMain/src/OgreResourceGroupManager.cpp:82-121]().

## Archive Types and Data Streams

OGRE abstracts file access through the `Archive` and `DataStream` classes. This allows the engine to treat a folder, a ZIP file, or an APK asset as a uniform source of data.

| Archive Type | Implementation Class | Description |
| :--- | :--- | :--- |
| **FileSystem** | `FileSystemArchive` | Standard OS directory access. Supports case-sensitivity toggle [OgreMain/src/OgreFileSystem.cpp:57-116](). |
| **Zip** | `ZipArchive` | Compressed archives using `miniz` or `libzip`. Provides transparent decompression [OgreMain/src/OgreZip.cpp:35-83](). |
| **APK** | `APKFileSystemArchive` | Specialized for Android package assets [OgreMain/src/Android/OgreAPKFileSystemArchive.cpp](). |

### Data Flow: From Disk to GPU
**Resource Loading Sequence**
```mermaid
sequenceDiagram
    participant App as Application
    participant RGM as ResourceGroupManager
    participant RM as ResourceManager
    participant A as Archive
    participant DS as DataStream
    participant R as Resource

    App->>RGM: initialiseResourceGroup("Level1")
    RGM->>RM: createResource("wall.jpg")
    App->>R: load()
    R->>RM: _prepare()
    RM->>A: open("wall.jpg")
    A-->>DS: return DataStreamPtr
    DS->>R: read(buffer)
    R->>R: uploadToGPU()
```
Sources: [OgreMain/src/OgreResourceGroupManager.cpp:101-121](), [OgreMain/src/OgreResourceManager.cpp:100-109](), [OgreMain/src/OgreZip.cpp:157-180]().

## Background Loading

OGRE supports background resource preparation to prevent frame stutters. This is primarily managed through the `ResourceBackgroundQueue` (interfacing with `WorkQueue`).

*   **`prepare()`**: This method performs disk I/O and data decompression (e.g., PNG to raw pixels) in a background thread [OgreMain/src/OgreResourceManager.cpp:90-98]().
*   **`load()`**: While it can be called from a background thread, the final synchronization with the RenderSystem (GPU upload) often occurs on the main thread depending on the `OGRE_THREAD_SUPPORT` configuration [OgreMain/include/OgreResourceGroupManager.h:109-112]().

## Specialized Loading: Codecs

For complex formats like textures, OGRE uses a `Codec` system. The `Image` class delegates decoding to registered codecs like `DDSCodec`, `ETCCodec`, or `PVRTCCodec` [OgreMain/src/OgreImage.cpp:200-210]().

*   **`DDSCodec`**: Handles DirectDraw Surface files, including compressed formats (DXT1-5) and volume maps [OgreMain/src/OgreDDSCodec.cpp:193-214]().
*   **`DeflateStream`**: Provides on-the-fly decompression for streams using ZLib/GZip [OgreMain/src/OgreDeflate.cpp:53-64]().

Sources: [OgreMain/src/OgreImage.cpp:30-31](), [OgreMain/src/OgreDDSCodec.cpp:167-180](), [OgreMain/src/OgreDeflate.cpp:107-151]().

---

# Page: Math and Utility Library

# Math and Utility Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Volume/include/OgreVolumeIsoSurfaceMC.h
- Components/Volume/src/OgreVolumeIsoSurfaceMC.cpp
- OgreMain/include/OgreAlignedAllocator.h
- OgreMain/include/OgreAnimable.h
- OgreMain/include/OgreAtomicScalar.h
- OgreMain/include/OgreBitwise.h
- OgreMain/include/OgreConfigDialog.h
- OgreMain/include/OgreDynLib.h
- OgreMain/include/OgreMath.h
- OgreMain/include/OgreMatrix3.h
- OgreMain/include/OgreMatrix4.h
- OgreMain/include/OgreOptimisedUtil.h
- OgreMain/include/OgrePlane.h
- OgreMain/include/OgrePlatform.h
- OgreMain/include/OgrePlatformInformation.h
- OgreMain/include/OgrePrerequisites.h
- OgreMain/include/OgreQuaternion.h
- OgreMain/include/OgreRay.h
- OgreMain/include/OgreSphere.h
- OgreMain/include/OgreStdHeaders.h
- OgreMain/include/OgreString.h
- OgreMain/include/OgreStringConverter.h
- OgreMain/include/OgreTimer.h
- OgreMain/include/OgreVector.h
- OgreMain/include/OgreVector2.h
- OgreMain/include/OgreVector3.h
- OgreMain/include/OgreVector4.h
- OgreMain/src/OgreAlignedAllocator.cpp
- OgreMain/src/OgreAnimable.cpp
- OgreMain/src/OgreDynLib.cpp
- OgreMain/src/OgreMath.cpp
- OgreMain/src/OgreMatrix3.cpp
- OgreMain/src/OgreMatrix4.cpp
- OgreMain/src/OgreOptimisedUtil.cpp
- OgreMain/src/OgreOptimisedUtilGeneral.cpp
- OgreMain/src/OgreOptimisedUtilSSE.cpp
- OgreMain/src/OgrePlatformInformation.cpp
- OgreMain/src/OgreQuaternion.cpp
- OgreMain/src/OgreRotationSpline.cpp
- OgreMain/src/OgreSIMDHelper.h
- OgreMain/src/OgreString.cpp
- OgreMain/src/OgreStringConverter.cpp
- OgreMain/src/OgreTimer.cpp
- OgreMain/src/OgreVector.cpp
- OgreMain/src/SSE2NEON.h
- Samples/VolumeTex/include/ThingRenderable.h
- Samples/VolumeTex/include/VolumeRenderable.h
- Samples/VolumeTex/include/VolumeTex.h
- Samples/VolumeTex/src/ThingRenderable.cpp
- Samples/VolumeTex/src/VolumeRenderable.cpp
- Samples/VolumeTex/src/VolumeTex.cpp
- Tests/OgreMain/src/BitwiseTests.cpp
- Tests/OgreMain/src/QuaternionTests.cpp
- Tests/OgreMain/src/VectorTests.cpp

</details>



The Math and Utility library forms the foundational layer of the OGRE engine. It provides hardware-abstracted mathematical types, string manipulation utilities, and platform detection mechanisms required by both the core engine and external plugins.

## Core Math Types

OGRE's math library is designed around a right-handed coordinate system [OgreMain/include/OgreMatrix3.h:38-38](). The library uses a `Real` typedef, which can be configured for single or double precision at compile-time via the `OGRE_DOUBLE_PRECISION` macro [OgreMain/include/OgrePrerequisites.h:63-73]().

### Vectors and Matrices
The engine provides specialized classes for 2D, 3D, and 4D vectors and matrices. These are implemented using a template-based `VectorBase` and `TransformBase` to share logic while allowing specialization for legacy API compatibility (e.g., `.x`, `.y`, `.z` member access) [OgreMain/include/OgreVector.h:46-67]().

| Class | Purpose | Key Characteristics |
| :--- | :--- | :--- |
| `Vector2/3/4` | Spatial coordinates | Supports dot/cross products, normalization, and interpolation [OgreMain/include/OgreVector.h:68-164](). |
| `Matrix3` | 3x3 Rotation matrix | Used for orientation and scaling without translation [OgreMain/include/OgreMatrix3.h:68-70](). |
| `Matrix4` | 4x4 Homogeneous matrix | Uses column-major layout for transformations (Right-to-Left multiplication) [OgreMain/include/OgreMatrix4.h:48-63](). |
| `Affine3` | Affine transformation | Optimized subset of `Matrix4` for translation, rotation, and scaling [OgreMain/include/OgreMatrix4.h:46-46](). |

### Rotation and Orientation
Rotations are handled via three primary representations:
1.  **`Radian` / `Degree`**: Type-safe wrappers that prevent unit confusion and handle automatic conversion [OgreMain/include/OgreMath.h:62-114]().
2.  **`Quaternion`**: The preferred method for representing orientations to avoid gimbal lock and enable smooth Spherical Linear Interpolation (Slerp) [OgreMain/include/OgrePrerequisites.h:198-198]().
3.  **`Matrix3`**: Used when applying rotations directly to vectors or extracting Euler angles [OgreMain/include/OgreMatrix3.h:61-67]().

### Geometric Primitives
OGRE includes several utility classes for spatial queries and volume representation:
*   **`Ray`**: A line starting at an origin extending in a direction, used for picking [OgreMain/include/OgreMath.h:55-55]().
*   **`Plane`**: Defines a 3D plane using a normal and a distance from the origin [OgreMain/include/OgrePrerequisites.h:192-192]().
*   **`AxisAlignedBox` (AABB)**: A box whose faces are parallel to the axes, used for frustum culling and broad-phase collision [OgreMain/include/OgrePrerequisites.h:96-96]().

### Math Entity Map
This diagram maps the natural language concepts of 3D math to the specific OGRE code entities.

Title: Math Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Direction["Direction/Point"]
        Orientation["Orientation"]
        Transformation["Transformation"]
        Angle["Angle"]
        Bounds["Bounding Volumes"]
    end

    subgraph "Code Entity Space (Ogre::)"
        Direction --> V3["Vector3"]
        Direction --> V2["Vector2"]
        Orientation --> Q["Quaternion"]
        Orientation --> M3["Matrix3"]
        Transformation --> M4["Matrix4"]
        Transformation --> A3["Affine3"]
        Angle --> RAD["Radian"]
        Angle --> DEG["Degree"]
        Bounds --> AABB["AxisAlignedBox"]
        Bounds --> SPH["Sphere"]
    end
    
    V3 -- "defined in" --> F1["OgreVector.h"]
    M4 -- "defined in" --> F2["OgreMatrix4.h"]
    RAD -- "defined in" --> F3["OgreMath.h"]
```
Sources: [OgreMain/include/OgreVector.h:128](), [OgreMain/include/OgreMatrix4.h:48](), [OgreMain/include/OgreMath.h:62](), [OgreMain/include/OgrePrerequisites.h:96]()

## String and Conversion Utilities

OGRE provides a robust set of utilities for string manipulation and data type serialization, primarily used in script parsing (Materials, Compositors) and logging.

### `StringUtil`
A static utility class providing common operations not found in `std::string`:
*   **`trim()`**: Removes whitespace from the start/end of strings [OgreMain/src/OgreString.cpp:41-71]().
*   **`split()` / `tokenise()`**: Breaks strings into vectors based on delimiters, with support for quoted substrings [OgreMain/src/OgreString.cpp:74-200]().
*   **`startsWith()` / `endsWith()`**: Pattern matching helpers [OgreMain/include/OgreString.h:105-119]().
*   **`standardisePath()`**: Ensures paths use forward slashes and consistent termination [OgreMain/include/OgreString.h:123-123]().

### `StringConverter`
This class handles the conversion between engine types and their string representations [OgreMain/include/OgreStringConverter.h:61-75]().

| Type | String Format Example |
| :--- | :--- |
| `Vector3` | `"1.0 2.5 0.0"` [OgreMain/src/OgreStringConverter.cpp:149-154]() |
| `Quaternion` | `"w x y z"` [OgreMain/include/OgreStringConverter.h:162-162]() |
| `Matrix4` | `"m00 m01 ... m33"` [OgreMain/src/OgreStringConverter.cpp:163-176]() |
| `bool` | `"true"/"false"` or `"yes"/"no"` [OgreMain/src/OgreStringConverter.cpp:178-185]() |

Sources: [OgreMain/src/OgreString.cpp:41](), [OgreMain/src/OgreStringConverter.cpp:63](), [OgreMain/include/OgreString.h:49]()

## Platform Abstraction and SIMD

OGRE identifies the host environment and optimizes math operations based on available CPU features.

### Platform Detection
`OgrePlatform.h` and `OgrePlatformInformation.h` define macros for identifying the OS, Compiler, and CPU architecture [OgreMain/include/OgrePlatform.h:36-59]().

*   **Supported Platforms**: Win32, Linux, Apple (macOS/iOS), Android, Emscripten, WinRT [OgreMain/include/OgrePlatform.h:36-42]().
*   **CPU Detection**: Identifies X86, ARM, PPC, and MIPS [OgreMain/include/OgrePlatform.h:54-59](). It uses the `CPUID` instruction on X86 to detect feature sets like SSE and AVX [OgreMain/src/OgrePlatformInformation.cpp:150-184]().

### SIMD Optimizations
OGRE utilizes SIMD (Single Instruction, Multiple Data) to accelerate heavy math workloads:
*   **`OptimisedUtil`**: An abstract interface for software-based optimizations like skinning or vertex buffer manipulation [OgreMain/include/OgreOptimisedUtil.h]().
*   **SSE/NEON**: Implementation files like `OgreOptimisedUtilSSE.cpp` provide X86-specific paths, while `SSE2NEON.h` provides a translation layer for ARM-based platforms [OgreMain/src/SSE2NEON.h]().
*   **Memory Alignment**: Macros like `OGRE_ALIGNED_DECL` ensure data structures are aligned to 16-byte boundaries required by SIMD instructions [OgreMain/include/OgrePlatform.h:184-187]().

### Platform and Utility Flow
The following diagram illustrates how platform detection informs the selection of optimized math utilities.

Title: Platform and Optimization Data Flow
```mermaid
graph LR
    subgraph "Platform Detection"
        P_H["OgrePlatform.h"] -- "defines" --> ARCH["OGRE_CPU"]
        P_INFO["OgrePlatformInformation"] -- "probes" --> FEAT["SSE/NEON Support"]
    end

    subgraph "Optimization Layer"
        FEAT --> OPT_UTIL["OptimisedUtil"]
        OPT_UTIL -- "selects" --> SSE_IMPL["OgreOptimisedUtilSSE.cpp"]
        OPT_UTIL -- "selects" --> GEN_IMPL["OgreOptimisedUtil.cpp"]
    end

    subgraph "Core Math"
        ARCH --> VEC["Vector3/Matrix4"]
        VEC -- "uses" --> ALIGN["OGRE_ALIGNED_DECL"]
    end
    
    SSE_IMPL -- "accelerates" --> VEC
```
Sources: [OgreMain/include/OgrePlatform.h:54](), [OgreMain/src/OgrePlatformInformation.cpp:82](), [OgreMain/include/OgreOptimisedUtil.h](), [OgreMain/include/OgrePlatform.h:184]()

## Foundational Utilities

### `Math` Singleton
The `Math` class provides a centralized point for trigonometric lookup tables and random number generation [OgreMain/src/OgreMath.cpp:52-62]().
*   **Trig Tables**: Pre-computed Sine and Tangent tables to avoid expensive `std::sin` calls in performance-critical loops [OgreMain/src/OgreMath.cpp:72-85]().
*   **Random Numbers**: Supports a pluggable `RandomValueProvider` for deterministic or custom random logic [OgreMain/src/OgreMath.cpp:141-144]().

### Dynamic Library Loading
`DynLib` and `DynLibManager` provide a cross-platform wrapper for loading shared objects (`.so`) or dynamic link libraries (`.dll`). This is the foundation of OGRE's plugin system [OgreMain/include/OgrePrerequisites.h:117-118]().

### High-Resolution Timer
The `Timer` class provides platform-specific high-resolution timing (e.g., using `QueryPerformanceCounter` on Windows) for frame delta calculations and profiling [OgreMain/include/OgreTimer.h]().

Sources: [OgreMain/src/OgreMath.cpp:52](), [OgreMain/include/OgrePrerequisites.h:117](), [OgreMain/include/OgreMath.h:164]()

---

# Page: Rendering Systems

# Rendering Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OgreMain/include/OgreRenderSystem.h
- OgreMain/include/OgreRenderSystemCapabilities.h
- OgreMain/src/OgreRenderSystem.cpp
- OgreMain/src/OgreRenderSystemCapabilities.cpp
- OgreMain/src/OgreRenderSystemCapabilitiesSerializer.cpp
- RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h
- RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp
- RenderSystems/Direct3D9/include/OgreD3D9RenderSystem.h
- RenderSystems/Direct3D9/src/OgreD3D9RenderSystem.cpp
- RenderSystems/GL/include/OgreGLRenderSystem.h
- RenderSystems/GL/src/OgreGLRenderSystem.cpp
- RenderSystems/GL3Plus/include/OgreGL3PlusRenderSystem.h
- RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp
- RenderSystems/GLES2/include/OgreGLES2RenderSystem.h
- RenderSystems/GLES2/src/OgreGLES2RenderSystem.cpp
- RenderSystems/GLSupport/include/OgreGLRenderSystemCommon.h
- RenderSystems/GLSupport/src/OgreGLRenderSystemCommon.cpp
- RenderSystems/Metal/include/OgreMetalRenderSystem.h
- RenderSystems/Metal/src/OgreMetalRenderSystem.mm
- RenderSystems/Tiny/include/OgreTinyRenderSystem.h
- RenderSystems/Tiny/src/OgreTinyRenderSystem.cpp
- Tests/OgreMain/src/RenderSystemCapabilitiesTests.cpp

</details>



This page provides an overview of the rendering systems in OGRE (Object-oriented Graphics Rendering Engine). Rendering systems are core components that abstract various graphics APIs (Direct3D9, Direct3D11, OpenGL, OpenGL 3+, OpenGL ES2, Vulkan, and Metal) to provide a consistent interface for the rest of the engine.

## Core Concepts

Rendering systems in OGRE serve as a bridge between the engine's high-level rendering functionality and the low-level graphics APIs provided by the hardware. Each rendering system implements the base `RenderSystem` interface, which defines common operations such as hardware capability detection, viewport management, and draw call execution.

```mermaid
graph TD
    Root["Root (Ogre::Root)"] --> RenderSys["RenderSystem (Abstract Base)"]
    RenderSys --> D3D11["D3D11RenderSystem"]
    RenderSys --> GL3P["GL3PlusRenderSystem"]
    RenderSys --> GLES2["GLES2RenderSystem"]
    RenderSys --> Metal["MetalRenderSystem"]
    RenderSys --> Vulkan["VulkanRenderSystem"]
    
    RenderSys --> RSC["RenderSystemCapabilities"]
    RenderSys --> TM["TextureManager"]
    RenderSys --> HBM["HardwareBufferManager"]
    
    subgraph "Hardware Abstraction"
        D3D11 --- DX11_API["DirectX 11"]
        GL3P --- GL_API["OpenGL 3.3+"]
        Metal --- MTL_API["Apple Metal"]
    end
```

Sources: [OgreMain/include/OgreRenderSystem.h:174-254](), [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:126-182](), [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:136-164]()

## Class Hierarchy

The `RenderSystem` class is the primary abstraction. OpenGL-based systems share a significant amount of logic through the `GLRenderSystemCommon` class, which handles shared GLSL support and platform-specific context management (GLSupport).

```mermaid
classDiagram
    class RenderSystem {
        <<Abstract>>
        +getName() String
        +_initialise()
        +createRenderSystemCapabilities()
        +_render(RenderOperation)
        +setStencilState(StencilState)
    }
    
    class GLRenderSystemCommon {
        #mGLSupport: GLNativeSupport*
        #mStateCacheManager
    }
    
    class D3D11RenderSystem {
        -mDevice: D3D11Device
        -mFeatureLevel: D3D_FEATURE_LEVEL
    }
    
    class GL3PlusRenderSystem {
        -mCurrentShader: GLSLShader*
        -mSeparateShaderObjectsEnabled: bool
    }
    
    RenderSystem <|-- D3D11RenderSystem
    RenderSystem <|-- GLRenderSystemCommon
    GLRenderSystemCommon <|-- GL3PlusRenderSystem
    GLRenderSystemCommon <|-- GLES2RenderSystem
```

Sources: [OgreMain/include/OgreRenderSystem.h:174-254](), [RenderSystems/GLSupport/include/OgreGLRenderSystemCommon.h](), [RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h:58-71](), [RenderSystems/GL3Plus/include/OgreGL3PlusRenderSystem.h:57-100]()

## Sub-System Details

The following child pages cover specific implementations and architectural details:

### [RenderSystem Architecture](#3.1)
Covers the common `RenderSystem` interface [OgreMain/include/OgreRenderSystem.h:174-175](). This includes how OGRE detects hardware features via `RenderSystemCapabilities` [OgreMain/include/OgreRenderSystemCapabilities.h:76-136](), manages depth buffer pooling, and handles fixed-function pipeline emulation through the `initFixedFunctionParams` mechanism [OgreMain/src/OgreRenderSystem.cpp:80-112]().

### [Direct3D Implementations](#3.2)
Details the `D3D9RenderSystem` and `D3D11RenderSystem`. D3D11 focus includes device management via `D3D11Device` [RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h:71](), HLSL shader compilation using `D3D11HLSLProgramFactory` [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:44](), and hardware buffer management [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:40]().

### [OpenGL Implementations](#3.3)
Covers `GLRenderSystem`, `GL3PlusRenderSystem`, and `GLES2RenderSystem`. These backends utilize a `StateCacheManager` to minimize redundant API calls [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:55]() and `GLSupport` for platform-specific windowing like WGL, GLX, or EGL [RenderSystems/GLES2/src/OgreGLES2RenderSystem.cpp:174]().

### [Vulkan and Metal Implementations](#3.4)
Documents the modern high-efficiency backends. This includes the `MetalRenderSystem` for Apple platforms [RenderSystems/Metal/include/OgreMetalRenderSystem.h]() and the `VulkanRenderSystem`, focusing on their explicit resource management, render passes, and command queue patterns.

## Capabilities System

OGRE uses `RenderSystemCapabilities` to determine which features are available at runtime. Capabilities are categorized into `CAPS_CATEGORY_COMMON`, `CAPS_CATEGORY_GL`, `CAPS_CATEGORY_D3D9`, etc. [OgreMain/include/OgreRenderSystemCapabilities.h:61-70]().

| Capability Constant | Description |
|---------------------|-------------|
| `RSC_TESSELLATION_PROGRAM` | Support for Hull/Domain shaders [OgreMain/include/OgreRenderSystemCapabilities.h:99]() |
| `RSC_COMPUTE_PROGRAM` | Support for Compute shaders [OgreMain/include/OgreRenderSystemCapabilities.h:112]() |
| `RSC_HWOCCLUSION` | Hardware occlusion query support [OgreMain/include/OgreRenderSystemCapabilities.h:108]() |
| `RSC_TEXTURE_3D` | Support for volume textures [OgreMain/include/OgreRenderSystemCapabilities.h:122]() |

Sources: [OgreMain/include/OgreRenderSystemCapabilities.h:76-136](), [OgreMain/src/OgreRenderSystemCapabilities.cpp]()

## Configuration and Initialization

Rendering systems are typically loaded as plugins. To configure a system, the application interacts with `ConfigOptionMap` [OgreMain/include/OgreRenderSystem.h:38](). Common options include "Video Mode", "Full Screen", and "FSAA" [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:146]().

```cpp
// Example: Initializing the RenderSystem through Root
Ogre::RenderSystem* rs = root->getRenderSystemByName("OpenGL 3+ Rendering Subsystem");
rs->setConfigOption("Full Screen", "No");
rs->setConfigOption("Video Mode", "1024 x 768");
root->setRenderSystem(rs);
root->initialise(true);
```

Sources: [OgreMain/src/OgreRenderSystem.cpp:50-78](), [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:186-211](), [RenderSystems/Direct3D9/src/OgreD3D9RenderSystem.cpp:117-127]()

---

# Page: RenderSystem Architecture

# RenderSystem Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/hardware-buffers.md
- OgreMain/include/OgreDefaultHardwareBufferManager.h
- OgreMain/include/OgreHardwareBuffer.h
- OgreMain/include/OgreHardwareBufferManager.h
- OgreMain/include/OgreHardwareIndexBuffer.h
- OgreMain/include/OgreHardwareVertexBuffer.h
- OgreMain/include/OgreRenderSystem.h
- OgreMain/include/OgreRenderSystemCapabilities.h
- OgreMain/include/OgreRenderTarget.h
- OgreMain/include/OgreRenderTexture.h
- OgreMain/include/OgreViewport.h
- OgreMain/src/OgreDefaultHardwareBufferManager.cpp
- OgreMain/src/OgreHardwareBufferManager.cpp
- OgreMain/src/OgreHardwareIndexBuffer.cpp
- OgreMain/src/OgreHardwareVertexBuffer.cpp
- OgreMain/src/OgreRenderSystem.cpp
- OgreMain/src/OgreRenderSystemCapabilities.cpp
- OgreMain/src/OgreRenderSystemCapabilitiesSerializer.cpp
- OgreMain/src/OgreRenderTarget.cpp
- OgreMain/src/OgreRenderTexture.cpp
- OgreMain/src/OgreStableHeaders.h
- OgreMain/src/OgreViewport.cpp
- RenderSystems/Direct3D11/include/OgreD3D11HardwareBufferManager.h
- RenderSystems/Direct3D11/include/OgreD3D11MultiRenderTarget.h
- RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h
- RenderSystems/Direct3D11/include/OgreD3D11RenderWindow.h
- RenderSystems/Direct3D11/include/OgreD3D11VertexDeclaration.h
- RenderSystems/Direct3D11/src/OgreD3D11HardwareBufferManager.cpp
- RenderSystems/Direct3D11/src/OgreD3D11MultiRenderTarget.cpp
- RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp
- RenderSystems/Direct3D11/src/OgreD3D11RenderWindow.cpp
- RenderSystems/Direct3D11/src/OgreD3D11VertexDeclaration.cpp
- RenderSystems/Direct3D9/include/OgreD3D9HardwareBufferManager.h
- RenderSystems/Direct3D9/include/OgreD3D9RenderSystem.h
- RenderSystems/Direct3D9/include/OgreD3D9RenderWindow.h
- RenderSystems/Direct3D9/src/OgreD3D9HardwareBufferManager.cpp
- RenderSystems/Direct3D9/src/OgreD3D9MultiRenderTarget.cpp
- RenderSystems/Direct3D9/src/OgreD3D9RenderSystem.cpp
- RenderSystems/Direct3D9/src/OgreD3D9RenderWindow.cpp
- RenderSystems/GL/include/OgreGLHardwareBuffer.h
- RenderSystems/GL/include/OgreGLHardwareBufferManager.h
- RenderSystems/GL/include/OgreGLRenderSystem.h
- RenderSystems/GL/src/OgreGLHardwareBuffer.cpp
- RenderSystems/GL/src/OgreGLHardwareBufferManager.cpp
- RenderSystems/GL/src/OgreGLRenderSystem.cpp
- RenderSystems/GL3Plus/include/OgreGL3PlusHardwareBuffer.h
- RenderSystems/GL3Plus/include/OgreGL3PlusHardwareBufferManager.h
- RenderSystems/GL3Plus/include/OgreGL3PlusRenderSystem.h
- RenderSystems/GL3Plus/src/OgreGL3PlusHardwareBuffer.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusHardwareBufferManager.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp
- RenderSystems/GLES2/include/OgreGLES2HardwareBuffer.h
- RenderSystems/GLES2/include/OgreGLES2HardwareBufferManager.h
- RenderSystems/GLES2/include/OgreGLES2RenderSystem.h
- RenderSystems/GLES2/src/OgreGLES2HardwareBuffer.cpp
- RenderSystems/GLES2/src/OgreGLES2HardwareBufferManager.cpp
- RenderSystems/GLES2/src/OgreGLES2RenderSystem.cpp
- RenderSystems/GLSupport/include/OgreGLRenderSystemCommon.h
- RenderSystems/GLSupport/src/OgreGLRenderSystemCommon.cpp
- RenderSystems/Metal/include/OgreMetalRenderSystem.h
- RenderSystems/Metal/src/OgreMetalMultiRenderTarget.mm
- RenderSystems/Metal/src/OgreMetalRenderSystem.mm
- RenderSystems/Tiny/include/OgreTinyRenderSystem.h
- RenderSystems/Tiny/src/OgreTinyRenderSystem.cpp
- Tests/OgreMain/src/RenderSystemCapabilitiesTests.cpp

</details>



This document describes the RenderSystem architecture in OGRE (Object-oriented Graphics Rendering Engine). The RenderSystem is the core abstraction layer that allows OGRE to work with different graphics APIs (Direct3D, OpenGL, Vulkan, Metal) through a common interface.

## Overview

The RenderSystem architecture provides an abstraction over different graphics APIs, allowing OGRE to render content using whatever graphics technology is available on the target platform. By implementing this abstraction, OGRE can support multiple rendering backends while exposing a consistent interface to the rest of the engine.

### Backend Hierarchy
The following diagram bridges the abstract system names to their specific code entities.

**RenderSystem Class Hierarchy**
```mermaid
graph TD
    Root["Root"] --> RenderSystem["RenderSystem<br>(OgreRenderSystem.h)"]
    RenderSystem --> D3D9["D3D9RenderSystem<br>(OgreD3D9RenderSystem.h)"]
    RenderSystem --> D3D11["D3D11RenderSystem<br>(OgreD3D11RenderSystem.h)"]
    RenderSystem --> GL["GLRenderSystem<br>(OgreGLRenderSystem.h)"]
    RenderSystem --> GL3Plus["GL3PlusRenderSystem<br>(OgreGL3PlusRenderSystem.h)"]
    RenderSystem --> GLES2["GLES2RenderSystem<br>(OgreGLES2RenderSystem.h)"]
    RenderSystem --> Metal["MetalRenderSystem<br>(OgreMetalRenderSystem.h)"]
```

Sources: [OgreMain/include/OgreRenderSystem.h:174-175](), [RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h:58-59](), [RenderSystems/GL3Plus/include/OgreGL3PlusRenderSystem.h:57-58](), [RenderSystems/GLES2/include/OgreGLES2RenderSystem.h:63-63]()

## RenderSystem Class Structure

The `RenderSystem` base class defines a comprehensive API for rendering operations and state management. Each concrete RenderSystem implementation must implement this interface for its specific graphics API.

### Key Data Members
- `mActiveRenderTarget`: Pointer to the currently active `RenderTarget`. [OgreMain/include/OgreRenderSystem.h:425-425]()
- `mRealCapabilities`: The raw capabilities detected from the hardware. [OgreMain/include/OgreRenderSystem.h:436-436]()
- `mCurrentCapabilities`: The capabilities currently in use (can be restricted by the user). [OgreMain/include/OgreRenderSystem.h:438-438]()
- `mTextureManager`: Singleton for managing textures for this backend. [OgreMain/include/OgreRenderSystem.h:415-415]()

### Core Interface Functions
- `_initialise()`: Primary entry point for backend setup. [OgreMain/include/OgreRenderSystem.h:476-476]()
- `_render(const RenderOperation& op)`: Executes a draw call. [OgreMain/include/OgreRenderSystem.h:878-878]()
- `setStencilState(const StencilState& state)`: Configures the hardware stencil buffer. [OgreMain/include/OgreRenderSystem.h:868-868]()
- `setColourBlendState(const ColourBlendState& state)`: Configures alpha blending and color masking. [OgreMain/include/OgreRenderSystem.h:856-856]()

Sources: [OgreMain/include/OgreRenderSystem.h:174-450](), [OgreMain/src/OgreRenderSystem.cpp:50-78]()

## Hardware Capabilities Detection

`RenderSystemCapabilities` stores feature flags and limits detected during initialization. Backends populate this object to inform the engine about support for shaders, texture formats, and hardware limits.

### Capabilities Storage
Capabilities are stored in an array of integers using bitwise categories to handle more than 32 flags.
- **Categories**: `CAPS_CATEGORY_COMMON`, `CAPS_CATEGORY_D3D9`, `CAPS_CATEGORY_GL`, etc. [OgreMain/include/OgreRenderSystemCapabilities.h:61-70]()
- **Example Flags**: 
    - `RSC_HWSTENCIL`: Hardware stencil support. [OgreMain/include/OgreRenderSystemCapabilities.h:89-89]()
    - `RSC_COMPUTE_PROGRAM`: Support for compute shaders. [OgreMain/include/OgreRenderSystemCapabilities.h:112-112]()
    - `RSC_TEXTURE_FLOAT`: Support for floating-point textures. [OgreMain/include/OgreRenderSystemCapabilities.h:118-118]()

### Detection Implementation
Each backend implements `createRenderSystemCapabilities()`. For example, `D3D11RenderSystem` queries the `ID3D11Device` for its `D3D_FEATURE_LEVEL` and translates D3D caps to OGRE caps. [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:1157-1180]()

Sources: [OgreMain/include/OgreRenderSystemCapabilities.h:76-150](), [OgreMain/src/OgreRenderSystemCapabilities.cpp:57-80]()

## Render Targets and Viewports

Rendering output is directed to a `RenderTarget` (a window or a texture). `Viewport` objects define the specific area of a target where rendering occurs.

### Target Management
- **Depth Buffer Pooling**: OGRE manages a pool of depth buffers to save memory. The `RenderSystem` selects a compatible depth buffer from the pool based on the target's dimensions and bit depth. [OgreMain/include/OgreRenderSystem.h:56-57]()
- **Multi-Render Targets (MRT)**: Supported via `createMultiRenderTarget()`, allowing simultaneous output to multiple textures. [OgreMain/include/OgreRenderSystem.h:541-541]()

### Render Target Sequence
```mermaid
sequenceDiagram
    participant App
    participant RS as RenderSystem
    participant RT as RenderTarget
    participant VP as Viewport

    App->>RS: _setViewport(viewport)
    RS->>RT: _beginUpdate()
    RS->>VP: _updateAutoUpdatedTextures()
    RS->>RS: clearFrameBuffer()
    App->>RS: _render(RenderOperation)
    RS->>RT: _endUpdate()
```

Sources: [OgreMain/include/OgreRenderSystem.h:525-545](), [OgreMain/src/OgreViewport.cpp:45-60](), [OgreMain/src/OgreRenderTarget.cpp:100-120]()

## State Cache Management

To avoid expensive redundant API calls, modern OGRE backends use a `StateCacheManager`. This component tracks the current state of the GPU and only issues commands if the requested state differs from the cached one.

### Backend Implementations
- **OpenGL**: `GLES2StateCacheManager` [RenderSystems/GLES2/include/OgreGLES2RenderSystem.h:74-74]() and `GL3PlusStateCacheManager` [RenderSystems/GL3Plus/include/OgreGL3PlusRenderSystem.h:76-76]().
- **Direct3D11**: Tracks state via members like `mBoundBlendState`, `mBoundRasterizer`, and `mBoundDepthStencilState`. [RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h:128-130]()

Sources: [RenderSystems/GLES2/src/OgreGLES2RenderSystem.cpp:153-162](), [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:139-145]()

## Fixed-Function Pipeline (FFP) Emulation

As modern APIs (D3D11, GL3+, Metal, Vulkan) have removed the fixed-function pipeline, OGRE provides an emulation layer using shaders.

### FFP Parameter Mapping
The `RenderSystem` maintains a `GpuProgramParameters` object for FFP states.
- **Initialization**: `initFixedFunctionParams()` sets up auto-constants for matrices (World, View, Proj) and material properties (Ambient, Diffuse, etc.). [OgreMain/src/OgreRenderSystem.cpp:80-112]()
- **Light Parameters**: `setFFPLightParams()` maps light properties to shader constants at specific offsets. [OgreMain/src/OgreRenderSystem.cpp:114-136]()

### D3D9/GL Compatibility
Older backends like `D3D9RenderSystem` still support native FFP via `mEnableFixedPipeline`. [RenderSystems/Direct3D9/src/OgreD3D9RenderSystem.cpp:97-97]()

Sources: [OgreMain/src/OgreRenderSystem.cpp:80-149](), [RenderSystems/Direct3D9/src/OgreD3D9RenderSystem.cpp:137-185]()

## Hardware Buffer Management

Backends provide specific implementations of `HardwareBufferManager` to handle vertex and index data.

| Class | API Backend | Responsibility |
|-------|-------------|----------------|
| `D3D11HardwareBufferManager` | Direct3D 11 | Creates `ID3D11Buffer` objects. |
| `GL3PlusHardwareBufferManager` | OpenGL 3+ | Manages GL Buffer Objects (VBO/IBO). |
| `GLES2HardwareBufferManager` | OpenGL ES 2 | Manages ES-specific buffer constraints. |

**Buffer Interaction Diagram**
```mermaid
graph LR
    SubMesh["SubMesh"] --> Op["RenderOperation"]
    Op --> RS["RenderSystem::_render"]
    RS --> HBM["HardwareBufferManager"]
    HBM --> VB["HardwareVertexBuffer"]
    HBM --> IB["HardwareIndexBuffer"]
```

Sources: [RenderSystems/Direct3D11/src/OgreD3D11HardwareBufferManager.cpp:30-50](), [RenderSystems/GL3Plus/src/OgreGL3PlusHardwareBufferManager.cpp:40-60](), [OgreMain/include/OgreHardwareBufferManager.h:45-60]()

## Configuration Options

Each backend exposes specific options via `ConfigOptionMap`.

| Option | Backend | Impact |
|--------|---------|--------|
| `Reversed Z-Buffer` | D3D11, GL3+ | Enables floating point depth buffer inversion for precision. [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:191-196]() |
| `Separate Shader Objects` | GL3+ | Uses `glGenProgramPipelines` for modular shader binding. [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:198-203]() |
| `Debug Layer` | D3D11, GL3+ | Enables API-specific validation layers. [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:205-210]() |
| `Driver Type` | D3D11 | Selects between `HARDWARE`, `SOFTWARE`, or `WARP`. [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:141-141]() |

Sources: [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:186-211](), [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:322-350]()

---

# Page: Direct3D Implementations

# Direct3D Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMake/Packages/FindDirectX.cmake
- CMake/Packages/FindDirectX11.cmake
- CMake/Utils/FindPkgMacros.cmake
- OgreMain/include/OgreGpuProgram.h
- OgreMain/include/OgreHardwarePixelBuffer.h
- OgreMain/include/OgreHighLevelGpuProgram.h
- OgreMain/include/OgreTexture.h
- OgreMain/src/OgreGpuProgram.cpp
- OgreMain/src/OgreHardwarePixelBuffer.cpp
- OgreMain/src/OgreHighLevelGpuProgram.cpp
- OgreMain/src/OgreTexture.cpp
- OgreMain/src/OgreUnifiedHighLevelGpuProgram.cpp
- PlugIns/CgProgramManager/include/OgreCgProgram.h
- PlugIns/CgProgramManager/src/OgreCgProgram.cpp
- RenderSystems/Direct3D11/CMakeLists.txt
- RenderSystems/Direct3D11/include/OgreD3D11Device.h
- RenderSystems/Direct3D11/include/OgreD3D11HLSLProgram.h
- RenderSystems/Direct3D11/include/OgreD3D11HardwarePixelBuffer.h
- RenderSystems/Direct3D11/include/OgreD3D11Mappings.h
- RenderSystems/Direct3D11/include/OgreD3D11Texture.h
- RenderSystems/Direct3D11/include/OgreD3D11TextureManager.h
- RenderSystems/Direct3D11/src/OgreD3D11Device.cpp
- RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp
- RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp
- RenderSystems/Direct3D11/src/OgreD3D11Mappings.cpp
- RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp
- RenderSystems/Direct3D11/src/OgreD3D11TextureManager.cpp
- RenderSystems/Direct3D9/CMakeLists.txt
- RenderSystems/Direct3D9/include/OgreD3D9Device.h
- RenderSystems/Direct3D9/include/OgreD3D9DeviceManager.h
- RenderSystems/Direct3D9/include/OgreD3D9Driver.h
- RenderSystems/Direct3D9/include/OgreD3D9GpuProgram.h
- RenderSystems/Direct3D9/include/OgreD3D9HLSLProgram.h
- RenderSystems/Direct3D9/include/OgreD3D9HardwareBuffer.h
- RenderSystems/Direct3D9/include/OgreD3D9HardwarePixelBuffer.h
- RenderSystems/Direct3D9/include/OgreD3D9Mappings.h
- RenderSystems/Direct3D9/include/OgreD3D9MultiRenderTarget.h
- RenderSystems/Direct3D9/include/OgreD3D9Prerequisites.h
- RenderSystems/Direct3D9/include/OgreD3D9Resource.h
- RenderSystems/Direct3D9/include/OgreD3D9ResourceManager.h
- RenderSystems/Direct3D9/include/OgreD3D9Texture.h
- RenderSystems/Direct3D9/include/OgreD3D9VertexDeclaration.h
- RenderSystems/Direct3D9/src/OgreD3D9Device.cpp
- RenderSystems/Direct3D9/src/OgreD3D9DeviceManager.cpp
- RenderSystems/Direct3D9/src/OgreD3D9GpuProgram.cpp
- RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp
- RenderSystems/Direct3D9/src/OgreD3D9HardwareBuffer.cpp
- RenderSystems/Direct3D9/src/OgreD3D9HardwarePixelBuffer.cpp
- RenderSystems/Direct3D9/src/OgreD3D9Mappings.cpp
- RenderSystems/Direct3D9/src/OgreD3D9ResourceManager.cpp
- RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp
- RenderSystems/Direct3D9/src/OgreD3D9VertexDeclaration.cpp
- RenderSystems/GLSupport/include/OgreGLTextureCommon.h
- RenderSystems/GLSupport/src/OgreGLTextureCommon.cpp
- RenderSystems/Metal/src/OgreMetalHardwarePixelBuffer.mm

</details>



This page documents the Direct3D rendering system implementations in OGRE. It covers the Direct3D 11 (D3D11) and Direct3D 9 (D3D9) render systems, detailing device management, HLSL shader compilation, texture handling, hardware buffers, and device loss recovery.

## Overview of Direct3D Support in OGRE

OGRE supports multiple Direct3D API versions through dedicated render system plugins. Each implementation follows OGRE's `RenderSystem` abstraction while providing access to version-specific features.

- **Direct3D 11**: Modern rendering pipeline supporting Feature Levels from 9.1 up to 12.1 and Shader Model 5.0.
- **Direct3D 9**: Legacy support for older systems, providing fixed-function emulation and Shader Model 3.0.

Sources: [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:39-40](), [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:31-32]()

## Architecture Overview

The following diagram bridges the abstract OGRE Core entities to the specific Direct3D implementations.

```mermaid
classDiagram
    class RenderSystem {
        <<abstract>>
    }
    class D3D11RenderSystem {
        -D3D11Device mDevice
        +createRenderWindow()
        +setShaders()
    }
    class D3D9RenderSystem {
        -D3D9Device* mDevice
        +setShaders()
    }
    class Texture {
        <<abstract>>
    }
    class D3D11Texture {
        -ComPtr~ID3D11Resource~ mpTex
        -ComPtr~ID3D11ShaderResourceView~ mpShaderResourceView
        +createInternalResourcesImpl()
    }
    class D3D9Texture {
        -IDirect3DBaseTexture9* mpNormTex
        +createInternalResourcesImpl()
    }
    class HighLevelGpuProgram {
        <<abstract>>
    }
    class D3D11HLSLProgram {
        -MicroCode mMicroCode
        -ComPtr~ID3D11VertexShader~ mVertexShader
        +compileMicrocode()
    }
    class D3D9HLSLProgram {
        -LPD3DXBUFFER mMicroCode
        +compileMicrocode()
    }

    RenderSystem <|-- D3D11RenderSystem
    RenderSystem <|-- D3D9RenderSystem
    Texture <|-- D3D11Texture
    Texture <|-- D3D9Texture
    HighLevelGpuProgram <|-- D3D11HLSLProgram
    HighLevelGpuProgram <|-- D3D9HLSLProgram
```

Sources: [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:47-50](), [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:41-47](), [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:48-58](), [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:28-32]()

## Direct3D 11 Implementation

### HLSL Shader Compilation and Management
`D3D11HLSLProgram` manages the lifecycle of HLSL shaders. It handles compilation from source or loading pre-compiled microcode from a cache.

- **Compilation**: The `compileMicrocode` function invokes the D3D compiler with specific flags such as `mColumnMajorMatrices` [RenderSystems/Direct3D11/include/OgreD3D11HLSLProgram.h:93]() and `mEnableBackwardsCompatibility` [RenderSystems/Direct3D11/include/OgreD3D11HLSLProgram.h:94]().
- **Microcode Caching**: To improve load times, OGRE hashes the shader source and syntax code. If a match is found in `GpuProgramManager`, it retrieves the microcode via `getMicrocodeFromCache` [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:93-96]().
- **Reflection**: After compilation, `analizeMicrocode` [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:146]() extracts constant buffer layouts and input/output signatures to populate `GpuConstantDefinition` structures.

### Texture and Surface Handling
`D3D11Texture` wraps the `ID3D11Resource`. It supports 1D, 2D, 3D, and Cube textures [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:145-163]().

- **Internal Resources**: `createInternalResourcesImpl` [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:119]() selects the closest supported DXGI format using `D3D11Mappings::_getPF` [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:131]().
- **Views**: The implementation creates `ID3D11ShaderResourceView` for sampling and `ID3D11UnorderedAccessView` for compute/UAV usage [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:111-112]().

### Hardware Pixel Buffers
`D3D11HardwarePixelBuffer` provides access to texture data.

- **Locking**: The `lockImpl` function maps the resource using `ID3D11DeviceContext::Map` [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:103]().
- **Staging Buffers**: For resources that cannot be mapped directly (e.g., those with `HBU_GPU_ONLY` usage), a staging buffer is created and synchronized via `CopySubresourceRegion` [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:124-126]().

Sources: [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:60-81](), [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:119-143](), [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:96-113]()

## Direct3D 9 Implementation

### HLSL and Assembler Support
`D3D9HLSLProgram` utilizes `D3DXCompileShader` [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:181]() to produce microcode.

- **Target Profiles**: It supports profiles like `vs_2_0` and `ps_2_0` [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:113-114]().
- **Constant Tables**: Unlike D3D11's constant buffers, D3D9 uses a `LPD3DXCONSTANTTABLE` to map named parameters to hardware registers [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:178]().

### Device Management and Recovery
Direct3D 9 requires explicit handling of "Device Lost" scenarios (e.g., when a user presses Alt-Tab).

- **D3D9Device**: The `D3D9Device` class manages the `IDirect3DDevice9` pointer and its capabilities.
- **Resource Management**: `D3D9ResourceManager` tracks all resources (textures, buffers) created on a device. When a device is lost, it triggers `unload()` on resources in `D3DPOOL_DEFAULT`.
- **Restoration**: After the device is reset, resources are reloaded via `D3D9Texture::notifyDeviceRestored` [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:57]().

Sources: [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:120-191](), [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:62-80](), [RenderSystems/Direct3D9/src/OgreD3D9Device.cpp:30-40]()

## Data Flow: Shader Parameter Binding

This diagram illustrates how constants flow from OGRE's `GpuProgramParameters` into the Direct3D pipeline.

```mermaid
flowchart LR
    subgraph OgreCore ["Ogre Core"]
        Params["GpuProgramParameters"]
        AutoParams["Auto Constant Definitions"]
    end

    subgraph D3D11_Backend ["D3D11 Backend"]
        D3D11Prog["D3D11HLSLProgram"]
        CB["ID3D11Buffer (Constant Buffer)"]
        D3D11Device["ID3D11DeviceContext"]
    end

    subgraph D3D9_Backend ["D3D9 Backend"]
        D3D9Prog["D3D9HLSLProgram"]
        ConstTable["LPD3DXCONSTANTTABLE"]
        D3D9Device["IDirect3DDevice9"]
    end

    Params -->|updates| D3D11Prog
    D3D11Prog -->|Map/Unmap| CB
    CB -->|VSSetConstantBuffers| D3D11Device

    Params -->|updates| D3D9Prog
    D3D9Prog -->|SetDefaults/SetValue| ConstTable
    ConstTable -->|SetVertexShaderConstantF| D3D9Device
```

Sources: [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:150-152](), [RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp:103-106](), [OgreMain/include/OgreGpuProgramParams.h:34-37]()

## Implementation Details

### Mapping OGRE Types to Direct3D
The `D3D11Mappings` and `D3D9Mappings` classes provide static utility functions to convert OGRE enums to API-specific flags.

| OGRE Type | D3D11 Equivalent | D3D9 Equivalent |
| :--- | :--- | :--- |
| `SceneBlendFactor` | `D3D11_BLEND` | `D3D_BLEND` |
| `CompareFunction` | `D3D11_COMPARISON_FUNC` | `D3DCMPFUNC` |
| `TextureAddressingMode` | `D3D11_TEXTURE_ADDRESS_MODE` | `D3DTEXTUREADDRESS` |
| `StencilOperation` | `D3D11_STENCIL_OP` | `D3DSTENCILOP` |

Sources: [RenderSystems/Direct3D11/src/OgreD3D11Mappings.cpp:35-54](), [RenderSystems/Direct3D11/src/OgreD3D11Mappings.cpp:92-114](), [RenderSystems/Direct3D9/src/OgreD3D9Mappings.cpp:30-45]()

### Texture Usage and Pools
OGRE's `TextureUsage` enum is mapped to Direct3D's usage and pool flags:
- `TU_STATIC`: Maps to `D3DPOOL_MANAGED` in D3D9 [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:52]() and default usage in D3D11.
- `TU_DYNAMIC`: Maps to `D3DUSAGE_DYNAMIC` and `D3DPOOL_DEFAULT` in D3D9 [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:53]().
- `TU_RENDERTARGET`: Triggers the creation of Render Target Views (RTV) or Depth Stencil Views (DSV) [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:135]().

Sources: [OgreMain/include/OgreTexture.h:48-87](), [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:135-142](), [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:51-58]()

---

# Page: OpenGL Implementations

# OpenGL Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMake/InstallDependencies.cmake
- CMake/Packages/FindCg.cmake
- CMake/Packages/FindFreeImage.cmake
- CMake/Utils/OgreFindFrameworks.cmake
- Components/MeshLodGenerator/include/OgreSmallVector.h
- Components/MeshLodGenerator/src/OgreSmallVector.cpp
- OgreMain/include/OgreMurmurHash3.h
- OgreMain/include/OgrePixelFormat.h
- OgreMain/src/OgreMurmurHash3.cpp
- OgreMain/src/OgrePixelFormat.cpp
- OgreMain/src/OgrePixelFormatDescriptions.h
- RenderSystems/GL/CMakeLists.txt
- RenderSystems/GL/include/OgreGLFBORenderTexture.h
- RenderSystems/GL/include/OgreGLFrameBufferObject.h
- RenderSystems/GL/include/OgreGLHardwarePixelBuffer.h
- RenderSystems/GL/include/OgreGLPixelFormat.h
- RenderSystems/GL/include/OgreGLStateCacheManager.h
- RenderSystems/GL/include/OgreGLTexture.h
- RenderSystems/GL/include/OgreGLTextureManager.h
- RenderSystems/GL/src/GLSL/include/OgreGLSLLinkProgram.h
- RenderSystems/GL/src/GLSL/include/OgreGLSLLinkProgramManager.h
- RenderSystems/GL/src/GLSL/include/OgreGLSLProgram.h
- RenderSystems/GL/src/GLSL/src/OgreGLSLLinkProgram.cpp
- RenderSystems/GL/src/GLSL/src/OgreGLSLLinkProgramManager.cpp
- RenderSystems/GL/src/GLSL/src/OgreGLSLProgram.cpp
- RenderSystems/GL/src/OgreGLFBORenderTexture.cpp
- RenderSystems/GL/src/OgreGLFrameBufferObject.cpp
- RenderSystems/GL/src/OgreGLHardwarePixelBuffer.cpp
- RenderSystems/GL/src/OgreGLPixelFormat.cpp
- RenderSystems/GL/src/OgreGLStateCacheManager.cpp
- RenderSystems/GL/src/OgreGLTexture.cpp
- RenderSystems/GL/src/OgreGLTextureManager.cpp
- RenderSystems/GL3Plus/CMakeLists.txt
- RenderSystems/GL3Plus/include/GL/gl3w.h
- RenderSystems/GL3Plus/include/GL/glcorearb.h
- RenderSystems/GL3Plus/include/OgreGL3PlusFBORenderTexture.h
- RenderSystems/GL3Plus/include/OgreGL3PlusFrameBufferObject.h
- RenderSystems/GL3Plus/include/OgreGL3PlusHardwarePixelBuffer.h
- RenderSystems/GL3Plus/include/OgreGL3PlusPixelFormat.h
- RenderSystems/GL3Plus/include/OgreGL3PlusStateCacheManager.h
- RenderSystems/GL3Plus/include/OgreGL3PlusTexture.h
- RenderSystems/GL3Plus/include/OgreGL3PlusTextureBuffer.h
- RenderSystems/GL3Plus/include/OgreGL3PlusTextureManager.h
- RenderSystems/GL3Plus/src/GLSL/include/OgreGLSLExtSupport.h
- RenderSystems/GL3Plus/src/GLSL/include/OgreGLSLMonolithicProgram.h
- RenderSystems/GL3Plus/src/GLSL/include/OgreGLSLProgram.h
- RenderSystems/GL3Plus/src/GLSL/include/OgreGLSLProgramManager.h
- RenderSystems/GL3Plus/src/GLSL/include/OgreGLSLSeparableProgram.h
- RenderSystems/GL3Plus/src/GLSL/include/OgreGLSLShader.h
- RenderSystems/GL3Plus/src/GLSL/src/OgreGLSLMonolithicProgram.cpp
- RenderSystems/GL3Plus/src/GLSL/src/OgreGLSLProgram.cpp
- RenderSystems/GL3Plus/src/GLSL/src/OgreGLSLProgramManager.cpp
- RenderSystems/GL3Plus/src/GLSL/src/OgreGLSLSeparableProgram.cpp
- RenderSystems/GL3Plus/src/GLSL/src/OgreGLSLShader.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusFBORenderTexture.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusFrameBufferObject.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusHardwarePixelBuffer.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusPixelFormat.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusStateCacheManager.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusTextureBuffer.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusTextureManager.cpp
- RenderSystems/GL3Plus/src/gl3w.c
- RenderSystems/GLES2/CMakeLists.txt
- RenderSystems/GLES2/include/EAGL/OgreEAGL2Support.h
- RenderSystems/GLES2/include/EAGL/OgreEAGL2Window.h
- RenderSystems/GLES2/include/EAGL/OgreEAGLES2Context.h
- RenderSystems/GLES2/include/OgreGLES2FBORenderTexture.h
- RenderSystems/GLES2/include/OgreGLES2FrameBufferObject.h
- RenderSystems/GLES2/include/OgreGLES2HardwarePixelBuffer.h
- RenderSystems/GLES2/include/OgreGLES2PixelFormat.h
- RenderSystems/GLES2/include/OgreGLES2Prerequisites.h
- RenderSystems/GLES2/include/OgreGLES2StateCacheManager.h
- RenderSystems/GLES2/include/OgreGLES2Texture.h
- RenderSystems/GLES2/src/EAGL/OgreEAGL2Support.mm
- RenderSystems/GLES2/src/EAGL/OgreEAGL2View.mm
- RenderSystems/GLES2/src/EAGL/OgreEAGL2ViewController.mm
- RenderSystems/GLES2/src/EAGL/OgreEAGL2Window.mm
- RenderSystems/GLES2/src/EAGL/OgreEAGLES2Context.mm
- RenderSystems/GLES2/src/GLSLES/include/OgreGLSLESLinkProgram.h
- RenderSystems/GLES2/src/GLSLES/include/OgreGLSLESProgram.h
- RenderSystems/GLES2/src/GLSLES/include/OgreGLSLESProgramCommon.h
- RenderSystems/GLES2/src/GLSLES/include/OgreGLSLESProgramManager.h
- RenderSystems/GLES2/src/GLSLES/include/OgreGLSLESProgramPipeline.h
- RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESLinkProgram.cpp
- RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESProgram.cpp
- RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESProgramCommon.cpp
- RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESProgramManager.cpp
- RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESProgramPipeline.cpp
- RenderSystems/GLES2/src/OgreGLES2FBORenderTexture.cpp
- RenderSystems/GLES2/src/OgreGLES2FrameBufferObject.cpp
- RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp
- RenderSystems/GLES2/src/OgreGLES2PixelFormat.cpp
- RenderSystems/GLES2/src/OgreGLES2StateCacheManager.cpp
- RenderSystems/GLES2/src/OgreGLES2Texture.cpp
- RenderSystems/GLES2/src/OgreGLES2TextureManager.cpp
- RenderSystems/GLSupport/CMakeLists.txt
- RenderSystems/GLSupport/include/EGL/Android/OgreAndroidEGLWindow.h
- RenderSystems/GLSupport/include/EGL/Emscripten/OgreEmscriptenEGLWindow.h
- RenderSystems/GLSupport/include/EGL/OgreEGLContext.h
- RenderSystems/GLSupport/include/EGL/OgreEGLSupport.h
- RenderSystems/GLSupport/include/EGL/OgreEGLWindow.h
- RenderSystems/GLSupport/include/EGL/WIN32/OgreWin32EGLWindow.h
- RenderSystems/GLSupport/include/GLSL/OgreGLSLPreprocessor.h
- RenderSystems/GLSupport/include/GLSL/OgreGLSLProgramCommon.h
- RenderSystems/GLSupport/include/GLSL/OgreGLSLProgramManagerCommon.h
- RenderSystems/GLSupport/include/GLSL/OgreGLSLShaderCommon.h
- RenderSystems/GLSupport/include/GLX/OgreGLXContext.h
- RenderSystems/GLSupport/include/GLX/OgreGLXGLSupport.h
- RenderSystems/GLSupport/include/GLX/OgreGLXWindow.h
- RenderSystems/GLSupport/include/OSX/OgreOSXCocoaContext.h
- RenderSystems/GLSupport/include/OSX/OgreOSXCocoaView.h
- RenderSystems/GLSupport/include/OSX/OgreOSXCocoaWindow.h
- RenderSystems/GLSupport/include/OSX/OgreOSXGLSupport.h
- RenderSystems/GLSupport/include/OgreGLContext.h
- RenderSystems/GLSupport/include/OgreGLNativeSupport.h
- RenderSystems/GLSupport/include/OgreGLRenderTexture.h
- RenderSystems/GLSupport/include/OgreGLStateCacheManagerCommon.h
- RenderSystems/GLSupport/include/OgreGLUniformCache.h
- RenderSystems/GLSupport/include/win32/OgreWin32Context.h
- RenderSystems/GLSupport/include/win32/OgreWin32GLSupport.h
- RenderSystems/GLSupport/include/win32/OgreWin32Prerequisites.h
- RenderSystems/GLSupport/include/win32/OgreWin32Window.h
- RenderSystems/GLSupport/src/EGL/Android/OgreAndroidEGLWindow.cpp
- RenderSystems/GLSupport/src/EGL/Emscripten/OgreEmscriptenEGLWindow.cpp
- RenderSystems/GLSupport/src/EGL/OgreEGLContext.cpp
- RenderSystems/GLSupport/src/EGL/OgreEGLSupport.cpp
- RenderSystems/GLSupport/src/EGL/OgreEGLWindow.cpp
- RenderSystems/GLSupport/src/EGL/WIN32/OgreWin32EGLWindow.cpp
- RenderSystems/GLSupport/src/EGL/X11/OgreX11EGLWindow.cpp
- RenderSystems/GLSupport/src/GLSL/OgreGLSLPreprocessor.cpp
- RenderSystems/GLSupport/src/GLSL/OgreGLSLProgramCommon.cpp
- RenderSystems/GLSupport/src/GLSL/OgreGLSLProgramManagerCommon.cpp
- RenderSystems/GLSupport/src/GLSL/OgreGLSLShaderCommon.cpp
- RenderSystems/GLSupport/src/GLX/OgreGLXGLSupport.cpp
- RenderSystems/GLSupport/src/GLX/OgreGLXWindow.cpp
- RenderSystems/GLSupport/src/OSX/OgreOSXCocoaContext.mm
- RenderSystems/GLSupport/src/OSX/OgreOSXCocoaView.mm
- RenderSystems/GLSupport/src/OSX/OgreOSXCocoaWindow.mm
- RenderSystems/GLSupport/src/OSX/OgreOSXGL3PlusSupport.mm
- RenderSystems/GLSupport/src/OgreGLRenderTexture.cpp
- RenderSystems/GLSupport/src/win32/OgreWin32Context.cpp
- RenderSystems/GLSupport/src/win32/OgreWin32GLSupport.cpp
- RenderSystems/GLSupport/src/win32/OgreWin32Window.cpp
- Tests/Components/PageCoreTests.cpp
- Tests/Components/PropertyTests.cpp
- Tests/Components/TerrainTests.cpp
- Tests/RenderSystems/GLSupport/GLSLTests.cpp

</details>



This page documents the various OpenGL implementations available in OGRE, explaining their architecture, capabilities, and differences. It covers how OGRE abstracts different versions of OpenGL (classic OpenGL, modern OpenGL 3+, and OpenGL ES 2.0) to provide a consistent rendering API across platforms.

For information about the overall rendering system architecture, see [RenderSystem Architecture](#3.1).

## Supported OpenGL Variants

OGRE supports three main OpenGL variants through dedicated render system implementations:

```mermaid
graph TD
    subgraph "OGRE OpenGL Implementations"
        GL["GL
        Classic OpenGL
        (pre-3.0)"]
        
        GL3Plus["GL3Plus
        Modern OpenGL
        (3.0+)"]
        
        GLES2["GLES2
        OpenGL ES 2.0
        (Mobile/Embedded)"]
    end
    
    RenderSystem["AbstractRenderSystem"] --> GL
    RenderSystem --> GL3Plus
    RenderSystem --> GLES2
```

### OpenGL (GL)
The classic OpenGL implementation targets OpenGL before version 3.0. It provides support for fixed-function pipelines and relies on extensions for advanced features.

### OpenGL 3+ (GL3Plus)
The modern OpenGL implementation targets OpenGL 3.0 and above. It uses a shader-based pipeline, supports texture arrays, and modern features like `glTexStorage2D` for immutable textures [RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp:143-160]().

### OpenGL ES 2.0 (GLES2)
The mobile-focused implementation targets OpenGL ES 2.0. It includes specific logic for mobile context loss [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:164-168]() and platform windowing via EGL, EAGL, and Android-specific implementations.

**Sources:**
- [RenderSystems/GL/src/OgreGLTexture.cpp:1-50]()
- [RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp:42-76]()
- [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:39-72]()

## Architecture and Shared Support Layer

The OpenGL implementations utilize a shared `GLSupport` layer to abstract platform-specific windowing and context creation (WGL on Windows, GLX on Linux, Cocoa on macOS, EGL on Android/Emscripten, and EAGL on iOS).

### Platform Windowing Implementations

| Platform | Windowing Class | Support Class |
| :--- | :--- | :--- |
| **Linux (X11)** | `GLXWindow` | `GLXGLSupport` |
| **Windows** | `Win32Window` | `Win32GLSupport` |
| **macOS** | `OSXCocoaWindow` | `OSXCocoaSupport` |
| **iOS** | `EAGL2Window` | `EAGL2Support` |
| **Android/Emscripten** | `AndroidEGLWindow` / `EmscriptenEGLWindow` | `EGLSupport` |

The `EAGL2Window` for iOS specifically manages a `CAEAGLLayer` and handles orientation and scaling [RenderSystems/GLES2/src/EAGL/OgreEAGL2Window.mm:159-200]().

**Sources:**
- [RenderSystems/GLES2/src/EAGL/OgreEAGL2Window.mm:55-105]()
- [RenderSystems/GLSupport/src/GLX/OgreGLXWindow.cpp:1-100]()
- [RenderSystems/GLSupport/src/EGL/Android/OgreAndroidEGLWindow.cpp:1-50]()

## Shader Management (GLSL)

OGRE manages GLSL shaders through a hierarchy of classes that handle compilation, linking, and uniform updates.

```mermaid
graph TD
    subgraph "Shader Management Entities"
        Manager["GLSLESProgramManager"]
        Program["GLSLESProgram"]
        Linker["GLSLESLinkProgram"]
        Pipeline["GLSLESProgramPipeline"]
    end

    Manager -->|extracts| Program
    Linker -->|uses| Program
    Linker -->|glLinkProgram| Program
    Pipeline -->|glUseProgramStages| Linker
```

### Linking and Microcode Caching
The `GLSLESLinkProgram` (and its GL3Plus equivalent) handles the actual linking of vertex and fragment shaders. It supports microcode caching to skip compilation on subsequent runs [RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESLinkProgram.cpp:63-73]().

### Uniform Updates
Uniforms are extracted from linked programs and updated via `GLSLESProgramManager::extractUniforms` [RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESLinkProgram.cpp:159-179](). The `StateCacheManager` is used to minimize redundant `glUseProgram` calls.

**Sources:**
- [RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESLinkProgram.cpp:121-156]()
- [RenderSystems/GL/src/GLSL/src/OgreGLSLLinkProgram.cpp:95-136]()
- [RenderSystems/GLES2/src/GLSLES/src/OgreGLSLESProgram.cpp:1-100]()

## Texture and Pixel Handling

### Texture Creation
Textures are created using `glGenTextures` and configured via the `StateCacheManager` [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:104-107](). OGRE handles swizzling for formats like `PF_L8` or `PF_A8` to map them correctly to modern GL `RED` components [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:129-155]().

### Hardware Pixel Buffers
`GLHardwarePixelBufferCommon` provides the base for `TextureBuffer` and `RenderBuffer`. 
- **Upload**: Data is transferred via `glTexSubImage2D` or PBOs if supported [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:170-195]().
- **Blit**: `blitFromMemory` handles format conversion via `PixelUtil::bulkPixelConversion` [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:50-77]().

**Sources:**
- [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:74-125]()
- [RenderSystems/GL3Plus/src/OgreGL3PlusTextureBuffer.cpp:115-147]()
- [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:118-157]()

## FBO Render Textures

Off-screen rendering is managed via Frame Buffer Objects (FBO).

```mermaid
classDiagram
    class GLES2FBOManager {
        +createRenderTexture()
        +bind()
        -mTempFBO: GLuint
    }
    class GLES2FrameBufferObject {
        -mFB: GLuint
        -mMultisampleFB: GLuint
        +initialise()
        +bindSurface()
    }
    class GLES2FBORenderTexture {
        +notifyOnContextLost()
        +notifyOnContextReset()
    }
    GLES2FBOManager --> GLES2FrameBufferObject : manages
    GLES2FBORenderTexture --> GLES2FrameBufferObject : uses
```

### Multisample Handling
If multisampling is enabled, the system creates a separate `mMultisampleFB` and uses `glRenderbufferStorageMultisample` (or the Apple-specific extension equivalent) [RenderSystems/GLES2/src/OgreGLES2FrameBufferObject.cpp:143-154](). The result is later blitted to the main FBO.

### Context Management
On Android and Emscripten, FBOs must be recreated when the context is lost. The `notifyOnContextLost` and `notifyOnContextReset` functions handle this lifecycle [RenderSystems/GLES2/src/OgreGLES2FrameBufferObject.cpp:62-83]().

**Sources:**
- [RenderSystems/GLES2/src/OgreGLES2FBORenderTexture.cpp:106-138]()
- [RenderSystems/GLES2/src/OgreGLES2FrameBufferObject.cpp:85-141]()
- [RenderSystems/GL3Plus/src/OgreGL3PlusFBORenderTexture.cpp:1-100]()

## State Cache Management

To avoid redundant OpenGL state changes, OGRE uses a `StateCacheManager`. This class tracks the currently bound textures, programs, and pipeline states.

- **Texture Binding**: `bindGLTexture` checks if the texture is already bound to the target [RenderSystems/GLES2/src/OgreGLES2StateCacheManager.cpp:1-50]().
- **Parameters**: `setTexParameteri` filters redundant calls to `glTexParameteri`.

**Sources:**
- [RenderSystems/GLES2/src/OgreGLES2StateCacheManager.cpp:1-100]()
- [RenderSystems/GL3Plus/src/OgreGL3PlusStateCacheManager.cpp:1-100]()
- [RenderSystems/GL/src/OgreGLStateCacheManager.cpp:1-100]()

## Feature Comparison and Formats

OGRE maps its internal `PixelFormat` to OpenGL internal formats via `GLPixelFormatDescription` tables.

| OGRE Format | GL Internal Format (GLES2/GL3+) |
| :--- | :--- |
| `PF_L8` | `GL_R8` (with swizzle) |
| `PF_A8` | `GL_R8` (with swizzle) |
| `PF_BYTE_RGBA` | `GL_RGBA8` |
| `PF_DEPTH16` | `GL_DEPTH_COMPONENT16` |

**Sources:**
- [RenderSystems/GLES2/src/OgreGLES2PixelFormat.cpp:42-85]()
- [OgreMain/src/OgrePixelFormat.cpp:105-150]()
- [RenderSystems/GL3Plus/src/OgreGL3PlusPixelFormat.cpp:1-100]()

---

# Page: Vulkan and Metal Implementations

# Vulkan and Metal Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- OgreMain/include/OgreRenderSystemCapabilities.h
- OgreMain/src/OgreRenderSystemCapabilities.cpp
- OgreMain/src/OgreRenderSystemCapabilitiesSerializer.cpp
- RenderSystems/Metal/include/OgreMetalRenderSystem.h
- RenderSystems/Metal/src/OgreMetalRenderSystem.mm
- RenderSystems/Tiny/include/OgreTinyRenderSystem.h
- RenderSystems/Tiny/src/OgreTinyRenderSystem.cpp
- RenderSystems/Vulkan/CMakeLists.txt
- RenderSystems/Vulkan/include/OgreVulkanDevice.h
- RenderSystems/Vulkan/include/OgreVulkanMappings.h
- RenderSystems/Vulkan/include/OgreVulkanPlugin.h
- RenderSystems/Vulkan/include/OgreVulkanPrerequisites.h
- RenderSystems/Vulkan/include/OgreVulkanQueue.h
- RenderSystems/Vulkan/include/OgreVulkanRenderPassDescriptor.h
- RenderSystems/Vulkan/include/OgreVulkanRenderSystem.h
- RenderSystems/Vulkan/include/OgreVulkanTextureGpu.h
- RenderSystems/Vulkan/include/OgreVulkanTextureGpuManager.h
- RenderSystems/Vulkan/include/OgreVulkanTextureGpuWindow.h
- RenderSystems/Vulkan/include/OgreVulkanWindow.h
- RenderSystems/Vulkan/src/OgreVulkanDevice.cpp
- RenderSystems/Vulkan/src/OgreVulkanMappings.cpp
- RenderSystems/Vulkan/src/OgreVulkanPlugin.cpp
- RenderSystems/Vulkan/src/OgreVulkanQueue.cpp
- RenderSystems/Vulkan/src/OgreVulkanRenderPassDescriptor.cpp
- RenderSystems/Vulkan/src/OgreVulkanRenderSystem.cpp
- RenderSystems/Vulkan/src/OgreVulkanTextureGpu.cpp
- RenderSystems/Vulkan/src/OgreVulkanTextureGpuManager.cpp
- RenderSystems/Vulkan/src/OgreVulkanTextureGpuWindow.cpp
- RenderSystems/Vulkan/src/OgreVulkanWindow.cpp
- RenderSystems/Vulkan/src/vma.cpp
- Tests/OgreMain/src/RenderSystemCapabilitiesTests.cpp

</details>



The Vulkan and Metal render systems in OGRE represent modern, low-overhead graphics API implementations. Unlike older APIs (OpenGL/Direct3D 9), these systems require explicit management of GPU resources, command buffers, and synchronization.

## Vulkan RenderSystem

The Vulkan implementation is centered around the `VulkanRenderSystem` class, which manages the `VkInstance`, physical devices, and logical device lifecycle [RenderSystems/Vulkan/src/OgreVulkanRenderSystem.cpp:102-130]().

### Device and Queue Management
Vulkan operations are executed via `VulkanQueue`. The engine typically utilizes a graphics queue for rendering and copy operations [RenderSystems/Vulkan/src/OgreVulkanTextureGpu.cpp:82-105]().

*   **`VulkanDevice`**: Wraps the `VkDevice` and handles the creation of queues and resource managers [RenderSystems/Vulkan/include/OgreVulkanDevice.h]().
*   **`VulkanQueue`**: Manages `VkCommandBuffer` submission and synchronization primitives like semaphores [RenderSystems/Vulkan/include/OgreVulkanQueue.h]().

### Render Passes and Framebuffers
Vulkan requires explicit `VkRenderPass` and `VkFramebuffer` objects. OGRE abstracts these using the `VulkanRenderPassDescriptor`.

*   **Caching**: To avoid runtime overhead, OGRE caches `VkRenderPass` and `VkPipeline` objects using hashes derived from the render target state [RenderSystems/Vulkan/src/OgreVulkanRenderSystem.cpp:124-126]().
*   **FBO Management**: `VulkanFrameBufferDescMap` stores reusable framebuffer descriptions to minimize object creation [RenderSystems/Vulkan/src/OgreVulkanRenderPassDescriptor.cpp:60-75]().

### Vulkan Architecture Diagram

The following diagram illustrates the relationship between OGRE's abstract rendering entities and the Vulkan-specific implementation classes.

Title: Vulkan Implementation Entity Mapping
```mermaid
graph TD
    subgraph "OGRE Core"
        RS["RenderSystem"]
        RT["RenderTarget"]
        TEX["Texture"]
    end

    subgraph "Vulkan Backend"
        VKRS["VulkanRenderSystem"]
        VKW["VulkanWindow"]
        VKRPD["VulkanRenderPassDescriptor"]
        VKTG["VulkanTextureGpu"]
        VKD["VulkanDevice"]
        VKQ["VulkanQueue"]
    end

    RS --> VKRS
    RT --> VKW
    TEX --> VKTG
    
    VKRS --> VKD
    VKD --> VKQ
    VKW --> VKRPD
    VKRPD --> VKQ
    
    VKTG -.->|"vkCmdCopyImage"| VKQ
```
Sources: [RenderSystems/Vulkan/src/OgreVulkanRenderSystem.cpp:102-130](), [RenderSystems/Vulkan/src/OgreVulkanRenderPassDescriptor.cpp:42-50](), [RenderSystems/Vulkan/src/OgreVulkanTextureGpu.cpp:47-65]()

## Metal RenderSystem

The Metal render system provides a high-performance backend for Apple platforms (macOS, iOS, tvOS). It follows a similar modern pattern to Vulkan but utilizes Objective-C++ and Apple's specific synchronization primitives.

### Command Encoding
The `MetalRenderSystem` manages an `id<MTLRenderCommandEncoder>` for the current frame [RenderSystems/Metal/include/OgreMetalRenderSystem.h:74](). 

*   **`MetalDevice`**: A wrapper around `id<MTLDevice>` and the command queue [RenderSystems/Metal/include/OgreMetalRenderSystem.h:76]().
*   **Synchronization**: Uses `dispatch_semaphore_t` (`mMainGpuSyncSemaphore`) to prevent the CPU from outrunning the GPU during frame submission [RenderSystems/Metal/src/OgreMetalRenderSystem.mm:68-70]().

### State Management
*   **PSO Caching**: Pipeline State Objects (PSOs) are cached in `mPSOCache` using a hash of the current render state [RenderSystems/Metal/include/OgreMetalRenderSystem.h:84-85]().
*   **Depth/Stencil**: Managed via `MTLDepthStencilDescriptor` and `id<MTLDepthStencilState>` [RenderSystems/Metal/include/OgreMetalRenderSystem.h:53-55]().

### Metal Component Interaction

Title: Metal Render System Data Flow
```mermaid
graph LR
    subgraph "Application Loop"
        B["_beginFrame()"]
        R["_render()"]
        E["_endFrame()"]
    end

    subgraph "Metal Internals"
        SEM["mMainGpuSyncSemaphore"]
        ENC["id<MTLRenderCommandEncoder>"]
        PSO["mPSOCache"]
        DEV["MetalDevice"]
    end

    B -->|"wait"| SEM
    B -->|"create"| ENC
    R -->|"lookup"| PSO
    R -->|"encode"| ENC
    E -->|"commit"| DEV
    E -->|"signal"| SEM
```
Sources: [RenderSystems/Metal/src/OgreMetalRenderSystem.mm:55-71](), [RenderSystems/Metal/include/OgreMetalRenderSystem.h:125-132]()

## Texture and Window Integration

Both systems implement a specialized windowing and texture management strategy to handle the swapchain.

### Vulkan Windowing
The `VulkanWindow` class manages the `VkSwapchainKHR`. It handles surface format selection (e.g., choosing between `SRGB` and `UNORM` formats based on hardware gamma settings) [RenderSystems/Vulkan/src/OgreVulkanWindow.cpp:73-124]().

| Component | Role |
| :--- | :--- |
| `VulkanWindow` | Manages `VkSurfaceKHR` and `VkSwapchainKHR` [RenderSystems/Vulkan/src/OgreVulkanWindow.cpp:52-66]() |
| `VulkanTextureGpuManager` | Handles allocation of `VkImage` and memory via VMA [RenderSystems/Vulkan/src/OgreVulkanTextureGpu.cpp:71-72]() |
| `VulkanHardwarePixelBuffer` | Provides `lock`/`unlock` semantics using staging buffers and `vkCmdCopyBufferToImage` [RenderSystems/Vulkan/src/OgreVulkanTextureGpu.cpp:112-148]() |

### Resource Mapping
The `VulkanMappings` class provides translation between OGRE's abstract enums and Vulkan constants for:
*   Primitive Topologies [RenderSystems/Vulkan/src/OgreVulkanMappings.cpp:36-55]()
*   Blend Factors and Operations [RenderSystems/Vulkan/src/OgreVulkanMappings.cpp:119-148]()
*   Compare Functions [RenderSystems/Vulkan/src/OgreVulkanMappings.cpp:83-99]()

## Hardware Capabilities
Modern APIs expose capabilities differently than legacy ones. OGRE queries these during initialization to populate `RenderSystemCapabilities`.

*   **Vulkan**: Capabilities are derived from `VkPhysicalDeviceFeatures` and extension support.
*   **Metal**: Capabilities are determined by the `MTLFeatureSet` (e.g., `MTLFeatureSet_iOS_GPUFamily4_v1` for depth clamping support) [RenderSystems/Metal/src/OgreMetalRenderSystem.mm:168-173]().

Sources: [OgreMain/include/OgreRenderSystemCapabilities.h:76-136](), [RenderSystems/Metal/src/OgreMetalRenderSystem.mm:121-185](), [RenderSystems/Vulkan/src/OgreVulkanRenderSystem.cpp:163-170]()

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/high-level-programs.md
- Docs/src/manual.md
- Docs/src/material-scripts.md
- Docs/src/scripts.md
- OgreMain/include/OgreGpuProgramUsage.h
- OgreMain/include/OgreMaterial.h
- OgreMain/include/OgreMaterialSerializer.h
- OgreMain/include/OgrePass.h
- OgreMain/include/OgreScriptCompiler.h
- OgreMain/include/OgreScriptTranslator.h
- OgreMain/include/OgreTechnique.h
- OgreMain/include/OgreTextureUnitState.h
- OgreMain/src/OgreBuiltinScriptTranslators.h
- OgreMain/src/OgreGpuProgramUsage.cpp
- OgreMain/src/OgreMaterial.cpp
- OgreMain/src/OgreMaterialSerializer.cpp
- OgreMain/src/OgrePass.cpp
- OgreMain/src/OgreScriptCompiler.cpp
- OgreMain/src/OgreScriptTranslator.cpp
- OgreMain/src/OgreTechnique.cpp
- OgreMain/src/OgreTextureUnitState.cpp

</details>



The Material System in OGRE is a core component responsible for defining how 3D objects appear when rendered. It provides a comprehensive framework for specifying the visual properties of surfaces, including colors, textures, blending modes, and shader programs.

## Purpose and Overview

The material system serves several key functions:
- Defines the visual appearance of rendered objects.
- Provides a hierarchical structure for organizing visual properties.
- Supports both fixed-function and programmable (shader-based) rendering pipelines.
- Enables material definitions through script files for easy modification without recompilation.
- Manages multiple implementation techniques for different hardware capabilities and LOD scenarios.

## Material System Architecture

The material system is organized in a hierarchical structure, with each level providing different aspects of control over rendering.

### Material Entity Relationship
The following diagram bridges the natural language concepts of materials to the specific C++ classes used in the OGRE codebase.

```mermaid
classDiagram
    class Material["Ogre::Material"] {
        +String mName
        +getTechnique(unsigned short index)
        +getBestTechnique()
        +load()
    }
    class Technique["Ogre::Technique"] {
        +unsigned short mLodIndex
        +unsigned short mSchemeIndex
        +isSupported()
        +_compile()
    }
    class Pass["Ogre::Pass"] {
        +ColourValue mAmbient
        +ColourValue mDiffuse
        +setAlphaRejectFunction(CompareFunction func)
        +createTextureUnitState()
    }
    class TextureUnitState["Ogre::TextureUnitState"] {
        +setTextureName(String name)
        +setSampler(SamplerPtr sampler)
    }
    class Sampler["Ogre::Sampler"] {
        +setFiltering(TextureFilterOptions filterType)
        +setAddressingMode(TextureAddressingMode tam)
    }
    class GpuProgramUsage["Ogre::GpuProgramUsage"] {
        +GpuProgramPtr mProgram
        +GpuProgramParametersSharedPtr mParameters
    }

    Material "1" *-- "1..*" Technique : "mTechniques"
    Technique "1" *-- "1..*" Pass : "mPasses"
    Pass "1" *-- "0..*" TextureUnitState : "mTextureUnitStates"
    Pass "1" o-- "0..6" GpuProgramUsage : "mProgramUsage"
    TextureUnitState "1" -- "1" Sampler : "mSampler"
```
Sources: [OgreMain/include/OgreMaterial.h:104-110](), [OgreMain/include/OgreTechnique.h:34-45](), [OgreMain/include/OgrePass.h:105-133](), [OgreMain/include/OgreTextureUnitState.h:49-54](), [OgreMain/include/OgreGpuProgramUsage.h:40-45]()

### Material Compilation Pipeline
When a material is requested, it undergoes a compilation process to determine which techniques are supported by the current `RenderSystemCapabilities`.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MM as "Ogre::MaterialManager"
    participant SC as "Ogre::ScriptCompiler"
    participant M as "Ogre::Material"
    participant T as "Ogre::Technique"
    
    App->>MM: "parseScript(stream, group)"
    MM->>SC: "compile(str, name, group)"
    SC-->>MM: "Material objects (AST Translation)"
    App->>M: "load()"
    M->>T: "_compile()"
    T->>T: "checkHardwareSupport()"
    T-->>M: "mIsSupported = true/false"
    M-->>App: "Material ready"
```
Sources: [OgreMain/src/OgreScriptCompiler.cpp:222-250](), [OgreMain/src/OgreMaterial.cpp:130-160](), [OgreMain/src/OgreTechnique.cpp:70-85]()

## Key Components

### Material
The top-level container (`Ogre::Material`) that represents a complete material definition. A material may contain multiple techniques to support different hardware capabilities or LOD (Level of Detail) requirements. It inherits from `Resource` and is managed by `MaterialManager`.

Sources: [OgreMain/include/OgreMaterial.h:104-120](), [OgreMain/src/OgreMaterial.cpp:50-80]()

### Technique
A specific implementation of a material (`Ogre::Technique`). Each technique represents one way to achieve the visual effect. OGRE selects the best technique based on the current scheme (e.g., "Default", "ShadowCaster") and LOD index.

Sources: [OgreMain/src/OgreTechnique.cpp:34-55](), [OgreMain/include/OgreTechnique.h:100-120]()

### Pass
A single rendering iteration (`Ogre::Pass`). Complex visual effects often require multiple passes. Each pass defines its own set of rendering states (blending, depth check), textures, and GPU programs.

Sources: [OgreMain/src/OgrePass.cpp:121-177](), [OgreMain/include/OgrePass.h:105-170]()

### TextureUnitState
Defines a single texture and how it's applied within a pass (`Ogre::TextureUnitState`). It manages the texture name, coordinate sets, and references an `Ogre::Sampler` for filtering and addressing modes.

Sources: [OgreMain/src/OgreTextureUnitState.cpp:120-152](), [OgreMain/include/OgreTextureUnitState.h:120-150]()

## Material Scripts
Material scripts provide a text-based format for defining materials. Scripts are processed by the `ScriptCompiler` using a pipeline of Lexer -> Parser -> AST -> Translator.

- **Material Scripts**: For details on the script format and the `MaterialSerializer` for round-trip serialization, see [Material Scripts](#4.1).
- **Script Translators**: The `MaterialTranslator` and `TechniqueTranslator` convert Abstract Syntax Tree (AST) nodes into C++ objects.

Sources: [OgreMain/src/OgreScriptCompiler.cpp:1-100](), [OgreMain/src/OgreScriptTranslator.cpp:48-130](), [OgreMain/src/OgreMaterialSerializer.cpp:42-100]()

## GPU Program Integration
For advanced effects, materials can use custom shader programs. OGRE manages these through the `GpuProgram` hierarchy, supporting languages like HLSL and GLSL.

- **Shader Programs**: Covers `HighLevelGpuProgram` compilation, microcode caching, and parameter mapping. For details, see [Shader Programs](#4.2).

Sources: [Docs/src/high-level-programs.md:1-40](), [OgreMain/include/OgreGpuProgram.h:50-100]()

## Runtime Shader System (RTSS)
The RTSS component (`Ogre::RTShaderSystem`) enables dynamic shader generation. It allows developers to use fixed-function-like properties (e.g., `lighting_stage per_pixel`) that are automatically translated into shaders at runtime.

- **Runtime Shader System**: Covers `SubRenderState` building blocks and advanced effects like hardware skinning and PSSM shadows. For details, see [Runtime Shader System](#4.3).

Sources: [Docs/src/rtss.md:1-50](), [OgreMain/src/OgreScriptTranslator.cpp:40-45]()

## Fixed-Function Properties
OGRE supports standard fixed-function attributes for compatibility and simplicity.

| Property | Code Entity | Description |
|----------|-------------|-------------|
| `ambient` | `Pass::setAmbient` | Ambient color reflectance [OgreMain/src/OgrePass.cpp:322-330]() |
| `diffuse` | `Pass::setDiffuse` | Diffuse color reflectance [OgreMain/src/OgrePass.cpp:332-340]() |
| `specular` | `Pass::setSpecular` | Specular highlight color and shininess [OgreMain/src/OgrePass.cpp:342-350]() |
| `scene_blend` | `Pass::setSceneBlending` | Alpha blending and additive modes [OgreMain/src/OgrePass.cpp:540-560]() |
| `depth_check` | `Pass::setDepthCheckEnabled` | Toggle depth buffer testing [OgreMain/src/OgrePass.cpp:450-455]() |

Sources: [OgreMain/src/OgrePass.cpp:322-560](), [OgreMain/include/OgrePass.h:140-160]()

---

# Page: Material Scripts

# Material Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/high-level-programs.md
- Docs/src/manual.md
- Docs/src/material-scripts.md
- Docs/src/scripts.md
- OgreMain/include/OgreCompositionPass.h
- OgreMain/include/OgreCompositionTechnique.h
- OgreMain/include/OgreCompositor.h
- OgreMain/include/OgreCompositorChain.h
- OgreMain/include/OgreCompositorInstance.h
- OgreMain/include/OgreCompositorManager.h
- OgreMain/include/OgreGpuProgramUsage.h
- OgreMain/include/OgreMaterial.h
- OgreMain/include/OgreMaterialManager.h
- OgreMain/include/OgreMaterialSerializer.h
- OgreMain/include/OgrePass.h
- OgreMain/include/OgreScriptCompiler.h
- OgreMain/include/OgreScriptTranslator.h
- OgreMain/include/OgreTechnique.h
- OgreMain/include/OgreTextureUnitState.h
- OgreMain/src/OgreBuiltinScriptTranslators.h
- OgreMain/src/OgreCompositionPass.cpp
- OgreMain/src/OgreCompositionTechnique.cpp
- OgreMain/src/OgreCompositor.cpp
- OgreMain/src/OgreCompositorChain.cpp
- OgreMain/src/OgreCompositorInstance.cpp
- OgreMain/src/OgreCompositorManager.cpp
- OgreMain/src/OgreGpuProgramUsage.cpp
- OgreMain/src/OgreMaterial.cpp
- OgreMain/src/OgreMaterialManager.cpp
- OgreMain/src/OgreMaterialSerializer.cpp
- OgreMain/src/OgrePass.cpp
- OgreMain/src/OgreScriptCompiler.cpp
- OgreMain/src/OgreScriptLexer.cpp
- OgreMain/src/OgreScriptLexer.h
- OgreMain/src/OgreScriptParser.cpp
- OgreMain/src/OgreScriptParser.h
- OgreMain/src/OgreScriptTranslator.cpp
- OgreMain/src/OgreTechnique.cpp
- OgreMain/src/OgreTextureUnitState.cpp

</details>



Material scripts offer the ability to define complex materials in a text format that can be reused easily. Instead of setting up materials in code using the `Material` and `TextureUnitState` classes, they are stored in `.material` files and loaded by the engine when required.

## Overview

Material scripts are parsed into a library of definitions. A key design point is that textures and GPU resources are not loaded during the parsing process; only the definition is stored. Resources are loaded only when the material is actually used for rendering, or when `Material::load()` is explicitly called [Docs/src/material-scripts.md:3-8]().

```mermaid
graph TD
    subgraph "Script Pipeline"
    A["Material Script (.material)"] --> B["ScriptLexer"]
    B --> C["ScriptParser (CST)"]
    C --> D["ScriptCompiler (AST)"]
    D --> E["ScriptTranslator"]
    end

    subgraph "Ogre Objects"
    E --> F["Material"]
    F --> G["Technique"]
    G --> H["Pass"]
    H --> I["TextureUnitState"]
    end

    subgraph "Serialization"
    F --> J["MaterialSerializer"]
    J --> K["Output Script"]
    end
```
Sources: [OgreMain/src/OgreScriptCompiler.cpp:325-364](), [OgreMain/src/OgreScriptTranslator.cpp:544-561]()

## The Script Compiler Pipeline

The script system uses a multi-stage pipeline to transform text into engine objects.

### 1. Lexer and Parser
The `ScriptLexer` breaks the source text into tokens. The `ScriptParser` then organizes these tokens into a **Concrete Syntax Tree (CST)** consisting of `ConcreteNode` objects [OgreMain/include/OgreScriptCompiler.h:61-73]().

### 2. Abstract Syntax Tree (AST)
The `ScriptCompiler` converts the CST into an **Abstract Syntax Tree (AST)**. The AST consists of specialized nodes:
- `ObjectAbstractNode`: Represents a block like `material`, `technique`, or `pass` [OgreMain/include/OgreScriptCompiler.h:136-148]().
- `PropertyAbstractNode`: Represents a property line like `diffuse 1 0 0` [OgreMain/include/OgreScriptCompiler.h:160-170]().
- `AtomAbstractNode`: Represents a single value or keyword [OgreMain/include/OgreScriptCompiler.h:119-128]().
- `ImportAbstractNode`: Handles script imports [OgreMain/include/OgreScriptCompiler.h:185-193]().

### 3. Translation
The `ScriptTranslator` subclasses (e.g., `MaterialTranslator`, `TechniqueTranslator`, `PassTranslator`) iterate through the AST and call the appropriate C++ methods on Ogre objects [OgreMain/src/OgreScriptTranslator.cpp:544-561]().

Sources: [OgreMain/src/OgreScriptCompiler.cpp:39-183](), [OgreMain/include/OgreScriptCompiler.h:49-205]()

## Script Inheritance and Variables

### Inheritance
Scripts support object-level inheritance using the `:` syntax. When an object inherits from another, the compiler performs a "merge" of the AST nodes [Docs/src/scripts.md:52-68]().
- **Material Inheritance**: `material Child : Parent` copies all techniques and properties from the parent.
- **Abstract Objects**: Materials can be marked as `abstract` to serve as templates that are not instantiated themselves [OgreMain/src/OgreScriptCompiler.cpp:63-65]().

### Variable Expansion
Scripts support variables defined with the `set` keyword. Variables are referenced using the `$variable` syntax. The `ScriptCompiler` handles variable substitution during the AST conversion phase [OgreMain/src/OgreScriptCompiler.cpp:94-119]().

```mermaid
graph LR
    subgraph "Variable Scope"
    Node["ObjectAbstractNode"] -- "mEnv" --> Vars["std::map<String, String>"]
    end
    Node -- "parent" --> Parent["Parent Node"]
    Parent -- "mEnv" --> PVars["Parent Variables"]
```
Sources: [OgreMain/src/OgreScriptCompiler.cpp:94-124](), [OgreMain/include/OgreScriptCompiler.h:138-157]()

## Core Material Components

### Technique
A `Technique` encapsulates one way of rendering an object. Materials can contain multiple techniques for hardware fallback or LOD [OgreMain/src/OgreTechnique.cpp:60-80]().
- **LOD Strategy**: Techniques can be assigned to specific LOD indices using `lod_index` [Docs/src/material-scripts.md:183-195]().
- **Scheme**: Allows categorizing techniques (e.g., "Default", "Depth", "Glow") for different render passes [OgreMain/src/OgreTechnique.cpp:218-221]().

### Pass
A `Pass` represents a single rendering call. It defines the pipeline state:
- **Fixed-Function Properties**: `ambient`, `diffuse`, `specular`, `emissive`, and `shininess` [OgreMain/src/OgrePass.cpp:121-174]().
- **Pipeline State**: `depth_check`, `depth_write`, `cull_mode`, and `scene_blend` [OgreMain/include/OgrePass.h:151-165]().
- **Light Iteration**: `iterate_per_light` allows a pass to be executed multiple times for different lights [OgreMain/src/OgrePass.cpp:624-630]().

### TextureUnitState
Defines a single texture layer within a pass.
- **Sampler State**: Managed via the `Sampler` class, covering `filtering` (bilinear, trilinear, anisotropic) and `addressing_mode` (wrap, clamp, mirror) [OgreMain/src/OgreTextureUnitState.cpp:39-51]().
- **Texture Effects**: Includes `scroll_anim`, `rotate_anim`, and `wave_xform` for automated UV manipulation [OgreMain/src/OgreTextureUnitState.cpp:183-192]().
- **Content Type**: Can be `named` (file-based), `shadow` (auto-bound shadow map), or `compositor` [OgreMain/include/OgreTextureUnitState.h:230-245]().

Sources: [OgreMain/src/OgrePass.cpp:121-177](), [OgreMain/src/OgreTextureUnitState.cpp:120-152](), [OgreMain/include/OgreTextureUnitState.h:54-150]()

## Material Serialization

The `MaterialSerializer` provides "round-trip" capability, allowing runtime `Material` objects to be written back into `.material` script format [OgreMain/src/OgreMaterialSerializer.cpp:42-55]().

### Key Functions
- `exportMaterial`: Exports a single material to a file [OgreMain/src/OgreMaterialSerializer.cpp:48-55]().
- `queueForExport`: Adds a material to an internal buffer for batch writing [OgreMain/src/OgreMaterialSerializer.cpp:99-107]().
- `writeMaterial`: The core internal logic that traverses the Material -> Technique -> Pass -> TextureUnitState hierarchy and generates formatted text [OgreMain/src/OgreMaterialSerializer.cpp:121-142]().

```mermaid
sequenceDiagram
    participant App
    participant MS as MaterialSerializer
    participant M as Material
    App->>MS: exportMaterial(materialPtr, filename)
    MS->>M: getName()
    MS->>MS: writeMaterial()
    loop For each Technique
        MS->>MS: writeTechnique()
        loop For each Pass
            MS->>MS: writePass()
            loop For each TextureUnit
                MS->>MS: writeTextureUnit()
            end
        end
    end
    MS->>App: File Written
```
Sources: [OgreMain/src/OgreMaterialSerializer.cpp:48-107](), [OgreMain/include/OgreMaterialSerializer.h:42-60]()

## Script Events and Listeners

The `ScriptCompilerListener` allows applications to intercept the compilation process.
- `importFile`: Customizes how files are resolved during `import` statements [OgreMain/src/OgreScriptCompiler.cpp:190-193]().
- `preConversion` / `postConversion`: Hooks before and after the AST is translated into objects [OgreMain/src/OgreScriptCompiler.cpp:195-203]().
- `handleEvent`: Responds to specific compiler events, such as `ProcessResourceNameScriptCompilerEvent` used for texture aliasing [OgreMain/src/OgreScriptTranslator.cpp:48-71]().

Sources: [OgreMain/src/OgreScriptCompiler.cpp:186-221](), [OgreMain/include/OgreScriptCompiler.h:207-235]()

---

# Page: Shader Programs

# Shader Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Overlay/include/OgreFontManager.h
- OgreMain/include/OgreAutoParamDataSource.h
- OgreMain/include/OgreGpuProgram.h
- OgreMain/include/OgreGpuProgramManager.h
- OgreMain/include/OgreGpuProgramParams.h
- OgreMain/include/OgreHighLevelGpuProgram.h
- OgreMain/include/OgreHighLevelGpuProgramManager.h
- OgreMain/include/OgreMeshManager.h
- OgreMain/include/OgreSkeletonManager.h
- OgreMain/include/OgreTextureManager.h
- OgreMain/src/OgreAutoParamDataSource.cpp
- OgreMain/src/OgreGpuProgram.cpp
- OgreMain/src/OgreGpuProgramManager.cpp
- OgreMain/src/OgreGpuProgramParams.cpp
- OgreMain/src/OgreHighLevelGpuProgram.cpp
- OgreMain/src/OgreMeshManager.cpp
- OgreMain/src/OgreTextureManager.cpp
- OgreMain/src/OgreUnifiedHighLevelGpuProgram.cpp
- PlugIns/CgProgramManager/include/OgreCgProgram.h
- PlugIns/CgProgramManager/src/OgreCgProgram.cpp
- RenderSystems/Direct3D11/include/OgreD3D11HLSLProgram.h
- RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp
- RenderSystems/Direct3D9/include/OgreD3D9GpuProgram.h
- RenderSystems/Direct3D9/include/OgreD3D9HLSLProgram.h
- RenderSystems/Direct3D9/src/OgreD3D9GpuProgram.cpp
- RenderSystems/Direct3D9/src/OgreD3D9HLSLProgram.cpp

</details>



This page documents OGRE's shader program system, which provides the infrastructure for creating, managing, and executing programs that run on the GPU. The shader program system sits at the intersection of the material system (described in Material Scripts) and the rendering system (described in RenderSystem Architecture), acting as the bridge that translates high-level material descriptions into executable GPU code.

## Overview

OGRE's shader program architecture is designed with multiple abstraction layers to support different graphics APIs, shader languages, and compilation models while providing a unified interface for the rest of the engine.

### System Class Hierarchy

The following diagram illustrates the relationship between the core classes in the shader management system.

Title: Shader Management Class Hierarchy
```mermaid
classDiagram
    class GpuProgram {
        <<Resource>>
        +mType: GpuProgramType
        +mSyntaxCode: String
        +getType()
        +isSupported()
        +createParameters()
    }
    
    class HighLevelGpuProgram {
        +mEntryPoint: String
        +mPreprocessorDefines: String
        +loadHighLevel()
        +createLowLevelImpl()
    }
    
    class GpuProgramParameters {
        +setNamedConstant()
        +setAutoConstant()
        +copyConstantsFrom()
    }
    
    class GpuProgramManager {
        <<Singleton>>
        +createProgram()
        +isMicrocodeAvailableInCache()
        +getMicrocodeFromCache()
    }

    class UnifiedHighLevelGpuProgram {
        +addDelegate()
        +_getDelegate()
    }
    
    class D3D11HLSLProgram
    class D3D9HLSLProgram
    class CgProgram
    
    GpuProgram <|-- HighLevelGpuProgram
    HighLevelGpuProgram <|-- D3D11HLSLProgram
    HighLevelGpuProgram <|-- D3D9HLSLProgram
    HighLevelGpuProgram <|-- CgProgram
    HighLevelGpuProgram <|-- UnifiedHighLevelGpuProgram
    
    GpuProgram --> GpuProgramParameters : creates
    GpuProgramManager --> GpuProgram : manages
```

Sources: [OgreMain/include/OgreGpuProgram.h:74-116](), [OgreMain/include/OgreHighLevelGpuProgram.h:64-76](), [OgreMain/src/OgreGpuProgram.cpp:96-103](), [OgreMain/src/OgreHighLevelGpuProgram.cpp:72-78](), [OgreMain/src/OgreGpuProgramManager.cpp:127-142]()

## GPU Program Types

OGRE supports various types of GPU programs, each serving a specific purpose in the graphics pipeline:

| Program Type | Enum Value | Description |
|--------------|------------|-------------|
| Vertex Program | `GPT_VERTEX_PROGRAM` | Processes individual vertices (transformations, lighting) |
| Fragment Program | `GPT_FRAGMENT_PROGRAM` | Processes pixel fragments (coloring, texturing) |
| Geometry Program | `GPT_GEOMETRY_PROGRAM` | Processes primitives (can create/modify geometry) |
| Domain Program | `GPT_DOMAIN_PROGRAM` | Evaluates tessellated patches (D3D11 tessellation) |
| Hull Program | `GPT_HULL_PROGRAM` | Controls tessellation (D3D11 tessellation) |
| Mesh Program | `GPT_MESH_PROGRAM` | Modern mesh shading (D3D12/Vulkan style) |
| Compute Program | `GPT_COMPUTE_PROGRAM` | General-purpose computation on the GPU |
| Task Program | `GPT_TASK_PROGRAM` | Used for task scheduling in modern APIs |

Sources: [OgreMain/include/OgreGpuProgram.h:48-63]()

## Program Parameter System

OGRE provides a flexible mechanism for passing data to shader programs through the `GpuProgramParameters` class. This handles both manual values and automatic engine-derived values.

### Parameter Mapping and Constants

Title: Parameter Data Flow
```mermaid
flowchart LR
    subgraph "Logic Space"
        NC["GpuNamedConstants"]
        CD["GpuConstantDefinition"]
    end

    subgraph "Parameter Storage"
        GPP["GpuProgramParameters"]
        ACD["AutoConstantDefinition"]
    end

    subgraph "Data Source"
        APDS["AutoParamDataSource"]
    end

    GPP -- "uses names from" --> NC
    NC -- "contains" --> CD
    GPP -- "updates via" --> APDS
    GPP -- "defines autos via" --> ACD
```

Sources: [OgreMain/include/OgreGpuProgramParams.h:146-160](), [OgreMain/include/OgreGpuProgramParams.h:616-650](), [OgreMain/src/OgreGpuProgramParams.cpp:36-72](), [OgreMain/src/OgreAutoParamDataSource.cpp:37-72]()

### Auto Constants

Auto constants allow shaders to automatically receive values from the engine state. The `AutoParamDataSource` class acts as the provider for this data, lazily updating matrices and lighting info only when needed.

Key `AutoConstantType` values include:
* `ACT_WORLD_MATRIX`: The current world transformation. [OgreMain/src/OgreGpuProgramParams.cpp:37]()
* `ACT_VIEWPROJ_MATRIX`: Combined view and projection. [OgreMain/src/OgreGpuProgramParams.cpp:56]()
* `ACT_LIGHT_DIFFUSE_COLOUR`: Diffuse color of a specific light. [OgreMain/src/OgreGpuProgramParams.cpp:89]()
* `ACT_FOG_PARAMS`: Fog density and range. [OgreMain/src/OgreGpuProgramParams.cpp:77]()

Sources: [OgreMain/src/OgreGpuProgramParams.cpp:36-120](), [OgreMain/src/OgreAutoParamDataSource.cpp:108-148]()

## High-Level Programs

`HighLevelGpuProgram` provides the infrastructure for shaders written in languages like HLSL, GLSL, or Cg. Unlike low-level assembly programs, these require a compilation step.

### HLSL Programs (Direct3D 11)

The `D3D11HLSLProgram` manages the compilation of HLSL source into microcode using the D3D compiler API.

1. **Compilation**: Triggered in `compileMicrocode()`. It populates preprocessor defines and compiler flags (e.g., `D3DXSHADER_PACKMATRIX_COLUMNMAJOR`). [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:259-320]()
2. **Reflection**: After compilation, `analizeMicrocode()` uses D3D reflection interfaces to automatically discover constant buffers, variables, and their types to populate `GpuNamedConstants`. [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:446-520]()
3. **Microcode Caching**: OGRE can bypass the slow compilation step by retrieving previously compiled blobs from the `GpuProgramManager` cache using a hash of the source and settings. [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:93-148]()

### Cg Programs

The `CgProgram` implementation allows for cross-platform shaders. It often uses a "delegate" system where it may create a specialized HLSL or GLSL program to handle the actual rendering if the Cg runtime isn't used directly for the target API. [PlugIns/CgProgramManager/src/OgreCgProgram.cpp:89-100]()

### Unified Programs

The `UnifiedHighLevelGpuProgram` allows developers to define a single program name that points to multiple implementations (e.g., one HLSL, one GLSL). At runtime, OGRE picks the first implementation supported by the active `RenderSystem`. [OgreMain/src/OgreUnifiedHighLevelGpuProgram.cpp:45-70]()

## Loading and Compilation Pipeline

Title: Shader Loading Pipeline
```mermaid
sequenceDiagram
    participant RM as ResourceManager
    participant GP as GpuProgram
    participant HLGP as HighLevelGpuProgram
    participant GPM as GpuProgramManager

    RM->>GP: prepare()
    GP->>GP: prepareImpl() (Load source from file)
    RM->>GP: load()
    GP->>HLGP: loadHighLevel()
    HLGP->>GPM: isMicrocodeAvailableInCache(hash)
    alt Cache Hit
        GPM-->>HLGP: getMicrocodeFromCache()
    else Cache Miss
        HLGP->>HLGP: compileMicrocode()
        HLGP->>GPM: addMicrocodeToCache()
    end
    HLGP->>HLGP: createLowLevelImpl()
```

Sources: [OgreMain/src/OgreGpuProgram.cpp:157-163](), [OgreMain/src/OgreHighLevelGpuProgram.cpp:80-96](), [RenderSystems/Direct3D11/src/OgreD3D11HLSLProgram.cpp:60-75]()

## Parameter Binding and Updates

During the rendering loop, parameters are updated via `_updateAutoParams`. This method checks the `GpuParamVariability` (e.g., `GPV_PER_OBJECT`, `GPV_GLOBAL`) to determine which constants need refreshing.

* **Variability**: Parameters are flagged as global, per-object, or light-dependent. [OgreMain/include/OgreGpuProgramParams.h:126-140]()
* **Dirty Tracking**: `AutoParamDataSource` tracks dirty states for matrices and camera positions to avoid redundant calculations. [OgreMain/src/OgreAutoParamDataSource.cpp:95-148]()

Sources: [OgreMain/include/OgreGpuProgramParams.h:159-160](), [OgreMain/src/OgreAutoParamDataSource.cpp:37-72](), [OgreMain/src/OgreGpuProgramParams.cpp:489-532]()

---

# Page: Runtime Shader System

# Runtime Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/MeshLodGenerator/include/OgreLodPrerequisites.h
- Components/MeshLodGenerator/include/OgreMeshLodGenerator.h
- Components/MeshLodGenerator/src/OgreMeshLodGenerator.cpp
- Components/MeshLodGenerator/src/OgreMeshLodPrecompiledHeaders.h
- Components/RTShaderSystem/include/OgreShaderExHardwareSkinning.h
- Components/RTShaderSystem/include/OgreShaderExLayeredBlending.h
- Components/RTShaderSystem/include/OgreShaderFFPRenderState.h
- Components/RTShaderSystem/include/OgreShaderFFPTexturing.h
- Components/RTShaderSystem/include/OgreShaderFunction.h
- Components/RTShaderSystem/include/OgreShaderFunctionAtom.h
- Components/RTShaderSystem/include/OgreShaderGenerator.h
- Components/RTShaderSystem/include/OgreShaderParameter.h
- Components/RTShaderSystem/include/OgreShaderPrerequisites.h
- Components/RTShaderSystem/include/OgreShaderProgram.h
- Components/RTShaderSystem/include/OgreShaderProgramManager.h
- Components/RTShaderSystem/include/OgreShaderProgramWriter.h
- Components/RTShaderSystem/include/OgreShaderRenderState.h
- Components/RTShaderSystem/include/OgreShaderScriptTranslator.h
- Components/RTShaderSystem/src/OgreShaderCGProgramWriter.cpp
- Components/RTShaderSystem/src/OgreShaderCGProgramWriter.h
- Components/RTShaderSystem/src/OgreShaderCookTorranceLighting.cpp
- Components/RTShaderSystem/src/OgreShaderCookTorranceLighting.h
- Components/RTShaderSystem/src/OgreShaderExDualQuaternionSkinning.cpp
- Components/RTShaderSystem/src/OgreShaderExDualQuaternionSkinning.h
- Components/RTShaderSystem/src/OgreShaderExHardwareSkinning.cpp
- Components/RTShaderSystem/src/OgreShaderExHardwareSkinningTechnique.cpp
- Components/RTShaderSystem/src/OgreShaderExHardwareSkinningTechnique.h
- Components/RTShaderSystem/src/OgreShaderExIntegratedPSSM3.cpp
- Components/RTShaderSystem/src/OgreShaderExIntegratedPSSM3.h
- Components/RTShaderSystem/src/OgreShaderExLayeredBlending.cpp
- Components/RTShaderSystem/src/OgreShaderExLinearSkinning.cpp
- Components/RTShaderSystem/src/OgreShaderExLinearSkinning.h
- Components/RTShaderSystem/src/OgreShaderExNormalMapLighting.cpp
- Components/RTShaderSystem/src/OgreShaderExPerPixelLighting.cpp
- Components/RTShaderSystem/src/OgreShaderExTriplanarTexturing.cpp
- Components/RTShaderSystem/src/OgreShaderFFPColour.cpp
- Components/RTShaderSystem/src/OgreShaderFFPFog.cpp
- Components/RTShaderSystem/src/OgreShaderFFPLighting.cpp
- Components/RTShaderSystem/src/OgreShaderFFPTexturing.cpp
- Components/RTShaderSystem/src/OgreShaderFFPTransform.cpp
- Components/RTShaderSystem/src/OgreShaderFunction.cpp
- Components/RTShaderSystem/src/OgreShaderFunctionAtom.cpp
- Components/RTShaderSystem/src/OgreShaderGLSLProgramWriter.cpp
- Components/RTShaderSystem/src/OgreShaderGLSLProgramWriter.h
- Components/RTShaderSystem/src/OgreShaderGenerator.cpp
- Components/RTShaderSystem/src/OgreShaderParameter.cpp
- Components/RTShaderSystem/src/OgreShaderPrecompiledHeaders.h
- Components/RTShaderSystem/src/OgreShaderProgram.cpp
- Components/RTShaderSystem/src/OgreShaderProgramManager.cpp
- Components/RTShaderSystem/src/OgreShaderProgramProcessor.cpp
- Components/RTShaderSystem/src/OgreShaderProgramProcessor.h
- Components/RTShaderSystem/src/OgreShaderProgramWriter.cpp
- Components/RTShaderSystem/src/OgreShaderRenderState.cpp
- Components/RTShaderSystem/src/OgreShaderScriptTranslator.cpp
- Docs/src/rtss.md
- Media/Main/GLSL_GL3Support.glsl
- Media/Main/HLSL_SM4Support.hlsl
- Media/Main/OgreUnifiedShader.h
- Media/Main/ShadowBlend.frag
- Media/Main/ShadowBlend.vert
- Media/Main/ShadowVolumeExtude.program
- Media/RTShaderLib/FFPLib_Texturing.glsl
- Media/RTShaderLib/RTSLib_Colour.glsl
- Media/RTShaderLib/RTSLib_IBL.glsl
- Media/RTShaderLib/SGXLib_CookTorrance.glsl
- Media/RTShaderLib/SGXLib_IntegratedPSSM.glsl
- Media/RTShaderLib/SGXLib_NormalMap.glsl
- Media/RTShaderLib/SGXLib_PerPixelLighting.glsl
- Samples/ShaderSystemMultiLight/src/RTShaderSRSSegmentedLights.cpp
- Samples/ShaderSystemTexturedFog/src/RTShaderSRSTexturedFog.cpp

</details>



The Runtime Shader System (RTSS) is a component of OGRE that dynamically generates shader programs based on material properties and rendering requirements. Initially created as a drop-in replacement for the Fixed-Function Pipeline (FFP) on modern RenderSystems, it has evolved into a general framework for defining shader functionality within material scripts without manually writing shader code. [Docs/src/rtss.md:1-4]()

## Overview and Purpose

The RTSS translates high-level material properties into optimized shader code. It serves several key purposes:
*   **Automatic Generation**: Creates vertex and fragment shaders from standard `pass` and `texture_unit` definitions. [Docs/src/rtss.md:12-14]()
*   **Complexity Management**: Automatically handles shader variations for scenes with dynamic lights, fog, and skeletal animation, which could otherwise require hundreds of hand-written shaders. [Docs/src/rtss.md:8-10]()
*   **Extensibility**: Provides a modular library of shader "building blocks" (SubRenderStates) that can be reused across materials. [Docs/src/rtss.md:9-10]()

Sources: [Docs/src/rtss.md:1-30](), [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:35-56]()

## Core Architecture

The system is built around the `ShaderGenerator` singleton, which coordinates the generation process by combining various `SubRenderState` objects into a `ProgramSet`.

### Code Entity Relationship
This diagram maps the high-level system components to their specific C++ classes and internal management structures.

```mermaid
classDiagram
    class ShaderGenerator {
        <<Singleton>>
        -mProgramManager: unique_ptr~ProgramManager~
        -mProgramWriterManager: unique_ptr~ProgramWriterManager~
        -mSubRenderStateFactories: SubRenderStateFactoryMap
        +createShaderBasedTechnique(srcPass, schemeName)
        +addSubRenderStateFactory(factory)
    }
    
    class RenderState {
        -mSubRenderStateList: SubRenderStateList
        +addTemplateSubRenderState(srs)
    }
    
    class TargetRenderState {
        -mProgramSet: unique_ptr~ProgramSet~
        +acquirePrograms(pass)
        +updateGpuProgramsParams(rend, pass, source)
    }
    
    class ProgramManager {
        -mShaderList: vector~GpuProgramPtr~
        +createGpuPrograms(programSet)
    }
    
    class ProgramSet {
        -mCpuPrograms: Program*[2]
        -mGpuPrograms: GpuProgramPtr[2]
        +getCpuProgram(type)
    }

    ShaderGenerator "1" *-- "1" ProgramManager : uses
    ShaderGenerator "1" *-- "*" RenderState : manages
    RenderState <|-- TargetRenderState
    TargetRenderState "1" *-- "1" ProgramSet : owns
    ProgramManager ..> ProgramSet : populates
```

Sources: [Components/RTShaderSystem/include/OgreShaderGenerator.h:62-110](), [Components/RTShaderSystem/include/OgreShaderRenderState.h:50-131](), [Components/RTShaderSystem/src/OgreShaderProgramManager.cpp:52-79]()

## Shader Generation Data Flow

The generation process begins when a material technique with a specific scheme (defaulting to `ShaderGeneratorDefaultScheme`) is requested. [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:112-113]()

### From Material to GPU Program
The following diagram illustrates how the system traverses from a high-level `Material` to the final `GpuProgram`.

```mermaid
flowchart TD
    Mat["Ogre::Material"] --> Pass["Ogre::Pass"]
    Pass --> SRS_Select["SubRenderState Selection"]
    
    subgraph "Building Blocks"
        SRS_Select --> FFP_Trans["FFPTransform"]
        SRS_Select --> FFP_Light["FFPLighting"]
        SRS_Select --> FFP_Tex["FFPTexturing"]
        SRS_Select --> Ext_Norm["NormalMapLighting"]
    end
    
    FFP_Trans & FFP_Light & FFP_Tex & Ext_Norm -->|resolveParameters| ProgSet["RTShader::ProgramSet"]
    
    ProgSet -->|writeSourceCode| Writer["RTShader::ProgramWriter\n(GLSL/HLSL/CG)"]
    Writer --> Source["Shader Source String"]
    
    Source -->|GpuProgramManager| GPU["Ogre::GpuProgramPtr"]
    GPU -->|Bind| Tech["RTSS Technique"]
```

Sources: [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:737-809](), [Components/RTShaderSystem/src/OgreShaderProgramManager.cpp:117-153](), [Components/RTShaderSystem/src/OgreShaderFFPTexturing.cpp:62-80]()

## Key Implementation Classes

### ProgramManager and ProgramWriter
The `ProgramManager` handles the lifecycle of generated shaders. It uses `ProgramWriter` implementations (like `GLSLProgramWriter` or `CGProgramWriter`) to turn the internal function-graph representation into string-based source code. [Components/RTShaderSystem/src/OgreShaderProgramManager.cpp:117-142]()

*   **GLSL Support**: The `GLSLProgramWriter` supports GLSL, GLSL ES, and Vulkan (SPIR-V) targets. [Components/RTShaderSystem/src/OgreShaderGLSLProgramWriter.cpp:36-53]()
*   **Unified Shaders**: The system utilizes `OgreUnifiedShader.h` to provide a cross-platform macro layer for vertex and fragment programs. [Media/Main/OgreUnifiedShader.h:9-116]()

### SubRenderState (SRS) Building Blocks
The RTSS is modular. Every effect is a `SubRenderState`:
*   **FFP Emulation**: `FFPTransform`, `FFPLighting`, `FFPTexturing`, and `FFPFog` replicate fixed-function behavior. [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:201]()
*   **Advanced Lighting**: `CookTorranceLighting` implements PBR models. [Components/RTShaderSystem/src/OgreShaderCookTorranceLighting.cpp:39-50]()
*   **Normal Mapping**: `NormalMapLighting` handles tangent, object, or parallax mapping. [Components/RTShaderSystem/src/OgreShaderExNormalMapLighting.cpp:44-50]()
*   **Shadows**: `IntegratedPSSM3` provides Parallel Split Shadow Maps support. [Components/RTShaderSystem/src/OgreShaderExIntegratedPSSM3.cpp:44-54]()
*   **Skinning**: `HardwareSkinning` supports linear and dual-quaternion skeletal animation. [Components/RTShaderSystem/src/OgreShaderExHardwareSkinning.cpp:45-55]()

Sources: [Components/RTShaderSystem/src/OgreShaderFFPLighting.cpp:38-46](), [Components/RTShaderSystem/src/OgreShaderExNormalMapLighting.cpp:41-50](), [Components/RTShaderSystem/src/OgreShaderExIntegratedPSSM3.cpp:39-54]()

## Script Integration

RTSS features are exposed via the `rtshader_system` block in material scripts. The `SGScriptTranslatorManager` maps these script blocks to the internal `ShaderGenerator` logic. [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:77-91]()

| Script Attribute | SubRenderState Class | Description |
| :--- | :--- | :--- |
| `lighting_stage ffp` | `FFPLighting` | Standard Phong lighting. |
| `lighting_stage per_pixel` | `PerPixelLighting` | Per-pixel Phong lighting. |
| `lighting_stage normal_map` | `NormalMapLighting` | Normal mapping with optional parallax. |
| `lighting_stage metal_roughness` | `CookTorranceLighting` | PBR Cook-Torrance model. |
| `integrated_pssm4` | `IntegratedPSSM3` | PSSM shadow mapping. |
| `hardware_skinning` | `HardwareSkinning` | GPU-based skeletal animation. |

Sources: [Docs/src/rtss.md:33-51](), [Components/RTShaderSystem/src/OgreShaderScriptTranslator.cpp:63-132]()

## Program Generation and Caching

The system generates a unique hash based on the generated source code and preprocessor defines to avoid redundant compilation. [Components/RTShaderSystem/src/OgreShaderProgramManager.cpp:175-185]()

1.  **CPU Program Creation**: `SubRenderState::createCpuSubPrograms` populates a `Function` with `FunctionInvocation` steps. [Components/RTShaderSystem/src/OgreShaderExNormalMapLighting.cpp:55-60]()
2.  **Parameter Resolution**: `resolveParameters` maps OGRE auto-constants (like `ACT_WORLDVIEW_MATRIX`) to shader uniforms. [Components/RTShaderSystem/src/OgreShaderFFPTexturing.cpp:83-125]()
3.  **Source Writing**: The `ProgramWriter` iterates through the function graph to generate the final GLSL/HLSL string. [Components/RTShaderSystem/src/OgreShaderGLSLProgramWriter.cpp:109-136]()
4.  **GPU Program Creation**: The source is passed to `GpuProgramManager` to create a `GpuProgramPtr`. [Components/RTShaderSystem/src/OgreShaderProgramManager.cpp:187-200]()

Sources: [Components/RTShaderSystem/src/OgreShaderProgramManager.cpp:156-185](), [Components/RTShaderSystem/src/OgreShaderParameter.cpp:176-189]()

## Initialization and Usage

To enable RTSS, the `ShaderGenerator` must be initialized and associated with a `SceneManager`.

```cpp
// 1. Initialize Singleton
RTShader::ShaderGenerator::initialize();
auto& shaderGen = RTShader::ShaderGenerator::getSingleton();

// 2. Register Scene Manager
shaderGen.addSceneManager(sceneMgr);

// 3. Set target language (e.g., "glsl", "hlsl")
shaderGen.setTargetLanguage("glsl");

// 4. Update Viewport to use RTSS scheme
viewport->setMaterialScheme(RTShader::ShaderGenerator::DEFAULT_SCHEME_NAME);
```

Sources: [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:173-187](), [Components/RTShaderSystem/include/OgreShaderGenerator.h:104-131]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Terrain/include/OgreTerrain.h
- Components/Terrain/include/OgreTerrainGroup.h
- Components/Terrain/include/OgreTerrainLayerBlendMap.h
- Components/Terrain/include/OgreTerrainLodManager.h
- Components/Terrain/include/OgreTerrainMaterialGenerator.h
- Components/Terrain/include/OgreTerrainMaterialGeneratorA.h
- Components/Terrain/include/OgreTerrainQuadTreeNode.h
- Components/Terrain/src/OgreTerrain.cpp
- Components/Terrain/src/OgreTerrainGroup.cpp
- Components/Terrain/src/OgreTerrainLayerBlendMap.cpp
- Components/Terrain/src/OgreTerrainLodManager.cpp
- Components/Terrain/src/OgreTerrainMaterialGenerator.cpp
- Components/Terrain/src/OgreTerrainMaterialGeneratorA.cpp
- Components/Terrain/src/OgreTerrainQuadTreeNode.cpp
- OgreMain/include/OgreCommon.h
- OgreMain/include/OgreHardwarePixelBuffer.h
- OgreMain/include/OgreTexture.h
- OgreMain/src/OgreHardwarePixelBuffer.cpp
- OgreMain/src/OgreTexture.cpp
- RenderSystems/Direct3D11/include/OgreD3D11HardwarePixelBuffer.h
- RenderSystems/Direct3D11/include/OgreD3D11Texture.h
- RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp
- RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp
- RenderSystems/Direct3D9/include/OgreD3D9Driver.h
- RenderSystems/Direct3D9/include/OgreD3D9HardwarePixelBuffer.h
- RenderSystems/Direct3D9/include/OgreD3D9Mappings.h
- RenderSystems/Direct3D9/include/OgreD3D9MultiRenderTarget.h
- RenderSystems/Direct3D9/include/OgreD3D9Prerequisites.h
- RenderSystems/Direct3D9/include/OgreD3D9Resource.h
- RenderSystems/Direct3D9/include/OgreD3D9Texture.h
- RenderSystems/Direct3D9/src/OgreD3D9HardwarePixelBuffer.cpp
- RenderSystems/Direct3D9/src/OgreD3D9Mappings.cpp
- RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp
- RenderSystems/GLSupport/include/OgreGLTextureCommon.h
- RenderSystems/GLSupport/src/OgreGLTextureCommon.cpp
- RenderSystems/Metal/src/OgreMetalHardwarePixelBuffer.mm

</details>



This page provides an overview of advanced rendering features in OGRE (Object-Oriented Graphics Rendering Engine) that enhance its core capabilities. These features build upon the foundational architecture described in [Core Architecture](#2) and the rendering systems covered in [Rendering Systems](#3).

## Terrain System

The Terrain component provides an editable, LOD-capable terrain system that supports efficient rendering of large landscapes. It uses a quadtree-based approach for LOD management, allowing it to render detailed terrains close to the camera while reducing detail for distant areas.

```mermaid
flowchart TD
    subgraph "Terrain Components"
        TerrainGroup["TerrainGroup
        (Manages multiple terrain tiles)"]
        Terrain["Terrain
        (Single terrain chunk)"]
        TerrainQuadTree["TerrainQuadTreeNode
        (LOD hierarchy)"]
        MatGen["TerrainMaterialGenerator
        (Abstract material generation)"]
        MatGenA["TerrainMaterialGeneratorA
        (SM2 shader implementation)"]
        
        TerrainGroup --> Terrain
        Terrain --> TerrainQuadTree
        Terrain --> MatGen
        MatGen <-- "implements" --> MatGenA
    end
    
    subgraph "Core Interfaces"
        SceneManager["SceneManager"]
        RenderableObj["Renderable"]
        MovableObj["MovableObject"]
    end
    
    SceneManager --> TerrainGroup
    TerrainQuadTree --> RenderableObj
    TerrainQuadTree --> MovableObj
```

Sources: [Components/Terrain/src/OgreTerrain.cpp:57-81](), [Components/Terrain/include/OgreTerrain.h:53-140](), [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:48-128](), [Components/Terrain/src/OgreTerrainGroup.cpp:44-62]()

### Terrain Data Structure

Terrain is represented as a heightfield grid where each vertex contains height information. The terrain system allows for efficient data management through a hierarchical structure:

- `TerrainGroup`: Manages multiple terrain tiles in a grid formation [Components/Terrain/src/OgreTerrainGroup.cpp:44-62]().
- `Terrain`: Represents a single terrain chunk with its own heightmap data [Components/Terrain/include/OgreTerrain.h:53-140]().
- `TerrainQuadTreeNode`: Manages the LOD hierarchy for rendering the terrain [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:48-88]().

```mermaid
classDiagram
    class Terrain {
        +float* mHeightData
        +float* mDeltaData
        +TerrainLayerInstanceList mLayers
        +save(StreamSerialiser& stream)
        +load(StreamSerialiser& stream)
        +prepare(ImportData& importData)
        +getHeightAtPoint(x, y)
        +_setMorphRequired(bool)
        +_setNormalMapRequired(bool)
        +_setLightMapRequired(bool)
        +_setCompositeMapRequired(bool)
    }
    
    class TerrainQuadTreeNode {
        -uint16 mOffsetX
        -uint16 mOffsetY
        -uint16 mSize
        -uint16 mBaseLod
        -uint16 mDepth
        -TerrainQuadTreeNode* mChildren[4]
        -LodLevelList mLodLevels
        +isLeaf()
        +load()
        +unload()
        +prepare()
    }
    
    class TerrainGroup {
        -TerrainSlotMap mTerrainSlots
        -uint16 mTerrainSize
        -Real mTerrainWorldSize
        -Vector3 mOrigin
        +defineTerrain(x, y, heightmap)
        +loadTerrain(x, y)
        +loadAllTerrains()
    }
    
    Terrain *-- TerrainQuadTreeNode
    TerrainGroup o-- Terrain
```

Sources: [Components/Terrain/include/OgreTerrain.h:53-140](), [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:48-118](), [Components/Terrain/src/OgreTerrainGroup.cpp:44-81]()

### Level of Detail (LOD) System

The terrain component implements an efficient LOD system based on a quadtree structure [Components/Terrain/include/OgreTerrainQuadTreeNode.h:48-79](). This allows the terrain to render with high detail close to the camera while reducing the polygon count for distant areas.

```mermaid
flowchart TD
    subgraph "LOD Management"
        direction TB
        TerrainLOD["Terrain LOD System"]
        QuadTree["Quadtree Structure"]
        LODMorph["LOD Morphing"]
        
        TerrainLOD --> QuadTree
        TerrainLOD --> LODMorph
    end
    
    subgraph "Quadtree Implementation"
        RootNode["Root Node
        (Entire Terrain)"]
        Child1["Child Node 1
        (Higher Detail)"]
        Child2["Child Node 2
        (Higher Detail)"]
        Child3["Child Node 3
        (Higher Detail)"]
        Child4["Child Node 4
        (Higher Detail)"]
        LeafNode["Leaf Node
        (Highest Detail)"]
        
        RootNode --> Child1
        RootNode --> Child2
        RootNode --> Child3
        RootNode --> Child4
        Child1 --- LeafNode
    end
    
    QuadTree --- RootNode
```

The quadtree is constructed by dividing the terrain into hierarchical tiles:

- `maxBatchSize`: Maximum batch size in vertices along one edge [Components/Terrain/src/OgreTerrain.cpp:75]().
- `minBatchSize`: Minimum batch size in vertices [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:83]().
- Height delta information is stored to determine when to switch LOD levels [Components/Terrain/include/OgreTerrainQuadTreeNode.h:136-137]().

For details, see [Terrain System](#5.1).

Sources: [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:48-118](), [Components/Terrain/include/OgreTerrainQuadTreeNode.h:48-79]()

### Material Generation System

The terrain system includes a sophisticated material generation system that handles rendering appearances, including normal mapping, specular mapping, and shadow casting.

```mermaid
classDiagram
    class TerrainMaterialGenerator {
        <<abstract>>
        +Profile* getActiveProfile()
        +generate(Terrain* terrain)
        +generateForCompositeMap(Terrain* terrain)
    }
    
    class TerrainMaterialGeneratorA {
        -bool mLightmapEnabled
        -bool mCompositeMapEnabled
        -bool mReceiveDynamicShadows
        -bool mLowLodShadows
        +SM2Profile* getActiveProfile()
        +requestOptions(Terrain* terrain)
    }
    
    class Profile {
        <<interface>>
        +generate(Terrain* terrain)
    }
    
    class SM2Profile {
        -bool mLayerNormalMappingEnabled
        -bool mLayerParallaxMappingEnabled
        -bool mLayerSpecularMappingEnabled
        +generate(Terrain* terrain)
    }
    
    TerrainMaterialGenerator <|-- TerrainMaterialGeneratorA
    TerrainMaterialGenerator *-- Profile
    TerrainMaterialGeneratorA *-- SM2Profile
    SM2Profile --|> Profile
```

Sources: [Components/Terrain/src/OgreTerrainMaterialGeneratorA.cpp:51-115](), [Components/Terrain/include/OgreTerrainMaterialGeneratorA.h:54-89]()

## Texture Management System

OGRE provides advanced texture management capabilities that bridge the gap between high-level texture usage and low-level graphics API implementations.

```mermaid
flowchart TD
    subgraph "Texture System Architecture"
        TextureMgr["TextureManager"]
        TextureBase["Texture (base class)"]
        
        D3D9Tex["D3D9Texture"]
        D3D11Tex["D3D11Texture"]
        GLTex["GL*Texture classes"]
        
        PixelBuffer["HardwarePixelBuffer"]
        D3D9PixBuf["D3D9HardwarePixelBuffer"]
        D3D11PixBuf["D3D11HardwarePixelBuffer"]
        
        TextureMgr --> TextureBase
        TextureBase --> D3D9Tex
        TextureBase --> D3D11Tex
        TextureBase --> GLTex
        
        D3D9Tex --> D3D9PixBuf
        D3D11Tex --> D3D11PixBuf
        D3D9PixBuf -.-> PixelBuffer
        D3D11PixBuf -.-> PixelBuffer
    end
    
    subgraph "User API"
        AppCode["Application Code"]
        AppCode --> TextureMgr
        AppCode --> TextureBase
    end
```

Sources: [OgreMain/src/OgreTexture.cpp:37-81](), [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:41-55](), [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:48-60]()

### Hardware Pixel Buffers

The `HardwarePixelBuffer` class and its API-specific implementations provide efficient management of texture data.

```mermaid
classDiagram
    class HardwarePixelBuffer {
        +PixelBox lock(Box lockBox, LockOptions options)
        +void unlock()
        +void blitFromMemory(PixelBox src, Box dst)
    }
    
    class D3D11HardwarePixelBuffer {
        -D3D11Texture* mParentTexture
        -D3D11Device& mDevice
        -ComPtr~ID3D11Resource~ mStagingBuffer
        +void _map(ID3D11Resource* res, D3D11_MAP flags, PixelBox& box)
        +void _mapstagingbuffer(D3D11_MAP flags, PixelBox& box)
    }
    
    HardwarePixelBuffer <|-- D3D11HardwarePixelBuffer
```

Key features of hardware pixel buffers:
1. **Locking Mechanisms**: Multiple locking options like `HBL_DISCARD` or `HBL_READ_ONLY` [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:151-171]().
2. **Staging Buffers**: Used by D3D11 implementation for efficient transfers between CPU and GPU [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:115-135]().

For details, see [Texture Management](#5.2).

Sources: [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:96-171](), [OgreMain/include/OgreHardwarePixelBuffer.h]()

## Compositor Framework

The Compositor system allows for complex post-processing effects by defining a chain of operations on the rendered scene.

- `CompositorChain`: Manages the sequence of effects applied to a viewport.
- `CompositionPass`: Defines a single rendering operation, such as a full-screen quad or a scene render.

For details, see [Compositor Framework](#5.3).

## Particle Systems and Billboards

OGRE includes a robust particle system framework for effects like fire, smoke, and explosions.

- `ParticleSystem`: The main container for emitters and affectors.
- `BillboardSet`: Optimized rendering for large numbers of camera-facing quads.

For details, see [Particle Systems and Billboards](#5.4).

## Overlay and UI System

The Overlay component is used for 2D UI elements rendered on top of the 3D scene.

- `OverlayManager`: Singleton for managing overlay lifecycle.
- `OverlayElement`: Base class for UI components like panels and text areas.

For details, see [Overlay and UI System](#5.5).

## Volume Rendering

The Volume component enables rendering of volumetric data using techniques like Marching Cubes.

- `VolumeChunk`: Manages a piece of volumetric geometry.
- `DualGrid`: Used for high-quality isosurface generation.

For details, see [Volume Rendering](#5.6).

Sources: [OgreMain/include/OgreCommon.h:133-139](), [OgreMain/include/OgreTexture.h:48-87]()

---

# Page: Terrain System

# Terrain System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Paging/include/OgreGrid2DPageStrategy.h
- Components/Paging/include/OgrePage.h
- Components/Paging/include/OgrePageManager.h
- Components/Paging/include/OgrePageStrategy.h
- Components/Paging/include/OgrePagedWorld.h
- Components/Paging/include/OgrePagedWorldSection.h
- Components/Paging/include/OgrePagingPrerequisites.h
- Components/Paging/src/OgreGrid2DPageStrategy.cpp
- Components/Paging/src/OgrePage.cpp
- Components/Paging/src/OgrePageManager.cpp
- Components/Paging/src/OgrePagedWorld.cpp
- Components/Paging/src/OgrePagedWorldSection.cpp
- Components/Terrain/include/OgreTerrain.h
- Components/Terrain/include/OgreTerrainAutoUpdateLod.h
- Components/Terrain/include/OgreTerrainGroup.h
- Components/Terrain/include/OgreTerrainLayerBlendMap.h
- Components/Terrain/include/OgreTerrainLodManager.h
- Components/Terrain/include/OgreTerrainMaterialGenerator.h
- Components/Terrain/include/OgreTerrainMaterialGeneratorA.h
- Components/Terrain/include/OgreTerrainPrerequisites.h
- Components/Terrain/include/OgreTerrainQuadTreeNode.h
- Components/Terrain/src/OgreTerrain.cpp
- Components/Terrain/src/OgreTerrainAutoUpdateLod.cpp
- Components/Terrain/src/OgreTerrainGroup.cpp
- Components/Terrain/src/OgreTerrainLayerBlendMap.cpp
- Components/Terrain/src/OgreTerrainLodManager.cpp
- Components/Terrain/src/OgreTerrainMaterialGenerator.cpp
- Components/Terrain/src/OgreTerrainMaterialGeneratorA.cpp
- Components/Terrain/src/OgreTerrainQuadTreeNode.cpp
- OgreMain/include/OgreColourValue.h
- OgreMain/include/OgreCommon.h
- OgreMain/src/OgreColourValue.cpp
- Samples/Character/include/CharacterSample.h
- Samples/Character/include/SinbadCharacterController.h
- Samples/EndlessWorld/include/EndlessWorld.h
- Samples/EndlessWorld/include/PerlinNoiseTerrainGenerator.h
- Samples/EndlessWorld/src/PerlinNoiseTerrainGenerator.cpp
- Samples/Simple/include/Terrain.h

</details>



The OGRE Terrain System provides functionality for creating, managing, and rendering large-scale terrains with efficient Level of Detail (LOD) support. This system enables high-performance terrain rendering with features including multi-layer texturing, normal mapping, shadow receiving, geomorphing, and GPU-accelerated geometry management.

## Core Components and Architecture

The Terrain System consists of several primary components working together to handle terrain rendering, LOD management, and multi-terrain coordination.

### System Entity Relationship
This diagram maps the natural language concepts of terrain management to the specific classes and entities found in the `Ogre::Terrain` component.

```mermaid
graph TD
    subgraph "Management Layer"
        Group["Ogre::TerrainGroup<br/>Tile Grid Manager"]
        Paging["Ogre::TerrainPaging<br/>Infinite World Bridge"]
    end

    subgraph "Entity Layer"
        Terrain["Ogre::Terrain<br/>Individual Tile"]
        LodMgr["Ogre::TerrainLodManager<br/>Streaming & Data Mgmt"]
    end

    subgraph "Geometry Layer"
        QuadTree["Ogre::TerrainQuadTreeNode<br/>LOD Hierarchy"]
        VertexData["Ogre::VertexData<br/>Hardware Buffers"]
    end

    subgraph "Shading Layer"
        MatGen["Ogre::TerrainMaterialGeneratorA<br/>Shader Provider"]
        BlendMap["Ogre::TerrainLayerBlendMap<br/>Alpha Splatting"]
    end
    
    Paging --> Group
    Group -->|"manages slots"| Terrain
    Terrain -->|"owns"| QuadTree
    Terrain -->|"uses"| LodMgr
    Terrain -->|"shaded by"| MatGen
    Terrain -->|"blended via"| BlendMap
    QuadTree -->|"references"| VertexData
```

Sources: [Components/Terrain/include/OgreTerrain.h:48-55](), [Components/Terrain/include/OgreTerrainGroup.h:50-71](), [Components/Terrain/include/OgreTerrainQuadTreeNode.h:80-92](), [Components/Terrain/src/OgreTerrain.cpp:136-221]()

## Terrain Data Structure

The Terrain component is built around a heightfield-based approach organized as a square grid of vertices. Each terrain chunk is represented by an instance of the `Terrain` class.

### Height Data and Serialization
The terrain uses a custom binary format for persistence, identified by the chunk ID `TERR`.

| Chunk ID | Class Constant | Description |
|-----------|----------------|-------------|
| `TERR` | `Terrain::TERRAIN_CHUNK_ID` | Main terrain data (heights, deltas) |
| `TGIN` | `Terrain::TERRAINGENERALINFO_CHUNK_ID` | Alignment, size, and world dimensions |
| `TDCL` | `Terrain::TERRAIN_LAYERDECLARATION_CHUNK_ID` | Texture sampler definitions |
| `TLIN` | `Terrain::TERRAIN_LAYERINSTANCE_CHUNK_ID` | Specific layer textures and world sizes |
| `TDDA` | `Terrain::TERRAINDERIVEDDATA_CHUNK_ID` | Precomputed normals and lightmaps |

Sources: [Components/Terrain/src/OgreTerrain.cpp:60-81](), [Components/Terrain/include/OgreTerrain.h:57-140]()

### Configuration Constraints
Terrain geometry is strictly governed by power-of-two rules to facilitate quadtree subdivision:
- **`terrainSize`**: Vertices along one edge. Must be $2^n + 1$ (e.g., 513, 1025). [Components/Terrain/include/OgreTerrain.h:71-74]()
- **`maxBatchSize`**: Maximum vertices per renderable leaf. Capped at 129 to fit 16-bit indexing ($129^2 < 65536$). [Components/Terrain/src/OgreTerrain.cpp:74-75]()
- **`minBatchSize`**: The coarsest level of detail a tile can reach before merging. [Components/Terrain/include/OgreTerrain.h:86-89]()

## Quadtree-Based LOD System

The terrain system implements LOD through a hierarchy of `TerrainQuadTreeNode` objects. This architecture collects children into larger batches as LOD decreases to reduce draw calls.

### LOD Calculation Flow
The depth of the tree and available LOD levels are derived during initialization in `Terrain::determineLodLevels`.

```mermaid
flowchart TD
    Init["Terrain::prepare(ImportData)"] --> CalcLod["Terrain::determineLodLevels()"]
    CalcLod --> CreateRoot["New TerrainQuadTreeNode (Root)"]
    CreateRoot --> Subdivide{"Size > maxBatchSize?"}
    Subdivide -- Yes --> CreateChildren["Create 4 Child Nodes"]
    Subdivide -- No --> Leaf["Mark as Leaf Node"]
    
    Leaf --> CalcDeltas["Calculate LOD Deltas (Geomorphing)"]
    CreateChildren --> Subdivide
```

Sources: [Components/Terrain/src/OgreTerrain.cpp:899-935](), [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:48-88]()

### Geomorphing
To prevent "popping" artifacts, OGRE uses geomorphing. Each vertex stores a "delta" value representing the height difference between its position in the current LOD and the next coarser LOD. The `TerrainMaterialGeneratorA` uses these deltas in the vertex shader to smoothly interpolate height during transitions.

Sources: [Components/Terrain/src/OgreTerrain.cpp:76-77](), [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:45-46](), [Components/Terrain/include/OgreTerrainQuadTreeNode.h:130-146]()

## Material System and Shading

The `TerrainMaterialGenerator` is an abstraction layer that allows different shading strategies. The default implementation, `TerrainMaterialGeneratorA`, leverages the **Runtime Shader System (RTSS)**.

### Shading Architecture
The system generates shaders dynamically based on the number of layers and active features.

```mermaid
graph LR
    subgraph "Ogre::TerrainMaterialGeneratorA"
        Profile["SM2Profile<br/>Technique Generator"]
        RTSS["RTShader::RenderState<br/>Template"]
    end

    subgraph "Shaders"
        TSurf["TerrainSurface<br/>Layer Blending"]
        TTrans["TerrainTransform<br/>LOD Geomorphing"]
    end

    Profile -->|"generate()"| Material["Ogre::Material"]
    RTSS -->|"addSubRenderState"| TSurf
    RTSS -->|"addSubRenderState"| TTrans
```

Sources: [Components/Terrain/src/OgreTerrainMaterialGeneratorA.cpp:51-87](), [Components/Terrain/include/OgreTerrainMaterialGeneratorA.h:66-81]()

### Layer Splatting
Terrain textures are organized into layers. Each layer (except the first) has a `TerrainLayerBlendMap`. 
- **Storage**: Blend maps are packed into RGBA textures (4 layers per texture). [Components/Terrain/include/OgreTerrain.h:121-124]()
- **Sampling**: `TerrainMaterialGeneratorA` expects textures in pairs: `albedo_specular` and `normal_height`. [Components/Terrain/src/OgreTerrainMaterialGeneratorA.cpp:58-61]()

## Terrain Group and Paging

For large or infinite worlds, `TerrainGroup` and `TerrainPaging` coordinate multiple `Terrain` instances.

### TerrainGroup Management
`TerrainGroup` manages a grid of terrain "slots". It handles:
- **Neighbor Synchronization**: Ensures LOD transitions and normals are consistent across tile boundaries via `Terrain::setNeighbour`. [Components/Terrain/src/OgreTerrainGroup.cpp:430-455]()
- **WorkQueue Integration**: Offloads terrain preparation and heightmap loading to background threads. [Components/Terrain/src/OgreTerrainGroup.cpp:92-96]()

### Endless World Support
The `TerrainPaging` component connects the `PageManager` to a `TerrainGroup`. 
- **`TerrainPagedWorldSection`**: A specialized section that loads/unloads terrain tiles based on camera proximity. [Samples/EndlessWorld/include/EndlessWorld.h:30-33]()
- **Procedural Generation**: Users can provide a `PageProvider` to generate terrain height data on-the-fly (e.g., using Perlin noise). [Samples/EndlessWorld/include/EndlessWorld.h:233-238]()

Sources: [Components/Terrain/src/OgreTerrainGroup.cpp:44-62](), [Components/Terrain/include/OgreTerrainGroup.h:50-71](), [Samples/EndlessWorld/include/EndlessWorld.h:17-41]()

## Key Functions for Implementation

| Task | Class::Function |
|------|-----------------|
| Define a tile | `TerrainGroup::defineTerrain(x, y, heightmap)` |
| Modify height | `Terrain::setHeightAtPoint(x, y, newHeight)` |
| Query intersection | `TerrainGroup::rayIntersects(ray)` |
| Force LOD update | `TerrainGroup::autoUpdateLodAll(force, distance)` |
| Generate Composite | `TerrainMaterialGenerator::updateCompositeMap(terrain, rect)` |

Sources: [Components/Terrain/src/OgreTerrainGroup.cpp:132-151](), [Samples/Simple/include/Terrain.h:82-101](), [Samples/EndlessWorld/include/EndlessWorld.h:85-88](), [Components/Terrain/src/OgreTerrainMaterialGenerator.cpp:142-143]()

---

# Page: Texture Management

# Texture Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/tutorials/quad_visual.png
- Docs/src/tutorials/static-geometry.md
- OgreMain/include/OgreCodec.h
- OgreMain/include/OgreHardwarePixelBuffer.h
- OgreMain/include/OgreImage.h
- OgreMain/include/OgreImageCodec.h
- OgreMain/include/OgrePixelFormat.h
- OgreMain/include/OgreTexture.h
- OgreMain/src/OgreASTCCodec.cpp
- OgreMain/src/OgreASTCCodec.h
- OgreMain/src/OgreCodec.cpp
- OgreMain/src/OgreDDSCodec.cpp
- OgreMain/src/OgreDDSCodec.h
- OgreMain/src/OgreETCCodec.cpp
- OgreMain/src/OgreETCCodec.h
- OgreMain/src/OgreHardwarePixelBuffer.cpp
- OgreMain/src/OgreImage.cpp
- OgreMain/src/OgrePVRTCCodec.cpp
- OgreMain/src/OgrePVRTCCodec.h
- OgreMain/src/OgrePixelFormat.cpp
- OgreMain/src/OgrePixelFormatDescriptions.h
- OgreMain/src/OgreTexture.cpp
- PlugIns/Assimp/CMakeLists.txt
- PlugIns/Assimp/include/OgreAssimpLoader.h
- PlugIns/Assimp/src/AssimpLoader.cpp
- PlugIns/EXRCodec/include/OgreEXRCodec.h
- PlugIns/EXRCodec/src/OgreEXRCodec.cpp
- PlugIns/FreeImageCodec/include/OgreFreeImageCodec.h
- PlugIns/FreeImageCodec/src/OgreFreeImageCodec.cpp
- PlugIns/GLSLang/CMakeLists.txt
- PlugIns/GLSLang/include/OgreGLSLangProgramManager.h
- PlugIns/GLSLang/src/OgreGLSLang.cpp
- PlugIns/GLSLang/src/gl_types.h
- PlugIns/RsImageCodec/include/OgreRsImageCodec.h
- PlugIns/RsImageCodec/src/OgreRsImageCodec.cpp
- PlugIns/STBICodec/CMakeLists.txt
- PlugIns/STBICodec/include/OgreSTBICodec.h
- PlugIns/STBICodec/src/OgreSTBICodec.cpp
- PlugIns/STBICodec/src/stbi/stb_image.h
- PlugIns/STBICodec/src/stbi/stb_image_write.h
- RenderSystems/Direct3D11/include/OgreD3D11HardwarePixelBuffer.h
- RenderSystems/Direct3D11/include/OgreD3D11Texture.h
- RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp
- RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp
- RenderSystems/Direct3D9/include/OgreD3D9Driver.h
- RenderSystems/Direct3D9/include/OgreD3D9HardwarePixelBuffer.h
- RenderSystems/Direct3D9/include/OgreD3D9Mappings.h
- RenderSystems/Direct3D9/include/OgreD3D9MultiRenderTarget.h
- RenderSystems/Direct3D9/include/OgreD3D9Prerequisites.h
- RenderSystems/Direct3D9/include/OgreD3D9Resource.h
- RenderSystems/Direct3D9/include/OgreD3D9Texture.h
- RenderSystems/Direct3D9/src/OgreD3D9HardwarePixelBuffer.cpp
- RenderSystems/Direct3D9/src/OgreD3D9Mappings.cpp
- RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp
- RenderSystems/GL/include/OgreGLHardwarePixelBuffer.h
- RenderSystems/GL/include/OgreGLPixelFormat.h
- RenderSystems/GL/include/OgreGLTexture.h
- RenderSystems/GL/include/OgreGLTextureManager.h
- RenderSystems/GL/src/OgreGLHardwarePixelBuffer.cpp
- RenderSystems/GL/src/OgreGLPixelFormat.cpp
- RenderSystems/GL/src/OgreGLTexture.cpp
- RenderSystems/GL/src/OgreGLTextureManager.cpp
- RenderSystems/GL3Plus/include/OgreGL3PlusHardwarePixelBuffer.h
- RenderSystems/GL3Plus/include/OgreGL3PlusPixelFormat.h
- RenderSystems/GL3Plus/include/OgreGL3PlusTexture.h
- RenderSystems/GL3Plus/include/OgreGL3PlusTextureBuffer.h
- RenderSystems/GL3Plus/include/OgreGL3PlusTextureManager.h
- RenderSystems/GL3Plus/src/OgreGL3PlusHardwarePixelBuffer.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusPixelFormat.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusTextureBuffer.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusTextureManager.cpp
- RenderSystems/GLES2/include/OgreGLES2HardwarePixelBuffer.h
- RenderSystems/GLES2/include/OgreGLES2PixelFormat.h
- RenderSystems/GLES2/include/OgreGLES2Prerequisites.h
- RenderSystems/GLES2/include/OgreGLES2Texture.h
- RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp
- RenderSystems/GLES2/src/OgreGLES2PixelFormat.cpp
- RenderSystems/GLES2/src/OgreGLES2Texture.cpp
- RenderSystems/GLES2/src/OgreGLES2TextureManager.cpp
- RenderSystems/GLSupport/include/OgreGLTextureCommon.h
- RenderSystems/GLSupport/src/OgreGLTextureCommon.cpp
- RenderSystems/Metal/src/OgreMetalHardwarePixelBuffer.mm
- Tools/AssimpConverter/CMakeLists.txt
- Tools/AssimpConverter/main.cpp

</details>



## Purpose and Scope

This document explains OGRE's texture management system, covering how textures are created, loaded, stored, and used within the rendering pipeline. Texture management in OGRE is designed to be cross-platform and abstract away underlying graphics API differences while providing efficient texture resource handling through the `Image` class, a plugin-based codec system, and API-specific `HardwarePixelBuffer` implementations.

## Texture System Architecture

The texture management system in OGRE consists of several key components working together to provide a unified interface across different rendering backends.

### Code Entity Space: Texture Management Classes

```mermaid
classDiagram
    class TextureManager {
        <<Singleton>>
        +create()
        +load()
        +getNativeFormat(TextureType, PixelFormat, int usage)
    }
    
    class Texture {
        <<Abstract>>
        #mWidth uint32
        #mHeight uint32
        #mFormat PixelFormat
        +getBuffer(size_t face, size_t mipmap) HardwarePixelBufferPtr
        +loadImage(Image img)
        +createInternalResources()
    }
    
    class HardwarePixelBuffer {
        <<Abstract>>
        +lock(Box lockBox, LockOptions options) PixelBox
        +unlock()
        +blitFromMemory(PixelBox src, Box dst)
    }
    
    class Image {
        +load(String filename, String group)
        +loadRawData(DataStreamPtr stream, uint32 width, uint32 height, PixelFormat format)
        +getPixelBox(size_t face, size_t mipmap) PixelBox
    }

    TextureManager "1" --> "*" Texture : manages
    Texture "1" --> "*" HardwarePixelBuffer : contains surfaces
    Texture ..> Image : loads from
    
    class D3D11Texture {
        -ComPtr~ID3D11Resource~ mpTex
        -ComPtr~ID3D11ShaderResourceView~ mpSRV
        #create2DTex()
    }
    
    class GL3PlusTexture {
        -GLuint mTextureID
        -GLenum mTarget
        #createInternalResourcesImpl()
    }
    
    Texture <|-- D3D11Texture
    Texture <|-- GL3PlusTexture
    HardwarePixelBuffer <|-- D3D11HardwarePixelBuffer
    HardwarePixelBuffer <|-- GL3PlusTextureBuffer
```

Sources: 
- [OgreMain/include/OgreTexture.h:138-142]()
- [OgreMain/include/OgreHardwarePixelBuffer.h:103-107]()
- [OgreMain/include/OgreImage.h:60-65]()
- [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:41-50]()

## Texture Types and Properties

OGRE supports various texture types defined by the `TextureType` enum [OgreMain/include/OgreTexture.h:100-117]():

| Type | Code Symbol | Description |
|----------|-------------|-------------|
| 1D | `TEX_TYPE_1D` | 1D texture, used with 1D coordinates. |
| 2D | `TEX_TYPE_2D` | Standard 2D texture (default). |
| 3D | `TEX_TYPE_3D` | Volume texture with depth. |
| Cube Map | `TEX_TYPE_CUBE_MAP` | Six faces for environment mapping. |
| Array | `TEX_TYPE_2D_ARRAY` | Layered 2D textures. |
| Multisample | `TEX_TYPE_2D_MULTISAMPLE` | Textures for manual MSAA resolve. |
| External | `TEX_TYPE_EXTERNAL_OES` | GLES2 specific external textures (e.g., Camera/Video). |

### Texture Usage Flags
Usage flags determine the hardware buffer characteristics [OgreMain/include/OgreTexture.h:48-87]():
- `TU_STATIC`: Mapped to `HBU_GPU_TO_CPU`.
- `TU_DYNAMIC`: Mapped to `HBU_CPU_ONLY`.
- `TU_RENDERTARGET`: Designates the texture as a target for a `RenderTexture`.
- `TU_AUTOMIPMAP`: Enables hardware-accelerated mipmap generation.

Sources:
- [OgreMain/include/OgreTexture.h:48-117]()
- [OgreMain/src/OgreTexture.cpp:37-63]()

## Pixel Data and Formats

### PixelFormat Handling
OGRE supports a vast array of pixel formats defined in `OgrePixelFormat.h`. The `PixelUtil` class provides utilities for memory calculation and format conversion.

| Function | File Pointer | Description |
|----------|--------------|-------------|
| `getMemorySize` | [OgreMain/src/OgrePixelFormat.cpp:105-106]() | Calculates bytes required for dimensions/format. |
| `bulkPixelConversion` | [OgreMain/src/OgrePixelFormat.cpp:33]() | Uses `OgrePixelConversions.h` for CPU-side format switching. |
| `isCompressed` | [OgreMain/include/OgrePixelFormat.h]() | Checks for DXT, ETC, PVRTC, or ASTC. |

### The Codec System
Texture loading is abstracted through `Codec` subclasses. OGRE includes several built-in codecs:
- **DDSCodec**: Handles DirectDraw Surface files (DXT1-5, BC4-7) [OgreMain/src/OgreDDSCodec.cpp]().
- **ETCCodec**: Handles Ericsson Texture Compression [OgreMain/src/OgreETCCodec.cpp]().
- **PVRTCCodec**: Handles PowerVR textures [OgreMain/src/OgrePVRTCCodec.cpp]().
- **STBICodec**: Wrapper for `stbi_load` for PNG, JPEG, etc [PlugIns/STBICodec/src/OgreSTBICodec.cpp]().
- **AssimpLoader**: Can extract embedded textures from 3D assets [PlugIns/Assimp/src/AssimpLoader.cpp:100-147]().

Sources:
- [OgreMain/src/OgrePixelFormat.cpp:105-165]()
- [OgreMain/src/OgreCodec.cpp:35-45]()

## API-Specific Implementations

### OpenGL / GLES2 / GL3Plus
The GL family uses `GLTextureCommon` and specialized `HardwarePixelBuffer` types.

- **Creation**: `glGenTextures` is called, and the target is determined by `getGL3PlusTextureTarget` [RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp:58-76]().
- **Storage**: Storage is allocated using `glTexStorage*` or `glTexImage*` [RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp:143-170]().
- **Buffers**: `GL3PlusTextureBuffer` manages uploads. If PBOs are enabled, it uses `GL_PIXEL_UNPACK_BUFFER` for asynchronous transfers [RenderSystems/GL3Plus/src/OgreGL3PlusTextureBuffer.cpp:121-131]().
- **GLES2 Swizzling**: On GLES3+ or via extensions, OGRE simulates luminance formats using `GL_TEXTURE_SWIZZLE_RGBA` [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:129-155]().

### Direct3D11
- **Creation**: Maps `TextureType` to `D3D11_TEXTURE1D/2D/3D_DESC` [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:145-167]().
- **Locking**: D3D11 does not allow direct locking of default textures. `D3D11HardwarePixelBuffer` creates a **Staging Buffer** with `D3D11_USAGE_STAGING` and `D3D11_CPU_ACCESS_READ/WRITE` to facilitate `lock()` operations [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:115-135]().
- **Copying**: Uses `CopyResource` or `CopySubresourceRegion` for blitting [RenderSystems/Direct3D11/src/OgreD3D11Texture.cpp:97-104]().

### Direct3D9
- **Device Management**: D3D9 textures are tied to a specific device. `D3D9Texture` maintains a `mMapDeviceToTextureResources` to handle multi-monitor or device loss scenarios [RenderSystems/Direct3D9/src/OgreD3D9Texture.cpp:71-79]().

Sources:
- [RenderSystems/GL3Plus/src/OgreGL3PlusTexture.cpp:79-110]()
- [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:96-135]()
- [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:129-155]()

## Data Flow: Loading and Blitting

### Loading Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant TM as TextureManager
    participant T as Texture (Concrete)
    participant I as Image
    participant C as Codec
    
    App->>TM: load("stone.dds")
    TM->>T: load()
    T->>T: prepareImpl()
    T->>C: decode(DataStream)
    C-->>T: returns Image data
    T->>T: createInternalResources()
    T->>T: _loadImages({Image})
    T->>T: getBuffer()->blitFromMemory()
```

### Blitting to Memory
When `blitToMemory` is called, the engine handles scaling and format conversion automatically:
1. **Source Check**: If the box is the whole texture and formats match, it performs a direct `download()` [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:88-96]().
2. **Intermediate Buffer**: If scaling is required, it uses `Image::scale` with filters like `FILTER_BILINEAR` [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:100-113]().

Sources:
- [OgreMain/src/OgreTexture.cpp:164-185]()
- [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:79-115]()

## Advanced Features

### Render-To-Texture (RTT)
If a texture is created with `TU_RENDERTARGET`, OGRE creates a `RenderTexture` for each slice/face.
- **GL/GLES**: Surfaces are wrapped in Framebuffer Objects (FBOs) via `GLRTTManager` [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:140-156]().
- **D3D11**: Surfaces are wrapped in `D3D11RenderTexture` [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:82-90]().

### Mipmap Generation
- **Hardware**: Triggered by `glGenerateMipmap` (GL) or `GenerateMips` (D3D11) if `TU_AUTOMIPMAP` is set [RenderSystems/GLES2/src/OgreGLES2Texture.cpp:112-117]().
- **Software**: Handled during the `loadImage` phase if the hardware cannot generate them for a specific format [OgreMain/src/OgreTexture.cpp:164-170]().

Sources:
- [RenderSystems/GLES2/src/OgreGLES2HardwarePixelBuffer.cpp:140-156]()
- [RenderSystems/Direct3D11/src/OgreD3D11HardwarePixelBuffer.cpp:82-90]()
- [OgreMain/src/OgreTexture.cpp:317-320]()

---

# Page: Compositor Framework

# Compositor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/tutorials/Gui2.jpg
- Docs/src/tutorials/deferred.md
- Docs/src/tutorials/trays.md
- Docs/src/tutorials/volume.md
- OgreMain/include/OgreCompositionPass.h
- OgreMain/include/OgreCompositionTechnique.h
- OgreMain/include/OgreCompositor.h
- OgreMain/include/OgreCompositorChain.h
- OgreMain/include/OgreCompositorInstance.h
- OgreMain/include/OgreCompositorManager.h
- OgreMain/include/OgreMaterialManager.h
- OgreMain/src/OgreCompositionPass.cpp
- OgreMain/src/OgreCompositionTechnique.cpp
- OgreMain/src/OgreCompositor.cpp
- OgreMain/src/OgreCompositorChain.cpp
- OgreMain/src/OgreCompositorInstance.cpp
- OgreMain/src/OgreCompositorManager.cpp
- OgreMain/src/OgreMaterialManager.cpp
- Samples/Compositor/include/Compositor.h
- Samples/DeferredShading/include/DLight.h
- Samples/DeferredShading/include/DeferredLightCP.h
- Samples/DeferredShading/include/DeferredShading.h
- Samples/DeferredShading/include/DeferredShadingDemo.h
- Samples/DeferredShading/include/GBufferSchemeHandler.h
- Samples/DeferredShading/include/LightMaterialGenerator.h
- Samples/DeferredShading/include/MaterialGenerator.h
- Samples/DeferredShading/include/SSAOLogic.h
- Samples/DeferredShading/src/DeferredLightCP.cpp
- Samples/DeferredShading/src/DeferredShading.cpp
- Samples/DeferredShading/src/GBufferSchemeHandler.cpp
- Samples/DeferredShading/src/MaterialGenerator.cpp
- Samples/Media/DeferredShadingMedia/deferred.compositor
- Samples/Media/materials/scripts/BlackAndWhite.material
- Samples/Media/materials/scripts/Bloom2.material
- Samples/Media/materials/scripts/Embossed.material
- Samples/Media/materials/scripts/Glass.material
- Samples/Media/materials/scripts/HeatVision.material
- Samples/Media/materials/scripts/MotionBlur.material
- Samples/Media/materials/scripts/Ocean.controls
- Samples/Media/materials/scripts/Ocean.material
- Samples/Media/materials/scripts/RadialBlur.material
- Samples/Media/materials/scripts/StdQuad_vp.program
- Samples/OceanDemo/include/OceanDemo.h
- Samples/Simple/include/Hair.h
- Samples/Simple/include/Island.h
- Samples/Simple/include/PNTrianglesTessellation.h

</details>



The Compositor Framework provides a powerful infrastructure for post-processing effects. It allows developers to define complex full-screen effects such as Bloom, HDR, SSAO, and Deferred Shading through a combination of scripts and C++ logic. The system works by intercepting the final rendering of a viewport and passing it through a chain of intermediate textures and shaders.

## Core Architecture

The framework is organized into a hierarchy that manages the definition, instantiation, and execution of post-processing effects.

### Class Hierarchy and Roles

| Class | Description |
| :--- | :--- |
| `CompositorManager` | Singleton that manages the loading of compositor resources and maintains chains for viewports [OgreMain/include/OgreCompositorManager.h:60-61](). |
| `Compositor` | A resource representing the definition of an effect, containing multiple techniques [OgreMain/include/OgreCompositor.h:55-57](). |
| `CompositorChain` | Attached to a `Viewport`, it manages a sequence of `CompositorInstance` objects [OgreMain/src/OgreCompositorChain.cpp:37-50](). |
| `CompositorInstance` | A runtime instance of a `Compositor` for a specific viewport [OgreMain/include/OgreCompositorInstance.h:51-54](). |
| `CompositionTechnique` | A specific implementation of a compositor effect, chosen based on hardware support [OgreMain/src/OgreCompositor.cpp:112-130](). |
| `CompositionTargetPass` | Defines a render target (either a local texture or the final output) and the passes required to render to it [OgreMain/src/OgreCompositorChain.cpp:116-125](). |
| `CompositionPass` | A single operation within a target pass, such as clearing a buffer, rendering the scene, or rendering a full-screen quad [OgreMain/src/OgreCompositorChain.cpp:117-123](). |

### System Entity Mapping
The following diagram maps the high-level compositor concepts to their specific code entities.

Title: Compositor System Entity Map
```mermaid
graph TD
    subgraph "Resource Space"
        Comp["Compositor (Resource)"]
        Tech["CompositionTechnique"]
        CompDef["TextureDefinition"]
    end

    subgraph "Runtime Space"
        Mgr["CompositorManager (Singleton)"]
        Chain["CompositorChain"]
        Inst["CompositorInstance"]
        VP["Viewport"]
    end

    Mgr -- "manages" --> Comp
    VP -- "has 1" --> Chain
    Chain -- "contains N" --> Inst
    Inst -- "instantiates" --> Tech
    Tech -- "belongs to" --> Comp
    Tech -- "defines" --> CompDef
```
Sources: [OgreMain/include/OgreCompositorManager.h:60-100](), [OgreMain/include/OgreCompositorInstance.h:48-54](), [OgreMain/src/OgreCompositorChain.cpp:37-50]()

## Execution Flow and Data Handling

The framework operates by modifying the standard rendering loop. When a `CompositorChain` is active, it replaces the standard viewport rendering with a compiled set of operations.

### Resource Management
Compositors can define local or global textures. 
- **Global Textures**: Defined once per compositor resource and shared across all instances [OgreMain/src/OgreCompositor.cpp:164-180]().
- **Local Textures**: Pooled by the `CompositorManager` to save memory. The manager uses `getPooledTexture` to share hardware buffers between different compositor instances if their definitions match [OgreMain/include/OgreCompositorManager.h:132-135]().

### The Render Loop Integration
The `CompositorChain` registers as a `RenderTargetListener` and `Viewport::Listener` [OgreMain/src/OgreCompositorChain.cpp:46-49](). It intercepts the `preViewportUpdate` call to execute the post-processing pipeline.

Title: Compositor Execution Logic
```mermaid
sequenceDiagram
    participant VP as Viewport
    participant Chain as CompositorChain
    participant Inst as CompositorInstance
    participant SM as SceneManager
    participant RS as RenderSystem

    VP->>Chain: preViewportUpdate()
    Chain->>Chain: _compileIfDirty()
    loop For each Instance in Chain
        Chain->>Inst: _render()
        loop For each TargetPass
            Inst->>RS: setRenderTarget(localTexture)
            loop For each CompositionPass
                alt PT_CLEAR
                    Inst->>RS: clearFrameBuffer()
                else PT_RENDERSCENE
                    Inst->>SM: _renderScene(camera, mask)
                else PT_RENDERQUAD
                    Inst->>RS: render(Rectangle2D)
                end
            end
        end
    end
    Chain->>RS: setRenderTarget(OriginalTarget)
```
Sources: [OgreMain/src/OgreCompositorChain.cpp:37-50](), [OgreMain/src/OgreCompositorInstance.cpp:107-150](), [OgreMain/src/OgreCompositorInstance.cpp:183-198]()

## Advanced Customization

### Compositor Logics and Listeners
While many effects can be defined purely in scripts, complex effects (like HDR or Gaussian Blur) require per-frame logic to update shader parameters (e.g., blur weights or exposure levels).

- **`CompositorLogic`**: A factory-style interface used to hook into the creation of `CompositorInstance` objects [OgreMain/include/OgreCompositorManager.h:147-150]().
- **`CompositorInstance::Listener`**: Provides callbacks such as `notifyMaterialSetup` and `notifyMaterialRender` to modify material parameters before a quad is rendered [OgreMain/include/OgreCompositorInstance.h:59-88]().

### Custom Composition Passes
Users can register custom pass types via `CompositorManager::registerCustomCompositionPass` [OgreMain/include/OgreCompositorManager.h:155-157](). This is used extensively in the **Deferred Shading** sample to implement light volume rendering [Samples/DeferredShading/src/DeferredShading.cpp:166-168]().

## Example Effects

The framework is used to implement several industry-standard effects:

| Effect | Implementation Strategy | Key Files |
| :--- | :--- | :--- |
| **Deferred Shading** | Uses Multiple Render Targets (MRT) to output G-Buffers (normals, depth, diffuse), followed by a custom pass for light volumes. | [Samples/DeferredShading/src/DeferredShading.cpp:153-199]() |
| **SSAO** | Requires depth/normal buffers from a G-Buffer pass and uses `SSAOLogic` to manage sampling kernels. | [Samples/DeferredShading/src/DeferredShading.cpp:116-126]() |
| **Bloom** | Uses a multi-pass approach: Brightness filter -> Horizontal Blur -> Vertical Blur -> Composition. | [Samples/Media/materials/scripts/Bloom2.material:1-20]() |
| **Heat Vision** | Uses a specialized "Heat Caster" material scheme to render thermal emanation into a texture, then applies noise and color mapping. | [Samples/Media/materials/scripts/HeatVision.material:58-76]() |

### Material Manager Integration
Compositors rely heavily on the `MaterialManager` to handle schemes. For example, the `GBuffer` scheme is used to switch all scene objects to a shader that outputs attributes to MRTs instead of final colors [Samples/DeferredShading/src/DeferredShading.cpp:164-178]().

Sources: [OgreMain/src/OgreCompositorInstance.cpp](), [OgreMain/src/OgreCompositorChain.cpp](), [OgreMain/src/OgreCompositorManager.cpp](), [Samples/DeferredShading/src/DeferredShading.cpp](), [OgreMain/src/OgreMaterialManager.cpp]()

---

# Page: Particle Systems and Billboards

# Particle Systems and Billboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/src/particle-scripts.md
- OgreMain/include/OgreBillboardChain.h
- OgreMain/include/OgreBillboardParticleRenderer.h
- OgreMain/include/OgreBillboardSet.h
- OgreMain/include/OgreParticleEmitter.h
- OgreMain/include/OgreParticleSystem.h
- OgreMain/include/OgreParticleSystemManager.h
- OgreMain/include/OgreParticleSystemRenderer.h
- OgreMain/include/OgrePatchMesh.h
- OgreMain/include/OgreRectangle2D.h
- OgreMain/include/OgreRibbonTrail.h
- OgreMain/src/OgreBillboardChain.cpp
- OgreMain/src/OgreBillboardParticleRenderer.cpp
- OgreMain/src/OgreBillboardSet.cpp
- OgreMain/src/OgreParticleEmitter.cpp
- OgreMain/src/OgreParticleEmitterCommands.cpp
- OgreMain/src/OgreParticleEmitterCommands.h
- OgreMain/src/OgreParticleSystem.cpp
- OgreMain/src/OgreParticleSystemManager.cpp
- OgreMain/src/OgrePatchMesh.cpp
- OgreMain/src/OgrePatchSurface.cpp
- OgreMain/src/OgreRectangle2D.cpp
- OgreMain/src/OgreRibbonTrail.cpp
- OgreMain/src/OgreWireBoundingBox.cpp
- PlugIns/PCZSceneManager/docs/changelog.txt
- PlugIns/PCZSceneManager/docs/todo.txt
- PlugIns/PCZSceneManager/include/OgreCapsule.h
- PlugIns/PCZSceneManager/include/OgreDefaultZone.h
- PlugIns/PCZSceneManager/include/OgrePCPlane.h
- PlugIns/PCZSceneManager/include/OgrePCZCamera.h
- PlugIns/PCZSceneManager/include/OgrePCZFrustum.h
- PlugIns/PCZSceneManager/include/OgrePCZLight.h
- PlugIns/PCZSceneManager/include/OgrePCZPlugin.h
- PlugIns/PCZSceneManager/include/OgrePCZSceneNode.h
- PlugIns/PCZSceneManager/include/OgrePCZone.h
- PlugIns/PCZSceneManager/include/OgrePortal.h
- PlugIns/PCZSceneManager/include/OgreSegment.h
- PlugIns/PCZSceneManager/src/OgrePCZCamera.cpp
- PlugIns/PCZSceneManager/src/OgrePCZFrustum.cpp
- PlugIns/PCZSceneManager/src/OgrePCZLight.cpp
- PlugIns/PCZSceneManager/src/OgrePCZone.cpp
- PlugIns/PCZSceneManager/src/OgrePortal.cpp
- PlugIns/ParticleFX/include/OgreScaleAffector.h
- PlugIns/ParticleFX/src/OgreAreaEmitter.cpp
- PlugIns/ParticleFX/src/OgreBoxEmitter.cpp
- PlugIns/ParticleFX/src/OgreCylinderEmitter.cpp
- PlugIns/ParticleFX/src/OgreEllipsoidEmitter.cpp
- PlugIns/ParticleFX/src/OgreHollowEllipsoidEmitter.cpp
- PlugIns/ParticleFX/src/OgrePointEmitter.cpp
- PlugIns/ParticleFX/src/OgreRingEmitter.cpp
- Samples/Media/materials/programs/Cg/ParticleGS.cg
- Samples/Media/materials/programs/GLSL150/ParticleGS_DisplayFS.glsl
- Samples/Media/materials/programs/GLSL150/ParticleGS_DisplayVS.glsl
- Samples/Media/materials/programs/HLSL/ParticleGS.hlsl
- Samples/Media/materials/scripts/ParticleGS.material
- Samples/ParticleGS/include/ParticleGS.h
- Samples/ParticleGS/include/ProceduralManualObject.h
- Samples/ParticleGS/include/RandomTools.h
- Samples/ParticleGS/src/ParticleGS.cpp
- Samples/ParticleGS/src/ProceduralManualObject.cpp
- Samples/ParticleGS/src/RandomTools.cpp

</details>



The OGRE particle system framework provides a flexible, plugin-based architecture for generating special effects like smoke, fire, and explosions. This system is tightly integrated with Billboard sets for efficient rendering but can be extended to use any geometry type.

## Particle System Architecture

A `ParticleSystem` is a `MovableObject` that manages a collection of particles in world space. It acts as a container for three primary components:
1.  **Emitters**: Responsible for creating particles and setting their initial state (position, velocity, color, TTL).
2.  **Affectors**: Responsible for modifying particles over their lifetime (e.g., gravity, fading, scaling).
3.  **Renderer**: Responsible for taking the particle data and drawing it to the screen.

### Code Entity Mapping: Particle System Components

The following diagram illustrates how the natural language concepts of a particle system map to the specific classes within the OGRE engine.

```mermaid
graph TD
    subgraph "Particle System Core"
        PS["Ogre::ParticleSystem"]
        PM["Ogre::ParticleSystemManager"]
        P["Ogre::Particle"]
    end

    subgraph "Emission & Modification"
        PE["Ogre::ParticleEmitter"]
        PA["Ogre::ParticleAffector"]
        PEF["Ogre::ParticleEmitterFactory"]
        PAF["Ogre::ParticleAffectorFactory"]
    end

    subgraph "Visual Representation"
        PSR["Ogre::ParticleSystemRenderer"]
        BPR["Ogre::BillboardParticleRenderer"]
        BS["Ogre::BillboardSet"]
    end

    PM -- "manages templates" --> PS
    PS -- "contains" --> P
    PS -- "uses" --> PE
    PS -- "uses" --> PA
    PS -- "delegates to" --> PSR
    
    PEF -- "creates" --> PE
    PAF -- "creates" --> PA
    
    PSR <|-- BPR
    BPR -- "manages" --> BS
```

**Sources:**
- `OgreMain/include/OgreParticleSystem.h:63-148`()
- `OgreMain/include/OgreParticleEmitter.h:54-80`()
- `OgreMain/include/OgreParticleAffector.h:44-60`()
- `OgreMain/include/OgreParticleSystemRenderer.h:51-70`()
- `OgreMain/src/OgreParticleSystemManager.cpp:51-101`()

---

## Particle Emitters and Affectors

Emitters and Affectors are extensible via a factory pattern. OGRE provides several standard implementations through the `ParticleFX` plugin.

### Emitters
Emitters define where and how particles enter the system. Key attributes include `emission_rate`, `velocity`, `angle`, and `time_to_live` [OgreMain/src/OgreParticleEmitter.cpp:77-88]().
- **Point Emitter**: Emits from a single point.
- **Box/Area Emitters**: Emits from a defined volume [PlugIns/ParticleFX/src/OgreAreaEmitter.cpp:35-50]().
- **Emitted Emitters**: A particle system can emit other emitters, allowing for complex hierarchical effects [OgreMain/src/OgreParticleSystem.cpp:166-171]().

### Affectors
Affectors iterate over active particles every frame to update their properties [OgreMain/include/OgreParticleAffector.h:80-85]().
- **Linear Force**: Applies a constant force (e.g., gravity).
- **Colour Fader**: Gradually changes particle color over time.
- **Scaler**: Changes particle size [PlugIns/ParticleFX/include/OgreScaleAffector.h:45-55]().

**Sources:**
- `OgreMain/src/OgreParticleEmitter.cpp:63-112`()
- `OgreMain/include/OgreParticleEmitter.h:150-200`()
- `OgreMain/include/OgreParticleAffector.h:44-60`()

---

## Billboard Sets and Rendering

Billboards are 2D quads that usually face the camera. The `BillboardSet` class is a highly optimized `Renderable` designed to draw large numbers of these quads using a single draw call.

### Billboard Types
The `BillboardType` enum determines how quads are oriented [OgreMain/include/OgreBillboardSet.h:83-95]():
- `BBT_POINT`: Always faces the camera directly.
- `BBT_ORIENTED_COMMON`: Oriented around a shared direction vector (e.g., falling rain).
- `BBT_ORIENTED_SELF`: Oriented around each particle's individual direction vector.
- `BBT_PERPENDICULAR_COMMON`: Fixed to a plane defined by a shared normal.

### Data Flow: Particle to Screen

```mermaid
sequenceDiagram
    participant PS as ParticleSystem
    participant PE as ParticleEmitter
    participant PA as ParticleAffector
    participant PSR as ParticleSystemRenderer
    participant BS as BillboardSet

    PS->>PE: _execute(timeElapsed)
    PE->>PS: addParticle()
    PS->>PA: _affectParticles(timeElapsed)
    PS->>PSR: _updateRenderQueue()
    PSR->>BS: beginBillboards()
    PSR->>BS: injectBillboard(particleData)
    PSR->>BS: endBillboards()
    BS->>BS: _updateBounds()
```

**Sources:**
- `OgreMain/include/OgreBillboardSet.h:48-95`()
- `OgreMain/src/OgreBillboardSet.cpp:109-146`()
- `OgreMain/src/OgreBillboardParticleRenderer.cpp:110-155`()

---

## Billboard Chains and Ribbon Trails

For effects like sword trails, electricity, or tire tracks, OGRE provides `BillboardChain` and `RibbonTrail`.

### BillboardChain
`BillboardChain` connects a series of points to form a continuous strip of quads. It supports multiple chains within a single object and dynamic vertex buffer updates [OgreMain/src/OgreBillboardChain.cpp:55-86]().

### RibbonTrail
`RibbonTrail` is a specialized `BillboardChain` that automatically tracks the movement of `Node` objects. As a node moves, the trail leaves a path behind it, automatically fading and tapering the elements over time [OgreMain/src/OgreRibbonTrail.cpp:45-70]().

**Sources:**
- `OgreMain/src/OgreBillboardChain.cpp:91-141`()
- `OgreMain/include/OgreBillboardChain.h:55-100`()
- `OgreMain/src/OgreRibbonTrail.cpp:105-150`()

---

## Particle Script Format

Particle systems are typically defined in `.particle` scripts. These scripts act as templates that are parsed by the `ParticleSystemManager` and instantiated via `SceneManager::createParticleSystem` [Docs/src/particle-scripts.md:3-11]().

### Script Structure
| Attribute | Description | Default |
| :--- | :--- | :--- |
| `quota` | Max particles allowed in the system | 10 |
| `material` | Material applied to all particles | None |
| `particle_width` | Width in world units | 100 |
| `particle_height` | Height in world units | 100 |
| `renderer` | Renderer type (e.g., `billboard`) | `billboard` |
| `local_space` | If true, particles move with the SceneNode | `false` |

**Sources:**
- `Docs/src/particle-scripts.md:15-116`()
- `OgreMain/src/OgreParticleSystem.cpp:41-128`()

---

## GPU-Based Particle Systems

While the standard `ParticleSystem` is CPU-based, OGRE supports GPU-based particles through the `RenderToVertexBuffer` (R2VB) feature. This allows the Geometry Shader to spawn and update particles entirely on the GPU.

### GPU Particle Workflow
1.  **Seed Geometry**: A `ManualObject` provides the initial "launcher" particle [Samples/ParticleGS/src/ParticleGS.cpp:57-64]().
2.  **R2VB Object**: A `HardwareBuffer` that captures output from the geometry shader [Samples/ParticleGS/src/ParticleGS.cpp:67-79]().
3.  **Update Pass**: A shader uses transform feedback to update particle positions and state [Samples/Media/materials/scripts/ParticleGS.material:121-148]().
4.  **Display Pass**: The captured buffer is rendered as point sprites or quads [Samples/Media/materials/scripts/ParticleGS.material:151-181]().

**Sources:**
- `Samples/ParticleGS/src/ParticleGS.cpp:49-102`()
- `Samples/Media/materials/scripts/ParticleGS.material:1-150`()

---

# Page: Overlay and UI System

# Overlay and UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMake/Templates/Android_resources.cfg.in
- CMake/Templates/resources.cfg.in
- Components/Bites/include/OgreAdvancedRenderControls.h
- Components/Bites/include/OgreApplicationContext.h
- Components/Bites/include/OgreApplicationContextBase.h
- Components/Bites/include/OgreApplicationContextQt.h
- Components/Bites/include/OgreBites.i
- Components/Bites/include/OgreCameraMan.h
- Components/Bites/include/OgreImGuiInputListener.h
- Components/Bites/include/OgreInput.h
- Components/Bites/include/OgreSGTechniqueResolverListener.h
- Components/Bites/include/OgreStaticPluginLoader.h
- Components/Bites/include/OgreTrays.h
- Components/Bites/include/OgreWindowEventUtilities.h
- Components/Bites/src/OgreAdvancedRenderControls.cpp
- Components/Bites/src/OgreApplicationContextAndroid.cpp
- Components/Bites/src/OgreApplicationContextBase.cpp
- Components/Bites/src/OgreApplicationContextQt.cpp
- Components/Bites/src/OgreApplicationContextSDL.cpp
- Components/Bites/src/OgreCameraMan.cpp
- Components/Bites/src/OgreImGuiInputListener.cpp
- Components/Bites/src/OgreSGTechniqueResolverListener.cpp
- Components/Bites/src/OgreTrays.cpp
- Components/Bites/src/OgreWindowEventUtilities.cpp
- Components/Bites/src/SDLInputMapping.h
- Components/Csharp/CMakeLists.txt
- Components/Java/CMakeLists.txt
- Components/Overlay/include/OgreBorderPanelOverlayElement.h
- Components/Overlay/include/OgreFont.h
- Components/Overlay/include/OgreImGuiOverlay.h
- Components/Overlay/include/OgreOverlay.h
- Components/Overlay/include/OgreOverlay.i
- Components/Overlay/include/OgreOverlayContainer.h
- Components/Overlay/include/OgreOverlayElement.h
- Components/Overlay/include/OgreOverlayElementFactory.h
- Components/Overlay/include/OgreOverlayManager.h
- Components/Overlay/include/OgreOverlaySystem.h
- Components/Overlay/include/OgrePanelOverlayElement.h
- Components/Overlay/include/OgreTextAreaOverlayElement.h
- Components/Overlay/src/OgreBorderPanelOverlayElement.cpp
- Components/Overlay/src/OgreFont.cpp
- Components/Overlay/src/OgreFontManager.cpp
- Components/Overlay/src/OgreImGuiOverlay.cpp
- Components/Overlay/src/OgreOverlay.cpp
- Components/Overlay/src/OgreOverlayContainer.cpp
- Components/Overlay/src/OgreOverlayElement.cpp
- Components/Overlay/src/OgreOverlayManager.cpp
- Components/Overlay/src/OgreOverlaySystem.cpp
- Components/Overlay/src/OgreOverlayTranslator.cpp
- Components/Overlay/src/OgreOverlayTranslator.h
- Components/Overlay/src/OgrePanelOverlayElement.cpp
- Components/Overlay/src/OgreTextAreaOverlayElement.cpp
- Components/Python/CMakeLists.txt
- Components/RTShaderSystem/include/OgreShaderProgramWriterManager.h
- Components/RTShaderSystem/src/OgreShaderProgramWriterManager.cpp
- Media/packs/SdkTrays.zip
- Samples/Csharp/README.md
- Samples/Csharp/example.cs
- Samples/Python/raw_sample.py
- Samples/Python/sample.py
- Samples/Simple/include/ImGuiDemo.h
- Samples/Simple/include/TextureFX.h

</details>



The Overlay component provides OGRE with a robust 2D rendering system designed for User Interfaces (UI), Heads-Up Displays (HUDs), and debug information. It operates independently of the 3D scene graph, rendering elements in a screen-space layer that sits on top of the 3D content. The system includes a hierarchical element framework, font rendering via FreeType or STB, and integrations with modern UI libraries like Dear ImGui.

## Core Architecture

The Overlay system is managed by the `OverlayManager`, which acts as a central registry for all overlays and their constituent elements. Unlike standard scene objects, overlays are rendered via the `OverlaySystem` render queue listener.

### OverlayManager and OverlaySystem
The `OverlayManager` handles the lifecycle of `Overlay` objects and provides factories for `OverlayElement` types [Components/Overlay/src/OgreOverlayManager.cpp:53-63](). It also functions as a `ScriptLoader`, parsing `.overlay` files to define UI layouts declaratively [Components/Overlay/src/OgreOverlayManager.cpp:60-61]().

The `OverlaySystem` must be registered as a `RenderQueueListener` with a `SceneManager` to trigger the rendering of visible overlays during the render loop [Components/Overlay/src/OgreOverlaySystem.cpp:45-55]().

### Element Hierarchy
Overlays are composed of a hierarchy of `OverlayElement` objects.
*   **Overlay**: The top-level container that holds one or more `OverlayContainer` objects [Components/Overlay/include/OgreOverlay.h:55-60]().
*   **OverlayContainer**: A specialized element (like a Panel) that can contain child elements [Components/Overlay/include/OgreOverlayContainer.h:51-55]().
*   **OverlayElement**: The base class for all 2D shapes, providing attributes for positioning (relative or absolute), dimensions, and materials [Components/Overlay/include/OgreOverlayElement.h:118-125]().

### UI Entity Relationship
The following diagram illustrates the relationship between the manager, the system, and the element hierarchy.

**Overlay System Code Entities**
```mermaid
graph TD
    subgraph "Manager Space"
        OM["Ogre::OverlayManager"]
        OS["Ogre::OverlaySystem"]
    end

    subgraph "Data Hierarchy"
        O["Ogre::Overlay"]
        OC["Ogre::OverlayContainer"]
        OE["Ogre::OverlayElement"]
    end

    OM -- "creates" --> O
    OS -- "listens to" --> RQL["RenderQueue"]
    O -- "contains" --> OC
    OC -- "contains" --> OE
    
    subgraph "Concrete Elements"
        Panel["Ogre::PanelOverlayElement"]
        Text["Ogre::TextAreaOverlayElement"]
        Border["Ogre::BorderPanelOverlayElement"]
    end
    
    OC <|-- Panel
    OC <|-- Border
    OE <|-- Text
```
**Sources:** [Components/Overlay/include/OgreOverlayManager.h](), [Components/Overlay/include/OgreOverlay.h](), [Components/Overlay/include/OgreOverlayElement.h](), [Components/Overlay/include/OgreOverlayContainer.h]()

## Text and Font Rendering

OGRE supports high-quality text rendering through the `Font` resource and the `TextAreaOverlayElement`.

### Font Management
Fonts are handled by the `FontManager` and can be of two types: `FT_TRUETYPE` (generated from `.ttf` or `.otf` files) or `FT_IMAGE` (using a pre-rendered bitmap) [Components/Overlay/src/OgreFont.cpp:121-122]().
*   **FreeType Integration**: When `HAVE_FREETYPE` is defined, OGRE uses the FreeType library to rasterize glyphs into a texture atlas at runtime [Components/Overlay/src/OgreFont.cpp:42-47]().
*   **Glyph Management**: The `Font` class manages `GlyphInfo` structures, which store UV coordinates and advance widths for every character [Components/Overlay/src/OgreFont.cpp:575-585]().

### TextAreaOverlayElement
The `TextAreaOverlayElement` renders strings using a specified `Font`. It dynamically builds a `RenderOperation` containing a vertex buffer of quads (6 vertices per character for triangle lists) [Components/Overlay/src/OgreTextAreaOverlayElement.cpp:178-181]().
*   **Alignment**: Supports `Left`, `Right`, and `Center` alignment [Components/Overlay/src/OgreTextAreaOverlayElement.cpp:113]().
*   **Color**: Supports top and bottom vertex colors for simple gradient effects [Components/Overlay/src/OgreTextAreaOverlayElement.cpp:110]().

**Sources:** [Components/Overlay/src/OgreFont.cpp](), [Components/Overlay/src/OgreTextAreaOverlayElement.cpp]()

## ImGui Integration

The `ImGuiOverlay` component integrates the popular **Dear ImGui** library into the OGRE rendering pipeline.

### Implementation Details
*   **ImGuiOverlay**: Inherits from `Overlay` and manages the `ImGuiContext` [Components/Overlay/src/OgreImGuiOverlay.cpp:65-71]().
*   **Rendering**: It uses a specialized `ImGUIRenderable` that updates vertex and index buffers every frame based on ImGui's draw data [Components/Overlay/src/OgreImGuiOverlay.cpp:93-94]().
*   **Font Atlas**: The `ImGuiOverlay::addFont` method allows loading OGRE `Font` resources into the ImGui font atlas, leveraging OGRE's resource management for `.ttf` data [Components/Overlay/src/OgreImGuiOverlay.cpp:117-150]().

### Data Flow for ImGui
```mermaid
sequenceDiagram
    participant App as ApplicationContext
    participant IO as ImGuiOverlay
    participant IG as Dear ImGui
    participant RS as RenderSystem

    App->>IO: NewFrame()
    IO->>IG: ImGui::NewFrame()
    App->>IG: (User UI Code)
    App->>RS: renderOneFrame()
    RS->>IO: _findVisibleObjects()
    IO->>IG: ImGui::Render()
    IO->>RS: addRenderable(mRenderable)
```
**Sources:** [Components/Overlay/src/OgreImGuiOverlay.cpp](), [Components/Bites/src/OgreApplicationContextBase.cpp:25-27]()

## OgreBites Trays System

`OgreBites::TrayManager` (often referred to as "SdkTrays") is a higher-level widget system built on top of the Overlay elements. It is primarily used for samples and rapid prototyping.

### Key Components
*   **TrayManager**: Manages groups of widgets organized into "Trays" (e.g., `TL_TOPLEFT`, `TL_BOTTOM`, `TL_CENTER`) [Components/Bites/include/OgreTrays.h:504-510]().
*   **Widgets**: High-level UI components including `Button`, `CheckBox`, `Slider`, `Label`, and `TextBox` [Components/Bites/src/OgreTrays.cpp:120-212]().
*   **Templates**: SdkTrays relies on pre-defined overlay templates usually found in `SdkTrays.overlay` within the `SdkTrays.zip` pack [CMake/Templates/resources.cfg.in:9]().

### Widget Implementation
Widgets wrap standard `OverlayElement` objects. For example, a `Button` uses a `BorderPanelOverlayElement` for its background and a `TextAreaOverlayElement` for its caption [Components/Bites/src/OgreTrays.cpp:122-124](). Interaction is handled via `InputListener` callbacks that translate screen coordinates to widget-local hits [Components/Bites/src/OgreTrays.cpp:147-150]().

**Sources:** [Components/Bites/include/OgreTrays.h](), [Components/Bites/src/OgreTrays.cpp](), [CMake/Templates/resources.cfg.in]()

## Scripting and Serialization

The Overlay system supports a custom script format (`.overlay`) which allows designers to define the UI structure without C++ code.

*   **Parsing**: The `OverlayManager` implements `ScriptLoader::parseScript` [Components/Overlay/src/OgreOverlayManager.cpp:195]().
*   **Translators**: It uses `OverlayTranslator` classes to convert script tokens into object properties for `Overlay`, `OverlayContainer`, and `OverlayElement` [Components/Overlay/src/OgreOverlayManager.cpp:38]().
*   **Resource Groups**: Overlays are typically loaded as part of a resource group initialization [Components/Overlay/src/OgreOverlayManager.cpp:98-101]().

**Sources:** [Components/Overlay/src/OgreOverlayManager.cpp](), [Components/Overlay/src/OgreOverlayTranslator.cpp]()

---

# Page: Volume Rendering

# Volume Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Volume/include/OgreVolumeCSGSource.h
- Components/Volume/include/OgreVolumeCacheSource.h
- Components/Volume/include/OgreVolumeChunk.h
- Components/Volume/include/OgreVolumeDualGridGenerator.h
- Components/Volume/include/OgreVolumeGridSource.h
- Components/Volume/include/OgreVolumeHalfFloatGridSource.h
- Components/Volume/include/OgreVolumeIsoSurfaceMC.h
- Components/Volume/include/OgreVolumeMeshBuilder.h
- Components/Volume/include/OgreVolumeOctreeNode.h
- Components/Volume/include/OgreVolumeOctreeNodeSplitPolicy.h
- Components/Volume/include/OgreVolumeSource.h
- Components/Volume/include/OgreVolumeTextureSource.h
- Components/Volume/src/OgreVolumeCSGSource.cpp
- Components/Volume/src/OgreVolumeCacheSource.cpp
- Components/Volume/src/OgreVolumeChunk.cpp
- Components/Volume/src/OgreVolumeDualGridGenerator.cpp
- Components/Volume/src/OgreVolumeGridSource.cpp
- Components/Volume/src/OgreVolumeHalfFloatGridSource.cpp
- Components/Volume/src/OgreVolumeMeshBuilder.cpp
- Components/Volume/src/OgreVolumeOctreeNode.cpp
- Components/Volume/src/OgreVolumeOctreeNodeSplitPolicy.cpp
- Components/Volume/src/OgreVolumeSource.cpp
- Components/Volume/src/OgreVolumeTextureSource.cpp
- OgreMain/include/OgreMath.h
- OgreMain/include/OgreNameGenerator.h
- OgreMain/include/OgreRay.h
- OgreMain/src/OgreMath.cpp
- Samples/Media/volumeTerrain/triplanarReference.material
- Samples/Media/volumeTerrain/volumeTerrain.cfg
- Samples/VolumeTex/include/ThingRenderable.h
- Samples/VolumeTex/include/VolumeRenderable.h
- Samples/VolumeTex/include/VolumeTex.h
- Samples/VolumeTex/src/ThingRenderable.cpp
- Samples/VolumeTex/src/VolumeRenderable.cpp
- Samples/VolumeTex/src/VolumeTex.cpp

</details>



The Volume component in OGRE provides a robust framework for rendering volumetric data using isosurface extraction techniques. It is primarily designed for terrain and large-scale volumetric objects, supporting Level of Detail (LOD) via an octree-based structure and multiple generation algorithms including Marching Cubes and Dual Grid generation.

## Overview and Architecture

The Volume rendering system is centered around the concept of a density field, where an isosurface is extracted at a specific threshold (typically zero). The system manages the complexity of large volumes by subdividing space into a hierarchy of `Chunk` objects, each representing a portion of the volume at a specific LOD level [[Components/Volume/include/OgreVolumeChunk.h:144-146]().

### Key Components

| Class | Responsibility |
| :--- | :--- |
| `Source` | Abstract base class defining the density function $f(x, y, z)$ [[Components/Volume/include/OgreVolumeSource.h:47-48](). |
| `Chunk` | A `SimpleRenderable` representing a node in the volume octree and its associated geometry [[Components/Volume/include/OgreVolumeChunk.h:146-147](). |
| `OctreeNode` | Manages the spatial subdivision and provides the structure for LOD calculations [[Components/Volume/include/OgreVolumeOctreeNode.h:48-49](). |
| `MeshBuilder` | Handles the construction of hardware vertex and index buffers from generated triangles [[Components/Volume/include/OgreVolumeMeshBuilder.h:134-135](). |
| `DualGridGenerator` | Implements the Dual Contouring approach for generating crack-free transitions between LOD levels [[Components/Volume/include/OgreVolumeDualGridGenerator.h:34-36](). |

### System Data Flow

The following diagram illustrates the flow from a data source to a rendered `Chunk`.

**Volume Generation Pipeline**
```mermaid
graph TD
    subgraph Data_Space ["Data Space"]
        [Source] --> |"getValue()"| [DensityField]
        [Source] --> |"getValueAndGradient()"| [NormalField]
    end

    subgraph Generation_Space ["Generation Space (Worker Threads)"]
        [DensityField] --> [OctreeNode]
        [OctreeNode] --> [DualGridGenerator]
        [DualGridGenerator] --> [MeshBuilder]
    end

    subgraph Render_Space ["Render Space (Main Thread)"]
        [MeshBuilder] --> |"generateBuffers()"| [RenderOperation]
        [RenderOperation] --> [VolumeChunk]
        [VolumeChunk] --> [SceneGraph]
    end

    style Data_Space stroke-dasharray: 5 5
    style Generation_Space stroke-dasharray: 5 5
```
Sources: [[Components/Volume/src/OgreVolumeChunk.cpp:78-86](), [[Components/Volume/src/OgreVolumeMeshBuilder.cpp:69-75]()

## Volume Sources

A `Source` provides the density values used for surface extraction. OGRE includes several specialized source types:

*   **`TextureSource`**: Loads volumetric data from a 3D texture (e.g., DDS files). It handles scaling between world space and volume space [[Components/Volume/src/OgreVolumeTextureSource.cpp:55-75]().
*   **`GridSource`**: A base class for discrete data sets, supporting trilinear interpolation and gradient calculation via Sobel filtering [[Components/Volume/include/OgreVolumeGridSource.h:42-45]().
*   **`CSGSource`**: Allows Constructive Solid Geometry operations (Union, Intersection, Difference) on other sources [[Components/Volume/include/OgreVolumeCSGSource.h:42-45]().
*   **`CacheSource`**: Wraps another source to cache density values, improving performance for expensive functions [[Components/Volume/include/OgreVolumeCacheSource.h:41-43]().

### Ray Intersection
The `Source` class provides `getFirstRayIntersection` for physics or interaction queries, using an iterative search along the ray to find the isosurface boundary [[Components/Volume/src/OgreVolumeSource.cpp:153-155]().

Sources: [[Components/Volume/include/OgreVolumeSource.h:88-102](), [[Components/Volume/src/OgreVolumeTextureSource.cpp:38-44]()

## Octree and LOD Management

The volume is partitioned using an octree represented by `OctreeNode`. Each node can be subdivided based on an `OctreeNodeSplitPolicy` [[Components/Volume/include/OgreVolumeOctreeNode.h:146-147]().

### Chunk Loading Process
`VolumeChunk` manages the loading of geometry, which can be performed asynchronously using OGRE's `WorkQueue` [[Components/Volume/src/OgreVolumeChunk.cpp:78-86]().

1.  **`loadChunk`**: Initializes the process, checking if the current level should create geometry based on `createGeometryFromLevel` [[Components/Volume/src/OgreVolumeChunk.cpp:55-63]().
2.  **`prepareGeometry`**: Executed in a background thread; it populates the `OctreeNode`, runs the `DualGridGenerator`, and fills the `MeshBuilder` [[Components/Volume/src/OgreVolumeChunk.cpp:79]().
3.  **`loadGeometry`**: Executed on the main thread; it transfers the built mesh data into hardware buffers [[Components/Volume/src/OgreVolumeChunk.cpp:80-81]().

### Error Calculation
LOD selection is governed by `maxScreenSpaceError`. The system calculates a geometric error for each chunk, which is then compared against the screen space projection to decide whether to render a chunk or its more detailed children [[Components/Volume/include/OgreVolumeChunk.h:84-86](), [[Components/Volume/src/OgreVolumeChunk.cpp:104-107]().

Sources: [[Components/Volume/include/OgreVolumeChunk.h:55-107](), [[Components/Volume/src/OgreVolumeOctreeNode.cpp:122-136]()

## Mesh Generation

OGRE uses a Dual Grid approach to ensure water-tight meshes between different LOD levels.

### Dual Grid Generator
The `DualGridGenerator` traverses the octree nodes and identifies cells that cross the isosurface. It uses `nodeProc`, `faceProc`, `edgeProc`, and `vertProc` to generate the dual grid vertices [[Components/Volume/src/OgreVolumeDualGridGenerator.cpp:40-89](). This process effectively generates a mesh that follows the isosurface while handling transitions between different octree depths.

### Mesh Construction
The `MeshBuilder` class collects vertices and indices. It optimizes the mesh by reusing indices for identical vertices using a `std::map<Vertex, uint32>` [[Components/Volume/include/OgreVolumeMeshBuilder.h:142-161]().

**Code Entity Relationship: Mesh Building**
```mermaid
classDiagram
    class Chunk {
        -MeshBuilder* mMeshBuilder
        -DualGridGenerator* mDualGridGenerator
        +loadGeometry()
    }
    class MeshBuilder {
        -VecVertex mVertices
        -VecIndices mIndices
        +generateBuffers(RenderOperation& op)
        +addVertex(Vertex& v)
    }
    class DualGridGenerator {
        +nodeProc(OctreeNode* n)
        +vertProc()
    }
    class RenderOperation {
        +VertexData* vertexData
        +IndexData* indexData
    }

    Chunk *-- MeshBuilder
    Chunk *-- DualGridGenerator
    MeshBuilder ..> RenderOperation : "fills"
    DualGridGenerator ..> MeshBuilder : "calls addVertex"
```
Sources: [[Components/Volume/src/OgreVolumeMeshBuilder.cpp:69-157](), [[Components/Volume/src/OgreVolumeDualGridGenerator.cpp:40-89]()

## Sample Implementation: VolumeTex

The `VolumeTex` sample demonstrates rendering a dynamic volume using a Julia fractal.

*   **Dynamic Update**: The sample creates a manual 3D texture (`TEX_TYPE_3D`) and populates it by evaluating a Julia fractal function for every voxel [[Samples/VolumeTex/src/VolumeTex.cpp:40-41](), [[Samples/VolumeTex/src/VolumeTex.cpp:125-158]().
*   **VolumeRenderable**: A specialized renderable that uses the 3D texture to visualize the volume [[Samples/VolumeTex/src/VolumeTex.cpp:58-59]().
*   **Configuration**: The system can be configured via `.cfg` files, defining parameters like `sourceDimensions`, `baseError`, and `skirtFactor` [[Samples/Media/volumeTerrain/volumeTerrain.cfg:1-36]().

Sources: [[Samples/VolumeTex/src/VolumeTex.cpp:33-105](), [[Samples/Media/volumeTerrain/volumeTerrain.cfg:1-45]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Samples/Browser/include/SampleBrowser.h
- Samples/Common/include/Sample.h
- Samples/Common/include/SampleContext.h
- Samples/Common/include/SdkSample.h
- Samples/Media/materials/programs/GLSL/SampleLib_InstancedViewports.glsl
- Samples/ShaderSystem/include/OgreShaderExInstancedViewports.h
- Samples/ShaderSystem/include/ShaderSystem.h
- Samples/ShaderSystem/src/OgreShaderExInstancedViewports.cpp
- Samples/ShaderSystem/src/ShaderSystem.cpp
- Tests/OgreMain/include/ResourceLocationPriorityTest.h
- Tests/OgreMain/src/General.cpp
- Tests/OgreMain/src/ResourceLocationPriorityTest.cpp
- Tests/VisualTests/Common/include/VisualTest.h
- Tests/VisualTests/Context/CMakeLists.txt
- Tests/VisualTests/Context/include/TestContext.h
- Tests/VisualTests/Context/src/TestContext.cpp
- Tests/VisualTests/PlayPen/CMakeLists.txt
- Tests/VisualTests/PlayPen/include/PlayPenTests.h
- Tests/VisualTests/PlayPen/src/PlayPenTestPlugin.cpp
- Tests/VisualTests/PlayPen/src/PlayPenTests.cpp
- Tests/VisualTests/VTests/CMakeLists.txt
- Tests/VisualTests/VTests/include/CubeMappingTest.h
- Tests/VisualTests/VTests/src/CubeMappingTest.cpp
- Tests/VisualTests/VTests/src/ParticleTest.cpp
- Tests/VisualTests/VTests/src/StencilShadowTest.cpp
- Tests/VisualTests/VTests/src/VTestPlugin.cpp

</details>



This page provides an overview of the development and testing tools available within the OGRE ecosystem. These tools assist developers in exploring the engine's capabilities, testing rendering features, and integrating with other technologies. For information about building and deploying OGRE, see [Build System and Deployment](#7).

## Sample Browser and Application Framework

The Sample Browser is an interactive application that demonstrates OGRE's capabilities through runnable examples. It is built upon the `OgreBites` component, which provides a cross-platform application framework for rapid development.

```mermaid
graph TD
    subgraph "Application Layer"
        SampleBrowser["SampleBrowser"]
        SdkSample["SdkSample"]
    end

    subgraph "Framework Layer (OgreBites)"
        SampleContext["SampleContext"]
        ApplicationContext["ApplicationContext"]
        TrayManager["TrayManager"]
        CameraMan["CameraMan"]
        InputListener["InputListener"]
    end

    SampleBrowser -- "inherits" --> SampleContext
    SampleContext -- "inherits" --> ApplicationContext
    SdkSample -- "inherits" --> Sample["OgreBites::Sample"]
    
    SampleBrowser -- "manages" --> SdkSample
    SdkSample -- "uses" --> TrayManager
    SdkSample -- "uses" --> CameraMan
    ApplicationContext -- "implements" --> InputListener
```

Sources: [Samples/Browser/include/SampleBrowser.h:75-76](), [Samples/Common/include/SampleContext.h:43-44](), [Samples/Common/include/SdkSample.h:71-72]()

### Key Components

- **SampleBrowser**: The main entry point that manages the lifecycle of various samples. It handles the "carousel" UI for selection and transitions between sample states [Samples/Browser/include/SampleBrowser.h:75-102]().
- **ApplicationContext**: Provides a simplified, cross-platform initialization sequence for Ogre, handling window creation, resource location, and render system setup [Samples/Common/include/SampleContext.h:43-49]().
- **SdkSample**: A base class for individual samples that provides a default camera controller (`CameraMan`), frame statistics, and the `SdkTrays` UI system [Samples/Common/include/SdkSample.h:71-177]().
- **Input Handling**: Uses an `InputListenerChain` to distribute keyboard, mouse, and touch events across UI elements and scene logic [Samples/Common/include/SdkSample.h:37-66]().

For details, see [Sample Browser and Application Framework](#6.1).

## Visual Testing Framework

The Visual Testing Framework provides automated visual regression testing. It runs specific rendering scenarios, captures screenshots at deterministic frame counts, and compares them against reference images.

```mermaid
graph TD
    TestContext["TestContext"]
    VisualTest["VisualTest"]
    TestBatch["TestBatch"]
    ImageValidator["ImageValidator"]
    
    TestContext -- "runs" --> VisualTest
    TestContext -- "records" --> TestBatch
    TestBatch -- "validates" --> ImageValidator
    
    subgraph "Output"
        HTMLWriter["HTMLWriter"]
        CppUnitWriter["CppUnitResultWriter"]
    end
    
    TestBatch -- "reports via" --> HTMLWriter
    TestBatch -- "reports via" --> CppUnitWriter
```

Sources: [Tests/VisualTests/Context/src/TestContext.cpp:48-94](), [Tests/VisualTests/Common/include/VisualTest.h:42-53]()

### Testing Mechanics

- **Deterministic Execution**: The framework uses fixed timesteps (`mTimestep`) to ensure that physics and animations are consistent across runs for pixel-perfect comparison [Tests/VisualTests/Context/src/TestContext.cpp:48-49]().
- **Screenshot Pipeline**: Tests specify exact frame numbers for capture using `addScreenshotFrame(int frame)` [Samples/Common/include/Sample.h:139-142]().
- **Comparison Logic**: Captured images are validated against a reference set, generating diff images and HTML reports to highlight regressions [Tests/VisualTests/Context/src/TestContext.cpp:167-173]().

For details, see [Visual Testing Framework](#6.2).

## Python and Language Bindings

OGRE provides extensive language bindings, primarily via SWIG, allowing the engine to be used in Python, C#, and Java environments.

### Python and NumPy

The Python integration is defined in the `Ogre.i` interface file. It includes specialized support for **NumPy**, enabling high-performance data exchange between Python and Ogre's hardware buffers (e.g., textures, vertex data) without expensive copying.

| Feature | Code Entity |
| --- | --- |
| SWIG Interface | `OgreMain/include/Ogre.i` |
| Python Helper | `HighPy` (Helper module) |
| NumPy Support | Buffer protocol implementations in `Ogre.i` |

Sources: [OgreMain/include/Ogre.i:1-146]()

For details, see [Python and Language Bindings](#6.3).

## Content Pipeline Tools

OGRE includes a suite of command-line utilities and plugins to convert assets from various DCC (Digital Content Creation) tools into Ogre-native formats (`.mesh`, `.skeleton`, `.scene`).

### Tool Overview

| Tool | Purpose |
| --- | --- |
| **OgreXMLConverter** | Converts between binary `.mesh`/`.skeleton` and human-readable XML. |
| **OgreMeshUpgrader** | Updates older `.mesh` file versions to the current engine version. |
| **AssimpConverter** | Uses the Assimp library to import a wide variety of 3D formats (FBX, OBJ, etc). |
| **DotScene Plugin** | Handles serialization and loading of `.scene` files (XML-based scene graphs). |

### PlayPen Regression Suite
The `PlayPen` suite is a specialized collection of visual tests used to verify the content pipeline and specific rendering features like manual LODs, skeletal animation, and material blending [Tests/VisualTests/PlayPen/src/PlayPenTests.cpp:70-131]().

Sources: [Tests/VisualTests/PlayPen/src/PlayPenTestPlugin.cpp:33-135](), [Tests/VisualTests/PlayPen/src/PlayPenTests.cpp:154-165]()

For details, see [Content Pipeline Tools](#6.4).

---

# Page: Sample Browser and Application Framework

# Sample Browser and Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMake/Templates/Android_resources.cfg.in
- CMake/Templates/resources.cfg.in
- Components/Bites/include/OgreAdvancedRenderControls.h
- Components/Bites/include/OgreApplicationContext.h
- Components/Bites/include/OgreApplicationContextBase.h
- Components/Bites/include/OgreApplicationContextQt.h
- Components/Bites/include/OgreCameraMan.h
- Components/Bites/include/OgreImGuiInputListener.h
- Components/Bites/include/OgreInput.h
- Components/Bites/include/OgreSGTechniqueResolverListener.h
- Components/Bites/include/OgreStaticPluginLoader.h
- Components/Bites/include/OgreTrays.h
- Components/Bites/include/OgreWindowEventUtilities.h
- Components/Bites/src/OgreAdvancedRenderControls.cpp
- Components/Bites/src/OgreApplicationContextAndroid.cpp
- Components/Bites/src/OgreApplicationContextBase.cpp
- Components/Bites/src/OgreApplicationContextQt.cpp
- Components/Bites/src/OgreApplicationContextSDL.cpp
- Components/Bites/src/OgreCameraMan.cpp
- Components/Bites/src/OgreImGuiInputListener.cpp
- Components/Bites/src/OgreSGTechniqueResolverListener.cpp
- Components/Bites/src/OgreTrays.cpp
- Components/Bites/src/OgreWindowEventUtilities.cpp
- Components/Bites/src/SDLInputMapping.h
- Docs/src/tutorials/basictutorials/basictutorial1.md
- Docs/src/tutorials/basictutorials/basictutorial2.md
- Docs/src/tutorials/basictutorials/basictutorial3.md
- Docs/src/tutorials/basictutorials/images/bt2_light_dir_1.png
- Docs/src/tutorials/basictutorials/images/bt2_light_dir_2.png
- Docs/src/tutorials/basictutorials/images/bt2_ninja1.jpg
- Docs/src/tutorials/basictutorials/images/bt2_ninja2.jpg
- Docs/src/tutorials/basictutorials/images/bt2_ninja3.jpg
- Docs/src/tutorials/basictutorials/images/bt2_plane_normal.png
- Docs/src/tutorials/manualmesh.md
- Docs/src/tutorials/setup.md
- Samples/Browser/include/SampleBrowser.h
- Samples/Common/include/Sample.h
- Samples/Common/include/SampleContext.h
- Samples/Common/include/SdkSample.h
- Samples/Media/materials/programs/GLSL/SampleLib_InstancedViewports.glsl
- Samples/Python/raw_sample.py
- Samples/Python/sample.py
- Samples/ShaderSystem/include/OgreShaderExInstancedViewports.h
- Samples/ShaderSystem/include/ShaderSystem.h
- Samples/ShaderSystem/src/OgreShaderExInstancedViewports.cpp
- Samples/ShaderSystem/src/ShaderSystem.cpp
- Samples/Tutorials/BasicTutorial1.cpp
- Samples/Tutorials/BasicTutorial2.cpp
- Samples/Tutorials/Bootstrap.cpp
- Samples/Tutorials/CMakeLists.txt

</details>



The Sample Browser is a comprehensive application framework within the OGRE repository that serves as a cross-platform entry point for exploring engine capabilities. It is built upon the `OgreBites` component, which provides a high-level abstraction for application initialization, input handling, and basic UI.

## ApplicationContext Framework

The foundation of any OGRE application in this framework is `OgreBites::ApplicationContextBase` and its platform-specific derivatives (e.g., `ApplicationContextSDL`, `ApplicationContextAndroid`). This class encapsulates the boilerplate required to initialize the `Ogre::Root`, configure render systems, and manage the main render loop.

### Initialization Sequence
The `initApp()` function orchestrates the startup sequence, ensuring components are initialized in the correct order to support advanced features like the RTShader System (RTSS).

```mermaid
sequenceDiagram
    participant App as ApplicationContextBase
    participant Root as Ogre::Root
    participant Win as RenderWindow
    participant RTSS as ShaderGenerator
    
    App->>App: createRoot()
    App->>Root: new Root(pluginsPath, configPath, logPath)
    App->>App: oneTimeConfig()
    Note over App, Root: Loads ogre.cfg or shows ConfigDialog
    App->>App: setup()
    App->>Root: initialise(false)
    App->>App: createWindow()
    App->>App: locateResources()
    App->>App: initialiseRTShaderSystem()
    App->>RTSS: initialize()
    App->>App: loadResources()
    App->>Root: addFrameListener(this)
```

Sources: [Components/Bites/src/OgreApplicationContextBase.cpp:59-79](), [Components/Bites/src/OgreApplicationContextBase.cpp:171-182](), [Components/Bites/src/OgreApplicationContextBase.cpp:184-207]()

### Key Classes and Responsibilities
| Class | File | Responsibility |
| :--- | :--- | :--- |
| `ApplicationContextBase` | [Components/Bites/include/OgreApplicationContextBase.h]() | Base logic for Root, RTSS, and Resource management. |
| `ApplicationContext` | [Components/Bites/include/OgreApplicationContext.h:77]() | Typedef to platform-specific implementation (SDL/Android). |
| `SampleContext` | [Samples/Common/include/SampleContext.h:43]() | Extends context to manage a queue of `Sample` objects. |
| `InputListener` | [Components/Bites/include/OgreInput.h]() | Interface for receiving keyboard, mouse, and touch events. |

Sources: [Components/Bites/include/OgreApplicationContext.h:55-103](), [Samples/Common/include/SampleContext.h:43-55]()

## Sample Browser Architecture

The `SampleBrowser` is a specialized `SampleContext` that manages a collection of `Sample` objects, often loaded dynamically via plugins. It provides a visual carousel for selection and a unified GUI for engine configuration.

### System Mapping: Browser to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Concept"
        A["Main Loop"]
        B["Sample Selection"]
        C["Input Routing"]
        D["UI Widgets"]
    end

    subgraph "Code Entity Space"
        A1["Ogre::Root::startRendering()"]
        B1["OgreBites::SampleBrowser::runSample()"]
        C1["OgreBites::InputListenerChain"]
        D1["OgreBites::TrayManager"]
        D2["OgreBites::Widget"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- D2
```

Sources: [Samples/Common/include/SampleContext.h:115-147](), [Samples/Browser/include/SampleBrowser.h:121-162](), [Samples/Common/include/SdkSample.h:37-66](), [Components/Bites/src/OgreTrays.cpp:17-22]()

## SdkTrays UI System

`SdkTrays` is a lightweight, overlay-based UI system included in `OgreBites`. It is designed for simple debugging and sample controls without the overhead of a full-featured UI library.

### Tray Management
The `TrayManager` organizes widgets into predefined locations: `TL_TOPLEFT`, `TL_TOP`, `TL_TOPRIGHT`, `TL_LEFT`, `TL_CENTER`, `TL_RIGHT`, `TL_BOTTOMLEFT`, `TL_BOTTOM`, and `TL_BOTTOMRIGHT`.

*   **Widget Base**: All UI elements (Buttons, Sliders, Labels) inherit from `OgreBites::Widget` [Components/Bites/src/OgreTrays.cpp:17]().
*   **Input Handling**: `TrayManager` implements `InputListener`. It performs ray-casting against overlay elements to determine which widget is under the cursor [Components/Bites/src/OgreTrays.cpp:54-64]().

### Common Widgets
*   **Button**: Handles BS_UP, BS_OVER, and BS_DOWN states with material swaps [Components/Bites/src/OgreTrays.cpp:178-197]().
*   **SelectMenu**: Provides dropdown functionality.
*   **Slider**: Allows numerical input through a draggable handle.
*   **ParamsPanel**: Displays a list of key-value pairs, often used for frame statistics [Samples/Common/include/SdkSample.h:173]().

Sources: [Components/Bites/src/OgreTrays.cpp:17-52](), [Samples/Common/include/SdkSample.h:169-175]()

## Camera and Input Handling

### CameraMan
The `OgreBites::CameraMan` class provides common camera control schemes:
*   **CS_FREELOOK**: Standard WASD + Mouse look.
*   **CS_ORBIT**: Camera orbits around a fixed target point.
*   **CS_MANUAL**: No automatic movement.

It operates by manipulating a `SceneNode` rather than the `Camera` directly to allow for smooth interpolation and easier attachment of other objects [Samples/Common/include/SdkSample.h:97-101]().

### InputListenerChain
To handle multiple systems competing for input (e.g., UI vs. Camera), the framework uses an `InputListenerChain`. This allows the `TrayManager` to consume events first; if not handled, they pass to the `CameraMan` or the `Sample` logic.

```mermaid
flowchart LR
    Event["OS Input Event"] --> Chain["InputListenerChain"]
    Chain --> Trays["TrayManager (UI)"]
    Trays -- "Not Handled" --> Cam["CameraMan"]
    Cam -- "Not Handled" --> Smpl["SdkSample Logic"]
```

Sources: [Samples/Common/include/SdkSample.h:37-66](), [Samples/Common/include/SdkSample.h:117-124]()

## Runtime Shader System (RTSS) Integration

The Application Framework provides first-class support for the RTSS, which is essential for modern renderers (D3D11, OpenGL 3+, Metal) that lack a fixed-function pipeline.

*   **Initialization**: `ApplicationContextBase::initialiseRTShaderSystem()` sets up the `ShaderGenerator` singleton [Components/Bites/src/OgreApplicationContextBase.cpp:98-118]().
*   **Technique Resolution**: A `SGTechniqueResolverListener` is registered with the `MaterialManager`. When a material lacks a supported technique, the RTSS listener generates a shader-based one on the fly [Components/Bites/src/OgreApplicationContextBase.cpp:109-112]().
*   **Shader Caching**: The framework supports writing generated shaders to disk to reduce startup time in subsequent runs [Components/Bites/src/OgreApplicationContextBase.cpp:120-143]().

Sources: [Components/Bites/src/OgreApplicationContextBase.cpp:98-169](), [Samples/ShaderSystem/src/ShaderSystem.cpp:80-85]()

## Sample Browser Data Flow

The following diagram details how the Sample Browser transitions between the menu state and a running sample.

```mermaid
flowchart TD
    subgraph "Menu State"
        M1["Dummy Scene Active"]
        M2["TrayManager: showAll()"]
        M3["Carousel Animation"]
    end

    subgraph "Sample Execution"
        S1["Sample::_setup()"]
        S2["createSceneManager()"]
        S3["setupContent()"]
        S4["InputListenerChain Setup"]
    end

    M1 -->|runSample| S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    
    S4 -->|ESC / Stop| Shutdown["Sample::_shutdown()"]
    Shutdown --> M1
```

Sources: [Samples/Browser/include/SampleBrowser.h:121-162](), [Samples/Common/include/Sample.h:164-175](), [Samples/Common/include/SampleContext.h:65-110]()

## Configuration and Resources

The framework relies on standard configuration files, typically found in the `bin` directory:
*   **plugins.cfg**: Defines which RenderSystems and Plugins (like ParticleFX) to load [Components/Bites/src/OgreApplicationContextBase.cpp:189-201]().
*   **resources.cfg**: Defines the search paths for meshes, textures, and scripts. The framework automatically parses this file and initializes resource groups [CMake/Templates/resources.cfg.in:1-13]().

Sources: [Components/Bites/src/OgreApplicationContextBase.cpp:184-207](), [CMake/Templates/resources.cfg.in:1-13]()

---

# Page: Visual Testing Framework

# Visual Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Tests/CMakeLists.txt
- Tests/OgreMain/include/EdgeBuilderTests.h
- Tests/OgreMain/include/FileSystemArchiveTests.h
- Tests/OgreMain/include/MeshSerializerTests.h
- Tests/OgreMain/include/MeshWithoutIndexDataTests.h
- Tests/OgreMain/include/RenderSystemCapabilitiesTests.h
- Tests/OgreMain/include/ResourceLocationPriorityTest.h
- Tests/OgreMain/include/RootWithoutRenderSystemFixture.h
- Tests/OgreMain/include/ZipArchiveTests.h
- Tests/OgreMain/src/EdgeBuilderTests.cpp
- Tests/OgreMain/src/FileSystemArchiveTests.cpp
- Tests/OgreMain/src/General.cpp
- Tests/OgreMain/src/InstancingTests.cpp
- Tests/OgreMain/src/MeshSerializerTests.cpp
- Tests/OgreMain/src/MeshWithoutIndexDataTests.cpp
- Tests/OgreMain/src/ResourceLocationPriorityTest.cpp
- Tests/OgreMain/src/RootWithoutRenderSystemFixture.cpp
- Tests/OgreMain/src/StreamSerialiserTests.cpp
- Tests/OgreMain/src/StringTests.cpp
- Tests/OgreMain/src/ZipArchiveTests.cpp
- Tests/VisualTests/Common/include/VisualTest.h
- Tests/VisualTests/Context/CMakeLists.txt
- Tests/VisualTests/Context/include/TestContext.h
- Tests/VisualTests/Context/src/TestContext.cpp
- Tests/VisualTests/PlayPen/CMakeLists.txt
- Tests/VisualTests/PlayPen/include/PlayPenTests.h
- Tests/VisualTests/PlayPen/src/PlayPenTestPlugin.cpp
- Tests/VisualTests/PlayPen/src/PlayPenTests.cpp
- Tests/VisualTests/VTests/CMakeLists.txt
- Tests/VisualTests/VTests/include/CubeMappingTest.h
- Tests/VisualTests/VTests/src/CubeMappingTest.cpp
- Tests/VisualTests/VTests/src/ParticleTest.cpp
- Tests/VisualTests/VTests/src/StencilShadowTest.cpp
- Tests/VisualTests/VTests/src/VTestPlugin.cpp
- Tests/src/main.cpp

</details>



## Purpose and Scope

The Visual Testing Framework is a specialized testing system for validating the visual output of the OGRE rendering engine. It provides automated tools for capturing screenshots of rendered scenes, comparing them to established reference images, and generating detailed reports to identify visual regressions. This framework ensures that architectural changes, shader updates, or render system modifications do not inadvertently alter the intended visual appearance of OGRE-rendered scenes.

## System Architecture

### Component Overview

The framework is built around a central context that manages the lifecycle of visual tests, from environment setup to result reporting.

```mermaid
graph TD
    TestContext["TestContext"]
    VisualTest["VisualTest"]
    TestBatch["TestBatch"]
    ImageValidator["ImageValidator"]
    HTMLWriter["HTMLWriter"]
    CppUnitWriter["CppUnitResultWriter"]
    VTestPlugin["VTestPlugin"]
    PlayPenPlugin["PlayPenTestPlugin"]
    SpecificTests["Test Implementations"]
    
    TestContext -- "executes" --> VisualTest
    TestContext -- "manages" --> TestBatch
    TestBatch -- "compares via" --> ImageValidator
    TestContext -- "generates" --> HTMLWriter
    TestContext -- "generates" --> CppUnitWriter
    TestContext -- "loads" --> VTestPlugin
    TestContext -- "loads" --> PlayPenPlugin
    VTestPlugin -- "contains" --> SpecificTests
    PlayPenPlugin -- "contains" --> SpecificTests
    VisualTest <|-- SpecificTests
```

Sources: 
- [Tests/VisualTests/Context/src/TestContext.cpp:48-202]()
- [Tests/VisualTests/Context/include/TestContext.h:46-150]()
- [Tests/VisualTests/Common/include/VisualTest.h:42-95]()
- [Tests/VisualTests/PlayPen/src/PlayPenTestPlugin.cpp:33-177]()

### Test Execution Flow

The framework utilizes a deterministic frame-by-frame rendering loop to ensure that screenshots are captured at exact moments across different runs.

```mermaid
sequenceDiagram
    participant User
    participant TestContext
    participant Plugin as "Test Plugin"
    participant Test as "Visual Test"
    participant Batch as "Test Batch"
    participant Validator as "Image Validator"
    participant Writer as "Result Writer"
    
    User->>TestContext: Run with arguments (argc, argv)
    TestContext->>TestContext: setup() & setupDirectories()
    TestContext->>Plugin: loadTests()
    Plugin->>TestContext: Return SampleSet
    
    loop For each test in mTests
        TestContext->>Test: runSample(s)
        Test->>Test: setupContent()
        
        loop Rendering Loop
            TestContext->>Test: frameStarted(evt)
            Note over TestContext, Test: Deterministic mTimestep applied
            alt Is Screenshot Frame
                TestContext->>Batch: writeContentsToFile()
            end
        end
    end
    
    alt Comparison Mode
        TestContext->>Batch: compareWith(Reference)
        Batch->>Validator: validate(test, ref)
        TestContext->>Writer: finishedTests()
    end
```

Sources:
- [Tests/VisualTests/Context/src/TestContext.cpp:104-177]()
- [Tests/VisualTests/Context/src/TestContext.cpp:215-289]()
- [Tests/VisualTests/Context/src/TestContext.cpp:431-507]()

## Core Components

### TestContext

The `TestContext` class (inheriting from `OgreBites::SampleContext`) is the primary driver. It handles the rendering window creation, render system selection, and the iteration through the test queue.

*   **Command Line Parsing**: Uses `Ogre::findCommandLineOpts` to configure behavior such as reference generation (`-r`), output directories (`-od`), and render system choice (`-rs`) [Tests/VisualTests/Context/src/TestContext.cpp:50-84]().
*   **Deterministic Control**: It overrides the frame loop to use a fixed `mTimestep` (defaulting to 0.01f), ensuring that physics and animations progress identically regardless of CPU/GPU speed [Tests/VisualTests/Context/src/TestContext.cpp:48-49]().
*   **Plugin Management**: Maps plugin names like "VTests" and "PlayPenTests" to their respective plugin instances [Tests/VisualTests/Context/src/TestContext.cpp:140-141]().

### VisualTest

The `VisualTest` class is a specialized `OgreBites::Sample` designed for visual validation.

*   **View Setup**: Automatically configures a "MainCamera" and a viewport with standard clipping distances [Tests/VisualTests/Common/include/VisualTest.h:56-66]().
*   **Animation Handling**: Maintains an `mAnimStateList` that is automatically updated in `frameStarted` using the context's deterministic time delta [Tests/VisualTests/Common/include/VisualTest.h:77-82]().
*   **Resource Management**: Uses a `TRANSIENT_RESOURCE_GROUP` that is cleared after each test to prevent cross-test resource leakage [Tests/VisualTests/Common/include/VisualTest.h:69-74]().

### PlayPen Regression Suite

The `PlayPen` suite is a massive collection of regression tests covering legacy bugs and specific engine features. It is managed by `PlaypenTestPlugin` [Tests/VisualTests/PlayPen/src/PlayPenTestPlugin.cpp:33-35]().

Examples of PlayPen tests include:
*   **LOD Validation**: `PlayPen_ManualLOD` tests meshes with manual Level of Detail levels [Tests/VisualTests/PlayPen/src/PlayPenTests.cpp:70-75]().
*   **Blending**: `PlayPen_ManualBlend` validates `LBX_BLEND_MANUAL` operations [Tests/VisualTests/PlayPen/src/PlayPenTests.cpp:175-180]().
*   **Shadows**: Extensive tests for stencil shadows, texture shadows, and PSSM [Tests/VisualTests/PlayPen/src/PlayPenTestPlugin.cpp:118-125]().

## Comparison Pipeline

### Image Validation Metrics

The `ImageValidator` (referenced in `TestBatch`) performs comparisons using several mathematical models:
1.  **MSE (Mean Squared Error)**: Measures the average squared difference between pixel values.
2.  **PSNR (Peak Signal-to-Noise Ratio)**: A ratio between the maximum possible power of a signal and the power of corrupting noise.
3.  **SSIM (Structural Similarity Index)**: A perception-based model that considers texture and luminance changes rather than just pixel differences.

Sources:
- [Tests/VisualTests/Common/include/ImageValidator.h:29-208]()

### Result Reporting

The framework supports multiple output formats:
*   **HTMLWriter**: Produces an `out.html` report featuring side-by-side comparisons of the "Current" run vs. the "Reference" set [Tests/VisualTests/Context/src/TestContext.cpp:31]().
*   **CppUnitResultWriter**: Outputs XML results compatible with CI systems like Jenkins or GitHub Actions [Tests/VisualTests/Context/src/TestContext.cpp:32]().

## Unit Test Fixtures

Beyond visual tests, the repository contains standard unit tests using GoogleTest. These often use the `RootWithoutRenderSystemFixture` to test engine logic (like SceneGraph or Mesh manipulation) without requiring a GPU context.

| Fixture / Test | Purpose |
| :--- | :--- |
| `RootWithoutRenderSystemFixture` | Base class for tests that only require `Ogre::Root` and core managers [Tests/OgreMain/include/RootWithoutRenderSystemFixture.h:35-36](). |
| `MeshSerializerTests` | Validates mesh export/import across different versions (e.g., v1.8, v1.10) [Tests/OgreMain/src/MeshSerializerTests.cpp:159-165](). |
| `MeshWithoutIndexDataTests` | Specifically tests point/line lists that do not use index buffers [Tests/OgreMain/src/MeshWithoutIndexDataTests.cpp:68-75](). |

Sources:
- [Tests/OgreMain/src/General.cpp:65-66]()
- [Tests/OgreMain/src/MeshSerializerTests.cpp:69-125]()
- [Tests/OgreMain/src/MeshWithoutIndexDataTests.cpp:45-56]()

## Practical Usage

### Directory Structure

The framework organizes output based on the Test Set Name and the RenderSystem used:

```text
/VisualTests
    /VTests
        /OpenGL
            /Reference        <-- Established baseline
            /2023_10_27_1200  <-- Current test run
                /info.cfg
                /ParticleTest_0035.png
                /out.html
```

Sources:
- [Tests/VisualTests/Context/src/TestContext.cpp:154-171]()
- [Tests/VisualTests/Context/src/TestContext.cpp:398-428]()

### Generating References

To establish a new baseline for a suite of tests:
```bash
TestContext -ts "VTests" -r -rs "OpenGL 3+"
```
The `-r` flag tells the `TestContext` to save captured frames into the `Reference` directory instead of comparing them [Tests/VisualTests/Context/src/TestContext.cpp:72]().

Sources:
- [Tests/VisualTests/Context/src/TestContext.cpp:48-94]()
- [Tests/VisualTests/Context/src/TestContext.cpp:160-161]()

---

# Page: Python and Language Bindings

# Python and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/Bites/include/OgreBites.i
- Components/Csharp/CMakeLists.txt
- Components/Java/CMakeLists.txt
- Components/Overlay/include/OgreImGuiOverlay.h
- Components/Overlay/include/OgreOverlay.i
- Components/Overlay/src/OgreImGuiOverlay.cpp
- Components/Python/CMakeLists.txt
- Components/Python/HighPy.py
- Components/Python/Numpy.py
- Components/Python/__init__.py
- Docs/src/images/numpy_arr.png
- Docs/src/images/numpy_final.png
- Docs/src/tutorials/numpy.md
- OgreMain/include/Ogre.h
- OgreMain/include/Ogre.i
- Samples/Csharp/README.md
- Samples/Csharp/example.cs
- Samples/Python/numpy_sample.ipynb
- Samples/Python/numpy_sample.py
- Samples/Simple/include/ImGuiDemo.h
- Samples/Simple/include/TextureFX.h

</details>



This page documents how to use OGRE with Python, C#, and Java, with a special focus on Python's NumPy integration and the high-level `HighPy` helper module. OGRE uses SWIG (Simplified Wrapper and Interface Generator) to automatically generate these bindings from C++ headers.

## Architecture Overview

The binding system relies on a central SWIG interface file, `Ogre.i`, which defines how C++ entities are mapped to target languages.

```mermaid
graph TD
    subgraph "C++ Engine Layer"
        OgreMain["OgreMain (C++)"]
        Components["Components (RTSS, Overlay, Terrain, Bullet)"]
    end
    
    subgraph "SWIG Binding Layer"
        OgreI["Ogre.i (Main Interface)"]
        ComponentI["OgreRTShader.i, OgreOverlay.i, etc."]
        SWIG_Tool["SWIG Generator"]
    end
    
    subgraph "Language Targets"
        PythonMod["Python (Ogre.py + _Ogre.so/pyd)"]
        JavaMod["Java (OgreJNI + Ogre.jar)"]
        CSharpMod["C# (libOgre + Ogre.dll)"]
    end

    OgreMain --> OgreI
    Components --> ComponentI
    OgreI --> SWIG_Tool
    ComponentI --> SWIG_Tool
    
    SWIG_Tool --> PythonMod
    SWIG_Tool --> JavaMod
    SWIG_Tool --> CSharpMod
```

Sources: [OgreMain/include/Ogre.i:1-21](), [Components/Python/CMakeLists.txt:57-106](), [Components/Java/CMakeLists.txt:98-113](), [Components/Csharp/CMakeLists.txt:82-94]()

## Python Integration

Python bindings provide a "pythonic" interface to OGRE, supporting standard protocols for sequences and buffers.

### The Ogre.i Interface
The `Ogre.i` file is the heart of the bindings. It handles:
- **Shared Pointers**: Automatically wraps `Ogre::SharedPtr` to language-native smart pointers or objects [OgreMain/include/Ogre.i:162-166]().
- **Operator Overloading**: Maps C++ operators like `+`, `-`, `*`, `/` to Python slots like `__add__`, `__sub__`, etc [OgreMain/include/Ogre.i:132-143]().
- **Sequence Protocol**: Implements `__getitem__`, `__setitem__`, and `__len__` for OGRE vector types [OgreMain/include/Ogre.i:169-179]().
- **Exceptions**: Translates C++ exceptions into native Python/Java/C# exceptions [OgreMain/include/Ogre.i:111-126]().

### HighPy: High-Level Helper Module
`HighPy.py` provides a simplified, functional-style API for rapid prototyping. It abstracts the `ApplicationContext` and `SceneManager` setup.

| Function | Description | Source |
|----------|-------------|--------|
| `window_create` | Initializes OGRE and creates a window with optional coordinate system flags (`AXES_ZFORWARD_YDOWN` for OpenCV style). | [Components/Python/HighPy.py:158-170]() |
| `window_draw` | Polls events and updates the render window; returns the last key pressed. | [Components/Python/HighPy.py:172-186]() |
| `window_use_imgui` | Enables Dear ImGui for a specific window using a callback for UI rendering. | [Components/Python/HighPy.py:188-205]() |
| `imshow` | Displays a background image in the window (similar to OpenCV's `imshow`). | [Components/Python/HighPy.py:228-241]() |

Sources: [Components/Python/HighPy.py:1-241](), [Docs/src/tutorials/numpy.md:11-46]()

### NumPy Interoperability
OGRE supports zero-copy data exchange with NumPy by implementing the Python Buffer Protocol.

- **Data Flow (Input)**: A NumPy array can be passed directly to `Ogre.Image.loadDynamicImage`. The Python binding accepts any object implementing the Buffer Protocol, treating it as a raw `uchar*` [Docs/src/tutorials/numpy.md:55-70]().
- **Data Flow (Output)**: To read back pixels, memory is allocated via NumPy (`np.empty`), wrapped in an `Ogre.PixelBox`, and filled using `copyContentsToMemory` [Docs/src/tutorials/numpy.md:78-85]().

```mermaid
sequenceDiagram
    participant NP as NumPy Array
    participant OPy as Ogre.Image (Python)
    participant OCore as Ogre::Image (C++)
    
    Note over NP, OCore: Zero-Copy Texture Upload
    NP->>OPy: Pass array to loadDynamicImage()
    OPy->>OCore: SWIG Typemap extracts raw pointer
    OCore->>OCore: Store pointer (No Copy)
    
    Note over NP, OCore: Memory must stay in scope!
```

Sources: [Docs/src/tutorials/numpy.md:48-90](), [OgreMain/include/Ogre.i:34-35]()

## Language Specifics

### C# and Java Bindings
While Python is the most common use case, OGRE provides robust support for C# and Java.

- **C#**: Uses `P/Invoke` via SWIG. It maps OGRE namespaces to `org.ogre` and handles `void*` as `System.IntPtr` [OgreMain/include/Ogre.i:98-108](). The build produces `Ogre.dll` [Components/Csharp/CMakeLists.txt:89-91]().
- **Java/Android**: Generates JNI wrappers. On Android, it includes specific hooks for `ANativeWindow` and `AAssetManager` to initialize the `ApplicationContext` [OgreMain/include/Ogre.i:68-88](), [Components/Bites/include/OgreBites.i:40-61]().

### ImGui Integration in Bindings
The `Ogre.Overlay` component includes `ImGui` bindings if enabled. 
- The `ImGuiOverlay` class manages the ImGui context and font texture atlas [Components/Overlay/include/OgreImGuiOverlay.h:24-45]().
- `ImGuiOverlay::NewFrame()` must be called before rendering UI elements [Components/Overlay/src/OgreImGuiOverlay.cpp:193-212]().
- Python users can use the `Ogre.ImGui` module to call standard ImGui functions [Docs/src/tutorials/numpy.md:35-46]().

Sources: [Components/Overlay/include/OgreOverlay.i:100-103](), [Components/Overlay/src/OgreImGuiOverlay.cpp:65-85](), [Components/Bites/include/OgreBites.i:36-38]()

## Threading and the GIL
By default, OGRE Python bindings hold the Global Interpreter Lock (GIL) during rendering. To allow background Python threads to run (e.g., for networking or AI), users must call `root.allowPyThread()` [Docs/src/tutorials/numpy.md:91-110](). This causes OGRE to release the GIL during blocking operations like vsync.

Sources: [Docs/src/tutorials/numpy.md:91-110](), [OgreMain/include/Ogre.i:111-126]()

---

# Page: Content Pipeline Tools

# Content Pipeline Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .codedocs
- CMake/Templates/html.cfg.in
- Docs/CMakeLists.txt
- Docs/doxygen-awesome.css
- Docs/ogre_style.css
- Docs/src/bibliography.bib
- Docs/src/tutorials/meshlod.md
- Docs/src/tutorials/quad_visual.png
- Docs/src/tutorials/reversed-depth.md
- Docs/src/tutorials/static-geometry.md
- Docs/src/tutorials/tutorials.md
- OgreMain/include/OgreCodec.h
- OgreMain/include/OgreImageCodec.h
- OgreMain/include/OgreMesh.h
- OgreMain/include/OgreMeshSerializer.h
- OgreMain/include/OgreSerializer.h
- OgreMain/include/OgreSubMesh.h
- OgreMain/src/OgreCodec.cpp
- OgreMain/src/OgreMesh.cpp
- OgreMain/src/OgreMeshSerializer.cpp
- OgreMain/src/OgreMeshSerializerImpl.cpp
- OgreMain/src/OgreMeshSerializerImpl.h
- OgreMain/src/OgreSerializer.cpp
- OgreMain/src/OgreSubMesh.cpp
- PlugIns/Assimp/CMakeLists.txt
- PlugIns/Assimp/include/OgreAssimpLoader.h
- PlugIns/Assimp/src/AssimpLoader.cpp
- PlugIns/DotScene/README.md
- PlugIns/DotScene/include/OgreDotSceneLoader.h
- PlugIns/DotScene/misc/dotscene.dtd
- PlugIns/DotScene/misc/example.scene
- PlugIns/DotScene/misc/validate.py
- PlugIns/DotScene/src/DotSceneLoader.cpp
- PlugIns/FreeImageCodec/include/OgreFreeImageCodec.h
- PlugIns/FreeImageCodec/src/OgreFreeImageCodec.cpp
- PlugIns/GLSLang/CMakeLists.txt
- PlugIns/GLSLang/include/OgreGLSLangProgramManager.h
- PlugIns/GLSLang/src/OgreGLSLang.cpp
- PlugIns/GLSLang/src/gl_types.h
- PlugIns/RsImageCodec/include/OgreRsImageCodec.h
- PlugIns/RsImageCodec/src/OgreRsImageCodec.cpp
- PlugIns/STBICodec/CMakeLists.txt
- PlugIns/STBICodec/include/OgreSTBICodec.h
- PlugIns/STBICodec/src/OgreSTBICodec.cpp
- PlugIns/STBICodec/src/stbi/stb_image.h
- PlugIns/STBICodec/src/stbi/stb_image_write.h
- Tests/OgreMain/src/PluginTests.cpp
- Tools/AssimpConverter/CMakeLists.txt
- Tools/AssimpConverter/main.cpp
- Tools/MeshUpgrader/src/main.cpp
- Tools/XMLConverter/docs/ogremeshxml.dtd
- Tools/XMLConverter/include/OgreXMLMeshSerializer.h
- Tools/XMLConverter/include/OgreXMLPrerequisites.h
- Tools/XMLConverter/include/OgreXMLSkeletonSerializer.h
- Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp
- Tools/XMLConverter/src/main.cpp

</details>



The OGRE content pipeline consists of a suite of command-line utilities and plugins designed to bridge the gap between Digital Content Creation (DCC) tools and the engine's optimized binary formats. These tools handle format conversion, version migration, and scene serialization.

## OgreXMLConverter

`OgreXMLConverter` is a fundamental tool used to convert between OGRE's binary formats (`.mesh` and `.skeleton`) and a human-readable XML format. This allows for manual inspection, version control diffing, and programmatic generation of assets.

### Implementation and Data Flow
The tool utilizes `Ogre::XMLMeshSerializer` and `Ogre::XMLSkeletonSerializer` to parse or generate XML data using the `pugixml` library [Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp:64-65]().

**Key Functions:**
* `XMLMeshSerializer::importMesh`: Loads an XML file and populates an `Ogre::Mesh` object [Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp:59-126]().
* `XMLMeshSerializer::exportMesh`: Serializes an `Ogre::Mesh` object into an XML file [Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp:128-154]().
* `parseArgs`: Handles command-line options such as endianness (`-E`), animation optimization (`-o`), and generating extremes for submeshes (`-x`) [Tools/XMLConverter/src/main.cpp:97-220]().

### XML Conversion Process
Title: XML to Binary Data Flow
```mermaid
graph TD
    subgraph "Input Space"
        A[".xml File"] --> B["pugixml::xml_document"]
    end

    subgraph "Logic Space (OgreXMLConverter)"
        B --> C["Ogre::XMLMeshSerializer::importMesh"]
        C --> D["Ogre::Mesh Object"]
        D --> E["Ogre::MeshSerializer::exportMesh"]
    end

    subgraph "Output Space"
        E --> F[".mesh Binary File"]
    end
```
Sources: [Tools/XMLConverter/src/main.cpp](), [Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp]()

---

## OgreMeshUpgrader

`OgreMeshUpgrader` is used to migrate `.mesh` files between different versions of the OGRE file format. It is essential when upgrading the engine version to ensure compatibility and to take advantage of new features like packed normals or optimized vertex caches.

### Key Features and Options
* **Version Migration**: Can target specific OGRE versions (1.0, 1.4, 1.7, 1.8, 1.10) using the `-V` flag [Tools/MeshUpgrader/src/main.cpp:190-203]().
* **Optimization**: Supports reordering indices for vertex cache utilization (`-optvtxcache`) and packing normals/tangents into `int_10_10_10_2` format (`-pack`) [Tools/MeshUpgrader/src/main.cpp:62-63]().
* **LOD Generation**: Integrates `Ogre::MeshLodGenerator` to automatically generate Level of Detail levels during the upgrade process [Tools/MeshUpgrader/src/main.cpp:31]().

### Implementation
The tool loads the source mesh using `MeshSerializer`, applies requested transformations (like generating tangents via `Mesh::buildTangentVectors`), and then writes it back using the version-specific `MeshSerializerImpl` [OgreMain/src/OgreMeshSerializerImpl.cpp:57-61]().

Sources: [Tools/MeshUpgrader/src/main.cpp](), [OgreMain/src/OgreMeshSerializerImpl.cpp]()

---

## AssimpConverter

The `AssimpConverter` tool provides a multi-format import pipeline by leveraging the Open Asset Import Library (Assimp). It allows OGRE to import assets from formats like FBX, Obj, Collada, and glTF.

### Integration with Ogre
The conversion logic is encapsulated in `Ogre::AssimpLoader`. It maps Assimp's scene nodes, meshes, and animations to OGRE entities.

* **Data Mapping**: Assimp's `aiMesh` is converted to `Ogre::SubMesh`, and `aiNodeAnim` tracks are mapped to `Ogre::AnimationTrack` [PlugIns/Assimp/src/AssimpLoader.cpp:179-225]().
* **IO System**: It implements a custom `Assimp::IOSystem` (`OgreIOSystem`) to allow Assimp to read files directly through OGRE's `ResourceGroupManager` [PlugIns/Assimp/src/AssimpLoader.cpp:100-147]().

Title: Assimp to Ogre Entity Mapping
```mermaid
classDiagram
    class "aiScene" {
        +aiMesh** mMeshes
        +aiNode* mRootNode
        +aiAnimation** mAnimations
     class "Ogre::Mesh" {
        +SubMeshList mSubMeshList
        +SkeletonPtr mSkeleton
    }
    class "Ogre::AssimpLoader" {
        +load(DataStreamPtr&, String&, SceneNode*)
    }
    "aiScene" --> "Ogre::AssimpLoader" : Input
    "Ogre::AssimpLoader" --> "Ogre::Mesh" : Output
```
Sources: [PlugIns/Assimp/src/AssimpLoader.cpp](), [Tools/AssimpConverter/main.cpp]()

---

## DotScene Plugin

The `DotScene` plugin provides a standardized way to serialize and deserialize entire scene graphs. Unlike `.mesh` files which describe single objects, `.scene` files (XML-based) describe the hierarchy of nodes, entities, lights, cameras, and terrain.

### DotSceneLoader Implementation
The `DotSceneLoader` class parses the `.scene` XML format and reconstructs the scene within a `SceneManager`.

* **Node Hierarchy**: Recursively processes `<node>` elements to create `SceneNode` instances [PlugIns/DotScene/src/DotSceneLoader.cpp:180-196]().
* **Entity Attachment**: Processes `<entity>` or `<item>` tags to create and attach objects to nodes [PlugIns/DotScene/src/DotSceneLoader.cpp:137-154]().
* **Codec Integration**: Registers itself as a `Codec` of type "scene", allowing scenes to be loaded via the standard `Codec` interface [PlugIns/DotScene/src/DotSceneLoader.cpp:112-129]().

Sources: [PlugIns/DotScene/src/DotSceneLoader.cpp](), [PlugIns/DotScene/include/OgreDotSceneLoader.h]()

---

## DCC Exporters

OGRE provides several legacy and maintained exporters for major 3D modeling software. These tools typically run within the DCC environment and use the OGRE SDK to serialize data.

| Tool | Purpose | Key Components |
| :--- | :--- | :--- |
| **MayaExport** | Exports geometry and animation from Autodesk Maya. | Uses Maya API to traverse DAG nodes. |
| **XSIExport** | Exports from Softimage XSI. | Interfaces with XSI SDK. |
| **MilkshapeExport** | Simple exporter for Milkshape 3D. | Handles basic vertex and skeletal data. |
| **LightwaveConverter** | Converts Lightwave LWO/LWS files. | Processes layers and surfaces into SubMeshes. |

### Common Export Logic
Most exporters follow a shared pattern:
1. Traverse the DCC scene graph.
2. Flatten geometry into `Ogre::VertexData` and `Ogre::IndexData`.
3. Extract skeletal transforms into `Ogre::Skeleton`.
4. Use `Ogre::MeshSerializer` to write binary `.mesh` files [OgreMain/src/OgreMeshSerializer.cpp:128-142]().

Sources: [OgreMain/src/OgreMeshSerializer.cpp](), [OgreMain/include/OgreMesh.h]()

---

# Page: Build System and Deployment

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci-build.yml
- .github/workflows/pip-build.yml
- CMake/ConfigureBuild.cmake
- CMake/Dependencies.cmake
- CMake/InstallResources.cmake
- CMake/Templates/OgreBuildSettings.h.in
- CMake/Templates/OgreComponents.h.in
- CMake/Templates/plugins.cfg.in
- CMake/Templates/samples.cfg.in
- CMake/Utils/OgreConfigTargets.cmake
- CMakeLists.txt
- Components/Bites/CMakeLists.txt
- Components/Bites/src/OgreStaticPluginLoader.cpp
- OgreMain/CMakeLists.txt
- OgreMain/include/OgreConfig.h
- PlugIns/CMakeLists.txt
- PlugIns/RsImageCodec/CMakeLists.txt
- PlugIns/RsImageCodec/src/Cargo.lock
- PlugIns/RsImageCodec/src/Cargo.toml
- SDK/Dockerfile
- Samples/Browser/CMakeLists.txt
- Samples/CMakeLists.txt
- ci-build.cmake
- pyproject.toml
- setup.py

</details>



This document provides a comprehensive overview of OGRE's build system and deployment mechanisms. It covers how to build, configure, and deploy OGRE across different platforms. For details on development tools, refer to [Development Tools](#6).

## Build System Overview

OGRE uses CMake as its primary build system, allowing for cross-platform build configuration and generation of native project files for various development environments. The system is designed to be flexible, supporting multiple platforms, rendering systems, and optional components.

```mermaid
graph TD
    CMake["CMake Configuration"]
    BuildFiles["Generated Build Files"]
    Build["Build Process"]
    Install["Installation & Deployment"]
    
    CMake --> |"generates"| BuildFiles
    BuildFiles --> |"executes"| Build
    Build --> |"produces"| Install
    
    subgraph "Configuration Options"
        Renderers["Render Systems"]
        Plugins["Plugins"]
        Components["Components"]
        Options["Build Options"]
        Platform["Target Platform"]
    end
    
    subgraph "Build Artifacts"
        Libs["Libraries"]
        Headers["Header Files"]
        Tools["Tools"]
        Samples["Samples"]
        Resources["Resource Files"]
    end
    
    Renderers --> CMake
    Plugins --> CMake
    Components --> CMake
    Options --> CMake
    Platform --> CMake
    
    Build --> Libs
    Build --> Headers
    Build --> Tools
    Build --> Samples
    Build --> Resources
```

Sources: [CMakeLists.txt:11-15](), [CMakeLists.txt:84-89](), [CMakeLists.txt:436-474]()

### Directory Structure

The build system is organized with the following key directories:

- `/CMake`: Contains CMake modules and utility scripts [CMakeLists.txt:78-82]()
- `/OgreMain`: The core OGRE library [OgreMain/CMakeLists.txt:11-12]()
- `/RenderSystems`: Rendering API implementations
- `/Components`: Additional functionality components
- `/PlugIns`: Various plugins for scene management, file formats, etc. [PlugIns/CMakeLists.txt:12-59]()
- `/Samples`: Demonstration applications [Samples/CMakeLists.txt:1-8]()
- `/Tools`: Utility applications

## CMake Configuration Options

OGRE provides extensive configuration options through CMake, letting you customize exactly which components and features to include in your build. For details on CMake configuration, see [CMake Build Configuration](#7.1).

### Key Build Options

| Option | Description | File |
|--------|-------------|------|
| `OGRE_STATIC` | Build as static libraries | [CMake/ConfigureBuild.cmake:28-32]() |
| `OGRE_BUILD_COMPONENT_BITES` | Build OgreBites component | [Components/Bites/CMakeLists.txt:155-157]() |
| `OGRE_BUILD_COMPONENT_PYTHON` | Build Python bindings | [CMakeLists.txt:322]() |
| `OGRE_BUILD_SAMPLES` | Build sample applications | [Samples/CMakeLists.txt:8-10]() |
| `OGRE_BUILD_TESTS` | Build unit and visual tests | [CMakeLists.txt:456-461]() |
| `OGRE_CONFIG_THREADS` | Enable multithreading support | [CMake/ConfigureBuild.cmake:36-61]() |

### Render System Options

| Option | Description | Status |
|--------|-------------|--------|
| `OGRE_BUILD_RENDERSYSTEM_D3D9` | Direct3D 9 support | [CMake/InstallResources.cmake:86-88]() |
| `OGRE_BUILD_RENDERSYSTEM_D3D11` | Direct3D 11 support | [CMake/InstallResources.cmake:89-94]() |
| `OGRE_BUILD_RENDERSYSTEM_GL` | OpenGL support | [CMake/InstallResources.cmake:95-97]() |
| `OGRE_BUILD_RENDERSYSTEM_GL3PLUS` | OpenGL 3+ support | [CMake/InstallResources.cmake:98-100]() |
| `OGRE_BUILD_RENDERSYSTEM_GLES2` | OpenGL ES 2.0 support | [CMake/InstallResources.cmake:101-103]() |
| `OGRE_BUILD_RENDERSYSTEM_VULKAN` | Vulkan support | [ci-build.cmake:11]() |
| `OGRE_BUILD_RENDERSYSTEM_METAL` | Metal support (Apple) | [ci-build.cmake:20]() |
| `OGRE_BUILD_RENDERSYSTEM_TINY` | Software rendering | [ci-build.cmake:15]() |

Sources: [CMake/InstallResources.cmake:85-112](), [ci-build.cmake:8-15]()

## Dependencies Management

OGRE can either build its required dependencies automatically or use system-installed dependencies.

```mermaid
flowchart TD
    Start["Configure Build"]
    CheckOption["Check OGRE_BUILD_DEPENDENCIES"]
    BuildDeps["Download & Build Dependencies"]
    SystemDeps["Use System Dependencies"]
    ConfigureBuild["Configure OGRE Build"]
    
    Start --> CheckOption
    CheckOption -->|"Enabled (default)"| BuildDeps
    CheckOption -->|"Disabled"| SystemDeps
    BuildDeps --> ConfigureBuild
    SystemDeps --> ConfigureBuild
    
    subgraph "External Dependencies"
        PugiXML["pugixml"]
        FreeType["freetype"]
        SDL2["SDL2"]
        ZLIB["zlib"]
        Assimp["Assimp"]
    end
    
    BuildDeps --> PugiXML
    BuildDeps --> FreeType
    BuildDeps --> SDL2
    BuildDeps --> ZLIB
    BuildDeps --> Assimp
```

Sources: [CMake/Dependencies.cmake:17-18](), [CMake/Dependencies.cmake:87-205]()

### Automatic Dependency Building

By default, OGRE will download and build needed dependencies. This is controlled by the `OGRE_BUILD_DEPENDENCIES` option [CMake/Dependencies.cmake:17](). The system can automatically fetch and compile:
- **pugixml**: [CMake/Dependencies.cmake:88-99]()
- **freetype**: [CMake/Dependencies.cmake:103-127]()
- **SDL2**: [CMake/Dependencies.cmake:130-145]()
- **zlib**: [CMake/Dependencies.cmake:148-160]()
- **Assimp**: [CMake/Dependencies.cmake:162-178]()

## Platform-Specific Build Configurations

OGRE adapts its build process based on the target platform:

- **Windows**: Supports Visual Studio and MinGW. Configures debug postfixes (`_d`) and handles large object files (`/bigobj`) [CMakeLists.txt:115-118](), [CMakeLists.txt:155-160]().
- **Android**: Utilizes the Android NDK, requiring specific toolchains and ABI configurations (e.g., `arm64-v8a`) [ci-build.cmake:65-72](). It uses `AndroidMacros` to handle JNI and native app glue [Samples/Browser/CMakeLists.txt:104-109]().
- **iOS/macOS**: Configures Apple-specific frameworks and architectures. iOS builds are typically static [CMakeLists.txt:46-64](), [CMake/ConfigureBuild.cmake:21-25]().
- **Emscripten**: Targets WebAssembly, forcing certain platform-specific source files like `OgreFileSystemLayerNoOp.cpp` [OgreMain/CMakeLists.txt:43-44]().

## Installation and Deployment

### Configuration File Generation

The build system generates runtime configuration files based on the enabled features:
- **plugins.cfg**: Generated from `plugins.cfg.in`, it specifies which `RenderSystem` and `Plugin` modules to load [CMake/InstallResources.cmake:169]().
- **resources.cfg**: Generated from `resources.cfg.in`, it defines the search paths for OGRE's resource manager [CMake/InstallResources.cmake:168]().
- **OgreBuildSettings.h**: A C++ header that communicates CMake configuration (like `OGRE_THREAD_SUPPORT`) to the source code [CMake/ConfigureBuild.cmake:134](), [CMake/Templates/OgreBuildSettings.h.in:1-108]().

### Target Management

The system uses specialized macros to manage different library types:
- `ogre_config_lib`: Configures core libraries like `OgreMain` [CMake/Utils/OgreConfigTargets.cmake:159]().
- `ogre_config_component`: Configures optional components [CMake/Utils/OgreConfigTargets.cmake:179]().
- `ogre_install_target`: Handles cross-platform installation logic for Release, Debug, and RelWithDebInfo configurations [CMake/Utils/OgreConfigTargets.cmake:70-116]().

## Continuous Integration

OGRE uses a robust CI pipeline via GitHub Actions to validate builds across Linux, Windows, macOS, Android, and iOS. For details, see [Continuous Integration](#7.2).

The CI pipeline performs:
- **Automated Testing**: Runs `Test_Ogre` unit tests and `TestContext` visual tests [.github/workflows/ci-build.yml:35-39]().
- **Validation**: Validates `OgreXMLConverter` output and `DotScene` schemas [.github/workflows/ci-build.yml:43-51]().
- **Deployment**: Packages Android SDKs and Windows binaries, uploading them to Cloudsmith [.github/workflows/ci-build.yml:70-82](), [.github/workflows/ci-build.yml:163-176]().

Sources: [.github/workflows/ci-build.yml:1-176](), [ci-build.cmake:1-110]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMake/ConfigureBuild.cmake
- CMake/Dependencies.cmake
- CMake/InstallDependencies.cmake
- CMake/InstallResources.cmake
- CMake/Packages/FindCg.cmake
- CMake/Packages/FindDirectX.cmake
- CMake/Packages/FindDirectX11.cmake
- CMake/Packages/FindFreeImage.cmake
- CMake/Templates/AndroidManifest.xml.in
- CMake/Templates/OGREConfig.cmake.in
- CMake/Templates/OgreBuildSettings.h.in
- CMake/Templates/OgreComponents.h.in
- CMake/Templates/app.gradle.in
- CMake/Templates/gradle-wrapper.properties
- CMake/Templates/gradle.properties
- CMake/Templates/imconfig.h
- CMake/Templates/plugins.cfg.in
- CMake/Templates/project.gradle
- CMake/Templates/samples.cfg.in
- CMake/Utils/AndroidMacros.cmake
- CMake/Utils/FindPkgMacros.cmake
- CMake/Utils/OgreConfigTargets.cmake
- CMake/Utils/OgreFindFrameworks.cmake
- CMakeLists.txt
- Components/Bites/CMakeLists.txt
- Components/Bites/src/OgreStaticPluginLoader.cpp
- Components/Bullet/CMakeLists.txt
- Components/Bullet/include/OgreBullet.h
- Components/Bullet/src/OgreBullet.cpp
- Components/Overlay/CMakeLists.txt
- Components/Overlay/include/ImGui.i
- Components/Paging/CMakeLists.txt
- Components/Property/CMakeLists.txt
- Components/RTShaderSystem/CMakeLists.txt
- Components/Terrain/CMakeLists.txt
- Components/Volume/CMakeLists.txt
- OgreMain/CMakeLists.txt
- OgreMain/include/OgreConfig.h
- PlugIns/BSPSceneManager/CMakeLists.txt
- PlugIns/CMakeLists.txt
- PlugIns/CgProgramManager/CMakeLists.txt
- PlugIns/OctreeSceneManager/CMakeLists.txt
- PlugIns/OctreeZone/CMakeLists.txt
- PlugIns/PCZSceneManager/CMakeLists.txt
- PlugIns/ParticleFX/CMakeLists.txt
- RenderSystems/Direct3D11/CMakeLists.txt
- RenderSystems/Direct3D9/CMakeLists.txt
- RenderSystems/GL/CMakeLists.txt
- RenderSystems/GL3Plus/CMakeLists.txt
- RenderSystems/GL3Plus/include/GL/gl3w.h
- RenderSystems/GL3Plus/include/GL/glcorearb.h
- RenderSystems/GL3Plus/src/gl3w.c
- RenderSystems/GLES2/CMakeLists.txt
- RenderSystems/GLSupport/CMakeLists.txt
- Samples/AndroidJNI/AndroidTextureOES.java
- Samples/AndroidJNI/BasicSample.java
- Samples/AndroidJNI/CMakeLists.txt
- Samples/Browser/CMakeLists.txt
- Samples/CMakeLists.txt

</details>



This page documents the CMake-based build system used by OGRE (Object-oriented Graphics Rendering Engine), explaining its configuration options, dependency management, and deployment settings.

## Build System Overview

OGRE uses CMake as its primary build system, allowing for cross-platform project generation and compilation. The build system orchestrates the compilation of the core library, render systems, plugins, and components while managing dependencies and providing extensive configuration options.

The minimum required CMake version for building OGRE is 3.13.0 [CMakeLists.txt:17](), with C++14 being the standard language version used [CMakeLists.txt:19-21]().

```mermaid
flowchart TD
    A["CMake Configuration
    (CMakeLists.txt)"]
    
    B["Platform Detection
    & Settings"]
    
    C["Dependency
    Resolution"]
    
    D["Build Option
    Configuration"]
    
    E["Build Settings
    Generation"]
    
    F["Target 
    Configuration"]
    
    G["Resource
    Configuration"]
    
    H["Package
    Generation"]
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    F --> H
    G --> H
```

Sources: [CMakeLists.txt:10-42](), [CMakeLists.txt:90-185]()

## Core Structure

The OGRE build system consists of several key components that work together to provide a flexible and powerful build environment. The system includes utility scripts for target configuration (`OgreConfigTargets.cmake`) and build-time header generation (`ConfigureBuild.cmake`).

```mermaid
flowchart TD
    subgraph "Main Files"
        A["Root CMakeLists.txt"] --> B["Dependencies.cmake"]
        A --> C["ConfigureBuild.cmake"]
        A --> D["OgreConfigTargets.cmake"]
        A --> E["InstallResources.cmake"]
        A --> F["InstallDependencies.cmake"]
    end

    subgraph "Output Files"
        G["OgreBuildSettings.h"] 
        H["OgreComponents.h"]
        I["OgreExports.h"]
        J["Configuration Files
        (plugins.cfg, resources.cfg)"]
    end

    C --> G
    C --> H
    A --> I
    E --> J
```

Sources: [CMakeLists.txt:77-88](), [CMake/ConfigureBuild.cmake:132-136](), [CMake/Utils/OgreConfigTargets.cmake:1-10]()

## Build Configuration Options

OGRE provides numerous configuration options to customize the build. These options are defined in the root `CMakeLists.txt` and are propagated to the source code via `OgreBuildSettings.h` [CMake/ConfigureBuild.cmake:134]().

### General Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `OGRE_STATIC` | FALSE | Build as static libraries [CMake/ConfigureBuild.cmake:28-32]() |
| `OGRE_CONFIG_DOUBLE` | FALSE | Use doubles instead of floats for precision [CMake/ConfigureBuild.cmake:73]() |
| `OGRE_CONFIG_THREADS` | 3 | Thread safety support level (0-3) [CMake/Templates/OgreBuildSettings.h.in:44-65]() |
| `OGRE_ASSERT_MODE` | 2 | Asserts behavior: 0 (standard), 1 (release exceptions), 2 (exceptions everywhere) [CMake/ConfigureBuild.cmake:63-69]() |
| `OGRE_BUILD_SAMPLES` | TRUE | Build OGRE demo applications [Samples/CMakeLists.txt:8]() |

Sources: [CMakeLists.txt:280-383](), [CMake/ConfigureBuild.cmake:16-115]()

### Render System and Plugin Options

Render systems and plugins are managed as modular targets. The build system uses macros like `ogre_config_plugin` and `ogre_config_lib` to standardize target properties across the engine [CMake/Utils/OgreConfigTargets.cmake:118-160]().

| Option | Description |
|--------|-------------|
| `OGRE_BUILD_RENDERSYSTEM_D3D11` | DirectX11 Backend [CMake/InstallResources.cmake:89]() |
| `OGRE_BUILD_RENDERSYSTEM_GL3PLUS` | OpenGL 3+ Backend [CMake/InstallResources.cmake:98]() |
| `OGRE_BUILD_PLUGIN_OCTREE` | Octree Scene Manager [CMake/InstallResources.cmake:116]() |
| `OGRE_BUILD_PLUGIN_STBI` | STB Image Codec [CMake/InstallResources.cmake:131]() |

Sources: [CMake/InstallResources.cmake:85-151](), [CMake/Utils/OgreConfigTargets.cmake:118-126]()

## Dependency Management (OGRE_BUILD_DEPENDENCIES)

The `Dependencies.cmake` file handles external libraries. When `OGRE_BUILD_DEPENDENCIES` is enabled [CMake/Dependencies.cmake:17](), OGRE automatically downloads and builds essential libraries like `pugixml`, `freetype`, and `SDL2` [CMake/Dependencies.cmake:87-145]().

```mermaid
flowchart TD
    A["Dependencies.cmake"]
    
    subgraph "External Logic"
        B["find_package() Hints"]
        C["ExternalProject_Add Style Builds"]
    end
    
    subgraph "Built Entities"
        D["pugixml-1.15"]
        E["freetype-2.14.1"]
        F["SDL2-2.32.10"]
        G["zlib-1.3.1"]
    end
    
    A --> B
    A --> C
    C --> D
    C --> E
    C --> F
    C --> G
```

Sources: [CMake/Dependencies.cmake:10-160](), [CMake/InstallDependencies.cmake:146-160]()

## Modular Target Management

OGRE uses a set of CMake functions in `OgreConfigTargets.cmake` to define and configure engine modules. This ensures consistent output directories and platform-specific flags.

*   **`ogre_config_common(TARGETNAME)`**: Sets default output directories for archives, libraries, and runtimes [CMake/Utils/OgreConfigTargets.cmake:129-134]().
*   **`ogre_config_lib(LIBNAME EXPORT)`**: Configures a core library target, handling the `Static` suffix if `OGRE_STATIC` is enabled [CMake/Utils/OgreConfigTargets.cmake:159-163]().
*   **`ogre_config_component(LIBNAME)`**: Specialized configuration for engine components like `OgreOverlay` or `OgreTerrain` [Components/Overlay/CMakeLists.txt:105]().
*   **`ogre_config_plugin(PLUGINNAME)`**: Configures a plugin target and handles installation to the `OGRE_PLUGINS_PATH` [CMake/Utils/OgreConfigTargets.cmake:118-126]().

Sources: [CMake/Utils/OgreConfigTargets.cmake:129-165](), [Components/Overlay/CMakeLists.txt:104-106]()

## Platform-Specific Source Selection

OGRE selects source files at configuration time based on the target platform. This is most prominent in `OgreMain`, where platform abstraction layers are swapped.

| Platform | Source Directory / Files |
|----------|--------------------------|
| **Win32** | `src/WIN32/*.cpp` [OgreMain/CMakeLists.txt:46]() |
| **Android** | `src/Android/*.cpp`, `OgreAPKZipArchive.cpp` [OgreMain/CMakeLists.txt:64-142]() |
| **iOS** | `src/iOS/*.cpp`, `src/iOS/*.mm` [OgreMain/CMakeLists.txt:50-51]() |
| **Emscripten** | `OgreFileSystemLayerNoOp.cpp` [OgreMain/CMakeLists.txt:44]() |
| **Unix/GLX** | `src/GLX/*.cpp`, `pthread` [OgreMain/CMakeLists.txt:69-72]() |

Sources: [OgreMain/CMakeLists.txt:43-73]()

## Runtime Config File Generation

OGRE generates `.cfg` files to facilitate runtime configuration without recompilation. These are created from templates in `CMake/Templates/`.

1.  **`plugins.cfg`**: Configured by `InstallResources.cmake` to comment out disabled plugins based on `OGRE_BUILD_PLUGIN_*` variables [CMake/InstallResources.cmake:85-151]().
2.  **`resources.cfg`**: Defines the `Media` search paths. It handles relative paths differently for build-tree execution vs. installed SDK execution [CMake/InstallResources.cmake:180-200]().
3.  **`OgreConfigPaths.h`**: A generated header that hardcodes installation paths for the engine to locate its data at runtime [CMake/InstallResources.cmake:71]().

Sources: [CMake/InstallResources.cmake:1-205](), [CMake/Templates/plugins.cfg.in:1-28]()

## Android and iOS Build Macros

Specialized macros handle the complexities of mobile deployments, such as asset packaging and project generation.

### Android Macros
Defined in `AndroidMacros.cmake`, these macros automate NDK integration:
*   **`add_ndk_cpufeatures_library()`**: Links the NDK's cpufeatures utility [CMake/Utils/AndroidMacros.cmake:10-16]().
*   **`copy_assets_to_android_proj()`**: Copies the engine's `Media` folder and generated `.cfg` files into the Android project's `assets` directory [CMake/Utils/AndroidMacros.cmake:26-44]().
*   **`create_android_proj()`**: Generates `AndroidManifest.xml` and Gradle build scripts from templates [CMake/Utils/AndroidMacros.cmake:46-94]().

### iOS Macros
iOS builds are characterized by forced static linking [CMake/ConfigureBuild.cmake:21-25]() and specific Xcode properties:
*   **`set_xcode_property`**: Sets attributes like `CODE_SIGN_IDENTITY` and `GCC_UNROLL_LOOPS` [CMake/Utils/OgreConfigTargets.cmake:11-14](), [CMake/Utils/OgreConfigTargets.cmake:135-141]().
*   **Asset Bundling**: The `SampleBrowser` target uses `ditto` commands to package resources into the `.app` bundle post-build [Samples/Browser/CMakeLists.txt:177-185]().

Sources: [CMake/Utils/AndroidMacros.cmake:1-94](), [Samples/Browser/CMakeLists.txt:174-185](), [CMake/Utils/OgreConfigTargets.cmake:11-21]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci-build.yml
- .github/workflows/pip-build.yml
- PlugIns/RsImageCodec/CMakeLists.txt
- PlugIns/RsImageCodec/src/Cargo.lock
- PlugIns/RsImageCodec/src/Cargo.toml
- SDK/Dockerfile
- Tests/CMakeLists.txt
- Tests/OgreMain/include/FileSystemArchiveTests.h
- Tests/OgreMain/include/RootWithoutRenderSystemFixture.h
- Tests/OgreMain/include/ZipArchiveTests.h
- Tests/OgreMain/src/FileSystemArchiveTests.cpp
- Tests/OgreMain/src/InstancingTests.cpp
- Tests/OgreMain/src/RootWithoutRenderSystemFixture.cpp
- Tests/OgreMain/src/StreamSerialiserTests.cpp
- Tests/OgreMain/src/ZipArchiveTests.cpp
- ci-build.cmake
- pyproject.toml
- setup.py

</details>



This page documents the Continuous Integration (CI) pipeline, automated testing, and deployment process used in the OGRE engine. It describes how code changes are automatically built, tested, and deployed across multiple platforms to ensure quality and reliability.

## Overview

OGRE employs a multi-platform CI system to validate changes and build release packages. The CI pipeline automatically builds and tests the codebase on multiple operating systems and configurations whenever new code is pushed to the repository.

```mermaid
flowchart TD
    PR["Pull Request / Push"]
    GHA["GitHub Actions"]
    
    subgraph "CI Platform"
        GHA
    end
    
    PR --> GHA
    
    subgraph "Build Matrix"
        LIN["Linux (Ubuntu 22.04)"]
        MAC["macOS (14)"]
        WIN["Windows (2022)"]
        AND["Android (NDK r25c)"]
        IOS["iOS (Simulator)"]
        CUS["Custom Build (Double Precision)"]
    end
    
    GHA --> LIN
    GHA --> MAC
    GHA --> WIN
    GHA --> AND
    GHA --> IOS
    GHA --> CUS
    
    subgraph "Testing"
        UNIT["Unit Tests (Test_Ogre)"]
        VIS["Visual Tests (TestContext)"]
        DOC["Documentation (Doxygen)"]
        XMLV["XML Converter Validation"]
        PYTH["Python Module Loading"]
    end
    
    LIN --> UNIT
    LIN --> VIS
    LIN --> DOC
    LIN --> XMLV
    LIN --> PYTH
    MAC --> UNIT
    WIN --> UNIT
    
    subgraph "Deployment"
        SDK["SDK Packages (Cloudsmith)"]
        PIP["PIP Packages (PyPI)"]
    end
    
    WIN --> SDK
    AND --> SDK
    GHA --> PIP
```

Sources: [.github/workflows/ci-build.yml:1-177](), [.github/workflows/pip-build.yml:1-71]()

## CI Configuration Files

OGRE uses multiple configuration files to manage its CI pipeline:

| File | Purpose |
|------|---------|
| `.github/workflows/ci-build.yml` | Main GitHub Actions workflow for all primary platforms and SDK packaging. |
| `ci-build.cmake` | Central CMake script that defines the build configuration for CI environments. |
| `.github/workflows/pip-build.yml` | Specialized workflow for building and uploading Python wheels. |
| `setup.py` | Python script using `skbuild` to manage the Python binding build process. |
| `SDK/Dockerfile` | Docker environment for building manylinux-compatible Python wheels. |

### GitHub Actions Workflow

The CI build is triggered on pushes to the `master` branch, version tags (e.g., `v13.5.0`), and pull requests. It leverages a matrix of runners including `ubuntu-22.04`, `macos-14`, and `windows-2022`.

Sources: [.github/workflows/ci-build.yml:1-8]()

## Build Matrix and Platform Configuration

The build configuration is standardized via `ci-build.cmake`, which detects environment variables to apply platform-specific logic.

### Configuration Logic (ci-build.cmake)

The script sets up `RENDERSYSTEMS` and `OTHER` CMake flags based on the environment:
- **Linux**: Enables Vulkan, GL, GL3+, GLES2, and Tiny render systems. It also builds `Plugin_GLSLANG` and `Plugin_RSIMAGE` [ci-build.cmake:8-15]().
- **Android**: Configures the NDK toolchain (r25c), sets `ANDROID_ABI` to `arm64-v8a`, and enables Vulkan/GLES2 [ci-build.cmake:65-83]().
- **Windows**: Sets up Visual Studio 17 2022 with toolset `v142`, enabling D3D9, Vulkan, and all GL variants [ci-build.cmake:42-63]().
- **Apple (macOS/iOS)**: Uses the Xcode generator. iOS builds target the `SIMULATOR` with Metal and GLES2 [ci-build.cmake:17-40]().

### Platform Jobs

| Job | Environment | Key Dependencies |
|-----|-------------|------------------|
| `linux` | Ubuntu 22.04 | `libxrandr-dev`, `mesa-vulkan-drivers`, `glslang-dev`, `python3-dev`, `doxygen` |
| `windows` | Windows 2022 | `Vulkan SDK`, `Rust`, `Qt 6.8.3`, `DirectX SDK (June 2010)`, `Cg 3.1` |
| `android` | Ubuntu 22.04 | `Android NDK r25c`, `swig` |
| `macos` | macOS 14 | `sdl2`, `pugixml` |
| `custombuild` | Ubuntu 22.04 | `libwayland-dev` (Tests `OGRE_CONFIG_DOUBLE=ON`) |

Sources: [.github/workflows/ci-build.yml:9-177](), [ci-build.cmake:1-110]()

## Testing Strategy

OGRE employs a layered testing approach, combining unit tests, visual regression tests, and tool validation.

### Unit Tests (Test_Ogre)
The `Test_Ogre` executable is the primary test runner, built using GoogleTest [Tests/CMakeLists.txt:81-88](). It covers:
- **Core Systems**: Mesh loading, resource management, and threading.
- **Components**: `OgrePaging`, `OgreMeshLodGenerator`, `OgreTerrain`, and `OgreRTShaderSystem` [Tests/CMakeLists.txt:43-66]().
- **Archive Systems**: Validation of `ZipArchive` and `FileSystemArchive` [Tests/OgreMain/src/ZipArchiveTests.cpp:47-55](), [Tests/OgreMain/src/FileSystemArchiveTests.cpp:44-55]().

### Visual Testing (TestContext)
Visual tests validate the rendering output by comparing frames against baseline images. On Linux, CI runs `TestContext` for both "OpenGL 3+ Rendering Subsystem" and "OpenGL ES 2.x Rendering Subsystem" [.github/workflows/ci-build.yml:38-39]().

### Tool and Script Validation
- **XMLConverter**: Validates the conversion of `.mesh` and `.skeleton` files to XML and back, including DTD validation using `validate.py` [.github/workflows/ci-build.yml:44-47]().
- **DotScene**: Validates `.scene` files against the DTD [.github/workflows/ci-build.yml:51]().
- **Doxygen**: The CI fails if `doxygen_warnings.log` is not empty [.github/workflows/ci-build.yml:32-34]().

Sources: [.github/workflows/ci-build.yml:30-53](), [Tests/CMakeLists.txt:11-88]()

## Python Wheel Builds

OGRE uses `scikit-build` to package Python bindings. The build is orchestrated by `setup.py` and the `pip-build.yml` workflow.

```mermaid
flowchart TD
    subgraph "Build Environment"
        DOCKER["SDK/Dockerfile (manylinux_2_28)"]
        WIN_ENV["Windows Runner (MSVC 14.2)"]
    end

    subgraph "Build Logic (setup.py)"
        SKB["skbuild.setup()"]
        C_ARGS["cmake_args:
        -DOGRE_BUILD_DEPENDENCIES=ON
        -DOGRE_BUILD_RENDERSYSTEM_GL3PLUS=ON
        -DOGRE_BITES_STATIC_PLUGINS=ON"]
    end

    DOCKER --> SKB
    WIN_ENV --> SKB
    SKB --> C_ARGS
    C_ARGS --> WHEEL["Python .whl Package"]
    WHEEL --> PYPI["Twine Upload to PyPI"]
```

### Linux Docker Builds
For Linux, OGRE uses a custom Docker image based on `manylinux_2_28_x86_64` which includes the Vulkan SDK and GL dependencies [SDK/Dockerfile:1-5](). This ensures compatibility across different Linux distributions.

### Build Configuration
The `setup.py` script defines a `cmake_process_manifest_hook` to filter out development headers and static libraries from the final wheel, keeping only runtime binaries and media [setup.py:14-17]().

Sources: [.github/workflows/pip-build.yml:1-71](), [setup.py:1-123](), [SDK/Dockerfile:1-7]()

## Deployment and SDK Packaging

Automated deployment occurs for both SDKs and Python packages.

### Cloudsmith Deployment
Windows and Android SDKs are packaged as ZIP files and pushed to Cloudsmith using the `cloudsmith-cli`.
- **Android SDK**: Contains the JNI samples and pre-built binaries for `arm64-v8a` [.github/workflows/ci-build.yml:70-80]().
- **Windows SDK**: Contains the full SDK tree built with MSVC 14.2 [.github/workflows/ci-build.yml:163-175]().

### SDK Structure Construction
For macOS/iOS, the build system uses custom commands to construct `.app` bundles and `.framework` structures, linking dependencies like `Ogre.framework`, `OgreBites.framework`, and various plugins into the `Frameworks` directory [Tests/CMakeLists.txt:93-156]().

Sources: [.github/workflows/ci-build.yml:70-82](), [.github/workflows/ci-build.yml:163-177](), [Tests/CMakeLists.txt:93-156]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Components/RTShaderSystem/include/OgreShaderGenerator.h
- Components/RTShaderSystem/include/OgreShaderPrerequisites.h
- Components/RTShaderSystem/include/OgreShaderProgramManager.h
- Components/RTShaderSystem/include/OgreShaderRenderState.h
- Components/RTShaderSystem/include/OgreShaderScriptTranslator.h
- Components/RTShaderSystem/src/OgreShaderGenerator.cpp
- Components/RTShaderSystem/src/OgreShaderProgramManager.cpp
- Components/RTShaderSystem/src/OgreShaderProgramProcessor.h
- Components/RTShaderSystem/src/OgreShaderRenderState.cpp
- Components/RTShaderSystem/src/OgreShaderScriptTranslator.cpp
- Components/Terrain/include/OgreTerrain.h
- Components/Terrain/include/OgreTerrainGroup.h
- Components/Terrain/include/OgreTerrainLayerBlendMap.h
- Components/Terrain/include/OgreTerrainLodManager.h
- Components/Terrain/include/OgreTerrainMaterialGenerator.h
- Components/Terrain/include/OgreTerrainMaterialGeneratorA.h
- Components/Terrain/include/OgreTerrainQuadTreeNode.h
- Components/Terrain/src/OgreTerrain.cpp
- Components/Terrain/src/OgreTerrainGroup.cpp
- Components/Terrain/src/OgreTerrainLayerBlendMap.cpp
- Components/Terrain/src/OgreTerrainLodManager.cpp
- Components/Terrain/src/OgreTerrainMaterialGenerator.cpp
- Components/Terrain/src/OgreTerrainMaterialGeneratorA.cpp
- Components/Terrain/src/OgreTerrainQuadTreeNode.cpp
- Docs/src/hardware-buffers.md
- Docs/src/high-level-programs.md
- Docs/src/manual.md
- Docs/src/material-scripts.md
- Docs/src/scripts.md
- Docs/src/tutorials/background-resource.md
- Media/Main/Shadow.material
- OgreMain/include/OgreAny.h
- OgreMain/include/OgreAxisAlignedBox.h
- OgreMain/include/OgreCommon.h
- OgreMain/include/OgreDefaultHardwareBufferManager.h
- OgreMain/include/OgreDeprecated.h
- OgreMain/include/OgreHardwareBuffer.h
- OgreMain/include/OgreHardwareBufferManager.h
- OgreMain/include/OgreInstanceBatch.h
- OgreMain/include/OgreInstanceBatchHW.h
- OgreMain/include/OgreInstanceBatchHW_VTF.h
- OgreMain/include/OgreInstanceBatchShader.h
- OgreMain/include/OgreInstanceBatchVTF.h
- OgreMain/include/OgreInstanceManager.h
- OgreMain/include/OgreInstancedEntity.h
- OgreMain/include/OgreMaterialSerializer.h
- OgreMain/include/OgreMemoryAllocatorConfig.h
- OgreMain/include/OgreMesh.h
- OgreMain/include/OgreMeshSerializer.h
- OgreMain/include/OgreRenderSystem.h
- OgreMain/include/OgreResource.h
- OgreMain/include/OgreResourceBackgroundQueue.h
- OgreMain/include/OgreRoot.h
- OgreMain/include/OgreSceneManager.h
- OgreMain/include/OgreScriptCompiler.h
- OgreMain/include/OgreScriptTranslator.h
- OgreMain/include/OgreSerializer.h
- OgreMain/include/OgreSharedPtr.h
- OgreMain/include/OgreSubMesh.h
- OgreMain/include/OgreTextureUnitState.h
- OgreMain/include/OgreWorkQueue.h
- OgreMain/src/OgreBuiltinScriptTranslators.h
- OgreMain/src/OgreDefaultHardwareBufferManager.cpp
- OgreMain/src/OgreHardwareBufferManager.cpp
- OgreMain/src/OgreInstanceBatch.cpp
- OgreMain/src/OgreInstanceBatchHW.cpp
- OgreMain/src/OgreInstanceBatchHW_VTF.cpp
- OgreMain/src/OgreInstanceBatchShader.cpp
- OgreMain/src/OgreInstanceBatchVTF.cpp
- OgreMain/src/OgreInstanceManager.cpp
- OgreMain/src/OgreInstancedEntity.cpp
- OgreMain/src/OgreMaterialSerializer.cpp
- OgreMain/src/OgreMesh.cpp
- OgreMain/src/OgreMeshSerializer.cpp
- OgreMain/src/OgreMeshSerializerImpl.cpp
- OgreMain/src/OgreMeshSerializerImpl.h
- OgreMain/src/OgreRenderSystem.cpp
- OgreMain/src/OgreResource.cpp
- OgreMain/src/OgreResourceBackgroundQueue.cpp
- OgreMain/src/OgreRoot.cpp
- OgreMain/src/OgreSceneManager.cpp
- OgreMain/src/OgreSceneManagerEnumerator.cpp
- OgreMain/src/OgreScriptCompiler.cpp
- OgreMain/src/OgreScriptTranslator.cpp
- OgreMain/src/OgreSerializer.cpp
- OgreMain/src/OgreShadowTextureManager.cpp
- OgreMain/src/OgreShadowTextureManager.h
- OgreMain/src/OgreShadowVolumeExtrudeProgram.cpp
- OgreMain/src/OgreShadowVolumeExtrudeProgram.h
- OgreMain/src/OgreStencilShadowRenderer.cpp
- OgreMain/src/OgreSubMesh.cpp
- OgreMain/src/OgreTextureShadowRenderer.cpp
- OgreMain/src/OgreTextureUnitState.cpp
- OgreMain/src/OgreWorkQueue.cpp
- PlugIns/OctreeSceneManager/include/OgreOctreeSceneManager.h
- PlugIns/OctreeSceneManager/src/OgreOctreeSceneManager.cpp
- PlugIns/PCZSceneManager/include/OgrePCZSceneManager.h
- PlugIns/PCZSceneManager/src/OgrePCZSceneManager.cpp
- RenderSystems/Direct3D11/include/OgreD3D11RenderSystem.h
- RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp
- RenderSystems/Direct3D9/include/OgreD3D9RenderSystem.h
- RenderSystems/Direct3D9/src/OgreD3D9RenderSystem.cpp
- RenderSystems/GL/include/OgreGLHardwareBuffer.h
- RenderSystems/GL/include/OgreGLRenderSystem.h
- RenderSystems/GL/src/OgreGLHardwareBuffer.cpp
- RenderSystems/GL/src/OgreGLRenderSystem.cpp
- RenderSystems/GL3Plus/include/OgreGL3PlusHardwareBuffer.h
- RenderSystems/GL3Plus/include/OgreGL3PlusRenderSystem.h
- RenderSystems/GL3Plus/src/OgreGL3PlusHardwareBuffer.cpp
- RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp
- RenderSystems/GLES2/include/OgreGLES2HardwareBuffer.h
- RenderSystems/GLES2/include/OgreGLES2RenderSystem.h
- RenderSystems/GLES2/src/OgreGLES2HardwareBuffer.cpp
- RenderSystems/GLES2/src/OgreGLES2RenderSystem.cpp
- RenderSystems/GLSupport/include/OgreGLRenderSystemCommon.h
- RenderSystems/GLSupport/src/OgreGLRenderSystemCommon.cpp
- Tools/MeshUpgrader/src/main.cpp
- Tools/XMLConverter/docs/ogremeshxml.dtd
- Tools/XMLConverter/include/OgreXMLMeshSerializer.h
- Tools/XMLConverter/include/OgreXMLPrerequisites.h
- Tools/XMLConverter/include/OgreXMLSkeletonSerializer.h
- Tools/XMLConverter/src/OgreXMLMeshSerializer.cpp
- Tools/XMLConverter/src/main.cpp

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the OGRE engine. It serves as a technical reference for onboarding engineers to navigate the relationship between high-level graphics concepts and their specific implementations in the OGRE source code.

## Core Engine Terms

### Root
The primary entry point of the OGRE engine. It manages the lifecycle of all core systems, including the `RenderSystem`, `SceneManager`, and `ResourceGroupManager`. It also drives the main rendering loop via `renderOneFrame`.
*   **Key Class:** `Ogre::Root` [OgreMain/include/OgreRoot.h:91-91]()
*   **Implementation:** [OgreMain/src/OgreRoot.cpp:98-170]()

### SceneManager
Responsible for managing the contents of the scene, including the scene graph (Nodes), cameras, and lights. It organizes how objects are culled and sent to the `RenderQueue`.
*   **Key Class:** `Ogre::SceneManager` [OgreMain/include/OgreSceneManager.h:174-174]()
*   **Functions:** `createCamera` [OgreMain/src/OgreSceneManager.cpp:168-186](), `getRenderQueue` [OgreMain/src/OgreSceneManager.cpp:117-124]()

### RenderQueue
A tiered structure that stores `Renderable` objects, sorted by priority (e.g., Background, Skies, Main, Overlays). The `SceneManager` populates this during the scene traversal.
*   **Key Class:** `Ogre::RenderQueue` [OgreMain/include/OgreSceneManager.h:43-43]()
*   **Groups:** `RENDER_QUEUE_BACKGROUND`, `RENDER_QUEUE_OVERLAY` [OgreMain/src/OgreSceneManager.cpp:130-133]()

### RenderSystem
An abstraction layer for the underlying graphics API (Direct3D, OpenGL, Vulkan, etc.). It handles the actual hardware state changes and draw calls.
*   **Key Class:** `Ogre::RenderSystem` [OgreMain/include/OgreRenderSystem.h:174-174]()
*   **Implementations:** `D3D11RenderSystem` [RenderSystems/Direct3D11/src/OgreD3D11RenderSystem.cpp:127-127](), `GL3PlusRenderSystem` [RenderSystems/GL3Plus/src/OgreGL3PlusRenderSystem.cpp:136-136]()

### WorkQueue
A system for offloading tasks to background threads. It is heavily used by the `ResourceBackgroundQueue` for asynchronous loading of textures and meshes.
*   **Key Class:** `Ogre::WorkQueue` [OgreMain/include/OgreWorkQueue.h:50-50]()
*   **Default Implementation:** `Ogre::DefaultWorkQueue` [OgreMain/src/OgreWorkQueue.cpp:52-52]()

---

## Data Flow: Scene to Hardware

The following diagram illustrates how a high-level `SceneManager` concept translates into specific code entities and flows down to the hardware-abstracted `RenderSystem`.

**Scene Traversal and Rendering Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scene Content"]
        B["Visibility Determination"]
        C["API Draw Call"]
    end

    subgraph "Code Entity Space"
        A1["Ogre::SceneManager"]
        A2["Ogre::MovableObject"]
        B1["Ogre::Camera::getViewMatrix()"]
        B2["Ogre::RenderQueue"]
        C1["Ogre::RenderSystem::_render()"]
        C2["Ogre::Renderable::getRenderOperation()"]
    end

    A --- A1
    A1 -->|"findVisibleObjects()"| B2
    A2 -->|"_updateRenderQueue()"| B2
    B --- B1
    B2 -->|"render()"| C1
    C --- C1
    C2 -->|"VertexData/IndexData"| C1
```
*Sources: [OgreMain/src/OgreSceneManager.cpp:56-100](), [OgreMain/include/OgreRenderSystem.h:174-200](), [OgreMain/include/OgreSceneManager.h:107-133]()*

---

## Material and Shader Terms

### Material
A resource that defines how an object reflects light and its visual surface properties. It contains one or more `Techniques`.
*   **Key Class:** `Ogre::Material` [OgreMain/src/OgreScriptTranslator.cpp:48-50]()
*   **Serialization:** `Ogre::MaterialSerializer` [OgreMain/src/OgreMaterialSerializer.cpp:63-63]()

### RTSS (Runtime Shader System)
A component that automatically generates shaders (GLSL, HLSL) based on fixed-function material properties. It is essential for modern APIs like OpenGL 3+ or D3D11 that lack a fixed-function pipeline.
*   **Key Class:** `Ogre::RTShader::ShaderGenerator` [Components/RTShaderSystem/include/OgreShaderGenerator.h:129-129]()
*   **Initialization:** `ShaderGenerator::initialize()` [Components/RTShaderSystem/src/OgreShaderGenerator.cpp:173-187]()

### GpuProgram
Represents a compiled shader (Vertex, Fragment, Geometry, etc.).
*   **Key Class:** `Ogre::GpuProgram` [OgreMain/src/OgreSceneManager.cpp:28-28]()
*   **Management:** `Ogre::GpuProgramManager` [OgreMain/src/OgreRoot.cpp:60-60]()

---

## Scripting and Translation

OGRE uses a custom script language for materials, compositors, and particle systems. The translation from text to code objects follows a specific pipeline.

**Script Translation Pipeline**
```mermaid
graph LR
    subgraph "Script Processing"
        Parser["Ogre::ScriptCompiler"]
        AST["Ogre::AbstractNode"]
        Translator["Ogre::ScriptTranslator"]
        Entity["Ogre::Material / Ogre::Pass"]
    end

    Parser -->|"compiles to"| AST
    AST -->|"handled by"| Translator
    Translator -->|"populates"| Entity
```
*Sources: [OgreMain/src/OgreScriptCompiler.cpp:45-70](), [OgreMain/src/OgreScriptTranslator.cpp:100-154]()*

---

## Terrain and Geometry Terms

### Terrain
A specialized component for rendering large-scale heightmap-based landscapes. It uses a QuadTree for Level of Detail (LOD) management.
*   **Key Class:** `Ogre::Terrain` [Components/Terrain/include/OgreTerrain.h:136-136]()
*   **LOD Management:** `Ogre::TerrainQuadTreeNode` [Components/Terrain/src/OgreTerrainQuadTreeNode.cpp:45-45]()

### Mesh and SubMesh
A `Mesh` represents a 3D model, which is composed of one or more `SubMesh` units. Each `SubMesh` corresponds to a single `Material` and a single draw call.
*   **Key Class:** `Ogre::Mesh` [OgreMain/include/OgreMesh.h:67-67]()
*   **Data Structure:** `Ogre::VertexData` and `Ogre::IndexData` [OgreMain/src/OgreMesh.cpp:50-100]()

### Instancing
A technique to render multiple copies of the same mesh with a single draw call, significantly reducing CPU overhead.
*   **Key Class:** `Ogre::InstanceBatch` [OgreMain/src/OgreInstanceBatch.cpp:48-48]()
*   **Batch Types:** `InstanceBatchVTF` (Vertex Texture Fetch) [OgreMain/src/OgreInstanceBatchVTF.cpp:45-45]()

---

## Glossary Table

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **AABB** | `Ogre::AxisAlignedBox` | A non-rotated box used for fast visibility and collision testing. [OgreMain/include/OgreSceneManager.h:110-110]() |
| **AutoParam** | `Ogre::AutoParamDataSource` | Automatically binds engine states (like world matrices) to shader parameters. [OgreMain/src/OgreSceneManager.cpp:97-97]() |
| **Compositor** | `Ogre::CompositorChain` | Manages post-processing effects applied to a Viewport. [OgreMain/src/OgreSceneManager.cpp:41-41]() |
| **FBO** | `Ogre::GLFrameBufferObject` | OpenGL-specific implementation of a render target for off-screen rendering. [RenderSystems/GL3Plus/src/OgreGL3PlusFrameBufferObject.cpp:31-31]() |
| **LOD** | `Ogre::LodStrategy` | Logic for determining which level of detail of a mesh to render based on distance or pixel coverage. [OgreMain/src/OgreRoot.cpp:50-50]() |
| **PixelFormat** | `Ogre::PixelFormat` | Defines the layout of color data in a texture (e.g., `PF_BYTE_RGBA`). [OgreMain/include/OgreSceneManager.h:69-69]() |
| **ShadowTechnique** | `Ogre::ShadowTechnique` | Enumeration of supported shadow methods (Stencil, Texture, Integrated). [OgreMain/src/OgreSceneManager.cpp:76-76]() |

*Sources: [OgreMain/src/OgreSceneManager.cpp:56-100](), [OgreMain/src/OgreRoot.cpp:140-170](), [Components/Terrain/src/OgreTerrain.cpp:60-115]()*