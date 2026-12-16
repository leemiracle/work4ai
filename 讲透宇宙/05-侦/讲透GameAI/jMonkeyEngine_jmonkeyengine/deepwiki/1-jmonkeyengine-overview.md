<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 1 jMonkeyEngine Overview · fetched 2026-11-12 -->

# jMonkeyEngine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CONTRIBUTING.md
- README.md
- config/jacoco/jacoco-custom.css
- config/jacoco/prettify-custom.css
- gradle/jacoco.gradle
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
- jme3-core/src/test/groovy/com/jme3/app/state/AppStateManagerTest.groovy
- jme3-core/src/test/java/com/jme3/asset/DefaultFontJ3oTest.java
- jme3-core/src/test/java/com/jme3/scene/threadwarden/SceneGraphThreadWardenTest.java
- jme3-examples/src/main/java/jme3test/app/TestEnqueueRunnable.java
- jme3-examples/src/main/java/jme3test/input/TestChaseCameraAppState.java
- jme3-terrain/src/main/java/com/jme3/terrain/Terrain.java

</details>



jMonkeyEngine is a 3D game engine written in Java designed for developers who want to create 3D games with modern technology while maintaining cross-platform compatibility. This page introduces the engine's architecture, core components, and capabilities for developers new to the jMonkeyEngine ecosystem.

## What is jMonkeyEngine?

jMonkeyEngine (jME) is an open-source, cross-platform 3D game engine that's built for adventurous Java developers. It provides a complete framework for creating interactive 3D applications with support for:

- Modern 3D rendering via OpenGL
- Cross-platform deployment (Windows, macOS, Linux, Android, iOS)
- Physics, animation, and special effects
- Scene management
- Asset loading
- Input handling
- Networking

The engine is licensed under the BSD 3-clause license, making it suitable for both commercial and non-commercial projects.

Sources: [README.md:1-47]()

## Architecture Overview

jMonkeyEngine follows a modular architecture with a core engine that can be extended with additional modules for specific functionality. This architecture enables developers to include only the components they need.

```mermaid
flowchart TD
    A["Application"]
    A --> B["jMonkeyEngine Core"]
    
    subgraph "Core Systems"
        B --> C["Math Library"]
        B --> D["Scene Graph"]
        B --> E["Material System"]
        B --> F["Animation System"]
        B --> F1["Application Framework"]
    end
    
    subgraph "Rendering"
        B --> G["Renderer"]
        G --> G1["OpenGL Rendering"]
        G --> G2["RenderState"]
    end
    
    subgraph "Platform Support"
        B --> H["LWJGL/Desktop"]
        B --> I["Android"]
        B --> J["iOS"]
    end
    
    subgraph "Optional Systems"
        B --> K["Physics (jBullet)"]
        B --> L["Networking"]
        B --> M["Effects"]
        B --> N["Terrain"]
        B --> O["GUI (NiftyGUI)"]
        B --> P["Audio"]
    end
    
    B --> Q["Asset Management"]
```

Sources: [settings.gradle:1-46](), [build.gradle:35-46](), [jme3-core/build.gradle:1-48]()

## Module Structure

