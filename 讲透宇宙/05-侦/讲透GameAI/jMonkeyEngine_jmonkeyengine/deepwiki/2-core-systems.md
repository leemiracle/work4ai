<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 2 Core Systems · fetched 2026-11-12 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/app/AppTask.java
- jme3-core/src/main/java/com/jme3/app/Application.java
- jme3-core/src/main/java/com/jme3/app/BasicProfiler.java
- jme3-core/src/main/java/com/jme3/app/BasicProfilerState.java
- jme3-core/src/main/java/com/jme3/app/ChaseCameraAppState.java
- jme3-core/src/main/java/com/jme3/app/DebugKeysAppState.java
- jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java
- jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java
- jme3-core/src/main/java/com/jme3/app/LostFocusBehavior.java
- jme3-core/src/main/java/com/jme3/app/SimpleApplication.java
- jme3-core/src/main/java/com/jme3/app/StatsAppState.java
- jme3-core/src/main/java/com/jme3/app/StatsView.java
- jme3-core/src/main/java/com/jme3/app/state/AbstractAppState.java
- jme3-core/src/main/java/com/jme3/app/state/AppState.java
- jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java
- jme3-core/src/main/java/com/jme3/app/state/RootNodeAppState.java
- jme3-core/src/main/java/com/jme3/input/virtual/VirtualJoystickTheme.java
- jme3-core/src/main/java/com/jme3/post/PreDepthProcessor.java
- jme3-core/src/main/java/com/jme3/scene/threadwarden/IllegalThreadSceneGraphMutation.java
- jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java
- jme3-core/src/main/java/com/jme3/util/SortUtil.java
- jme3-core/src/main/resources/Interface/Fonts/Console.j3o
- jme3-core/src/main/resources/Interface/Fonts/Default.j3o
- jme3-core/src/test/java/com/jme3/asset/DefaultFontJ3oTest.java
- jme3-core/src/test/java/com/jme3/scene/threadwarden/SceneGraphThreadWardenTest.java
- jme3-examples/src/main/java/jme3test/app/TestEnqueueRunnable.java
- jme3-examples/src/main/java/jme3test/input/TestChaseCameraAppState.java
- jme3-terrain/src/main/java/com/jme3/terrain/Terrain.java

</details>



This document provides an overview of jMonkeyEngine's core systems that form the foundation of the engine. These fundamental systems enable all higher-level functionality including rendering, animation, and physics. The core systems consist of:

- **Math Library** - Vector, matrix, quaternion, and transform utilities for spatial calculations
- **Scene Graph** - Hierarchical organization of 3D objects through Spatial/Node/Geometry classes
- **Material System** - Definition of object appearance through materials and shaders
- **Animation System** - Skeletal and morph target animation support
- **Application Framework** - The base classes and state management for jMonkeyEngine applications.

Each of these systems is documented in detail in dedicated subsections. This overview introduces their key concepts and shows how they integrate.

## Math Library Overview

The math library provides fundamental data types and operations for 3D mathematics. All spatial calculations in jMonkeyEngine rely on these classes.

### Core Math Types

Title: Core Math Type Hierarchy
```mermaid
classDiagram
    class Vector3f {
        +float x, y, z
        +add()
        +mult()
        +cross()
        +normalize()
    }
    class Quaternion {
        +float x, y, z, w
        +mult()
        +slerp()
        +fromAngles()
        +toRotationMatrix()
    }
    class Matrix4f {
        +float m00...m33
        +mult()
        +invert()
        +setTranslation()
    }
    class Transform {
        +Vector3f translation
        +Quaternion rotation
        +Vector3f scale
        +combineWithParent()
    }

    Transform --> Vector3f
    Transform --> Quaternion
    Quaternion --> Matrix4f : converts to
```

The math library includes:

- **Vector3f** - 3D vector for positions, directions, and offsets [jme3-core/src/main/java/com/jme3/math/Vector3f.java:48-103]()
- **Quaternion** - Efficient rotation representation avoiding gimbal lock [jme3-core/src/main/java/com/jme3/math/Quaternion.java:51-92]()
- **Matrix3f/Matrix4f** - Matrix operations for transformations [jme3-core/src/main/java/com/jme3/math/Matrix4f.java:55-97]()
- **Transform** - Combined translation, rotation, and scale [jme3-core/src/main/java/com/jme3/math/Transform.java:48-66]()
- **FastMath** - Optimized mathematical functions and constants [jme3-core/src/main/java/com/jme3/math/FastMath.java:43-98]()

