<!-- source: DeepWiki mcp.deepwiki.com · repo OGRECave/ogre · page 1 Overview · fetched 2026-11-12 -->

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