jMonkeyEngine is organized into several modules, each serving a specific purpose within the engine architecture. For details on the project structure and how these modules relate, see [Project Structure](#1.1).

| Module | Purpose |
|--------|---------|
| jme3-core | Core functionality including math, rendering, scene graph |
| jme3-effects | Special effects like particle systems, post-processing |
| jme3-networking | Multiplayer and network functionality |
| jme3-plugins | Asset loading and management |
| jme3-terrain | Terrain generation and rendering |
| jme3-desktop | Desktop platform abstraction |
| jme3-lwjgl | LWJGL 2 implementation for OpenGL and input |
| jme3-lwjgl3 | LWJGL 3 implementation for OpenGL and input |
| jme3-android | Android platform support |
| jme3-ios | iOS platform support |
| jme3-jbullet | Physics integration via jBullet |
| jme3-niftygui | GUI system integration |
| jme3-vr | Virtual reality support |

Sources: [settings.gradle:6-44](), [common.gradle:1-221]()

## Core Systems

### Math Library

jMonkeyEngine includes a comprehensive math library optimized for 3D graphics programming, providing classes for vectors, matrices, quaternions, transforms, and other mathematical operations essential for game development.

### Scene Graph

The scene graph is a hierarchical tree structure that represents the spatial organization of a 3D scene. It consists of:

```mermaid
classDiagram
    class Spatial {
        +setLocalTranslation()
        +setLocalRotation()
        +setLocalScale()
        +updateModelBound()
        +updateGeometricState()
    }
    
    class Node {
        +attachChild(Spatial)
        +detachChild(Spatial)
        +getChildren()
    }
    
    class Geometry {
        -Mesh mesh
        -Material material
        +setMesh()
        +setMaterial()
    }
    
    Spatial <|-- Node
    Spatial <|-- Geometry
    
    class Mesh {
        +setBuffer()
        +updateBound()
        +setMode()
    }
    
    Geometry --> Mesh
```

The Scene Graph system organizes your 3D world and manages spatial relationships between objects. It also includes the `SceneGraphThreadWarden` [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-29]() which ensures that scene graph mutations (like attaching or detaching nodes) occur only on the main thread when assertions are enabled [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:31-36](). This helps prevent concurrency issues.

Sources: [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-29](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:31-36](), [jme3-core/src/test/java/com/jme3/scene/threadwarden/SceneGraphThreadWardenTest.java:60-75]()

### Material System

Materials define how surfaces in your 3D scene appear when rendered. The material system supports:

- Multiple rendering techniques (Phong, PBR, etc.)
- Custom shaders
- Texture mapping
- Blending modes
- Transparency effects

```mermaid
flowchart TD
    A["Material"] --> B["RenderState"]
    A --> C["Shader Parameters"]
    A --> D["Technique Definitions"]
    
    B --> B1["FaceCullMode"]
    B --> B2["BlendMode"]
    B --> B3["DepthTest/Write"]
    
    C --> C1["Textures"]
    C --> C2["Colors"]
    C --> C3["Vectors/Matrices"]
    
    D --> D1["Lighting"]
    D --> D2["Shadows"]
```

Sources: [jme3-core/src/main/java/com/jme3/material/RenderState.java:46-433]()

### Application Framework

The `Application` interface [jme3-core/src/main/java/com/jme3/app/Application.java:54-54]() defines the core lifecycle and capabilities of a jMonkeyEngine application. The `SimpleApplication` class [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:88-88]() extends this, providing a streamlined setup with default `AppState` instances for common tasks like displaying FPS, camera control, and audio listener management [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:64-75]().

Applications typically extend `SimpleApplication` and implement the `simpleInitApp()` method for initialization [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:86-86](). The `AppStateManager` [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:46-46]() manages `AppState` objects, which encapsulate game logic and resources, allowing for modular application design. `BaseAppState` [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72-72]() provides a convenient base for managing state lifecycle, including `initialize()`, `cleanup()`, `onEnable()`, and `onDisable()` methods [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:92-115]().

Performance profiling is supported through `AppProfiler` [jme3-core/src/main/java/com/jme3/app/Application.java:197-197()], with implementations like `DetailedProfiler` [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45-45()] and `DetailedProfilerState` [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53-53()] providing in-depth performance metrics. The `StatsAppState` [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52-52()] displays real-time FPS and rendering statistics via `StatsView` [jme3-core/src/main/java/com/jme3/app/StatsView.java:62-62()].

Sources: [jme3-core/src/main/java/com/jme3/app/Application.java:54-54](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:88-88](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:64-75](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:86-86](), [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:46-46](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72-72](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:92-115](), [jme3-core/src/main/java/com/jme3/app/Application.java:197-197()] , [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45-45()] , [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53-53()] , [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52-52()] , [jme3-core/src/main/java/com/jme3/app/StatsView.java:62-62()]

### Rendering System

The rendering system is responsible for drawing 3D scenes onto the screen. It's built on a flexible architecture that supports multiple platforms and rendering backends:

```mermaid
flowchart TD
    A["Renderer"] --> B["GLRenderer"]
    B --> C["GL Interface"]
    C --> D["LWJGL Implementation"]
    C --> E["Android Implementation"]
    
    B --> F["RenderState"]
    B --> G["Shader Management"]
    B --> H["Texture Management"]
    B --> I["Framebuffer Operations"]
```

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:86-330](), [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:46-101]()

## Platform Support

jMonkeyEngine supports multiple platforms through its abstraction layers:

### LWJGL Backend (Desktop)