For detailed documentation of mathematical operations, see [Math Library](#2.1).

Sources: [jme3-core/src/main/java/com/jme3/math/Vector3f.java:48-103](), [jme3-core/src/main/java/com/jme3/math/Quaternion.java:51-92](), [jme3-core/src/main/java/com/jme3/math/Transform.java:48-66](), [jme3-core/src/main/java/com/jme3/math/FastMath.java:43-98]()

## Scene Graph Overview

The scene graph provides a hierarchical organization for 3D content. Objects are arranged in a parent-child tree structure where transformations propagate down the hierarchy.

Title: Scene Graph Class Hierarchy
```mermaid
classDiagram
    class Spatial {
        +String name
        +Transform localTransform
        +Transform worldTransform
        +BoundingVolume worldBound
        +Node parent
        +updateGeometricState()
        +updateLogicalState(float tpf)
    }
    class Node {
        +SafeArrayList~Spatial~ children
        +attachChild(Spatial)
        +detachChild(Spatial)
        +getChild(String name)
    }
    class Geometry {
        +Mesh mesh
        +Material material
        +setMesh(Mesh)
        +setMaterial(Material)
    }
    class BatchNode {
        +batch()
        +doBatch()
    }
    class InstancedNode {
        +instance(Geometry)
    }

    Spatial <|-- Node
    Spatial <|-- Geometry
    Node <|-- BatchNode
    Node <|-- InstancedNode
```

### Key Components

- **Spatial** - Base class for all scene graph elements, manages transforms and bounds [jme3-core/src/main/java/com/jme3/scene/Spatial.java:62-73]()
- **Node** - Container that can have child Spatials [jme3-core/src/main/java/com/jme3/scene/Node.java:51-66]()
- **Geometry** - Leaf node containing a Mesh and Material [jme3-core/src/main/java/com/jme3/scene/Geometry.java:64-75]()
- **BatchNode** - Optimization for merging multiple geometries into single draw calls [jme3-core/src/main/java/com/jme3/scene/BatchNode.java:69-75]()
- **InstancedNode** - GPU instancing for rendering many identical objects efficiently [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedNode.java:50-60]()

### Update Cycle

Title: Scene Graph Update Flow
```mermaid
flowchart TD
    App["SimpleApplication.update()"] --> LogicalState["Node.updateLogicalState(tpf)"]
    LogicalState --> Controls["Execute Controls"]
    Controls --> GeomState["Node.updateGeometricState()"]
    GeomState --> Transforms["Update World Transforms"]
    Transforms --> Lights["Update Light Lists"]
    Lights --> Bounds["Update Bounding Volumes"]
    Bounds --> Render["Render Scene"]
```

The scene graph undergoes two update phases each frame:

1.  **Logical State Update** - Updates controls and application logic [jme3-core/src/main/java/com/jme3/scene/Node.java:228-243]()
2.  **Geometric State Update** - Propagates transforms, updates bounds and lighting [jme3-core/src/main/java/com/jme3/scene/Node.java:245-280]()

The `SceneGraphThreadWarden` [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-22]() is a critical component that ensures all mutations to the scene graph occur on the main thread. This prevents concurrency issues and maintains data integrity. It can be enabled or disabled via the `THREAD_WARDEN_ENABLED` flag [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:29]().

For complete scene graph documentation, see [Scene Graph](#2.2).

Sources: [jme3-core/src/main/java/com/jme3/scene/Spatial.java:62-73](), [jme3-core/src/main/java/com/jme3/scene/Node.java:51-280](), [jme3-core/src/main/java/com/jme3/scene/Geometry.java:64-75](), [jme3-core/src/main/java/com/jme3/scene/BatchNode.java:69-75](), [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedNode.java:50-60](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-22]()

## Material System Overview

The material system defines how objects appear when rendered. Materials combine shaders, textures, and parameters to determine surface properties.

Title: Material System Architecture
```mermaid
classDiagram
    class Material {
        +MaterialDef def
        +Map~String,MatParam~ paramValues
        +RenderState renderState
        +setTexture()
        +setColor()
        +setFloat()
        +selectTechnique()
    }
    class MaterialDef {
        +String name
        +List~MatParam~ materialParams
        +List~TechniqueDef~ techniques
    }
    class TechniqueDef {
        +String name
        +String vertName
        +String fragName
        +LightMode lightMode
        +List~ShaderNode~ shaderNodes
    }
    class MatParam {
        +String name
        +VarType type
        +Object value
    }

    Material --> MaterialDef
    MaterialDef --> "many" TechniqueDef
    Material --> "many" MatParam
```

### Material Components

-   **Material** - Instance with specific parameter values assigned to a Geometry [jme3-core/src/main/java/com/jme3/material/Material.java:68-110]()
-   **MaterialDef** - Template defining available parameters and rendering techniques [jme3-core/src/main/java/com/jme3/material/MaterialDef.java:50-80]()
-   **TechniqueDef** - Defines a specific rendering approach (e.g., default, glow, shadow) [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:45-75]()
-   **MatParam** - Individual material parameter (texture, color, float value, etc.) [jme3-core/src/main/java/com/jme3/material/MatParam.java:40-60]()

Materials are defined in `.j3md` files and instantiated with specific parameter values. The system supports multiple rendering techniques for different scenarios (standard rendering, shadow passes, etc.).

For complete material system documentation, see [Material System](#2.3).

Sources: [jme3-core/src/main/java/com/jme3/material/Material.java:68-110](), [jme3-core/src/main/java/com/jme3/material/MaterialDef.java:50-80]()

## Animation System Overview

The animation system provides skeletal and morph target animation capabilities for characters and objects.

Title: Animation System Architecture
```mermaid
classDiagram
    class AnimComposer {
        +Map~String,AnimClip~ animClips
        +Action currentAction
        +setCurrentAction(String)
        +action(String)
        +makeLayer()
    }
    class AnimClip {
        +TransformTrack[] tracks
        +float length
        +setTracks()
    }
    class Armature {
        +Joint[] joints
        +Joint[] rootJoints
        +update()
        +applyBindPose()
    }
    class Joint {
        +String name
        +Transform localTransform
        +Transform modelTransform
        +Joint parent
        +Joint[] children
    }
    class SkinningControl {
        +Armature armature
        +Mesh[] targets
        +controlUpdate(float)
    }

    AnimComposer --> "many" AnimClip
    AnimClip --> "many" TransformTrack
    SkinningControl --> Armature
    Armature --> "many" Joint
```

### Animation Components

-   **AnimComposer** - Controls and blends animations on a Spatial [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:50-100]()
-   **AnimClip** - Contains animation data as a collection of tracks [jme3-core/src/main/java/com/jme3/anim/AnimClip.java:40-70]()
-   **Armature** - Skeleton structure with joints for skeletal animation [jme3-core/src/main/java/com/jme3/anim/Armature.java:45-80]()
-   **SkinningControl** - Applies skeletal transformations to mesh vertices [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:55-90]()
-   **MorphTrack** - Animates morph targets for facial animation and blend shapes [jme3-core/src/main/java/com/jme3/anim/MorphTrack.java:35-65]()

### Animation Pipeline

Title: Animation Update Flow
```mermaid
flowchart TD
    Update["AnimComposer.controlUpdate(tpf)"] --> Action["Evaluate Current Action"]
    Action --> Tracks["Update Tracks"]
    Tracks --> Joints["Apply to Joints"]
    Joints --> Skinning["SkinningControl"]
    Skinning --> Vertices["Update Mesh Vertices"]

    Tracks --> Morph["Apply to MorphTargets"]
    Morph --> MorphVerts["Update Mesh Vertices"]
```

The animation system updates skeletal poses and morph targets each frame, then applies these transformations to mesh geometry through the skinning process.

For complete animation documentation, see [Animation System](#2.4).

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:50-100](), [jme3-core/src/main/java/com/jme3/anim/Armature.java:45-80](), [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:55-90]()

## Application Framework Overview

The application framework provides the foundational structure for jMonkeyEngine applications, managing the application lifecycle, states, and core services.

Title: Application Framework Core Classes
```mermaid
classDiagram
    class Application {
        <<interface>>
        +AssetManager getAssetManager()
        +InputManager getInputManager()
        +AppStateManager getStateManager()
        +RenderManager getRenderManager()
        +Renderer getRenderer()
        +Camera getCamera()
        +void start()
        +void stop()
        +void setSettings(AppSettings)
        +void setAppProfiler(AppProfiler)
    }
    class LegacyApplication {
        +AppStateManager stateManager
        +AppSettings settings
        +Timer timer
        +JmeContext context
        +AssetManager assetManager
        +InputManager inputManager
        +RenderManager renderManager
        +Renderer renderer
        +Camera cam
        +ViewPort guiViewPort
        +ViewPort viewPort
        +AppProfiler profiler
    }
    class SimpleApplication {
        +Node rootNode
        +Node guiNode
        +FlyByCamera flyCam
        +BitmapText fpsText
        +BitmapFont guiFont
        +void simpleInitApp()
        +void simpleUpdate(float tpf)
        +void simpleRender(RenderManager rm)
    }
    class AppState {
        <<interface>>
        +void initialize(AppStateManager, Application)
        +void update(float tpf)
        +void render(RenderManager rm)
        +void cleanup()
        +boolean isEnabled()
        +void setEnabled(boolean)
    }
    class BaseAppState {
        +Application app
        +boolean initialized
        +boolean enabled
        +String id
        +void initialize(Application)
        +void cleanup(Application)
        +void onEnable()
        +void onDisable()
    }
    class AppStateManager {
        +void attach(AppState)
        +void detach(AppState)
        +AppState getState(Class)
        +void update(float tpf)
        +void render(RenderManager rm)
    }
    class StatsAppState {
        +StatsView statsView
        +BitmapText fpsText
        +void toggleStats()
    }
    class DetailedProfilerState {
        +DetailedProfiler prof
    }
    class BasicProfilerState {
        +BasicProfiler profiler
    }
    class ChaseCameraAppState {
        +Spatial spatial
        +Node target
        +CameraNode camNode
    }

    Application <|-- LegacyApplication
    LegacyApplication <|-- SimpleApplication
    AppState <|-- BaseAppState
    BaseAppState <|-- StatsAppState
    BaseAppState <|-- DetailedProfilerState
    BaseAppState <|-- BasicProfilerState
    BaseAppState <|-- ChaseCameraAppState
    Application "1" *-- "1" AppStateManager
    Application "1" *-- "1" AppProfiler
    AppStateManager "1" *-- "many" AppState
    SimpleApplication "1" *-- "1" Node : rootNode
    SimpleApplication "1" *-- "1" Node : guiNode
    StatsAppState "1" *-- "1" StatsView
    Application "1" *-- "1" AppSettings
```

The `Application` interface [jme3-core/src/main/java/com/jme3/app/Application.java:54]() defines the core contract for a jMonkeyEngine application, providing access to essential managers like `AssetManager`, `InputManager`, and `AppStateManager`. The `LegacyApplication` class provides a concrete implementation of this interface, handling the main loop and context management.

`SimpleApplication` [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:88]() extends `LegacyApplication` and offers a convenient starting point for most projects. It initializes a basic scene graph with `rootNode` [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:97]() and `guiNode` [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:98](), and attaches several default `AppState` instances such as `StatsAppState` [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:131](), `FlyCamAppState`, and `AudioListenerState` [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:133](). Developers typically override `simpleInitApp()` to set up their game logic.

### AppStates and AppStateManager

`AppStates` [jme3-core/src/main/java/com/jme3/app/state/AppState.java:40]() are modular components that encapsulate game logic and resources. They are managed by the `AppStateManager` [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:40](), which handles their initialization, updates, rendering, and cleanup. `BaseAppState` [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72]() provides a convenient base class for implementing custom states, offering methods like `onEnable()` and `onDisable()` for managing resources based on the state's active status.

### Profiling

jMonkeyEngine includes profiling tools to help developers optimize their applications:
-   **`StatsAppState`** [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52]() displays real-time FPS and rendering statistics using a `StatsView` [jme3-core/src/main/java/com/jme3/app/StatsView.java:62]() attached to the GUI node.
-   **`BasicProfilerState`** [jme3-core/src/main/java/com/jme3/app/BasicProfilerState.java:54]() provides a basic visualization of per-frame update and render timings using `BasicProfiler` [jme3-core/src/main/java/com/jme3/app/BasicProfiler.java:66]().
-   **`DetailedProfilerState`** [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53]() offers more granular profiling information, breaking down frame times into various engine steps using `DetailedProfiler` [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45]().

For detailed information on structuring applications and managing states, see [Application Framework](#2.5).

Sources: [jme3-core/src/main/java/com/jme3/app/Application.java:54](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:88](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:97](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:98](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:131](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:133](), [jme3-core/src/main/java/com/jme3/app/state/AppState.java:40](), [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:40](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72](), [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52](), [jme3-core/src/main/java/com/jme3/app/StatsView.java:62](), [jme3-core/src/main/java/com/jme3/app/BasicProfilerState.java:54](), [jme3-core/src/main/java/com/jme3/app/BasicProfiler.java:66](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45]()

## Conclusion

The core systems of jMonkeyEngine work together to provide a powerful and flexible 3D rendering framework. Understanding these systems is essential for efficiently developing games and applications with jMonkeyEngine.

-   The scene graph provides a hierarchical organization of 3D content
-   Meshes define geometric data with flexible vertex attributes
-   The rendering system orchestrates the visualization process
-   Optimization systems improve performance through batching and instancing
-   Shadow systems provide realistic lighting effects
-   Materials control the visual appearance of objects

These systems can be further extended and customized to meet specific project requirements.

---