For desktop platforms (Windows, macOS, Linux), jMonkeyEngine uses the Lightweight Java Game Library (LWJGL) to access OpenGL, audio, and input functionality. It supports both LWJGL 2 and LWJGL 3:

```mermaid
flowchart TD
    A["Application"] --> B["JmeContext"]
    B --> C["LwjglContext"]
    C --> D["LwjglWindow/LwjglCanvas"]
    
    D --> E["GLRenderer"]
    D --> F["Input Systems"]
    
    F --> F1["LwjglKeyInput/GlfwKeyInput"]
    F --> F2["LwjglMouseInput/GlfwMouseInput"]
    F --> F3["JInputJoyInput/GlfwJoystickInput"]
```

jMonkeyEngine supports multiple OpenGL versions through configuration:

| Renderer Constant | OpenGL Version |
|-------------------|----------------|
| LWJGL_OPENGL2 | OpenGL 2.0 |
| LWJGL_OPENGL30 | OpenGL 3.0 |
| LWJGL_OPENGL32 | OpenGL 3.2 |
| LWJGL_OPENGL33 | OpenGL 3.3 |
| LWJGL_OPENGL40 | OpenGL 4.0 |
| LWJGL_OPENGL45 | OpenGL 4.5 |

Sources: [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:74-134](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:79-168](), [jme3-core/src/main/java/com/jme3/system/AppSettings.java:71-209]()

### Mobile Platform Support

jMonkeyEngine provides support for mobile platforms:

- **Android:** Through the jme3-android module, supporting OpenGL ES
- **iOS:** Through the jme3-ios module

These platforms use specialized implementations of the rendering and input systems adapted to the platform-specific APIs.

## Application Configuration

The `AppSettings` class provides a centralized way to configure your jMonkeyEngine application:

```mermaid
classDiagram
    class AppSettings {
        +setTitle(String)
        +setResolution(int, int)
        +setFrequency(int)
        +setFullscreen(boolean)
        +setVSync(boolean)
        +setSamples(int)
        +setRenderer(String)
        +setAudioRenderer(String)
    }
```

Key settings include:
- Display settings (resolution, fullscreen, etc.)
- Graphics settings (renderer, antialiasing, etc.)
- Audio settings
- Input settings

Sources: [jme3-core/src/main/java/com/jme3/system/AppSettings.java:57-266]()

## Input System

jMonkeyEngine provides a comprehensive input system that handles keyboard, mouse, touchscreen, and controller inputs:

```mermaid
flowchart TD
    A["InputManager"] --> B["RawInputListener"]
    A --> C["ActionListener"]
    A --> D["AnalogListener"]
    
    A --> E["Input Mapping"]
    E --> F["Key Triggers"]
    E --> G["Mouse Triggers"]
    E --> H["Joystick Triggers"]
    E --> I["Touch Triggers"]
```

The input system allows for:
- Direct input event handling
- Mapping physical inputs to logical actions
- Support for keyboard, mouse, joystick, and touch inputs

Sources: [jme3-core/src/main/java/com/jme3/input/InputManager.java:50-52](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/GlfwMouseInput.java:55-110](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/GlfwKeyInput.java:48-81](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/GlfwJoystickInput.java:1-14]()

## Build System

jMonkeyEngine uses Gradle as its build system. The project is organized into multiple subprojects, each representing a module of the engine. For a comprehensive guide, see [Build System and CI/CD](#1.2).

```mermaid
flowchart TD
    A["Root build.gradle"] --> B["common.gradle"]
    A --> C["Module build.gradle files"]
    
    B --> D["Common build configuration"]
    D --> D1["Java 8 compatibility"]
    D --> D2["Maven publication"]
    D --> D3["Javadoc generation"]
    
    C --> E["Module-specific configuration"]
    E --> E1["Dependencies"]
    E --> E2["Special build tasks"]
```

The build system:
- Manages dependencies between modules
- Handles native library loading
- Creates distributable artifacts
- Supports continuous integration
- Manages version information

Sources: [build.gradle:1-78](), [common.gradle:1-62](), [version.gradle:1-27](), [gradle.properties:1-16]()

## Conclusion

jMonkeyEngine provides a comprehensive set of tools and libraries for Java developers to create 3D games and applications. Its modular architecture, cross-platform support, and extensive feature set make it suitable for a wide range of projects, from indie games to professional applications.

For more detailed information about specific subsystems, refer to the corresponding wiki pages linked throughout this document.

---

