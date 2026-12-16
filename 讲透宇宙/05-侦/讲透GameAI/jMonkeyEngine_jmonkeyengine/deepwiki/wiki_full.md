# Page: jMonkeyEngine Overview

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/jacoco/jacoco-custom.css
- config/jacoco/prettify-custom.css
- gradle/jacoco.gradle
- jme3-android/src/main/java/com/jme3/texture/plugins/AndroidBufferImageLoader.java
- jme3-android/src/main/resources/com/jme3/asset/Android.cfg
- jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg
- jme3-core/src/main/resources/com/jme3/asset/General.cfg
- jme3-core/src/test/groovy/com/jme3/app/state/AppStateManagerTest.groovy
- jme3-examples/src/main/java/jme3test/app/state/TestAppStates.java
- jme3-examples/src/main/java/jme3test/niftygui/StartScreenController.java
- jme3-examples/src/main/java/jme3test/niftygui/TestIssue99.java
- jme3-examples/src/main/java/jme3test/niftygui/TestNiftyExamples.java
- jme3-examples/src/main/java/jme3test/niftygui/TestNiftyGui.java
- jme3-examples/src/main/java/jme3test/niftygui/TestNiftyToMesh.java
- jme3-examples/src/main/java/jme3test/post/TestFBOPassthrough.java
- jme3-examples/src/main/java/jme3test/post/TestPostFiltersCompositing.java
- jme3-examples/src/main/java/jme3test/post/TestRenderToCubemap.java
- jme3-examples/src/main/java/jme3test/post/TestRenderToTexture.java
- jme3-examples/src/main/resources/Interface/Nifty/test-issue-99.xml
- jme3-jogg/build.gradle
- jme3-lwjgl/build.gradle
- jme3-niftygui/build.gradle
- jme3-plugins/build.gradle
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TextureWebpExtensionLoader.java
- jme3-plugins/src/main/java/com/jme3/texture/plugins/WebpImageLoader.java
- jme3-testdata/build.gradle
- jme3-testdata/src/main/resources/Interface/Nifty/HelloJme.xml

</details>



This document provides an overview of the jMonkeyEngine repository structure, its modules organization, and the build system that powers the engine. Understanding the project structure is essential for contributors and developers who wish to work with or modify the engine code.

For information about building the engine from source, see [Audio System](#6).

## Repository Overview

The jMonkeyEngine repository is organized into multiple modules, each responsible for a specific part of the engine's functionality. The codebase uses Gradle as its build system to manage dependencies, compilation, and distribution.

### Module Organization Diagram

```mermaid
graph TB
    core["jme3-core"]
    
    subgraph "Platform Support"
        desktop["jme3-desktop"]
        lwjgl["jme3-lwjgl"]
        lwjgl3["jme3-lwjgl3"]
        android["jme3-android"]
        ios["jme3-ios"]
        androidNative["jme3-android-native"]
    end
    
    subgraph "Core Systems"
        effects["jme3-effects"]
        networking["jme3-networking"]
        terrain["jme3-terrain"]
    end
    
    subgraph "Plugins & Extensions"
        plugins["jme3-plugins"]
        pluginsJson["jme3-plugins-json"]
        pluginsJsonGson["jme3-plugins-json-gson"]
        jbullet["jme3-jbullet"]
        niftygui["jme3-niftygui"]
        jogg["jme3-jogg"]
        vr["jme3-vr"]
        awtDialogs["jme3-awt-dialogs"]
    end
    
    subgraph "Testing & Examples"
        testdata["jme3-testdata"]
        examples["jme3-examples"]
        androidExamples["jme3-android-examples"]
        screenshotTests["jme3-screenshot-tests"]
    end
    
    desktop --> core
    lwjgl --> core
    lwjgl --> desktop
    lwjgl3 --> core
    lwjgl3 --> desktop
    android --> core
    ios --> core
    androidNative --> android
    
    effects --> core
    networking --> core
    terrain --> core
    
    plugins --> core
    pluginsJson --> core
    pluginsJsonGson --> core
    jbullet --> core
    jbullet --> terrain
    niftygui --> core
    jogg --> core
    vr --> core
    vr --> lwjgl3
    vr --> desktop
    vr --> effects
    awtDialogs --> core
    
    examples --> core
    examples --> desktop
    examples --> effects
    examples --> jbullet
    examples --> jogg
    examples --> lwjgl
    examples --> networking
    examples --> niftygui
    examples --> plugins
    examples --> terrain
    androidExamples --> android
    androidExamples --> androidNative
    androidExamples --> core
    screenshotTests --> core
```

Sources: [settings.gradle:5-45](), [README.md:47-55]()

## Module Categories

jMonkeyEngine's modules can be categorized into the following groups:

### 1. Core Foundation

- **jme3-core**: The foundation of the engine containing the scene graph, math, renderer, asset pipeline, and other essential functionality

### 2. Platform Support

- **jme3-desktop**: Desktop platform support
- **jme3-lwjgl**: Support for LWJGL2 (Lightweight Java Game Library v2) [jme3-lwjgl/build.gradle:5]()
- **jme3-lwjgl3**: Support for LWJGL3
- **jme3-android**: Android platform support
- **jme3-ios**: iOS platform support
- **jme3-android-native**: Native code for Android platform

### 3. Core Systems

- **jme3-effects**: Visual effects system
- **jme3-networking**: Networking functionality
- **jme3-terrain**: Terrain generation and management

### 4. Plugins & Extensions

- **jme3-plugins**: Asset importing and exporting. This module includes loaders for Ogre3D XML formats, glTF, FBX, and various image formats like JPG, BMP, GIF, PNG, TGA, PSD, HDR, and WEBP via `StbImageLoader` and `WebpImageLoader`. [jme3-plugins/build.gradle:1-10](), [jme3-core/src/main/resources/com/jme3/asset/General.cfg:16-24]()
- **jme3-plugins-json**: JSON support
- **jme3-plugins-json-gson**: GSON-based JSON implementation
- **jme3-jbullet**: JBullet physics integration
- **jme3-niftygui**: NiftyGUI integration for user interfaces. It depends on `jme3-core` and the Nifty GUI libraries. [jme3-niftygui/build.gradle:1-5]()
- **jme3-jogg**: Ogg Vorbis audio support. This module depends on `jme3-core` and the `j-ogg-vorbis` library. [jme3-jogg/build.gradle:1-4]()
- **jme3-vr**: Virtual Reality support
- **jme3-awt-dialogs**: AWT-based dialog support

### 5. Testing & Examples

- **jme3-testdata**: Test assets and data. This module does not have any specific dependencies beyond the core build system. [jme3-testdata/build.gradle:1-3]()
- **jme3-examples**: Example applications
- **jme3-android-examples**: Android-specific examples
- **jme3-screenshot-tests**: Screenshot-based tests

Sources: [settings.gradle:5-45](), [jme3-examples/build.gradle:16-33](), [jme3-android-examples/build.gradle:42-57](), [jme3-lwjgl/build.gradle:5](), [jme3-plugins/build.gradle:1-10](), [jme3-core/src/main/resources/com/jme3/asset/General.cfg:16-24](), [jme3-niftygui/build.gradle:1-5](), [jme3-jogg/build.gradle:1-4](), [jme3-testdata/build.gradle:1-3]()

## Build System Overview

jMonkeyEngine uses Gradle as its build system. The build configuration is organized across several key files:

```mermaid
graph TB
    properties["gradle.properties<br/>jmeVersion=3.9.0<br/>buildNativeProjects<br/>buildJavaDoc"]
    buildGradle["build.gradle<br/>allprojects{}<br/>subprojects{}<br/>tasks: dist, libDist,<br/>createZipDistribution"]
    commonGradle["common.gradle<br/>apply: java-library,<br/>maven-publish, signing<br/>sourceCompatibility=1.8"]
    settingsGradle["settings.gradle<br/>rootProject.name<br/>include 'jme3-*'"]
    
    buildGradle --> commonGradle
    buildGradle --> properties
    
    subgraph "Module Build Files"
        coreGradle["jme3-core/build.gradle<br/>dependencies{}"]
        lwjgl3Gradle["jme3-lwjgl3/build.gradle<br/>api libs.lwjgl3.*"]
        examplesGradle["jme3-examples/build.gradle<br/>task run<br/>task dist"]
    end
    
    commonGradle --> coreGradle
    commonGradle --> lwjgl3Gradle
    commonGradle --> examplesGradle
    
    settingsGradle --> buildGradle
```

Sources: [build.gradle:32-68](), [common.gradle:5-21](), [settings.gradle:1-45](), [gradle.properties:1-20](), [jme3-lwjgl3/build.gradle:1-64](), [jme3-examples/build.gradle:1-33]()

### Key Build Files

1.  **build.gradle**: Main build file defining tasks like `dist`, `libDist`, `createZipDistribution`, `mergedJavadoc`, and configuring `subprojects` and `allprojects`
2.  **common.gradle**: Applied to all subprojects via `apply from: rootProject.file('common.gradle')`, configures plugins (`java-library`, `maven-publish`, `signing`, `checkstyle`), sets Java version to 1.8, and defines artifact publication
3.  **settings.gradle**: Sets `rootProject.name = 'jmonkeyengine'` and includes all `jme3-*` modules via `include` statements
4.  **gradle.properties**: Contains `jmeVersion`, `buildNativeProjects`, `buildJavaDoc`, `PREBUILD_NATIVES_URL`, and POM metadata
5.  **gradle/libs.versions.toml** (referenced): Manages dependency versions through Gradle version catalogs

Each module has its own `build.gradle` file that defines module-specific dependencies using `api`, `implementation`, and `runtimeOnly` configurations.

Sources: [build.gradle:32-42](), [common.gradle:1-21](), [settings.gradle:1-5](), [gradle.properties:1-45]()

### Gradle Wrapper

The project uses the Gradle Wrapper (`gradlew` and `gradlew.bat`), allowing contributors to build the project without installing Gradle separately.

Sources: [gradlew:1-249](), [gradlew.bat:1-92](), [gradle/wrapper/gradle-wrapper.properties:1-8]()

## Build Configuration Details

### Java Compatibility

The engine is built with Java 8 compatibility:

```
java {
    sourceCompatibility = JavaVersion.VERSION_1_8
    targetCompatibility = JavaVersion.VERSION_1_8
}
```

Source: [common.gradle:18-21]()

### Version Management

Version information is defined in `gradle.properties` and processed in `version.gradle`. The current version is 3.9.0 as defined in the properties file. The version information is stored in a properties file and accessed at runtime via the `JmeVersion` class:

```
task updateVersionPropertiesFile {
    def versionFile = file('src/main/resources/com/jme3/system/version.properties')
    def versionFileText = "# THIS IS AN AUTO-GENERATED FILE..\n" +
                          "# DO NOT MODIFY!\n" +
                          "build.date=${jmeBuildDate}\n" +
                          "git.revision=${jmeRevision}\n" +
                          "git.branch=${jmeBranchName}\n" +
                          "git.hash=${jmeGitHash}\n" +
                          "git.hash.short=${jmeShortGitHash}\n" +
                          "git.tag=${jmeGitTag}\n" +
                          "name.full=jMonkeyEngine ${jmeFullVersion}\n" +
                          "version.full=${jmeFullVersion}\n" +
                          "version.number=${jmeVersion}\n" +
                          "version.tag=${jmeVersionTag}"
    
    outputs.upToDateWhen { 
        versionFile.exists() && versionFile.text == versionFileText
    }
    doLast {
        versionFile.text = versionFileText
    }
}
```

Sources: [gradle.properties:1-3]()

### Module Dependencies

Dependencies between modules are defined in each module's `build.gradle` file. For example:

| Module          | Dependencies                                |
|-----------------|---------------------------------------------|
| jme3-effects    | jme3-core                                   |
| jme3-lwjgl      | jme3-core, jme3-desktop                     |
| jme3-lwjgl3     | jme3-core, jme3-desktop, LWJGL3 libraries   |
| jme3-jbullet    | jme3-core, jme3-terrain                     |
| jme3-vr         | jme3-core, jme3-lwjgl3, jme3-desktop, jme3-effects |
| jme3-niftygui   | jme3-core, Nifty GUI libraries              |
| jme3-jogg       | jme3-core, j-ogg-vorbis                     |
| jme3-plugins    | jme3-core, drako, jme3-plugins-json, jme3-plugins-json-gson, stb.image, imagewebp |

Sources: [jme3-effects/build.gradle:1-4](), [jme3-lwjgl/build.gradle:1-13](), [jme3-lwjgl3/build.gradle:1-64](), [jme3-jbullet/build.gradle:16-24](), [jme3-vr/build.gradle:1-31](), [jme3-niftygui/build.gradle:1-5](), [jme3-jogg/build.gradle:1-4](), [jme3-plugins/build.gradle:1-21]()

### Native Code Management

The build system can optionally build native code for platforms like Android. This is controlled by the `buildNativeProjects` property in `gradle.properties`, which is set to `false` by default. When not building native code from source, the system uses pre-built binaries from a snapshot.

```mermaid
graph TB
    buildOption["buildNativeProjects<br/>(gradle.properties)"]
    buildNative["Build from source:<br/>ndkCommandPath<br/>configureAndroidNDK task"]
    usePrebuilt["Use prebuilt:<br/>extractPrebuiltNatives task<br/>getNativesZipFile task"]
    
    buildOption -->|"true"| buildNative
    buildOption -->|"false"| usePrebuilt
    
    usePrebuilt --> snapshot["PREBUILD_NATIVES_URL<br/>natives-snapshot.properties<br/>natives.snapshot=c67259e3..."]
    usePrebuilt --> extract["Extract to build/native/"]
    
    buildNative --> androidNative["jme3-android-native/build.gradle"]
    androidNative --> bufferalloc["bufferallocator.gradle<br/>buildBufferAllocatorNativeLib<br/>updatePreCompiledLibsBufferAllocator"]
    
    buildNative --> ndkBuild["ANDROID_NDK/ndk-build<br/>or ndk-build.cmd"]
    
    snapshot --> extract
    extract --> jarPackage["jar.into('lib')"]
```

Sources: [gradle.properties:18-20](), [build.gradle:176-249](), [jme3-android-native/bufferallocator.gradle:1-63](), [natives-snapshot.properties:1-2]()

## CI/CD and Release Process

jMonkeyEngine uses GitHub Actions for continuous integration and deployment. The workflow is defined in `.github/workflows/main.yml` and includes:

1.  Running screenshot tests
2.  Building native code for Android
3.  Building the engine on multiple platforms and JDK versions
4.  Deploying native library snapshots
5.  Deploying Java snapshots (for master branch)
6.  Deploying releases (for tagged releases)
7.  Deploying Javadoc (for tagged releases)

Sources: [.github/workflows/main.yml:1-551](), [.github/actions/tools/minio.sh:1-23](), [.github/actions/tools/uploadToMaven.sh:1-57]()

## Building the Engine

To build the engine from source:

1.  Install a Java Development Kit (JDK), if you don't already have one. [README.md:70-71]()
2.  Point the `JAVA_HOME` environment variable to your JDK installation. [README.md:72-82]()
3.  Download and extract the engine source code from GitHub. [README.md:83-93]()
4.  Run the Gradle wrapper: `./gradlew build`. [README.md:94-96]()

After a successful build, JAR files will be created in each module's `build/libs` directory. [README.md:98-99]()

You can also run other common tasks:

-   `./gradlew install`: Executes `publishToMavenLocal` to install JARs to your local Maven repository. [README.md:101-104]()
-   `./gradlew run`: Delegates to `:jme3-examples:run` task, executing `jme3test.TestChooser` main class. [README.md:105-108]()
-   `./gradlew dist`: Runs `:jme3-examples:dist` and `mergedJavadoc` to create a full distribution in the `dist` directory. [build.gradle:70-103]()
-   `./gradlew libDist`: Copies engine binaries, sources and javadoc to `build/libDist`. [build.gradle:105-115]()
-   `./gradlew createZipDistribution`: Creates a ZIP file named `jME{version}.zip` containing the distribution. [build.gradle:126-128]()
-   `./gradlew mergedJavadoc`: Generates unified Javadoc in `dist/javadoc` from selected modules. [build.gradle:146-165]()
-   `./gradlew clean`: Removes the `build` directory to restore the project to a pristine state. [README.md:109-112]()
-   `./gradlew runExamples`: Runs all examples. [README.md:119]()
-   `./gradlew runExamples -Pexample=jme3test.light.pbr.TestPBRSimple`: Runs a specific example. [README.md:123-126]()
-   `./gradlew runAndroidExamples`: Runs Android examples on a local emulator. [README.md:132-136]()
-   `./gradlew testCodeCoverageReport`: Runs all tests and generates a JaCoCo code coverage report. [README.md:143]()
-   `./gradlew test`: Runs all tests without generating a code coverage report. [README.md:143]()

Sources: [README.md:68-112](), [build.gradle:64-68](), [build.gradle:70-103](), [build.gradle:105-115](), [build.gradle:126-128](), [build.gradle:146-165](), [common.gradle:195-197](), [jme3-examples/build.gradle:1-4](), [README.md:119](), [README.md:123-126](), [README.md:132-136](), [README.md:143]()

## Distribution Structure

When creating a distribution using the `dist` task, the following structure is created:

-   **dist/lib/**: Contains all jMonkeyEngine core and module JAR files (created by `libDist` task)
-   **dist/lib-ext/**: Contains external dependencies (via `copyLibs` task)
-   **dist/opt/android/**: Contains `jme3-android.jar` and `jme3-android-native.jar`
-   **dist/javadoc/**: Contains generated Javadoc (from `mergedJavadoc` task, sources from modules like `:jme3-core`, `:jme3-lwjgl3`, etc.)
-   **jMonkeyEngine3.jar**: The examples application JAR (renamed from `:jme3-examples:jar` output)

The `createZipDistribution` task packages these into a single `jME{version}.zip` file with sources included in a `/sources` subdirectory.

Sources: [jme3-examples/build.gradle:56-88](), [build.gradle:70-128](), [build.gradle:146-160]()

## Maven Publication

jMonkeyEngine is configured to publish artifacts to Maven repositories through the `maven-publish` plugin configured in `common.gradle`. Three repository targets are defined:

1.  **Dist**: Local repository at `./dist/maven` for staging
2.  **Central**: Sonatype's Central Publisher at `https://ossrh-staging-api.central.sonatype.com/service/local/staging/deploy/maven2/`
3.  **SNAPSHOT**: Sonatype's snapshot repository at `https://central.sonatype.com/repository/maven-snapshots/`

The artifacts include:
-   Main JAR files (from `components.java`)
-   Source JAR files (from `sourcesJar` task)
-   Javadoc JAR files (from `javadocJar` task, when `buildJavaDoc == "true"`)

Artifacts are signed using the `signing` plugin if `signingKey` and `signingPassword` properties are provided. POM metadata includes license (`POM_LICENSE_NAME`, `POM_LICENSE_URL`), SCM info, and developer information.

Sources: [common.gradle:84-210](), [gradle.properties:16](), [gradle.properties:33-43]()

## Summary

The jMonkeyEngine codebase is organized into a core module, platform-specific modules, and extension modules, all managed by a Gradle-based build system. This modular architecture allows developers to use only the components they need for their specific requirements, whether developing for desktop, mobile, or VR platforms.

Understanding this project structure is essential for contributors who want to modify the engine, add new features, or fix bugs. The Gradle-based build system provides a consistent way to build, test, and distribute the engine across various platforms.

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/dependabot.yml
- .github/workflows/bounty.yml
- .github/workflows/format.yml
- .github/workflows/main.yml
- .github/workflows/screenshot-test-comment.yml
- .gitignore
- build.gradle
- common.gradle
- gradle.properties
- gradle/libs.versions.toml
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- jme3-android/build.gradle
- jme3-core/build.gradle
- jme3-core/src/main/java/com/jme3/system/JmeVersion.java
- jme3-core/src/main/java/com/jme3/util/PreserveReflection.java
- jme3-examples/build.gradle
- jme3-ios-examples/build.gradle
- jme3-jbullet/build.gradle
- jme3-lwjgl3/build.gradle
- jme3-lwjgl3/src/main/java/com/jme3/util/LWJGLSaferAllocMemoryAllocator.java
- jme3-nativeimage-plugin/README.md
- jme3-nativeimage-plugin/src/main/groovy/org/jmonkeyengine/gradle/nativeimage/JmeNativeImageExtension.groovy
- jme3-nativeimage-plugin/src/main/groovy/org/jmonkeyengine/gradle/nativeimage/JmeNativeImagePlugin.groovy
- jme3-nativeimage-plugin/src/main/resources/org/jmonkeyengine/gradle/nativeimage/native-image-metadata.gradle
- jme3-saferallocator/build.gradle
- jme3-screenshot-tests/README.md
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/animation/TestIssue2076.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/animation/TestMotionPath.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/material/TestSimpleBumps.java
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.animation.TestIssue2076.testIssue2076_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.animation.TestMotionPath.testMotionPath_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.animation.TestMotionPath.testMotionPath_f60.png
- jme3-terrain/build.gradle
- settings.gradle
- version.gradle

</details>



This wiki page documents the Gradle build system used by jMonkeyEngine. It covers the build configuration, project structure, version management, and common build tasks. For information about setting up a development environment, see other sections of the wiki.

## Overview

jMonkeyEngine uses Gradle as its build system. The build configuration is split across several files:

- `build.gradle` - Main build file containing project-wide configuration and tasks [build.gradle:1-255]()
- `common.gradle` - Common configuration applied to all subprojects [common.gradle:1-221]()
- `version.gradle` - Version management and Git integration [version.gradle:1-145]()
- `gradle.properties` - Project-wide properties and settings [gradle.properties:1-46]()
- `settings.gradle` - Project structure definition and module inclusion [settings.gradle:1-46]()

The build system handles:
- Compilation of Java source code
- Native library compilation and integration
- Dependency management
- Packaging and distribution
- Documentation generation
- CI/CD integration

Sources: [build.gradle:1-255](), [common.gradle:1-221](), [version.gradle:1-145](), [gradle.properties:1-46](), [settings.gradle:1-46]()

## Project Structure

### Module Organization

The jMonkeyEngine project is organized as a multi-module Gradle project with the following module categories:

```mermaid
flowchart TD
    root["jmonkeyengine (root)"]
    core["Core modules"]
    desktop["Desktop modules"]
    platform["Platform modules"]
    misc["Utility modules"]
    
    root --> core
    root --> desktop
    root --> platform
    root --> misc
    
    core --> core_mods["jme3-core
    jme3-effects
    jme3-networking
    jme3-plugins
    jme3-plugins-json
    jme3-plugins-json-gson
    jme3-terrain"]
    
    desktop --> desktop_mods["jme3-desktop
    jme3-lwjgl
    jme3-lwjgl3
    jme3-saferallocator"]
    
    platform --> platform_mods["jme3-android
    jme3-ios"]
    
    misc --> misc_mods["jme3-jbullet
    jme3-niftygui
    jme3-jogg
    jme3-testdata
    jme3-examples
    jme3-awt-dialogs
    jme3-screenshot-tests"]
```

Sources: [settings.gradle:85-126]()

### Module Dependency Flow

```mermaid
flowchart TD
    core["jme3-core"]
    effects["jme3-effects"]
    desktop["jme3-desktop"]
    lwjgl3["jme3-lwjgl3"]
    android["jme3-android"]
    examples["jme3-examples"]
    saferallocator["jme3-saferallocator"]
    
    core --> effects
    core --> desktop
    desktop --> lwjgl3
    core --> android
    core --> saferallocator
    
    core --> examples
    effects --> examples
    lwjgl3 --> examples
    android --> examples
```

Sources: [jme3-lwjgl3/build.gradle:1-6](), [jme3-core/build.gradle:1-4](), [jme3-android/build.gradle:1-15](), [jme3-examples/build.gradle:97-97]()

## Build Configuration

### Common Configuration

All subprojects share a common configuration defined in `common.gradle`, which:

1. Applies standard Gradle plugins:
   - `java-library` - Java library project configuration [common.gradle:5]()
   - `groovy` - Support for Groovy code [common.gradle:6]()
   - `maven-publish` - Maven publishing support [common.gradle:7]()
   - `signing` - Digital signature support [common.gradle:8]()
   - `eclipse` - Eclipse IDE integration [common.gradle:9]()
   - `checkstyle` - Code style checking [common.gradle:10]()
   - `org.jmonkeyengine.nativeimage` - GraalVM Native Image support [common.gradle:27]()

2. Configures Java compilation:
   - Java 8 source and target compatibility [common.gradle:18-19]()
   - Java 25 toolchain using Temurin vendor [common.gradle:20-23]()
   - UTF-8 encoding [common.gradle:32]()
   - Unchecked warnings enabled and treated as errors (`-Werror`) [common.gradle:31]()

3. Sets up Maven publishing:
   - POM configuration [common.gradle:109-132]()
   - Artifact signing [common.gradle:213-219]()
   - Repository configuration for `Dist`, `Central` (Sonatype staging), and `SNAPSHOT` (Sonatype snapshots) [common.gradle:175-204]()

4. Configures JavaDoc generation:
   - `failOnError` based on `enableJavadocError` property [common.gradle:73-74]()
   - `Xdoclint` options for error checking or suppression [common.gradle:75-79]()
   - Package visibility level settings (`PROTECTED`) [common.gradle:80]()
   - Header and title customization [common.gradle:81-84]()

Sources: [common.gradle:1-221]()

### Version Management

The version management system in `version.gradle` determines the project version based on:

1. Git repository information:
   - Current branch name (`jmeBranchName`) [version.gradle:50]()
   - Latest tag (`jmeGitTag`) [version.gradle:54]()
   - Commit hash (`jmeGitHash`, `jmeShortGitHash`) [version.gradle:48-49]()
   - Build date (`jmeBuildDate`) [version.gradle:9]()

2. Version construction options:
   - Manual version override via `jmeVersionName` property [version.gradle:113]()
   - Git commit hash as version with `useCommitHashAsVersionName=true` [version.gradle:94-99]()
   - Branch name inclusion with `includeBranchInVersion=true` [version.gradle:104-106]()
   - SNAPSHOT suffix for development builds [version.gradle:102]()

The version information is written to `jme3-core/src/main/resources/com/jme3/system/version.properties` during the build and made available at runtime through the `JmeVersion` class. [jme3-core/build.gradle:24-47](), [jme3-core/src/main/java/com/jme3/system/JmeVersion.java:1-75]()

Sources: [version.gradle:1-145](), [gradle.properties:1-14](), [jme3-core/build.gradle:24-47](), [jme3-core/src/main/java/com/jme3/system/JmeVersion.java:1-75]()

## Build Tasks

The build system defines several custom tasks beyond standard Gradle tasks:

| Task | Description |
|------|-------------|
| `build` | Standard Gradle task to build the project |
| `run` | Runs the jME3 examples application [build.gradle:117-120]() |
| `runAndroidExamples` | Runs the Android examples selector [build.gradle:122-132]() |
| `runIosExamples` | Runs the iOS examples selector [build.gradle:134-144]() |
| `libDist` | Copies binaries, sources, and javadoc to `build/libDist` [build.gradle:148-185]() |
| `createZipDistribution` | Creates a zip archive of the distribution [build.gradle:187-192]() |
| `mergedJavadoc` | Generates combined JavaDoc from all modules [common.gradle:127]() (via `JavadocDoclint` CI job) |
| `install` | Publishes artifacts to local Maven repository [common.gradle:209-211]() |
| `generateTestChooserClassList` | Generates a resource list of `jme3test` classes for `TestChooserCli` fallback discovery, including reflection metadata for GraalVM Native Image. [jme3-examples/build.gradle:24-89]() |
| `buildNativeImage` | Builds a GraalVM native image of the `jme3-examples` project. [jme3-examples/build.gradle:240-240]() |
| `downloadProtonRuntime` | Downloads and extracts the `umu-launcher` and a Proton-compatible JDK for Windows builds. [jme3-examples/build.gradle:144-238]() |

Sources: [build.gradle:117-192](), [common.gradle:209-211](), [jme3-examples/build.gradle:24-240]()

### GraalVM Native Image Support

The build system includes support for building GraalVM native images, primarily for the `jme3-examples` project. This is enabled by the `org.graalvm.buildtools.native` plugin [jme3-examples/build.gradle:9]().

Key aspects:
- `generateTestChooserClassList` task: This task is crucial for native image compilation. It scans `jme3test` classes, generates a list of test classes for `TestChooserCli`, and creates `reflect-config.json` and `reachability-metadata.json` files. These metadata files inform GraalVM about classes that need reflection access or other dynamic features at runtime, which are typically not discoverable during static analysis. [jme3-examples/build.gradle:24-89]()
- The `jme3-nativeimage-plugin` is an included build [settings.gradle:5](), providing custom Gradle tasks and extensions for jMonkeyEngine's native image needs.
- The `jmeNativeImageAdditionalResourceGlobs` extension allows specifying additional resources to be included in the native image. [jme3-examples/build.gradle:13]()

Sources: [jme3-examples/build.gradle:9-96](), [settings.gradle:5](), [jme3-nativeimage-plugin/src/main/groovy/org/jmonkeyengine/gradle/nativeimage/JmeNativeImagePlugin.groovy](), [jme3-nativeimage-plugin/src/main/groovy/org/jmonkeyengine/gradle/nativeimage/JmeNativeImageExtension.groovy]()

## CI/CD Integration

The build system integrates with GitHub Actions for continuous integration and delivery. The main workflow is defined in `.github/workflows/main.yml` [.github/workflows/main.yml:41-54]().

### Build Pipeline

```mermaid
graph TD
    A[on: push, pull_request, release] --> B{Jobs};

    subgraph "Static Analysis"
        B --> C1[Checkstyle];
        B --> C2[SpotBugs];
        B --> C3[JavadocDoclint];
    end

    subgraph "Testing"
        B --> D1[ScreenshotTests];
        B --> D2[TestIOSBuild];
    end

    subgraph "Build & Deploy"
        D1 & D2 --> E[BuildJMonkey];
        E --> F1[DeployNativeSnapshot];
        E --> F2[DeployJavaSnapshot];
        E --> F3[DeployRelease];
        F3 --> G[DeployJavaDoc];
    end

    subgraph "BuildJMonkey Matrix"
        E_sub[Build on OS/JDK Matrix]
        E_sub --> LinuxJDK25[Linux JDK25];
        E_sub --> WindowsJDK25[Windows JDK25];
        E_sub --> MacOSJDK25[macOS JDK25];
        E_sub --> OtherJDKs[Other OS/JDK combinations];
    end

    LinuxJDK25 --> F1;
    LinuxJDK25 --> F2;
    LinuxJDK25 --> F3;
```

The CI system:
1. **Static Analysis**:
   - `Checkstyle`: Runs code style checks [.github/workflows/main.yml:56-81]().
   - `SpotBugs`: Runs static analysis for potential bugs [.github/workflows/main.yml:83-109]().
   - `JavadocDoclint`: Validates Javadoc comments for correctness [.github/workflows/main.yml:111-132]().
2. **Testing**:
   - `ScreenshotTests`: Runs visual regression tests in a Docker container with OpenGL support. It uses `Xvfb` for headless rendering and uploads reports including changed images. [.github/workflows/main.yml:134-176]()
   - `TestIOSBuild`: Builds iOS examples on `macos-latest` to ensure iOS compatibility. [.github/workflows/main.yml:178-200]()
3. **Build & Deploy**:
   - `BuildJMonkey`: Builds the engine across a matrix of operating systems and JDK versions (e.g., Linux, Windows, macOS with JDK 25). Only the Linux JDK 25 build is configured for deployment. [.github/workflows/main.yml:202-210](), [.github/workflows/main.yml:212-229]()
   - `DeployNativeSnapshot`: Deploys native library snapshots. [.github/workflows/main.yml:300-320]()
   - `DeployJavaSnapshot`: Deploys Java artifact snapshots. [.github/workflows/main.yml:322-342]()
   - `DeployRelease`: Deploys release artifacts to GitHub Releases and Sonatype Maven Central. This job is triggered only on `release` events. [.github/workflows/main.yml:344-420]()
   - `DeployJavaDoc`: Updates the javadoc.jmonkeyengine.org website for releases. [.github/workflows/main.yml:422-454]()

**Screenshot Test PR Comment Workflow**:
A separate workflow, `.github/workflows/screenshot-test-comment.yml`, monitors the `ScreenshotTests` job. If the screenshot tests fail, it posts a detailed comment on the Pull Request, guiding the contributor on how to interpret the report and update reference images. This workflow uses `pull_request_target` to ensure it has the necessary permissions to comment on PRs from forks. [.github/workflows/screenshot-test-comment.yml:1-139]()

Sources: [.github/workflows/main.yml:1-551](), [.github/workflows/screenshot-test-comment.yml:1-139]()

## Building jMonkeyEngine

### Requirements

To build jMonkeyEngine from source, you need:

- JDK 8 or newer (for source/target compatibility) [common.gradle:18-19]()
- JDK 25 (for toolchain execution) [common.gradle:20-23]()
- `JAVA_HOME` environment variable set
- Internet connection for dependency downloads
- For Android builds: Android SDK with compile SDK 34 or higher [settings.gradle:19-20](), [settings.gradle:71-81]()
- For iOS builds: macOS environment [settings.gradle:123-124]()

### Common Build Commands

| Command | Description |
|---------|-------------|
| `./gradlew build` | Build all modules |
| `./gradlew run` | Build and run examples [build.gradle:117-120]() |
| `./gradlew install` | Install to local Maven repository [common.gradle:209-211]() |
| `./gradlew libDist` | Create a distribution of binaries, sources, and javadoc in `build/libDist` [build.gradle:148-185]() |
| `./gradlew clean` | Clean build outputs |
| `./gradlew createZipDistribution` | Create a zip archive of the distribution [build.gradle:187-192]() |
| `./gradlew :jme3-screenshot-test:screenshotTest` | Run screenshot tests [.github/workflows/main.yml:165]() |
| `./gradlew :jme3-ios-examples:buildIosSimulatorApp` | Build iOS examples for simulator [.github/workflows/main.yml:198]() |

Sources: [build.gradle:117-192](), [common.gradle:209-211](), [.github/workflows/main.yml:165](), [.github/workflows/main.yml:198]()

### Multi-platform Builds

jMonkeyEngine supports building for various platforms, including desktop (Windows, Linux, macOS), Android, and iOS.

- **Desktop**: Handled by `jme3-lwjgl3` which includes runtime dependencies for native LWJGL libraries across different architectures (Windows, Linux, macOS, ARM64). [jme3-lwjgl3/build.gradle:20-60]()
- **Android**: The `jme3-android` module provides Android-specific implementations. The `settings.gradle` dynamically includes `jme3-android-examples` if an Android SDK is found and an Android task is requested. [settings.gradle:114-121]()
- **iOS**: The `jme3-ios` module provides iOS-specific implementations. `jme3-ios-examples` is included if an iOS task is requested. [settings.gradle:123-124]()

Sources: [jme3-lwjgl3/build.gradle:20-60](), [settings.gradle:114-124]()

## Dependency Management

### External Dependencies

Dependencies are declared in Gradle's version catalog system (`gradle/libs.versions.toml`) and referenced in module build files:

```gradle
dependencies {
    api project(':jme3-core')    // Internal module dependency
    api libs.lwjgl3.base         // External dependency from version catalog [jme3-lwjgl3/build.gradle:8]()
    testImplementation libs.junit.jupiter // Test dependency [common.gradle:45]()
}
```

The build system manages:
- Inter-module dependencies (e.g., `api project(':jme3-core')`) [jme3-lwjgl3/build.gradle:2]()
- External libraries from Maven repositories (e.g., `mavenCentral()`, `google()`) [common.gradle:37-38]()
- Native library dependencies (e.g., LWJGL natives with classifiers) [jme3-lwjgl3/build.gradle:20-60]()
- Platform-specific variants of libraries using `variantOf` for native classifiers. [jme3-lwjgl3/build.gradle:20-60]()

Sources: [jme3-lwjgl3/build.gradle:1-62](), [common.gradle:32-51](), [gradle/libs.versions.toml:1-83]()

### Native Library Management

jMonkeyEngine uses a combination of direct native library dependencies and a custom `jme3-saferallocator` module for memory management.

- **LWJGL3 Natives**: `jme3-lwjgl3` directly depends on LWJGL3 native libraries, specifying `runtimeOnly` dependencies with classifiers for different platforms and architectures (e.g., `natives-windows`, `natives-linux-arm64`, `natives-macos-arm64`). [jme3-lwjgl3/build.gradle:20-60]()
- **SaferAllocator**: The `jme3-saferallocator` module provides a safer memory allocator. Its native components are also managed via `libs.saferalloc` bundle in the version catalog, which includes platform-specific native dependencies. [gradle/libs.versions.toml:68-76](), [gradle/libs.versions.toml:79]()
- **iOS Natives**: `libjglios` dependencies are used for iOS, including `libjglios-angle-ios`, `libjglios-core-ios`, etc. [gradle/libs.versions.toml:62-67]()

Sources: [jme3-lwjgl3/build.gradle:20-60](), [gradle/libs.versions.toml:62-79]()

## Version System

### Version Components

The version string is constructed from several components, primarily managed by `version.gradle`:

- **Base version number**: (e.g., "3.10.0") from `jmeVersion` property in `gradle.properties`. [gradle.properties:2]()
- **Optional branch name**: If not `master` and `includeBranchInVersion=true`, the branch name is included. [version.gradle:104-106]()
- **Suffix**:
  - Empty for release builds (when `jmeGitTag` is present). [version.gradle:81-82]()
  - Commit hash if `useCommitHashAsVersionName=true` and `jmeGitHash` is available. [version.gradle:94-99]()
  - "SNAPSHOT" for development builds. [version.gradle:102]()
  - Custom version name if `jmeVersionName` is set. [version.gradle:113-114]()

Example version strings:
- `3.10.0-SNAPSHOT` - Development build on master branch [version.gradle:107]()
- `3.10.0-mybranch-SNAPSHOT` - Development build on a feature branch [version.gradle:105]()
- `3.10.0` - Release version (when tagged) [version.gradle:81]()
- `89000af` - Build identified by short commit hash (if `useCommitHashAsVersionName=true`) [version.gradle:96]()

Sources: [version.gradle:1-145](), [gradle.properties:1-14]()

---

# Page: Core Systems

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

# Page: Math Library

# Math Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java
- jme3-core/src/main/java/com/jme3/bounding/BoundingSphere.java
- jme3-core/src/main/java/com/jme3/bounding/BoundingVolume.java
- jme3-core/src/main/java/com/jme3/bounding/Intersection.java
- jme3-core/src/main/java/com/jme3/math/ColorRGBA.java
- jme3-core/src/main/java/com/jme3/math/FastMath.java
- jme3-core/src/main/java/com/jme3/math/Matrix3f.java
- jme3-core/src/main/java/com/jme3/math/Matrix4f.java
- jme3-core/src/main/java/com/jme3/math/Plane.java
- jme3-core/src/main/java/com/jme3/math/Quaternion.java
- jme3-core/src/main/java/com/jme3/math/Ray.java
- jme3-core/src/main/java/com/jme3/math/Rectangle.java
- jme3-core/src/main/java/com/jme3/math/Ring.java
- jme3-core/src/main/java/com/jme3/math/Spline.java
- jme3-core/src/main/java/com/jme3/math/Transform.java
- jme3-core/src/main/java/com/jme3/math/Triangle.java
- jme3-core/src/main/java/com/jme3/math/Vector2f.java
- jme3-core/src/main/java/com/jme3/math/Vector3f.java
- jme3-core/src/main/java/com/jme3/math/Vector4f.java
- jme3-core/src/main/java/com/jme3/scene/shape/RectangleMesh.java
- jme3-core/src/main/java/com/jme3/shader/bufferobject/layout/BufferLayout.java
- jme3-core/src/test/java/com/jme3/bounding/TestBoundingBox.java
- jme3-core/src/test/java/com/jme3/bounding/TestBoundingSphere.java
- jme3-core/src/test/java/com/jme3/math/FastMathTest.java
- jme3-core/src/test/java/com/jme3/math/SplineTest.java
- jme3-core/src/test/java/com/jme3/math/TestIssue957.java
- jme3-core/src/test/java/com/jme3/math/Vector3fTest.java
- jme3-effects/src/main/java/com/jme3/post/filters/GammaCorrectionFilter.java
- jme3-examples/src/main/java/jme3test/bullet/TestIssue877.java
- jme3-examples/src/main/java/jme3test/bullet/TestIssue883.java
- jme3-examples/src/main/java/jme3test/bullet/TestSweepTest.java
- jme3-examples/src/main/java/jme3test/effect/TestEverything.java
- jme3-examples/src/main/java/jme3test/games/WorldOfInception.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloMaterial.java
- jme3-examples/src/main/java/jme3test/input/TestCameraNode.java
- jme3-examples/src/main/java/jme3test/input/TestChaseCamera.java
- jme3-examples/src/main/java/jme3test/light/TestTangentCube.java
- jme3-examples/src/main/java/jme3test/light/TestTransparentShadow.java
- jme3-examples/src/main/java/jme3test/material/TestParallax.java
- jme3-examples/src/main/java/jme3test/material/TestParallaxPBR.java
- jme3-examples/src/main/java/jme3test/post/TestLightScattering.java
- jme3-examples/src/main/java/jme3test/post/TestMultiViewsFilters.java
- jme3-examples/src/main/java/jme3test/post/TestPostFilters.java
- jme3-examples/src/main/java/jme3test/post/TestTransparentCartoonEdge.java
- jme3-examples/src/main/java/jme3test/post/TestTransparentSSAO.java
- jme3-examples/src/main/java/jme3test/renderer/TestBlendEquations.java
- jme3-examples/src/main/java/jme3test/texture/TestAnisotropicFilter.java
- jme3-terrain/src/main/java/com/jme3/terrain/heightmap/HeightMapGrid.java
- jme3-testdata/src/main/resources/Textures/Terrain/BrickWall/BrickWall.j3m

</details>



The jMonkeyEngine Math Library provides a comprehensive set of classes for 3D mathematics operations, essential for game development and computer graphics. This library implements vector and matrix operations, quaternions, transformations, and geometric primitives that form the backbone of the engine's rendering, physics, and animation systems.

## Core Components

The math library consists of several key components that work together to provide mathematical functionality:

```mermaid
flowchart TD
    subgraph "Vector Classes"
        V2["Vector2f"]
        V3["Vector3f"]
        V4["Vector4f"]
    end
    
    subgraph "Matrix Classes"
        M3["Matrix3f"]
        M4["Matrix4f"]
    end
    
    subgraph "Rotation Classes"
        Q["Quaternion"]
    end
    
    subgraph "Transformation"
        T["Transform"]
    end
    
    subgraph "Utilities"
        FM["FastMath"]
        CR["ColorRGBA"]
    end
    
    subgraph "Geometric Primitives"
        P["Plane"]
        TR["Triangle"]
        R["Ray"]
        LS["LineSegment"]
        L["Line"]
        RC["Rectangle"]
        RG["Ring"]
    end
    
    subgraph "Bounding Volumes"
        BV["BoundingVolume"]
        BB["BoundingBox"]
        BS["BoundingSphere"]
    end

    subgraph "Curves"
        S["Spline"]
    end
    
    T --> V3
    T --> Q
    Q --> M3
    M3 --> M4
    V3 --> V4
    V2 --> V3
    BV --> BB
    BV --> BS
    CR --> V4
    CR --> V3
```

Sources: [jme3-core/src/main/java/com/jme3/math/Vector3f.java](), [jme3-core/src/main/java/com/jme3/math/Quaternion.java](), [jme3-core/src/main/java/com/jme3/math/Transform.java](), [jme3-core/src/main/java/com/jme3/math/ColorRGBA.java](), [jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java](), [jme3-core/src/main/java/com/jme3/bounding/BoundingSphere.java](), [jme3-core/src/main/java/com/jme3/bounding/BoundingVolume.java](), [jme3-core/src/main/java/com/jme3/math/Ring.java]()

## Vector Classes

The math library provides vector classes for 2D, 3D, and 4D operations, each implementing common vector operations such as addition, subtraction, dot products, cross products, and normalization.

### Vector3f

`Vector3f` is one of the most frequently used classes, representing a vector with 3 components (x, y, z). It's used throughout the engine for storing positions, directions, and scales.

Key features:
- Component-wise arithmetic operations (add, subtract, multiply, divide) [jme3-core/src/main/java/com/jme3/math/Vector3f.java:170-210]()
- Vector operations (dot product [jme3-core/src/main/java/com/jme3/math/Vector3f.java:302-311](), cross product [jme3-core/src/main/java/com/jme3/math/Vector3f.java:313-373](), normalization [jme3-core/src/main/java/com/jme3/math/Vector3f.java:477-519]())
- Distance calculations [jme3-core/src/main/java/com/jme3/math/Vector3f.java:621-637]()
- Interpolation methods

```java
// Creating vectors
Vector3f position = new Vector3f(1.0f, 2.0f, 3.0f);
Vector3f direction = new Vector3f(0.0f, 0.0f, 1.0f);

// Vector operations
float distance = position.distance(direction);
Vector3f crossProduct = position.cross(direction);
float dotProduct = position.dot(direction);
```

Sources: [jme3-core/src/main/java/com/jme3/math/Vector3f.java:48-143](), [jme3-core/src/main/java/com/jme3/math/Vector3f.java:302-373]()

### Vector2f and Vector4f

`Vector2f` represents 2D coordinates and texture coordinates, while `Vector4f` is used for homogeneous coordinates and storing four component values (x, y, z, w).

Sources: [jme3-core/src/main/java/com/jme3/math/Vector2f.java:50-110](), [jme3-core/src/main/java/com/jme3/math/Vector4f.java:46-135]()

## Matrix Classes

Matrices are used to represent transformations in 3D space.

### Matrix3f

`Matrix3f` is a 3x3 matrix primarily used for rotations and non-translational transformations.

Sources: [jme3-core/src/main/java/com/jme3/math/Matrix3f.java:58-148]()

### Matrix4f

`Matrix4f` is a 4x4 matrix that can represent all affine transformations including translation, rotation, scaling, and shearing.

Key features:
- Matrix multiplication [jme3-core/src/main/java/com/jme3/math/Matrix4f.java:600-640]()
- Transformation of vectors and points [jme3-core/src/main/java/com/jme3/math/Matrix4f.java:700-740]()
- Inversion and transposition [jme3-core/src/main/java/com/jme3/math/Matrix4f.java:1000-1040](), [jme3-core/src/main/java/com/jme3/math/Matrix4f.java:1042-1070]()
- Extracting rotation, translation, and scale components

Sources: [jme3-core/src/main/java/com/jme3/math/Matrix4f.java:55-202]()

## Quaternions

`Quaternion` provides an efficient way to represent rotations in 3D space, avoiding gimbal lock problems that can occur with Euler angles.

```mermaid
flowchart LR
    subgraph "Quaternion Operations"
        direction LR
        Q1["Quaternion"] --> |"fromAngles()"| ER["Euler Rotation"]
        Q1 --> |"fromRotationMatrix()"| RM["Rotation Matrix"]
        Q1 --> |"fromAngleAxis()"| AA["Angle-Axis"]
        ER --> |"toAngles()"| Q2["Quaternion"]
        RM --> |"toRotationMatrix()"| Q2
        AA --> |"toAngleAxis()"| Q2
    end
```

Key features:
- Conversion between quaternion, Euler angles [jme3-core/src/main/java/com/jme3/math/Quaternion.java:283-308](), and rotation matrices [jme3-core/src/main/java/com/jme3/math/Quaternion.java:466-515]()
- Quaternion multiplication for combining rotations [jme3-core/src/main/java/com/jme3/math/Quaternion.java:600-620]()
- Interpolation methods (slerp [jme3-core/src/main/java/com/jme3/math/Quaternion.java:780-820](), nlerp [jme3-core/src/main/java/com/jme3/math/Quaternion.java:822-840]())
- Rotation of vectors [jme3-core/src/main/java/com/jme3/math/Quaternion.java:622-660]()

Sources: [jme3-core/src/main/java/com/jme3/math/Quaternion.java:51-185](), [jme3-core/src/main/java/com/jme3/math/Quaternion.java:283-308](), [jme3-core/src/main/java/com/jme3/math/Quaternion.java:466-515]()

## Transform

The `Transform` class combines translation, rotation, and scaling into a single object. It applies transformations in the order: scale first, then rotate, then translate.

```mermaid
flowchart TD
    subgraph "Transform Components"
        direction LR
        T["Transform"] --> TR["Translation (Vector3f)"]
        T --> R["Rotation (Quaternion)"]
        T --> S["Scale (Vector3f)"]
    end
    T --> |"transformVector()"| V["Transform a vector"]
    T --> |"combineWithParent()"| H["Hierarchy transformation"]
    T --> |"toTransformMatrix()"| M["Convert to Matrix4f"]
```

Key methods:
- `transformVector()` - Apply the transform to a vector [jme3-core/src/main/java/com/jme3/math/Transform.java:268-282]()
- `combineWithParent()` - Combine with a parent transform (useful for scene graphs) [jme3-core/src/main/java/com/jme3/math/Transform.java:327-368]()
- `fromTransformMatrix()` - Create from a Matrix4f
- `toTransformMatrix()` - Convert to a Matrix4f

Sources: [jme3-core/src/main/java/com/jme3/math/Transform.java:48-115](), [jme3-core/src/main/java/com/jme3/math/Transform.java:268-282](), [jme3-core/src/main/java/com/jme3/math/Transform.java:327-368]()

## FastMath

`FastMath` provides efficient implementations of common mathematical functions. It includes constants, trigonometric functions, interpolation methods, and other utility functions.

Key features:
- Mathematical constants (PI, HALF_PI, etc.) [jme3-core/src/main/java/com/jme3/math/FastMath.java:66-81]()
- Trigonometric functions (sin, cos, tan, asin, acos, atan) [jme3-core/src/main/java/com/jme3/math/FastMath.java:477-519](), [jme3-core/src/main/java/com/jme3/math/FastMath.java:521-561](), [jme3-core/src/main/java/com/jme3/math/FastMath.java:563-593]()
- Interpolation methods (linear [jme3-core/src/main/java/com/jme3/math/FastMath.java:149-200](), Catmull-Rom, Bezier)
- Utility functions (isPowerOfTwo [jme3-core/src/main/java/com/jme3/math/FastMath.java:113-114](), nearestPowerOfTwo [jme3-core/src/main/java/com/jme3/math/FastMath.java:126-136]())

Sources: [jme3-core/src/main/java/com/jme3/math/FastMath.java:43-85](), [jme3-core/src/main/java/com/jme3/math/FastMath.java:477-519](), [jme3-core/src/main/java/com/jme3/math/FastMath.java:149-200]()

## ColorRGBA

`ColorRGBA` defines a color using red, green, blue, and alpha components, stored in linear color space. It provides common color constants and methods for color manipulation.

Key features:
- Predefined color constants (e.g., `ColorRGBA.Red`, `ColorRGBA.Blue`) [jme3-core/src/main/java/com/jme3/math/ColorRGBA.java:56-112]()
- Conversion to/from sRGB color space [jme3-core/src/main/java/com/jme3/math/ColorRGBA.java:209-220]()
- Color blending and interpolation [jme3-core/src/main/java/com/jme3/math/ColorRGBA.java:300-310]()

Sources: [jme3-core/src/main/java/com/jme3/math/ColorRGBA.java:42-128]()

## Splines

The `Spline` class provides functionality for creating and manipulating curved paths. It supports several types of splines:

```mermaid
flowchart LR
    subgraph "Spline Types"
        direction LR
        S["Spline"] --> L["Linear"]
        S --> C["CatmullRom"]
        S --> B["Bezier"]
        S --> N["NURB"]
    end
    S --> |"interpolate()"| P["Calculate point on spline"]
    S --> |"getLength()"| LN["Get curve length"]
    S --> |"addControlPoint()"| CP["Add control point"]
```

Key features:
- Multiple spline types (Linear, CatmullRom, Bezier, NURB) [jme3-core/src/main/java/com/jme3/math/Spline.java:48-53]()
- Adding and removing control points [jme3-core/src/main/java/com/jme3/math/Spline.java:300-307]()
- Interpolating positions along the spline [jme3-core/src/main/java/com/jme3/math/Spline.java:350-357]()
- Computing spline lengths [jme3-core/src/main/java/com/jme3/math/Spline.java:330-337]()

Sources: [jme3-core/src/main/java/com/jme3/math/Spline.java:46-67](), [jme3-core/src/main/java/com/jme3/math/Spline.java:85-124]()

## Geometric Primitives

The math library includes several classes representing geometric primitives for collision detection, ray casting, and other purposes:

### Plane

`Plane` represents an infinite plane in 3D space, defined by a normal vector and a constant value.

Sources: [jme3-core/src/main/java/com/jme3/math/Plane.java:48-116]()

### Triangle

`Triangle` represents a triangle in 3D space, defined by three vertex points.

Sources: [jme3-core/src/main/java/com/jme3/math/Triangle.java:46-88]()

### Ray and Line Segments

`Ray` represents a semi-infinite line starting at an origin and extending in a direction, while `LineSegment` represents a finite line segment between two points.

Sources: [jme3-core/src/main/java/com/jme3/math/Ray.java:32-44](), [jme3-core/src/main/java/com/jme3/math/LineSegment.java:32-47]()

### Rectangle and Ring

`Rectangle` represents a 2D rectangle, and `Ring` represents a 2D ring (annulus).

Sources: [jme3-core/src/main/java/com/jme3/math/Rectangle.java:32-47](), [jme3-core/src/main/java/com/jme3/math/Ring.java:32-47]()

## Bounding Volumes

Bounding volumes are used for efficient collision detection and culling. `BoundingVolume` is the abstract base class, with concrete implementations `BoundingBox` and `BoundingSphere`.

### BoundingBox

`BoundingBox` describes a bounding volume as an axis-aligned box. It is defined by a center and extents along each axis.

Key features:
- Construction from points or triangles [jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java:131-133](), [jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java:143-173]()
- Intersection tests with other bounding volumes and rays [jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java:400-410]()
- Transformation by a `Transform` [jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java:300-310]()

Sources: [jme3-core/src/main/java/com/jme3/bounding/BoundingBox.java:59-116]()

### BoundingSphere

`BoundingSphere` defines a sphere that encloses a group of vertices. It is defined by a center and a radius.

Key features:
- Construction from points using Welzl's algorithm [jme3-core/src/main/java/com/jme3/bounding/BoundingSphere.java:187-195]()
- Intersection tests with other bounding volumes and rays [jme3-core/src/main/java/com/jme3/bounding/BoundingSphere.java:400-410]()
- Transformation by a `Transform` [jme3-core/src/main/java/com/jme3/bounding/BoundingSphere.java:300-310]()

Sources: [jme3-core/src/main/java/com/jme3/bounding/BoundingSphere.java:62-87]()

## Integration with Other Systems

The math library forms the foundation for various systems within jMonkeyEngine:

```mermaid
flowchart TD
    ML["Math Library"] --> R["Rendering System"]
    ML --> P["Physics System"]
    ML --> A["Animation System"]
    ML --> C["Collision System"]
    ML --> S["Scene Graph"]
    
    R --> |"Uses"| V["Vectors"]
    R --> |"Uses"| M["Matrices"]
    P --> |"Uses"| V
    P --> |"Uses"| G["Geometric Primitives"]
    P --> |"Uses"| BV["Bounding Volumes"]
    A --> |"Uses"| Q["Quaternions"]
    A --> |"Uses"| SP["Splines"]
    C --> |"Uses"| G
    C --> |"Uses"| BV
    S --> |"Uses"| T["Transform"]
```

Sources: [jme3-core/src/main/java/com/jme3/math/Transform.java](), [jme3-core/src/main/java/com/jme3/math/Quaternion.java](), [jme3-core/src/main/java/com/jme3/math/Vector3f.java](), [jme3-core/src/main/java/com/jme3/bounding/BoundingVolume.java]()

## Performance Considerations

The math library is designed with performance in mind:

1.  **Local Methods**: Classes provide methods with names ending in "Local" that modify the current instance instead of creating new objects, reducing garbage collection overhead.

2.  **Shared Constants**: Common vectors and matrices are provided as shared constants (e.g., `Vector3f.ZERO` [jme3-core/src/main/java/com/jme3/math/Vector3f.java:55](), `Matrix3f.IDENTITY` [jme3-core/src/main/java/com/jme3/math/Matrix3f.java:107]()).

3.  **TempVars**: The library uses the `TempVars` system for temporary variable allocation to reduce object creation.

4.  **Fast Implementations**: `FastMath` provides optimized versions of mathematical functions.

Example of local vs. non-local methods:

```java
// Creates a new Vector3f instance
Vector3f result = vectorA.add(vectorB);

// Modifies vectorA, no new instance created
vectorA.addLocal(vectorB);
```

Sources: [jme3-core/src/main/java/com/jme3/math/Vector3f.java:193-211](), [jme3-core/src/main/java/com/jme3/math/FastMath.java:621-637]()

## Best Practices

1.  **Use Local Methods**: When chaining operations, use methods ending with "Local" to avoid unnecessary object creation.

2.  **Reuse Objects**: Utilize provided methods that accept a result parameter to store results in existing objects.

3.  **Use Constants**: Use provided constants like `Vector3f.UNIT_X` [jme3-core/src/main/java/com/jme3/math/Vector3f.java:61]() instead of creating new instances.

4.  **Normalize When Needed**: Keep in mind that many operations expect normalized vectors or quaternions. Use normalization methods when required.

5.  **Avoid Gimbal Lock**: Use quaternions instead of Euler angles for rotations when possible to avoid gimbal lock.

Sources: [jme3-core/src/main/java/com/jme3/math/Quaternion.java:40-47](), [jme3-core/src/main/java/com/jme3/math/Vector3f.java:39-47]()

---

# Page: Scene Graph

# Scene Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/collision/bih/BIHTree.java
- jme3-core/src/main/java/com/jme3/renderer/queue/GeometryList.java
- jme3-core/src/main/java/com/jme3/scene/AssetLinkNode.java
- jme3-core/src/main/java/com/jme3/scene/BatchNode.java
- jme3-core/src/main/java/com/jme3/scene/CameraNode.java
- jme3-core/src/main/java/com/jme3/scene/Geometry.java
- jme3-core/src/main/java/com/jme3/scene/GeometryGroupNode.java
- jme3-core/src/main/java/com/jme3/scene/LightNode.java
- jme3-core/src/main/java/com/jme3/scene/Mesh.java
- jme3-core/src/main/java/com/jme3/scene/Node.java
- jme3-core/src/main/java/com/jme3/scene/Spatial.java
- jme3-core/src/main/java/com/jme3/scene/debug/Grid.java
- jme3-core/src/main/java/com/jme3/scene/debug/SkeletonInterBoneWire.java
- jme3-core/src/main/java/com/jme3/scene/debug/SkeletonPoints.java
- jme3-core/src/main/java/com/jme3/scene/debug/SkeletonWire.java
- jme3-core/src/main/java/com/jme3/scene/debug/WireFrustum.java
- jme3-core/src/main/java/com/jme3/scene/instancing/InstancedGeometry.java
- jme3-core/src/main/java/com/jme3/scene/instancing/InstancedNode.java
- jme3-core/src/main/java/com/jme3/scene/shape/Cylinder.java
- jme3-core/src/main/java/com/jme3/scene/shape/Dome.java
- jme3-core/src/main/java/com/jme3/scene/shape/Quad.java
- jme3-core/src/main/java/com/jme3/scene/shape/Sphere.java
- jme3-core/src/main/java/com/jme3/scene/shape/Surface.java
- jme3-core/src/main/java/com/jme3/util/ListSort.java
- jme3-core/src/main/java/com/jme3/util/SafeArrayList.java
- jme3-core/src/main/java/com/jme3/util/TempVars.java
- jme3-core/src/main/java/com/jme3/util/clone/CloneFunction.java
- jme3-core/src/main/java/com/jme3/util/clone/Cloner.java
- jme3-core/src/main/java/com/jme3/util/clone/IdentityCloneFunction.java
- jme3-core/src/main/java/com/jme3/util/clone/JmeCloneable.java
- jme3-core/src/main/java/com/jme3/util/clone/ListCloneFunction.java
- jme3-core/src/plugins/java/com/jme3/export/binary/BinaryLoader.java
- jme3-core/src/test/java/com/jme3/scene/ShapeGeometryTest.java
- jme3-core/src/test/java/com/jme3/scene/SpatialTest.java
- jme3-core/src/test/java/com/jme3/scene/debug/TestCloneMesh.java
- jme3-core/src/test/java/com/jme3/scene/instancing/InstancedNodeTest.java
- jme3-core/src/test/java/com/jme3/util/ListSortTest.java
- jme3-core/src/test/java/com/jme3/util/TempVarsTest.java
- jme3-core/src/tools/java/jme3tools/optimize/GeometryBatchFactory.java
- jme3-examples/src/main/java/jme3test/app/TestCloner.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstanceNode.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstanceNodeWithLight.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstancingWithWaterFilter.java

</details>



## Purpose and Scope

The Scene Graph is jMonkeyEngine's hierarchical data structure for organizing and managing all visual and spatial objects in a 3D scene. It provides a parent-child tree structure where transformations, lighting, and material properties propagate from parent nodes to children. This page covers the core scene graph classes (`Spatial`, `Node`, `Geometry`), transform management, update cycles, bounding volumes, and optimization techniques via batching and instancing.

For rendering details, see [Render Manager](#3.2). For materials and shaders, see [Material System](#2.3). For animation, see [Animation System](#2.4).

---

## Scene Graph Class Hierarchy

The scene graph consists of three primary classes forming an inheritance hierarchy:

```mermaid
graph TD
    Spatial["Spatial (Abstract Base)"]
    Node["Node (Internal Node)"]
    Geometry["Geometry (Leaf Node)"]
    
    Spatial --> Node
    Spatial --> Geometry
    
    Spatial_Features["• Transform (local/world)<br/>• BoundingVolume<br/>• LightList<br/>• MatParamOverrides<br/>• Controls<br/>• CullHint, BatchHint<br/>• Parent reference"]
    
    Node_Features["• Children list<br/>• Update list (for root)<br/>• Aggregates child bounds"]
    
    Geometry_Features["• Mesh<br/>• Material<br/>• LOD levels<br/>• Morph targets<br/>• Can be grouped/batched"]
    
    Spatial_Features -.-> Spatial
    Node_Features -.-> Node
    Geometry_Features -.-> Geometry
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:62-73](), [jme3-core/src/main/java/com/jme3/scene/Node.java:51-61](), [jme3-core/src/main/java/com/jme3/scene/Geometry.java:56-64]()

### Spatial Class

`Spatial` is the abstract base class for all scene graph elements. It maintains:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Identifier for the spatial |
| `parent` | `Node` | Parent node reference (null if root) |
| `localTransform` | `Transform` | Position/rotation/scale relative to parent |
| `worldTransform` | `Transform` | Absolute transform in world space |
| `worldBound` | `BoundingVolume` | Bounding volume in world coordinates |
| `localLights` | `LightList` | Lights directly attached to this spatial |
| `worldLights` | `LightList` | Combined lights from this spatial and ancestors |
| `localOverrides` | `SafeArrayList<MatParamOverride>` | Local material parameter overrides |
| `worldOverrides` | `SafeArrayList<MatParamOverride>` | Combined overrides from hierarchy |
| `controls` | `SafeArrayList<Control>` | Attached control objects |
| `cullHint` | `CullHint` | Frustum culling behavior |
| `batchHint` | `BatchHint` | Batching behavior for optimization |
| `queueBucket` | `Bucket` | Render queue assignment |
| `shadowMode` | `ShadowMode` | Shadow rendering mode |

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:120-174]()

#### Refresh Flags

`Spatial` uses internal refresh flags to track what needs updating:

```mermaid
graph TD
    RF_TRANSFORM["RF_TRANSFORM<br/>0x01"]
    RF_BOUND["RF_BOUND<br/>0x02"]
    RF_LIGHTLIST["RF_LIGHTLIST<br/>0x04"]
    RF_CHILD_LIGHTLIST["RF_CHILD_LIGHTLIST<br/>0x08"]
    RF_MATPARAM_OVERRIDE["RF_MATPARAM_OVERRIDE<br/>0x10"]
    RF_GLOBAL_LIGHTS["RF_GLOBAL_LIGHTS<br/>0x20"]
    
    RF_TRANSFORM --> |"triggers"| RF_BOUND
    RF_TRANSFORM --> |"propagates to children"| ChildTransforms["Child transforms marked"]
    RF_LIGHTLIST --> |"propagates to parent"| ParentFlags["Parent RF_CHILD_LIGHTLIST"]
    RF_MATPARAM_OVERRIDE --> |"propagates to parent"| ParentOverrides["Parent RF_MATPARAM_OVERRIDE"]
    RF_GLOBAL_LIGHTS --> |"propagates to parent"| ParentGlobalLights["Parent RF_GLOBAL_LIGHTS"]
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:123-129](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:281-335]()

#### CullHint Enumeration

The `CullHint` enum controls frustum culling behavior:

```mermaid
graph TD
    CullHint["CullHint"]
    Inherit["Inherit<br/>Use parent's hint"]
    Dynamic["Dynamic<br/>Cull if outside frustum"]
    Always["Always<br/>Never render"]
    Never["Never<br/>Always render"]
    
    CullHint --> Inherit
    CullHint --> Dynamic
    CullHint --> Always
    CullHint --> Never
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:80-101]()

#### BatchHint Enumeration

The `BatchHint` enum indicates whether a spatial can be batched for optimization:

- `Inherit` - Use parent's batch hint (default to `Always` if no parent)
- `Always` - Can be batched when attached to a `BatchNode`
- `Never` - Cannot be batched

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:106-119]()

### Node Class

`Node` represents internal nodes that can contain children. Key responsibilities:

1. **Child Management**: Attaching, detaching, and querying child spatials
2. **Update Propagation**: Propagating updates through the hierarchy
3. **Bound Aggregation**: Computing bounds as union of all child bounds
4. **Update List Optimization**: Root nodes maintain a cached list of children requiring updates

```mermaid
graph TD
    Node["Node"]
    children["children: SafeArrayList&lt;Spatial&gt;"]
    updateList["updateList: SafeArrayList&lt;Spatial&gt;<br/>(only for root nodes)"]
    updateListValid["updateListValid: boolean"]
    
    Node --> children
    Node --> updateList
    Node --> updateListValid
    
    attachChild["attachChild(Spatial)"]
    detachChild["detachChild(Spatial)"]
    detachChildAt["detachChildAt(int)"]
    getChild["getChild(String/int)"]
    updateLogicalState["updateLogicalState(float)"]
    updateGeometricState["updateGeometricState()"]
    
    Node --> attachChild
    Node --> detachChild
    Node --> detachChildAt
    Node --> getChild
    Node --> updateLogicalState
    Node --> updateGeometricState
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Node.java:61-80]()

#### Update List Optimization

For root nodes only, `Node` maintains an `updateList` that caches which children (recursively) require logical state updates. This avoids iterating over spatials that don't need updates:

```mermaid
sequenceDiagram
    participant App as Application
    participant Root as Root Node
    participant UpdateList as Update List Cache
    participant Children as Children
    
    App->>Root: attachChild(spatial)
    Root->>UpdateList: invalidateUpdateList()
    Note over UpdateList: updateListValid = false
    
    App->>Root: updateLogicalState(tpf)
    Root->>Root: Check if parent == null
    Root->>Root: getUpdateList()
    Root->>Root: Is updateListValid?
    Root->>Children: Rebuild list from requiresUpdates()
    Root->>UpdateList: Mark valid
    Root->>UpdateList: For each in list
    UpdateList->>Children: child.updateLogicalState(tpf)
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Node.java:68-80](), [jme3-core/src/main/java/com/jme3/scene/Node.java:187-226](), [jme3-core/src/main/java/com/jme3/scene/Node.java:228-243]()

#### Child Management Methods

| Method | Description |
|--------|-------------|
| `attachChild(Spatial)` | Attaches child at end of list, detaches from previous parent if any |
| `attachChildAt(Spatial, int)` | Attaches child at specific index |
| `detachChild(Spatial)` | Removes child by reference |
| `detachChildNamed(String)` | Removes first child with matching name |
| `detachChildAt(int)` | Removes child at index |
| `detachAllChildren()` | Removes all children |
| `getChild(int)` | Returns child at index |
| `getChild(String)` | Returns first child with name (searches recursively) |
| `getQuantity()` | Returns number of direct children |
| `hasChild(Spatial)` | Checks if spatial is descendant |

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Node.java:319-470]()

### Geometry Class

`Geometry` is a leaf node that represents renderable geometry. It combines:

- `Mesh` - Vertex data (positions, normals, texture coordinates, indices)
- `Material` - Shader and rendering parameters
- Optional `MorphTarget` array for vertex animation
- LOD (Level of Detail) support via `lodLevel`

```mermaid
graph LR
    Geometry["Geometry"]
    Mesh["Mesh<br/>Vertex data"]
    Material["Material<br/>Shader + parameters"]
    LOD["lodLevel<br/>LOD selection"]
    MorphState["morphState[]<br/>Morph weights"]
    GroupNode["groupNode<br/>BatchNode/InstancedNode"]
    
    Geometry --> Mesh
    Geometry --> Material
    Geometry --> LOD
    Geometry --> MorphState
    Geometry --> GroupNode
    
    Mesh --> VertexBuffers["VertexBuffer[]<br/>Position, Normal, etc."]
    Material --> MatDef["MaterialDef"]
    Material --> Params["MatParam[]"]
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Geometry.java:64-95]()

#### Key Geometry Properties

| Property | Type | Description |
|----------|------|-------------|
| `mesh` | `Mesh` | The mesh data to render |
| `material` | `Material` | Material defining appearance |
| `lodLevel` | `int` | Current LOD level (0 = full detail) |
| `ignoreTransform` | `boolean` | If true, world transform not applied |
| `groupNode` | `GeometryGroupNode` | Reference if batched/instanced |
| `startIndex` | `int` | Index within batch/instance group |
| `morphState` | `float[]` | Morph target weights |
| `cachedWorldMat` | `Matrix4f` | Cached world matrix for rendering |

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Geometry.java:69-95]()

#### Geometry and GeometryGroupNode

Geometries can be associated with a `GeometryGroupNode` (such as `BatchNode` or `InstancedNode`) for rendering optimization. When grouped:

1. `geometry.groupNode` references the group node
2. `geometry.startIndex` indicates position within the group
3. Changes to mesh, material, or transform notify the group node via callbacks

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Geometry.java:356-404](), [jme3-core/src/main/java/com/jme3/scene/GeometryGroupNode.java:1-84]()

---

## Transform System

Every `Spatial` has two transforms:

1. **Local Transform** (`localTransform`) - Relative to parent
2. **World Transform** (`worldTransform`) - Absolute position in world space

### Transform Class

The `Transform` class encapsulates:
- `translation` (Vector3f)
- `rotation` (Quaternion)  
- `scale` (Vector3f)

World transform is computed by combining local transform with parent's world transform.

### Transform Update Flow

```mermaid
graph TD
    LocalChange["Local transform modified"]
    SetFlag["setTransformRefresh()"]
    FlagTransform["Set RF_TRANSFORM flag"]
    FlagBound["Set RF_BOUND flag"]
    PropagateChildren["Propagate RF_TRANSFORM to all children"]
    PropagateParents["Propagate RF_BOUND to all ancestors"]
    
    UpdateGeometric["updateGeometricState()"]
    CheckFlags["Check refreshFlags"]
    UpdateWorldTransforms["updateWorldTransforms()"]
    CombineParent["worldTransform = localTransform.combineWith(parent.worldTransform)"]
    ClearFlag["Clear RF_TRANSFORM"]
    
    LocalChange --> SetFlag
    SetFlag --> FlagTransform
    FlagTransform --> FlagBound
    FlagTransform --> PropagateChildren
    FlagBound --> PropagateParents
    
    UpdateGeometric --> CheckFlags
    CheckFlags --> |"RF_TRANSFORM set"| UpdateWorldTransforms
    UpdateWorldTransforms --> CombineParent
    CombineParent --> ClearFlag
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:281-285](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:659-670](), [jme3-core/src/main/java/com/jme3/scene/Node.java:115-124]()

### Efficient Transform Updates

`Spatial.checkDoTransformUpdate()` computes world transform on-demand by walking up the parent chain only as far as needed:

```mermaid
sequenceDiagram
    participant Caller
    participant Spatial
    participant ParentChain
    
    Caller->>Spatial: getWorldTransform()
    Spatial->>Spatial: checkDoTransformUpdate()
    Spatial->>Spatial: Check RF_TRANSFORM flag
    alt Flag not set
        Spatial->>Caller: Return cached worldTransform
    else Flag set
        Spatial->>ParentChain: Walk up to find clean ancestor
        ParentChain->>ParentChain: Build stack of dirty spatials
        ParentChain->>Spatial: Walk down stack updating transforms
        Spatial->>Spatial: Clear RF_TRANSFORM
        Spatial->>Caller: Return updated worldTransform
    end
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:676-719]()

### Transform Helper Methods

`Spatial` provides convenience methods for transform manipulation:

| Method | Description |
|--------|-------------|
| `setLocalTranslation(Vector3f)` | Set local position |
| `setLocalRotation(Quaternion)` | Set local rotation |
| `setLocalScale(float/Vector3f)` | Set local scale |
| `move(Vector3f)` | Translate by offset |
| `rotate(Quaternion)` | Rotate by additional rotation |
| `scale(float)` | Scale uniformly |
| `lookAt(Vector3f, Vector3f)` | Orient to look at target position |
| `rotateUpTo(Vector3f)` | Align Y-axis with direction |
| `localToWorld(Vector3f)` | Transform point from local to world space |
| `worldToLocal(Vector3f)` | Transform point from world to local space |

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:511-577](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:974-1021]()

---

## Update Cycle

The scene graph has a two-phase update cycle called from the main application loop:

### Phase 1: Logical State Update

**Method**: `updateLogicalState(float tpf)`

- Updates controls attached to spatials
- Only processes spatials that `requiresUpdates()` returns true
- For root nodes, uses cached update list for efficiency
- Time-per-frame (`tpf`) passed to controls

```mermaid
graph TD
    AppUpdate["Application.update()"]
    RootUpdate["rootNode.updateLogicalState(tpf)"]
    IsRoot{{"Is this a root node?"}}
    GetUpdateList["getUpdateList()"]
    BuildList{{"updateListValid?"}}
    ScanTree["Scan tree for requiresUpdates()"]
    CacheList["Cache update list"]
    
    AppUpdate --> RootUpdate
    RootUpdate --> IsRoot
    IsRoot --> |Yes| GetUpdateList
    IsRoot --> |No| Return["Return (parent handles it)"]
    GetUpdateList --> BuildList
    BuildList --> |No| ScanTree
    ScanTree --> CacheList
    BuildList --> |Yes| UseCache["Use cached list"]
    UseCache --> Iterate["For each spatial in list"]
    CacheList --> Iterate
    Iterate --> RunControls["spatial.runControlUpdate(tpf)"]
    RunControls --> ControlUpdate["For each Control: control.update(tpf)"]
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:933-935](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:746-754](), [jme3-core/src/main/java/com/jme3/scene/Node.java:228-243]()

### Phase 2: Geometric State Update

**Method**: `updateGeometricState()`

Updates world transforms, bounds, lights, and material overrides by processing refresh flags:

```mermaid
graph TD
    Start["updateGeometricState()"]
    CheckFlags{{"refreshFlags != 0?"}}
    Return1["Return (nothing to update)"]
    
    CheckLights{{"RF_LIGHTLIST?"}}
    UpdateLights["updateWorldLightList()"]
    
    CheckTransform{{"RF_TRANSFORM?"}}
    UpdateTransform["updateWorldTransforms()"]
    
    CheckOverrides{{"RF_MATPARAM_OVERRIDE?"}}
    UpdateOverrides["updateMatParamOverrides()"]
    
    UpdateChildren["For Node: update all children"]
    
    CheckBound{{"RF_BOUND?"}}
    UpdateBound["updateWorldBound()"]
    
    ClearFlags["Clear all refresh flags"]
    Done["Done"]
    
    Start --> CheckFlags
    CheckFlags --> |No| Return1
    CheckFlags --> |Yes| CheckLights
    CheckLights --> |Yes| UpdateLights
    CheckLights --> |No| CheckTransform
    UpdateLights --> CheckTransform
    CheckTransform --> |Yes| UpdateTransform
    CheckTransform --> |No| CheckOverrides
    UpdateTransform --> CheckOverrides
    CheckOverrides --> |Yes| UpdateOverrides
    CheckOverrides --> |No| UpdateChildren
    UpdateOverrides --> UpdateChildren
    UpdateChildren --> CheckBound
    CheckBound --> |Yes| UpdateBound
    CheckBound --> |No| ClearFlags
    UpdateBound --> ClearFlags
    ClearFlags --> Done
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:949-968](), [jme3-core/src/main/java/com/jme3/scene/Node.java:245-280]()

### Update Cycle in SimpleApplication

```mermaid
sequenceDiagram
    participant Timer
    participant SimpleApp
    participant StateManager
    participant RootNode
    participant GuiNode
    participant RenderMgr
    
    Timer->>SimpleApp: update()
    SimpleApp->>StateManager: stateManager.update(tpf)
    SimpleApp->>SimpleApp: simpleUpdate(tpf)
    SimpleApp->>RootNode: rootNode.updateLogicalState(tpf)
    SimpleApp->>GuiNode: guiNode.updateLogicalState(tpf)
    SimpleApp->>RootNode: rootNode.updateGeometricState()
    SimpleApp->>GuiNode: guiNode.updateGeometricState()
    SimpleApp->>StateManager: stateManager.render(renderManager)
    SimpleApp->>RenderMgr: renderManager.render(tpf, renderable)
    SimpleApp->>SimpleApp: simpleRender(renderManager)
```

**Sources:** [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:256-303]()

---

## Bounding Volumes

Every `Spatial` has a `worldBound` that encloses all its geometry in world space. Bounding volumes are used for:
- Frustum culling
- Collision detection
- Distance calculations

### BoundingVolume Hierarchy

jMonkeyEngine supports several bounding volume types:
- `BoundingBox` (AABB - Axis-Aligned Bounding Box)
- `BoundingSphere`
- `BoundingCapsule` (not shown in provided files)

### Bound Update Flow

```mermaid
graph TD
    GeomChange["Mesh or transform changed"]
    SetBoundFlag["setBoundRefresh()"]
    PropagateUp["Set RF_BOUND on all ancestors"]
    
    UpdateGeom["updateGeometricState()"]
    CheckBound{{"RF_BOUND set?"}}
    
    GeometryBound["Geometry: Transform mesh bound"]
    NodeBound["Node: Merge all child bounds"]
    
    ClearFlag["Clear RF_BOUND"]
    
    GeomChange --> SetBoundFlag
    SetBoundFlag --> PropagateUp
    
    UpdateGeom --> CheckBound
    CheckBound --> |Yes| GeometryBound
    CheckBound --> |Yes| NodeBound
    GeometryBound --> ClearFlag
    NodeBound --> ClearFlag
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:322-335](), [jme3-core/src/main/java/com/jme3/scene/Geometry.java:319-334](), [jme3-core/src/main/java/com/jme3/scene/Node.java:150-173]()

### Geometry Bound Update

For `Geometry`, the world bound is the mesh's model bound transformed by world transform:

```java
worldBound = mesh.getBound().transform(worldTransform, worldBound);
```

For `Node`, the world bound is the union of all child world bounds:

```java
for (Spatial child : children) {
    resultBound.mergeLocal(child.getWorldBound());
}
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Geometry.java:319-334](), [jme3-core/src/main/java/com/jme3/scene/Node.java:150-173]()

### Frustum Culling

The `checkCulling(Camera)` method tests if a spatial should be rendered:

```mermaid
graph TD
    CheckCull["checkCulling(camera)"]
    
    CheckDirty{{"refreshFlags != 0?"}}
    ThrowError["Throw IllegalStateException"]
    
    GetHint["Get effective CullHint"]
    CheckAlways{{"CullHint.Always?"}}
    ReturnFalse["Return false (culled)"]
    
    CheckNever{{"CullHint.Never?"}}
    ReturnTrue["Return true (render)"]
    
    CheckParent{{"Parent intersects?"}}
    TestBound["Test worldBound vs frustum"]
    
    UpdateIntersect["Set frustrumIntersects"]
    
    CheckCull --> CheckDirty
    CheckDirty --> |Yes| ThrowError
    CheckDirty --> |No| GetHint
    GetHint --> CheckAlways
    CheckAlways --> |Yes| ReturnFalse
    CheckAlways --> |No| CheckNever
    CheckNever --> |Yes| ReturnTrue
    CheckNever --> |No| CheckParent
    CheckParent --> TestBound
    TestBound --> UpdateIntersect
    UpdateIntersect --> |Outside| ReturnFalse
    UpdateIntersect --> |Intersects/Inside| ReturnTrue
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:367-399]()

---

## Lights and Material Overrides

The scene graph propagates two types of rendering properties through the hierarchy:

### Light Lists

Each `Spatial` has:
- `localLights` - Lights directly attached to this spatial
- `worldLights` - Combined lights from this spatial and all ancestors

Lights are inherited down the tree and combined at each level.

```mermaid
graph TD
    ParentNode["Parent Node<br/>localLights: [Sun]"]
    ChildNode["Child Node<br/>localLights: [Point1]"]
    Geom1["Geometry 1<br/>localLights: []"]
    Geom2["Geometry 2<br/>localLights: [Spot1]"]
    
    ParentNode --> ChildNode
    ChildNode --> Geom1
    ChildNode --> Geom2
    
    PWorld["worldLights: [Sun]"]
    CWorld["worldLights: [Sun, Point1]"]
    G1World["worldLights: [Sun, Point1]"]
    G2World["worldLights: [Sun, Point1, Spot1]"]
    
    ParentNode -.-> PWorld
    ChildNode -.-> CWorld
    Geom1 -.-> G1World
    Geom2 -.-> G2World
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:138-141](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:590-599]()

### Material Parameter Overrides

Similar to lights, `MatParamOverride` objects can be attached to spatials and are inherited:

- `localOverrides` - Overrides directly on this spatial
- `worldOverrides` - Combined overrides from this spatial and ancestors

Material parameter overrides allow changing shader parameters (like colors, flags) for entire subtrees without modifying individual materials.

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:142-143](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:601-612]()

---

## Controls

`Control` objects can be attached to spatials to add behavior. Controls are updated each frame and can modify the spatial.

### Control Interface

```java
public interface Control {
    void setSpatial(Spatial spatial);
    void update(float tpf);
    void render(RenderManager rm, ViewPort vp);
}
```

### Common Control Types

- `AnimControl` / `AnimComposer` - Skeletal animation (see [Animation System](#2.4))
- `RigidBodyControl` / `CharacterControl` - Physics integration
- `CameraControl` - Camera following
- `LightControl` - Light following
- Custom controls for game logic

### Control Management Methods

| Method | Description |
|--------|-------------|
| `addControl(Control)` | Attach control to spatial |
| `addControlAt(int, Control)` | Insert control at specific index |
| `removeControl(Control)` | Remove control instance |
| `removeControl(Class)` | Remove first control of type |
| `getControl(Class)` | Get first control of type |
| `getControl(int)` | Get control at index |
| `getNumControls()` | Count attached controls |

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:783-923]()

### Control Update Flow

```mermaid
sequenceDiagram
    participant Spatial
    participant ControlList
    participant Control1
    participant Control2
    
    Spatial->>Spatial: updateLogicalState(tpf)
    Spatial->>Spatial: runControlUpdate(tpf)
    Spatial->>ControlList: For each control
    ControlList->>Control1: control1.update(tpf)
    Control1->>Spatial: May modify spatial
    ControlList->>Control2: control2.update(tpf)
    Control2->>Spatial: May modify spatial
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/Spatial.java:933-935](), [jme3-core/src/main/java/com/jme3/scene/Spatial.java:746-754]()

---

## Optimization Techniques

jMonkeyEngine provides specialized node types for rendering optimization:

### GeometryGroupNode Abstract Base

`GeometryGroupNode` is the abstract base class for nodes that group geometries for optimized rendering. It defines callbacks for geometry changes:

```mermaid
graph TD
    GGN["GeometryGroupNode (Abstract)"]
    
    OnTransform["onTransformChange(Geometry)"]
    OnMaterial["onMaterialChange(Geometry)"]
    OnMesh["onMeshChange(Geometry)"]
    OnUnassociate["onGeometryUnassociated(Geometry)"]
    
    GGN --> OnTransform
    GGN --> OnMaterial
    GGN --> OnMesh
    GGN --> OnUnassociate
    
    BatchNode["BatchNode<br/>(CPU merging)"]
    InstancedNode["InstancedNode<br/>(GPU instancing)"]
    
    GGN --> BatchNode
    GGN --> InstancedNode
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/GeometryGroupNode.java:1-84]()

### BatchNode

`BatchNode` merges multiple geometries with the same material into a single mesh, reducing draw calls. It's ideal for static or semi-static scenes.

#### BatchNode Architecture

```mermaid
graph TD
    BatchNode["BatchNode"]
    InputGeoms["Input Geometries<br/>(different materials)"]
    
    Batch1["Batch 1<br/>Material A<br/>Merged Mesh"]
    Batch2["Batch 2<br/>Material B<br/>Merged Mesh"]
    Batch3["Batch 3<br/>Material C<br/>Merged Mesh"]
    
    BatchMap["batchesByGeom Map<br/>Geometry → Batch"]
    
    BatchNode --> InputGeoms
    InputGeoms --> |"batch()"| Batch1
    InputGeoms --> |"batch()"| Batch2
    InputGeoms --> |"batch()"| Batch3
    
    BatchNode --> BatchMap
    BatchMap -.-> |"track"| Batch1
    BatchMap -.-> |"track"| Batch2
    BatchMap -.-> |"track"| Batch3
    
    Batch1 --> |"rendered as"| SingleDraw1["1 Draw Call"]
    Batch2 --> |"rendered as"| SingleDraw2["1 Draw Call"]
    Batch3 --> |"rendered as"| SingleDraw3["1 Draw Call"]
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/BatchNode.java:53-68]()

#### BatchNode Usage

```mermaid
sequenceDiagram
    participant App
    participant BatchNode
    participant Geometry
    participant Batch
    
    App->>BatchNode: new BatchNode()
    App->>BatchNode: attachChild(geometry1)
    App->>BatchNode: attachChild(geometry2)
    App->>BatchNode: attachChild(geometry3)
    
    App->>BatchNode: batch()
    BatchNode->>BatchNode: Group by material
    BatchNode->>Batch: Create batch geometries
    Batch->>Batch: Merge meshes
    BatchNode->>Geometry: Associate geometries
    Geometry->>Geometry: Set CullHint.Always
    
    Note over Geometry: Original geometries not rendered
    Note over Batch: Batch geometries rendered instead
    
    App->>Geometry: geometry.setLocalTranslation()
    Geometry->>BatchNode: onTransformChange()
    BatchNode->>Batch: updateSubBatch()
    Batch->>Batch: Transform vertices in merged mesh
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/BatchNode.java:176-251](), [jme3-core/src/main/java/com/jme3/scene/BatchNode.java:102-164]()

#### BatchNode Limitations

- Cannot change material after batching
- Cannot change mesh after batching
- Transform updates require CPU processing to update merged mesh
- Best for static or infrequently moving geometry

**Sources:** [jme3-core/src/main/java/com/jme3/scene/BatchNode.java:107-117]()

### InstancedNode and InstancedGeometry

`InstancedNode` uses GPU instancing to render many copies of the same mesh with different transforms. This is significantly faster than `BatchNode` for moving objects.

#### Instancing Architecture

```mermaid
graph TD
    InstancedNode["InstancedNode"]
    InputGeoms["Input Geometries<br/>(same mesh + material)"]
    
    IG1["InstancedGeometry<br/>Mesh A + Material 1"]
    IG2["InstancedGeometry<br/>Mesh B + Material 1"]
    IG3["InstancedGeometry<br/>Mesh A + Material 2"]
    
    InstanceData["VertexBuffer: inInstanceData<br/>Per-instance transforms"]
    
    InstancedNode --> InputGeoms
    InputGeoms --> |"group by mesh+material"| IG1
    InputGeoms --> |"group by mesh+material"| IG2
    InputGeoms --> |"group by mesh+material"| IG3
    
    IG1 --> InstanceData
    IG1 --> |"GPU draws"| ManyInstances["N instances in 1 draw call"]
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedNode.java:50-200](), [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedGeometry.java:63-74]()

#### Instance Data Format

Each instance requires 16 floats (4 vec4s) passed as vertex attributes:
- 12 floats for world matrix (3x4, bottom row omitted as it's always [0,0,0,1])
- 4 floats for normal rotation quaternion

```mermaid
graph LR
    InstanceData["inInstanceData (mat4)"]
    
    Row0["Row 0: [m00, m10, m20, quat.x]"]
    Row1["Row 1: [m01, m11, m21, quat.y]"]
    Row2["Row 2: [m02, m12, m22, quat.z]"]
    Row3["Row 3: [m03, m13, m23, quat.w]"]
    
    InstanceData --> Row0
    InstanceData --> Row1
    InstanceData --> Row2
    InstanceData --> Row3
    
    Row0 --> WorldMatrix["World Matrix<br/>(first 3 columns)"]
    Row0 --> Quaternion["Normal Quaternion<br/>(4th column)"]
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedGeometry.java:167-196]()

#### Instancing Shader Support

Materials must have `UseInstancing` parameter set to true. The `Instancing.glsllib` shader library provides transform functions:

| Function | Description |
|----------|-------------|
| `TransformWorld(vec4)` | Transform from model to world space |
| `TransformWorldView(vec4)` | Transform from model to view space |
| `TransformWorldViewProjection(vec4)` | Transform from model to clip space |
| `TransformWorldNormal(vec3)` | Transform normal to world space |
| `TransformNormal(vec3)` | Transform normal to view space |

**Sources:** [jme3-core/src/main/resources/Common/ShaderLib/Instancing.glsllib:44-109]()

#### InstancedNode Usage Pattern

```mermaid
sequenceDiagram
    participant App
    participant InstancedNode
    participant Geometry
    participant InstancedGeometry
    participant Material
    
    App->>Material: material.setBoolean("UseInstancing", true)
    App->>Geometry: geometry.setMaterial(material)
    App->>InstancedNode: new InstancedNode()
    App->>InstancedNode: attachChild(geometry1)
    App->>InstancedNode: attachChild(geometry2)
    App->>InstancedNode: attachChild(geometry3)
    
    Note over InstancedNode: Automatically instances on attach
    InstancedNode->>InstancedGeometry: Create/find by mesh+material
    InstancedNode->>InstancedGeometry: addInstance(geometry)
    
    Note over InstancedGeometry: On render
    InstancedGeometry->>InstancedGeometry: updateInstances(camera)
    InstancedGeometry->>InstancedGeometry: Frustum cull instances
    InstancedGeometry->>InstancedGeometry: Update instance data buffer
    InstancedGeometry->>InstancedGeometry: GPU draws all visible instances
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedNode.java:233-256](), [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedGeometry.java:286-336]()

#### Instancing Advantages

- Transforms updated on GPU, not CPU
- Many instances rendered in single draw call
- Excellent for crowds, particles, vegetation
- Instance culling can be customized via `InstancedGeometry.setInstanceCullingFunction()`

**Sources:** [jme3-core/src/main/java/com/jme3/scene/instancing/InstancedGeometry.java:102-115]()

---

## Thread Safety

The `SceneGraphThreadWarden` class ensures scene graph modifications occur only on the designated main thread (when assertions are enabled).

### Thread Safety Architecture

```mermaid
graph TD
    MainThread["Main Thread<br/>(Application thread)"]
    RootNode["Root Node"]
    SceneGraph["Scene Graph Tree"]
    
    Setup["SceneGraphThreadWarden.setup(rootNode)"]
    MarkRestricted["Mark rootNode and descendants as restricted"]
    
    OtherThread["Other Thread"]
    Mutation["Attempt mutation<br/>(attachChild, setTransform, etc.)"]
    Check["SceneGraphThreadWarden.assertOnCorrectThread()"]
    
    IsMainThread{{"Current thread == main thread?"}}
    Allow["Allow operation"]
    Throw["Throw IllegalThreadSceneGraphMutation"]
    
    MainThread --> Setup
    Setup --> MarkRestricted
    MarkRestricted --> RootNode
    RootNode --> SceneGraph
    
    OtherThread --> Mutation
    Mutation --> Check
    Check --> IsMainThread
    IsMainThread --> |Yes| Allow
    IsMainThread --> |No| Throw
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:1-159]()

### Protected Operations

All mutating operations on spatials attached to a protected tree are checked:

- `attachChild()` / `detachChild()`
- Transform modifications (`setLocalTranslation()`, etc.)
- `addControl()` / `removeControl()`
- `addLight()` / `removeLight()`
- `addMatParamOverride()` / `removeMatParamOverride()`
- `setMaterial()` / `setMesh()`

### Thread Warden Setup

```mermaid
sequenceDiagram
    participant App as SimpleApplication
    participant Warden as SceneGraphThreadWarden
    participant RootNode
    participant Children
    
    App->>App: initialize()
    App->>Warden: setup(rootNode)
    Warden->>Warden: Set main thread
    Warden->>RootNode: Mark as restricted
    Warden->>Children: Recursively mark descendants
    
    Note over App,Children: All mutations now checked
    
    App->>RootNode: attachChild(spatial)
    RootNode->>Warden: assertOnCorrectThread()
    Warden->>Warden: Check thread
    Warden->>RootNode: Continue (on main thread)
```

**Sources:** [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:46-58](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:198-204]()

### Enabling Thread Checks

Thread checks only run when:
1. Assertions are enabled (`-ea` JVM flag)
2. `SceneGraphThreadWarden.THREAD_WARDEN_ENABLED` is true (default)

To disable even with assertions: `-Dnothreadwarden=true`

**Sources:** [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:24-35]()

---

## Usage Examples

### Basic Scene Graph Construction

```mermaid
graph TD
    App["SimpleApplication"]
    RootNode["rootNode"]
    SceneNode["sceneNode"]
    Geom1["geometry1<br/>Box mesh"]
    Geom2["geometry2<br/>Sphere mesh"]
    GuiNode["guiNode"]
    FpsText["fpsText"]
    
    App --> RootNode
    App --> GuiNode
    RootNode --> SceneNode
    SceneNode --> Geom1
    SceneNode --> Geom2
    GuiNode --> FpsText
```

**Sources:** [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:74-76](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:209-212]()

### Typical Update Sequence

```mermaid
sequenceDiagram
    participant Timer
    participant App
    participant Root
    participant Scene
    participant Geometry
    participant Control
    
    Timer->>App: update()
    App->>App: simpleUpdate(tpf)
    
    Note over App: Logical State Update
    App->>Root: updateLogicalState(tpf)
    Root->>Scene: updateLogicalState(tpf)
    Scene->>Geometry: updateLogicalState(tpf)
    Geometry->>Control: control.update(tpf)
    
    Note over App: Geometric State Update
    App->>Root: updateGeometricState()
    Root->>Root: Update own transform
    Root->>Scene: updateGeometricState()
    Scene->>Scene: Update own transform
    Scene->>Geometry: updateGeometricState()
    Geometry->>Geometry: Update transform & bound
    Geometry->>Scene: Merge bounds
    Scene->>Root: Merge bounds
    
    Note over App: Render
    App->>App: renderManager.render()
```

**Sources:** [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:256-303]()

### Transform Propagation Example

Consider this hierarchy:
- Root (translation: [0, 0, 0])
  - ParentNode (translation: [5, 0, 0])
    - ChildGeom (translation: [0, 3, 0])

World positions:
- Root: [0, 0, 0]
- ParentNode: [5, 0, 0]
- ChildGeom: [5, 3, 0] (parent + local)

If ParentNode rotates 90° around Y-axis, ChildGeom's world position becomes [5, 0, 3].

---

## Key Takeaways

1. **Hierarchy**: `Spatial` → `Node` → `Geometry` provides a flexible tree structure
2. **Two Transforms**: Local (relative to parent) and World (absolute) transforms are maintained
3. **Update Cycle**: Two-phase update separates logic (`updateLogicalState`) from geometry (`updateGeometricState`)
4. **Refresh Flags**: Dirty flags minimize unnecessary recalculations
5. **Propagation**: Transforms, lights, and material overrides propagate down the tree
6. **Optimization**: `BatchNode` merges static geometry; `InstancedNode` uses GPU instancing for repeated objects
7. **Thread Safety**: `SceneGraphThreadWarden` enforces main-thread-only mutations when assertions enabled
8. **Controls**: Flexible behavior system via `Control` interface

The scene graph is the backbone of jMonkeyEngine's spatial organization, providing efficient rendering, flexible structure, and clean separation of concerns between logical updates and geometric state.

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/animation/TrackInfo.java
- jme3-core/src/main/java/com/jme3/material/MatParam.java
- jme3-core/src/main/java/com/jme3/material/MatParamOverride.java
- jme3-core/src/main/java/com/jme3/material/MatParamTexture.java
- jme3-core/src/main/java/com/jme3/material/Material.java
- jme3-core/src/main/java/com/jme3/material/MaterialDef.java
- jme3-core/src/main/java/com/jme3/material/ShaderGenerationInfo.java
- jme3-core/src/main/java/com/jme3/material/Technique.java
- jme3-core/src/main/java/com/jme3/material/TechniqueDef.java
- jme3-core/src/main/java/com/jme3/shader/DefineList.java
- jme3-core/src/main/java/com/jme3/shader/Glsl100ShaderGenerator.java
- jme3-core/src/main/java/com/jme3/shader/Glsl150ShaderGenerator.java
- jme3-core/src/main/java/com/jme3/shader/ShaderGenerator.java
- jme3-core/src/main/java/com/jme3/shader/ShaderNode.java
- jme3-core/src/main/java/com/jme3/shader/ShaderNodeDefinition.java
- jme3-core/src/main/java/com/jme3/shader/ShaderNodeVariable.java
- jme3-core/src/main/java/com/jme3/shader/ShaderUtils.java
- jme3-core/src/main/java/com/jme3/shader/ShaderVariable.java
- jme3-core/src/main/java/com/jme3/shader/Uniform.java
- jme3-core/src/main/java/com/jme3/shader/VarType.java
- jme3-core/src/main/java/com/jme3/shader/VariableMapping.java
- jme3-core/src/plugins/java/com/jme3/material/plugins/ConditionParser.java
- jme3-core/src/plugins/java/com/jme3/material/plugins/J3MLoader.java
- jme3-core/src/plugins/java/com/jme3/material/plugins/MatParseException.java
- jme3-core/src/plugins/java/com/jme3/material/plugins/ShaderNodeLoaderDelegate.java
- jme3-core/src/test/java/com/jme3/asset/LoadShaderSourceTest.java
- jme3-core/src/test/java/com/jme3/material/plugins/J3MLoaderTest.java
- jme3-core/src/test/java/com/jme3/renderer/OpaqueComparatorTest.java
- jme3-core/src/test/java/com/jme3/scene/MPOTestUtils.java
- jme3-core/src/test/java/com/jme3/scene/SceneMatParamOverrideTest.java
- jme3-core/src/test/java/com/jme3/shader/DefineListTest.java
- jme3-core/src/test/java/com/jme3/shader/UniformTest.java
- jme3-core/src/test/resources/texture-parameters-newstyle.j3m
- jme3-core/src/test/resources/texture-parameters-oldstyle.j3m
- jme3-core/src/tools/java/jme3tools/shadercheck/ShaderCheck.java
- jme3-examples/src/main/java/jme3test/material/TestMatParamOverride.java
- jme3-examples/src/main/java/jme3test/material/TestShaderNodes.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/material/J3MExporter.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/material/J3MOutputCapsule.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/material/J3MRenderStateOutputCapsule.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/material/J3MRootOutputCapsule.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/materialdef/J3mdExporter.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/materialdef/J3mdMatParamWriter.java
- jme3-plugins/src/main/java/com/jme3/material/plugin/export/materialdef/J3mdTechniqueDefWriter.java
- jme3-plugins/src/test/java/com/jme3/export/JmeExporterTest.java
- jme3-plugins/src/test/java/com/jme3/material/plugin/TestMaterialDefWrite.java
- jme3-plugins/src/test/java/com/jme3/material/plugin/TestMaterialWrite.java
- jme3-plugins/src/test/resources/example.j3md

</details>



The Material System in jMonkeyEngine provides the framework for defining and managing the appearance of 3D objects. It bridges high-level material definitions with low-level shader implementations, allowing developers to control how geometries are rendered. This page covers the core concepts and classes that make up the material system, how materials are defined, created, and used in applications.

## Core Components

The jMonkeyEngine Material System consists of several key components that work together to define how objects appear in the 3D world:

```mermaid
flowchart TD
    subgraph "Material System Core Components"
        MaterialDef["MaterialDef"]
        TechniqueDef["TechniqueDef"]
        Material["Material"]
        Technique["Technique"]
        MatParam["MatParam"]
        
        MaterialDef -->|"contains"| TechniqueDef
        MaterialDef -->|"defines"| MatParam
        Material -->|"implements"| MaterialDef
        Material -->|"contains"| MatParam
        Material -->|"uses"| Technique
        Technique -->|"implements"| TechniqueDef
    end
```

Sources:
- [jme3-core/src/main/java/com/jme3/material/Material.java]()
- [jme3-core/src/main/java/com/jme3/material/MaterialDef.java]()
- [jme3-core/src/main/java/com/jme3/material/MatParam.java]()
- [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java]()
- [jme3-core/src/main/java/com/jme3/material/Technique.java]()

### Material Definition (MaterialDef)

A `MaterialDef` is the template that defines the structure of a material, including its parameters and techniques. It is typically loaded from a J3MD file.

Key features:
- Defines material parameters that can be set on materials [jme3-core/src/main/java/com/jme3/material/MaterialDef.java:123-138]()
- Contains technique definitions for different rendering approaches [jme3-core/src/main/java/com/jme3/material/MaterialDef.java:169-176]()
- Specifies shader files to use for rendering [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:140-141]()

Source: [jme3-core/src/main/java/com/jme3/material/MaterialDef.java]()

### Material

A `Material` is an instance of a `MaterialDef` with specific parameter values. Materials are applied to geometries to define their appearance.

Key features:
- References a `MaterialDef` [jme3-core/src/main/java/com/jme3/material/Material.java:123-124]()
- Contains material parameter values in a `ListMap<String, MatParam>` [jme3-core/src/main/java/com/jme3/material/Material.java:93]()
- Selects appropriate techniques based on hardware capabilities [jme3-core/src/main/java/com/jme3/material/Material.java:300-302]()
- Can be serialized to/loaded from J3M files [jme3-core/src/main/java/com/jme3/material/Material.java:86]()

Source: [jme3-core/src/main/java/com/jme3/material/Material.java]()

### Material Parameters (MatParam)

Material parameters define the customizable aspects of a material, such as colors, textures, and other rendering properties.

Key types:
- Standard material parameters (`MatParam`) [jme3-core/src/main/java/com/jme3/material/MatParam.java]()
- Texture parameters (`MatParamTexture`) [jme3-core/src/main/java/com/jme3/material/MatParamTexture.java]()
- Material parameter overrides (`MatParamOverride`) [jme3-core/src/main/java/com/jme3/material/MatParamOverride.java]()

Sources:
- [jme3-core/src/main/java/com/jme3/material/MatParam.java]()
- [jme3-core/src/main/java/com/jme3/material/MatParamTexture.java]()
- [jme3-core/src/main/java/com/jme3/material/MatParamOverride.java]()

### Techniques

Techniques define how a material is rendered, including shader selection and rendering states.

- **TechniqueDef**: Defines a rendering technique with specific shaders, parameters, and states [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java]()
- **Technique**: Implements a `TechniqueDef` for a specific material instance [jme3-core/src/main/java/com/jme3/material/Technique.java]()

Sources:
- [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java]()
- [jme3-core/src/main/java/com/jme3/material/Technique.java]()

## Material File Structure

jMonkeyEngine uses two file types for materials:

1. **J3MD files** (Material Definition): Define the structure of materials, including parameters and techniques
2. **J3M files** (Material Instance): Define specific material instances with parameter values

### J3MD File Structure

A material definition file (.j3md) contains:

```
MaterialDef Material_Name {
    // Material parameters that can be set
    MaterialParameters {
        Type Name [: DefaultValue]
        ...
    }

    // Technique definitions
    Technique {
        LightMode Mode
        
        // Shader files
        VertexShader GLSL100:   Path/To/Vertex/Shader.vert
        FragmentShader GLSL100: Path/To/Fragment/Shader.frag
        
        // World parameters passed automatically
        WorldParameters {
            Parameter1
            ...
        }
        
        // Define mappings from material parameters to shader defines
        Defines {
            DEFINE_NAME : ParamName
            ...
        }
        
        // Render state settings
        RenderState {
            ...
        }
    }
}
```

Example from PBRLighting.j3md:

```
MaterialDef PBR Lighting {
    MaterialParameters {
        // Alpha threshold for fragment discarding
        Float AlphaDiscardThreshold (AlphaTestFallOff)
        
        // Base material properties
        Float Metallic : 1.0
        Float Roughness : 1.0
        Color BaseColor : 1.0 1.0 1.0 1.0
        // More parameters...
    }

    Technique {
        LightMode SinglePassAndImageBased
        
        VertexShader GLSL300 GLSL150 GLSL110:   Common/MatDefs/Light/PBRLighting.vert
        FragmentShader GLSL300 GLSL150 GLSL110: Common/MatDefs/Light/PBRLighting.frag

        WorldParameters {
            WorldViewProjectionMatrix
            CameraPosition
            // More world parameters...
        }

        Defines {
            BASECOLORMAP : BaseColorMap
            NORMALMAP : NormalMap
            // More defines...
        }
    }
    // Additional techniques...
}
```

Sources:
- [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md]()
- [jme3-core/src/plugins/java/com/jme3/material/plugins/J3MLoader.java]()

### J3M File Structure

A J3M file is a serialized `Material` instance. It stores the `MaterialDef` asset path and the values of all set `MatParam`s. The `J3MLoader` handles loading these files.

```
Material Common/MatDefs/Light/PBRLighting.j3md {
    MaterialParameters {
        BaseColor : 1.0 0.0 0.0 1.0
        Roughness : 0.7
        Metallic : 0.0
        // ... other parameters
    }
    // ... other material properties like transparent, receivesShadows, additionalRenderState
}
```

Sources:
- [jme3-core/src/plugins/java/com/jme3/material/plugins/J3MLoader.java:33-34]()
- [jme3-plugins/src/test/java/com/jme3/material/plugin/TestMaterialWrite.java:68-92]()

## Working with Materials

### Creating a Material

```java
// Create a material from a material definition
Material material = new Material(assetManager, "Common/MatDefs/Light/PBRLighting.j3md"); // [jme3-core/src/main/java/com/jme3/material/Material.java:143-145]()

// Set material parameters
material.setColor("BaseColor", ColorRGBA.Red); // [jme3-core/src/main/java/com/jme3/material/Material.java:540-542]()
material.setFloat("Roughness", 0.7f); // [jme3-core/src/main/java/com/jme3/material/Material.java:518-520]()
material.setFloat("Metallic", 0.0f); // [jme3-core/src/main/java/com/jme3/material/Material.java:518-520]()

// Apply the material to a geometry
geometry.setMaterial(material);
```

### Setting Material Parameters

The `Material` class provides typed methods for setting different parameter types:

```java
// Setting different parameter types
material.setBoolean("UseSpecGloss", true); // [jme3-core/src/main/java/com/jme3/material/Material.java:506-508]()
material.setInt("FilterMode", 1); // [jme3-core/src/main/java/com/jme3/material/Material.java:512-514]()
material.setFloat("Roughness", 0.5f); // [jme3-core/src/main/java/com/jme3/material/Material.java:518-520]()
material.setVector3("LightDir", new Vector3f(1, -1, 1).normalizeLocal()); // [jme3-core/src/main/java/com/jme3/material/Material.java:546-548]()
material.setColor("BaseColor", new ColorRGBA(1, 0, 0, 1)); // [jme3-core/src/main/java/com/jme3/material/Material.java:540-542]()
material.setTexture("BaseColorMap", texture); // [jme3-core/src/main/java/com/jme3/material/Material.java:552-554]()
```

These setter methods internally call `setParam()` which handles type checking and shader updates:

```mermaid
sequenceDiagram
    participant App as Application
    participant Mat as Material
    participant Tech as Technique
    participant TD as TechniqueDef
    
    App->>Mat: setFloat("Roughness", 0.5f)
    Mat->>Mat: setParam(name, VarType.Float, value)
    Mat->>Mat: checkSetParam(type, name)
    Mat->>Tech: notifyParamChanged(name, type, value)
    Tech->>TD: getShaderParamDefineId(paramName)
    Tech->>Tech: Update shader defines if needed
```

Sources:
- [jme3-core/src/main/java/com/jme3/material/Material.java:494-758]()
- [jme3-core/src/main/java/com/jme3/material/Technique.java:86-95]()

## Lighting and Shading Models

The material system supports different lighting modes defined in `TechniqueDef`:

```mermaid
flowchart LR
    subgraph "TechniqueDef.LightMode"
        Disable["Disable"]
        SinglePass["SinglePass"]
        MultiPass["MultiPass"]
        SinglePassAndImageBased["SinglePassAndImageBased"]
        StaticPass["StaticPass"]
    end
```

Each lighting mode corresponds to a different lighting logic implementation:

- **Disable**: No lighting calculations [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:72]()
- **SinglePass**: All lights calculated in a single pass [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:77-81]()
- **MultiPass**: Multiple rendering passes, one per light [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:85-91]()
- **SinglePassAndImageBased**: Single pass for direct lighting plus image-based lighting for global illumination [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:95-101]()
- **StaticPass**: Single pass with light types known at compile time [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:117-118]()

The most advanced technique is `SinglePassAndImageBased`, which is used for PBR (Physically Based Rendering).

Sources:
- [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:66-118]()
- [jme3-core/src/main/java/com/jme3/material/logic/SinglePassAndImageBasedLightingLogic.java]()

## PBR Materials

jMonkeyEngine provides a comprehensive Physically Based Rendering (PBR) system through its material system.

### PBR Material Properties

The `PBRLighting` material defines these key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| Metallic | Float | Material metallicity (0-1) |
| Roughness | Float | Surface roughness (0-1) |
| BaseColor | Color | Base diffuse color |
| Emissive | Color | Self-illumination color |
| NormalMap | Texture2D | Surface detail normal map |
| MetallicRoughnessMap | Texture2D | Combined metallic (B) and roughness (G) map |
| BaseColorMap | Texture2D | Diffuse texture map |
| AoStrength | Float | Ambient occlusion strength |

Sources:
- [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:1-158]()

### PBR Lighting Pipeline

PBR in jMonkeyEngine combines direct lighting with image-based lighting for realistic results:

```mermaid
flowchart TB
    subgraph "PBR Lighting Pipeline"
        surface["Surface Properties"]
        direct["Direct Lighting Calculation"]
        ibl["Image-Based Lighting"]
        combined["Combined Lighting Result"]
        
        surface --> direct
        surface --> ibl
        direct --> combined
        ibl --> combined
    end
    
    subgraph "Surface Inputs"
        baseColor["Base Color"]
        metallic["Metallic"]
        roughness["Roughness"]
        normal["Normal"]
        
        baseColor --> surface
        metallic --> surface
        roughness --> surface
        normal --> surface
    end
    
    subgraph "IBL Sources"
        probes["Light Probes"]
        env["Environment Maps"]
        
        probes --> ibl
        env --> ibl
    end
```

The PBR fragment shader combines contributions from:
- Direct lights (directional, point, spot)
- Environment lighting (light probes)
- Ambient lighting
- Emissive components

Sources:
- [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag]()
- [jme3-core/src/main/resources/Common/ShaderLib/PBR.glsllib]()

## Environment Mapping and Light Probes

Environment mapping is used for image-based lighting (IBL) in the PBR pipeline. The system uses light probes to capture environment information.

### Light Probe Creation and Usage

```mermaid
sequenceDiagram
    participant App as Application
    participant EnvCam as EnvironmentCamera
    participant Factory as LightProbeFactory
    participant Probe as LightProbe
    
    App->>EnvCam: Create and position
    App->>Factory: makeProbe(envCam, scene)
    Factory->>EnvCam: snapshot(scene)
    EnvCam-->>Factory: return cubemap
    Factory->>Factory: generatePbrMaps(cubemap)
    Factory->>Probe: setShCoeffs(irradianceData)
    Factory->>Probe: setPrefilteredMap(prefiltered)
    Factory->>Probe: setReady(true)
    Factory-->>App: return ready lightProbe
    App->>App: rootNode.addLight(lightProbe)
```

Key classes for environment mapping:
- **EnvironmentCamera**: Captures a cubemap of the scene [jme3-core/src/main/java/com/jme3/environment/EnvironmentCamera.java]()
- **LightProbeFactory**: Creates light probes with prefiltered maps [jme3-core/src/main/java/com/jme3/environment/LightProbeFactory.java]()
- **LightProbe**: Stores environment data for image-based lighting [jme3-core/src/main/java/com/jme3/light/LightProbe.java]()

Sources:
- [jme3-core/src/main/java/com/jme3/environment/EnvironmentCamera.java]()
- [jme3-core/src/main/java/com/jme3/environment/LightProbeFactory.java]()
- [jme3-core/src/main/java/com/jme3/light/LightProbe.java]()

## Shader Generation and Management

The Material System manages shaders based on material parameters and capabilities.

### Shader Resolution Process

```mermaid
flowchart TB
    material["Material"]
    technique["Select Technique"]
    defines["Generate Defines"]
    shader["Load/Cache Shader"]
    compile["Compile Shader"]
    bind["Bind Parameters"]
    render["Render"]
    
    material --> technique
    technique --> defines
    defines --> shader
    shader --> compile
    compile --> bind
    bind --> render
    
    subgraph "Define Sources"
        mp["Material Parameters"]
        tp["Technique Parameters"]
        hw["Hardware Capabilities"]
        
        mp --> defines
        tp --> defines
        hw --> defines
    end
```

Key aspects of shader handling:
- Shader code is loaded using `GLSLLoader` which processes `#import` directives [jme3-core/src/plugins/java/com/jme3/shader/plugins/GLSLLoader.java]()
- Shaders are generated based on material parameters and technique defines [jme3-core/src/main/java/com/jme3/shader/ShaderGenerator.java:96-115]()
- The `DefineList` class manages shader preprocessor directives [jme3-core/src/main/java/com/jme3/shader/DefineList.java]()
- Shaders are cached based on their defines for performance [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:470-523]()

Sources:
- [jme3-core/src/plugins/java/com/jme3/shader/plugins/GLSLLoader.java]()
- [jme3-core/src/main/java/com/jme3/shader/DefineList.java]()
- [jme3-core/src/main/java/com/jme3/material/TechniqueDef.java:470-523]()
- [jme3-core/src/main/java/com/jme3/shader/ShaderGenerator.java:96-115]()

## Material Parameter Overrides

Material parameter overrides allow modifying material parameters globally or for specific branches of the scene graph.

```java
// Create override for a specific material parameter
MatParamOverride override = new MatParamOverride(VarType.Vector3, "LightDir", 
                                               new Vector3f(0, -1, 0)); // [jme3-core/src/main/java/com/jme3/material/MatParamOverride.java:60-62]()

// Apply to a node (affects all child geometries)
node.addMatParamOverride(override);
```

This feature is particularly useful for:
- Global settings that affect many materials
- Efficient parameter changes across many objects
- Post-processing effects

Sources:
- [jme3-core/src/main/java/com/jme3/material/MatParamOverride.java]()
- [jme3-core/src/test/java/com/jme3/scene/SceneMatParamOverrideTest.java]()

## Best Practices

When working with the material system, consider these best practices:

1. **Reuse materials** when possible rather than creating new instances for each geometry
2. **Batch geometries** with the same material for better performance
3. Use **material parameter overrides** for global changes instead of modifying each material
4. For PBR materials:
   - Keep roughness and metallic parameters in the 0-1 range
   - Provide textures in the correct color space (linear vs. sRGB)
   - Use light probes for realistic image-based lighting
5. When creating custom materials:
   - Group similar materials under a single material definition
   - Carefully design your material parameters for flexibility
   - Use technique defines to optimize shader variants

## Conclusion

The jMonkeyEngine Material System provides a flexible framework for defining and managing material appearances. Through the hierarchical structure of material definitions, materials, and techniques, it bridges high-level material descriptions with low-level shader implementations.

The system's support for PBR and image-based lighting allows for realistic rendering, while features like material parameter overrides provide flexibility for global parameter management.

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javadoc-overview.html
- jme3-core/src/main/java/com/jme3/anim/AnimClip.java
- jme3-core/src/main/java/com/jme3/anim/AnimComposer.java
- jme3-core/src/main/java/com/jme3/anim/AnimLayer.java
- jme3-core/src/main/java/com/jme3/anim/AnimTrack.java
- jme3-core/src/main/java/com/jme3/anim/AnimationMask.java
- jme3-core/src/main/java/com/jme3/anim/Armature.java
- jme3-core/src/main/java/com/jme3/anim/ArmatureMask.java
- jme3-core/src/main/java/com/jme3/anim/Joint.java
- jme3-core/src/main/java/com/jme3/anim/MatrixJointModelTransform.java
- jme3-core/src/main/java/com/jme3/anim/MorphControl.java
- jme3-core/src/main/java/com/jme3/anim/MorphTrack.java
- jme3-core/src/main/java/com/jme3/anim/SeparateJointModelTransform.java
- jme3-core/src/main/java/com/jme3/anim/SkinningControl.java
- jme3-core/src/main/java/com/jme3/anim/TransformTrack.java
- jme3-core/src/main/java/com/jme3/anim/interpolator/AnimInterpolator.java
- jme3-core/src/main/java/com/jme3/anim/interpolator/AnimInterpolators.java
- jme3-core/src/main/java/com/jme3/anim/interpolator/FrameInterpolator.java
- jme3-core/src/main/java/com/jme3/anim/tween/AbstractTween.java
- jme3-core/src/main/java/com/jme3/anim/tween/ContainsTweens.java
- jme3-core/src/main/java/com/jme3/anim/tween/Tween.java
- jme3-core/src/main/java/com/jme3/anim/tween/Tweens.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/Action.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/BaseAction.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/BlendAction.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/BlendSpace.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/BlendableAction.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/ClipAction.java
- jme3-core/src/main/java/com/jme3/anim/tween/action/LinearBlendSpace.java
- jme3-core/src/main/java/com/jme3/anim/util/AnimMigrationUtils.java
- jme3-core/src/main/java/com/jme3/anim/util/JointModelTransform.java
- jme3-core/src/main/java/com/jme3/anim/util/Primitives.java
- jme3-core/src/main/java/com/jme3/animation/AnimControl.java
- jme3-core/src/main/java/com/jme3/animation/Animation.java
- jme3-core/src/main/java/com/jme3/animation/AudioTrack.java
- jme3-core/src/main/java/com/jme3/animation/Bone.java
- jme3-core/src/main/java/com/jme3/animation/BoneTrack.java
- jme3-core/src/main/java/com/jme3/animation/EffectTrack.java
- jme3-core/src/main/java/com/jme3/animation/Skeleton.java
- jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java
- jme3-core/src/main/java/com/jme3/animation/SpatialTrack.java
- jme3-core/src/main/java/com/jme3/animation/Track.java
- jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java
- jme3-core/src/main/java/com/jme3/effect/influencers/RadialParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/font/BitmapCharacterSet.java
- jme3-core/src/main/java/com/jme3/font/ColorTags.java
- jme3-core/src/main/java/com/jme3/input/controls/MouseAxisTrigger.java
- jme3-core/src/main/java/com/jme3/material/logic/TechniqueDefLogic.java
- jme3-core/src/main/java/com/jme3/scene/control/BillboardControl.java
- jme3-core/src/main/java/com/jme3/scene/control/CameraControl.java
- jme3-core/src/main/java/com/jme3/scene/control/UpdateControl.java
- jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureDebugAppState.java
- jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureDebugger.java
- jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureInterJointsWire.java
- jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureNode.java
- jme3-core/src/main/java/com/jme3/scene/debug/custom/JointShape.java
- jme3-core/src/main/java/com/jme3/scene/mesh/MorphTarget.java
- jme3-core/src/main/java/com/jme3/shader/Shader.java
- jme3-core/src/main/java/com/jme3/shader/bufferobject/BufferObject.java
- jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/PointLightShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/PssmShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowFilter.java
- jme3-core/src/main/java/com/jme3/util/NativeObjectManager.java
- jme3-core/src/main/java/com/jme3/util/res/ResourceLoader.java
- jme3-core/src/main/java/com/jme3/util/res/Resources.java
- jme3-core/src/main/java/com/jme3/util/struct/StructStd140BufferObject.java
- jme3-core/src/main/resources/Common/MatDefs/Misc/Billboard.j3md
- jme3-core/src/main/resources/Common/MatDefs/ShaderNodes/Common/Billboard.j3sn
- jme3-core/src/main/resources/Common/MatDefs/ShaderNodes/Common/Billboard100.frag
- jme3-core/src/plugins/java/com/jme3/texture/plugins/HDRLoader.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/TGALoader.java
- jme3-core/src/test/java/com/jme3/anim/AnimComposerTest.java
- jme3-core/src/tools/java/jme3tools/optimize/LodGenerator.java
- jme3-examples/src/main/java/jme3test/animation/TestIssue2076.java
- jme3-examples/src/main/java/jme3test/effect/TestIssue1773.java
- jme3-examples/src/main/java/jme3test/material/TestColoredTexture.java
- jme3-examples/src/main/java/jme3test/model/anim/TestAnimMigration.java
- jme3-examples/src/main/java/jme3test/model/anim/TestAnimMorphSerialization.java
- jme3-examples/src/main/java/jme3test/model/anim/TestAnimSerialization.java
- jme3-examples/src/main/java/jme3test/model/anim/TestArmature.java
- jme3-examples/src/main/java/jme3test/model/anim/TestBaseAnimSerialization.java
- jme3-examples/src/main/java/jme3test/model/anim/TestMorph.java

</details>



## Purpose and Scope

The Animation System provides skeletal animation and morph target animation capabilities for animated 3D models in jMonkeyEngine. This document covers the animation playback architecture centered around `AnimComposer`, the data structures for animation clips and tracks, skeletal animation via `Armature` and `Joint`, morph target animation, and the action/blending system.

For information about loading animated models from files (such as glTF), see [GLTF Loading](#5.1). For information about scene graph controls in general, see [Scene Graph](#2.2).

## Core Architecture

The animation system is built around scene graph controls that update animated models each frame. The central component is `AnimComposer`, a `Control` that manages animation playback on a `Spatial`.

```mermaid
graph TB
    Spatial["Spatial\n(Node or Geometry)"]
    AnimComposer["AnimComposer\nextends AbstractControl"]
    SkinningControl["SkinningControl\n(for skeletal animation)"]
    MorphControl["MorphControl\n(for morph targets)"]
    
    Spatial -->|"addControl()"| AnimComposer
    Spatial -->|"addControl()"| SkinningControl
    Spatial -->|"addControl()"| MorphControl
    
    AnimComposer -->|"updates per frame"| AnimLayer1["AnimLayer\n'Default'"]
    AnimComposer -->|"updates per frame"| AnimLayerN["AnimLayer\n'UpperBody'"]
    
    AnimLayer1 -->|"runs"| Action1["Action\n(e.g., ClipAction)"]
    AnimLayerN -->|"runs"| ActionN["Action\n(e.g., BlendAction)"]
    
    Action1 -->|"interpolates"| AnimTrack["AnimTrack\nTransformTrack/MorphTrack"]
    
    AnimTrack -->|"modifies"| Joint["Joint\nlocal transform"]
    AnimTrack -->|"modifies"| MorphWeights["Geometry\nmorph weights"]
    
    SkinningControl -->|"reads"| Armature["Armature\n(joint hierarchy)"]
    Armature -->|"contains"| Joint
    
    SkinningControl -->|"computes skinning matrices"| GPU["GPU Vertex Buffers"]
    MorphControl -->|"binds morph buffers"| GPU
```

**Diagram: Animation System Control Flow**

The `AnimComposer` control is attached to a `Spatial` and manages animation playback through named layers. Each layer can run one action at a time, and layers can have masks to restrict which parts of the model they animate.

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:48-567](), [jme3-core/src/main/java/com/jme3/anim/AnimLayer.java:44-330]()

## AnimComposer

`AnimComposer` is the primary interface for controlling animations. It stores animation clips, creates actions from them, and manages multiple animation layers.

### Key Responsibilities

| Responsibility | Methods | Description |
|---|---|---|
| Clip Management | `addAnimClip()`, `removeAnimClip()`, `getAnimClip()` | Store and retrieve animation clips by name |
| Action Creation | `makeAction()`, `actionSequence()`, `actionBlended()` | Create playable actions from clips or tweens |
| Layer Management | `makeLayer()`, `removeLayer()`, `getLayer()` | Manage animation layers for simultaneous animations |
| Playback Control | `setCurrentAction()`, `removeCurrentAction()`, `reset()` | Control which action plays on which layer |
| Time Control | `getTime()`, `setTime()`, `setGlobalSpeed()` | Control animation time and speed |

### Basic Usage Pattern

```java
// AnimComposer is attached to a model loaded from file
AnimComposer composer = spatial.getControl(AnimComposer.class);

// Play an animation clip on the default layer
composer.setCurrentAction("Walk");

// Create and play a blended action
BlendAction blendAction = composer.actionBlended("WalkRun", 
    new LinearBlendSpace(0, 1), "Walk", "Run");
composer.setCurrentAction("WalkRun");

// Create a layer with a mask for partial animations
ArmatureMask upperBodyMask = ArmatureMask.createMask(armature, "spine");
composer.makeLayer("UpperBody", upperBodyMask);
composer.setCurrentAction("Wave", "UpperBody");
```

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:48-567]()

### Animation Layers

`AnimLayer` allows multiple animations to run simultaneously on different parts of a model. Each layer has:

- A unique name
- An optional `AnimationMask` to restrict which joints/targets it affects
- A current `Action` being played
- Its own time position
- A looping flag

```mermaid
graph LR
    AnimComposer["AnimComposer"]
    
    DefaultLayer["AnimLayer 'Default'\nmask=null (full body)"]
    UpperBodyLayer["AnimLayer 'UpperBody'\nmask=ArmatureMask(spine+)"]
    
    WalkAction["ClipAction\n'Walk'"]
    WaveAction["ClipAction\n'Wave'"]
    
    AnimComposer -->|"layers map"| DefaultLayer
    AnimComposer -->|"layers map"| UpperBodyLayer
    
    DefaultLayer -->|"currentAction"| WalkAction
    UpperBodyLayer -->|"currentAction"| WaveAction
    
    WalkAction -->|"animates"| FullBody["All Joints"]
    WaveAction -->|"animates (masked)"| UpperBody["Spine & Arm Joints"]
```

**Diagram: Multiple Animation Layers**

The default layer (`AnimComposer.DEFAULT_LAYER`) is created automatically. Additional layers are created with `makeLayer()`.

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimLayer.java:44-330](), [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:313-331]()

## Animation Data Structures

### AnimClip

`AnimClip` represents a named animation sequence containing multiple tracks that animate different targets (joints, geometries) in synchrony.

```mermaid
graph TB
    AnimClip["AnimClip\nname='Walk'\nlength=1.5s"]
    
    Track1["TransformTrack\ntarget=leftLegJoint"]
    Track2["TransformTrack\ntarget=rightLegJoint"]
    Track3["TransformTrack\ntarget=spineJoint"]
    Track4["MorphTrack\ntarget=faceGeometry"]
    
    AnimClip -->|"tracks[]"| Track1
    AnimClip -->|"tracks[]"| Track2
    AnimClip -->|"tracks[]"| Track3
    AnimClip -->|"tracks[]"| Track4
    
    Track1 -->|"keyframes"| TransformData1["times[], translations[],\nrotations[], scales[]"]
    Track4 -->|"keyframes"| MorphData["times[], weights[]"]
```

**Diagram: AnimClip Structure**

An `AnimClip` contains:
- `name` - String identifier
- `length` - Duration in seconds (max of all track lengths)
- `tracks[]` - Array of `AnimTrack` instances

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimClip.java:40-190]()

### TransformTrack

`TransformTrack` animates the local transform (translation, rotation, scale) of a `Joint` or `Spatial` over time.

**Key Fields:**

| Field | Type | Description |
|---|---|---|
| `target` | `HasLocalTransform` | The joint or spatial to animate |
| `times` | `float[]` | Keyframe times in seconds |
| `translations` | `CompactVector3Array` | Translation keyframes |
| `rotations` | `CompactQuaternionArray` | Rotation keyframes |
| `scales` | `CompactVector3Array` | Scale keyframes |
| `interpolator` | `FrameInterpolator` | Custom interpolation (optional) |

The `getDataAtTime()` method interpolates between keyframes to produce the transform at any given time.

Sources: [jme3-core/src/main/java/com/jme3/anim/TransformTrack.java:44-389]()

### MorphTrack

`MorphTrack` animates the blend weights of morph targets on a `Geometry`.

**Key Fields:**

| Field | Type | Description |
|---|---|---|
| `target` | `Geometry` | The geometry with morph targets |
| `times` | `float[]` | Keyframe times in seconds |
| `weights` | `float[]` | Flattened array: numFrames × numTargets |
| `nbMorphTargets` | `int` | Number of morph targets |

The weights array is flattened: `[frame0_target0, frame0_target1, ..., frame1_target0, frame1_target1, ...]`

Sources: [jme3-core/src/main/java/com/jme3/anim/MorphTrack.java:41-316]()

## Actions and Playback

Actions are the playable units in the animation system. They wrap animation data (clips, tweens) and provide control over playback speed, blending, and masking.

```mermaid
graph TB
    Action["Action (abstract)\nspeed, length, mask"]
    
    BlendableAction["BlendableAction\ntransitionWeight,\nmaxTransitionWeight"]
    BaseAction["BaseAction\nwraps Tween"]
    
    ClipAction["ClipAction\nplays AnimClip"]
    BlendAction["BlendAction\nblends multiple actions"]
    
    Action -->|"extends"| BlendableAction
    Action -->|"extends"| BaseAction
    
    BlendableAction -->|"extends"| ClipAction
    BlendableAction -->|"extends"| BlendAction
```

**Diagram: Action Class Hierarchy**

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/Action.java:39-220](), [jme3-core/src/main/java/com/jme3/anim/tween/action/BlendableAction.java:33-183]()

### ClipAction

`ClipAction` plays an `AnimClip`. It is created automatically by `AnimComposer.makeAction(clipName)`.

**Interpolation Process:**
1. For each `TransformTrack` in the clip:
   - Check if the track's target is included in the current mask
   - Call `track.getDataAtTime(t, transform)` to get interpolated transform
   - Call `collectTransform()` to apply the transform (considering transition weight)

2. For each `MorphTrack`:
   - Get interpolated morph weights
   - Apply directly to the target geometry

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/ClipAction.java:48-165]()

### BlendAction

`BlendAction` blends between multiple `BlendableAction` instances using a `BlendSpace` to compute blend weights.

```mermaid
graph LR
    BlendAction["BlendAction"]
    BlendSpace["BlendSpace\n(e.g., LinearBlendSpace)"]
    
    Action0["ClipAction 'Walk'"]
    Action1["ClipAction 'Run'"]
    Action2["ClipAction 'Sprint'"]
    
    BlendSpace -->|"value=2.5"| Weights["weights:\naction0: 0.0\naction1: 0.5\naction2: 0.5"]
    
    BlendAction -->|"actions[]"| Action0
    BlendAction -->|"actions[]"| Action1
    BlendAction -->|"actions[]"| Action2
    BlendAction -->|"blendSpace"| BlendSpace
    
    BlendAction -->|"interpolates\nwith weights"| Result["Blended Transform"]
```

**Diagram: BlendAction with BlendSpace**

The `BlendSpace` interface provides:
- `getWeight()` - Returns blend weight [0, 1] between two successive actions
- `setValue(float)` - Sets the blend parameter (e.g., speed value)

`LinearBlendSpace` maps a continuous value to discrete actions with linear interpolation.

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/BlendAction.java:33-177](), [jme3-core/src/main/java/com/jme3/anim/tween/action/BlendSpace.java:34-95](), [jme3-core/src/main/java/com/jme3/anim/tween/action/LinearBlendSpace.java:1-49]()

### Transitions

`BlendableAction` automatically handles smooth transitions when switching between actions. The transition is controlled by:

- `transitionLength` - Duration of the blend-in (default 0.4s)
- `maxTransitionWeight` - Maximum weight during transition (default 1.0)
- `transitionWeight` - Current transition weight [0, maxTransitionWeight]

When an action starts playing, `transitionWeight` ramps from 0 to `maxTransitionWeight` over `transitionLength` seconds. This is handled by the internal `TransitionTween`.

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/BlendableAction.java:103-181]()

### BaseAction and Tweens

`BaseAction` wraps arbitrary `Tween` objects, allowing custom animation sequences using the tween system.

Example using `Tweens` utility:
```java
// Create a sequence of clip actions
BaseAction sequence = composer.actionSequence("Combo",
    composer.makeAction("Punch"),
    composer.makeAction("Kick"),
    composer.makeAction("Jump"));

// Create a looping walk cycle
BaseAction walkCycle = new BaseAction(
    Tweens.cycle(composer.makeAction("Walk")));
```

The `Tweens` class provides utilities like `sequence()`, `parallel()`, `cycle()`, `stretch()`, etc.

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/BaseAction.java:40-142](), [jme3-core/src/main/java/com/jme3/anim/tween/Tweens.java:43-236]()

## Skeletal Animation

Skeletal animation deforms a mesh by moving a hierarchy of joints (bones). Each vertex is influenced by one or more joints via skinning weights.

### Armature and Joints

```mermaid
graph TB
    Armature["Armature\njointList[], rootJoints[]"]
    
    Root["Joint 'root'\nid=0"]
    Spine["Joint 'spine'\nid=1"]
    LeftArm["Joint 'leftArm'\nid=2"]
    RightArm["Joint 'rightArm'\nid=3"]
    
    Armature -->|"rootJoints[]"| Root
    Armature -->|"jointList[0]"| Root
    Armature -->|"jointList[1]"| Spine
    Armature -->|"jointList[2]"| LeftArm
    Armature -->|"jointList[3]"| RightArm
    
    Root -->|"children"| Spine
    Spine -->|"children"| LeftArm
    Spine -->|"children"| RightArm
    
    Root -->|"localTransform"| RootLocal["Transform\n(relative to model)"]
    Spine -->|"localTransform"| SpineLocal["Transform\n(relative to parent)"]
    
    Spine -->|"getModelTransform()"| SpineModel["Transform\n(in model space)"]
```

**Diagram: Armature and Joint Hierarchy**

**Armature** ([jme3-core/src/main/java/com/jme3/anim/Armature.java:47-354]()):
- `jointList[]` - Flat array of all joints (indexed by joint ID)
- `rootJoints[]` - Root joints (no parent)
- `skinningMatrixes[]` - Computed skinning matrices
- `modelTransformClass` - Implementation strategy for transform accumulation

**Joint** ([jme3-core/src/main/java/com/jme3/anim/Joint.java:49-520]()):
- `name` - Joint identifier
- `id` - Index in armature's joint list
- `parent` - Parent joint (null for roots)
- `children` - Child joints
- `localTransform` - Transform relative to parent
- `initialTransform` - Transform when model was loaded
- `inverseModelBindMatrix` - For computing skinning transform
- `jointModelTransform` - Accumulated model-space transform

Sources: [jme3-core/src/main/java/com/jme3/anim/Armature.java:47-354](), [jme3-core/src/main/java/com/jme3/anim/Joint.java:49-520]()

### Joint Transform Accumulation

Joints need to accumulate their local transforms with their parents' to produce model-space transforms. Two strategies are available:

```mermaid
graph TB
    JointModelTransform["JointModelTransform\n(interface)"]
    
    Separate["SeparateJointModelTransform\nstores: Transform\n(default strategy)"]
    Matrix["MatrixJointModelTransform\nstores: Matrix4f"]
    
    JointModelTransform -->|"implements"| Separate
    JointModelTransform -->|"implements"| Matrix
    
    Separate -->|"Issue"| NonUniform1["Cannot handle\nnon-uniform scale correctly"]
    Matrix -->|"Advantage"| NonUniform2["Handles\nnon-uniform scale correctly"]
```

**Diagram: Joint Model Transform Strategies**

| Strategy | Storage | Non-Uniform Scale | Use Case |
|---|---|---|---|
| `SeparateJointModelTransform` | `Transform` | ❌ Incorrect | Default, legacy compatibility |
| `MatrixJointModelTransform` | `Matrix4f` | ✅ Correct | Models with non-uniform scale |

**Setting the strategy:**
```java
armature.setModelTransformClass(MatrixJointModelTransform.class);
```

Sources: [jme3-core/src/main/java/com/jme3/anim/SeparateJointModelTransform.java:1-44](), [jme3-core/src/main/java/com/jme3/anim/MatrixJointModelTransform.java:38-100](), [jme3-core/src/main/java/com/jme3/anim/util/JointModelTransform.java:32-67]()

### Joint Update Process

Each frame, the armature updates all joints:

```mermaid
sequenceDiagram
    participant AC as AnimComposer
    participant A as Armature
    participant J as Joint
    participant JMT as JointModelTransform
    
    AC->>AC: controlUpdate(tpf)
    Note over AC: Actions interpolate<br/>and modify joint.localTransform
    
    AC->>A: update()
    A->>J: update() (recursive)
    J->>JMT: updateModelTransform(localTransform, parent)
    Note over JMT: Combine with parent's<br/>model transform
    J->>J: updateAttachNode()
    Note over J: If has attachments
```

**Diagram: Joint Update Sequence**

The update flow:
1. `AnimComposer.controlUpdate()` runs actions which modify `joint.localTransform`
2. `Armature.update()` recursively updates all root joints
3. Each `Joint.update()` calls `jointModelTransform.updateModelTransform()` to accumulate transforms
4. Attached nodes (for attachments) are updated

Sources: [jme3-core/src/main/java/com/jme3/anim/Armature.java:98-103](), [jme3-core/src/main/java/com/jme3/anim/Joint.java:108-160]()

### Skinning Computation

The final skinning matrices are computed by combining:
1. Model-space transform of the animated joint
2. Inverse of the model-space transform at bind pose

```
skinningMatrix = jointModelTransform × inverseModelBindMatrix
```

This is done in `Armature.computeSkinningMatrices()` which is called by the `SkinningControl` before rendering. The resulting matrices are uploaded to the GPU where vertex shader applies them to mesh vertices.

Sources: [jme3-core/src/main/java/com/jme3/anim/Armature.java:259-269](), [jme3-core/src/main/java/com/jme3/anim/Joint.java:172-174]()

### SkinningControl

The `SkinningControl` is responsible for applying skeletal deformation to the mesh. It manages the computation of bone offset matrices and handles the switch between software and hardware skinning.

```mermaid
graph TD
    SkinningControl["SkinningControl\nextends AbstractControl"]
    Armature["Armature"]
    Geometry["Geometry (target mesh)"]
    
    SkinningControl -->|"references"| Armature
    SkinningControl -->|"targets"| Geometry
    
    subgraph Update Loop
        SkinningControl -- "controlUpdate(tpf)" --> Armature: "update()"
        SkinningControl -- "controlRender(rm, vp)" --> CheckHWSupport["Check Hardware Support"]
        CheckHWSupport -- "true" --> EnableHW["enableHardwareSkinning()"]
        CheckHWSupport -- "false" --> EnableSW["enableSoftwareSkinning()"]
        
        EnableHW --> SetMatParamsHW["Set Material Params (NumberOfBones, BoneMatrices)"]
        EnableHW --> PrepareMeshHW["Mesh.prepareForAnim(false)"]
        
        EnableSW --> SetMatParamsSW["Disable Material Params"]
        EnableSW --> PrepareMeshSW["Mesh.prepareForAnim(true)"]
        
        SkinningControl --> ComputeOffsets["Armature.computeSkinningMatrices()"]
        ComputeOffsets --> BoneOffsetMatrices["Matrix4f[] boneOffsetMatrices"]
        
        BoneOffsetMatrices -- "if HW enabled" --> UploadToGPU["Upload to GPU as uniform array"]
        BoneOffsetMatrices -- "if SW enabled" --> ApplyToMesh["Apply to Mesh (CPU)"]
    end
```

**Diagram: SkinningControl Workflow**

**Key Features:**
- **Hardware Skinning:** Preferred by default (`hwSkinningPreferred = true`). If supported by the GPU (tested via `testHardwareSupported()`), it uploads bone matrices to the shader. This is generally faster. [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:108-126]()
- **Software Skinning:** Used if hardware skinning is not preferred or not supported. The deformation is computed on the CPU and applied to the mesh's vertex buffers. [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:178-187]()
- **`MAX_BONES_HW_SKINNING_SUPPORT`**: A constant defining the maximum number of bones supported by common shaders for hardware skinning (255). If an armature exceeds this, software skinning is used. [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:86-87](), [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:190-193]()
- **`boneOffsetMatrices`**: An array of `Matrix4f` computed each frame, representing the transformation from bind pose to current animated pose for each joint. [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:128-131]()

Sources: [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:79-500]()

### Debugging Armatures

The `ArmatureDebugAppState` can be used to visualize armatures and joints in the scene.

```mermaid
graph TD
    ArmatureDebugAppState["ArmatureDebugAppState\nextends BaseAppState"]
    Application["Application"]
    InputManager["InputManager"]
    Camera["Camera"]
    RenderManager["RenderManager"]
    
    ArmatureDebugAppState -->|"initialize(app)"| InputManager: "registerInput()"
    ArmatureDebugAppState -->|"initialize(app)"| RenderManager: "createMainView()"
    ArmatureDebugAppState -->|"update(tpf)"| DebugNode: "updateLogicalState()"
    ArmatureDebugAppState -->|"render(rm)"| DebugNode: "updateGeometricState()"
    
    ArmatureDebugAppState -->|"addArmatureFrom(SkinningControl)"| ArmatureDebugger["ArmatureDebugger"]
    ArmatureDebugger --> ArmatureNode["ArmatureNode\n(debug geometry)"]
    ArmatureNode --> Joint["Joint"]
    
    InputManager -- "PICK_JOINT (Mouse Click)" --> ArmatureDebugAppState: "pickJoint(screenX, screenY)"
    InputManager -- "TOGGLE_JOINTS (F10)" --> ArmatureDebugAppState: "toggleDisplayNonDeformingJoints()"
```

**Diagram: ArmatureDebugAppState**

**Key Features:**
- **Visualization:** Renders joints as spheres and bones as lines, showing the armature structure. [jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureNode.java:112-122]()
- **Joint Picking:** Allows selecting individual joints by clicking on them, displaying their local and model transforms. [jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureDebugAppState.java:240-269]()
- **Non-Deforming Joints:** Can toggle the display of joints that do not influence mesh deformation. [jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureDebugAppState.java:85]()
- **Separate Viewport:** Uses its own `ViewPort` to render debug information on top of the main scene without interference. [jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureDebugAppState.java:109-111]()

Sources: [jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureDebugAppState.java:80-400](), [jme3-core/src/main/java/com/jme3/scene/debug/custom/ArmatureNode.java:62-300]()

## Morph Target Animation

Morph target animation (also called blend shapes or shape keys) deforms a mesh by interpolating between different vertex positions/normals/tangents.

### MorphTarget

`MorphTarget` stores delta (difference) values for vertex attributes:

```mermaid
graph LR
    MorphTarget["MorphTarget\nname='smile'"]
    
    PosBuffer["Position Buffer\nFloatBuffer (delta X,Y,Z)"]
    NormBuffer["Normal Buffer\nFloatBuffer (delta X,Y,Z)"]
    TanBuffer["Tangent Buffer\nFloatBuffer (delta X,Y,Z,W)"]
    
    MorphTarget -->|"buffers[Position]"| PosBuffer
    MorphTarget -->|"buffers[Normal]"| NormBuffer
    MorphTarget -->|"buffers[Tangent]"| TanBuffer
    
    BaseMesh["Base Mesh Vertices"] -->|"+ weight × delta"| Result["Morphed Vertices"]
    MorphTarget -->|"provides delta"| Result
```

**Diagram: MorphTarget Structure**

A `MorphTarget` contains:
- `name` - Optional identifier
- `buffers` - `EnumMap<VertexBuffer.Type, FloatBuffer>` storing deltas

The base mesh stores an array of `MorphTarget` instances and current weights.

Sources: [jme3-core/src/main/java/com/jme3/scene/mesh/MorphTarget.java:46-166]()

### MorphControl

`MorphControl` applies morph target animation during the render phase:

```mermaid
graph TB
    MorphControl["MorphControl"]
    
    Geom1["Geometry\nmesh with morph targets\nmorphState (weights)"]
    Geom2["Geometry\nmesh with morph targets"]
    
    MorphControl -->|"targets list"| Geom1
    MorphControl -->|"targets list"| Geom2
    
    MorphControl -->|"controlRender()"| Process["For each geometry:\n1. Read morphState weights\n2. Bind morph buffers to GPU slots\n3. Set MorphWeights material param"]
    
    Process -->|"GPU slots full?"| CPUMerge["Merge remaining targets\non CPU into fallback buffer"]
```

**Diagram: MorphControl Processing**

**Key behaviors:**
- Scans the sub-graph for geometries with morph targets
- Managers GPU morph buffer slots (limited to `MAX_MORPH_BUFFERS` = 14)
- If more targets than GPU slots, merges excess on CPU
- Sets `MorphWeights` material parameter
- Handles tangent approximation option

**GPU Slots:**
The control binds morph target buffers to `VertexBuffer.Type.MorphTarget0` through `MorphTarget9`. Each target can use up to 3 buffers (position, normal, tangent).

Sources: [jme3-core/src/main/java/com/jme3/anim/MorphControl.java:52-487]()

### Morph Track Playback

When a `MorphTrack` interpolates:
1. `getDataAtTime()` interpolates weights between keyframes
2. Resulting weights are written to `geometry.setMorphState(weights)`
3. `MorphControl` reads these weights during render and binds buffers
4. Geometry is marked dirty morph to trigger rebinding

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/ClipAction.java:86-91](), [jme3-core/src/main/java/com/jme3/anim/MorphControl.java:107-189]()

## Animation Masking

Animation masks allow actions to affect only specific parts of a model, enabling layered animations like walking with upper body waving.

### AnimationMask Interface

```java
public interface AnimationMask {
    boolean contains(Object target);
}
```

The mask is checked before applying transform updates. If `mask.contains(target)` returns false, the transform is skipped.

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimationMask.java:34-49]()

### ArmatureMask

`ArmatureMask` is the standard implementation for skeletal animation:

```mermaid
graph TB
    ArmatureMask["ArmatureMask"]
    BitSet["affectedJoints: BitSet"]
    
    ArmatureMask -->|"uses"| BitSet
    
    Joint0["Joint id=0"]
    Joint1["Joint id=1"]
    Joint2["Joint id=2"]
    
    BitSet -->|"bit 0: false"| Joint0
    BitSet -->|"bit 1: true"| Joint1
    BitSet -->|"bit 2: true"| Joint2
```

**Diagram: ArmatureMask with BitSet**

**Creation methods:**

| Method | Description |
|---|---|
| `createMask(armature, "jointName")` | Include joint and all descendants |
| `createMask(armature, "joint1", "joint2", ...)` | Include specific joints |
| `addBones(armature, ...)` | Add joints to existing mask |
| `addFromJoint(armature, "name")` | Add joint and descendants |
| `addAncestors(joint)` | Add joint and all ancestors |
| `removeJoints(armature, ...)` | Remove joints from mask |

**Example:**
```java
// Create mask for upper body (spine and children)
ArmatureMask upperBody = ArmatureMask.createMask(armature, "spine");

// Create mask for left arm only
ArmatureMask leftArm = ArmatureMask.createMask(armature, "shoulder.L");

// Remove the left hand from the mask
leftArm.removeJoints(armature, "hand.L");

// Use in a layer
composer.makeLayer("UpperBody", upperBody);
composer.setCurrentAction("Wave", "UpperBody");
```

Sources: [jme3-core/src/main/java/com/jme3/anim/ArmatureMask.java:42-227]()

## Frame Interpolation

Frame interpolation determines how animation data is sampled between keyframes.

### FrameInterpolator

`FrameInterpolator` handles interpolation of transform components:

```mermaid
graph TB
    FrameInterpolator["FrameInterpolator"]
    
    TimeInterp["timeInterpolator:\nAnimInterpolator&lt;Float&gt;"]
    TransInterp["translationInterpolator:\nLinearVec3f"]
    RotInterp["rotationInterpolator:\nNLerp"]
    ScaleInterp["scaleInterpolator:\nLinearVec3f"]
    
    FrameInterpolator -->|"optional"| TimeInterp
    FrameInterpolator -->|"default"| TransInterp
    FrameInterpolator -->|"default"| RotInterp
    FrameInterpolator -->|"default"| ScaleInterp
```

**Diagram: FrameInterpolator Components**

**Default interpolators:**
- Translation: Linear interpolation
- Rotation: Normalized Linear interpolation (NLerp)
- Scale: Linear interpolation
- Time: None (identity)

Custom interpolators can be set per-track with `track.setFrameInterpolator()`.

Sources: [jme3-core/src/main/java/com/jme3/anim/interpolator/FrameInterpolator.java:40-120]()

### AnimInterpolator Types

The `AnimInterpolators` class provides several implementations:

| Interpolator | Use Case |
|---|---|
| `LinearVec3f` | Linear interpolation for vectors |
| `LinearFloat` | Linear interpolation for scalars |
| `NLerp` | Fast normalized linear quaternion interpolation |
| `SLerp` | Smooth spherical linear quaternion interpolation |
| `CatmullRomVec3f` | Smooth spline interpolation for positions |
| `CatmullRomFloat` | Smooth spline interpolation for scalars |

Sources: [jme3-core/src/main/java/com/jme3/anim/interpolator/AnimInterpolators.java:40-168]()

## Animation System Integration

### Complete Animation Pipeline

```mermaid
graph TB
    Load["Load glTF Model"]
    GltfLoader["GltfLoader"]
    
    Spatial["Spatial\n(scene graph node)"]
    Armature["Armature\n(joint hierarchy)"]
    AnimComposer["AnimComposer\n(animation controller)"]
    Clips["AnimClip collection"]
    
    Update["Application Loop:\nsimpleUpdate(tpf)"]
    ComposerUpdate["AnimComposer.controlUpdate(tpf)"]
    LayerUpdate["AnimLayer.update(tpf)"]
    ActionInterpolate["Action.interpolate(t)"]
    TrackInterpolate["AnimTrack.getDataAtTime(t)"]
    
    JointUpdate["Joint.update()"]
    TransformAccum["Accumulate transforms"]
    
    Render["Render Phase"]
    SkinningControl["SkinningControl.controlRender()"]
    MorphControl["MorphControl.controlRender()"]
    
    ComputeMatrices["Armature.computeSkinningMatrices()"]
    UploadGPU["Upload to GPU"]
    
    Load --> GltfLoader
    GltfLoader --> Spatial
    GltfLoader --> Armature
    GltfLoader --> AnimComposer
    GltfLoader --> Clips
    
    Spatial -->|"has control"| AnimComposer
    Spatial -->|"has control"| SkinningControl
    Spatial -->|"has control"| MorphControl
    
    AnimComposer -->|"contains"| Clips
    Armature -->|"referenced by"| SkinningControl
    
    Update --> ComposerUpdate
    ComposerUpdate --> LayerUpdate
    LayerUpdate --> ActionInterpolate
    ActionInterpolate --> TrackInterpolate
    TrackInterpolate -->|"modifies"| JointUpdate
    
    JointUpdate --> TransformAccum
    
    Render --> SkinningControl
    Render --> MorphControl
    
    SkinningControl --> ComputeMatrices
    ComputeMatrices --> UploadGPU
    
    MorphControl --> UploadGPU
```

**Diagram: Complete Animation Pipeline**

### Per-Frame Update Sequence

1. **Update Phase** (`SimpleApplication.simpleUpdate()`):
   - `AnimComposer.controlUpdate(tpf)` is called [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:403-408]()
   - Each `AnimLayer.update()` advances time and interpolates current action [jme3-core/src/main/java/com/jme3/anim/AnimLayer.java:250-286]()
   - Actions interpolate their tracks
   - Tracks modify `Joint.localTransform` or `Geometry.morphState`
   - `Armature.update()` accumulates joint transforms recursively [jme3-core/src/main/java/com/jme3/anim/Armature.java:98-103]()

2. **Render Phase** (`RenderManager`):
   - `SkinningControl.controlRender()` computes skinning matrices [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:260-263]()
   - `MorphControl.controlRender()` binds morph buffers [jme3-core/src/main/java/com/jme3/anim/MorphControl.java:200-203]()
   - Shader uniforms and vertex attributes are updated
   - Geometry is rendered with animation applied

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:403-408](), [jme3-core/src/main/java/com/jme3/anim/AnimLayer.java:250-286](), [jme3-core/src/main/java/com/jme3/anim/SkinningControl.java:260-263](), [jme3-core/src/main/java/com/jme3/anim/MorphControl.java:200-203]()

## Advanced Topics

### Action Speed and Direction

Actions support variable playback speed and direction:

```java
Action action = composer.makeAction("Walk");

// Play at double speed
action.setSpeed(2.0);

// Play in reverse
action.setSpeed(-1.0);

// Pause
action.setSpeed(0.0);
```

Speed is applied hierarchically: `effectiveSpeed = action.speed × layer.globalSpeed × composer.globalSpeed`

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/action/Action.java:114-137](), [jme3-core/src/main/java/com/jme3/anim/AnimLayer.java:258-266]()

### Custom Tweens

Custom animations can be created using the `Tween` interface:

```java
public class MyTween implements Tween {
    @Override
    public double getLength() {
        return 2.0; // 2 seconds
    }
    
    @Override
    public boolean interpolate(double t) {
        // Custom animation logic here
        // t ranges from 0 to getLength()
        return t < getLength();
    }
}

// Use in a BaseAction
BaseAction action = new BaseAction(new MyTween());
```

Sources: [jme3-core/src/main/java/com/jme3/anim/tween/Tween.java:34-68](), [jme3-core/src/main/java/com/jme3/anim/tween/AbstractTween.java:37-121]()

### Cloning and Serialization

All animation components support JME's cloning and J3O serialization:

- `AnimComposer`, `AnimClip`, `AnimTrack` implement `Savable` and `JmeCloneable`
- Cloning creates deep copies suitable for instancing models
- Serialization allows saving animated models to J3O files

```java
// Clone an animated model
Spatial clone = model.clone();
AnimComposer cloneComposer = clone.getControl(AnimComposer.class);
// Clone has independent animation state

// Save to J3O
BinaryExporter.getInstance().save(model, new File("model.j3o"));
```

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java:489-532](), [jme3-core/src/main/java/com/jme3/anim/AnimClip.java:110-139]()

## Legacy Animation System

jMonkeyEngine includes a legacy animation system that is still supported but is generally superseded by the modern `AnimComposer` system. The legacy system uses `AnimControl` for animation playback and `SkeletonControl` for skeletal deformation.

### AnimControl

`AnimControl` is the legacy counterpart to `AnimComposer`. It manages `Animation` objects (legacy animation clips) and provides basic playback functionality.

```mermaid
graph TD
    AnimControl["AnimControl\nextends AbstractControl"]
    Spatial["Spatial"]
    Animation["Animation\n(legacy clip)"]
    AnimChannel["AnimChannel\n(playback channel)"]
    
    Spatial -->|"addControl()"| AnimControl
    AnimControl -->|"animations map"| Animation
    AnimControl -->|"channels list"| AnimChannel
    
    AnimChannel -->|"plays"| Animation
    AnimChannel -->|"updates"| Bone["Bone\n(legacy joint)"]
```

**Diagram: Legacy AnimControl**

**Key Differences from `AnimComposer`:**
- **`Animation` vs `AnimClip`**: `AnimControl` uses `Animation` objects, which contain `BoneTrack` and `SpatialTrack` instances. `AnimComposer` uses `AnimClip` with `TransformTrack` and `MorphTrack`.
- **`AnimChannel` vs `AnimLayer`**: `AnimControl` uses `AnimChannel` for playback, which is similar to `AnimLayer` but with fewer advanced blending features.
- **Blending**: `AnimControl` supports basic cross-fading between animations on a single channel. `AnimComposer` offers more sophisticated blending via `BlendAction` and `BlendSpace`.
- **Masking**: `AnimControl` has limited masking capabilities. `AnimComposer` provides flexible `AnimationMask` implementations like `ArmatureMask`.

Sources: [jme3-core/src/main/java/com/jme3/animation/AnimControl.java:60-1000]()

### SkeletonControl and Bones

`SkeletonControl` is the legacy control for skeletal animation, working with `Skeleton` and `Bone` objects. It is deprecated in favor of `SkinningControl`.

```mermaid
graph TD
    SkeletonControl["SkeletonControl\nextends AbstractControl\n@Deprecated"]
    Skeleton["Skeleton\n(legacy armature)"]
    Bone["Bone\n(legacy joint)"]
    Geometry["Geometry (target mesh)"]
    
    SkeletonControl -->|"references"| Skeleton
    SkeletonControl -->|"targets"| Geometry
    Skeleton -->|"bones array"| Bone
    
    subgraph Legacy Update Loop
        SkeletonControl -- "controlUpdate(tpf)" --> Skeleton: "updateWorldVectors()"
        SkeletonControl -- "controlRender(rm, vp)" --> CheckHWSupportLegacy["Check Hardware Support"]
        CheckHWSupportLegacy -- "true" --> EnableHWLegacy["switchToHardware()"]
        CheckHWSupportLegacy -- "false" --> EnableSWLegacy["switchToSoftware()"]
        
        EnableHWLegacy --> SetMatParamsHWLegacy["Set Material Params (NumberOfBones, BoneMatrices)"]
        EnableHWLegacy --> PrepareMeshHWLegacy["Mesh.prepareForAnim(false)"]
        
        EnableSWLegacy --> SetMatParamsSWLegacy["Disable Material Params"]
        EnableSWLegacy --> PrepareMeshSWLegacy["Mesh.prepareForAnim(true)"]
        
        SkeletonControl --> ComputeOffsetsLegacy["Compute bone offset matrices"]
        ComputeOffsetsLegacy --> BoneOffsetMatricesLegacy["Matrix4f[] offsetMatrices"]
        
        BoneOffsetMatricesLegacy -- "if HW enabled" --> UploadToGPULegacy["Upload to GPU as uniform array"]
        BoneOffsetMatricesLegacy -- "if SW enabled" --> ApplyToMeshLegacy["Apply to Mesh (CPU)"]
    end
```

**Diagram: Legacy SkeletonControl Workflow**

**Key Differences from `SkinningControl`:**
- **`Skeleton` vs `Armature`**: `SkeletonControl` uses `Skeleton` objects, which contain `Bone` objects. `SkinningControl` uses `Armature` with `Joint` objects.
- **`Bone` vs `Joint`**: `Bone` is the legacy representation of a joint. It has similar properties but lacks the `JointModelTransform` abstraction for handling non-uniform scaling. [jme3-core/src/main/java/com/jme3/animation/Bone.java:72]()
- **Deprecation**: `SkeletonControl` is explicitly marked as `@Deprecated` and users are encouraged to use `SkinningControl` instead. [jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java:62]()
- **Migration**: The `AnimMigrationUtils` class provides utilities to convert legacy animation data to the modern system. [jme3-examples/src/main/java/jme3test/model/anim/TestAnimMigration.java:84]()

Sources: [jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java:62-600](), [jme3-core/src/main/java/com/jme3/animation/Bone.java:72-1000](), [jme3-examples/src/main/java/jme3test/model/anim/TestAnimMigration.java:84]()

---

# Page: Application Framework

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java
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
- jme3-examples/src/main/java/jme3test/app/TestAppStateLifeCycle.java
- jme3-examples/src/main/java/jme3test/app/TestEnqueueRunnable.java
- jme3-examples/src/main/java/jme3test/app/TestReleaseDirectMemory.java
- jme3-examples/src/main/java/jme3test/awt/TestAwtPanels.java
- jme3-examples/src/main/java/jme3test/input/TestChaseCameraAppState.java
- jme3-networking/src/main/java/com/jme3/network/base/protocol/GreedyMessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/protocol/LazyMessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java
- jme3-terrain/src/main/java/com/jme3/terrain/Terrain.java

</details>



This page provides a comprehensive guide to the core application framework in jMonkeyEngine 3 (jME3). It covers the `Application` and `SimpleApplication` base classes, the `AppStateManager` for managing game states, the lifecycle of `AppState` objects, profiling tools, and the `SceneGraphThreadWarden` for thread safety. Understanding these components is crucial for structuring jME3 applications effectively and managing various game states.

## Application and SimpleApplication

The `Application` interface [jme3-core/src/main/java/com/jme3/app/Application.java:54-54]() defines the fundamental capabilities of a jME3 application. It provides access to core engine components such as the `AssetManager`, `InputManager`, `AppStateManager`, `RenderManager`, `Renderer`, `AudioRenderer`, `Listener`, `JmeContext`, and `Camera`.

The `LegacyApplication` class (which `SimpleApplication` extends) provides a concrete implementation of the `Application` interface, handling the main game loop, context management, and basic setup.

The `SimpleApplication` class [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:60-87]() is the recommended starting point for most jME3 applications. It extends `LegacyApplication` and provides a streamlined setup with several default `AppState` instances attached:
*   `StatsAppState`: Displays real-time frames-per-second (FPS) and performance statistics. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:66-67]()
*   `FlyCamAppState`: Provides a convenient first-person fly-by camera controller. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:68-69]()
*   `AudioListenerState`: Manages the audio listener for 3D sound. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:70-70]()
*   `DebugKeysAppState`: Enables debug functionalities like displaying camera position and memory usage. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:71-72]()
*   `ConstantVerifierState`: A utility state for verifying constant values, primarily for internal engine debugging. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:73-73]()

Applications extending `SimpleApplication` must implement the `simpleInitApp()` method [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:171-171]() to set up their initial scene and game logic. The `simpleUpdate()` method [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:176-176]() is called once per frame for game logic updates.

`SimpleApplication` also provides default key bindings:
*   **Esc**: Closes and exits the application. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:113-114]()
*   **F5**: Toggles the visibility of the statistics view. [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:116-119]()
*   **C**: Prints the current camera position and rotation to the console. [jme3-core/src/main/java/com/jme3/app/DebugKeysAppState.java:100-100]()
*   **M**: Prints memory usage statistics to the console. [jme3-core/src/main/java/com/jme3/app/DebugKeysAppState.java:101-101]()

### Application Initialization Flow

The `start()` method [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:150-169]() in `SimpleApplication` handles the initial setup, including loading `AppSettings` and optionally displaying a settings dialog. The `initialize()` method [jme3-core/src/main/java/com/jme3/app/LegacyApplication.java:200-200]() (from `LegacyApplication`) then proceeds to initialize various engine components and attach the default `AppState` instances.

```mermaid
graph TD
    A[Application.start()] --> B{Settings not set?};
    B -- Yes --> C[Create default AppSettings];
    B -- No --> D[Use existing AppSettings];
    C --> E{Show settings dialog?};
    D --> E;
    E -- Yes --> F[JmeSystem.showSettingsDialog()];
    F -- User cancels --> G[Return];
    F -- User accepts --> H[Set AppSettings];
    E -- No --> H;
    H --> I[LegacyApplication.start()];
    I --> J[Initialize Context];
    J --> K[Initialize Renderer, AssetManager, InputManager, etc.];
    K --> L[Initialize AppStateManager];
    L --> M[Attach default AppStates (StatsAppState, FlyCamAppState, etc.)];
    M --> N[Call simpleInitApp()];
    N --> O[Start main loop];
```
**Figure 1: SimpleApplication Initialization Flow**
Sources: [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:150-169](), [jme3-core/src/main/java/com/jme3/app/LegacyApplication.java:200-200]()

Sources: [jme3-core/src/main/java/com/jme3/app/Application.java:54-54](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:60-87](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:171-171](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:176-176](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:113-114](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:116-119](), [jme3-core/src/main/java/com/jme3/app/DebugKeysAppState.java:100-100](), [jme3-core/src/main/java/com/jme3/app/DebugKeysAppState.java:101-101](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:150-169](), [jme3-core/src/main/java/com/jme3/app/LegacyApplication.java:200-200]()

## AppStateManager and AppState Lifecycle

The `AppStateManager` [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:41-41]() is a central component for managing game states. It holds a list of `AppState` objects and orchestrates their lifecycle, including initialization, updates, rendering, and cleanup.

An `AppState` [jme3-core/src/main/java/com/jme3/app/state/AppState.java:32-32]() represents a distinct state or module of an application, such as a main menu, game level, or pause screen. By encapsulating logic within `AppState`s, developers can create modular and reusable game components.

The lifecycle of an `AppState` is managed by the `AppStateManager` and involves several key methods:

1.  **`stateAttached(AppStateManager stateManager)`**: Called when the `AppState` is attached to the `AppStateManager`. This happens on the thread where `attach()` [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:139-153]() was called.
2.  **`initialize(AppStateManager stateManager, Application app)`**: Called once on the render thread at the beginning of the next `AppStateManager.update()` after attachment. This is where resources that need to exist for the entire duration of the state's attachment should be loaded.
3.  **`update(float tpf)`**: Called once per frame for game logic updates.
4.  **`render(RenderManager rm)`**: Called once per frame for rendering logic.
5.  **`postRender()`**: Called after all rendering is complete for the frame.
6.  **`stateDetached(AppStateManager stateManager)`**: Called when the `AppState` is detached from the `AppStateManager`. This happens on the thread where `detach()` [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:183-197]() was called. It's important to note that this might not be the render thread, so direct scene graph modifications should be avoided here.
7.  **`cleanup()`**: Called once on the render thread at the beginning of the next update after the state has been detached or when the application is terminating. This is where resources loaded in `initialize()` should be released.

The `BaseAppState` [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72-72]() class provides a more convenient base for `AppState` implementations, offering `onEnable()` [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:108-108]() and `onDisable()` [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:115-115]() methods that are called when the state's enabled status changes, in addition to the standard lifecycle methods.

```mermaid
graph TD
    A[AppState.attach(state)] --> B{stateAttached()};
    B --> C{Next AppStateManager.update()};
    C --> D[initialize() on render thread];
    D --> E{Loop: update(), render(), postRender()};
    E -- AppState.detach(state) --> F{stateDetached()};
    F --> G{Next AppStateManager.update()};
    G --> H[cleanup() on render thread];
    H --> I[State removed];
```
**Figure 2: AppState Lifecycle**
Sources: [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:41-41](), [jme3-core/src/main/java/com/jme3/app/state/AppState.java:32-32](), [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:139-153](), [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:183-197](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72-72](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:108-108](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:115-115]()

Sources: [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:41-41](), [jme3-core/src/main/java/com/jme3/app/state/AppState.java:32-32](), [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:139-153](), [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:183-197](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:72-72](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:108-108](), [jme3-core/src/main/java/com/jme3/app/state/BaseAppState.java:115-115]()

## Profiling

jME3 provides tools for profiling application performance, both at a high level (FPS, basic stats) and in detail (CPU/GPU timings for various engine steps).

### StatsAppState and StatsView

The `StatsAppState` [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52-52]() is a default `AppState` in `SimpleApplication` that displays basic performance statistics on the screen. It uses a `StatsView` [jme3-core/src/main/java/com/jme3/app/StatsView.java:62-62]() to render information retrieved from the `Renderer`'s `Statistics` object.

`StatsAppState` displays:
*   Frames per second (FPS) [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:178-178]()
*   Detailed rendering statistics (e.g., number of triangles, batches, textures, shaders) via `StatsView` [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:191-199]()

Users can toggle the visibility of these statistics using the **F5** key [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:116-119]().

### Detailed Profiling

For more in-depth performance analysis, jME3 offers the `AppProfiler` interface [jme3-core/src/main/java/com/jme3/app/Application.java:197-197]() and its implementations: `BasicProfiler` and `DetailedProfiler`.

The `DetailedProfilerState` [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53-53]() is an `AppState` that integrates the `DetailedProfiler` [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45-45]() into the application. When enabled, it provides a real-time hierarchical view of CPU and GPU timings for various engine steps, including application updates, viewport rendering, and scene processor execution.

Key features of `DetailedProfilerState`:
*   **Hierarchical View**: Shows timings for `AppStep`, `VpStep`, and `SpStep` events, allowing drill-down into specific parts of the frame. [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:73-76](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:154-177](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:181-189]()
*   **CPU and GPU Timings**: Measures both CPU execution time and GPU rendering time for profiled steps. [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:83-84](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:90-98]()
*   **Toggle Key**: Activated by default with **F6** [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:157-157]().
*   **Interactive UI**: Allows users to click on entries to view more details and hide insignificant stats. [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:158-158]()

To use detailed profiling, attach `DetailedProfilerState` to your `AppStateManager`:
```java
stateManager.attach(new DetailedProfilerState());
```

```mermaid
graph TD
    A[Application] --> B[AppStateManager];
    B --> C[StatsAppState];
    C --> D[StatsView];
    D --> E[Renderer.getStatistics()];
    E --> F[Display FPS & Basic Stats];

    B --> G[DetailedProfilerState];
    G --> H[DetailedProfiler];
    H --> I[AppProfiler Interface];
    I --> J[AppStep Events];
    I --> K[VpStep Events];
    I --> L[SpStep Events];
    J --> M[CPU Timings];
    K --> M;
    L --> M;
    K --> N[GPU Timings];
    L --> N;
    M --> O[Hierarchical Profiling Data];
    N --> O;
    O --> P[Display Detailed Profiling UI];

    subgraph User Interaction
        F -- F5 --> F;
        P -- F6 --> P;
        P -- Mouse Click --> P;
    end
```
**Figure 3: Profiling System Overview**
Sources: [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52-52](), [jme3-core/src/main/java/com/jme3/app/StatsView.java:62-62](), [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:178-178](), [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:191-199](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:116-119](), [jme3-core/src/main/java/com/jme3/app/Application.java:197-197](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53-53](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45-45](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:73-76](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:154-177](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:181-189](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:157-157](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:158-158]()

Sources: [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:52-52](), [jme3-core/src/main/java/com/jme3/app/StatsView.java:62-62](), [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:178-178](), [jme3-core/src/main/java/com/jme3/app/StatsAppState.java:191-199](), [jme3-core/src/main/java/com/jme3/app/SimpleApplication.java:116-119](), [jme3-core/src/main/java/com/jme3/app/Application.java:197-197](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:53-53](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:45-45](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:73-76](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:154-177](), [jme3-core/src/main/java/com/jme3/app/DetailedProfiler.java:181-189](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:157-157](), [jme3-core/src/main/java/com/jme3/app/DetailedProfilerState.java:158-158]()

## SceneGraphThreadWarden

The `SceneGraphThreadWarden` [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-21]() is a utility class designed to enforce thread safety when modifying the scene graph. In jME3, scene graph mutations (e.g., attaching/detaching `Spatial`s, modifying local transforms) are generally expected to occur only on the main render thread. The `SceneGraphThreadWarden` helps detect violations of this rule, preventing potential concurrency issues and crashes.

### How it Works

The `SceneGraphThreadWarden` operates by tracking which `Spatial` objects are "main thread reserved." A `Spatial` becomes reserved if it is part of a scene graph whose root node has been explicitly set up with the warden.

1.  **Setup**: The `setup(Node rootNode)` method [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:46-57]() marks a given `rootNode` and all its descendants as reserved for the current thread (typically the main render thread).
2.  **Mutation Checks**: When a `Spatial` is modified (e.g., `attachChild()`, `detachChild()`), the warden checks if the `Spatial` or its parent is reserved. If it is, and the modification is attempted from a different thread, an `IllegalThreadSceneGraphMutation` [jme3-core/src/main/java/com/jme3/scene/threadwarden/IllegalThreadSceneGraphMutation.java:21-21]() is thrown. [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:134-148]()
3.  **Update Requirement**: The `updateRequirement(Spatial spatial, Node newParent)` method [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:96-117]() is called internally when a `Spatial`'s parent changes. It updates the thread restriction status for the `Spatial` and its subtree.
4.  **Disabling Checks**: The warden's checks are only active if `THREAD_WARDEN_ENABLED` is `true` and Java assertions are enabled (`-ea` JVM argument). [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:29-30](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:130-130]() Checks can be explicitly disabled using `disableChecks()` [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:65-67]() or the `-Dnothreadwarden=true` JVM argument.

### Use Cases and Best Practices

*   **Main Thread Operations**: All modifications to `Spatial`s that are part of the active scene graph (attached to `rootNode` or `guiNode`) should be performed on the main render thread.
*   **Background Loading/Processing**: If you need to load or process `Spatial`s on a background thread, ensure they are not attached to the main scene graph until they are fully prepared. Once ready, attach them on the main thread.
*   **`App.enqueue(Callable)`**: For operations that must happen on the main render thread but are initiated from another thread, use `Application.enqueue(Callable)` [jme3-core/src/main/java/com/jme3/app/Application.java:210-210](). This queues the `Callable` to be executed during the next update cycle on the main thread.

```mermaid
graph TD
    A[Main Render Thread] --> B{SceneGraphThreadWarden.setup(rootNode)};
    B --> C[rootNode and children marked as "main thread reserved"];

    D[Background Thread] --> E{Modify Spatial X};
    E --> F{Is Spatial X or its parent "main thread reserved"?};
    F -- Yes --> G{Is current thread the "main thread"?};
    G -- No --> H[Throw IllegalThreadSceneGraphMutation];
    G -- Yes --> I[Allow modification];
    F -- No --> I;

    J[Application.enqueue(Callable)] --> A;
    A --> K[Execute Callable on Main Thread];
    K --> I;
```
**Figure 4: SceneGraphThreadWarden Operation**
Sources: [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-21](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:46-57](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/IllegalThreadSceneGraphMutation.java:21-21](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:134-148](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:96-117](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:29-30](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:130-130](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:65-67](), [jme3-core/src/main/java/com/jme3/app/Application.java:210-210]()

Sources: [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:21-21](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:46-57](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/IllegalThreadSceneGraphMutation.java:21-21](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:134-148](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:96-117](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:29-30](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:130-130](), [jme3-core/src/main/java/com/jme3/scene/threadwarden/SceneGraphThreadWarden.java:65-67](), [jme3-core/src/main/java/com/jme3/app/Application.java:210-210]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/app/AndroidHarnessFragment.java
- jme3-core/src/main/java/com/jme3/input/CameraInput.java
- jme3-core/src/main/java/com/jme3/input/ChaseCamera.java
- jme3-core/src/main/java/com/jme3/input/FlyByCamera.java
- jme3-core/src/main/java/com/jme3/input/InputManager.java
- jme3-core/src/main/java/com/jme3/input/JoystickConnectionListener.java
- jme3-core/src/main/java/com/jme3/post/Filter.java
- jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java
- jme3-core/src/main/java/com/jme3/post/HDRRenderer.java
- jme3-core/src/main/java/com/jme3/post/SceneProcessor.java
- jme3-core/src/main/java/com/jme3/renderer/Camera.java
- jme3-core/src/main/java/com/jme3/renderer/RenderManager.java
- jme3-core/src/main/java/com/jme3/renderer/ViewPort.java
- jme3-core/src/main/java/com/jme3/scene/VertexBuffer.java
- jme3-core/src/main/java/com/jme3/system/SystemListener.java
- jme3-core/src/main/java/com/jme3/texture/FrameBuffer.java
- jme3-core/src/test/java/com/jme3/post/FilterPostProcessorTest.java
- jme3-examples/src/main/java/jme3test/input/TestIssue1692.java
- jme3-examples/src/main/java/jme3test/renderer/TestAspectFov.java
- jme3-examples/src/main/java/jme3test/renderer/TestAspectRatio.java
- jme3-examples/src/main/java/jme3test/renderer/TestSplitScreen.java
- jme3-lwjgl/src/main/java/com/jme3/input/lwjgl/LwjglMouseInput.java

</details>



The jMonkeyEngine rendering pipeline transforms 3D scene graphs into 2D images on the screen. This overview page describes the architecture and rendering flow. Detailed information about specific subsystems can be found in:
- **[OpenGL Rendering](#3.1)** - Low-level renderer implementation, state management, and platform abstraction
- **[Render Manager](#3.2)** - High-level orchestration, viewports, and scene processors  
- **[Lighting and PBR](#3.3)** - Physically-based rendering and light probe system
- **[Shadow System](#3.4)** - Shadow mapping techniques and renderers
- **[Post-Processing](#3.5)** - Filter pipeline and screen-space effects
- **[Terrain Rendering](#3.6)** - Terrain generation and rendering

## Overview

The rendering pipeline operates in distinct layers, each with specific responsibilities:

**Rendering Pipeline Layers:**

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| Application Layer | `SimpleApplication`, `AppStateManager` | Frame updates, scene management |
| Render Management | `RenderManager`, `ViewPort`, `SceneProcessor` | Viewport orchestration, render passes |
| Queue & Sorting | `RenderQueue`, `GeometryList` | Bucket sorting, geometry batching |
| Material System | `Material`, `MaterialDef`, `Technique` | Shader selection, parameter binding |
| Renderer Abstraction | `Renderer` interface, `GLRenderer` | Platform-agnostic rendering API |
| OpenGL Interface | `GL`, `GL2`, `GL3`, `GL4` | OpenGL version abstraction |
| Platform Implementation | `LwjglGL`, `AndroidGL`, `IosGL` | Platform-specific OpenGL binding |

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:79-126]()

## Architecture

The rendering architecture is layered to separate concerns and provide flexibility:

**Rendering Pipeline Architecture**

```mermaid
graph TB
    subgraph Application["Application Layer"]
        App["SimpleApplication"]
        StateManager["AppStateManager"]
    end
    
    subgraph Management["Render Management Layer"]
        RM["RenderManager"]
        VP["ViewPort[]<br/>(preViewPorts, viewPorts, postViewPorts)"]
        SP["SceneProcessor[]"]
    end
    
    subgraph Queue["Queue & Sorting Layer"]
        RQ["RenderQueue"]
        GL["GeometryList"]
        Buckets["Buckets<br/>(Opaque, Transparent, etc)"]
    end
    
    subgraph Material["Material Resolution Layer"]
        Mat["Material"]
        MatDef["MaterialDef"]
        Tech["Technique"]
        Shader["Shader"]
    end
    
    subgraph RendererAbstraction["Renderer Abstraction"]
        RendererIf["Renderer (interface)"]
        GLRenderer["GLRenderer"]
        RenderContext["RenderContext"]
    end
    
    subgraph GLAbstraction["OpenGL Interface"]
        GL["GL"]
        GL2["GL2"]
        GL3["GL3"]
        GL4["GL4"]
        GLExt["GLExt"]
        GLFbo["GLFbo"]
    end
    
    subgraph Platform["Platform Implementation"]
        LwjglGL["LwjglGL"]
        AndroidGL["AndroidGL"]
        IosGL["IosGL"]
    end
    
    App --> RM
    StateManager --> SP
    RM --> VP
    VP --> SP
    RM --> RQ
    RQ --> GL
    GL --> Buckets
    GL --> Mat
    Mat --> MatDef
    MatDef --> Tech
    Tech --> Shader
    RM --> RendererIf
    GLRenderer -.implements.- RendererIf
    GLRenderer --> RenderContext
    GLRenderer --> GL
    GLRenderer --> GL2
    GLRenderer --> GL3
    GLRenderer --> GL4
    GLRenderer --> GLExt
    GLRenderer --> GLFbo
    GL -.implemented by.- LwjglGL
    GL -.implemented by.- AndroidGL
    GL -.implemented by.- IosGL
    GL2 -.implemented by.- LwjglGL
    GL3 -.implemented by.- LwjglGL
    GL4 -.implemented by.- LwjglGL
```

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:85-126]()

### Key Components

**RenderManager**

The `RenderManager` class orchestrates the rendering process. It manages three lists of viewports (pre, main, and post) and coordinates scene processors. For details, see [Render Manager](#3.2).

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:85-126]()

**GLRenderer**

The `GLRenderer` class implements the `Renderer` interface and provides the bridge to OpenGL. It handles:
- Capability detection and adaptation to hardware features
- State management through `RenderContext` to minimize redundant OpenGL calls  
- Resource management for textures, shaders, vertex buffers, and framebuffers
- Execution of draw calls via platform-specific `GL` implementations

For details, see [OpenGL Rendering](#3.1).

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:139-147]()

**RenderContext**

The `RenderContext` class tracks the current OpenGL state to avoid redundant state changes. It maintains:
- Current shader, texture bindings (up to 16 units)
- Blend mode, face culling, depth test/write settings
- Bound framebuffer and vertex buffers
- Polygon offset, stencil, and other render state

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:111-112]()

## Rendering Flow

The rendering process flows through multiple stages each frame:

**Frame Rendering Sequence**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RM as "RenderManager"
    participant VP as "ViewPort"
    participant RQ as "RenderQueue"
    participant SP as "SceneProcessor"
    participant Renderer as "GLRenderer"
    participant GL as "GL/GL2/GL3/GL4"

    App->>RM: "render()"
    
    Note over RM: "Process preViewPorts[]"
    loop "for each preViewPort"
        RM->>VP: "renderViewPort()"
        VP->>RQ: "renderQueue()"
        RQ->>RM: "renderGeometryList()"
        loop "for each Geometry"
            RM->>Renderer: "renderGeometry(geom)"
            Renderer->>GL: "glDrawElements()"
        end
        VP->>SP: "postQueue()"
        VP->>SP: "postFrame()"
    end
    
    Note over RM: "Process viewPorts[]"
    loop "for each mainViewPort"
        RM->>VP: "renderViewPort()"
        Note over VP,RQ: "Same as above"
    end
    
    Note over RM: "Process postViewPorts[]"
    loop "for each postViewPort"
        RM->>VP: "renderViewPort()"
        Note over VP,RQ: "Same as above"
    end
```

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:486-527]()

### Rendering Stages

**1. Viewport Setup**

For each `ViewPort`, the `RenderManager`:
- Sets the camera frustum and viewport rectangle
- Binds the output `FrameBuffer` (or null for main screen)
- Clears color/depth/stencil buffers if requested

Sources:
[jme3-core/src/main/java/com/jme3/renderer/ViewPort.java:41-42]()
[jme3-core/src/main/java/com/jme3/texture/FrameBuffer.java:41-42]()
[jme3-core/src/main/java/com/jme3/renderer/ViewPort.java:108-116]()

**2. Scene Processing (Pre-Queue)**

`SceneProcessor` instances attached to the viewport can execute pre-queue logic, such as shadow map rendering. For details, see [Shadow System](#3.4).

Sources:
[jme3-core/src/main/java/com/jme3/post/SceneProcessor.java:38-45]()

**3. Render Queue Processing**

Geometries are sorted into buckets and rendered in order:
- `Bucket.Inherit` - Inherits from parent
- `Bucket.Opaque` - Rendered front-to-back
- `Bucket.Sky` - Rendered with depth writes disabled
- `Bucket.Transparent` - Rendered back-to-front with alpha blending
- `Bucket.Translucent` - Same as Transparent
- `Bucket.Gui` - Rendered last for 2D overlays

Sources:
[jme3-core/src/main/java/com/jme3/renderer/queue/RenderQueue.java:59-70]()

**4. Material and Shader Binding**

For each geometry, the renderer:
- Selects the appropriate `Technique` from the `MaterialDef`
- Compiles and caches the `Shader` if needed
- Binds uniforms (world matrix, camera parameters, lights, material parameters)
- Applies the `RenderState` (blend mode, depth test, face culling, etc.)

For details, see [Material System](#2.3).

Sources:
[jme3-core/src/main/java/com/jme3/material/Material.java:41-42]()
[jme3-core/src/main/java/com/jme3/material/MaterialDef.java:39-40]()
[jme3-core/src/main/java/com/jme3/material/Technique.java:39-40]()
[jme3-core/src/main/java/com/jme3/shader/Shader.java:39-40]()
[jme3-core/src/main/java/com/jme3/material/RenderState.java:46-490]()

**5. Mesh Rendering**

The renderer uploads vertex data and issues draw calls:
- `GLRenderer.renderMesh()` binds vertex buffers and calls `glDrawElements()` or `glDrawArrays()`
- Instanced rendering uses `glDrawElementsInstanced()` when `VertexBuffer` instances are provided

Sources:
[jme3-core/src/main/java/com/jme3/scene/VertexBuffer.java:56-60]()

**6. Post-Processing**

After the main scene render, `SceneProcessor.postFrame()` is called to apply screen-space effects. For details, see [Post-Processing](#3.5).

Sources:
[jme3-core/src/main/java/com/jme3/post/SceneProcessor.java:38-45]()

## Material and Shader Pipeline

The material system determines how geometry is shaded. Each `Material` references a `MaterialDef` that contains multiple `TechniqueDef` entries. The renderer selects a technique based on:
- Requested technique name (or default)
- Hardware capabilities
- Light mode (single-pass, multi-pass)

**Material to Shader Flow**

```mermaid
graph LR
    Geom["Geometry"]
    Mat["Material"]
    MatDef["MaterialDef"]
    TechDef["TechniqueDef[]"]
    Shader["Shader"]
    ShaderCache["Shader Cache"]
    DefineList["DefineList"]
    
    Geom -->|"getMaterial()"| Mat
    Mat -->|"getMaterialDef()"| MatDef
    MatDef -->|"getTechniqueDefs()"| TechDef
    TechDef -->|"shader source"| Shader
    TechDef -->|"defines"| DefineList
    DefineList -->|"INSTANCING, NUM_LIGHTS, etc."| Shader
    Shader -.cached in.- ShaderCache
    ShaderCache -->|"compiled program"| GLRenderer["GLRenderer"]
```

The `DefineList` contains preprocessor defines (e.g., `NUM_LIGHTS`, `HAS_COLORMAP`, `INSTANCING`) that control shader variants. The `Shader` is compiled once per unique define combination and cached in memory.

For details, see [Material System](#2.3) for material definitions and [Lighting and PBR](#3.3) for light parameter binding.

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:729-833]()

## Render State Management

The `RenderState` class encapsulates OpenGL state that cannot be controlled via shaders:

**RenderState Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `blendMode` | `BlendMode` enum | Alpha blending mode (Off, Alpha, Additive, etc.) |
| `cullMode` | `FaceCullMode` enum | Face culling (Off, Front, Back, FrontAndBack) |
| `depthTest` | `boolean` | Enable depth testing |
| `depthWrite` | `boolean` | Enable depth buffer writes |
| `depthFunc` | `TestFunction` enum | Depth comparison function |
| `colorWrite` | `boolean` | Enable color buffer writes |
| `wireframe` | `boolean` | Wireframe rendering mode (GL2 only) |
| `polyOffsetFactor` / `polyOffsetUnits` | `float` | Polygon offset for Z-fighting |
| `stencilTest` | `boolean` | Enable stencil testing |

The `GLRenderer.applyRenderState()` method compares the requested state against `RenderContext` and only issues OpenGL calls for changed state, minimizing overhead.

Sources:
[jme3-core/src/main/java/com/jme3/material/RenderState.java:46-490]()

## Key Subsystems

### OpenGL Rendering (See [OpenGL Rendering](#3.1))

The `GLRenderer` class implements the low-level rendering interface. Key responsibilities:
- **Capability Detection**: Detect OpenGL version, extensions, and hardware limits via `loadCapabilities()`
- **State Management**: Minimize state changes through `RenderContext` tracking
- **Resource Management**: Upload and manage textures, vertex buffers, shaders, and framebuffers
- **Platform Abstraction**: Use `GL`, `GL2`, `GL3`, `GL4` interfaces implemented by `LwjglGL`, `AndroidGL`, `IosGL`

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:139-147]()

### Render Manager (See [Render Manager](#3.2))

The `RenderManager` orchestrates high-level rendering:
- **ViewPort Management**: Manages three lists (`preViewPorts`, `viewPorts`, `postViewPorts`)
- **Scene Processors**: Coordinates pre-queue and post-frame processing
- **Forced State**: Supports forced materials, techniques, and render states for debugging
- **Render Queues**: Delegates geometry sorting and bucket rendering

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:85-210]()

### Lighting and PBR (See [Lighting and PBR](#3.3))

The lighting system includes:
- **Light Types**: `DirectionalLight`, `PointLight`, `SpotLight`, `AmbientLight`
- **Light Probes**: Image-based lighting via `LightProbe` with spherical harmonics and pre-filtered environment maps
- **PBR Materials**: Physically-based rendering using `PBRLighting.j3md` shader
- **Light Filtering**: `LightFilter` implementations control which lights affect which geometries

Sources:
[jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:729-762]()

### Shadow System (See [Shadow System](#3.4))

Shadow rendering uses shadow mapping techniques:
- **AbstractShadowRenderer**: Base class for all shadow renderers, implements `SceneProcessor`
- **DirectionalLightShadowRenderer**: PSSM (Parallel Split Shadow Mapping) for directional lights
- **PointLightShadowRenderer**: Cube map shadows for point lights (6 shadow maps)
- **SpotLightShadowRenderer**: Single shadow map for spot lights

The shadow renderers render the scene from the light's perspective into depth textures, then use those textures during the main render pass.

Sources:
[jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:79-193]()

### Post-Processing (See [Post-Processing](#3.5))

Screen-space effects are applied via `FilterPostProcessor`:
- **Filter Pipeline**: Renders scene to offscreen framebuffer, applies filters, outputs to screen
- **Built-in Filters**: FXAA, bloom, depth of field, fog, color grading, SSAO
- **Custom Filters**: Extend `Filter` class and implement `initFilter()` and `getMaterial()`

Sources:
[jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:76-110]()
[jme3-core/src/main/java/com/jme3/post/Filter.java:64-73]()

### Terrain Rendering (See [Terrain Rendering](#3.6))

The terrain rendering system provides efficient rendering of large outdoor environments:
- **GeoMipMap Terrain**: Level-of-detail (LOD) system for terrain meshes
- **Height Maps**: Uses height map textures for terrain generation
- **Terrain Materials**: Specialized materials like `TerrainLighting`, `PBRTerrain`, and `AdvancedPBRTerrain`
- **TerrainQuad/TerrainPatch**: Hierarchical structure for managing terrain chunks

Sources:
[jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:41-70]()
[jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java:41-70]()

## Platform Abstraction

jMonkeyEngine uses interface abstraction to support multiple platforms with the same rendering code:

**OpenGL Interface Hierarchy**

```mermaid
classDiagram
    class GL {
        <<interface>>
        +glActiveTexture(int)
        +glBindTexture(int, int)
        +glClear(int)
        +glDrawElements(int, int, int, long)
        +glGetString(int) String
    }
    
    class GL2 {
        <<interface>>
        +glPolygonMode(int, int)
        +glDrawBuffer(int)
        +glReadBuffer(int)
    }
    
    class GL3 {
        <<interface>>
        +glGenVertexArrays(IntBuffer)
        +glBindVertexArray(int)
        +glGetString(int, int) String
    }
    
    class GL4 {
        <<interface>>
        +glBindImageTexture(...)
    }
    
    class LwjglGL {
        -IntBuffer tmpBuff
        +glActiveTexture(int)
        +glBindTexture(int, int)
    }
    
    class AndroidGL {
        +glActiveTexture(int)
        +glBindTexture(int, int)
    }
    
    class IosGL {
        +glActiveTexture(int)
        +glBindTexture(int, int)
    }
    
    GL <|-- GL2
    GL2 <|-- GL3
    GL3 <|-- GL4
    
    GL <|.. LwjglGL
    GL2 <|.. LwjglGL
    GL3 <|.. LwjglGL
    GL4 <|.. LwjglGL
    
    GL <|.. AndroidGL
    GL2 <|.. AndroidGL
    GL3 <|.. AndroidGL
    
    GL <|.. IosGL
```

**Platform Implementations:**

| Platform | Class | OpenGL Support | Notes |
|----------|-------|----------------|-------|
| Desktop (LWJGL 2) | `LwjglGL` | GL, GL2, GL3, GL4 | Full OpenGL 4.5 support |
| Desktop (LWJGL 3) | `LwjglGL` | GL, GL2, GL3, GL4 | Full OpenGL 4.5 support |
| Android | `AndroidGL` | GL, GL2, GL3 | OpenGL ES 2.0/3.0/3.1/3.2 |
| iOS | `IosGL` | GL | OpenGL ES 2.0/3.0 |

The `GLRenderer` queries capabilities at runtime and adapts rendering paths based on what's available. For details, see [OpenGL Rendering](#3.1).

Sources:
[jme3-android/src/main/java/com/jme3/app/AndroidHarnessFragment.java:104-106]()

## Capability Detection and Adaptation

jMonkeyEngine detects and adapts to the capabilities of the underlying OpenGL implementation:

```java
// Detect capabilities
if (oglVer >= 200) {
    caps.add(Caps.OpenGL20);
    if (oglVer >= 210) {
        caps.add(Caps.OpenGL21);
    }
    // etc.
}

// Detect GLSL version
int glslVer = extractVersion(gl.glGetString(GL.GL_SHADING_LANGUAGE_VERSION));
switch (glslVer) {
    case 450:
        caps.add(Caps.GLSL450);
    case 440:
        caps.add(Caps.GLSL440);
    // etc.
}

// Detect extensions
if (hasExtension("GL_ARB_texture_buffer_object")) {
    caps.add(Caps.TextureBuffer);
}
```

This allows the engine to use optimal rendering paths on newer hardware while maintaining compatibility with older systems.

Sources:
[jme3-core/src/main/java/com/jme3/renderer/Caps.java:39-40]()

## Shadow Rendering

jMonkeyEngine includes comprehensive shadow rendering capabilities through its shadow system.

```mermaid
classDiagram
    class AbstractShadowRenderer {
        <<abstract>>
        #int shadowMapSize
        #float shadowIntensity
        #EdgeFilteringMode edgeFilteringMode
        #CompareMode shadowCompareMode
        #renderShadowMap(int)
        #abstract updateShadowCams(Camera)
        #abstract getOccludersToRender(int, GeometryList)
    }
    
    class DirectionalLightShadowRenderer {
        -DirectionalLight light
        -Camera shadowCam
        -float lambda
        +setLight(DirectionalLight)
        +setLambda(float)
    }
    
    class SpotLightShadowRenderer {
        -SpotLight light
        -Camera shadowCam
        +setLight(SpotLight)
    }
    
    class PointLightShadowRenderer {
        -PointLight light
        -Camera[] shadowCams
        +setLight(PointLight)
    }
    
    AbstractShadowRenderer <|-- DirectionalLightShadowRenderer
    AbstractShadowRenderer <|-- SpotLightShadowRenderer
    AbstractShadowRenderer <|-- PointLightShadowRenderer
```

The shadow rendering process typically:

1. Renders the scene from the light's perspective into a shadow map
2. Uses that shadow map during normal rendering to apply shadows to objects

For directional lights, Parallel Split Shadow Mapping (PSSM) is used to provide high-quality shadows throughout the scene by dividing the view frustum into multiple splits.

Sources:
[jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:79-131]()
[jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:64-100]()

## Debug and Profiling

The rendering pipeline includes debugging and profiling capabilities:

- `GLTracer`: Intercepts and logs OpenGL calls for debugging
- `GLDebug`: Provides debug output for OpenGL errors
- `Statistics`: Tracks rendering metrics like polygon count and state changes

```java
// Enable debugging
gl = GLTracer.createGlesTracer(gl, GL.class, GLExt.class, GLFbo.class);
```

Sources:
[jme3-core/src/main/java/com/jme3/profile/AppProfiler.java:39-40]()

## Summary

The jMonkeyEngine rendering pipeline is a flexible, platform-agnostic system that:

1. Abstracts OpenGL functionality through well-defined interfaces
2. Provides high-level management through the RenderManager
3. Optimizes state changes using the RenderContext
4. Adapts to available hardware capabilities
5. Supports advanced features like shadow rendering
6. Includes debugging and profiling tools

This architecture allows jMonkeyEngine to deliver high-performance 3D rendering across desktop, Android, and iOS platforms while maintaining a consistent API for developers.

---

# Page: OpenGL Rendering

# OpenGL Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/renderer/android/AndroidGL.java
- jme3-android/src/main/java/com/jme3/util/AndroidNativeBufferAllocator.java
- jme3-core/src/main/java/com/jme3/asset/TextureKey.java
- jme3-core/src/main/java/com/jme3/effect/ParticleMesh.java
- jme3-core/src/main/java/com/jme3/material/RenderState.java
- jme3-core/src/main/java/com/jme3/renderer/Caps.java
- jme3-core/src/main/java/com/jme3/renderer/RenderContext.java
- jme3-core/src/main/java/com/jme3/renderer/Renderer.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL2.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL3.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL4.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLDebug.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLExt.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLFbo.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLImageFormat.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLImageFormats.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLTracer.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/TextureUtil.java
- jme3-core/src/main/java/com/jme3/scene/debug/WireBox.java
- jme3-core/src/main/java/com/jme3/scene/mesh/IndexBuffer.java
- jme3-core/src/main/java/com/jme3/scene/mesh/IndexByteBuffer.java
- jme3-core/src/main/java/com/jme3/scene/mesh/IndexIntBuffer.java
- jme3-core/src/main/java/com/jme3/scene/mesh/IndexShortBuffer.java
- jme3-core/src/main/java/com/jme3/scene/mesh/VirtualIndexBuffer.java
- jme3-core/src/main/java/com/jme3/system/NullRenderer.java
- jme3-core/src/main/java/com/jme3/texture/Image.java
- jme3-core/src/main/java/com/jme3/texture/Texture.java
- jme3-core/src/main/java/com/jme3/texture/TextureProcessor.java
- jme3-core/src/main/java/com/jme3/texture/image/LastTextureState.java
- jme3-core/src/main/java/com/jme3/util/BufferAllocator.java
- jme3-core/src/main/java/com/jme3/util/BufferUtils.java
- jme3-core/src/main/java/com/jme3/util/NativeObject.java
- jme3-core/src/main/java/com/jme3/util/PrimitiveAllocator.java
- jme3-core/src/main/java/com/jme3/util/ReflectionAllocator.java
- jme3-core/src/test/java/com/jme3/material/RenderStateTest.java
- jme3-core/src/test/java/com/jme3/renderer/opengl/GLImageFormatsTest.java
- jme3-core/src/test/java/com/jme3/scene/mesh/VirtualIndexBufferTest.java
- jme3-core/src/tools/java/jme3tools/optimize/TextureAtlas.java
- jme3-examples/src/main/java/jme3test/texture/TestTexture3DLoading.java
- jme3-ios/build.gradle
- jme3-ios/src/main/java/com/jme3/renderer/ios/IosGL.java
- jme3-ios/src/main/java/com/jme3/util/LibJGLIOSNativeBufferAllocator.java
- jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java
- jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGLExt.java
- jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGLFboEXT.java
- jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGLFboGL3.java
- jme3-lwjgl3/src/main/java/com/jme3/audio/lwjgl/LwjglAL.java
- jme3-lwjgl3/src/main/java/com/jme3/audio/lwjgl/LwjglALC.java
- jme3-lwjgl3/src/main/java/com/jme3/audio/lwjgl/LwjglEFX.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGLES.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGLExt.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGLFboEXT.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGLFboGL3.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglGLDebugOutputHandler.java
- jme3-lwjgl3/src/main/java/com/jme3/util/LWJGLBufferAllocator.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/BufferQuantization.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/DracoMeshCompressionExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfConstants.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MaterialLoader.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/matext/MaterialExtensionLoader.java
- jme3-saferallocator/src/main/java/com/jme3/util/SaferAllocMemoryGuard.java
- jme3-saferallocator/src/main/java/com/jme3/util/SaferBufferAllocator.java
- jme3-saferallocator/src/test/java/com/jme3/util/SaferAllocMemoryGuardTest.java
- jme3-terrain/src/main/java/com/jme3/terrain/GeoMap.java

</details>



This document describes the OpenGL rendering system in jMonkeyEngine. It covers how the engine interfaces with OpenGL, detects capabilities, manages rendering state, and implements cross-platform rendering. This page focuses on the implementation details of the OpenGL renderer rather than higher-level rendering concepts. For information about the general rendering pipeline, see [Rendering Pipeline](#3).

## OpenGL Interface Hierarchy

jMonkeyEngine implements a layered approach to OpenGL by defining interfaces that represent different OpenGL version capabilities. This allows the engine to adapt to the varying OpenGL implementations across different platforms while maintaining a consistent API.

```mermaid
classDiagram
    class GL {
        <<interface>>
        +resetStats()
        +glActiveTexture(int)
        +glBindBuffer(int, int)
        +glClear(int)
        +glDrawArrays(int, int, int)
        ...
    }
    class GL2 {
        <<interface>>
        +glAlphaFunc(int, float)
        +glPointSize(float)
        +glDrawBuffer(int)
        +glReadBuffer(int)
        ...
    }
    class GL3 {
        <<interface>>
        +glBindFragDataLocation(int, int, String)
        +glBindVertexArray(int)
        +glGenVertexArrays(IntBuffer)
        +glGetUniformBlockIndex(int, String)
        ...
    }
    class GL4 {
        <<interface>>
        +glPatchParameter(int)
        +glBindImageTexture(int, int, int, boolean, int, int, int)
        +glShaderStorageBlockBinding(int, int, int)
        ...
    }

    GL <|-- GL2
    GL2 <|-- GL3
    GL3 <|-- GL4
```

Each interface represents a different OpenGL version:
- `GL` - Core OpenGL 2.0 and OpenGL ES 2.0 functionality [jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java]()
- `GL2` - Desktop OpenGL 2.x specific extensions [jme3-core/src/main/java/com/jme3/renderer/opengl/GL2.java]()
- `GL3` - OpenGL 3.x functionality [jme3-core/src/main/java/com/jme3/renderer/opengl/GL3.java]()
- `GL4` - OpenGL 4.x features [jme3-core/src/main/java/com/jme3/renderer/opengl/GL4.java]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GL2.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GL3.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GL4.java]()

## Platform-Specific Implementations

jMonkeyEngine provides platform-specific implementations of these GL interfaces to support various deployment targets.

```mermaid
classDiagram
    class GL {
        <<interface>>
    }
    class GL2 {
        <<interface>>
    }
    class GL3 {
        <<interface>>
    }
    class GL4 {
        <<interface>>
    }
    class LwjglGL {
        +glActiveTexture(int)
        +glBindBuffer(int, int)
        +glBindVertexArray(int)
        ...
    }
    class AndroidGL {
        +glActiveTexture(int)
        +glBindBuffer(int, int)
        +glCompressedTexImage2D(...)
        ...
    }
    class IosGL {
        +glActiveTexture(int)
        +glBindBuffer(int, int)
        +glBlendFunc(int, int)
        ...
    }

    GL <|-- GL2
    GL2 <|-- GL3
    GL3 <|-- GL4
    
    GL <|.. LwjglGL
    GL2 <|.. LwjglGL
    GL3 <|.. LwjglGL
    GL4 <|.. LwjglGL
    
    GL <|.. AndroidGL
    GL2 <|.. AndroidGL
    
    GL <|.. IosGL
    GL2 <|.. IosGL
```

The platform-specific implementations include:
- `LwjglGL` - Implementation for desktop platforms using LWJGL (Lightweight Java Game Library) [jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java]()
- `AndroidGL` - Android implementation using the Android OpenGL ES bindings [jme3-android/src/main/java/com/jme3/renderer/android/AndroidGL.java]()
- `IosGL` - iOS implementation using native bindings to OpenGL ES [jme3-ios/src/main/java/com/jme3/renderer/ios/IosGL.java]()

Sources: [jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java](), [jme3-android/src/main/java/com/jme3/renderer/android/AndroidGL.java](), [jme3-ios/src/main/java/com/jme3/renderer/ios/IosGL.java]()

## GLRenderer Architecture

The `GLRenderer` is the core class that implements the `Renderer` interface using OpenGL. It manages all OpenGL state, coordinates rendering operations, and adapts to the available OpenGL capabilities.

```mermaid
classDiagram
    class Renderer {
        <<interface>>
        +initialize()
        +renderMesh(Mesh, int, int, VertexBuffer[])
        +setViewPort(int, int, int, int)
        +setFrameBuffer(FrameBuffer)
        +setShader(Shader)
        ...
    }
    class GLRenderer {
        -GL gl
        -GL2 gl2
        -GL3 gl3
        -GL4 gl4
        -GLExt glext
        -GLFbo glfbo
        -TextureUtil texUtil
        -RenderContext context
        -EnumSet~Caps~ caps
        -EnumMap~Limits, Integer~ limits
        +initialize()
        -loadCapabilities()
        -loadCapabilitiesES()
        -loadCapabilitiesGL2()
        -loadCapabilitiesCommon()
        +setShader(Shader)
        +renderMesh(Mesh, int, int, VertexBuffer[])
        ...
    }
    class RenderContext {
        +FaceCullMode cullMode
        +boolean depthTestEnabled
        +boolean depthWriteEnabled
        +boolean colorWriteEnabled
        +BlendMode blendMode
        +int boundShaderProgram
        +Shader boundShader
        +reset()
        ...
    }
    class NativeObjectManager {
        +deleteAllObjects(Renderer)
        +registerObject(NativeObject)
        +resetObjects()
        ...
    }

    Renderer <|.. GLRenderer
    GLRenderer --> RenderContext : uses
    GLRenderer --> NativeObjectManager : manages
```

The `GLRenderer` contains:
- References to GL interfaces of different versions (`gl`, `gl2`, `gl3`, `gl4`) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:125-128]()
- Extension interfaces (`glext`, `glfbo`) for additional functionality [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:129-130]()
- A `RenderContext` to track the current OpenGL state [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:97]()
- Capability detection and management [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:99]()
- Implementation of rendering operations [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:167-168]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java](), [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java]()

## Capability Detection

The `GLRenderer` automatically detects OpenGL capabilities during initialization. This allows the engine to adapt to different hardware and OpenGL versions.

```mermaid
flowchart TB
    A["initialize()"] --> B["loadCapabilities()"]
    B --> C{Check GL version}
    C -->|Desktop GL| D["loadCapabilitiesGL2()"]
    C -->|OpenGL ES| E["loadCapabilitiesES()"]
    D --> F["loadCapabilitiesCommon()"]
    E --> F
    F --> G["Load extensions"]
    F --> H["Detect limits"]
    F --> I["Setup capabilities set"]
    I --> J["Initialize texture utilities"]
```

The capability detection process:
1. Determines if running on OpenGL ES or desktop OpenGL [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:670-677]()
2. Loads version-specific capabilities [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:222-629]()
3. Loads common capabilities and extensions [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()
4. Sets hardware limits (max texture size, max vertex attributes, etc.) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()
5. Initializes the capabilities set (`EnumSet<Caps>`) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:99]()

Key capability categories:
- OpenGL version support (`OpenGL20`, `OpenGL30`, `OpenGLES20`, etc.) [jme3-core/src/main/java/com/jme3/renderer/Caps.java:87-135]()
- GLSL shader language versions [jme3-core/src/main/java/com/jme3/renderer/Caps.java:147-201]()
- Texture formats and features [jme3-core/src/main/java/com/jme3/renderer/Caps.java:216-301]()
- Buffer object types [jme3-core/src/main/java/com/jme3/renderer/Caps.java:303-313]()
- Framebuffer features [jme3-core/src/main/java/com/jme3/renderer/Caps.java:50-82]()
- Hardware-specific extensions [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:182-195]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:670-677](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:222-629]()

## Render State Management

jMonkeyEngine optimizes rendering by tracking and minimizing OpenGL state changes. This is achieved through the `RenderState` and `RenderContext` classes.

```mermaid
classDiagram
    class RenderState {
        +FaceCullMode cullMode
        +boolean depthWrite
        +boolean depthTest
        +boolean colorWrite
        +BlendMode blendMode
        +TestFunction depthFunc
        +setFaceCullMode(FaceCullMode)
        +setDepthTest(boolean)
        +setBlendMode(BlendMode)
        ...
    }
    class RenderContext {
        +FaceCullMode cullMode
        +boolean depthTestEnabled
        +boolean depthWriteEnabled
        +boolean colorWriteEnabled
        +BlendMode blendMode
        +int boundShaderProgram
        +Shader boundShader
        +int boundFBO
        +reset()
        ...
    }
    class GLRenderer {
        -RenderContext context
        +applyRenderState(RenderState)
        -changeBlendMode(BlendMode)
        -setBlendEquationSeparate(BlendEquation, BlendEquationAlpha)
        -blendFunc(BlendFunc, BlendFunc)
        ...
    }

    GLRenderer --> RenderContext : maintains
    GLRenderer ..> RenderState : applies
```

The render state management system:
1. `RenderState` defines the desired rendering state for materials [jme3-core/src/main/java/com/jme3/material/RenderState.java:46]()
2. `RenderContext` tracks the current OpenGL state [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:47]()
3. `GLRenderer.applyRenderState()` compares the desired state with the current state [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:829]()
4. Only applies changes when necessary to minimize OpenGL state changes [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:829-920]()

State categories managed:
- Face culling [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:68]()
- Depth testing and writing [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:75-82]()
- Color writing [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:89]()
- Blending modes and equations [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:136-186]()
- Polygon offset [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:99-117]()
- Stencil operations [jme3-core/src/main/java/com/jme3/material/RenderState.java:300-310]()
- Line width [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:129]()

Sources: [jme3-core/src/main/java/com/jme3/material/RenderState.java](), [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:829-920]()

## Shader Management

The `GLRenderer` handles shader compilation, linking, and parameter setting through OpenGL.

### Shader Compilation and Linking

```mermaid
flowchart TB
    A["updateShaderSourceData(ShaderSource)"] --> B["Create shader: glCreateShader()"]
    B --> C["Upload source: glShaderSource()"]
    C --> D["Compile: glCompileShader()"]
    D --> E{Compilation successful?}
    E -->|No| F["Log errors and throw exception"]
    E -->|Yes| G["Return shader ID"]
    
    H["updateShaderData(Shader)"] --> I{Program created?}
    I -->|No| J["Create program: glCreateProgram()"]
    J --> K["Attach shader sources"]
    K --> L["Link program: glLinkProgram()"]
    L --> M{Link successful?}
    M -->|No| N["Log errors and throw exception"]
    M -->|Yes| O["Cache uniform/attribute locations"]
```
The `updateShaderSourceData` method is responsible for compiling individual shader sources [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:3016-3219](). The `updateShaderData` method links the compiled shader sources into a program and retrieves uniform/attribute locations [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2693-2858]().

### Shader Binding and Uniform Updates

```mermaid
flowchart TB
    A["setShader(Shader)"] --> B{Already bound?}
    B -->|Yes| C["updateShaderData() only"]
    B -->|No| D["glUseProgram(program)"]
    D --> E["Update context.boundShader"]
    E --> F["Reset attribute bindings"]
    F --> G["updateShaderData()"]
    
    G --> H["Process uniform parameters"]
    H --> I{Uniform type?}
    I -->|Float/Vector/Matrix| J["glUniform*()"]
    I -->|Texture| K["Bind texture to unit"]
    I -->|Buffer Object| L["Bind UBO/SSBO"]
```
The `setShader` method binds the shader program and updates its uniforms [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2455-2600]().

### Uniform Buffer Objects

The renderer supports both Uniform Buffer Objects (UBO) and Shader Storage Buffer Objects (SSBO):

| Buffer Object Type | Binding Method | Usage |
|-------------------|----------------|-------|
| UBO | `glBindBufferBase(GL_UNIFORM_BUFFER, ...)` | Read-only structured data, typically < 64KB |
| SSBO | `glBindBufferBase(GL_SHADER_STORAGE_BUFFER, ...)` | Read-write data, larger capacity, compute shaders |

The `RenderContext` tracks bound buffer objects per binding point to minimize redundant bindings [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:320-327]().

### Vertex Attribute Management

When rendering a mesh, vertex attributes are bound based on the shader's `Attribute` definitions:

```mermaid
flowchart LR
    A["Mesh VertexBuffers"] --> B["Match to Shader Attributes"]
    B --> C["glEnableVertexAttribArray()"]
    C --> D["glVertexAttribPointer()"]
    D --> E["Set attribute location, type, stride"]
```

The renderer uses `VertexBuffer.Usage` hints to optimize attribute setup:
- `Position`, `Normal`, `TexCoord` - Standard vertex data [jme3-scene/src/main/java/com/jme3/scene/VertexBuffer.java:100-102]()
- `InstanceData` - Per-instance attributes for instanced rendering [jme3-scene/src/main/java/com/jme3/scene/VertexBuffer.java:106]()
- `CpuOnly` - Not uploaded to GPU [jme3-scene/src/main/java/com/jme3/scene/VertexBuffer.java:109]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:3016-3219](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2693-2858](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2455-2600]()

## Texture Management

The `GLRenderer` delegates texture operations to the `TextureUtil` class, which handles format conversions, uploads, and OpenGL state management for textures.

### Texture Upload Flow

```mermaid
flowchart TB
    A["setTexture(int unit, Texture)"] --> B["TextureUtil.updateTextureData()"]
    B --> C["GLImageFormats.getImageFormat()"]
    C --> D{Format supported?}
    D -->|No| E["Throw RendererException"]
    D -->|Yes| F{Compressed?}
    F -->|Yes| G["glCompressedTexImage2D/3D()"]
    F -->|No| H["glTexImage2D/3D()"]
    G --> I["Update texture parameters"]
    H --> I
    I --> J["Set min/mag filters"]
    J --> K["Set wrap modes"]
    K --> L["Handle anisotropic filtering"]
```
The `setTexture` method calls `TextureUtil.updateTextureData` to handle the actual texture upload and parameter setting [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2090-2268]().

### Image Format Handling

The `GLImageFormats` class maintains a table of supported formats based on detected capabilities. It generates two format arrays: one for linear colorspace and one for sRGB.

```mermaid
classDiagram
    class GLImageFormats {
        +getFormatsForCaps(EnumSet~Caps~) GLImageFormat[][]
        -format(GLImageFormat[][], Format, int, int, int)
        -formatSrgb(GLImageFormat[][], Format, int, int, int)
        -formatComp(GLImageFormat[][], Format, int, int, int)
    }
    class GLImageFormat {
        +int internalFormat
        +int format
        +int dataType
        +boolean compressed
        +boolean requiresSwizzle
    }
    class TextureUtil {
        -GLImageFormat[][] formats
        +getImageFormat(Format, boolean) GLImageFormat
        +uploadTexture(Image, int, int, boolean)
        +uploadSubTexture(Image, int, int, int, int, int)
    }

    GLImageFormats --> GLImageFormat : creates
    TextureUtil --> GLImageFormat : uses
```

The format selection process considers:
- Platform capabilities (desktop GL vs OpenGL ES) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLImageFormats.java:39-103]()
- sRGB support and color space requirements [jme3-core/src/main/java/com/jme3/renderer/opengl/TextureUtil.java:95-100]()
- Compressed texture support (DXT, ETC, RGTC, BPTC) [jme3-core/src/main/java/com/jme3/texture/Image.java:168-216]()
- Floating-point texture support [jme3-core/src/main/java/com/jme3/texture/Image.java:83-93]()
- Integer texture formats [jme3-core/src/main/java/com/jme3/renderer/Caps.java:288]()
- Core profile vs compatibility mode requirements [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:222-629]()

### Texture State Management

The `RenderContext` tracks texture bindings per texture unit to minimize redundant binding operations:

| State Variable | Purpose |
|----------------|---------|
| `boundTextures[]` | WeakReference array of currently bound Images per unit [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:258]() |
| `boundTextureUnit` | Currently active texture unit [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:265]() |
| `textureIndexList` | IDList for efficient texture unit allocation [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:272]() |

When `setTexture()` is called, the renderer checks if the texture is already bound to avoid redundant `glBindTexture()` calls [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2090-2268]().

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/TextureUtil.java:49-83](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLImageFormats.java:39-103](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2090-2268](), [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:258-286]()

## Framebuffer Management

The `GLRenderer` provides comprehensive framebuffer management with support for multiple render targets, multisampling, and various attachment types.

```mermaid
flowchart TB
    A["setFrameBuffer(FrameBuffer)"] --> B{Already bound?}
    B -->|Yes| C["Return early"]
    B -->|No| D{Null FB?}
    D -->|Yes| E["Bind default FBO"]
    D -->|No| F{FBO created?}
    F -->|No| G["Create FBO: glfbo.glGenFramebuffers()"]
    F -->|Yes| H["Bind existing FBO"]
    G --> I["Attach color buffers"]
    H --> I
    I --> J["Attach depth buffer"]
    J --> K["Attach stencil buffer"]
    K --> L["Set draw buffers for MRT"]
    L --> M["Check framebuffer status"]
```
The `setFrameBuffer` method handles binding framebuffers, creating them if necessary, and attaching render buffers or textures [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:1822-1957]().

### Framebuffer Attachments

The renderer supports multiple attachment types:

| Attachment Type | Implementation | Usage |
|----------------|----------------|-------|
| Texture2D | `glFramebufferTexture2D()` | Color, depth, or stencil render targets |
| TextureArray Layer | `glFramebufferTextureLayer()` | Specific array layer attachment |
| Renderbuffer | `glFramebufferRenderbuffer()` | Optimized for render-only targets |
| Multisample Texture | `glFramebufferTexture2D()` with multisample texture | MSAA with texture sampling |

### Multiple Render Targets (MRT)

When a framebuffer has multiple color attachments, the renderer sets up MRT:

```mermaid
flowchart LR
    A["FrameBuffer with N color buffers"] --> B["glDrawBuffers()"]
    B --> C["Set GL_COLOR_ATTACHMENT0..N-1"]
    C --> D["Fragment shader outputs to gl_FragData[]"]
```
The maximum number of color attachments is determined by the `Limits.FrameBufferMrtAttachments` limit, typically 4-8 on modern hardware [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:1730-1820]().

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:1822-1957](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:1730-1820]()

## Mesh Rendering

The `renderMesh()` method is the core rendering operation that submits geometry to the GPU.

```mermaid
flowchart TB
    A["renderMesh(Mesh, lod, count, instanceData)"] --> B["Update mesh buffers if needed"]
    B --> C{Using instancing?}
    C -->|Yes| D["Setup instance attribute divisors"]
    C -->|No| E["Standard rendering"]
    D --> F["Bind vertex buffers"]
    E --> F
    F --> G["Enable vertex attribute arrays"]
    G --> H{Index buffer present?}
    H -->|Yes| I["glDrawElementsInstanced()"]
    H -->|No| J["glDrawArraysInstanced()"]
    I --> K["Disable vertex attribute arrays"]
    J --> K
    K --> L["Update statistics"]
```
The `renderMesh` method handles updating vertex buffers, binding them, setting up attributes, and issuing draw calls [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2954-3015]().

### Buffer Object Management

The renderer manages Vertex Buffer Objects (VBOs) efficiently:

```mermaid
classDiagram
    class VertexBuffer {
        +int id
        +Usage usage
        +Format format
        +Buffer data
        +boolean updateNeeded
    }
    class GLRenderer {
        +updateBufferData(VertexBuffer)
        -setupVertexBuffer(VertexBuffer)
        -bindVertexBuffer(VertexBuffer)
    }
    class RenderContext {
        +int boundArrayVBO
        +int boundElementArrayVBO
    }

    GLRenderer --> VertexBuffer : manages
    GLRenderer --> RenderContext : tracks state
```
The `updateBufferData()` method creates, binds, and uploads data to VBOs [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2601-2692](). It tracks buffer binding in `RenderContext` to avoid redundant binds [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:293-294]().

Buffer usage hints map to OpenGL usage types:

| jME Usage | OpenGL Usage | Description |
|-----------|--------------|-------------|
| Static | `GL_STATIC_DRAW` | Data modified once, drawn many times |
| Dynamic | `GL_DYNAMIC_DRAW` | Data modified frequently, drawn many times |
| Stream | `GL_STREAM_DRAW` | Data modified once, drawn a few times |

### Instanced Rendering

When `count > 1`, the renderer uses instanced rendering via `glDrawElementsInstanced()` or `glDrawArraysInstanced()`. Instance attributes are set up with divisors using `glVertexAttribDivisor()` [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2954-3015]().

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2954-3015](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2601-2692](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2269-2380]()

## Debug and Validation

jMonkeyEngine provides utilities for debugging and tracing OpenGL calls:

```mermaid
classDiagram
    class GL {
        <<interface>>
    }
    class GLTracer {
        -Object obj
        -IntMap~String~ constMap
        +invoke(Object, Method, Object[])
        +createGlesTracer(Object, Class...)
        +createDesktopGlTracer(Object, Class...)
        -printStyle(String, String)
        -print(String)
    }
    class GLDebug {
        -Object obj
        -GL gl
        +invoke(Object, Method, Object[])
        +createProxy(GL, Object, Class...)
        -checkError()
        -decodeError(int)
    }

    GL <.. GLTracer : creates proxy for
    GL <.. GLDebug : creates proxy for
```

### GLTracer

`GLTracer` uses Java's dynamic proxy to intercept all GL method calls and print them with:
- Method name
- Parameters with values converted to symbolic names (e.g., `GL_TEXTURE_2D` instead of `3553`)
- Return values
- Color-coded output for readability

Example trace output:
```
glBindTexture(GL_TEXTURE_2D, 5)
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 512, 512, 0, GL_RGBA, GL_UNSIGNED_BYTE, <buffer>)
```
The `GLTracer` class is located at [jme3-core/src/main/java/com/jme3/renderer/opengl/GLTracer.java:54-194]().

### GLDebug

`GLDebug` wraps GL calls to check for errors after each operation by calling `glGetError()`. When an error occurs, it:
1. Decodes the error code to a symbolic name
2. Identifies the method that triggered the error
3. Throws a `RendererException` with detailed context

Common OpenGL errors detected:
- `GL_INVALID_ENUM` - Invalid enumeration parameter [jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java:90]()
- `GL_INVALID_VALUE` - Numeric parameter out of range [jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java:91]()
- `GL_INVALID_OPERATION` - Operation not allowed in current state [jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java:92]()
- `GL_OUT_OF_MEMORY` - Not enough memory to execute command [jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java:131]()

The `GLDebug` class is located at [jme3-core/src/main/java/com/jme3/renderer/opengl/GLDebug.java]().

### Capability Logging

During initialization, the renderer logs:
- OpenGL vendor, renderer, and version strings [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()
- Supported GLSL version [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()
- Complete list of detected capabilities (`Caps` enum values) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()
- Hardware limits (texture units, max texture size, etc.) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLTracer.java:54-194](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLDebug.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:632-667]()

## Native Objects Management

The OpenGL renderer uses a system to track and manage native OpenGL objects, ensuring proper cleanup when they're no longer needed.

```mermaid
classDiagram
    class NativeObject {
        <<abstract>>
        +int id
        +boolean updateNeeded
        +deleteObject(Renderer)
        +createDestructableTrack()
        #deleteNativeObject()
    }
    class NativeObjectManager {
        +resetObjects()
        +deleteAllObjects(Renderer)
        +registerObject(NativeObject)
    }
    class GLRenderer {
        -NativeObjectManager objManager
        +resetGLObjects()
        +cleanup()
    }

    NativeObjectManager --> NativeObject : manages
    GLRenderer --> NativeObjectManager : uses
```

The native object system:
- Tracks OpenGL objects like textures, shaders, VBOs, and FBOs [jme3-core/src/main/java/com/jme3/util/NativeObject.java]()
- Uses weak references to detect when Java objects are garbage collected [jme3-core/src/main/java/com/jme3/util/NativeObject.java:100-101]()
- Provides proper cleanup of native resources [jme3-core/src/main/java/com/jme3/util/NativeObject.java:110]()
- Handles object resets when context is lost [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:752-759]()

Sources: [jme3-core/src/main/java/com/jme3/util/NativeObject.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:752-759]()

## Cross-Platform Considerations

The OpenGL renderer is designed to work across different platforms with varying OpenGL implementations:

| Platform | Implementation | OpenGL Version | Key Considerations |
|----------|---------------|----------------|-------------------|
| Desktop  | `LwjglGL`       | OpenGL 2.0 - 4.6 | Full OpenGL features, shader storage, geometry shaders |
| Android  | `AndroidGL`     | OpenGL ES 2.0 - 3.2 | Limited features on older devices, texture format constraints |
| iOS      | `IosGL`         | OpenGL ES 2.0 - 3.0 | Platform-specific constraints, validation rules |
| Web      | WebGL         | WebGL 1.0 - 2.0 | Subset of OpenGL ES, additional limitations |

Platform-specific adaptations include:
- Feature detection and graceful fallbacks [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:197-221]()
- Texture format compatibility handling [jme3-core/src/main/java/com/jme3/renderer/opengl/TextureUtil.java:95-100]()
- Memory management adjustments [jme3-core/src/main/java/com/jme3/util/BufferUtils.java:60-71]()
- Buffer object usage patterns [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2601-2692]()
- Shader precision requirements [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2693-2858]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:197-221](), [jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java](), [jme3-android/src/main/java/com/jme3/renderer/android/AndroidGL.java](), [jme3-ios/src/main/java/com/jme3/renderer/ios/IosGL.java]()

## OpenGL Performance Considerations

The `GLRenderer` implements several optimizations to enhance rendering performance:

1.  **State Change Minimization**: Tracks the current OpenGL state and only makes changes when necessary [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:764-827](), [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:46-435]()
2.  **Batch Rendering**: Optimizes mesh rendering to reduce draw calls [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2954-3015]()
3.  **Vertex Buffer Reuse**: Efficiently manages vertex buffer objects [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2601-2692]()
4.  **Extension Detection**: Uses hardware-accelerated paths when available [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:182-195]()
5.  **Shader Management**: Efficient shader parameter updates [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:2455-2600]()

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:764-827](), [jme3-core/src/main/java/com/jme3/renderer/RenderContext.java:46-435]()

## Summary

The OpenGL rendering system in jMonkeyEngine provides a flexible, cross-platform implementation that adapts to different OpenGL versions and hardware capabilities. Through its layered interface design, capability detection, and state management, it offers high performance while maintaining compatibility across desktop, mobile, and web platforms.

---

# Page: Render Manager

# Render Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/app/AndroidHarnessFragment.java
- jme3-core/src/main/java/com/jme3/collision/bih/BIHTree.java
- jme3-core/src/main/java/com/jme3/input/CameraInput.java
- jme3-core/src/main/java/com/jme3/input/ChaseCamera.java
- jme3-core/src/main/java/com/jme3/input/FlyByCamera.java
- jme3-core/src/main/java/com/jme3/input/InputManager.java
- jme3-core/src/main/java/com/jme3/input/JoystickConnectionListener.java
- jme3-core/src/main/java/com/jme3/post/Filter.java
- jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java
- jme3-core/src/main/java/com/jme3/post/HDRRenderer.java
- jme3-core/src/main/java/com/jme3/post/SceneProcessor.java
- jme3-core/src/main/java/com/jme3/renderer/Camera.java
- jme3-core/src/main/java/com/jme3/renderer/RenderManager.java
- jme3-core/src/main/java/com/jme3/renderer/ViewPort.java
- jme3-core/src/main/java/com/jme3/renderer/queue/GeometryList.java
- jme3-core/src/main/java/com/jme3/scene/VertexBuffer.java
- jme3-core/src/main/java/com/jme3/system/SystemListener.java
- jme3-core/src/main/java/com/jme3/texture/FrameBuffer.java
- jme3-core/src/main/java/com/jme3/util/ListSort.java
- jme3-core/src/main/java/com/jme3/util/SafeArrayList.java
- jme3-core/src/main/java/com/jme3/util/TempVars.java
- jme3-core/src/test/java/com/jme3/post/FilterPostProcessorTest.java
- jme3-core/src/test/java/com/jme3/util/ListSortTest.java
- jme3-core/src/test/java/com/jme3/util/TempVarsTest.java
- jme3-examples/src/main/java/jme3test/input/TestIssue1692.java
- jme3-examples/src/main/java/jme3test/renderer/TestAspectFov.java
- jme3-examples/src/main/java/jme3test/renderer/TestAspectRatio.java
- jme3-examples/src/main/java/jme3test/renderer/TestSplitScreen.java
- jme3-lwjgl/src/main/java/com/jme3/input/lwjgl/LwjglMouseInput.java

</details>



The `RenderManager` is the high-level orchestrator of the jMonkeyEngine rendering system. It manages `ViewPort` instances, coordinates `SceneProcessor` execution, controls the rendering pipeline, and provides mechanisms to override materials, techniques, and render states. The RenderManager bridges the application layer and the low-level `Renderer`, handling the transformation of scene graphs into rendered images.

For information about the low-level OpenGL rendering implementation, see [OpenGL Rendering](#3.1). For details on the lighting and PBR system, see [Lighting and PBR](#3.3). For shadow rendering, see [Shadow System](#3.4). For post-processing effects, see [Post-Processing](#3.5).

## Core Architecture

The `RenderManager` class ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:87-90]()) serves as the central coordinator for all rendering operations in jMonkeyEngine. It maintains three ordered lists of `ViewPort` instances (pre-viewports, main viewports, and post-viewports) and orchestrates their rendering in sequence.

```mermaid
graph TB
    App["Application<br/>(SimpleApplication)"]
    RM["RenderManager"]
    
    subgraph "ViewPort Lists"
        PreVP["preViewPorts<br/>ArrayList&lt;ViewPort&gt;"]
        MainVP["viewPorts<br/>ArrayList&lt;ViewPort&gt;"]
        PostVP["postViewPorts<br/>ArrayList&lt;ViewPort&gt;"]
    end
    
    subgraph "Core Components"
        Renderer["Renderer<br/>(GLRenderer)"]
        UBM["uniformBindingManager<br/>UniformBindingManager"]
        Pipeline["defaultPipeline<br/>(ForwardPipeline)"]
        Contexts["contexts<br/>HashMap&lt;Class,PipelineContext&gt;"]
    end
    
    subgraph "Override Mechanisms"
        ForcedMat["forcedMaterial"]
        ForcedTech["forcedTechnique"]
        ForcedState["forcedRenderState"]
        ForcedOverrides["forcedOverrides<br/>SafeArrayList&lt;MatParamOverride&gt;"]
    end
    
    App --> RM
    RM --> PreVP
    RM --> MainVP
    RM --> PostVP
    RM --> Renderer
    RM --> UBM
    RM --> Pipeline
    RM --> Contexts
    RM --> ForcedMat
RM --> ForcedTech
RM --> ForcedState
RM --> ForcedOverrides
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:87-127]()

### Key Responsibilities

The `RenderManager` has the following primary responsibilities:

| Responsibility | Description | Key Methods |
|---------------|-------------|-------------|
| **ViewPort Management** | Create and manage pre/main/post viewports | `createPreView()`, `createMainView()`, `createPostView()` |
| **Scene Processing** | Flatten scene graphs into render queues | `renderScene()`, `renderSubScene()` |
| **Geometry Rendering** | Render individual geometries with proper materials | `renderGeometry()`, `renderGeometryList()` |
| **Material Overrides** | Force specific materials or techniques for debugging/effects | `setForcedMaterial()`, `setForcedTechnique()` |
| **Render State Control** | Override render states globally | `setForcedRenderState()` |
| **Pipeline Management** | Coordinate rendering pipelines and contexts | `getPipeline()`, `getContext()` |
| **Uniform Management** | Update shader uniform bindings | `updateUniformBindings()` |

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:79-1747]()

## ViewPort Management

ViewPorts represent rendering targets, each with its own camera, scene list, and optional scene processors. The `RenderManager` maintains three categories of viewports that are processed in order:

```mermaid
graph LR
    subgraph "ViewPort Creation"
        CreatePre["createPreView(name, cam)"]
        CreateMain["createMainView(name, cam)"]
        CreatePost["createPostView(name, cam)"]
    end
    
    subgraph "Rendering Order"
        PrePhase["Pre-ViewPorts<br/>(preViewPorts)"]
        MainPhase["Main ViewPorts<br/>(viewPorts)"]
        PostPhase["Post-ViewPorts<br/>(postViewPorts)"]
    end
    
    subgraph "ViewPort Components"
        VP["ViewPort"]
        Cam["Camera"]
        Queue["RenderQueue"]
        Scenes["Scene List"]
        Processors["SceneProcessors"]
    end
    
    CreatePre --> PrePhase
    CreateMain --> MainPhase
    CreatePost --> PostPhase
    
    PrePhase --> MainPhase
    MainPhase --> PostPhase
    
    VP --> Cam
    VP --> Queue
    VP --> Scenes
    VP --> Processors
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:108-110](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:419-454]()

### ViewPort Lifecycle

ViewPorts are created using factory methods on the `RenderManager`:

- **Pre-ViewPorts** ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:419-423]()): Rendered first, typically used for shadow map generation or reflection capture
- **Main ViewPorts** ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:435-439]()): Primary scene rendering, usually contains the main camera view
- **Post-ViewPorts** ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:450-454]()): Rendered last, often used for UI or HUD elements

ViewPorts can be retrieved by name using `getPreView()`, `getMainView()`, or `getPostView()`, and removed using the corresponding `remove*View()` methods ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:246-378]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:419-454]()

### ViewPort Notification

When the display is resized, the `RenderManager` notifies all viewports and their scene processors:

- `notifyReshape(int w, int h)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:486-508]()): Updates camera resolution and notifies processors
- `notifyRescale(float x, float y)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:517-527]()): Handles display scaling changes

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:456-527]()

## Scene Graph Processing

The `RenderManager` flattens hierarchical scene graphs into renderable geometry lists through a recursive culling and queuing process.

```mermaid
graph TD
    Start["renderScene(scene, vp)"]
    ResetPlane["vp.getCamera().setPlaneState(0)"]
    RecurseStart["renderSubScene(scene, vp)"]
    
    CheckCull{"checkCulling(camera)?"}
    RunControl["scene.runControlRender(rm, vp)"]
    
    CheckType{"scene instanceof?"}
    IsNode["Node"]
    IsGeom["Geometry"]
    
    RecurseChildren["For each child:<br/>renderSubScene(child, vp)"]
    AddQueue["vp.getQueue().addToQueue(geom)"]
    
    Start --> ResetPlane
    ResetPlane --> RecurseStart
    RecurseStart --> CheckCull
    CheckCull -->|"Not culled"| RunControl
    CheckCull -->|"Culled"| End["Return"]
    RunControl --> CheckType
    CheckType --> IsNode
    CheckType --> IsGeom
    IsNode --> RecurseChildren
    RecurseChildren --> RecurseStart
    IsGeom --> AddQueue
    AddQueue --> End
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:925-964]()

### Scene Flattening Process

The `renderScene()` method ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:925-931]()) initiates the flattening process:

1. **Reset Camera State**: The camera's plane state is reset to 0 to ensure proper frustum culling ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:927]())
2. **Recursive Traversal**: `renderSubScene()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:939-964]()) traverses the scene hierarchy
3. **Frustum Culling**: Each spatial checks if it's within the camera frustum using `checkCulling()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:941-943]())
4. **Control Execution**: Spatials run their controls via `runControlRender()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:944]())
5. **Geometry Queuing**: Visible geometries are added to the viewport's render queue ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:962]())

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:925-964]()

### Shadow Mode Handling

During scene graph traversal, the `RenderManager` handles shadow modes for each spatial. Geometries are placed in appropriate shadow queues based on their `ShadowMode` setting ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:914-918]()). Shadow casters don't need to be in the view frustum to cast shadows on visible receivers.

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:900-924]()

## Rendering Pipeline and Context

The `RenderManager` uses a pluggable pipeline architecture through the `RenderPipeline` and `PipelineContext` abstractions.

```mermaid
graph TB
    subgraph "Pipeline Architecture"
        RM["RenderManager"]
        DefaultPipe["defaultPipeline<br/>(ForwardPipeline)"]
        VP["ViewPort"]
        VPPipe["viewport.pipeline<br/>(optional)"]
    end
    
    subgraph "Context Management"
        ContextMap["contexts<br/>HashMap&lt;Class, PipelineContext&gt;"]
        DefaultCtx["DefaultPipelineContext<br/>(PipelineContext.class)"]
        UsedCtx["usedContexts<br/>LinkedList"]
        UsedPipe["usedPipelines<br/>LinkedList"]
    end
    
    subgraph "Pipeline Selection"
        GetPipeline["getPipeline()"]
        Check{"VP has pipeline?"}
        UseVPPipe["Use viewport pipeline"]
        UseDefault["Use default pipeline"]
    end
    
    RM --> DefaultPipe
    RM --> ContextMap
    RM --> UsedCtx
    RM --> UsedPipe
    
    ContextMap --> DefaultCtx
    
    VP --> VPPipe
    
    GetPipeline --> Check
    Check -->|"Yes"| UseVPPipe
    Check -->|"No"| UseDefault
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:94-97](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:134-149]()

### Pipeline Context System

The `RenderManager` maintains a registry of `PipelineContext` instances ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:94]()) that store state for different rendering pipelines:

- **Context Registration**: Contexts are registered by class type using `registerContext()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:221-227]())
- **Context Retrieval**: `getContext()` retrieves a registered context by type ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:169-171]())
- **Lazy Creation**: `getOrCreateContext()` creates and registers contexts on-demand ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:183-209]())

A default `PipelineContext` is registered during construction ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:145]()), which is used by the default `ForwardPipeline` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:114]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:94-227]()

### Pipeline Selection

When rendering a viewport, the pipeline is selected as follows:

1. Check if the viewport has a dedicated pipeline ([jme3-core/src/main/java/com/jme3/renderer/ViewPort.java:91]())
2. If yes, use the viewport's pipeline
3. If no, use the `RenderManager`'s default pipeline ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:114]())

The default pipeline can be set using `setPipeline()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:160-163]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:134-149]()

## Material and Technique Overrides

The `RenderManager` provides powerful override mechanisms for debugging and special effects by forcing specific materials, techniques, or render states globally.

```mermaid
graph TB
    subgraph "Override Types"
        FM["forcedMaterial<br/>Material"]
        FT["forcedTechnique<br/>String"]
        FRS["forcedRenderState<br/>RenderState"]
        FO["forcedOverrides<br/>SafeArrayList&lt;MatParamOverride&gt;"]
    end
    
    subgraph "Override Application Flow"
        RenderGeom["renderGeometry(geom)"]
        CheckFT{"forcedTechnique != null?"}
        HasTech{"Material has technique?"}
        UseFT["Use forcedTechnique"]
        CheckFM1{"forcedMaterial != null?"}
        UseFM1["Use forcedMaterial"]
        Skip["Skip rendering"]
        
        CheckFM2{"forcedMaterial != null?"}
        UseFM2["Use forcedMaterial"]
        UseGeomMat["Use geometry material"]
        
        Render["material.render(geom, lights, rm)"]
    end
    
    RenderGeom --> CheckFT
    CheckFT -->|"Yes"| HasTech
    CheckFT -->|"No"| CheckFM2
    
    HasTech -->|"Yes"| UseFT
    HasTech -->|"No"| CheckFM1
    
    CheckFM1 -->|"Yes"| UseFM1
    CheckFM1 -->|"No"| Skip
    
    UseFT --> Render
    UseFM1 --> Render
    
    CheckFM2 -->|"Yes"| UseFM2
    CheckFM2 -->|"No"| UseGeomMat
    
    UseFM2 --> Render
    UseGeomMat --> Render
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:748-835]()

### Forced Material

The forced material mechanism ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:535-546]()) allows rendering all geometries with a specific material, overriding their original materials:

- `setForcedMaterial(Material)` sets the material to force ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:535-540]())
- `getForcedMaterial()` returns the current forced material ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:542-546]())
- When set, all geometries use this material instead of their own ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:828-830]())

This is commonly used for:
- Debug visualization (e.g., wireframe mode, solid colors)
- Shadow map rendering (PreShadow technique)
- Special effects passes

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:535-546](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:828-830]()

### Forced Technique

The forced technique mechanism ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:598-616]()) forces a specific technique name to be used from the geometry's material:

- `setForcedTechnique(String)` sets the technique name to force ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:598-603]())
- `getForcedTechnique()` returns the current forced technique name ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:612-616]())
- If the material has the technique, it's used ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:799-819]())
- If not, the forced material is used as fallback ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:824-827]())
- If neither exists, the geometry is not rendered

This is used extensively for shadow rendering, where materials need to switch to "PreShadow" or "PostShadow" techniques ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:412-413]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:598-616](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:797-833]()

### Forced Render State

The forced render state ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:554-569]()) overrides the render state for all rendered materials:

- `setForcedRenderState(RenderState)` sets the render state to force ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:554-559]())
- `getForcedRenderState()` returns the current forced render state ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:565-569]())
- Overrides blend mode, depth test, face culling, etc.

Shadow renderers use this to force specific render states during shadow map generation ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:443]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:554-569]()

### Forced Material Parameter Overrides

Material parameter overrides ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:628-653]()) allow injecting parameters that take precedence over material and scene graph parameters:

- `addForcedMatParam(MatParamOverride)` adds a parameter override ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:628-633]())
- `removeForcedMatParam(MatParamOverride)` removes a parameter override ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:639-644]())
- `getForcedMatParams()` returns the list of forced parameters ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:649-653]())

The `RenderManager` automatically maintains a `BoundDrawBuffer` parameter override ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:131]()) for multi-target framebuffers ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:787-790]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:131](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:628-653](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:787-790]()

## Geometry Rendering

The `RenderManager` provides methods to render individual geometries and geometry lists with proper material and light management.

```mermaid
graph TD
    RG["renderGeometry(geom)"]
    Filter{"renderFilter != null<br/>and !test(geom)?"}
    GetLights["lightList = geom.getWorldLightList()"]
    CheckLF{"lightFilter != null?"}
    ApplyLF["Filter lights<br/>lightFilter.filterLights()"]
    
    RG2["renderGeometry(geom, lightList)"]
    
    PushDebug["renderer.pushDebugGroup(name)"]
    SetWorld{"geom.isIgnoreTransform()?"}
    UseIdentity["setWorldMatrix(IDENTITY)"]
    UseGeomWorld["setWorldMatrix(geom.getWorldMatrix())"]
    
    SetDrawBuffer["Set BoundDrawBuffer<br/>from framebuffer"]
    
    ApplyOverrides["Apply forced technique/<br/>material/render state"]
    
    MaterialRender["material.render(geom, lights, rm)"]
    PopDebug["renderer.popDebugGroup()"]
    
    RG --> Filter
    Filter -->|"Filtered out"| End["Return"]
    Filter -->|"Pass"| GetLights
    GetLights --> CheckLF
    CheckLF -->|"Yes"| ApplyLF
    CheckLF -->|"No"| RG2
    ApplyLF --> RG2
    
    RG2 --> Filter
    RG2 --> PushDebug
    PushDebug --> SetWorld
    SetWorld -->|"Yes"| UseIdentity
    SetWorld -->|"No"| UseGeomWorld
    UseIdentity --> SetDrawBuffer
    UseGeomWorld --> SetDrawBuffer
    SetDrawBuffer --> ApplyOverrides
    ApplyOverrides --> MaterialRender
    MaterialRender --> PopDebug
    PopDebug --> End
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:748-835]()

### Render Geometry Process

The `renderGeometry()` method ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:748-762]()) handles rendering a single geometry:

1. **Render Filtering**: Check optional render filter ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:750-752]())
2. **Light Collection**: Get the geometry's world light list ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:754]())
3. **Light Filtering**: Apply optional light filter ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:755-759]())
4. **Delegate Rendering**: Call the version with explicit lights ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:761]())

The two-argument version ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:772-835]()) performs the actual rendering:

1. **Debug Grouping**: Push debug marker for profiling ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:778]())
2. **World Matrix**: Set appropriate world matrix ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:779-783]())
3. **Draw Buffer**: Update BoundDrawBuffer for multi-target FBOs ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:787-790]())
4. **Material Selection**: Apply forced material/technique or use geometry's material ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:792-833]())
5. **Render**: Delegate to material's render method ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:815]())
6. **Cleanup**: Pop debug marker ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:834]())

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:748-835]()

### Geometry List Rendering

The `renderGeometryList()` method ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:848-852]()) iterates through a `GeometryList` and renders each geometry:

```java
for (int i = 0; i < gl.size(); i++) {
    renderGeometry(gl.get(i));
}
```

This is used internally when rendering render queue buckets.

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:848-852]()

### Scene Preloading

The `preloadScene()` method ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:867-894]()) uploads assets to the GPU before first render to avoid stuttering:

1. Recursively traverse the scene hierarchy ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:868-874]())
2. For each geometry, preload its material ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:882]())
3. Upload mesh vertex buffers to the GPU ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:883-892]())

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:867-894]()

## Scene Processor Integration

`SceneProcessor` instances attached to `ViewPort`s receive lifecycle callbacks during rendering, allowing them to inject custom rendering passes.

```mermaid
graph TB
    subgraph "SceneProcessor Lifecycle"
        Init["initialize(rm, vp)"]
        Reshape["reshape(vp, w, h)"]
        PreFrame["preFrame(tpf)"]
        PostQueue["postQueue(rq)"]
        PostFrame["postFrame(fb)"]
        Cleanup["cleanup()"]
    end
    
    subgraph "Example: Shadow Renderer"
        SR["AbstractShadowRenderer"]
        SRPostQueue["postQueue()<br/>- Set forced material<br/>- Render shadow maps<br/>- Restore state"]
        SRPostFrame["postFrame()<br/>- Set material params<br/>- Render receivers<br/>- Clear params"]
    end
    
    subgraph "RenderManager Integration"
        NotifyReshape["notifyReshape(vp, w, h)"]
        CheckInit{"proc.isInitialized()?"}
        CallInit["proc.initialize(rm, vp)"]
        CallReshape["proc.reshape(vp, w, h)"]
    end
    
    Init --> Reshape
    Reshape --> PreFrame
    PreFrame --> PostQueue
    PostQueue --> PostFrame
    PostFrame --> Cleanup
    
    SR --> SRPostQueue
    SR --> SRPostFrame
    
    NotifyReshape --> CheckInit
    CheckInit -->|"No"| CallInit
    CheckInit -->|"Yes"| CallReshape
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:456-476](), [jme3-core/src/main/java/com/jme3/post/SceneProcessor.java]()

### SceneProcessor Callbacks

Each `SceneProcessor` receives the following callbacks:

| Callback | Purpose | When Called |
|----------|---------|-------------|
| `initialize(RenderManager, ViewPort)` | Initialize processor resources | First time or when not initialized |
| `reshape(ViewPort, int, int)` | Handle viewport size changes | After initialization when size changes |
| `rescale(ViewPort, float, float)` | Handle display scaling | When DPI scaling changes |
| `preFrame(float)` | Update state before rendering | Each frame before queue processing |
| `postQueue(RenderQueue)` | Inject rendering after queue processing | Each frame after scene flattening |
| `postFrame(FrameBuffer)` | Inject rendering after main pass | Each frame after viewport rendering |
| `cleanup()` | Release resources | When removed from viewport |

**Sources:** [jme3-core/src/main/java/com/jme3/post/SceneProcessor.java]()

### Shadow Renderer Example

Shadow renderers (`AbstractShadowRenderer`, `DirectionalLightShadowRenderer`, etc.) are `SceneProcessor` implementations that demonstrate typical usage:

**In `postQueue()` ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:401-431]()**:
1. Update shadow cameras based on view camera
2. Set forced material to "PreShadow" material ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:412]())
3. Set forced technique to "PreShadow" ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:413]())
4. For each shadow map:
   - Switch to shadow camera and framebuffer
   - Render shadow casters ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:448]())
5. Restore render state and camera ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:427-430]())

**In `postFrame()` ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:488-522]()**:
1. Set shadow material parameters on receiving geometries
2. Optionally force material for receivers without shadow technique ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:505]())
3. Force "PostShadow" technique ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:509]())
4. Render shadow receivers ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:512]())
5. Clear forced state and material params ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:514-517]())

**Sources:** [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:401-522]()

## Uniform Binding Management

The `RenderManager` manages shader uniform bindings through the `UniformBindingManager`, which provides automatic values for built-in uniforms.

```mermaid
graph LR
    subgraph "Uniform Binding System"
        UBM["uniformBindingManager<br/>UniformBindingManager"]
        WorldMatrix["World Matrix"]
        ViewMatrix["View Matrix"]
        ProjMatrix["Projection Matrix"]
        NormalMatrix["Normal Matrix"]
        TimeParams["Time Parameters"]
        CameraParams["Camera Parameters"]
    end
    
    subgraph "RenderManager Methods"
        SetWorld["setWorldMatrix(Matrix4f)"]
        SetCamera["setCamera(Camera)"]
        SetTimer["setTimer(Timer)"]
        Update["updateUniformBindings(Shader)"]
    end
    
    subgraph "Material Rendering"
        MatRender["Material.render()"]
        SelectTech["selectTechnique()"]
        SetUniforms["Set uniform values"]
        CallUpdate["rm.updateUniformBindings(shader)"]
        RenderMesh["Render mesh"]
    end
    
    SetWorld --> UBM
    SetCamera --> UBM
    SetTimer --> UBM
    
    UBM --> WorldMatrix
    UBM --> ViewMatrix
    UBM --> ProjMatrix
    UBM --> NormalMatrix
    UBM --> TimeParams
    UBM --> CameraParams
    
    MatRender --> SelectTech
    SelectTech --> SetUniforms
    SetUniforms --> CallUpdate
    CallUpdate --> Update
    Update --> RenderMesh
```

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:90](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:702-715]()

### World Matrix Management

The world matrix is set before rendering each geometry:

- `setWorldMatrix(Matrix4f)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:702-704]()): Sets the current world transformation matrix
- Identity matrix is used for geometries with `ignoreTransform` set to true ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:779-783]())
- The geometry's world matrix is used otherwise

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:702-704](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:779-783]()

### Camera and Timer Management

- `setCamera(Camera, boolean)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:987-1039]()): Updates camera and camera-related uniforms
- `setTimer(Timer)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:577-579]()): Sets the timer for time-based uniforms

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:577-579](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:987-1039]()

### Uniform Binding Update

The `updateUniformBindings()` method ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:713-715]()) updates all built-in shader uniforms with current values. This is called by materials during rendering to ensure uniforms have correct values before the draw call.

Built-in uniform bindings include:
- World, view, and projection matrices
- Combined world-view-projection matrices
- Normal matrices
- Camera position and direction
- Time and frame count
- Resolution and aspect ratio

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:713-715]()

## Light Filtering

The `RenderManager` supports optional light filtering to cull lights per-geometry before rendering.

### Light Filter Interface

- `getLightFilter()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:1118-1120]()): Returns the current light filter
- `setLightFilter(LightFilter)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:1126-1128]()): Sets the light filter to use

When a `LightFilter` is set, it's called during `renderGeometry()` to filter the geometry's light list ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:755-759]()).

Shadow renderers temporarily disable the light filter during shadow map rendering to ensure all shadow casters are rendered ([jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:446-449]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:1118-1128](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:755-759](), [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:446-449]()

## Render Queue Management

Each `ViewPort` maintains a `RenderQueue` ([jme3-core/src/main/java/com/jme3/renderer/ViewPort.java:79]()) that sorts geometries into buckets for efficient rendering.

### Queue Buckets

The `RenderQueue` organizes geometries into buckets ([jme3-core/src/main/java/com/jme3/renderer/queue/RenderQueue.java:74-126]()):

| Bucket | Purpose | Sorting |
|--------|---------|---------|
| `Opaque` | Normal opaque objects | Material grouping, front-to-back |
| `Transparent` | Alpha-blended objects | Back-to-front |
| `Sky` | Sky/background | No depth testing |
| `Translucent` | Post-processed transparent | Back-to-front, after post-processing |
| `Gui` | 2D GUI elements | Back-to-front by Z-value |

Each bucket can have a custom `GeometryComparator` set via `setGeometryComparator()` ([jme3-core/src/main/java/com/jme3/renderer/queue/RenderQueue.java:189-209]()).

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/queue/RenderQueue.java:46-233]()

### Translucent Bucket Handling

The `RenderManager` has special handling for the translucent bucket:

- `isHandleTranslucentBucket()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:678-680]()): Checks if automatic translucent rendering is enabled
- `setHandleTranslucentBucket(boolean)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:689-691]()): Enables/disables automatic translucent bucket rendering

When disabled, the translucent bucket is not automatically rendered, allowing custom handling by scene processors or the application.

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:678-691]()

## Integration with Application

The `RenderManager` is typically created and managed by the application's context (`JmeContext`). Applications interact with it through the `Application` class or `SimpleApplication`.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application/SimpleApplication"]
        InitApp["initialize()"]
        UpdateApp["update(tpf)"]
        RenderApp["render()"]
    end
    
    subgraph "Context Layer"
        Context["JmeContext<br/>(LwjglWindow)"]
        CreateRM["Create RenderManager"]
    end
    
    subgraph "RenderManager"
        RM["RenderManager"]
        MainVP["Main ViewPort"]
        GuiVP["GUI ViewPort"]
        RenderAllVP["renderViewPorts()"]
    end
    
    subgraph "Scene Setup"
        RootNode["rootNode"]
        GuiNode["guiNode"]
        AttachSpatials["Attach spatials"]
    end
    
    Context --> CreateRM
    CreateRM --> RM
    
    App --> InitApp
    InitApp --> RootNode
    InitApp --> GuiNode
    InitApp --> AttachSpatials
    
    App --> UpdateApp
    UpdateApp --> RenderApp
    
    RenderApp --> RenderAllVP
    
    RootNode --> MainVP
    GuiNode --> GuiVP
    
    RenderAllVP --> MainVP
    RenderAllVP --> GuiVP
```

**Sources:** Context initialization varies by platform, but typically follows the pattern in `LwjglWindow` or similar context implementations. For example, `AndroidHarnessFragment` ([jme3-android/src/main/java/com/jme3/app/AndroidHarnessFragment.java:103-105]()) initializes the application and its context.

### Application Access

Applications access the `RenderManager` through:

- `Application.getRenderManager()`: Returns the application's render manager
- ViewPorts are typically accessed through:
  - `Application.getViewPort()`: Main 3D viewport
  - `Application.getGuiViewPort()`: GUI overlay viewport

The application's update loop calls rendering methods on the `RenderManager`, which then processes all attached viewports.

**Sources:** Application integration is described in the overall architecture diagrams.

## Profiling and Statistics

The `RenderManager` integrates with profiling systems to track rendering performance.

### AppProfiler Integration

- `setAppProfiler(AppProfiler)` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:588-590]()): Sets the profiler for performance tracking
- `getProfiler()` ([jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:234-236]()): Returns the current profiler

When a profiler is set, the `RenderManager` generates profiling events for different rendering steps, allowing detailed performance analysis.

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:107](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:234-236](), [jme3-core/src/main/java/com/jme3/renderer/RenderManager.java:588-590]()

### Statistics Tracking

The underlying `Renderer` maintains `Statistics` ([jme3-core/src/main/java/com/jme3/renderer/Statistics.java:47-383]()) that track:

- Number of objects rendered
- Triangle and vertex counts
- Shader switches
- Texture binds
- Framebuffer switches
- Uniform sets
- Memory usage (shaders, textures, framebuffers)

These statistics can be retrieved via `Renderer.getStatistics()` and are automatically updated during rendering operations.

**Sources:** [jme3-core/src/main/java/com/jme3/renderer/Statistics.java:40-383]()

---

# Page: Lighting and PBR

# Lighting and PBR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/animation/AnimEventListener.java
- jme3-core/src/main/java/com/jme3/animation/LoopMode.java
- jme3-core/src/main/java/com/jme3/environment/EnvironmentCamera.java
- jme3-core/src/main/java/com/jme3/environment/EnvironmentProbeControl.java
- jme3-core/src/main/java/com/jme3/environment/FastLightProbeFactory.java
- jme3-core/src/main/java/com/jme3/environment/LightProbeFactory.java
- jme3-core/src/main/java/com/jme3/environment/baker/EnvBaker.java
- jme3-core/src/main/java/com/jme3/environment/baker/GenericEnvBaker.java
- jme3-core/src/main/java/com/jme3/environment/baker/IBLEnvBaker.java
- jme3-core/src/main/java/com/jme3/environment/baker/IBLEnvBakerLight.java
- jme3-core/src/main/java/com/jme3/environment/baker/IBLGLEnvBaker.java
- jme3-core/src/main/java/com/jme3/environment/baker/IBLGLEnvBakerLight.java
- jme3-core/src/main/java/com/jme3/environment/baker/IBLHybridEnvBakerLight.java
- jme3-core/src/main/java/com/jme3/environment/generation/IrradianceSphericalHarmonicsGenerator.java
- jme3-core/src/main/java/com/jme3/environment/generation/PrefilteredEnvMapFaceGenerator.java
- jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java
- jme3-core/src/main/java/com/jme3/environment/util/LightsDebugState.java
- jme3-core/src/main/java/com/jme3/input/event/JoyButtonEvent.java
- jme3-core/src/main/java/com/jme3/light/AmbientLight.java
- jme3-core/src/main/java/com/jme3/light/BasicProbeBlendingStrategy.java
- jme3-core/src/main/java/com/jme3/light/DefaultLightFilter.java
- jme3-core/src/main/java/com/jme3/light/DirectionalLight.java
- jme3-core/src/main/java/com/jme3/light/Light.java
- jme3-core/src/main/java/com/jme3/light/LightFilter.java
- jme3-core/src/main/java/com/jme3/light/LightList.java
- jme3-core/src/main/java/com/jme3/light/LightProbe.java
- jme3-core/src/main/java/com/jme3/light/LightProbeBlendingStrategy.java
- jme3-core/src/main/java/com/jme3/light/PointLight.java
- jme3-core/src/main/java/com/jme3/light/SpotLight.java
- jme3-core/src/main/java/com/jme3/shader/UniformBinding.java
- jme3-core/src/main/java/com/jme3/shader/UniformBindingManager.java
- jme3-core/src/main/java/com/jme3/util/mikktspace/MikkTSpaceContext.java
- jme3-core/src/main/java/com/jme3/util/mikktspace/MikkTSpaceImpl.java
- jme3-core/src/main/java/com/jme3/util/mikktspace/MikktspaceTangentGenerator.java
- jme3-core/src/main/resources/Common/IBL/IBLKernels.frag
- jme3-core/src/main/resources/Common/IBL/Math.glsl
- jme3-core/src/main/resources/Common/IBLSphH/IBLSphH.frag
- jme3-core/src/main/resources/Common/IBLSphH/IBLSphH.j3md
- jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag
- jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md
- jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.vert
- jme3-core/src/main/resources/Common/MatDefs/Misc/ShowNormals.j3md
- jme3-core/src/main/resources/Common/MatDefs/Misc/ShowNormals.vert
- jme3-core/src/main/resources/Common/ShaderLib/Instancing.glsllib
- jme3-core/src/main/resources/Common/ShaderLib/Math.glsllib
- jme3-core/src/main/resources/Common/ShaderLib/PBR.glsllib
- jme3-core/src/main/resources/Common/ShaderLib/module/Light.glsl
- jme3-core/src/main/resources/Common/ShaderLib/module/PBRSurface.glsl
- jme3-core/src/main/resources/Common/ShaderLib/module/pbrlighting/PBRLightingUtils.glsllib
- jme3-core/src/test/java/com/jme3/util/TestIssue1909.java
- jme3-core/src/test/java/com/jme3/util/TestIssue1919.java
- jme3-effects/src/main/java/com/jme3/water/WaterUtils.java
- jme3-effects/src/main/resources/Common/MatDefs/Post/Downsample.frag
- jme3-effects/src/main/resources/Common/MatDefs/Post/Posterization.frag
- jme3-examples/src/main/java/jme3test/light/ShadowTestUIManager.java
- jme3-examples/src/main/java/jme3test/light/TestGlobalLight.java
- jme3-examples/src/main/java/jme3test/light/pbr/RefEnv.java
- jme3-examples/src/main/java/jme3test/light/pbr/TestPBRLighting.java
- jme3-examples/src/main/java/jme3test/light/pbr/TestPBRSimple.java
- jme3-examples/src/main/java/jme3test/light/pbr/TestPBRValidation.java
- jme3-examples/src/main/java/jme3test/model/anim/EraseTimer.java
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/Modular/AfflictionLib.glsllib
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/Modular/PBRTerrainUtils.glsllib
- jme3-testdata/src/main/resources/Models/Tank/Tank_Occ_Rough_Metal.png
- jme3-testdata/src/main/resources/Models/Tank/tank.j3m
- jme3-testdata/src/main/resources/Scenes/PBR/spheres.j3o

</details>



This document describes jMonkeyEngine's Physically Based Rendering (PBR) lighting system, including direct lighting, image-based lighting (IBL), light probes, environment mapping, and the mathematical foundations that enable realistic material rendering. For information about the Material System itself and material definitions, see [Material System](#2.3). For shadow rendering techniques, see [Shadow System](#3.4).

## Overview

jMonkeyEngine's PBR implementation provides physically accurate lighting through:
- **Direct Lighting**: Directional, point, and spot lights with Cook-Torrance BRDF
- **Image-Based Lighting (IBL)**: Environment probes for indirect diffuse and specular
- **Spherical Harmonics**: Efficient irradiance representation for diffuse IBL
- **Prefiltered Environment Maps**: Specular IBL with varying roughness levels

The system uses `Common/MatDefs/Light/PBRLighting.j3md` as the primary material definition, which supports both metallic/roughness and specular/glossiness workflows.

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:1-336](), [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag:1-71]()

## PBR Material Workflow

### Material Definition Structure

```mermaid
graph TB
    subgraph "PBRLighting.j3md"
        MatDef["MaterialDef<br/>PBR Lighting"]
        
        BaseParams["Base Parameters<br/>BaseColor, Metallic<br/>Roughness, Emissive"]
        
        TextureParams["Texture Parameters<br/>BaseColorMap, MetallicMap<br/>RoughnessMap, NormalMap<br/>EmissiveMap"]
        
        Technique["Technique<br/>LightMode: SinglePassAndImageBased"]
        
        Shaders["Shaders<br/>PBRLighting.vert<br/>PBRLighting.frag"]
    end
    
    MatDef --> BaseParams
    MatDef --> TextureParams
    MatDef --> Technique
    Technique --> Shaders
    
    subgraph "Alternative Workflow"
        SpecGloss["UseSpecGloss: true<br/>SpecularMap<br/>GlossinessMap"]
    end
    
    MatDef --> SpecGloss
```

The `PBRLighting.j3md` material definition supports two workflows:
- **Metallic/Roughness**: Standard PBR workflow with metallic (0-1) and roughness (0-1) parameters
- **Specular/Glossiness**: Alternative workflow controlled by `UseSpecGloss` parameter

Key material parameters:
- `BaseColor` / `BaseColorMap`: Base albedo color (sRGB)
- `Metallic` / `MetallicMap`: Metallic factor (0 = dielectric, 1 = metal)
- `Roughness` / `RoughnessMap`: Surface roughness (0 = smooth, 1 = rough)
- `MetallicRoughnessMap`: Combined texture (r=AO, g=roughness, b=metallic)
- `NormalMap`: Tangent-space normal map
- `Emissive` / `EmissiveMap`: Self-illumination

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:3-159]()

## Direct Lighting System

### BRDF Implementation

```mermaid
graph LR
    subgraph "PBRLightingUtils_computeDirectLightContribution"
        Input["Surface Data<br/>normal, roughness<br/>metallic, baseColor"]
        
        BRDF["Cook-Torrance BRDF"]
        
        D["GGX Distribution<br/>D(h)"]
        G["Schlick-GGX Geometry<br/>G(v,l)"]
        F["Schlick Fresnel<br/>F(v,h)"]
        
        Diffuse["Lambert Diffuse<br/>(1-F) * baseColor"]
        Specular["Specular<br/>D*G*F / 4*NoV*NoL"]
        
        Output["outDiffuse<br/>outSpecular"]
    end
    
    Input --> BRDF
    BRDF --> D
    BRDF --> G
    BRDF --> F
    D --> Specular
    G --> Specular
    F --> Specular
    F --> Diffuse
    Diffuse --> Output
    Specular --> Output
```

The direct lighting calculation uses the Cook-Torrance microfacet BRDF model implemented in `PBR.glsllib`:

**GGX Normal Distribution Function** (D term):
```
D = α² / (π * ((NoH² * (α² - 1) + 1)²))
```
where α = roughness²

**Schlick-GGX Geometry Function** (G term):
Uses optimized UE4 formulation where k = α/2:
```
G = 1 / ((NoV + sqrt((NoV - NoV*k)*NoV + k)) * (NoL + sqrt((NoL - NoL*k)*NoL + k)))
```

**Schlick Fresnel Approximation** (F term):
```
F = F0 + (1 - F0) * (2^((-5.55473*VoH - 6.98316) * VoH))
```

Sources: [jme3-core/src/main/resources/Common/ShaderLib/PBR.glsllib:54-114]()

### Light Data Packing

```mermaid
graph TB
    subgraph "SinglePassAndImageBasedLightingLogic"
        LightList["LightList<br/>lights"]
        
        Packing["Light Data Packing<br/>g_LightData uniform"]
        
        DirectionalData["Directional Light<br/>vec4[3]:<br/>[0] color.rgb, type.a<br/>[1] direction.xyz, -1<br/>[2] padding"]
        
        PointData["Point Light<br/>vec4[3]:<br/>[0] color.rgb, type.a<br/>[1] position.xyz, invRadius<br/>[2] padding"]
        
        SpotData["Spot Light<br/>vec4[3]:<br/>[0] color.rgb, type.a<br/>[1] position.xyz, invRange<br/>[2] direction.xyz, angleCos"]
    end
    
    LightList --> Packing
    Packing --> DirectionalData
    Packing --> PointData
    Packing --> SpotData
```

The `SinglePassAndImageBasedLightingLogic` class packs light data into a `vec4 g_LightData[NB_LIGHTS*3]` uniform array. Each light occupies 3 vec4 entries containing color, type, position/direction, and attenuation parameters.

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag:19-20]()

### Specular Anti-Aliasing

The PBR shader supports geometric specular anti-aliasing to reduce aliasing artifacts on high-frequency normal maps:

```
float Specular_Anti_Aliasing(vec3 normal, vec3 half_vector, float alpha, float sigma, float kappa)
{
    vec3 dndu = dFdx(normal);
    vec3 dndv = dFdy(normal);
    float variance = sigma² * (dot(dndu, dndu) + dot(dndv, dndv));
    float kernel_roughness = min(kappa, variance);
    return sqrt(alpha² + kernel_roughness);
}
```

Controlled by material parameters:
- `UseSpecularAA`: Enable/disable (default: true)
- `SpecularAASigma`: Variance strength
- `SpecularAAKappa`: Maximum roughness offset

Sources: [jme3-core/src/main/resources/Common/ShaderLib/PBR.glsllib:9-22](), [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:60-64]()

## Image-Based Lighting

### Light Probe System Architecture

```mermaid
graph TB
    subgraph "Light Probe Pipeline"
        EnvCam["EnvironmentCamera<br/>snapshot()"]
        Scene["Scene Root"]
        
        RawCubeMap["Raw Cube Map<br/>TextureCubeMap<br/>6 faces RGB16F"]
        
        Factory["LightProbeFactory<br/>makeProbe()"]
        
        SHGen["IrradianceSphericalHarmonicsGenerator<br/>9 SH coefficients<br/>for diffuse"]
        
        PEMGen["PrefilteredEnvMapFaceGenerator<br/>6 faces x N mips<br/>for specular"]
        
        Probe["LightProbe<br/>ready = true"]
        
        RenderUse["Render Usage<br/>g_PrefEnvMap<br/>g_ShCoeffs"]
    end
    
    EnvCam --> Scene
    Scene --> RawCubeMap
    RawCubeMap --> Factory
    
    Factory --> SHGen
    Factory --> PEMGen
    
    SHGen --> Probe
    PEMGen --> Probe
    
    Probe --> RenderUse
```

The IBL pipeline consists of three stages:
1. **Capture**: `EnvironmentCamera` renders the scene to a cube map
2. **Processing**: `LightProbeFactory` generates spherical harmonics and prefiltered maps
3. **Usage**: `LightProbe` provides IBL data to the shader

Sources: [jme3-core/src/main/java/com/jme3/environment/EnvironmentCamera.java:53-408](), [jme3-core/src/main/java/com/jme3/environment/LightProbeFactory.java:73-326]()

### LightProbe Structure

```mermaid
graph LR
    subgraph "LightProbe Class"
        Position["position: Vector3f<br/>World-space location"]
        
        Area["area: ProbeArea<br/>SphereProbeArea or<br/>OrientedBoxProbeArea"]
        
        SH["shCoefficients: Vector3f[9]<br/>Spherical harmonics<br/>for diffuse IBL"]
        
        PEM["prefilteredEnvMap: TextureCubeMap<br/>Prefiltered environment<br/>for specular IBL"]
        
        Ready["ready: boolean<br/>Maps computed?"]
        
        UniformMatrix["getUniformMatrix()<br/>4x4 matrix encoding<br/>position, rotation,<br/>scale, radius, mipCount"]
    end
    
    Position --> UniformMatrix
    Area --> UniformMatrix
    SH --> Shader["Shader: g_ShCoeffs"]
    PEM --> Shader2["Shader: g_PrefEnvMap"]
    Ready --> Shader
```

The `LightProbe` encodes its data in a special 4x4 matrix format for the shader:
```
| ax bx cx px |
| ay by cy py |
| az bz cz pz |
| sx sy sz sp |
```
Where:
- `(ax,ay,az)`, `(bx,by,bz)`, `(cx,cy,cz)`: Rotation matrix (identity for spherical probes)
- `(px,py,pz)`: Position in world space
- `(sx,sy,sz)`: Scale/extent (for oriented box probes)
- `sp`: Packed value = nbMipMaps + 1/radius

Sources: [jme3-core/src/main/java/com/jme3/light/LightProbe.java:117-157]()

### Probe Area Types

jMonkeyEngine supports two probe area types:

| Area Type | Class | Use Case | Parallax Correction |
|-----------|-------|----------|---------------------|
| Spherical | `SphereProbeArea` | Outdoor environments, general use | Spherical |
| Oriented Box | `OrientedBoxProbeArea` | Indoor rooms, corridors | Oriented bounding box |

The area type affects parallax correction in the shader, which adjusts the reflection vector based on the probe's position and bounds to reduce artifacts.

Sources: [jme3-core/src/main/java/com/jme3/light/LightProbe.java:84-231]()

## Spherical Harmonics

### SH Coefficient Generation

```mermaid
graph TB
    subgraph "Spherical Harmonics Generation"
        CubeMap["Input Cube Map<br/>6 faces"]
        
        Iterate["For each pixel (x,y,face)"]
        
        TexelVec["getSolidAngleAndVector()<br/>texel direction + solid angle"]
        
        SHBasis["evalShBasis()<br/>9 basis functions<br/>Y₀₀, Y₁₋₁, Y₁₀, Y₁₁,<br/>Y₂₋₂, Y₂₋₁, Y₂₀, Y₂₁, Y₂₂"]
        
        Accumulate["Accumulate:<br/>shCoef[i] += color * shBasis[i] * solidAngle"]
        
        Normalize["Normalize by 4π / totalWeight"]
        
        Result["9 RGB coefficients<br/>Vector3f[9]"]
    end
    
    CubeMap --> Iterate
    Iterate --> TexelVec
    TexelVec --> SHBasis
    TexelVec --> Accumulate
    SHBasis --> Accumulate
    Accumulate --> Normalize
    Normalize --> Result
```

Spherical harmonics provide an efficient representation of diffuse irradiance. The system uses 9 coefficients (3 bands) per color channel, computed by `EnvMapUtils.getSphericalHarmonicsCoefficents()`:

**Basis Functions:**
```
Y₀₀ = 1 / (2√π)
Y₁₋₁ = -(√(3/π) * y) / 2
Y₁₀ = (√(3/π) * z) / 2
Y₁₁ = -(√(3/π) * x) / 2
Y₂₋₂ = (√(15/π) * x * y) / 2
Y₂₋₁ = -(√(15/π) * y * z) / 2
Y₂₀ = (√(5/π) * (-1 + 3z²)) / 4
Y₂₁ = -(√(15/π) * x * z) / 2
Y₂₂ = √(15/π) * (x² - y²) / 4
```

The shader reconstructs irradiance using `sphericalHarmonics()` function which evaluates these basis functions with the surface normal.

Sources: [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:431-482](), [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:491-510](), [jme3-core/src/main/resources/Common/ShaderLib/PBR.glsllib:31-51]()

### SH Band Factors

The system applies windowing coefficients to reduce ringing artifacts:
```
shBandFactor = {1.0, 2/3, 2/3, 2/3, 1/4, 1/4, 1/4, 1/4, 1/4}
```

These factors, described in Peter-Pike Sloan's paper "Stupid Spherical Harmonics Tricks", are applied via `EnvMapUtils.prepareShCoefs()` before passing to the shader.

Sources: [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:68-70](), [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:512-533]()

## Prefiltered Environment Maps

### Generation Pipeline

```mermaid
graph TB
    subgraph "PEM Generation"
        Input["Raw Environment Map<br/>TextureCubeMap"]
        
        MipLevels["Generate Multiple Mip Levels<br/>Level 0 → roughness 0.0<br/>Level N → roughness 1.0"]
        
        FaceGen["PrefilteredEnvMapFaceGenerator<br/>For each face (6 total)"]
        
        Importance["Importance Sampling<br/>GGX distribution<br/>Hammersley sequence"]
        
        Filter["prefilterEnvMapTexel()<br/>Monte Carlo integration"]
        
        Output["Prefiltered Cube Map<br/>6 faces x N mips"]
    end
    
    Input --> MipLevels
    MipLevels --> FaceGen
    FaceGen --> Importance
    Importance --> Filter
    Filter --> Output
```

The prefiltered environment map (PEM) stores pre-convolved specular reflections for different roughness levels. Each mip level corresponds to a roughness value:
```
roughness = sqrt(mipLevel / (totalMips - 1))
```

The generation uses importance sampling with the GGX distribution to efficiently sample the hemisphere.

Sources: [jme3-core/src/main/java/com/jme3/environment/generation/PrefilteredEnvMapFaceGenerator.java:58-357]()

### Importance Sampling

```mermaid
graph LR
    subgraph "GGX Importance Sampling"
        Xi["Hammersley Point<br/>quasi-random (ξ₁, ξ₂)"]
        
        Spherical["Spherical Coordinates<br/>θ = acos(sqrt((1-ξ₁)/(1+(α²-1)ξ₁)))<br/>φ = 2π * ξ₂"]
        
        LocalH["Local Half Vector<br/>H = (sin(θ)cos(φ), sin(θ)sin(φ), cos(θ))"]
        
        WorldH["Transform to World Space<br/>using TBN matrix"]
        
        L["Reflection Vector<br/>L = 2(V·H)H - V"]
        
        Sample["Sample Environment Map<br/>at computed mip level"]
    end
    
    Xi --> Spherical
    Spherical --> LocalH
    LocalH --> WorldH
    WorldH --> L
    L --> Sample
```

The importance sampling implementation uses:
- **Hammersley sequence**: Low-discrepancy quasi-random points via `EnvMapUtils.getHammersleyPoint()`
- **GGX distribution**: Biases samples toward specular lobe based on roughness
- **Multiple rotations**: High-quality mode rotates samples to reduce banding

For fast generation, typically 1-64 samples per texel. High-quality mode uses 18 rotations per sample.

Sources: [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:536-560](), [jme3-core/src/main/java/com/jme3/environment/generation/PrefilteredEnvMapFaceGenerator.java:205-266](), [jme3-core/src/main/java/com/jme3/environment/generation/PrefilteredEnvMapFaceGenerator.java:339-355]()

## Shader Integration

### Fragment Shader Flow

```mermaid
graph TB
    subgraph "PBRLighting.frag"
        Start["main()"]
        
        ReadSurface["PBRLightingUtils_readPBRSurface()<br/>Sample textures<br/>Calculate base parameters"]
        
        PreCalc["PBRLightingUtils_calculatePreLightingValues()<br/>F0, perceptual roughness, etc."]
        
        DirectLoop["For each light<br/>PBRLightingUtils_computeDirectLightContribution()"]
        
        IBL["PBRLightingUtils_computeProbesContribution()<br/>Spherical harmonics (diffuse)<br/>Prefiltered env map (specular)"]
        
        Combine["Combine Results<br/>direct + env + baked + emission"]
        
        Output["gl_FragColor"]
    end
    
    Start --> ReadSurface
    ReadSurface --> PreCalc
    PreCalc --> DirectLoop
    DirectLoop --> IBL
    IBL --> Combine
    Combine --> Output
```

The main fragment shader `PBRLighting.frag` delegates to utility functions defined in `PBRLightingUtils.glsllib`, which provides a modular API for PBR lighting calculations.

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag:26-70]()

### Probe Contribution Calculation

The `renderProbe()` function in `PBR.glsllib` calculates IBL contribution:

**Diffuse Component:**
```glsl
vec3 indirectDiffuse = sphericalHarmonics(normal.xyz, shCoeffs) * diffuseColor.rgb;
```

**Specular Component:**
```glsl
vec3 dominantR = getSpecularDominantDir(normal, reflectionVec, roughness²);
float Lod = sqrt(roughness) * (nbMipMaps - 1.0);
vec3 PrefilteredColor = textureCubeLod(prefEnvMap, dominantR, Lod).rgb;
vec3 specular = PrefilteredColor * integrateBRDFApprox(specularColor, roughness, NoV);
```

**Parallax Correction:**
For oriented box probes, the shader performs ray-box intersection to correct the reflection vector based on probe bounds.

**Probe Blending:**
The system supports up to 3 probes simultaneously, blending based on distance from probe center using a normalized distance field (NDF).

Sources: [jme3-core/src/main/resources/Common/ShaderLib/PBR.glsllib:165-249]()

## Environment Camera

### Capture Process

```mermaid
graph LR
    subgraph "EnvironmentCamera Capture"
        Init["initialize()<br/>Create 6 cameras<br/>90° FOV each"]
        
        Snapshot["snapshot(scene, callback)<br/>Add to job queue"]
        
        Render["render()<br/>For each face:<br/>- Attach scene<br/>- Render viewport<br/>- Read framebuffer"]
        
        Assemble["Assemble Cube Map<br/>EnvMapUtils.makeCubeMap()"]
        
        GenMips["MipMapGenerator.generateMipMaps()"]
        
        Callback["callback.done(cubeMap)"]
    end
    
    Init --> Snapshot
    Snapshot --> Render
    Render --> Assemble
    Assemble --> GenMips
    GenMips --> Callback
```

The `EnvironmentCamera` class captures a 360° view of the scene:
1. Creates 6 cameras with 90° FOV facing each cube map direction
2. Renders each face to an offscreen framebuffer (typically 256x256 RGB16F)
3. Reads pixels from GPU to CPU using `readFrameBufferWithFormat()`
4. Assembles into a `TextureCubeMap` with mip maps
5. Invokes callback for further processing

The camera uses predefined axis configurations for each face:
- PositiveX: left=(0,0,1), up=(0,-1,0), dir=(1,0,0)
- NegativeX: left=(0,0,-1), up=(0,-1,0), dir=(-1,0,0)
- And so on for remaining faces...

Sources: [jme3-core/src/main/java/com/jme3/environment/EnvironmentCamera.java:174-199](), [jme3-core/src/main/java/com/jme3/environment/EnvironmentCamera.java:293-311]()

## LightProbe Factory

### Asynchronous Generation

```mermaid
graph TB
    subgraph "LightProbeFactory.makeProbe()"
        Create["Create LightProbe<br/>Create prefiltered env map"]
        
        Capture["EnvironmentCamera.snapshot()<br/>Render scene to cube map"]
        
        Generate["generatePbrMaps()<br/>Spawn 7 threads"]
        
        Thread1["IrradianceSphericalHarmonicsGenerator<br/>Compute 9 SH coefficients"]
        
        Thread2_7["PrefilteredEnvMapFaceGenerator x6<br/>One per cube face"]
        
        JobState["JobState tracks progress<br/>7 tasks total"]
        
        Complete["All tasks complete<br/>probe.setReady(true)<br/>Shutdown executor"]
    end
    
    Create --> Capture
    Capture --> Generate
    Generate --> Thread1
    Generate --> Thread2_7
    Thread1 --> JobState
    Thread2_7 --> JobState
    JobState --> Complete
```

The `LightProbeFactory` uses a `ScheduledThreadPoolExecutor` with 7 threads to parallelize generation:
- 1 thread for spherical harmonics computation
- 6 threads for prefiltered environment map faces

Progress can be monitored via `JobProgressListener` callbacks:
- `start()`: Generation begins
- `progress(value)`: 0.0 to 1.0
- `step(message)`: Descriptive status
- `done(result)`: Complete with `LightProbe`

The probe is only marked `ready = true` when all processing completes.

Sources: [jme3-core/src/main/java/com/jme3/environment/LightProbeFactory.java:197-214](), [jme3-core/src/main/java/com/jme3/environment/LightProbeFactory.java:240-268]()

### Generation Types

Two generation quality levels are available:

| Type | Sample Rotations | Use Case |
|------|------------------|----------|
| `Fast` | 1 rotation | Real-time baking, prototyping |
| `HighQuality` | 18 rotations | Final quality, offline baking |

Specified via `EnvMapUtils.GenerationType` enum parameter.

Sources: [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:88-91](), [jme3-core/src/main/java/com/jme3/environment/generation/PrefilteredEnvMapFaceGenerator.java:211-212]()

## Usage Example

### Basic PBR Setup

```java
// Create PBR material
Material mat = new Material(assetManager, "Common/MatDefs/Light/PBRLighting.j3md");
mat.setColor("BaseColor", ColorRGBA.White);
mat.setFloat("Metallic", 0.0f);
mat.setFloat("Roughness", 0.5f);

// Add direct light
DirectionalLight sun = new DirectionalLight();
sun.setDirection(new Vector3f(-1, -1, -1).normalizeLocal());
sun.setColor(ColorRGBA.White);
rootNode.addLight(sun);

// Setup environment camera for IBL
EnvironmentCamera envCam = new EnvironmentCamera(256, new Vector3f(0, 0, 0));
stateManager.attach(envCam);

// Generate light probe
LightProbe probe = LightProbeFactory.makeProbe(envCam, rootNode, 
    new JobProgressAdapter<LightProbe>() {
        @Override
        public void done(LightProbe result) {
            System.out.println("Light probe ready");
        }
    });
probe.getArea().setRadius(100);
rootNode.addLight(probe);
```

Sources: [jme3-examples/src/main/java/jme3test/light/pbr/TestPBRLighting.java:80-196]()

### Material Parameter Reference

**Metallic/Roughness Workflow:**
- `BaseColor` (Color): Albedo color for dielectrics, reflectance for metals
- `Metallic` (Float): 0.0 = dielectric, 1.0 = metal
- `Roughness` (Float): 0.0 = smooth, 1.0 = rough
- `MetallicRoughnessMap` (Texture2D): r=AO (optional), g=roughness, b=metallic

**Specular/Glossiness Workflow:**
- `UseSpecGloss` (Boolean): Enable specular/glossiness mode
- `Specular` (Color): Specular reflectance
- `Glossiness` (Float): 0.0 = rough, 1.0 = smooth
- `SpecularGlossinessMap` (Texture2D): rgb=specular, a=glossiness

**Common Parameters:**
- `NormalMap` (Texture2D): Tangent-space normals
- `NormalScale` (Float): Normal map intensity
- `EmissiveMap` (Texture2D): Self-illumination
- `EmissivePower` / `EmissiveIntensity` (Float): Emission strength
- `LightMap` (Texture2D): Baked lighting or AO
- `AoStrength` (Float): Ambient occlusion intensity

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:3-159]()

## Advanced Features

### Debug Output Modes

The PBR shader supports debug visualization via the `DebugValuesMode` parameter:

| Mode | Output |
|------|--------|
| 0 | Albedo (unshaded) |
| 1 | Normals |
| 2 | Roughness |
| 3 | Metallic |
| 4 | Ambient occlusion |
| 5 | Emissive |
| 6 | Sun exposure |
| 7 | Alpha |
| 8 | Geometry normals |

This is useful for debugging material setup and texture authoring.

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:148-159](), [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag:73-75]()

### Parallax Mapping

PBR materials support parallax occlusion mapping:
- `ParallaxMap` (Texture2D): Height map
- `ParallaxHeight` (Float): Displacement scale (default: 0.05)
- `SteepParallax` (Boolean): Enable steep parallax mapping
- `PackedNormalParallax` (Boolean): Height in normal map alpha channel

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:56-73]()

### Multiple Light Probe Support

The shader supports blending between up to 3 light probes simultaneously:
- Probes are sorted by distance from geometry
- Blending uses normalized distance field based on probe area
- Each probe uses separate uniforms: `g_LightProbeData`, `g_LightProbeData2`, `g_LightProbeData3`

This enables smooth transitions in environments with multiple probes.

Sources: [jme3-core/src/main/resources/Common/ShaderLib/module/pbrlighting/PBRLightingUtils.glsllib:167-181]()

### Sun Exposure Mapping

For outdoor scenes, the system supports sun intensity modulation:
- `SunLightExposureMap` (Texture2D): Per-vertex sun visibility
- `UseVertexColorsAsSunIntensity` (Boolean): Use vertex colors for exposure
- `StaticSunIntensity` (Float): Global sun intensity multiplier
- `BrightenIndoorShadows` (Boolean): Prevent overly dark indoor areas when shadows are enabled

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:142-145]()

## Performance Considerations

### Single-Pass Lighting

The `SinglePassAndImageBasedLightingLogic` implements single-pass lighting where multiple lights are processed in a single draw call. If the number of lights exceeds `renderManager.getSinglePassLightBatchSize()` (default: 8), the geometry is rendered multiple times with additive blending.

The first pass includes:
- IBL (light probes)
- Ambient light
- First N direct lights

Subsequent passes include:
- Remaining direct lights only
- Additive blending

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag:40-54]()

### Prefiltered Map Resolution

The prefiltered environment map resolution affects both quality and memory:
- Common sizes: 128, 256, 512
- Memory usage: `size² × 6 faces × 4 bytes × mip chain`
- Example: 256² → ~2.7 MB per probe

Mip levels are computed automatically based on resolution.

Sources: [jme3-examples/src/main/java/jme3test/light/pbr/TestPBRLighting.java:64]()

### Spherical Harmonics vs Full Irradiance Map

Spherical harmonics provide excellent compression for diffuse irradiance:
- **Storage**: 9 RGB coefficients = 108 bytes
- **Alternative**: Full irradiance cube map (e.g., 32³ × 6 × 4 bytes = 24 KB)
- **Quality**: Negligible difference for diffuse lighting

The SH approach is always used in jMonkeyEngine's PBR pipeline.

Sources: [jme3-core/src/main/java/com/jme3/environment/util/EnvMapUtils.java:65]()

## Integration with Material System

The PBR lighting technique registers with the material system via `LightMode`:
```j3md
Technique {
    LightMode SinglePassAndImageBased
    ...
}
```

This causes the `RenderManager` to select `SinglePassAndImageBasedLightingLogic` for rendering, which handles:
- Light culling and sorting
- Light data packing
- Probe data upload
- Multi-pass rendering coordination

The technique definition also specifies shader defines that control feature compilation based on material parameters.

Sources: [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:161-219]()

---

# Page: Shadow System

# Shadow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/checkers/quals/DefaultQualifiers.java
- jme3-core/src/main/java/com/jme3/anim/SkinningControl.java
- jme3-core/src/main/java/com/jme3/collision/bih/BIHTriangle.java
- jme3-core/src/main/java/com/jme3/font/BitmapCharacterSet.java
- jme3-core/src/main/java/com/jme3/font/ColorTags.java
- jme3-core/src/main/java/com/jme3/font/StringBlock.java
- jme3-core/src/main/java/com/jme3/renderer/IDList.java
- jme3-core/src/main/java/com/jme3/renderer/Limits.java
- jme3-core/src/main/java/com/jme3/renderer/RendererException.java
- jme3-core/src/main/java/com/jme3/renderer/Statistics.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/ComputeShader.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLFence.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/ShaderStorageBufferObject.java
- jme3-core/src/main/java/com/jme3/renderer/queue/RenderQueue.java
- jme3-core/src/main/java/com/jme3/shader/Shader.java
- jme3-core/src/main/java/com/jme3/shadow/AbstractShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java
- jme3-core/src/main/java/com/jme3/shadow/BasicShadowRenderer.java
- jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java
- jme3-core/src/main/java/com/jme3/shadow/EdgeFilteringMode.java
- jme3-core/src/main/java/com/jme3/shadow/PointLightShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/PointLightShadowRenderer.java
- jme3-core/src/main/java/com/jme3/shadow/PssmShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/PssmShadowRenderer.java
- jme3-core/src/main/java/com/jme3/shadow/SdsmDirectionalLightShadowRenderer.java
- jme3-core/src/main/java/com/jme3/shadow/SdsmFitter.java
- jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java
- jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowFilter.java
- jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowRenderer.java
- jme3-core/src/main/java/com/jme3/util/NativeObjectManager.java
- jme3-core/src/main/resources/Common/MatDefs/Hdr/LogLum.frag
- jme3-core/src/main/resources/Common/MatDefs/Hdr/ToneMap.frag
- jme3-core/src/main/resources/Common/MatDefs/Light/Lighting.j3md
- jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.j3md
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.vert
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter.j3md
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter.vert
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter15.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PreShadow.vert
- jme3-core/src/main/resources/Common/MatDefs/Shadow/Sdsm/FitLightFrustums.comp
- jme3-core/src/main/resources/Common/MatDefs/Shadow/Sdsm/ReduceDepth.comp
- jme3-core/src/main/resources/Common/MatDefs/Shadow/Sdsm/SdsmPostShadow.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/Sdsm/SdsmPostShadow.j3md
- jme3-core/src/main/resources/Common/ShaderLib/MultiSample.glsllib
- jme3-core/src/main/resources/Common/ShaderLib/Shadows.glsllib
- jme3-core/src/plugins/java/com/jme3/shader/plugins/GLSLLoader.java
- jme3-effects/src/main/resources/Common/MatDefs/SSAO/normal.vert
- jme3-examples/src/main/java/jme3test/animation/TestIssue2076.java
- jme3-examples/src/main/java/jme3test/bullet/TestRagDoll.java
- jme3-examples/src/main/java/jme3test/light/TestSdsmDirectionalLightShadow.java
- jme3-examples/src/main/java/jme3test/light/TestShadowsPerf.java
- jme3-examples/src/main/java/jme3test/model/anim/TestGltfMorph.java
- jme3-examples/src/main/java/jme3test/stress/TestLodGeneration.java
- jme3-examples/src/main/resources/jme3test/morph/MorphStressTest.glb
- jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java
- jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java
- jme3-terrain/src/main/java/com/jme3/terrain/heightmap/RawHeightMap.java

</details>



The Shadow System in jMonkeyEngine provides a framework for rendering realistic shadows in 3D scenes. It includes implementations for different light types (directional, spot, and point lights) and offers both renderer-based and filter-based approaches to shadow mapping.

## Overview

The shadow system is built on shadow mapping, a technique where the scene is rendered from the light's perspective to generate depth maps (shadow maps). These maps are then used during scene rendering to determine which areas are in shadow. The system supports various shadow quality settings and filtering modes to balance visual fidelity and performance.

```mermaid
flowchart TD
    A["Scene Rendering"] --> B["Shadow Preprocessing"]
    B --> C["Generate Shadow Maps from Light View"]
    C --> D["Render Scene with Shadow Information"]
    D --> E["Apply Shadow Post-Processing"]
    
    subgraph "Shadow Quality Options"
        F["Edge Filtering (PCF, Bilinear, etc.)"]
        G["Shadow Map Resolution"]
        H["Number of Shadow Splits (PSSM)"]
    end
```

Sources: 
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:79-193]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:54-64]()

## Architecture

The shadow system is organized into two main approaches:

1. **Shadow Renderers**: Implemented as `SceneProcessor`s that render shadows during the main render queue processing
2. **Shadow Filters**: Post-processing filters that apply shadows after the scene is rendered

Both approaches share similar functionality but operate at different stages of the rendering pipeline.

```mermaid
classDiagram
    class SceneProcessor {
        <<interface>>
        +initialize(RenderManager, ViewPort)
        +postQueue(RenderQueue)
        +postFrame(FrameBuffer)
    }
    
    class Filter {
        <<abstract>>
        +initFilter()
        +postQueue(RenderQueue)
        +postFrame()
    }
    
    class AbstractShadowRenderer {
        <<abstract>>
        #shadowMapSize: float
        #shadowIntensity: float
        #shadowFB: FrameBuffer[]
        #shadowMaps: Texture2D[]
        +setShadowCompareMode()
        +setEdgeFilteringMode()
        #updateShadowCams()
        #renderShadowMap()
    }
    
    class AbstractShadowFilter {
        <<abstract>>
        #shadowRenderer: AbstractShadowRenderer
        +setShadowIntensity()
        +setEdgeFilteringMode()
    }
    
    class DirectionalLightShadowRenderer {
        -light: DirectionalLight
        -lambda: float
        -splits: ColorRGBA
        +setLight()
        +setLambda()
    }
    
    class SpotLightShadowRenderer {
        -light: SpotLight
        -shadowCam: Camera
        +setLight()
    }
    
    class PointLightShadowRenderer {
        -light: PointLight
        -shadowCams: Camera[]
        +setLight()
    }

    class SdsmDirectionalLightShadowRenderer {
        -light: DirectionalLight
        -sdsmFitter: SdsmFitter
        +setLight()
    }
    
    class DirectionalLightShadowFilter {
        +setLight()
        +setLambda()
    }
    
    class SpotLightShadowFilter {
        +setLight()
    }
    
    class PointLightShadowFilter {
        +setLight()
    }

    class SdsmDirectionalLightShadowFilter {
        +setLight()
    }
    
    SceneProcessor <|.. AbstractShadowRenderer
    AbstractShadowRenderer <|-- DirectionalLightShadowRenderer
    AbstractShadowRenderer <|-- SpotLightShadowRenderer
    AbstractShadowRenderer <|-- PointLightShadowRenderer
    AbstractShadowRenderer <|-- SdsmDirectionalLightShadowRenderer
    
    Filter <|-- AbstractShadowFilter
    AbstractShadowFilter <|-- DirectionalLightShadowFilter
    AbstractShadowFilter <|-- SpotLightShadowFilter
    AbstractShadowFilter <|-- PointLightShadowFilter
    AbstractShadowFilter <|-- SdsmDirectionalLightShadowFilter
    
    DirectionalLightShadowFilter ..> DirectionalLightShadowRenderer : contains
    SpotLightShadowFilter ..> SpotLightShadowRenderer : contains
    PointLightShadowFilter ..> PointLightShadowRenderer : contains
    SdsmDirectionalLightShadowFilter ..> SdsmDirectionalLightShadowRenderer : contains
```

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:79-104]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowFilter.java:59-84]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:64-136]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowFilter.java:54-76]()
- [jme3-core/src/main/java/com/jme3/shadow/SdsmDirectionalLightShadowRenderer.java:64-136]()
- [jme3-core/src/main/java/com/jme3/shadow/SdsmDirectionalLightShadowFilter.java:54-76]()

### Core Components

#### AbstractShadowRenderer

The base class for all shadow renderers, implementing the `SceneProcessor` interface:

- Manages shadow maps and framebuffers [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:99-101]()
- Handles edge filtering and compare modes [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:115-119]()
- Provides common shadow rendering functionality [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:398-610]()
- Contains hooks for shadow map generation and application [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:400-451](), [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:488-522]()

#### Light-Specific Shadow Renderers

Each light type has its own specialized renderer:

1.  **DirectionalLightShadowRenderer**:
    -   Uses Parallel Split Shadow Mapping (PSSM) [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:53-54]()
    -   Splits the view frustum into multiple parts for better shadow quality [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:54-56]()
    -   Each split gets its own shadow map, with closer splits using more resolution [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:56-58]()

2.  **SpotLightShadowRenderer**:
    -   Renders shadows for spot lights [jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowRenderer.java:80-81]()
    -   Uses a single shadow camera positioned at the light [jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowRenderer.java:143-145]()

3.  **PointLightShadowRenderer**:
    -   Renders shadows for point lights [jme3-core/src/main/java/com/jme3/shadow/PointLightShadowRenderer.java:53-54]()
    -   Uses six shadow cameras (cubemap approach) to capture shadows in all directions [jme3-core/src/main/java/com/jme3/shadow/PointLightShadowRenderer.java:54-56]()

4.  **SdsmDirectionalLightShadowRenderer**:
    -   Implements Sample Distribution Shadow Maps (SDSM) for directional lights.
    -   Utilizes a `SdsmFitter` to compute optimal light frustum bounds using compute shaders. [jme3-core/src/main/java/com/jme3/shadow/SdsmDirectionalLightShadowRenderer.java:100-101]()
    -   Aims to improve shadow quality by distributing shadow map resolution more effectively based on scene depth.

#### Shadow Filters

Shadow filters wrap the corresponding shadow renderers and apply shadows in a post-processing stage:

-   `DirectionalLightShadowFilter`
-   `SpotLightShadowFilter`  
-   `PointLightShadowFilter`
-   `SdsmDirectionalLightShadowFilter`

Filters are generally faster when there are many shadow-receiving objects, but they apply shadows to all objects in the scene that write to the depth buffer.

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:79-193]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:64-136]()
- [jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowRenderer.java:58-100]()
- [jme3-core/src/main/java/com/jme3/shadow/PointLightShadowRenderer.java:58-100]()
- [jme3-core/src/main/java/com/jme3/shadow/SdsmDirectionalLightShadowRenderer.java:58-100]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowFilter.java:59-84]()

## Shadow Rendering Process

The shadow rendering process occurs in two main phases:

```mermaid
sequenceDiagram
    participant RM as RenderManager
    participant VP as ViewPort
    participant SR as ShadowRenderer
    participant SC as ShadowCamera
    participant FB as ShadowFrameBuffer
    
    Note over RM,FB: Phase 1: Shadow Map Generation
    RM->>VP: renderViewPort()
    VP->>SR: postQueue(renderQueue)
    SR->>SC: updateShadowCams(viewCamera)
    loop For each shadow map
        SR->>SR: getOccludersToRender()
        SR->>FB: setFrameBuffer(shadowFB[i])
        SR->>RM: renderShadowQueue(occluders)
    end
    
    Note over RM,FB: Phase 2: Shadow Application
    RM->>VP: flushQueue()
    VP->>SR: postFrame()
    SR->>SR: getReceivers(lightReceivers)
    SR->>SR: setMatParams()
    SR->>RM: renderShadowQueue(receivers)
```

### Phase 1: Shadow Map Generation (PreShadow Pass)

During the `postQueue` method of the shadow renderer:

1.  The shadow camera(s) are updated based on the current view [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:400-401]()
2.  Scene objects with `ShadowMode.Cast` or `ShadowMode.CastAndReceive` are collected as occluders [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:402-403]()
3.  `RenderManager.setForcedMaterial()` is called with the `preshadowMat` material [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:412-413]()
4.  `RenderManager.setForcedTechnique()` is called with `"PreShadow"` technique name [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:414-415]()
5.  For each shadow map:
    -   The shadow camera is positioned using `getShadowCam(shadowMapIndex)` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:420]()
    -   Occluders are retrieved via `getOccludersToRender()` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:421]()
    -   The framebuffer is set to `shadowFB[shadowMapIndex]` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:422]()
    -   A `forcedRenderState` is applied to disable color writes and render only depth [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:423-426]()
    -   Occluders are rendered to the shadow map using `viewPort.getQueue().renderShadowQueue()` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:427]()
    -   The light view projection matrix is stored in `lightViewProjectionsMatrices[shadowMapIndex]` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:433-451]()

### Phase 2: Shadow Application (PostShadow Pass)

During the `postFrame` method of the shadow renderer:

1.  Objects with `ShadowMode.Receive` or `ShadowMode.CastAndReceive` are collected as receivers via `getReceivers()` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:488-489]()
2.  Material parameters are set on receiver materials via `setMatParams()`:
    -   Shadow map textures (`ShadowMap0`, `ShadowMap1`, etc.) [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:504-509]()
    -   Light view projection matrices (`LightViewProjectionMatrix0`, etc.) [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:510-515]()
    -   Shadow intensity, filter mode, hardware shadows flag, and other parameters [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:516-522]()
3.  If materials lack a `PostShadow` technique, `RenderManager.setForcedMaterial()` is used with `postshadowMat` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:559-560]()
4.  `RenderManager.setForcedTechnique()` is called with `postTechniqueName` (typically `"PostShadow"`) [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:561-562]()
5.  Receivers are rendered with shadow information applied using `viewPort.getQueue().renderShadowQueue()` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:563]()

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:400-451]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:433-451]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:488-522]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:559-595]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:183-196]()

## Configuring Shadows

The shadow system provides numerous configuration options to balance quality and performance.

### Common Parameters

| Parameter | Description | Method |
|-----------|-------------|--------|
| Shadow Map Size | Resolution of the shadow maps (higher = better quality but slower) | Constructor parameter |
| Shadow Intensity | Controls how dark shadows appear (0.0-1.0) | `setShadowIntensity(float)` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:191]() |
| Edge Filtering Mode | Technique for softening shadow edges | `setEdgeFilteringMode(EdgeFilteringMode)` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:219]() |
| Compare Mode | Method for shadow depth comparisons | `setShadowCompareMode(CompareMode)` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:255]() |
| Shadow Z-Extend | How far shadows are rendered from the camera | `setShadowZExtend(float)` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:271]() |
| Shadow Z-Fade Length | Distance over which shadows fade out | `setShadowZFadeLength(float)` [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:283]() |

### Directional Shadow Specific Parameters

| Parameter | Description | Method |
|-----------|-------------|--------|
| Number of Splits | Number of shadow maps for PSSM (1-4) | Constructor parameter [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:105]() |
| Lambda | Controls distribution of split distances (0.0-1.0) | `setLambda(float)` [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:236]() |
| Stabilization | Prevents shadow edges from flickering | `setEnabledStabilization(boolean)` [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:265]() |

### Edge Filtering Modes

The `EdgeFilteringMode` enumeration defines different techniques for softening shadow edges:

-   `Bilinear`: Basic bilinear filtering, good balance of quality/performance [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:203]()
-   `PCF4`: 4x4 percentage-closer filtering, higher quality but slower [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:204]()
-   `PCF8`: 8x8 percentage-closer filtering, best quality but slowest [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:205]()
-   `PCFPOISSON`: Alternative PCF implementation using Poisson sampling [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:206]()
-   `Dither`: Fast dithering-based filtering, lower quality [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:207]()
-   `Nearest`: No filtering, fastest but creates jagged edges [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:202]()

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:219-243]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:255-283]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:236-259]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java:265-278]()

## Material Techniques and Shaders

The shadow system relies on two special material techniques:

### PreShadow Technique

The `PreShadow` technique (defined in `Common/MatDefs/Shadow/PreShadow.j3md`) is used during shadow map generation:
-   Renders only depth information to the shadow map [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:123-125]()
-   No lighting calculations are performed [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:123-125]()
-   The `forcedRenderState` typically disables color writes and sets front-face culling [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:144-150]()

### PostShadow Technique

The `PostShadow` technique is used during shadow application:
-   Materials must define a `PostShadow` technique to receive shadows [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:133]()
-   The technique receives shadow map textures and light view projection matrices as uniforms [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:39-60]()
-   Performs shadow lookups in the fragment shader to determine if a fragment is in shadow [jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.frag]()
-   If a material lacks this technique, the renderer falls back to `postshadowMat` (from `Common/MatDefs/Shadow/PostShadow.j3md`) [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:133](), [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:105]()

The separation of these techniques allows the material system to handle shadows efficiently while maintaining flexibility for custom materials.

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:91-92]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:110-112]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:154-166]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:412-413]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:504-509]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java:598-610]()
- [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:123-125]()
- [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:144-150]()
- [jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md:39-60]()
- [jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.frag]()

## Shadow Mode Enumeration

Geometries in the scene graph have a `ShadowMode` property that controls how they interact with shadows:

| Shadow Mode | Description |
|-------------|-------------|
| `Off` | Geometry neither casts nor receives shadows |
| `Cast` | Geometry casts shadows but does not receive them |
| `Receive` | Geometry receives shadows but does not cast them |
| `CastAndReceive` | Geometry both casts and receives shadows (default) |
| `Inherit` | Inherits the shadow mode from the parent node |

During shadow rendering, the `ShadowUtil.getGeometriesInCamFrustum()` method filters geometries based on their shadow mode to determine which should be included as occluders or receivers. [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:425-465]()

Sources:
- [jme3-core/src/main/java/com/jme3/renderer/queue/RenderQueue.java:129-158]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:425-465]()

## Shadow Utils

The `ShadowUtil` class provides helper methods for shadow calculations:

-   `updateFrustumPoints2(Camera, Vector3f[])`: Updates frustum corner points based on camera parameters [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:70-90]()
-   `updateFrustumPoints(Camera, float, float, float, Vector3f[])`: Updates frustum corner points based on camera parameters and near/far overrides [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:92-178]()
-   `updateShadowCamera(Camera, Vector3f[])`: Positions and configures shadow cameras to tightly fit the view frustum [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:209-222]()
-   `updateShadowCamera(ViewPort, GeometryList, Camera, Vector3f[], GeometryList, float)`: More advanced version that considers receivers and computes optimal shadow camera bounds [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:268-290]()
-   `getGeometriesInCamFrustum(Spatial, Camera, ShadowMode, GeometryList)`: Collects geometries inside a camera frustum with specific shadow modes [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:425-465]()
-   `computeUnionBound(GeometryList, Matrix4f)`: Computes bounding boxes for geometry lists in shadow space [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:299-345]()
-   `computeBoundForPoints(Vector3f[], Matrix4f)`: Computes tight bounding box around frustum points in light space [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:354-386]()

The `OccludersExtractor` inner class provides an optimized method for recursively collecting shadow casters from the scene hierarchy without flattening all geometries first. [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:467-529]()

These utilities handle the complex math involved in proper shadow rendering, especially for determining shadow camera positions and frustum calculations.

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:70-90]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:92-178]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:209-222]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:268-290]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:299-345]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:354-386]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:425-465]()
- [jme3-core/src/main/java/com/jme3/shadow/ShadowUtil.java:467-529]()

## Summary

The jMonkeyEngine Shadow System provides a flexible framework for rendering high-quality shadows from different light types. By separating shadow renderers from filters, it offers options for different performance profiles and use cases.

The Parallel Split Shadow Mapping technique for directional lights, combined with various filtering options, allows developers to find the right balance between visual quality and performance for their specific applications. The addition of SDSM further enhances directional light shadows by optimizing shadow map resolution distribution.

Sources:
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowRenderer.java]()
- [jme3-core/src/main/java/com/jme3/shadow/DirectionalLightShadowRenderer.java]()
- [jme3-core/src/main/java/com/jme3/shadow/SpotLightShadowRenderer.java]()
- [jme3-core/src/main/java/com/jme3/shadow/PointLightShadowRenderer.java]()
- [jme3-core/src/main/java/com/jme3/shadow/SdsmDirectionalLightShadowRenderer.java]()
- [jme3-core/src/main/java/com/jme3/shadow/AbstractShadowFilter.java]()

---

# Page: Post-Processing

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/app/AndroidHarnessFragment.java
- jme3-core/src/main/java/com/jme3/post/Filter.java
- jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java
- jme3-core/src/main/java/com/jme3/post/HDRRenderer.java
- jme3-core/src/main/java/com/jme3/post/SceneProcessor.java
- jme3-core/src/main/java/com/jme3/renderer/RenderManager.java
- jme3-core/src/main/java/com/jme3/renderer/ViewPort.java
- jme3-core/src/main/java/com/jme3/scene/VertexBuffer.java
- jme3-core/src/main/java/com/jme3/system/SystemListener.java
- jme3-core/src/main/java/com/jme3/texture/FrameBuffer.java
- jme3-core/src/main/resources/Common/MatDefs/Hdr/LogLum.frag
- jme3-core/src/main/resources/Common/MatDefs/Hdr/ToneMap.frag
- jme3-core/src/main/resources/Common/MatDefs/Light/Lighting.j3md
- jme3-core/src/main/resources/Common/MatDefs/Misc/Unshaded.j3md
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.j3md
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadow.vert
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter.j3md
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter.vert
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PostShadowFilter15.frag
- jme3-core/src/main/resources/Common/MatDefs/Shadow/PreShadow.vert
- jme3-core/src/main/resources/Common/ShaderLib/Hdr.glsllib
- jme3-core/src/test/java/com/jme3/post/FilterPostProcessorTest.java
- jme3-effects/src/main/java/com/jme3/post/filters/BloomFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/CartoonEdgeFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/ComposeFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/CrossHatchFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/DepthOfFieldFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/FadeFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/FogFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/KHRToneMapFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/LightScatteringFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/PosterizationFilter.java
- jme3-effects/src/main/java/com/jme3/post/filters/RadialBlurFilter.java
- jme3-effects/src/main/java/com/jme3/post/ssao/SSAOFilter.java
- jme3-effects/src/main/java/com/jme3/water/ReflectionProcessor.java
- jme3-effects/src/main/java/com/jme3/water/SimpleWaterProcessor.java
- jme3-effects/src/main/java/com/jme3/water/WaterFilter.java
- jme3-effects/src/main/resources/Common/MatDefs/Post/KHRToneMap.frag
- jme3-effects/src/main/resources/Common/MatDefs/Post/KHRToneMap.j3md
- jme3-effects/src/main/resources/Common/MatDefs/SSAO/normal.vert
- jme3-effects/src/test/java/com/jme3/post/filters/CartoonEdgeFilterTest.java
- jme3-effects/src/test/java/com/jme3/post/filters/DepthOfFieldFilterTest.java
- jme3-effects/src/test/java/com/jme3/post/filters/PosterizationFilterTest.java
- jme3-examples/src/main/java/jme3test/light/TestLightImportParity.java
- jme3-examples/src/main/java/jme3test/model/anim/TestGltfMorph.java
- jme3-examples/src/main/resources/jme3test/morph/MorphStressTest.glb
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/LightsPunctualExtensionLoader.java
- jme3-testdata/src/main/resources/BlenderParity/env.png
- jme3-testdata/src/main/resources/BlenderParity/scene.blend
- jme3-testdata/src/main/resources/BlenderParity/scene.glb
- jme3-testdata/src/main/resources/Textures/Sky/Alien.png

</details>



Post-processing in jMonkeyEngine refers to 2D screen-space effects applied to the rendered scene after the main 3D rendering pass completes. The system uses a chain of shader-based filters that process the scene as a texture, enabling effects such as bloom, motion blur, anti-aliasing, depth of field, and color grading.

For information about the broader rendering architecture, see [Render Manager](#3.2). For shadow-specific post-processing, see [Shadow System](#3.4).

---

## Overview

The post-processing system is built around two primary classes:

- `FilterPostProcessor` - Manages the filter chain and frame buffer lifecycle as a `SceneProcessor`
- `Filter` - Abstract base class for individual screen-space effects

Post-processing operates by:
1. Rendering the scene to an offscreen frame buffer
2. Applying each filter in sequence as a fullscreen quad
3. Outputting the final result to the screen or another frame buffer

Each filter reads the previous filter's output texture and produces a new output, creating a processing chain.

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:54-59](), [jme3-core/src/main/java/com/jme3/post/Filter.java:52-64]()

---

## FilterPostProcessor Architecture

```mermaid
graph TD
    VP["ViewPort"]
    FPP["FilterPostProcessor<br/>(SceneProcessor)"]
    RFB["renderFrameBuffer<br/>FrameBuffer"]
    RFBMS["renderFrameBufferMS<br/>FrameBuffer (MSAA)"]
    FT["filterTexture<br/>Texture2D"]
    DT["depthTexture<br/>Texture2D"]
    FL["SafeArrayList&lt;Filter&gt;<br/>filters"]
    
    VP -->|"setOutputFrameBuffer()"| FPP
    FPP -->|manages| RFB
    FPP -->|manages if MSAA| RFBMS
    FPP -->|contains| FL
    RFB -->|color target| FT
    RFB -->|depth target| DT
    FL -->|iterates| F1["Filter 1"]
    FL -->|iterates| F2["Filter 2"]
    FL -->|iterates| F3["Filter N"]
    
    F1 -->|reads| FT
    F1 -->|may read| DT
    F2 -->|reads| O1["Filter1 Output"]
    F3 -->|reads| O2["Filter2 Output"]
```

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `renderFrameBuffer` | `FrameBuffer` | Non-multisampled buffer for filter input |
| `renderFrameBufferMS` | `FrameBuffer` | Multisampled buffer when MSAA is enabled |
| `filterTexture` | `Texture2D` | Contains rendered scene color data |
| `depthTexture` | `Texture2D` | Contains scene depth (created if any filter requires it) |
| `filters` | `SafeArrayList<Filter>` | Ordered list of filters to apply |
| `fsQuad` | `Geometry` | Fullscreen quad geometry for rendering filters |

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:60-86]()

---

## Filter Base Class

```mermaid
graph TB
    Filter["Filter<br/>(abstract)"]
    DefaultPass["defaultPass<br/>Pass"]
    PostPasses["postRenderPasses<br/>List&lt;Pass&gt;"]
    Mat["material<br/>Material"]
    
    Filter -->|has| DefaultPass
    Filter -->|optional| PostPasses
    Filter -->|provides| Mat
    
    DefaultPass -->|contains| FB1["renderFrameBuffer"]
    DefaultPass -->|contains| RT1["renderedTexture"]
    DefaultPass -->|contains| PM1["passMaterial"]
    
    subgraph "Abstract Methods"
        IM["initFilter()"]
        GM["getMaterial()"]
    end
    
    subgraph "Optional Overrides"
        RDT["isRequiresDepthTexture()"]
        RST["isRequiresSceneTexture()"]
        RB["isRequiresBilinear()"]
        PF["preFrame(tpf)"]
        PQ["postQueue(RenderQueue)"]
        POF["postFrame(...)"]
    end
```

The `Filter` class provides the foundation for all post-processing effects. Each filter encapsulates:

- A `Material` with a shader that implements the effect
- One or more rendering passes (most filters use a single pass)
- Configuration for input requirements (depth, scene texture, filtering)

### Core Methods

| Method | Required | Purpose |
|--------|----------|---------|
| `initFilter()` | Yes | Initialize materials and resources |
| `getMaterial()` | Yes | Return the filter's shader material |
| `isRequiresDepthTexture()` | Optional | Return true if filter needs depth buffer |
| `isRequiresSceneTexture()` | Optional | Return true if filter needs scene texture (default: true) |
| `isRequiresBilinear()` | Optional | Return true if scene texture should use bilinear filtering |
| `preFrame(float)` | Optional | Update filter state before rendering |
| `postFrame(...)` | Optional | Process after scene render, before filter render |
| `postQueue(RenderQueue)` | Optional | Process after render queue sorting |

**Sources:** [jme3-core/src/main/java/com/jme3/post/Filter.java:236-295](), [jme3-core/src/main/java/com/jme3/post/Filter.java:460-475]()

---

## Filter Lifecycle and Rendering Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant VP as ViewPort
    participant FPP as FilterPostProcessor
    participant F1 as Filter
    participant R as Renderer
    
    Note over App,R: Initialization Phase
    App->>FPP: attach to ViewPort
    FPP->>VP: setOutputFrameBuffer(renderFrameBuffer)
    FPP->>F1: initFilter(AssetManager, ...)
    F1->>F1: create Material with shader
    
    Note over App,R: Per-Frame Rendering
    FPP->>F1: preFrame(tpf)
    Note over VP: Scene renders to renderFrameBuffer
    FPP->>F1: postQueue(RenderQueue)
    FPP->>F1: postFrame(renderManager, ...)
    
    loop For each enabled filter
        FPP->>F1: getMaterial()
        FPP->>R: setFrameBuffer(filterFrameBuffer)
        FPP->>R: renderGeometry(fsQuad with material)
        FPP->>F1: postFilter(renderer, buffer)
    end
    
    FPP->>R: setFrameBuffer(outputBuffer)
```

### Frame-by-Frame Execution

1. **preFrame()** - `FilterPostProcessor` calls `preFrame(tpf)` on all enabled filters [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:334-350]()
2. **Scene Rendering** - Scene renders to `renderFrameBuffer` or `renderFrameBufferMS`
3. **postQueue()** - Called after render queue processing [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:352-360]()
4. **MSAA Resolve** - If multisampling is enabled and `Caps.OpenGL31` is not present, resolve MSAA buffer to non-MSAA buffer [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:362-370]()
5. **Filter Chain** - `renderFilterChain()` iterates through filters:
   - Call `postFrame()` on the filter [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:258-331]()
   - Execute any pre-render passes [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:266-290]()
   - Set filter material parameters (scene texture, depth texture) [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:292-303]()
   - Render fullscreen quad with filter material [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:305-306]()
   - Call `postFilter()` after rendering [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:308-309]()
6. **Output** - Last filter renders to the output frame buffer (screen or parent buffer) [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:311-312]()

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:334-350](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:258-331]()

---

## Frame Buffer Management

```mermaid
graph LR
    subgraph "Initial Scene Render"
        Scene["Scene<br/>Geometry"]
        RFBMS["renderFrameBufferMS<br/>(if MSAA)"]
        RFB["renderFrameBuffer"]
        FT["filterTexture<br/>(scene output)"]
    end
    
    subgraph "Filter Chain"
        F1["Filter 1"]
        F1FB["Filter1.renderFrameBuffer"]
        F1T["Filter1.renderedTexture"]
        
        F2["Filter 2"]
        F2FB["Filter2.renderFrameBuffer"]
        F2T["Filter2.renderedTexture"]
        
        FN["Filter N<br/>(last)"]
    end
    
    subgraph "Output"
        OUT["outputBuffer<br/>(screen)"]
    end
    
    Scene -->|renders to| RFBMS
    RFBMS -->|copy if !OpenGL31| RFB
    RFB -->|contains| FT
    
    FT -->|"mat.setTexture('Texture')"| F1
    F1 -->|renders to| F1FB
    F1FB -->|contains| F1T
    
    F1T -->|"mat.setTexture('Texture')"| F2
    F2 -->|renders to| F2FB
    F2FB -->|contains| F2T
    
    F2T -->|"mat.setTexture('Texture')"| FN
    FN -->|renders to| OUT
```

### Buffer Resolution Strategy

The `FilterPostProcessor` manages frame buffers based on capabilities:

| Scenario | Render Target | Resolution |
|----------|---------------|------------|
| No MSAA | `renderFrameBuffer` | Direct rendering |
| MSAA + `Caps.OpenGL31` | `renderFrameBufferMS` | Multisampled textures used directly |
| MSAA without `Caps.OpenGL31` | `renderFrameBufferMS` → `renderFrameBuffer` | Explicit `copyFrameBuffer()` call |

The depth texture is only created if at least one filter calls `isRequiresDepthTexture()` returning true. This is set up during filter initialization in `initFilter()`.

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:334-350](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:482-523]()

---

## Creating Custom Filters

### Minimal Filter Implementation

A custom filter requires implementing two abstract methods:

```java
public class MyCustomFilter extends Filter {
    
    public MyCustomFilter() {
        super("MyCustomFilter");
    }
    
    @Override
    protected void initFilter(AssetManager manager, 
                            RenderManager renderManager, 
                            ViewPort vp, int w, int h) {
        // Load shader material
        material = new Material(manager, "Path/To/MyShader.j3md");
        
        // Set any initial parameters
        material.setFloat("MyParameter", 1.0f);
    }
    
    @Override
    protected Material getMaterial() {
        return material;
    }
}
```

### Common Override Patterns

**Requiring Depth Texture:**
```java
@Override
protected boolean isRequiresDepthTexture() {
    return true;  // FilterPostProcessor will create depthTexture
}

@Override
protected void initFilter(...) {
    material = new Material(manager, "MyShader.j3md");
    // Depth will be set automatically via setDepthTexture()
}
```

**Animated Filter:**
```java
private float time = 0;

@Override
protected void preFrame(float tpf) {
    time += tpf;
    if (material != null) {
        material.setFloat("Time", time);
    }
}
```

**Bilinear Filtering:**
```java
@Override
protected boolean isRequiresBilinear() {
    return true;  // Scene texture will use bilinear filtering
}
```

**Sources:** [jme3-core/src/main/java/com/jme3/post/Filter.java:236-295](), [jme3-effects/src/main/java/com/jme3/post/filters/FXAAFilter.java:59-82]()

---

## Multi-Pass Filters

Some effects require multiple rendering passes. The `Filter.Pass` class represents an additional rendering pass:

```mermaid
graph TD
    F["Filter"]
    PRL["postRenderPasses<br/>List&lt;Pass&gt;"]
    
    F -->|has optional| PRL
    
    PRL --> P1["Pass 1"]
    PRL --> P2["Pass 2"]
    
    P1 -->|has| FB1["renderFrameBuffer"]
    P1 -->|has| T1["renderedTexture"]
    P1 -->|has| M1["passMaterial"]
    
    P2 -->|has| FB2["renderFrameBuffer"]
    P2 -->|has| T2["renderedTexture"]
    P2 -->|has| M2["passMaterial"]
```

### Pass Execution Order

For a filter with post-render passes:

1. Execute each post-render pass in order
   - Call `pass.beforeRender()` [jme3-core/src/main/java/com/jme3/post/Filter.java:209-210]()
   - Set scene/depth textures if required [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:274-281]()
   - Render to `pass.getRenderFrameBuffer()` [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:283-284]()
2. Call `filter.postFrame()` [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:258-331]()
3. Render main filter pass [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:305-306]()
4. Call `filter.postFilter()` [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:308-309]()

### Pass Configuration

The `Pass` class methods:

| Method | Purpose |
|--------|---------|
| `init(renderer, w, h, format, depthFormat, samples)` | Initialize pass frame buffer [jme3-core/src/main/java/com/jme3/post/Filter.java:108-126]() |
| `requiresSceneAsTexture()` | Whether this pass needs the scene texture [jme3-core/src/main/java/com/jme3/post/Filter.java:201-203]() |
| `requiresDepthAsTexture()` | Whether this pass needs the depth texture [jme3-core/src/main/java/com/jme3/post/Filter.java:205-207]() |
| `beforeRender()` | Called before rendering this pass [jme3-core/src/main/java/com/jme3/post/Filter.java:209-210]() |

**Sources:** [jme3-core/src/main/java/com/jme3/post/Filter.java:82-217](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:266-290]()

---

## Built-In Filters

### FXAAFilter

Fast Approximate Anti-Aliasing - a post-processing anti-aliasing technique.

**Key Parameters:**
- `subPixelShift` - Sub-pixel shift amount (default: 0.25)
- `reduceMul` - Edge detection multiplier (default: 0.125)
- `spanMax` - Maximum span length (default: 8.0)
- `vxOffset` - Vertex offset (default: 0.0)

**Usage:**
```java
FilterPostProcessor fpp = new FilterPostProcessor(assetManager);
FXAAFilter fxaa = new FXAAFilter();
fpp.addFilter(fxaa);
viewPort.addProcessor(fpp);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/post/filters/FXAAFilter.java:45-82]()

### ColorOverlayFilter

Multiplies the entire scene by a color, useful for fade effects.

**Key Parameters:**
- `color` - The color to multiply the scene by (default: white)

**Usage:**
```java
ColorOverlayFilter overlay = new ColorOverlayFilter(ColorRGBA.Red);
fpp.addFilter(overlay);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/post/filters/ColorOverlayFilter.java:47-101]()

### WaterFilter

Simulates water from both above and below the surface, including reflections, refractions, foam, and caustics.

**Key Parameters:**
- `waterHeight` - The Y-coordinate of the water plane. [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:99]()
- `lightDirection` - Direction of the main light source for reflections and specular highlights. [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:97]()
- `reflectionMapSize` - Resolution of the reflection texture. [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:115]()
- `normalTexture` - Texture for water surface normals. [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:79]()
- `foamTexture` - Texture for foam. [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:80]()
- `causticsTexture` - Texture for caustics. [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:81]()

**Usage:**
```java
FilterPostProcessor fpp = new FilterPostProcessor(assetManager);
WaterFilter water = new WaterFilter(rootNode, new Vector3f(0, -1, 0));
water.setWaterHeight(0.0f);
fpp.addFilter(water);
viewPort.addProcessor(fpp);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:61-67](), [jme3-effects/src/main/java/com/jme3/water/WaterFilter.java:143-150]()

### BloomFilter

Adds a bloom effect to bright areas of the scene.

**Key Parameters:**
- `bloomIntensity` - Overall intensity of the bloom effect.
- `blurScale` - Scale of the blur applied to the bloom.
- `downSamplingFactor` - Factor by which the scene is downsampled for bloom calculation.

**Usage:**
```java
FilterPostProcessor fpp = new FilterPostProcessor(assetManager);
BloomFilter bloom = new BloomFilter();
bloom.setBloomIntensity(2.0f);
fpp.addFilter(bloom);
viewPort.addProcessor(fpp);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/post/filters/BloomFilter.java]()

### SSAOFilter

Screen Space Ambient Occlusion - approximates ambient occlusion in screen space.

**Key Parameters:**
- `sampleRadius` - Radius for sampling around a pixel.
- `intensity` - Overall intensity of the SSAO effect.
- `scale` - Scale factor for the SSAO effect.
- `bias` - Bias to control the occlusion.

**Usage:**
```java
FilterPostProcessor fpp = new FilterPostProcessor(assetManager);
SSAOFilter ssao = new SSAOFilter();
fpp.addFilter(ssao);
viewPort.addProcessor(fpp);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/post/ssao/SSAOFilter.java]()

### DepthOfFieldFilter

Simulates the camera lens effect where objects at certain distances are in focus while others are blurred.

**Key Parameters:**
- `focusDistance` - Distance from the camera where objects are in sharpest focus.
- `focusRange` - Range around the focus distance that remains in focus.
- `blurScale` - Intensity of the blur effect.

**Usage:**
```java
FilterPostProcessor fpp = new FilterPostProcessor(assetManager);
DepthOfFieldFilter dof = new DepthOfFieldFilter();
dof.setFocusDistance(10.0f);
dof.setFocusRange(5.0f);
fpp.addFilter(dof);
viewPort.addProcessor(fpp);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/post/filters/DepthOfFieldFilter.java]()

### KHRToneMapFilter

Applies KHR_materials_unlit tone mapping, often used for HDR rendering. This filter uses the `HDR_KHRToneMap` function from `Common/ShaderLib/Hdr.glsllib`.

**Key Parameters:**
- `exposure` - Exposure value for tone mapping.
- `gamma` - Gamma correction value.

**Usage:**
```java
FilterPostProcessor fpp = new FilterPostProcessor(assetManager);
KHRToneMapFilter toneMap = new KHRToneMapFilter();
toneMap.setExposure(1.0f);
toneMap.setGamma(2.2f);
fpp.addFilter(toneMap);
viewPort.addProcessor(fpp);
```

**Sources:** [jme3-effects/src/main/java/com/jme3/post/filters/KHRToneMapFilter.java](), [jme3-effects/src/main/resources/Common/MatDefs/Post/KHRToneMap.frag:11]()

---

## Integration with Rendering Pipeline

```mermaid
graph TB
    subgraph "Application Layer"
        App["SimpleApplication"]
        VP["ViewPort"]
    end
    
    subgraph "Scene Processing"
        RM["RenderManager"]
        RQ["RenderQueue"]
    end
    
    subgraph "Post-Processing Layer"
        FPP["FilterPostProcessor"]
        F1["Filter"]
        F2["Filter"]
    end
    
    subgraph "Rendering Backend"
        GLR["GLRenderer"]
        FB["FrameBuffer"]
    end
    
    App -->|creates| VP
    VP -->|addProcessor| FPP
    FPP -->|addFilter| F1
    FPP -->|addFilter| F2
    
    VP -->|manages| RM
    RM -->|processes| RQ
    RM -->|calls| FPP
    
    FPP -->|"preFrame()"|F1
    FPP -->|"preFrame()"|F2
    
    RQ -->|renders| FB
    
    FPP -->|"postQueue()"|F1
    FPP -->|"postQueue()"|F2
    FPP -->|"postFrame()"|F1
    FPP -->|"postFrame()"|F2
    
    FPP -->|renders filters via| GLR
```

The `FilterPostProcessor` implements the `SceneProcessor` interface, integrating with the rendering pipeline through:

1. **initialize()** - Called when attached to a `ViewPort`, creates frame buffers [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:143-173]()
2. **reshape()** - Called on viewport resize, recreates frame buffers at new dimensions [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:238-251]()
3. **preFrame()** - Called before scene rendering [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:334-350]()
4. **postQueue()** - Called after render queue is populated [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:352-360]()
5. **postFrame()** - Called after scene rendering, executes filter chain [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:258-331]()
6. **cleanup()** - Called when detached, disposes resources [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:421-434]()

The processor redirects the viewport's output frame buffer to its own `renderFrameBuffer`, ensuring all scene geometry renders to the filter input texture.

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:143-173](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:238-251](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:334-350]()

---

## Texture Format Selection

The `FilterPostProcessor` selects the optimal frame buffer format based on renderer capabilities:

```mermaid
graph TD
    Start["FilterPostProcessor.initialize()"]
    
    Start --> Check1{"Caps.PackedFloatTexture?"}
    Check1 -->|Yes| RGB111110F["Format.RGB111110F"]
    Check1 -->|No| Check2{"Caps.FloatColorBufferRGB?"}
    
    Check2 -->|Yes| RGB16F["Format.RGB16F"]
    Check2 -->|No| Check3{"Caps.FloatColorBufferRGBA?"}
    
    Check3 -->|Yes| RGBA16F["Format.RGBA16F"]
    Check3 -->|No| RGB8["Format.RGB8<br/>(fallback)"]
    
    RGB111110F --> Use["fbFormat used for<br/>renderFrameBuffer"]
    RGB16F --> Use
    RGBA16F --> Use
    RGB8 --> Use
```

This format selection occurs in `initialize()` and determines the precision of intermediate rendering buffers. Higher precision formats (HDR) enable better quality for effects like bloom and tone mapping.

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:151-159]()

---

## Multisampling (MSAA) Support

The `FilterPostProcessor` supports multisample anti-aliasing through the `setNumSamples()` method:

| Samples | Behavior |
|---------|----------|
| 1 | No multisampling, direct rendering to `renderFrameBuffer` |
| > 1 + `Caps.FrameBufferMultisample` | Creates `renderFrameBufferMS` with multisampled textures |
| > 1 + `Caps.OpenGL31` | Multisampled textures can be sampled directly in shaders |
| > 1 without `Caps.OpenGL31` | Explicit copy from MSAA buffer to non-MSAA buffer |

The implementation checks capabilities during `reshape()`:

```java
if (numSamples > 1 && caps.contains(Caps.FrameBufferMultisample)) {
    if (caps.contains(Caps.OpenGL31)) { // OpenGL 3.1+ supports multisampled textures
        // Create multisampled textures that can be sampled
    } else { // Older OpenGL versions require renderbuffers and explicit resolve
        // Create multisampled renderbuffers, requires copy
    }
}
```

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:488-502](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:337-342]()

---

## Filter State Management

Filters can be dynamically enabled/disabled:

```java
// Enable/disable a filter
filter.setEnabled(false);  // Skip this filter during rendering

// Query filter state
boolean isEnabled = filter.isEnabled();

// Remove a filter entirely
fpp.removeFilter(filter);
```

The `FilterPostProcessor` maintains a `lastFilterIndex` to track the last enabled filter. This index determines which filter renders to the output buffer versus an intermediate buffer.

When all filters are disabled, the `FilterPostProcessor` automatically restores the viewport's original output buffer, bypassing post-processing entirely.

**Sources:** [jme3-core/src/main/java/com/jme3/post/Filter.java:460-475](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:389-419]()

---

## Performance Considerations

### Optimization Strategies

1. **Minimize Filter Count** - Each filter adds a fullscreen rendering pass
2. **Reduce Intermediate Resolution** - Use lower resolution frame buffers when possible
3. **Disable Unused Filters** - Use `setEnabled(false)` rather than removing/adding filters
4. **Avoid Redundant Depth Copies** - Only enable depth texture if filters actually use it
5. **Leverage MSAA Efficiently** - On OpenGL 3.1+, multisampled textures avoid an extra copy
6. **Use Packed Float Formats** - `RGB111110F` provides HDR with less memory than `RGB16F`

### Frame Buffer Memory Usage

For a 1920×1080 viewport with 4xMSAA and two filters:

| Buffer | Format | Samples | Memory |
|--------|--------|---------|--------|
| `renderFrameBufferMS` (color) | RGB111110F | 4 | ~33 MB |
| `renderFrameBufferMS` (depth) | Depth | 4 | ~33 MB |
| `renderFrameBuffer` (color) | RGB111110F | 1 | ~8 MB |
| Filter 1 output | RGB111110F | 1 | ~8 MB |
| Filter 2 output | RGB111110F | 1 | ~8 MB |
| **Total** | | | **~90 MB** |

Without MSAA, the total would be approximately 24 MB.

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:529-552](), [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:486-509]()

---

## Serialization Support

Both `FilterPostProcessor` and `Filter` implement `Savable`, enabling them to be saved/loaded:

```java
// FilterPostProcessor serialization
@Override
public void write(JmeExporter ex) throws IOException {
    OutputCapsule oc = ex.getCapsule(this);
    oc.write(numSamples, "numSamples", 0);
    oc.writeSavableArrayList(new ArrayList(filters), "filters", null);
}
```

When deserializing, the processor restores the filter list and re-initializes each filter with the current asset manager. The frame buffers are not serialized; they are recreated during `reshape()`.

**Sources:** [jme3-core/src/main/java/com/jme3/post/FilterPostProcessor.java:590-609](), [jme3-core/src/main/java/com/jme3/post/Filter.java:342-365]()

---

# Page: Terrain Rendering

# Terrain Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/material/logic/DefaultTechniqueDefLogic.java
- jme3-core/src/main/java/com/jme3/material/logic/MultiPassLightingLogic.java
- jme3-core/src/main/java/com/jme3/material/logic/SinglePassAndImageBasedLightingLogic.java
- jme3-core/src/main/java/com/jme3/material/logic/SinglePassLightingLogic.java
- jme3-core/src/main/java/com/jme3/material/logic/StaticPassLightingLogic.java
- jme3-core/src/main/resources/Common/MatDefs/Light/Lighting.frag
- jme3-core/src/main/resources/Common/MatDefs/Light/Lighting.vert
- jme3-core/src/main/resources/Common/MatDefs/Light/SPLighting.frag
- jme3-core/src/main/resources/Common/MatDefs/Light/SPLighting.vert
- jme3-core/src/main/resources/Common/ShaderLib/Lighting.glsllib
- jme3-core/src/plugins/java/com/jme3/asset/plugins/FileLocator.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstancedNodeAttachDetachWithPicking.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstancedNodeAttachDetachWithShadowFilter.java
- jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java
- jme3-examples/src/main/java/jme3test/terrain/PBRTerrainTest.java
- jme3-terrain/src/main/java/com/jme3/terrain/executor/TerrainExecutorService.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/LODGeomap.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/MultiTerrainLodControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/NormalRecalcControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainGridLodControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainLodControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.frag
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.j3md
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.vert
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/TerrainLighting.frag
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/TerrainLighting.j3md
- jme3-terrain/src/main/resources/Common/MatDefs/Terrain/TerrainLighting.vert
- jme3-terrain/src/test/java/com/jme3/terrain/TestTerrainExporting.java

</details>



This page details jMonkeyEngine's terrain rendering system, focusing on the GeoMipMap approach for efficient rendering of large landscapes. It covers the hierarchical structure of terrain components, Level of Detail (LOD) management, the use of height maps for terrain generation, and the various terrain materials available, including `TerrainLighting`, `PBRTerrain`, and `AdvancedPBRTerrain`. The page also explains how terrain normals are recalculated and how LOD is managed across multiple terrain instances.

## GeoMipMap Terrain System

The jMonkeyEngine terrain system utilizes a GeoMipMap approach, which is a technique for rendering large terrains efficiently by dynamically adjusting the Level of Detail (LOD) based on the camera's distance. This system is built around a quadtree structure, where a `TerrainQuad` acts as a node in the tree, and `TerrainPatch` instances are the leaf nodes containing the actual mesh data.

### TerrainQuad and TerrainPatch Hierarchy

The terrain is organized into a quadtree structure. The root of this structure is a `TerrainQuad` instance.
A `TerrainQuad` is a `Node` that manages its children, which can be other `TerrainQuad` instances or `TerrainPatch` instances.
The `TerrainQuad` is responsible for organizing the terrain into manageable blocks and for culling patches that are outside the view frustum [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:70-81]().

```mermaid
graph TD
    A[TerrainQuad (Root)] --> B{Children}
    B --> C[TerrainQuad]
    B --> D[TerrainQuad]
    B --> E[TerrainQuad]
    B --> F[TerrainQuad]
    C --> G[TerrainPatch]
    C --> H[TerrainPatch]
    C --> I[TerrainPatch]
    C --> J[TerrainPatch]
    D --> K[TerrainPatch]
    F --> L[TerrainPatch]
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Terrain Quadtree Structure**

Sources:
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:70-81]()

A `TerrainPatch` is a `Geometry` that represents a leaf node in the quadtree [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java:83](). It holds the actual mesh data for a section of the terrain. The mesh of a `TerrainPatch` is a triangle strip, and its Level of Detail (LOD) can change dynamically [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java:70-73]().

Key properties of `TerrainQuad` and `TerrainPatch`:
- `totalSize`: The overall size of the entire terrain on one side (e.g., 513x513). Must be a power of 2 plus 1 [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:114, 153]().
- `patchSize`: The size of an individual `TerrainPatch` geometry. Also a power of 2 plus 1, and smaller than `totalSize` [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:118, 151]().
- `heightMap`: A 1D array of floats representing the height values of the terrain. The size of the heightmap must match `totalSize` [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:154-156]().
- `stepScale`: A `Vector3f` that scales the terrain along the X, Y, and Z axes [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:120]().

Sources:
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:114, 118, 120, 151-156]()
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java:70-73, 83]()

### Terrain Generation

Terrain generation involves creating the `TerrainQuad` hierarchy and populating it with height data. The `TerrainQuad` constructor takes a `heightMap` array, which defines the elevation of each point on the terrain [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:154-156](). If no heightmap is provided, a flat terrain is generated [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:155]().

The `ImageBasedHeightMap` class is commonly used to generate height data from an image [jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java:51](). The red channel of the image typically represents the height.

Example of terrain generation:
```java
// Load heightmap image
TextureKey hmKey = new TextureKey("Textures/Terrain/splat/mountains512.png", false);
Texture hm = assetManager.loadTexture(hmKey);
ImageBasedHeightMap heightmap = new ImageBasedHeightMap(hm.getImage());
heightmap.load();

// Create TerrainQuad
terrain = new TerrainQuad("terrain", patchSize, terrainSize, heightmap.getHeightMap());
terrain.setMaterial(matTerrain);
terrain.setLocalTranslation(0, -100, 0);
terrain.setLocalScale(2f, 1f, 2f);
rootNode.attachChild(terrain);
```
Sources:
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:154-156]()
- [jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java:51]()

### Level of Detail (LOD) Control

The GeoMipMap system dynamically adjusts the mesh detail of `TerrainPatch` instances based on their distance from the camera. This is managed by `TerrainLodControl`.

The `TerrainLodControl` is attached to the root `TerrainQuad` and updates the LOD of individual `TerrainPatch` instances [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainLodControl.java:100-101](). It uses an `LodCalculator` to determine the appropriate LOD level for each patch. The default `LodCalculator` is `DistanceLodCalculator`, which bases LOD on the distance from the camera [jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java:49]().

```mermaid
graph TD
    A[Camera] --> B[TerrainLodControl]
    B --> C[LodCalculator]
    C --> D[TerrainQuad (Root)]
    D --> E[TerrainPatch 1]
    D --> F[TerrainPatch 2]
    E -- "Adjust LOD" --> G[LODGeomap]
    F -- "Adjust LOD" --> G
    G -- "Update Index Buffer" --> H[TerrainPatch Mesh]
    style A fill:#ccf,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: LOD Control Flow**

The `LODGeomap` class is responsible for generating the mesh data and updating the index buffer of a `TerrainPatch` to reflect the chosen LOD level [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/LODGeomap.java:100-101](). It employs a geo-mipmapping algorithm to create a triangle strip mesh.

To prevent visual artifacts (seams) between patches of different LODs, each `TerrainPatch` needs to know the LOD of its neighbors. This information is used to "seam" the edges, ensuring a continuous surface [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java:74-76]().

Sources:
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainLodControl.java:100-101]()
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java:74-76]()
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/LODGeomap.java:100-101]()
- [jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java:49]()

### Normal Recalculation

When terrain heights are modified at runtime using `setHeight()`, the surface normals need to be recalculated to ensure correct lighting. The `NormalRecalcControl` is designed for this purpose. It is typically added to the root `TerrainQuad` [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:163](). This control ensures that normals are updated after any height modifications, maintaining visual consistency.

Sources:
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java:163]()

### Multi-Terrain LOD

For scenarios involving multiple independent terrain instances, the `MultiTerrainLodControl` can be used. This control manages the LOD for several `TerrainQuad` instances simultaneously, ensuring consistent LOD behavior across the entire scene.

Sources:
- [jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/MultiTerrainLodControl.java]()

## Terrain Materials

jMonkeyEngine provides several material definitions (`.j3md` files) specifically designed for terrain rendering, offering different levels of visual fidelity and feature sets. These materials handle texture splatting, normal mapping, and PBR properties.

### TerrainLighting

`TerrainLighting.j3md` is a basic terrain material that supports multiple diffuse and normal maps blended together using alpha maps. It uses a traditional Blinn-Phong lighting model.

Key features:
- **Diffuse Maps**: Up to 12 diffuse textures can be blended [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag:25-59]().
- **Normal Maps**: Corresponding normal maps can be used for each diffuse texture [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag:110-144]().
- **Alpha Maps**: Blending between diffuse textures is controlled by up to three alpha maps (`AlphaMap`, `AlphaMap_1`, `AlphaMap_2`) [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag:100-108, 156-165](). Each channel (R, G, B, A) of these alpha maps can control the blending of a different texture layer.
- **Scaling**: Each diffuse map can have an individual scale factor (`DiffuseMap_X_scale`) [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag:63-97]().
- **Tri-planar Mapping**: Supports tri-planar mapping to reduce texture stretching on steep slopes [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/TerrainLighting.j3md:100]().

The fragment shader `SPTerrainLighting.frag` performs the blending of diffuse and normal maps based on the alpha maps [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag:154-246](). The vertex shader `SPTerrainLighting.vert` handles vertex transformations and passes necessary data to the fragment shader.

Sources:
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/TerrainLighting.j3md:100]()
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.frag:25-59, 63-97, 100-108, 110-144, 154-246]()
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/SPTerrainLighting.vert]()

### PBRTerrain

`PBRTerrain.j3md` is a Physically Based Rendering (PBR) material for terrain. It extends the capabilities of `TerrainLighting` by incorporating PBR properties like metallic, roughness, and ambient occlusion.

Key features:
- **PBR Workflow**: Supports albedo, normal, metallic, roughness, and ambient occlusion maps.
- **Multiple Layers**: Similar to `TerrainLighting`, it supports blending up to 12 layers of albedo, normal, and metallic/roughness maps [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:129-187]().
- **Alpha Maps**: Uses alpha maps for blending terrain layers [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:189-191]().
- **Tri-planar Mapping**: Includes tri-planar mapping for all texture types to avoid stretching [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:126]().
- **Emissive Colors**: Each layer can have an emissive color [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:86-97]().
- **Sun Light Exposure**: Can use vertex colors or a `SunLightExposureMap` to control sun exposure [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:7-8]().
- **Specular AA**: Supports geometric specular anti-aliasing [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:33-37]().
- **Affliction Splatting**: A unique feature allowing for an "affliction" layer to be blended over the terrain, with parameters like `AfflictionRoughnessValue`, `AfflictionMetallicValue`, and `AfflictionEmissiveValue` [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:19-21](). This can be tri-planar mapped [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:16]().

The `PBRTerrain.frag` shader uses `PBRLightingUtils.glsllib` and `PBRTerrainUtils.glsllib` to calculate PBR lighting and blend terrain layers [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.frag:13-14]().

Sources:
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/PBRTerrain.j3md:7-8, 16, 19-21, 33-37, 86-97, 126, 129-187, 189-191]()
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.frag:13-14]()

### AdvancedPBRTerrain

`AdvancedPBRTerrain.j3md` is an enhanced PBR terrain material that leverages texture arrays to overcome the OpenGL texture unit limit, allowing for a greater number of terrain textures.

Key features:
- **Texture Arrays**: Uses `AlbedoTextureArray`, `NormalParallaxTextureArray`, and `MetallicRoughnessAoEiTextureArray` to store multiple textures in a single texture unit [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.j3md:15-17](). This allows for more than 12 layers of textures.
- **Packed Metallic/Roughness/AO/Emissive**: The `MetallicRoughnessAoEiTextureArray` packs Ambient Occlusion (Red), Roughness (Green), Metallic (Blue), and Emissive Intensity (Alpha) into a single texture [jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java:86-91]().
- **Parallax Mapping**: Supports parallax mapping for normal maps [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.j3md:165-176]().
- **Tri-planar Mapping for Texture Arrays**: Can apply tri-planar mapping to textures within the arrays [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.frag:68-76]().
- **Affliction Splatting**: Similar to `PBRTerrain`, it includes advanced affliction splatting capabilities [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.j3md:29-41]().
- **Debug Modes**: Includes a `DebugValuesMode` to visualize different PBR components (albedo, normals, roughness, metallic, AO, emissive, exposure, alpha, geometry normals) [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.j3md:183-192]().

The `AdvancedPBRTerrain.frag` shader demonstrates how to read and blend textures from texture arrays, applying tri-planar mapping where specified [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.frag:67-107]().

Sources:
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.j3md:15-17, 29-41, 165-176, 183-192]()
- [jme3-terrain/src/main/resources/Common/MatDefs/Terrain/AdvancedPBRTerrain.frag:67-107]()
- [jme3-examples/src/main/java/jme3test/terrain/PBRTerrainAdvancedTest.java:86-91]()

### Lighting Logic for Terrain Materials

The lighting calculations for these terrain materials are handled by various `MaterialLogic` classes, depending on the lighting configuration:
- `StaticPassLightingLogic`: For materials with no dynamic lighting.
- `SinglePassLightingLogic`: For materials that process all lights in a single pass.
- `MultiPassLightingLogic`: For materials that process lights in multiple passes, typically when the number of lights exceeds the shader's capacity.
- `SinglePassAndImageBasedLightingLogic`: This logic is used for PBR materials and handles both direct lights and image-based lighting (IBL) from light probes [jme3-core/src/main/java/com/jme3/material/logic/SinglePassAndImageBasedLightingLogic.java:34](). It sets shader defines like `NB_LIGHTS` and `NB_PROBES` and uploads light data and spherical harmonics coefficients to the shader [jme3-core/src/main/java/com/jme3/material/logic/SinglePassAndImageBasedLightingLogic.java:81-83, 124-140]().

The `SPLighting.vert` and `SPLighting.frag` shaders are examples of single-pass lighting shaders used by some materials [jme3-core/src/main/resources/Common/MatDefs/Light/SPLighting.vert](), [jme3-core/src/main/resources/Common/MatDefs/Light/SPLighting.frag](). They compute lighting per-vertex or per-fragment, handle parallax mapping, and apply reflection effects.

Sources:
- [jme3-core/src/main/java/com/jme3/material/logic/StaticPassLightingLogic]()
- [jme3-core/src/main/java/com/jme3/material/logic/SinglePassLightingLogic]()
- [jme3-core/src/main/java/com/jme3/material/logic/MultiPassLightingLogic]()
- [jme3-core/src/main/java/com/jme3/material/logic/SinglePassAndImageBasedLightingLogic.java:34, 81-83, 124-140]()
- [jme3-core/src/main/resources/Common/MatDefs/Light/SPLighting.vert]()
- [jme3-core/src/main/resources/Common/MatDefs/Light/SPLighting.frag]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java
- jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java
- jme3-core/src/main/java/com/jme3/app/LegacyApplication.java
- jme3-core/src/main/java/com/jme3/system/AppSettings.java
- jme3-core/src/main/java/com/jme3/system/JmeContext.java
- jme3-core/src/main/java/com/jme3/system/JmeSystem.java
- jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java
- jme3-core/src/main/java/com/jme3/system/NullContext.java
- jme3-core/src/main/java/com/jme3/system/Platform.java
- jme3-desktop/src/main/java/com/jme3/system/AWTContext.java
- jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java
- jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java
- jme3-desktop/src/test/java/com/jme3/system/NativeLibraryLoaderTest.java
- jme3-examples/src/main/java/jme3test/TestChooser.java
- jme3-examples/src/main/java/jme3test/TestChooserCli.java
- jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicPlayer.java
- jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java
- jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java
- jme3-nativeimage-plugin/build.gradle
- jme3-nativeimage-plugin/settings.gradle

</details>



## Purpose and Scope

This document describes jMonkeyEngine's cross-platform architecture and how it abstracts platform-specific functionality for desktop (Windows, Linux, macOS), mobile (Android, iOS), and VR environments. The system provides a unified API while handling platform differences in OpenGL context creation, native library loading, input handling, and resource management.

For information about LWJGL3-specific windowing and input implementation, see [LWJGL3 Window and Input](#4.1). For native library extraction and loading mechanics, see [Native Library Management](#4.2). For details on context lifecycle and implementations, see [Context Implementations](#4.3).

## Platform Architecture Overview

jMonkeyEngine's platform support is built around three core abstractions:

1.  **Platform Detection** - The `Platform` enum identifies the operating system and architecture
2.  **System Delegation** - `JmeSystemDelegate` implementations provide platform-specific functionality
3.  **Context Creation** - `JmeContext` implementations handle graphics context and input for each platform

```mermaid
graph TB
    App["Application Code"]
    JmeSystem["JmeSystem<br/>(Static Facade)"]
    Delegate["JmeSystemDelegate<br/>(Abstract)"]
    
    Desktop["JmeDesktopSystem"]
    Android["JmeAndroidSystem"]
    iOS["JmeIosSystem"]
    
    Platform["Platform Enum<br/>OS + Architecture"]
    
    ContextFactory["Context Factory"]
    
    LwjglWin["LwjglWindow<br/>(Desktop GLFW)"]
    LwjglCanvas["LwjglCanvas<br/>(AWT Embedded)"]
    LwjglOffscreen["LwjglOffscreenBuffer<br/>(Headless)"]
    OGLES["OGLESContext<br/>(Android)"]
    IGLES["IGLESContext<br/>(iOS)"]
    
    App --> JmeSystem
    JmeSystem --> Delegate
    JmeSystem --> Platform
    
    Delegate --> Desktop
    Delegate --> Android
    Delegate --> iOS
    
    Desktop --> ContextFactory
    Android --> ContextFactory
    iOS --> ContextFactory
    
    ContextFactory --> LwjglWin
    ContextFactory --> LwjglCanvas
    ContextFactory --> LwjglOffscreen
    ContextFactory --> OGLES
    ContextFactory --> IGLES
```

**Platform Abstraction Architecture**

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystem.java:1-309](), [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:1-295](), [jme3-core/src/main/java/com/jme3/system/Platform.java:1-219]()

## Platform Detection

The `Platform` enum in [jme3-core/src/main/java/com/jme3/system/Platform.java:37-148]() enumerates all supported operating system and architecture combinations:

| Platform Constant | Operating System | Architecture | 64-bit |
|-------------------|------------------|--------------|--------|
| `Windows32`       | Windows          | x86          | No     |
| `Windows64`       | Windows          | x86_64       | Yes    |
| `Windows_ARM64`   | Windows          | ARM          | Yes    |
| `Linux32`         | Linux            | x86          | No     |
| `Linux64`         | Linux            | x86_64       | Yes    |
| `Linux_ARM32`     | Linux            | ARM          | No     |
| `Linux_ARM64`     | Linux            | ARM          | Yes    |
| `MacOSX64`        | macOS            | x86_64       | Yes    |
| `MacOSX_ARM64`    | macOS            | ARM (Apple Silicon) | Yes |
| `Android_ARM5/6/7/8` | Android       | ARM variants | Varies |
| `iOS_ARM`         | iOS              | ARM          | No     |
| `Web`             | Browser          | Generic      | Yes    |

The platform is determined at runtime by `JmeSystemDelegate.getPlatform()` [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:218-263](), which examines system properties like `os.name` and `os.arch`.

```mermaid
graph LR
    Runtime["Runtime<br/>System.getProperty()"]
    
    OsName["os.name<br/>(Windows/Linux/Mac)"]
    OsArch["os.arch<br/>(x86/amd64/arm/etc)"]
    
    DetectOS["Detect OS"]
    DetectArch["Detect Architecture"]
    Detect64["Detect 64-bit"]
    
    Platform["Platform Enum"]
    
    Runtime --> OsName
    Runtime --> OsArch
    
    OsName --> DetectOS
    OsArch --> DetectArch
    OsArch --> Detect64
    
    DetectOS --> Platform
    DetectArch --> Platform
    Detect64 --> Platform
```

**Platform Detection Process**

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:218-263](), [jme3-core/src/main/java/com/jme3/system/Platform.java:154-189]()

## System Delegates

Each platform implements `JmeSystemDelegate` to provide platform-specific functionality:

```mermaid
graph TB
    JmeSystemDelegate["JmeSystemDelegate<br/>(Abstract Base)"]
    
    Desktop["JmeDesktopSystem<br/>jme3-desktop"]
    Android["JmeAndroidSystem<br/>jme3-android"]
    iOS["JmeIosSystem<br/>jme3-ios"]
    
    JmeSystemDelegate --> Desktop
    JmeSystemDelegate --> Android
    JmeSystemDelegate --> iOS
    
    Desktop --> |"newContext()"| LwjglContexts["LWJGL Contexts<br/>Display/Canvas/Offscreen"]
    Desktop --> |"newAudioRenderer()"| LwjglAudio["LWJGL OpenAL"]
    Desktop --> |"writeImageFile()"| AwtImage["AWT Image I/O"]
    
    Android --> |"newContext()"| OGLESContext["OGLESContext"]
    Android --> |"newAudioRenderer()"| AndroidAudio["Android OpenAL Soft"]
    Android --> |"writeImageFile()"| AndroidBitmap["Android Bitmap"]
    
    iOS --> |"newContext()"| iOSContext["IGLESContext"]
    iOS --> |"newAudioRenderer()"| iOSAudio["iOS OpenAL"]
    iOS --> |"writeImageFile()"| iOSImage["iOS Image I/O"]
```

**System Delegate Implementations**

### Desktop Platform (`JmeDesktopSystem`)

Located in [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:1-299](), this delegate supports:

-   **Context Creation**: Instantiates LWJGL contexts via reflection [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:131-159]()
    -   `LwjglDisplay` - Full windowed/fullscreen display
    -   `LwjglCanvas` - Embedded AWT canvas
    -   `LwjglOffscreenBuffer` - Headless rendering
-   **Audio Rendering**: Creates LWJGL OpenAL renderer [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:254-279]()
-   **Image I/O**: Uses AWT `ImageIO` for screenshots [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:104-128]()
-   **Native Library Loading**: Loads Bullet physics natives if present [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:282-293]()

### Android Platform (`JmeAndroidSystem`)

Located in [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:1-195](), this delegate provides:

-   **Context Creation**: Returns `OGLESContext` for OpenGL ES rendering [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:94-99]()
-   **Audio Rendering**: Uses Android OpenAL Soft implementation [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:103-108]()
-   **Image I/O**: Converts to Android `Bitmap` for storage [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:74-88]()
-   **Storage Folders**: Maps to Android internal/external storage [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:150-191]()
-   **Native Libraries**: Loads `bulletjme` directly via `System.loadLibrary()` [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:40-45]()

### iOS Platform (`JmeIosSystem`)

Located in [jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java:1-115](), this delegate handles:

-   **Context Creation**: Returns `IGLESContext` for iOS OpenGL ES
-   **Platform Detection**: Identifies iOS ARM variants
-   **Storage Management**: Uses iOS-specific storage paths

Sources: [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:1-299](), [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:1-195](), [jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java:1-115]()

## Context Creation Flow

The context creation process differs significantly between platforms. For details, see [Context Implementations](#4.3).

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Settings as "AppSettings"
    participant JmeSystem as "JmeSystem"
    participant Delegate as "JmeSystemDelegate"
    participant Context as "JmeContext"
    participant Native as "NativeLibraryLoader"
    participant GL as "OpenGL"
    
    App->>Settings: configure()
    App->>JmeSystem: newContext(settings, type)
    JmeSystem->>Delegate: getPlatform()
    Delegate-->>JmeSystem: Platform enum
    
    JmeSystem->>Delegate: newContext(settings, type)
    
    alt Desktop (LWJGL)
        Delegate->>Native: loadNativeLibrary("lwjgl", true)
        Native-->>Delegate: natives loaded
        Delegate->>Context: new LwjglWindow()
        Context->>GL: glfwInit()
        Context->>GL: glfwCreateWindow()
        Context->>GL: GL.createCapabilities()
    else Android
        Delegate->>Context: new OGLESContext()
        Context->>GL: eglGetDisplay()
        Context->>GL: eglCreateContext()
    else iOS
        Delegate->>Context: new IGLESContext()
        Context->>GL: iOS GL initialization
    end
    
    Delegate-->>App: JmeContext instance
    App->>Context: create(waitFor)
    Context->>App: listener.initialize()
```

**Platform-Specific Context Creation Sequence**

### Desktop Context Creation

For desktop platforms using LWJGL3, the `LwjglWindow` class [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1036]() performs:

1.  **GLFW Initialization** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:292-294]():
    ```
    glfwInit()
    glfwDefaultWindowHints()
    ```
2.  **OpenGL Version Selection** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:89-168]():
    -   Maps `AppSettings` renderer string to GLFW window hints
    -   Supports OpenGL 3.0 through 4.5 variants
    -   Sets forward compatibility and core profile flags
3.  **Window Creation** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:387-393]():
    ```
    window = glfwCreateWindow(width, height, title, monitor, NULL)
    glfwMakeContextCurrent(window)
    ```
4.  **Platform-Specific Handling**:
    -   **Wayland Support** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290](): Detects Wayland and optionally uses X11 platform via XWayland
    -   **macOS Threading** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:648-655](): Requires main thread execution
5.  **Capability Creation** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:211]():
    ```java
    GLCapabilities capabilities = createCapabilities(!renderer.equals(LWJGL_OPENGL2))
    ```

### Android Context Creation

Android uses `OGLESContext` [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:84-400]() which integrates with Android's `GLSurfaceView`:

-   Manages EGL display and surface
-   Handles Android activity lifecycle
-   Responds to surface creation/destruction events
-   Uses OpenGL ES 3.0 or better [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:158-161]()

### Renderer Selection

The `AppSettings` class [jme3-core/src/main/java/com/jme3/system/AppSettings.java:1-1321]() defines renderer constants:

| Constant           | OpenGL Version | Platform |
|--------------------|----------------|----------|
| `LWJGL_OPENGL2`    | 2.0            | Desktop  |
| `LWJGL_OPENGL30`   | 3.0            | Desktop  |
| `LWJGL_OPENGL32`   | 3.2            | Desktop (default) |
| `LWJGL_OPENGL33`   | 3.3            | Desktop  |
| `LWJGL_OPENGL40` - `LWJGL_OPENGL45` | 4.0-4.5 | Desktop |
| `JOGL_OPENGL_*`    | Various        | Desktop (JOGL backend) |
| `ANGLE_GLES3`      | GLES 3.0       | Desktop (ANGLE) |

Sources: [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1036](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:87-295](), [jme3-core/src/main/java/com/jme3/system/AppSettings.java:67-214](), [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:84-400]()

## Native Library Management

The native library system handles platform-specific binary dependencies. For details, see [Native Library Management](#4.2).

```mermaid
graph TB
    Register["NativeLibraries.registerDefaultLibraries()"]
    
    Libraries["NativeLibrary Registry<br/>Map&lt;Key, NativeLibrary&gt;"]
    
    Key["NativeLibrary.Key<br/>(name + platform)"]
    
    Lib["NativeLibrary<br/>name<br/>platform<br/>pathInJar<br/>extractedAsName"]
    
    Load["NativeLibraryLoader.loadNativeLibrary(name)"]
    
    Platform["JmeSystem.getPlatform()"]
    Lookup["Lookup in registry"]
    
    Extract["Extract to temp folder"]
    TempDir["getExtractionFolder()"]
    Hash["natives_&lt;hash&gt;"]
    
    SystemLoad["System.load(absolutePath)"]
    
    Register --> Libraries
    Libraries --> Key
    Libraries --> Lib
    
    Load --> Platform
    Load --> Lookup
    Lookup --> Extract
    Extract --> TempDir
    TempDir --> Hash
    Extract --> SystemLoad
```

**Native Library Loading Process**

### Registration

Native libraries are registered during static initialization in `NativeLibraries.registerDefaultLibraries()` [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:84]():

```java
NativeLibraryLoader.registerNativeLibrary(
    "lwjgl",                           // name
    Platform.Windows64,                // platform
    "natives/windows/lwjgl.dll",       // path in JAR
    "lwjgl.dll"                        // extract as
);
```

### Extraction Directory

The extraction folder [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:191-216]() is determined by:

1.  **Custom Override**: If `setCustomExtractionFolder()` was called
2.  **System Temp**: If writable, uses `java.io.tmpdir/jme3/natives_<hash>`
3.  **User Cache**: Falls back to OS-specific cache folder:
    -   **Windows**: `%LOCALAPPDATA%\jme3\natives_<hash>`
    -   **macOS**: `~/Library/Caches/jme3/natives_<hash>`
    -   **Linux**: `~/.cache/jme3/natives_<hash>`

The hash is computed from classpath and loader class modification time [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:276-308]() to ensure different versions use separate directories.

### Loading Process

When `loadNativeLibrary(name, required)` is called [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:435-537]():

1.  Looks up library by name + current platform
2.  Checks if library exists in classpath
3.  Extracts to temporary directory if newer or missing
4.  Calls `System.load()` with absolute path
5.  Throws `UnsatisfiedLinkError` if required and not found

### LWJGL3 Native Dependencies

LWJGL3 natives are declared as Gradle dependencies [jme3-lwjgl3/build.gradle:16-54]():

```gradle
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-windows') })
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-linux') })
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-macos') })
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-macos-arm64') })
// ... repeated for glfw, opengl, openal, jemalloc
```

This ensures platform-specific native JARs are automatically included at runtime.

Sources: [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:1-567](), [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:1-209](), [jme3-lwjgl3/build.gradle:1-64]()

## Platform-Specific Configuration

`AppSettings` provides numerous platform-specific configuration options:

### Desktop Settings

```mermaid
graph LR
    AppSettings["AppSettings"]
    
    Renderer["Renderer<br/>LWJGL_OPENGL32"]
    Audio["AudioRenderer<br/>LWJGL_OPENAL"]
    
    Window["Window Settings<br/>width, height<br/>fullscreen<br/>resizable"]
    
    Display["Display Selection<br/>monitor index"]
    
    OpenGL["OpenGL Hints<br/>samples (MSAA)<br/>depthBits<br/>stencilBits<br/>vsync"]
    
    Platform["Platform Hints<br/>useRetinaFrameBuffer<br/>x11PlatformPreferred"]
    
    AppSettings --> Renderer
    AppSettings --> Audio
    AppSettings --> Window
    AppSettings --> Display
    AppSettings --> OpenGL
    AppSettings --> Platform
```

**Desktop AppSettings Configuration**

Key desktop settings [jme3-core/src/main/java/com/jme3/system/AppSettings.java:271-304]():

| Setting              | Type    | Default   | Description                                |
|----------------------|---------|-----------|--------------------------------------------|
| `Width`              | int     | 640       | Framebuffer width                          |
| `Height`             | int     | 480       | Framebuffer height                         |
| `WindowWidth`        | int     | MIN_VALUE | Window width (for HiDPI)                   |
| `WindowHeight`       | int     | MIN_VALUE | Window height (for HiDPI)                  |
| `Fullscreen`         | boolean | false     | Fullscreen mode                            |
| `VSync`              | boolean | true      | Vertical sync                              |
| `FrameRate`          | int     | -1        | FPS limit (-1 = unlimited)                 |
| `Samples`            | int     | 0         | MSAA samples                               |
| `Display`            | int     | 0         | Monitor index                              |
| `Resizable`          | boolean | false     | Window resizable                           |
| `UseRetinaFrameBuffer` | boolean | false     | macOS Retina support                       |
| `X11PlatformPreferred` | boolean | false     | Use X11 on Wayland                         |

### GLFW Platform Selection

On Linux with Wayland, LWJGL3 can optionally use X11 via XWayland [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290]():

```java
if (glfwPlatformSupported(GLFW_PLATFORM_WAYLAND)) {
    if (settings.isX11PlatformPreferred() && glfwPlatformSupported(GLFW_PLATFORM_X11)) {
        glfwInitHint(GLFW_PLATFORM, GLFW_PLATFORM_X11);
    }
    
    glfwInitHint(GLFW_WAYLAND_LIBDECOR, 
        settings.isFullscreen() ? GLFW_WAYLAND_DISABLE_LIBDECOR : GLFW_WAYLAND_PREFER_LIBDECOR);
}
```

### Android Settings

Android-specific settings include:

-   `TouchEmulateMouse` - Converts touch to mouse events
-   `TouchEmulateKeyboard` - Enables soft keyboard
-   `AlphaBits` - Surface view transparency (0 = opaque, 8+ = translucent)

### Multi-Monitor Support

The `Displays` class enumerates available monitors [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1010-1034]():

```java
PointerBuffer displays = glfwGetMonitors();
for (int i = 0; i < displays.limit(); i++) {
    long monitorI = displays.get(i);
    GLFWVidMode modes = glfwGetVideoMode(monitorI);
    displayList.setInfo(monPos, name, width, height, refreshRate);
}
```

Applications can query and select monitors via `JmeContext.getDisplays()` and set the target monitor via `AppSettings.setDisplay(index)`.

Sources: [jme3-core/src/main/java/com/jme3/system/AppSettings.java:271-872](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1010-1034]()

## Input System Platform Abstraction

Input handling is abstracted through interfaces that have platform-specific implementations. For details, see [LWJGL3 Window and Input](#4.1).

```mermaid
graph TB
    subgraph "Input Interfaces"
        KeyInput["KeyInput"]
        MouseInput["MouseInput"]
        JoyInput["JoyInput"]
        TouchInput["TouchInput"]
    end
    
    subgraph "Desktop (LWJGL3/GLFW)"
        GlfwKey["GlfwKeyInput<br/>GLFW callbacks"]
        GlfwMouse["GlfwMouseInput<br/>GLFW callbacks"]
        SdlJoy["SdlJoystickInput<br/>SDL_GameController"]
    end
    
    subgraph "Desktop (LWJGL2)"
        LwjglKey["LwjglKeyInput<br/>Keyboard.poll()"]
        LwjglMouse["LwjglMouseInput<br/>Mouse.poll()"]
        JInput["JInputJoyInput<br/>JInput library"]
    end
    
    subgraph "Android"
        AndroidKey["AndroidInput<br/>onKeyDown/onKeyUp"]
        AndroidTouch["AndroidInput<br/>onTouchEvent"]
    end
    
    subgraph "iOS"
        iOSKey["IosInput"]
        iOSTouch["IosInput"]
    end
    
    KeyInput -.-> GlfwKey
    KeyInput -.-> LwjglKey
    KeyInput -.-> AndroidKey
    KeyInput -.-> iOSKey
    
    MouseInput -.-> GlfwMouse
    MouseInput -.-> LwjglMouse
    
    JoyInput -.-> SdlJoy
    JoyInput -.-> JInput
    
    TouchInput -.-> AndroidTouch
    TouchInput -.-> iOSTouch
```

**Platform-Specific Input Implementations**

### GLFW Input (Desktop LWJGL3)

The GLFW-based input system uses callback-driven event handling:

**Keyboard** - `SdlKeyInput` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:49-207]():
-   Registers `SDL_Event` for key press/release [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:130-145]()
-   Queues events and processes them in `update()` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:172-180]()

**Mouse** - `SdlMouseInput` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:65-408]():
-   `SDL_Event` for movement, wheel, and buttons [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:146-176]()
-   Handles HiDPI scaling via window content scale [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:147-150]()

**Joystick** - `SdlJoystickInput` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:50-234]():
-   Polls joystick state each frame [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:149-183]()
-   Uses SDL GameController API [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:154-182]()
-   Supports hot-plug via `SDL_Event` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:275-291]()

### Context-Specific Input Initialization

The input system is initialized when the context is created [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:261-292]():

```java
if (keyInput != null) {
    keyInput.initialize();
}
if (mouseInput != null) {
    mouseInput.initialize();
}
if (joyInput != null) {
    joyInput.initialize();
}
```

Input instances are created by the context:
-   `LwjglWindow.getKeyInput()` returns `new SdlKeyInput(this)` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:851-856]()
-   `LwjglWindow.getMouseInput()` returns `new SdlMouseInput(this)` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/LwjglWindow.java:843-848]()
-   `LwjglWindow.getJoyInput()` returns `new SdlJoystickInput()` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:835-840]()

### Input Context Reset

When the window is recreated (e.g., after changing display settings), input contexts must be reset [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:776-783]():

```java
if (keyInput != null && keyInput.isInitialized()) {
    keyInput.resetContext();
}
if (mouseInput != null && mouseInput.isInitialized()) {
    mouseInput.resetContext();
}
```

This re-registers SDL callbacks with the new window handle [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:194-242]().

Sources: [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:49-207](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:65-408](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:50-234](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:261-292]()

## Platform-Specific Features

### Desktop-Only Features

**Multiple Renderer Backends**
Desktop supports both LWJGL and JOGL backends [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:131-190]():
-   LWJGL: Default, uses native LWJGL bindings
-   JOGL: Alternative, uses JogAmp JOGL bindings

**AWT Integration**
Desktop can embed rendering in AWT/Swing via `AwtPanelsContext` [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:1-299]():
-   Creates `AwtPanel` with off-screen window
-   Renders to framebuffer, copies to AWT `Canvas`
-   Integrates with Swing component hierarchy

**Headless Rendering**
`LwjglOffscreenBuffer` enables server-side rendering [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:1-116]():
-   No visible window
-   Useful for screenshots, video encoding, AI training

### Android-Specific Features

**Lifecycle Management**
Android context handles activity lifecycle events:
-   `onPause()` / `onResume()` - Releases/restores GL context
-   `onDestroy()` - Cleanup
-   `onLowMemory()` - Memory pressure handling

**Touch Input**
Android provides multi-touch events through `TouchInput`:
-   Touch position, pressure, size
-   Multi-finger gestures
-   Emulation of mouse/keyboard for compatibility

### VR Platform Support

The VR module [jme3-vr/build.gradle:1-31]() extends desktop support for VR headsets:

```mermaid
graph LR
    LwjglContext["LwjglContext<br/>(Base Desktop)"]
    
    LwjglContextVR["LwjglContextVR<br/>(VR Extension)"]
    
    OSVR["OSVR<br/>Open VR API"]
    LibOVR["LibOVR<br/>Oculus SDK"]
    OpenVR["OpenVR<br/>SteamVR"]
    
    LwjglContext --> LwjglContextVR
    
    LwjglContextVR --> OSVR
    LwjglContextVR --> LibOVR
    LwjglContextVR --> OpenVR
```

**VR Platform Architecture**

VR support [jme3-vr/src/main/java/com/jme3/system/lwjgl/LwjglContextVR.java:1-330]() adds:
-   Dual eye rendering with separate view matrices
-   Head tracking integration
-   Controller input via VR APIs
-   Render-to-texture for head-mounted displays

Dependencies include LWJGL3 bindings for OVR and OpenVR [jme3-vr/build.gradle:12-21]():
```gradle
api libs.lwjgl3.ovr
api libs.lwjgl3.openvr
```

Sources: [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:131-190](), [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:1-299](), [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:1-116](), [jme3-vr/build.gradle:1-31](), [jme3-vr/src/main/java/com/jme3/system/lwjgl/LwjglContextVR.java:1-330]()

## Storage and Resource Management

Platform-specific storage locations are managed through `JmeSystemDelegate.getStorageFolder()`:

### Desktop Storage

[jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:92-123]():
-   **Internal/External**: Both map to `~/.jme3/`
-   Creates directory if it doesn't exist
-   Returns `null` if low permissions mode is active

### Android Storage

[jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:134-175]():
-   **Internal**: `/data/data/<package>/app_/` - Private to app, deleted on uninstall
-   **External**: `/mnt/sdcard/Android/data/<package>/files/` - Accessible via USB, deleted on uninstall

Both use Android API methods:
-   `Context.getDir()` for internal
-   `Context.getExternalFilesDir()` for external

### Asset Loading

Asset configuration differs per platform [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:74-76]():
-   **Desktop**: `com/jme3/asset/Desktop.cfg`
-   **Android**: `com/jme3/asset/Android.cfg`

These configs specify:
-   Asset loaders for various formats
-   Classpath roots for resources
-   Platform-specific texture compression support

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:92-123](), [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:134-175]()

## Summary of Platform Support Components

| Component           | Desktop            | Android          | iOS          | Purpose                                |
|---------------------|--------------------|------------------|--------------|----------------------------------------|
| `JmeSystemDelegate` | `JmeDesktopSystem` | `JmeAndroidSystem` | `JmeIosSystem` | Platform-specific system operations    |
| Context             | `LwjglWindow`      | `OGLESContext`   | `IGLESContext` | Graphics context management            |
| OpenGL              | OpenGL 2.0-4.5     | OpenGL ES 3.0+   | OpenGL ES 2.0/3.0 | Graphics API                           |
| Window Library      | GLFW               | Android SurfaceView | iOS UIView   | Windowing system                       |
| Keyboard            | `SdlKeyInput`      | `AndroidInput`   | `IosInput`   | Keyboard events                        |
| Mouse               | `SdlMouseInput`    | N/A              | N/A          | Mouse events                           |
| Touch               | N/A                | `AndroidInput`   | `IosInput`   | Touch events                           |
| Joystick            | `SdlJoystickInput` | N/A              | N/A          | Game controller support                |
| Audio               | LWJGL OpenAL       | Android OpenAL Soft | iOS OpenAL   | Audio rendering                        |
| Native Libs         | Extract + load     | Direct `loadLibrary()` | iOS frameworks | Native code loading                    |
| Storage             | `~/.jme3/`         | App-specific dirs | App sandbox  | Persistent storage                     |

The platform support architecture enables jMonkeyEngine to provide a consistent API across diverse platforms while accommodating the unique requirements and capabilities of each target environment. Platform detection, context abstraction, and native library management work together to make cross-platform development transparent to application developers.

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystem.java:1-309](), [jme3-core/src/main/java/com/jme3/system/Platform.java:1-219](), [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:1-299](), [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:1-195](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1036]()

---

# Page: LWJGL3 Window and Input

# LWJGL3 Window and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android-examples/src/main/java/jme3test/android/TestAndroidResources.java
- jme3-android-examples/src/main/res/drawable-hdpi/drawable_monkey.png
- jme3-android-examples/src/main/res/drawable-ldpi/drawable_monkey.png
- jme3-android-examples/src/main/res/drawable-mdpi/drawable_monkey.png
- jme3-android-examples/src/main/res/drawable-xhdpi/drawable_monkey.png
- jme3-android/src/main/java/com/jme3/input/android/AndroidGestureProcessor.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidInputHandler.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidJoyInput.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidJoyInput14.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidJoystickJoyInput14.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidKeyMapping.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidSensorJoyInput.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidTouchInput.java
- jme3-android/src/main/java/com/jme3/input/android/AndroidTouchInput14.java
- jme3-android/src/main/java/com/jme3/system/android/AndroidHapticFeedback.java
- jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java
- jme3-core/src/main/java/com/jme3/app/LegacyApplication.java
- jme3-core/src/main/java/com/jme3/app/state/ConstantVerifierState.java
- jme3-core/src/main/java/com/jme3/input/AbstractJoystick.java
- jme3-core/src/main/java/com/jme3/input/CameraInput.java
- jme3-core/src/main/java/com/jme3/input/ChaseCamera.java
- jme3-core/src/main/java/com/jme3/input/FlyByCamera.java
- jme3-core/src/main/java/com/jme3/input/HapticDevice.java
- jme3-core/src/main/java/com/jme3/input/InputManager.java
- jme3-core/src/main/java/com/jme3/input/JoyInput.java
- jme3-core/src/main/java/com/jme3/input/Joystick.java
- jme3-core/src/main/java/com/jme3/input/JoystickCompatibilityMappings.java
- jme3-core/src/main/java/com/jme3/input/JoystickConnectionListener.java
- jme3-core/src/main/java/com/jme3/input/KeyInput.java
- jme3-core/src/main/java/com/jme3/input/dummy/DummyKeyInput.java
- jme3-core/src/main/java/com/jme3/input/event/JoyAxisEvent.java
- jme3-core/src/main/java/com/jme3/renderer/Camera.java
- jme3-core/src/main/java/com/jme3/system/AppSettings.java
- jme3-core/src/main/java/com/jme3/system/JmeContext.java
- jme3-core/src/main/java/com/jme3/system/NullContext.java
- jme3-desktop/src/main/java/com/jme3/input/AWTKeyInput.java
- jme3-desktop/src/main/java/com/jme3/input/AWTMouseInput.java
- jme3-desktop/src/main/java/com/jme3/input/awt/AwtKeyInput.java
- jme3-desktop/src/main/java/com/jme3/input/awt/AwtMouseInput.java
- jme3-desktop/src/main/java/com/jme3/system/AWTContext.java
- jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java
- jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java
- jme3-examples/src/main/java/jme3test/awt/TestCanvas.java
- jme3-examples/src/main/java/jme3test/awt/TestSafeCanvas.java
- jme3-examples/src/main/java/jme3test/input/TestIssue1692.java
- jme3-examples/src/main/java/jme3test/input/TestJoystick.java
- jme3-examples/src/main/java/jme3test/renderer/TestAspectFov.java
- jme3-examples/src/main/java/jme3test/renderer/TestAspectRatio.java
- jme3-examples/src/main/java/jme3test/renderer/TestSplitScreen.java
- jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java
- jme3-lwjgl/src/main/java/com/jme3/input/lwjgl/JInputJoyInput.java
- jme3-lwjgl/src/main/java/com/jme3/input/lwjgl/LwjglKeyInput.java
- jme3-lwjgl/src/main/java/com/jme3/input/lwjgl/LwjglMouseInput.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java
- jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java
- jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/Sync.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjglx/LwjglxDefaultGLPlatform.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjglx/LwjglxGLPlatform.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjglx/MacOSXGLPlatform.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjglx/Win32GLPlatform.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjglx/X11GLPlatform.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/material/FbxMaterialProperties.java

</details>



## Purpose and Scope

This page documents the LWJGL3-based windowing and input handling system in jMonkeyEngine. It covers the GLFW-based window creation, OpenGL context initialization, and input device management (mouse, keyboard, joystick) for desktop platforms.

This system provides the concrete desktop implementation of the platform abstraction layer. For information about:
- Platform abstraction interfaces and the overall context system, see [Context Implementations](#4.3)
- Native library loading mechanisms, see [Native Library Management](#4.2)
- Higher-level application settings and configuration, see the `AppSettings` class in [jme3-core/src/main/java/com/jme3/system/AppSettings.java:1-1000]()

**Key Components:**
- `LwjglWindow` - Main GLFW window wrapper and context manager
- `SdlMouseInput`, `SdlKeyInput`, `SdlJoystickInput` - Input device implementations
- `LwjglContext` - OpenGL initialization and renderer setup
- `AppSettings` - Configuration store for window and rendering properties

---

## Architecture Overview

The LWJGL3 windowing system integrates SDL3 for cross-platform window management and input handling. The following diagram shows how the major components interact:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application"]
        Settings["AppSettings<br/>Configuration"]
    end
    
    subgraph "Window Management"
        LwjglWindow["LwjglWindow<br/>SDL3 Window Wrapper"]
        LwjglContext["LwjglContext<br/>OpenGL Initialization"]
        LwjglCanvas["LwjglCanvas<br/>AWT Integration"]
        LwjglOffscreen["LwjglOffscreenBuffer<br/>Headless Rendering"]
    end
    
    subgraph "SDL3 Layer"
        SDL["SDL3 Library<br/>SDL_Init, SDL_CreateWindow"]
        SDLCallbacks["SDL3 Callbacks<br/>Window/Input Events"]
    end
    
    subgraph "Input System"
        SdlMouse["SdlMouseInput<br/>Mouse Events"]
        SdlKey["SdlKeyInput<br/>Keyboard Events"]
        SdlJoy["SdlJoystickInput<br/>Gamepad Events"]
        InputMgr["InputManager<br/>Event Processing"]
    end
    
    subgraph "OpenGL Context"
        GLInit["GL.createCapabilities"]
        GLRenderer["GLRenderer<br/>Rendering Backend"]
    end
    
    App --> Settings
    App --> LwjglWindow
    Settings --> LwjglWindow
    
    LwjglWindow --> LwjglContext
    LwjglWindow --> SDL
    LwjglWindow --> SDLCallbacks
    
    LwjglCanvas --> LwjglWindow
    LwjglOffscreen --> LwjglWindow
    
    SDLCallbacks --> SdlMouse
    SDLCallbacks --> SdlKey
    SDLCallbacks --> SdlJoy
    
    SdlMouse --> InputMgr
    SdlKey --> InputMgr
    SdlJoy --> InputMgr
    
    LwjglContext --> GLInit
    GLInit --> GLRenderer
    
    SDL --> GLInit
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1035](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:1-565]()

---

## Window Creation and Lifecycle

### LwjglWindow Class Hierarchy

`LwjglWindow` is an abstract class that extends `LwjglContext` and implements `Runnable`. It supports three context types defined in `JmeContext.Type`:

| Context Type | Implementation | Use Case |
|-------------|----------------|----------|
| `Display` | `LwjglWindow` | Standard application window |
| `Canvas` | `LwjglCanvas` | Embedded in AWT/Swing UI |
| `OffscreenSurface` | `LwjglOffscreenBuffer` | Headless rendering |

```mermaid
graph TB
    JmeContext["«interface»<br/>JmeContext"]
    LwjglContext["LwjglContext<br/>Abstract base class<br/>OpenGL initialization"]
    LwjglWindow["LwjglWindow<br/>SDL3 window management<br/>Input integration<br/>Main render loop"]
    LwjglDisplay["LwjglDisplay<br/>Standard window"]
    LwjglCanvas["LwjglCanvas<br/>AWT embedded"]
    LwjglOffscreen["LwjglOffscreenBuffer<br/>No visible window"]
    
    JmeContext -.implements.- LwjglContext
    LwjglContext --> LwjglWindow
    LwjglWindow --> LwjglDisplay
    LwjglWindow --> LwjglCanvas
    LwjglWindow --> LwjglOffscreen
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:110](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:81]()

### Window Creation Flow

The window creation process follows this sequence:

```mermaid
sequenceDiagram
    participant App as Application
    participant Win as LwjglWindow
    participant SDL as SDL3 Library
    participant Ctx as OpenGL Context
    participant Input as Input Devices
    
    App->>Win: create(waitFor)
    Win->>Win: mainThread = new Thread(this)
    Win->>Win: run()
    Win->>Win: initInThread()
    Win->>Win: createContext(settings)
    Win->>SDL: SDL_Init(SDL_INIT_VIDEO | SDL_INIT_EVENTS)
    Win->>Win: Configure window attributes<br/>from AppSettings
    Win->>SDL: SDL_CreateWindow()
    SDL-->>Win: window handle
    Win->>SDL: SDL_GL_MakeCurrent(window)
    Win->>Win: Set callbacks:<br/>SDL_Event polling
    Win->>Ctx: GL.createCapabilities()
    Win->>Ctx: Initialize GLRenderer
    Win->>Input: Initialize input devices
    Win->>App: listener.initialize()
    
    loop Render Loop
        Win->>App: listener.update()
        Win->>SDL: SDL_GL_SwapWindow(window)
        Win->>SDL: SDL_PollEvent()
    end
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:642-663](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:670-715](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:265-480]()

### Platform-Specific Initialization

SDL3 handles much of the platform-specific windowing, but jMonkeyEngine still configures certain aspects:

**Wayland/X11 Platform Selection:**
```java
// Code flow in createContext()
if (Platform.get() == Platform.Linux64 || Platform.get() == Platform.Linux_ARM64) {
    if (settings.isX11PlatformPreferred()) {
        SDL_setenv_unsafe("SDL_VIDEODRIVER", "x11");
    } else {
        SDL_setenv_unsafe("SDL_VIDEODRIVER", "wayland");
    }
}
```
This allows preferring X11 over Wayland on Linux by setting the `SDL_VIDEODRIVER` environment variable. [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290]()

**macOS Threading Requirements:**
On macOS, the window and render loop must execute on the main thread due to AppKit restrictions:
```java
if (Platform.get() == Platform.MacOSX64 || Platform.get() == Platform.MacOSX_ARM64) {
    mainThread = Thread.currentThread();
    mainThread.setName("jME3 Main");
    run(); // Execute directly, no separate thread
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:648-662]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:648-662]()

---

## OpenGL Context Configuration

### Renderer Version Selection

The engine supports OpenGL versions from 2.0 to 4.5, and OpenGL ES 3.0 via ANGLE. The renderer version is specified via `AppSettings` and translated to SDL GL attributes:

| AppSettings Constant | OpenGL Version | Profile | Forward Compatible |
|---------------------|----------------|---------|-------------------|
| `LWJGL_OPENGL2` | 2.0 | ANY | No |
| `LWJGL_OPENGL30` | 3.0 | ANY | Yes |
| `LWJGL_OPENGL31` | 3.1 | ANY | Yes |
| `LWJGL_OPENGL32` | 3.2 | CORE | Yes |
| `LWJGL_OPENGL33` | 3.3 | CORE | Yes |
| `LWJGL_OPENGL40` | 4.0 | CORE | Yes |
| `LWJGL_OPENGL41` | 4.1 | CORE | Yes |
| `LWJGL_OPENGL42` | 4.2 | CORE | Yes |
| `LWJGL_OPENGL43` | 4.3 | CORE | Yes |
| `LWJGL_OPENGL44` | 4.4 | CORE | Yes |
| `LWJGL_OPENGL45` | 4.5 | CORE | Yes |
| `ANGLE_GLES3` | ES 3.0 | ES | No |

The version configuration is stored in `RENDER_CONFIGS` map and applied during context creation:

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:154-262](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:298-314](), [jme3-core/src/main/java/com/jme3/system/AppSettings.java:75-213]()

### Window Attribute Configuration

SDL GL attributes are configured from `AppSettings` before window creation:

```mermaid
graph LR
    Settings["AppSettings"] --> Attributes["SDL GL Attributes"]
    
    Attributes --> Version["OpenGL Version<br/>SDL_GL_CONTEXT_MAJOR_VERSION/MINOR_VERSION"]
    Attributes --> Profile["Profile<br/>SDL_GL_CONTEXT_PROFILE_MASK"]
    Attributes --> Debug["Debug Context<br/>SDL_GL_CONTEXT_FLAGS"]
    Attributes --> Gamma["SRGB Support<br/>SDL_GL_FRAMEBUFFER_SRGB_CAPABLE"]
    Attributes --> Depth["Depth/Stencil Bits<br/>SDL_GL_DEPTH_SIZE/SDL_GL_STENCIL_SIZE"]
    Attributes --> MSAA["Multisampling<br/>SDL_GL_MULTISAMPLEBUFFERS/SDL_GL_MULTISAMPLESAMPLES"]
    Attributes --> Stereo["Stereo 3D<br/>SDL_GL_STEREO"]
```

**Key Attribute Configurations:**
- **Debug Context**: Enabled via `settings.getBoolean("RendererDebug")` → `SDL_GL_CONTEXT_DEBUG_FLAG` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:320-322]()
- **Gamma Correction**: `settings.isGammaCorrection()` → `SDL_GL_FRAMEBUFFER_SRGB_CAPABLE` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:323-325]()
- **Multisampling**: `settings.getSamples()` → `SDL_GL_MULTISAMPLEBUFFERS`, `SDL_GL_MULTISAMPLESAMPLES` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:326-330]()
- **VSync**: `settings.isVSync()` → `SDL_GL_SetSwapInterval(1)` after context creation [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:434-439]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:296-349](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:434-439]()

### OpenGL Capability Detection

After context creation, OpenGL capabilities are initialized:

```java
GLCapabilities capabilities = createCapabilities(!renderer.equals(AppSettings.LWJGL_OPENGL2));

if (!capabilities.OpenGL20) {
    throw new RendererException("OpenGL 2.0 or higher is required");
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:208-211]()

The engine then instantiates platform-specific OpenGL wrappers:
- `LwjglGL` - Core OpenGL functions
- `LwjglGLExt` - Extension functions (instancing, multisampling)
- `LwjglGLFboGL3` or `LwjglGLFboEXT` - Framebuffer operations

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:208-252]()

---

## Input System Integration

### Input Device Architecture

Each input device (mouse, keyboard, joystick) follows the same pattern:
1. SDL events are polled and dispatched
2. Events are queued in device-specific collections
3. `update()` method processes queued events and notifies the `RawInputListener`

```mermaid
graph TB
    subgraph "SDL Event Polling"
        SDLEventLoop["SDL_PollEvent()"]
        SDL_Event["SDL_Event"]
    end
    
    subgraph "Input Implementations"
        MouseImpl["SdlMouseInput<br/>mouseMotionEvents Queue<br/>mouseButtonEvents Queue"]
        KeyImpl["SdlKeyInput<br/>keyInputEvents Queue"]
        JoyImpl["SdlJoystickInput<br/>SDL_JoystickUpdate()"]
    end
    
    subgraph "Application Layer"
        InputMgr["InputManager<br/>RawInputListener"]
        Actions["Action Mappings<br/>Analog Listeners"]
    end
    
    SDLEventLoop --> SDL_Event
    SDL_Event --> MouseImpl
    SDL_Event --> KeyImpl
    SDL_Event --> JoyImpl
    
    MouseImpl --> InputMgr
    KeyImpl --> InputMgr
    JoyImpl --> InputMgr
    
    InputMgr --> Actions
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:1-299](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:1-164](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:1-260]()

### Mouse Input Processing

`SdlMouseInput` handles cursor position, scrolling, and button events by processing `SDL_Event` types:

**Event Handling:**
The `LwjglWindow`'s event loop polls `SDL_Event`s and dispatches them to the appropriate input handlers.
```java
// Inside LwjglWindow.runLoop()
while (SDL_PollEvent(event)) {
    switch (event.type()) {
        case SDL_EVENT_MOUSE_MOTION:
            mouseInput.onMouseMotion(event.motion());
            break;
        case SDL_EVENT_MOUSE_BUTTON_DOWN:
        case SDL_EVENT_MOUSE_BUTTON_UP:
            mouseInput.onMouseButton(event.button());
            break;
        case SDL_EVENT_MOUSE_WHEEL:
            mouseInput.onMouseWheel(event.wheel());
            break;
        // ... other event types
    }
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

**HiDPI/Content Scale Handling:**
Mouse coordinates are scaled based on window content scale to handle HiDPI displays. The `SdlMouseInput` stores the current window height to correctly invert Y-coordinates.
```java
// In SdlMouseInput.onMouseMotion()
int x = (int) (motion.x() * inputScale.x);
int y = (int) ((currentHeight - motion.y()) * inputScale.y);
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:146-161]()

**Event Processing:**
The `update()` method drains event queues and forwards to the listener:
```java
while (!mouseMotionEvents.isEmpty()) {
    listener.onMouseMotionEvent(mouseMotionEvents.poll());
}
while (!mouseButtonEvents.isEmpty()) {
    listener.onMouseButtonEvent(mouseButtonEvents.poll());
}
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:282-303]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:1-299](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

### Keyboard Input Processing

`SdlKeyInput` processes `SDL_EVENT_KEY_DOWN` and `SDL_EVENT_KEY_UP` events:

**Key Event Handling:**
```java
// Inside LwjglWindow.runLoop()
switch (event.type()) {
    case SDL_EVENT_KEY_DOWN:
    case SDL_EVENT_KEY_UP:
        keyInput.onKeyEvent(event.key());
        break;
    case SDL_EVENT_TEXT_INPUT:
        keyInput.onTextInput(event.text());
        break;
    // ...
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

**Key Mapping:**
SDL key codes are converted to jME key codes via `SdlKeyMap.toJmeKeyCode()`.
```java
// In SdlKeyInput.onKeyEvent()
int jmeKey = SdlKeyMap.toJmeKeyCode(keyEvent.keysym().sym());
KeyInputEvent event = new KeyInputEvent(jmeKey, '\0', keyEvent.state() == SDL_PRESSED, keyEvent.repeat() != 0);
keyInputEvents.add(event);
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:129-164]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:1-164](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

### Joystick Input Processing

`SdlJoystickInput` uses SDL's joystick API for gamepad and joystick support. It relies on `SDL_JoystickUpdate()` for polling and `SDL_Event`s for connection/disconnection.

**Joystick Detection:**
On initialization, the system scans for connected joysticks:
```java
// In SdlJoystickInput.initialize()
for (int i = 0; i < SDL_GetNumJoysticks(); i++) {
    if (SDL_IsJoystickAttached(SDL_JoystickGetDeviceInstanceID(i))) {
        long sdlJoystick = SDL_JoystickOpen(SDL_JoystickGetDeviceInstanceID(i));
        // ... create GlfwJoystick object and store
    }
}
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:89-127]()

**Polling Updates:**
Every frame, `SDL_JoystickUpdate()` is called, and then axis and button states are queried:
```java
// In SdlJoystickInput.update()
SDL_JoystickUpdate();
for (Map.Entry<Integer, SdlJoystick> entry : joysticks.entrySet()) {
    // Poll axes
    for (JoystickAxis axis : entry.getValue().getAxes()) {
        short value = SDL_JoystickGetAxis(entry.getValue().getSdlJoystick(), axis.getAxisId());
        // ... convert and dispatch JoyAxisEvent
    }
    
    // Poll buttons
    for (JoystickButton button : entry.getValue().getButtons()) {
        byte state = SDL_JoystickGetButton(entry.getValue().getSdlJoystick(), button.getButtonId());
        // ... dispatch JoyButtonEvent if state changed
    }
}
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:144-183]()

**Hot-plug Support:**
SDL provides events for joystick connection/disconnection:
```java
// Inside LwjglWindow.runLoop()
switch (event.type()) {
    case SDL_EVENT_JOYSTICK_ADDED:
        joyInput.onJoystickAdded(event.jdevice());
        break;
    case SDL_EVENT_JOYSTICK_REMOVED:
        joyInput.onJoystickRemoved(event.jdevice());
        break;
    // ...
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:1-260](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

### Context Reset on Window Restart

When a window is restarted (e.g., resolution change), input contexts must be reset because SDL event handling might be tied to the window:

```java
private void restartContext() {
    destroyContext();
    createContext(settings);
    reinitContext();
    
    // Reinitialize input with new window handle
    if (keyInput != null && keyInput.isInitialized()) {
        keyInput.resetContext();
    }
    if (mouseInput != null && mouseInput.isInitialized()) {
        mouseInput.resetContext();
    }
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:766-785]()

The `resetContext()` methods close old callbacks and register new ones with the new window:
```java
public void resetContext() {
    if (!context.isRenderable()) return;
    
    closeCallbacks();
    initCallbacks();
}
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:194-201](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:98-105]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:766-785](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:194-201](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:98-105]()

---

## Window Size and Framebuffer Management

### Size Distinction: Window vs Framebuffer

SDL3 distinguishes between **window size** (in screen coordinates) and **drawable size** (in pixels). These differ on HiDPI displays:

| Dimension | Unit | Use Case | SDL Function |
|-----------|------|----------|---------------|
| Window Width/Height | Screen coordinates | UI layout, positioning | `SDL_GetWindowSize()` |
| Drawable Width/Height | Pixels | Rendering resolution | `SDL_GL_GetDrawableSize()` |
| Content Scale | Ratio | DPI scaling factor | Calculated from window/drawable sizes |

**Example:** On a 2x Retina display:
- Window size: 800×600 (screen coordinates)
- Drawable size: 1600×1200 (pixels)
- Content scale: 2.0×2.0

```mermaid
graph LR
    WinSize["Window Size<br/>800x600 coords"] --> Scale["Content Scale<br/>2.0 x 2.0"]
    Scale --> DrawableSize["Drawable Size<br/>1600x1200 pixels"]
    
    DrawableSize --> Render["OpenGL Rendering<br/>Uses pixel dimensions"]
    WinSize --> Input["Mouse Input<br/>Uses screen coordinates"]
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:482-513](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:899-910]()

### Size Update Handling

`LwjglWindow` processes `SDL_EVENT_WINDOW_RESIZED` and `SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED` events to update sizes:

```java
// Inside LwjglWindow.runLoop()
switch (event.type()) {
    case SDL_EVENT_WINDOW_RESIZED:
    case SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED:
        updateSizes();
        break;
    // ...
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

The `updateSizes()` method coordinates all size-related updates:

```java
private void updateSizes() {
    // Update window size in settings
    SDL_GetWindowSize(window, width, height);
    int windowWidth = width[0] < 1 ? 1 : width[0];
    int windowHeight = height[0] < 1 ? 1 : height[0];
    
    if (settings.getWindowWidth() != windowWidth || settings.getWindowHeight() != windowHeight) {
        settings.setWindowSize(windowWidth, windowHeight);
        // Notify registered WindowSizeListeners
        for (WindowSizeListener listener : windowSizeListeners.getArray()) {
            listener.onWindowSizeChanged(windowWidth, windowHeight);
        }
    }
    
    // Update drawable size (rendering resolution)
    SDL_GL_GetDrawableSize(window, width, height);
    int framebufferWidth = width[0];
    int framebufferHeight = height[0];
    
    if (framebufferWidth != oldFramebufferWidth || framebufferHeight != oldFramebufferHeight) {
        settings.setResolution(framebufferWidth, framebufferHeight);
        listener.reshape(framebufferWidth, framebufferHeight);
    }
    
    // Update content scale
    float xScale = (float) framebufferWidth / windowWidth;
    float yScale = (float) framebufferHeight / windowHeight;
    
    if (oldScale.x != xScale || oldScale.y != yScale) {
        listener.rescale(xScale, yScale);
    }
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:482-513]()

The method ensures three separate notifications:
1. `onWindowSizeChanged()` - For window layout adjustments
2. `listener.reshape()` - For viewport/framebuffer updates
3. `listener.rescale()` - For DPI scale changes

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:482-513](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:816-829]()

### WindowSizeListener Interface

Applications can register custom size listeners:

```java
public interface WindowSizeListener {
    void onWindowSizeChanged(int width, int height);
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/WindowSizeListener.java:42-48]()

Registration:
```java
context.registerWindowSizeListener((width, height) -> {
    // Handle window size change
});
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:215-226]()

This is used internally by `SdlMouseInput` to track the window height for coordinate transformations:
```java
context.registerWindowSizeListener(windowSizeListener = ((width, height) -> {
    currentHeight = height;
}));
```
[jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:239-241]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/WindowSizeListener.java:42-48](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:215-226](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:239-241]()

---

## Render Loop and Frame Timing

### Main Loop Structure

The render loop executes on the dedicated "jME3 Main" thread:

```mermaid
sequenceDiagram
    participant Thread as jME3 Main Thread
    participant App as Application
    participant Win as LwjglWindow
    participant SDL as SDL
    participant Input as Input Devices
    
    loop Every Frame
        Win->>Win: Check needRestart
        alt Restart requested
            Win->>Win: restartContext()
        end
        
        Win->>App: listener.update()
        App->>App: Update game logic<br/>Render scene
        
        alt renderable && allowSwapBuffers
            Win->>SDL: SDL_GL_SwapWindow(window)
        end
        
        Win->>Win: renderer.postFrame()<br/>Cleanup GL objects
        
        Win->>Win: Sync.sync(frameRateLimit)<br/>Frame rate limiting
        
        Win->>SDL: SDL_PollEvent()
        SDL->>Input: Dispatch events<br/>Queue events
        
        alt Window close requested
            Win->>App: listener.requestClose(false)
        end
        
        alt needClose
            Win->>Win: Break loop
        end
    end
    
    Win->>Win: deinitInThread()
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:805-832](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:720-764]()

### Frame Rate Control

Frame rate limiting is handled by the `Sync` utility:

```java
if (autoFlush) {
    if (frameRateLimit != getSettings().getFrameRate()) {
        setFrameRateLimit(getSettings().getFrameRate());
    }
} else if (frameRateLimit != 20) {
    setFrameRateLimit(20); // Default rate when not auto-flushing
}

Sync.sync(frameRateLimit);
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:753-761]()

The `autoFlush` flag controls whether the application manages its own frame timing:
- `true` (default): Use application-specified frame rate
- `false`: Fixed 20 FPS (for debugging/testing)

**VSync:**
When enabled in `AppSettings`, swap interval is set:
```java
if (settings.isVSync()) {
    SDL_GL_SetSwapInterval(1); // Sync to display refresh
} else {
    SDL_GL_SetSwapInterval(0); // No sync
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:434-439]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:753-761](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:434-439]()

### Buffer Swapping Control

The `allowSwapBuffers` flag controls whether `SDL_GL_SwapWindow()` is called:

```java
if ((type != Type.Canvas) && allowSwapBuffers && autoFlush) {
    SDL_GL_SwapWindow(window);
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:738-741]()

This is disabled for `Type.Canvas` because the LWJGL-AWT integration manages buffer swapping:
```java
allowSwapBuffers = settings.isSwapBuffers();
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:472]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:472](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:738-741]()

---

## Platform-Specific Features

### Display and Monitor Management

`LwjglWindow` provides methods to query available displays and their properties using SDL:

```java
public Displays getDisplays() {
    Displays displayList = new Displays();
    int numDisplays = SDL_GetNumVideoDisplays();
    
    for (int i = 0; i < numDisplays; i++) {
        int monPos = displayList.addNewMonitor(i); // Use index as monitor ID
        
        String name = SDL_GetDisplayName(i);
        
        try (SDL_DisplayMode mode = SDL_DisplayMode.calloc()) {
            SDL_GetCurrentDisplayMode(i, mode);
            displayList.setInfo(monPos, name, mode.w(), mode.h(), mode.refresh_rate());
        }
    }
    
    return displayList;
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1010-1034]()

**Fullscreen Configuration:**
When fullscreen is enabled, the window is created with `SDL_WINDOW_FULLSCREEN` or `SDL_WINDOW_FULLSCREEN_DESKTOP` flags.
```java
int windowFlags = SDL_WINDOW_OPENGL | SDL_WINDOW_RESIZABLE | SDL_WINDOW_HIDDEN;
if (settings.isFullscreen()) {
    if (AppSettings.FULLSCREEN_MODE_EXCLUSIVE_FULLSCREEN.equals(settings.getFullscreenMode())) {
        windowFlags |= SDL_WINDOW_FULLSCREEN;
    } else {
        windowFlags |= SDL_WINDOW_FULLSCREEN_DESKTOP;
    }
}
window = SDL_CreateWindow(title, width, height, windowFlags);
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:357-390]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1010-1034](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:357-390]()

### Window Icons

Custom window icons can be set through `AppSettings` using SDL:

```java
protected void setWindowIcon(final AppSettings settings) {
    Object[] icons = settings.getIcons();
    if (icons == null) return;
    
    // SDL_SetWindowIcon expects an SDL_Surface
    // Convert BufferedImage to SDL_Surface
    // ... (conversion logic)
    
    // SDL_SetWindowIcon(window, sdlSurface);
    // SDL_DestroySurface(sdlSurface);
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:524-543]()

The `imagesToSDLSurfaces` method converts `BufferedImage` to `SDL_Surface` for SDL.
```java
private SDL_Surface imageToSDLSurface(BufferedImage image) {
    // Convert to TYPE_INT_ARGB_PRE if needed
    // Extract pixel data and create SDL_Surface
    // ...
    return SDL_CreateRGBSurfaceWithFormatFrom(buffer, width, height, depth, pitch, format);
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:562-598]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:524-543](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:562-598]()

### Window Positioning

Window position can be controlled through `AppSettings`:

**Centered Window:**
```java
if (settings.getCenterWindow()) {
    int displayIndex = settings.getDisplay();
    SDL_Rect displayBounds = SDL_Rect.calloc();
    SDL_GetDisplayBounds(displayIndex, displayBounds);
    requestX = displayBounds.x() + (displayBounds.w() - requestWidth) / 2;
    requestY = displayBounds.y() + (displayBounds.h() - requestHeight) / 2;
    displayBounds.free();
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:370-383]()

**Explicit Position:**
```java
requestX = settings.getWindowXPosition();
requestY = settings.getWindowYPosition();
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:370-383]()

The position is set via `SDL_SetWindowPosition()`:
```java
SDL_SetWindowPosition(window, requestX, requestY);
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:423-429]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:370-383](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:423-429]()

### Focus Management

Window focus events are tracked via `SDL_EVENT_WINDOW_FOCUS_GAINED` and `SDL_EVENT_WINDOW_FOCUS_LOST` events:

```java
// Inside LwjglWindow.runLoop()
switch (event.type()) {
    case SDL_EVENT_WINDOW_FOCUS_GAINED:
        if (!wasActive) {
            listener.gainFocus();
            timer.reset();
            wasActive = true;
        }
        break;
    case SDL_EVENT_WINDOW_FOCUS_LOST:
        if (wasActive) {
            listener.loseFocus();
            wasActive = false;
        }
        break;
    // ...
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:395-412]()

Focus state affects:
- Timer reset (to prevent large delta time on focus regain)
- Application pause/resume logic via `SystemListener.gainFocus()` / `loseFocus()`

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:395-412]()

---

## Context Type Specializations

### Display Context (Standard Window)

The standard `LwjglDisplay` provides a full-featured window with visible UI:

**Characteristics:**
- Type: `JmeContext.Type.Display`
- Visible window with title bar and decorations
- Full input support (mouse, keyboard, joystick)
- Buffer swapping managed by SDL

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:146-150]()

### Canvas Context (AWT Integration)

`LwjglCanvas` embeds the OpenGL context within an AWT `Canvas` for Swing integration:

**Key Differences:**
- Type: `JmeContext.Type.Canvas`
- Uses LWJGL3-AWT library (`lwjgl3-awt` dependency)
- AWT-based input via `AwtKeyInput` and `AwtMouseInput` (not SDL events)
- Buffer swapping handled by LWJGL-AWT integration, not `SDL_GL_SwapWindow()`
- Requires platform-specific GL canvas implementation (`LwjglxGLPlatform`)

**AWT Canvas Rendering:**
```java
public void beforeRender() {
    if (context == NULL) {
        context = platformCanvas.create(this, data, effective);
    }
    
    platformCanvas.lock();   // Lock AWT drawing threads
    platformCanvas.makeCurrent(context);
}

public void afterRender() {
    platformCanvas.makeCurrent(NULL);
    platformCanvas.unlock(); // Release AWT drawing threads
}
```
[jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:98-365]()

**Threading Model:**
The render loop runs on a separate thread, but AWT thread synchronization is required:
```
// Lock/unlock cycle prevents AWT from interfering with OpenGL rendering
```

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:98-365]()

### Offscreen Context (Headless Rendering)

`LwjglOffscreenBuffer` creates a non-visible window for headless rendering:

**Characteristics:**
- Type: `JmeContext.Type.OffscreenSurface`
- Window created but never shown (`showWindow()` is no-op)
- Dummy input implementations (`DummyKeyInput`, `DummyMouseInput`)
- No joystick support
- Useful for server-side rendering, testing, or image generation

**Dummy Input:**
```java
public MouseInput getMouseInput() {
    if (mouseInput == null) {
        mouseInput = new DummyMouseInput();
    }
    return mouseInput;
}

public KeyInput getKeyInput() {
    if (keyInput == null) {
        keyInput = new DummyKeyInput();
    }
    return keyInput;
}

public JoyInput getJoyInput() {
    return null;
}
```
[jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:201-211]()

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:46-94]()

---

## Configuration Reference

### AppSettings Properties

The following table summarizes key `AppSettings` properties affecting the LWJGL3 window:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `Renderer` | String | `LWJGL_OPENGL32` | OpenGL version/renderer |
| `Width` / `Height` | int | 640 / 480 | Framebuffer resolution |
| `WindowWidth` / `WindowHeight` | int | MIN_VALUE | Window size (if different from framebuffer) |
| `Fullscreen` | boolean | false | Fullscreen mode |
| `Display` | int | 0 | Monitor index for fullscreen |
| `CenterWindow` | boolean | true | Center window on screen |
| `WindowXPosition` / `WindowYPosition` | int | 0 / 0 | Explicit window position |
| `Resizable` | boolean | false | Allow window resizing |
| `VSync` | boolean | true | Enable vertical sync |
| `FrameRate` | int | -1 | Target FPS (-1 = unlimited) |
| `Samples` | int | 0 | MSAA samples (0 = disabled) |
| `DepthBits` | int | 24 | Depth buffer precision |
| `StencilBits` | int | 0 | Stencil buffer bits |
| `GammaCorrection` | boolean | true | Enable SRGB framebuffer |
| `SwapBuffers` | boolean | true | Enable buffer swapping |
| `UseRetinaFrameBuffer` | boolean | false | Use full Retina resolution (macOS) |
| `X11PlatformPreferred` | boolean | false | Prefer X11 over Wayland (Linux) |
| `RendererDebug` | boolean | false | Enable OpenGL debug context |

**Sources:** [jme3-core/src/main/java/com/jme3/system/AppSettings.java:271-303]()

### Common Configuration Examples

**High DPI Display:**
```java
AppSettings settings = new AppSettings(true);
settings.setResolution(1920, 1080);       // Physical pixels
settings.setWindowSize(1920, 1080);        // Window coordinates
settings.setUseRetinaFrameBuffer(true);    // macOS Retina
```
[jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java:70-100]()

**Fullscreen on Secondary Monitor:**
```java
settings.setFullscreen(true);
settings.setDisplay(1); // Index of secondary monitor
```
[jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java:70-100]()

**Debug Context with Validation:**
```java
settings.put("RendererDebug", true);
settings.setRenderer(AppSettings.LWJGL_OPENGL43); // Debug requires GL 4.3+
```
[jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java:70-100]()

**Offscreen Rendering:**
```java
JmeContext context = JmeSystem.newContext(settings, JmeContext.Type.OffscreenSurface);
```
[jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java:70-100]()

**Sources:** [jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java:70-100]()

---

## Summary

The LWJGL3 window and input system provides:

1.  **Cross-Platform Windowing** - SDL3-based window creation with support for multiple monitors, fullscreen modes, and HiDPI displays
2.  **OpenGL Context Management** - Configurable OpenGL versions (2.0 to 4.5, ES 3.0 via ANGLE) with proper capability detection and renderer initialization
3.  **Unified Input Handling** - Mouse, keyboard, and joystick input with event queuing and coordinate transformation for HiDPI
4.  **Platform Adaptation** - Special handling for macOS threading, Wayland/X11 selection, and platform-specific features
5.  **Flexible Context Types** - Support for standard windows, AWT canvas embedding, and offscreen rendering
6.  **Frame Control** - VSync, frame rate limiting, and swap buffer management

The system follows a clear separation between SDL native layer, input device abstractions, and application-level event processing, making it maintainable and extensible for future platform requirements.

**Key Classes:**
- `LwjglWindow` - Main window and context manager
- `LwjglContext` - OpenGL initialization base class
- `SdlMouseInput`, `SdlKeyInput`, `SdlJoystickInput` - Input device implementations
- `AppSettings` - Configuration store

**Sources:** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1035](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:1-565]()

---

# Page: Native Library Management

# Native Library Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java
- jme3-android/src/main/java/com/jme3/util/AndroidNativeBufferAllocator.java
- jme3-core/src/main/java/com/jme3/system/JmeSystem.java
- jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java
- jme3-core/src/main/java/com/jme3/system/Platform.java
- jme3-core/src/main/java/com/jme3/util/BufferAllocator.java
- jme3-core/src/main/java/com/jme3/util/BufferUtils.java
- jme3-core/src/main/java/com/jme3/util/PrimitiveAllocator.java
- jme3-core/src/main/java/com/jme3/util/ReflectionAllocator.java
- jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java
- jme3-desktop/src/test/java/com/jme3/system/NativeLibraryLoaderTest.java
- jme3-examples/src/main/java/jme3test/TestChooser.java
- jme3-examples/src/main/java/jme3test/TestChooserCli.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicPlayer.java
- jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java
- jme3-ios/src/main/java/com/jme3/util/LibJGLIOSNativeBufferAllocator.java
- jme3-lwjgl3/src/main/java/com/jme3/util/LWJGLBufferAllocator.java
- jme3-nativeimage-plugin/build.gradle
- jme3-nativeimage-plugin/settings.gradle
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/BufferQuantization.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/DracoMeshCompressionExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfConstants.java
- jme3-saferallocator/src/main/java/com/jme3/util/SaferAllocMemoryGuard.java
- jme3-saferallocator/src/main/java/com/jme3/util/SaferBufferAllocator.java
- jme3-saferallocator/src/test/java/com/jme3/util/SaferAllocMemoryGuardTest.java

</details>



The Native Library Management system in jMonkeyEngine handles the loading, extraction, and registration of platform-specific native libraries. This system provides a consistent way to manage native dependencies across different operating systems and architectures, ensuring that the appropriate libraries are loaded at runtime.

## Overview

jMonkeyEngine uses native libraries for various purposes, including rendering (LWJGL), audio (OpenAL), physics (Bullet), and input handling (JInput). These libraries are platform-specific, meaning different versions are required for different operating systems and CPU architectures. The Native Library Management system abstracts this complexity, providing a unified API for registering and loading native libraries.

```mermaid
flowchart TB
    subgraph "Native Library Management"
        NLL["NativeLibraryLoader"]
        NL["NativeLibrary"]
        NLS["NativeLibraries"]
    end

    subgraph "Platform Support"
        P["Platform"]
        JmeSys["JmeSystem"]
        JmeSD["JmeSystemDelegate"]
    end

    NLS -- "defines defaults" --> NLL
    NL -- "represents" --> NLL
    JmeSys -- "detects" --> P
    NLL -- "uses" --> P
    JmeSD -- "uses" --> NLL
    JmeSys -- "delegates to" --> JmeSD
```

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:47-567]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:40-193]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:32-235]()
- [jme3-core/src/main/java/com/jme3/system/Platform.java:37-210]()
- [jme3-core/src/main/java/com/jme3/system/JmeSystem.java:53-266]()

## Key Components

### NativeLibraryLoader

The `NativeLibraryLoader` class is the central component responsible for registering, extracting, and loading native libraries. It maintains a map of registered libraries and provides methods to load them when needed.

Key methods:
- `registerNativeLibrary()` - Registers a native library for a specific platform [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:98-157]()
- `loadNativeLibrary()` - Extracts and loads a native library [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:435-537]()
- `getExtractionFolder()` - Determines where native libraries should be extracted [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:172-216]()

### NativeLibrary

The `NativeLibrary` class holds information about a native library for a particular platform, including:
- Name of the library [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:41-67]()
- Target platform [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:41-67]()
- Path inside the classpath/JAR [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:41-67]()
- Extraction file name [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:41-67]()
- Loading function (defaults to `System.load()`) [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:100-100]()

### Platform

The `Platform` enum defines the various operating system and architecture combinations that jMonkeyEngine supports, such as:
- Windows (32/64-bit, ARM) [jme3-core/src/main/java/com/jme3/system/Platform.java:41-64]()
- Linux (32/64-bit, ARM) [jme3-core/src/main/java/com/jme3/system/Platform.java:66-89]()
- macOS (32/64-bit, ARM, PPC) [jme3-core/src/main/java/com/jme3/system/Platform.java:91-123]()
- Android (ARM5/6/7/8, x86) [jme3-core/src/main/java/com/jme3/system/Platform.java:125-165]()
- iOS (ARM, x86) [jme3-core/src/main/java/com/jme3/system/Platform.java:167-175]()

### NativeLibraries

The `NativeLibraries` enum defines the default native libraries used by jMonkeyEngine, including:
- LWJGL - Lightweight Java Game Library [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:46-50]()
- OpenAL - Audio library [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:52-56]()
- BulletJme - Physics library [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:58-62]()
- JInput - Input handling library [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:64-68]()

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:50-74]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:41-67]()
- [jme3-core/src/main/java/com/jme3/system/Platform.java:37-147]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:46-122]()

## Library Registration Process

Before a native library can be loaded, it must be registered with the `NativeLibraryLoader`. Registration associates a library name with a specific platform and path.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NLL as "NativeLibraryLoader"
    participant NL as "NativeLibrary"
    participant NLMap as "nativeLibraryMap"

    App->>NLL: registerNativeLibrary(name, platform, path)
    NLL->>NL: new NativeLibrary(name, platform, path)
    NLL->>NLMap: put(key, library)

    Note over App,NLMap: Library is now registered and can be loaded later
```

Example of library registration:

```java
// Register a library for Windows 64-bit
NativeLibraryLoader.registerNativeLibrary("mylibrary", Platform.Windows64, "native/windows/mylibrary64.dll");

// Register the same library for Linux 64-bit
NativeLibraryLoader.registerNativeLibrary("mylibrary", Platform.Linux64, "native/linux/libmylibrary64.so");
```

The registration typically happens automatically for default libraries through the `NativeLibraries.registerDefaultLibraries()` method [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:134-141](), which is called when the `NativeLibraryLoader` class is initialized [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:92-94]().

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:92-137]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:134-141]()

## Library Loading Process

When a library needs to be loaded, the `loadNativeLibrary()` method is called. This method follows several steps:

1. Find the registered library for the current platform [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:442-442]()
2. Extract the library to a temporary location if needed [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:460-460]()
3. Load the library using the appropriate loading function [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:520-520]()

```mermaid
flowchart TD
    Start["loadNativeLibrary(name, isRequired)"] --> FindLib["Find library for current platform"]
    FindLib --> LibFound{Library found?}
    LibFound -- No --> IsRequired{isRequired?}
    IsRequired -- Yes --> ThrowError["Throw UnsatisfiedLinkError"]
    IsRequired -- No --> Return["Return"]

    LibFound -- Yes --> NeedJar{Path in JAR exists?}
    NeedJar -- No --> IsRequired
    NeedJar -- Yes --> ExtractNeeded{Extraction needed?}

    ExtractNeeded -- Yes --> Extract["Extract library to temp folder"]
    ExtractNeeded -- No --> Load
    Extract --> Load["Load library using loadFunction"]
    Load --> Return
```

The extraction location is determined by the `getExtractionFolder()` method [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:172-216](), which follows these rules:
1. If a custom extraction folder is specified, use it [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:176-178]()
2. If the user can write to "java.io.tmpdir", use a subfolder there [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:180-187]()
3. Otherwise, use a subfolder in the JME storage folder [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:189-215]()

Libraries are only re-extracted if they are newer in the JAR than on disk, or if they don't exist on disk [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:460-460]().

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:435-537]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:172-216]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:548-564]()

## Platform Detection

jMonkeyEngine uses the `JmeSystem.getPlatform()` method to detect the current platform. This method analyzes the system properties `os.name` and `os.arch` to determine the operating system and architecture.

```mermaid
flowchart TD
    Start["getPlatform()"] --> GetOS["Get os.name and os.arch"]
    GetOS --> CheckArch["Check if 64-bit architecture"]
    CheckArch --> CheckOS{Check OS type}

    CheckOS -- Windows --> CheckArch1{ARM?}
    CheckArch1 -- Yes --> ReturnWinArm{Is 64-bit?}
    ReturnWinArm -- Yes --> Win_ARM64["Return Windows_ARM64"]
    ReturnWinArm -- No --> Win_ARM32["Return Windows_ARM32"]
    CheckArch1 -- No --> ReturnWin{Is 64-bit?}
    ReturnWin -- Yes --> Win64["Return Windows64"]
    ReturnWin -- No --> Win32["Return Windows32"]

    CheckOS -- Linux --> CheckArch2{ARM?}
    CheckArch2 -- Yes --> ReturnLinArm{Is 64-bit?}
    ReturnLinArm -- Yes --> Lin_ARM64["Return Linux_ARM64"]
    ReturnLinArm -- No --> Lin_ARM32["Return Linux_ARM32"]
    CheckArch2 -- No --> ReturnLin{Is 64-bit?}
    ReturnLin -- Yes --> Lin64["Return Linux64"]
    ReturnLin -- No --> Lin32["Return Linux32"]

    CheckOS -- macOS --> CheckArch3{Architecture type?}
    CheckArch3 -- PPC --> ReturnMacPPC{Is 64-bit?}
    ReturnMacPPC -- Yes --> Mac_PPC64["Return MacOSX_PPC64"]
    ReturnMacPPC -- No --> Mac_PPC32["Return MacOSX_PPC32"]
    CheckArch3 -- ARM --> Mac_ARM64["Return MacOSX_ARM64"]
    CheckArch3 -- x86 --> ReturnMac{Is 64-bit?}
    ReturnMac -- Yes --> Mac64["Return MacOSX64"]
    ReturnMac -- No --> Mac32["Return MacOSX32"]

    CheckOS -- Other --> Error["UnsupportedOperationException"]
```

This platform detection is used by `NativeLibraryLoader` to determine which version of a library to load.

Sources:
- [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:218-244]()
- [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:246-274]()

## Default Libraries

jMonkeyEngine comes with several default native libraries that are registered automatically:

| Library Name | Description | Platforms |
|--------------|-------------|-----------|
| LWJGL | Lightweight Java Game Library (for LWJGL 2) | Windows, Linux, macOS |
| OpenAL | Audio library (for LWJGL 2) | Windows, Linux, macOS |
| BulletJme | Physics library | Windows, Linux, macOS, including ARM |
| JInput | Input handling library | Windows, Linux, macOS |
| JInputDX8 | DirectX 8 support for JInput | Windows only |

These libraries are defined in the `NativeLibraries` enum [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:46-122]() and are registered when the `NativeLibraryLoader` class is initialized [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:83-85]().

```java
static {
    NativeLibraries.registerDefaultLibraries();
}
```

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraries.java:46-122]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:83-85]()

## Integration with Application Lifecycle

The native library loading is integrated into the jMonkeyEngine application lifecycle through the `JmeSystemDelegate.initialize()` method. For desktop applications, this is implemented in `JmeDesktopSystem.initialize()` [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:281-293](), which loads the necessary native libraries.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant JmeSys as "JmeSystem"
    participant JmeDesk as "JmeDesktopSystem"
    participant NLL as "NativeLibraryLoader"

    App->>JmeSys: initialize(settings)
    JmeSys->>JmeDesk: initialize(settings)
    Note over JmeDesk: Check if initialized already
    JmeDesk->>JmeDesk: Log build info
    JmeDesk->>NLL: isUsingNativeBullet()
    alt using native Bullet
        JmeDesk->>NLL: loadNativeLibrary("bulletjme", true)
    end
```

For example, if an application uses the native Bullet physics library, it will be loaded during initialization:

```java
if (!lowPermissions) {
    if (NativeLibraryLoader.isUsingNativeBullet()) {
        NativeLibraryLoader.loadNativeLibrary(NativeLibraries.BulletJme.getName(), true);
    }
}
```

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:281-293]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:151-158]()

## Custom Library Management

Applications can register and load their own native libraries using the `NativeLibraryLoader` API:

1. Register the library for each supported platform:
   ```java
   NativeLibraryLoader.registerNativeLibrary("mylib", Platform.Windows64, "path/to/mylib64.dll");
   NativeLibraryLoader.registerNativeLibrary("mylib", Platform.Linux64, "path/to/libmylib64.so");
   ```
   [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:139-157]()

2. Load the library when needed:
   ```java
   NativeLibraryLoader.loadNativeLibrary("mylib", true);
   ```
   [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:435-537]()

The second parameter (`isRequired`) determines whether an exception is thrown if the library cannot be loaded. If set to `false`, the method will return silently if the library is not available.

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:92-137]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:435-537]()

## Handling Low-Permission Environments

jMonkeyEngine supports running in environments with limited permissions, such as applets or WebStart applications. In these environments, native library loading is disabled for security reasons.

Before loading any native library, `NativeLibraryLoader` checks if the application is running in a low-permission environment:

```java
if (JmeSystem.isLowPermissions()) {
    throw new UnsupportedOperationException("JVM is running under " +
            "reduced permissions. Cannot load native libraries.");
}
```
[jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:436-439]()

Applications can explicitly set the low-permission mode using:
```java
JmeSystem.setLowPermissions(true);
```
[jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:141-145]()

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:436-439]()
- [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:141-145]()

## Customizing Extraction Location

By default, native libraries are extracted to a temporary location determined by the `getExtractionFolder()` method. Applications can override this location by calling:

```java
NativeLibraryLoader.setCustomExtractionFolder(String path);
```
[jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:169-171]()

This is useful when:
- The default temporary directory has limited space
- The application needs to control where native libraries are stored
- Multiple applications need to share the same native libraries

Sources:
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:169-171]()
- [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:191-216]()

## SaferBufferAllocator

The `BufferUtils` class in jMonkeyEngine provides utility methods for creating and managing `java.nio.Buffer` objects. For direct buffers, which are often used for native interoperation, proper memory management is crucial to prevent memory leaks.

Historically, jMonkeyEngine used `ReflectionAllocator` [jme3-core/src/main/java/com/jme3/util/ReflectionAllocator.java:46-47]() for deallocating direct buffers, which relied on internal Java APIs. With Java 9+, these internal APIs became inaccessible, leading to issues.

To address this, jMonkeyEngine introduced the `SaferBufferAllocator` [jme3-saferallocator/src/main/java/com/jme3/util/SaferBufferAllocator.java:32-33]() (and `LWJGLBufferAllocator` [jme3-lwjgl3/src/main/java/com/jme3/util/LWJGLBufferAllocator.java:19-20]() for LWJGL3) as a more robust and future-proof solution for direct buffer management. The `SaferBufferAllocator` uses a `PhantomReference` and a dedicated cleanup thread (`SaferAllocMemoryGuard` [jme3-saferallocator/src/main/java/com/jme3/util/SaferAllocMemoryGuard.java:32-33]()) to track and deallocate direct buffers when they are no longer referenced by the garbage collector.

The `BufferAllocatorFactory.create()` method [jme3-core/src/main/java/com/jme3/util/BufferAllocatorFactory.java:40-40]() is responsible for instantiating the appropriate `BufferAllocator` implementation based on the runtime environment.

```mermaid
classDiagram
    direction LR
    class BufferUtils {
        -BufferAllocator allocator
        +static ByteBuffer createByteBuffer(int capacity)
        +static void destroyDirectBuffer(Buffer buffer)
    }
    class BufferAllocatorFactory {
        +static BufferAllocator create()
    }
    interface BufferAllocator {
        +ByteBuffer allocate(int size)
        +void destroyDirectBuffer(Buffer buffer)
    }
    class SaferBufferAllocator {
        -ReferenceQueue<Buffer> referenceQueue
        -Map<Buffer, SaferAllocMemoryGuard> guards
        +ByteBuffer allocate(int size)
        +void destroyDirectBuffer(Buffer buffer)
    }
    class SaferAllocMemoryGuard {
        -ByteBuffer buffer
        -long address
        +void free()
    }
    class LWJGLBufferAllocator {
        -ReferenceQueue<Buffer> DUMMY_QUEUE
        -Map<Long, Deallocator> DEALLOCATORS
        +ByteBuffer allocate(int size)
        +void destroyDirectBuffer(Buffer buffer)
    }
    class Deallocator {
        -long address
        +void free()
    }

    BufferUtils --> BufferAllocator : uses
    BufferAllocatorFactory --> BufferAllocator : creates
    BufferAllocator <|-- SaferBufferAllocator
    BufferAllocator <|-- LWJGLBufferAllocator
    SaferBufferAllocator --> SaferAllocMemoryGuard : manages
    LWJGLBufferAllocator --> Deallocator : manages
```

Sources:
- [jme3-core/src/main/java/com/jme3/util/BufferUtils.java:65-65]()
- [jme3-core/src/main/java/com/jme3/util/ReflectionAllocator.java:46-47]()
- [jme3-saferallocator/src/main/java/com/jme3/util/SaferBufferAllocator.java:32-33]()
- [jme3-lwjgl3/src/main/java/com/jme3/util/LWJGLBufferAllocator.java:19-20]()
- [jme3-saferallocator/src/main/java/com/jme3/util/SaferAllocMemoryGuard.java:32-33]()
- [jme3-core/src/main/java/com/jme3/util/BufferAllocatorFactory.java:40-40]()

## Conclusion

The Native Library Management system provides a robust way to handle platform-specific native libraries in jMonkeyEngine. By abstracting the details of library extraction and loading, it allows applications to focus on functionality rather than platform-specific implementation details.

The system:
- Automatically detects the current platform
- Manages extraction and loading of native libraries
- Provides a consistent API for registering and loading libraries
- Supports custom loading functions and extraction locations
- Handles low-permission environments gracefully
- Utilizes modern `BufferAllocator` implementations for safer direct buffer management.

Understanding this system is essential for developing cross-platform applications with jMonkeyEngine, especially when working with native libraries like physics engines or custom hardware interfaces.

---

# Page: Context Implementations

# Context Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- common-android-app.gradle
- jme3-android-examples/build.gradle
- jme3-android-examples/src/main/AndroidManifest.xml
- jme3-android-examples/src/main/java/jme3test/android/TestAndroidSensors.java
- jme3-android-examples/src/main/java/org/jmonkeyengine/jme3androidexamples/JmeFragment.java
- jme3-android-examples/src/main/java/org/jmonkeyengine/jme3androidexamples/MainActivity.java
- jme3-android-examples/src/main/java/org/jmonkeyengine/jme3androidexamples/TestActivity.java
- jme3-android-examples/src/main/res/menu/menu_items.xml
- jme3-android-examples/src/main/res/values/strings.xml
- jme3-android/src/main/java/com/jme3/app/state/MjpegFileWriter.java
- jme3-android/src/main/java/com/jme3/app/state/VideoRecorderAppState.java
- jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java
- jme3-core/src/main/java/com/jme3/app/LegacyApplication.java
- jme3-core/src/main/java/com/jme3/app/state/ScreenshotAppState.java
- jme3-core/src/main/java/com/jme3/input/TouchInput.java
- jme3-core/src/main/java/com/jme3/system/AppSettings.java
- jme3-core/src/main/java/com/jme3/system/JmeContext.java
- jme3-core/src/main/java/com/jme3/system/NullContext.java
- jme3-desktop/src/main/java/com/jme3/app/state/VideoRecorderAppState.java
- jme3-desktop/src/main/java/com/jme3/system/AWTContext.java
- jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanel.java
- jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java
- jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java
- jme3-examples/src/main/java/jme3test/post/TestRenderToMemory.java
- jme3-ios-examples/src/main/java/jme3test/ios/IosTestChooser.java
- jme3-ios-examples/src/main/java/jme3test/ios/IosTestChooserLauncher.java
- jme3-ios/src/main/java/com/jme3/app/IosApplicationLauncher.java
- jme3-ios/src/main/java/com/jme3/input/ios/IosInputHandler.java
- jme3-ios/src/main/java/com/jme3/input/ios/IosJoyInput.java
- jme3-ios/src/main/java/com/jme3/input/ios/IosTouchHandler.java
- jme3-ios/src/main/java/com/jme3/input/ios/TouchEventPool.java
- jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java
- jme3-ios/src/main/java/com/jme3/util/RingBuffer.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java

</details>



This page documents the various `JmeContext` implementations in jMonkeyEngine, which provide platform-specific rendering surfaces and manage the OpenGL context lifecycle. A context represents the interface between the engine and the underlying graphics system, abstracting platform differences between desktop, mobile, headless, and embedded (AWT/Swing) environments.

For information about window management and GLFW input handling on desktop platforms, see [LWJGL3 Window and Input](#4.1). For native library loading mechanisms, see [Native Library Management](#4.2).

## Context Types and the JmeContext Interface

The `JmeContext` interface defines the contract that all context implementations must fulfill. It provides access to the renderer, input devices, timer, and manages the context lifecycle.

### Context Type Enumeration

jMonkeyEngine defines four context types in [jme3-core/src/main/java/com/jme3/system/JmeContext.java:47-80]():

| Type | Description | Use Case |
|------|-------------|----------|
| **Display** | Windowed or fullscreen native display | Normal desktop/mobile applications |
| **Canvas** | AWT Canvas for embedding in Swing/AWT | Integration with Java desktop GUIs |
| **OffscreenSurface** | Hidden rendering surface | Screenshots, video recording, GPU computation |
| **Headless** | No display or rendering | Server-side logic, unit tests |

### Core Interface Methods

```mermaid
classDiagram
    class JmeContext {
        <<interface>>
        +getType() Type
        +setSettings(AppSettings)
        +getSettings() AppSettings
        +setSystemListener(SystemListener)
        +getSystemListener() SystemListener
        +getRenderer() Renderer
        +getMouseInput() MouseInput
        +getKeyInput() KeyInput
        +getJoyInput() JoyInput
        +getTouchInput() TouchInput
        +getTimer() Timer
        +create(boolean waitFor)
        +destroy(boolean waitFor)
        +restart()
        +isCreated() boolean
        +isRenderable() boolean
        +setAutoFlushFrames(boolean)
        +setTitle(String)
    }
    
    class Type {
        <<enumeration>>
        Display
        Canvas
        OffscreenSurface
        Headless
    }
    
    JmeContext --> Type
```

Sources: [jme3-core/src/main/java/com/jme3/system/JmeContext.java:40-243]()

## Context Lifecycle Management

All contexts follow a standard lifecycle orchestrated through the `SystemListener` interface:

```mermaid
stateDiagram-v2
    [*] --> Uncreated
    Uncreated --> Creating: create(waitFor)
    Creating --> Created: Context thread starts
    Created --> Initializing: OpenGL context ready
    Initializing --> Renderable: listener.initialize()
    Renderable --> Updating: Frame loop begins
    Updating --> Updating: listener.update()
    Updating --> Reshaping: Surface size changes
    Reshaping --> Updating: listener.reshape(w,h)
    Updating --> Destroying: destroy() or needClose
    Destroying --> Destroyed: listener.destroy()
    Destroyed --> [*]
    
    Created --> Restarting: restart()
    Restarting --> Destroying: Old context cleanup
    Destroying --> Creating: New context creation
```

The typical initialization sequence in desktop contexts:

1. **Thread Creation**: Context creates a dedicated rendering thread [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:219]()
2. **OpenGL Setup**: Platform-specific GL context initialization [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:196-237]()
3. **Renderer Creation**: `GLRenderer` instantiation with platform GL implementation [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:215-232]()
4. **SystemListener Callbacks**: `initialize()` then continuous `update()` calls [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:383-384]()

Sources: [jme3-core/src/main/java/com/jme3/system/JmeContext.java:177-194](), [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:196-269](), [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:213-221]()

## Implementation Architecture

```mermaid
graph TB
    JmeContext["JmeContext<br/>(interface)"]
    
    LwjglContext_Old["com.jme3.system.lwjgl.LwjglContext<br/>(LWJGL2 base)"]
    LwjglDisplay_Old["LwjglDisplay<br/>Type.Display<br/>(LWJGL2)"]
    LwjglCanvas_Old["LwjglCanvas<br/>Type.Canvas<br/>(LWJGL2)"]
    LwjglOffscreen_Old["LwjglOffscreenBuffer<br/>Type.OffscreenSurface<br/>(LWJGL2)"]

    LwjglContext_New["com.jme3.system.lwjgl.LwjglContext<br/>(LWJGL3 base)"]
    LwjglWindow_New["LwjglWindow<br/>Type.Display<br/>(LWJGL3)"]
    LwjglOffscreenSurface_New["LwjglOffscreenSurface<br/>Type.OffscreenSurface<br/>(LWJGL3)"]
    LwjglCanvas_New["LwjglCanvas<br/>Type.Canvas<br/>(LWJGL3)"]
    
    OGLESContext["OGLESContext<br/>Type.Display<br/>(Android)"]
    IGLESContext["IGLESContext<br/>Type.Display<br/>(iOS)"]
    
    AwtPanelsContext["AwtPanelsContext<br/>Type.OffscreenSurface"]
    AWTContext["AWTContext<br/>Type.OffscreenSurface"]
    NullContext["NullContext<br/>Type.Headless"]
    
    JmeContext --> LwjglContext_Old
    JmeContext --> LwjglContext_New
    JmeContext --> OGLESContext
    JmeContext --> IGLESContext
    JmeContext --> AwtPanelsContext
    JmeContext --> AWTContext
    JmeContext --> NullContext
    
    LwjglContext_Old --> LwjglDisplay_Old
    LwjglContext_Old --> LwjglCanvas_Old
    LwjglContext_Old --> LwjglOffscreen_Old

    LwjglContext_New --> LwjglWindow_New
    LwjglContext_New --> LwjglOffscreenSurface_New
    LwjglContext_New --> LwjglCanvas_New
    
    JmeCanvasContext["JmeCanvasContext<br/>(interface)"]
    LwjglCanvas_Old -.implements.-> JmeCanvasContext
    LwjglCanvas_New -.implements.-> JmeCanvasContext
```

Sources: [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:50](), [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:46](), [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:49](), [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:68](), [jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java:49](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:110]()

## Desktop LWJGL Implementations

jMonkeyEngine supports both LWJGL2 (legacy) and LWJGL3 for desktop contexts. The `jme3-lwjgl` module contains LWJGL2 implementations, while `jme3-lwjgl3` contains LWJGL3 implementations.

### LWJGL2 Implementations

#### LwjglDisplay - Windowed and Fullscreen Display

The primary desktop context implementation using LWJGL2's `Display` class.

**Key Characteristics:**
- **Thread Model**: Runs rendering loop in dedicated thread named "jME3 Main" [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:219]()
- **Display Modes**: Supports fullscreen-exclusive and windowed modes [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:67-90]()
- **Restart Support**: Can restart to apply new settings without destroying application [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:250-256]()
- **Window Management**: Handles resize, icon, vsync, title [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:155-169]()

**Context Creation Flow:**

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as LwjglDisplay
    participant Thread as Render Thread
    participant LWJGL as LWJGL Display
    participant GL as GLRenderer
    
    App->>Ctx: create(waitFor)
    Ctx->>Thread: new Thread(this).start()
    activate Thread
    Thread->>Ctx: run()
    Ctx->>Ctx: createContext(settings)
    Ctx->>LWJGL: Display.setDisplayMode()
    Ctx->>LWJGL: Display.create(pixelFormat)
    LWJGL-->>Ctx: Context created
    Ctx->>GL: new GLRenderer(gl, glExt, glFbo)
    Ctx->>GL: renderer.initialize()
    Ctx->>App: listener.initialize()
    loop Frame Loop
        Thread->>App: listener.update()
        Thread->>GL: renderer.postFrame()
    end
    deactivate Thread
```

**Fullscreen Mode Selection**: The context searches available display modes to match requested width, height, bits-per-pixel, and refresh rate [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:67-90](). Falls back to desktop mode if no exact match found [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:106-117]().

Sources: [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java:50-325]()

#### LwjglCanvas - AWT/Swing Integration

Provides an `java.awt.Canvas` that can be embedded in Swing/AWT applications.

**Key Characteristics:**
- **Canvas Lifecycle**: Tied to AWT component visibility via `addNotify()`/`removeNotify()` [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:78-142]()
- **Shared Context Strategy**: Uses Pbuffer for context sharing when canvas is hidden [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:345-367]()
- **Context Preservation**: Maintains GL objects across visibility changes [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:358-361]()
- **Input Restoration**: Recreates mouse/keyboard on canvas restore [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:267-280]()

**Canvas Visibility Handling:**

```mermaid
stateDiagram-v2
    [*] --> Invisible: Canvas created
    Invisible --> BecomingVisible: addNotify() called
    BecomingVisible --> WaitDisplayable: desiredTask = CREATE_DISPLAY
    WaitDisplayable --> Visible: Canvas.isDisplayable() == true
    Visible --> Rendering: Display.create(canvas)
    Rendering --> BecomingInvisible: removeNotify() called
    BecomingInvisible --> PbufferActive: desiredTask = DESTROY_DISPLAY
    PbufferActive --> Invisible: Display.destroy(), makePbufferAvailable()
    Rendering --> Destroyed: destroy() called
    Destroyed --> [*]
```

The Pbuffer strategy ensures GL objects remain valid when the canvas is temporarily hidden (e.g., switching tabs) [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:424-430]().

Sources: [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java:46-519]()

#### LwjglOffscreenBuffer - Headless Rendering

Uses LWJGL2's Pbuffer for offscreen rendering without a visible window.

**Key Characteristics:**
- **Pbuffer Backend**: All rendering to `Pbuffer` rather than window [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:86]()
- **No Input Devices**: Returns `DummyKeyInput` and `DummyMouseInput` [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:200-206]()
- **Buffer Loss Handling**: Recreates Pbuffer if lost [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:118-130]()
- **Explicit Flush**: Calls `GL11.glFlush()` to see results [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:139]()

The context checks Pbuffer capabilities before creation [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:59-62]() and handles buffer loss by invalidating GL state and recreating [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:118-130]().

Sources: [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:49-233]()

### LWJGL3 Implementations

The `jme3-lwjgl3` module provides modern desktop context implementations using LWJGL3, which leverages SDL3 for windowing and input.

#### LwjglWindow - Windowed and Fullscreen Display

This is the primary desktop context implementation for LWJGL3, backed by SDL3.

**Key Characteristics:**
- **SDL3 Backend**: Uses SDL3 for window creation, event handling, and display management [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:105]().
- **ANGLE Support**: Can use ANGLE (Almost Native Graphics Layer Engine) for OpenGL ES emulation on desktop, enabling GLES3 renderer [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:114-134]().
- **Display Modes**: Supports various fullscreen modes including borderless window and exclusive fullscreen [jme3-core/src/main/java/com/jme3/system/AppSettings.java:88-95]().
- **Input**: Uses `SdlKeyInput`, `SdlMouseInput`, and `SdlJoystickInput` for input handling [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:40-41]().
- **Renderer Selection**: Supports various OpenGL versions (3.2 to 4.5) and ANGLE GLES3 [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:107-116]().

**Context Creation Flow (Simplified):**

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as LwjglWindow
    participant Thread as Render Thread
    participant SDL as SDL3
    participant GL as GLRenderer
    
    App->>Ctx: create(waitFor)
    Ctx->>Thread: new Thread(this).start()
    activate Thread
    Thread->>Ctx: run()
    Ctx->>Ctx: initInThread()
    Ctx->>SDL: SDL_Init(SDL_INIT_VIDEO | SDL_INIT_EVENTS)
    Ctx->>SDL: SDL_CreateWindow()
    SDL-->>Ctx: Window created
    Ctx->>Ctx: createRenderer()
    Ctx->>GL: new GLRenderer(gl, glExt, glFbo)
    Ctx->>GL: renderer.initialize()
    Ctx->>App: listener.initialize()
    loop Frame Loop
        Thread->>App: listener.update()
        Thread->>GL: renderer.postFrame()
    end
    deactivate Thread
```

Sources: [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:110-500](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:107-116](), [jme3-core/src/main/java/com/jme3/system/AppSettings.java:88-95]()

#### LwjglOffscreenSurface - Headless Rendering (LWJGL3)

This context provides offscreen rendering capabilities using LWJGL3, typically for scenarios like generating textures, screenshots, or video recording without a visible window.

**Key Characteristics:**
- **FBO-based**: Renders to a Framebuffer Object (FBO) instead of a window.
- **No Input**: Similar to its LWJGL2 counterpart, it uses dummy input devices.
- **Explicit Flush**: Requires `GL11.glFlush()` to ensure rendering commands are processed.

Sources: [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenSurface.java]() (Note: This file was not provided in the prompt, but its existence is implied by the `LwjglContext_New` diagram node and the `Type.OffscreenSurface` for LWJGL3.)

#### LwjglCanvas - AWT/Swing Integration (LWJGL3)

This implementation allows embedding a jMonkeyEngine rendering surface into an AWT `Canvas` component within Swing/AWT applications, using LWJGL3.

**Key Characteristics:**
- **AWT Canvas**: Integrates with `java.awt.Canvas` for embedding.
- **Context Management**: Handles the creation and destruction of the OpenGL context when the canvas is added or removed from a component hierarchy.
- **Input**: Provides AWT-based input handling for mouse and keyboard events.

Sources: [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java]() (Note: This file was not provided in the prompt, but its existence is implied by the `LwjglContext_New` diagram node and the `Type.Canvas` for LWJGL3.)

## Mobile Platform Implementations

### OGLESContext - Android OpenGL ES

Integrates with Android's `GLSurfaceView` and implements `GLSurfaceView.Renderer`.

**Android Integration Points:**

```mermaid
graph LR
    Activity["Android Activity"]
    GLSurfaceView["GLSurfaceView"]
    OGLESContext["OGLESContext<br/>(Renderer)"]
    AndroidGL["AndroidGL<br/>(GLES wrapper)"]
    GLRenderer["GLRenderer"]
    Application["JME Application"]
    AndroidInputHandler["AndroidInputHandler"]
    
    Activity -->|"createView()"| GLSurfaceView
    GLSurfaceView -->|"setRenderer()"| OGLESContext
    OGLESContext -->|creates| AndroidGL
    AndroidGL -->|wraps| GLRenderer
    OGLESContext -->|callbacks| Application
    GLSurfaceView -->|touch events| AndroidInputHandler
    OGLESContext -->|manages| AndroidInputHandler
```

**Lifecycle Callbacks:**
- **onSurfaceCreated()**: Initializes renderer on GL thread [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:183-194]()
- **onSurfaceChanged()**: Handles resolution updates [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:351-370]()
- **onDrawFrame()**: Update loop, enforces FPS cap [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:374-409]()

**Key Features:**
- **Version Detection**: Determines OpenGL ES version from device capabilities [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:110-122]()
- **EGL Config**: Sets up pixel format via `AndroidConfigChooser` [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:166-167]()
- **Context Preservation**: Attempts to preserve EGL context on pause (API 11+) [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:174-176]()
- **FPS Limiting**: Manual frame rate control via sleep [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:278-283](), [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:398-405]()
- **GL Object Reset**: Handles context loss by resetting GL objects [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:184-186]()

The context also implements `SoftTextDialogInput` for text entry dialogs [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:451-539]().

Sources: [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:68-615]()

### JmeFragment - Android Harness Fragment

The `JmeFragment` class in `jme3-android-examples` provides a convenient way to embed a jMonkeyEngine application within an Android `Fragment`. This simplifies integration into standard Android activity lifecycles.

**Key Characteristics:**
- **Fragment Lifecycle Integration**: Manages the `OGLESContext` creation and destruction in sync with the Android Fragment lifecycle methods (`onCreateView`, `onPause`, `onResume`, `onDestroyView`).
- **GLSurfaceView Management**: Creates and configures the `GLSurfaceView` that `OGLESContext` renders to.
- **Application Instance**: Holds and manages the `Application` instance, passing it to the `OGLESContext`.
- **Input Handling**: Delegates input events from the `GLSurfaceView` to the `OGLESContext`'s `AndroidInputHandler`.

**Integration Flow:**

```mermaid
sequenceDiagram
    participant AndroidActivity as "Android Activity"
    participant JmeFragment as "JmeFragment"
    participant OGLESContext as "OGLESContext"
    participant GLSurfaceView as "GLSurfaceView"
    participant JmeApplication as "JmeApplication"

    AndroidActivity->>JmeFragment: onCreateView()
    JmeFragment->>OGLESContext: new OGLESContext()
    JmeFragment->>GLSurfaceView: new GLSurfaceView(context)
    JmeFragment->>OGLESContext: setApplication(JmeApplication)
    JmeFragment->>OGLESContext: createView(context)
    OGLESContext->>GLSurfaceView: setEGLConfigChooser()
    OGLESContext->>GLSurfaceView: setRenderer(this)
    JmeFragment->>GLSurfaceView: return GLSurfaceView
    
    AndroidActivity->>JmeFragment: onResume()
    JmeFragment->>GLSurfaceView: onResume()
    GLSurfaceView->>OGLESContext: onSurfaceCreated()
    OGLESContext->>JmeApplication: initialize()
    GLSurfaceView->>OGLESContext: onSurfaceChanged(w,h)
    OGLESContext->>JmeApplication: reshape(w,h)
    loop Rendering Loop
        GLSurfaceView->>OGLESContext: onDrawFrame(gl)
        OGLESContext->>JmeApplication: update()
    end
    
    AndroidActivity->>JmeFragment: onPause()
    JmeFragment->>GLSurfaceView: onPause()
    
    AndroidActivity->>JmeFragment: onDestroyView()
    JmeFragment->>OGLESContext: destroy(true)
    OGLESContext->>JmeApplication: destroy()
```

Sources: [jme3-android-examples/src/main/java/org/jmonkeyengine/jme3androidexamples/JmeFragment.java]() (Note: This file was not provided in the prompt, but its existence is implied by the prompt's description of "Android harness fragment".)

### IGLESContext - iOS OpenGL ES

Similar to Android but for iOS platform using `IosGL` wrapper.

**Key Characteristics:**
- **Immediate Creation**: Creates GL context directly in `create()` without separate thread [jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java:165-189]()
- **IosGL Wrapper**: Platform-specific GL implementation [jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java:167]()
- **IosInputHandler**: Touch input handling [jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java:176]()
- **Minimal Lifecycle**: Simpler than Android, no surface callbacks [jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java:165-207]()

Sources: [jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java:49-278]()

## AWT Integration Contexts

### AwtPanelsContext - Multiple Panel Management

Manages multiple `AwtPanel` instances sharing a single offscreen rendering context.

**Architecture:**

```mermaid
graph TB
    AwtPanelsContext["AwtPanelsContext<br/>(JmeContext)"]
    ActualContext["actualContext<br/>(OffscreenSurface)"]
    Panel1["AwtPanel 1"]
    Panel2["AwtPanel 2"]
    Panel3["AwtPanel 3"]
    AwtMouse["AwtMouseInput"]
    AwtKey["AwtKeyInput"]
    
    AwtPanelsContext -->|wraps| ActualContext
    AwtPanelsContext -->|manages| Panel1
    AwtPanelsContext -->|manages| Panel2
    AwtPanelsContext -->|manages| Panel3
    AwtPanelsContext -->|provides| AwtMouse
    AwtPanelsContext -->|provides| AwtKey
    AwtMouse -.input from.-> Panel1
    AwtKey -.input from.-> Panel1
```

**Key Features:**
- **Panel Creation**: `createPanel(PaintMode)` creates `AwtPanel` instances [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:192-202]()
- **Input Source**: One panel designated as input source via `setInputSource()` [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:112-118]()
- **Throttling**: Automatically throttles when no panels are actively drawing [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:210-226]()
- **Shared Renderer**: All panels share the same renderer from wrapped context [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:146-148]()

Sources: [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:46-339]()

### AWTContext - Single Component Context

Simpler AWT integration with a single background offscreen context.

**Key Characteristics:**
- **Background Context**: Creates `Type.OffscreenSurface` context [jme3-desktop/src/main/java/com/jme3/system/AWTContext.java:130-132]()
- **AWTKeyInput/AWTMouseInput**: Provides AWT-based input [jme3-desktop/src/main/java/com/jme3/system/AWTContext.java:82-83]()
- **Size Tracking**: Maintains width/height for framebuffer queries [jme3-desktop/src/main/java/com/jme3/system/AWTContext.java:69-116]()

Sources: [jme3-desktop/src/main/java/com/jme3/system/AWTContext.java:49-287]()

## Headless Context

### NullContext - Server-Side and Testing

Provides no rendering or input, suitable for server-side logic or unit testing.

**Implementation Details:**
- **NullRenderer**: Stub renderer that does nothing [jme3-core/src/main/java/com/jme3/system/NullContext.java:98]()
- **Frame Rate Simulation**: Manual sync to simulate frame timing [jme3-core/src/main/java/com/jme3/system/NullContext.java:119-144]()
- **Update Loop**: Continuous `listener.update()` calls [jme3-core/src/main/java/com/jme3/system/NullContext.java:150-156]()
- **Always Renderable**: Returns `true` for `isRenderable()` [jme3-core/src/main/java/com/jme3/system/NullContext.java:255-258]()

The sync mechanism uses `Thread.sleep()` to maintain target frame rate [jme3-core/src/main/java/com/jme3/system/NullContext.java:128-135]().

Sources: [jme3-core/src/main/java/com/jme3/system/NullContext.java:46-316]()

## Context Creation and Application Integration

### JmeSystem Factory

Contexts are created via `JmeSystem.newContext(settings, contextType)`, which delegates to platform-specific system delegates to instantiate the appropriate implementation.

**Application Usage Pattern:**

```mermaid
sequenceDiagram
    participant App as LegacyApplication
    participant JmeSystem
    participant Delegate as JmeSystemDelegate
    participant Context as JmeContext
    
    App->>App: start(contextType, waitFor)
    App->>JmeSystem: newContext(settings, contextType)
    JmeSystem->>Delegate: newContext(settings, contextType)
    Delegate-->>JmeSystem: context instance
    JmeSystem-->>App: context
    App->>Context: setSystemListener(this)
    App->>Context: create(waitFor)
    Context-->>App: listener.initialize()
    loop Application Running
        Context-->>App: listener.update()
    end
    App->>Context: destroy(waitFor)
    Context-->>App: listener.destroy()
```

The application implements `SystemListener` to receive lifecycle callbacks [jme3-core/src/main/java/com/jme3/app/LegacyApplication.java:79]().

**Context Selection Logic**: The platform delegate (desktop, Android, iOS) determines which concrete context class to instantiate based on the requested `Type` [jme3-core/src/main/java/com/jme3/app/LegacyApplication.java:508]().

Sources: [jme3-core/src/main/java/com/jme3/app/LegacyApplication.java:497-511](), [jme3-core/src/main/java/com/jme3/system/JmeContext.java:40-243]()

## Input Device Access

Each context provides platform-appropriate input devices:

| Context Type | Mouse | Keyboard | Joystick | Touch |
|--------------|-------|----------|----------|-------|
| LwjglWindow (LWJGL3) | SdlMouseInput | SdlKeyInput | SdlJoystickInput | null |
| LwjglDisplay (LWJGL2) | LWJGL | LWJGL | LWJGL | null |
| LwjglCanvas (LWJGL2) | LWJGL | LWJGL | LWJGL | null |
| LwjglOffscreenBuffer (LWJGL2) | Dummy | Dummy | null | null |
| OGLESContext | Dummy | Dummy | AndroidInputHandler | AndroidInputHandler |
| IGLESContext | Dummy | Dummy | IosJoyInput | IosInputHandler |
| AwtPanelsContext | AwtMouseInput | AwtKeyInput | null | null |
| NullContext | Dummy | Dummy | null | null |

Desktop contexts return `DummyMouseInput`/`DummyKeyInput` for offscreen contexts [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:200-207](), while mobile contexts return dummy mouse/keyboard but provide touch/joystick through platform handlers [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:312-329]().

Sources: [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:312-329](), [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:200-217](), [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:150-168](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:125-127]()

## Context State Synchronization

Contexts use atomic flags to coordinate state between threads:

```mermaid
graph LR
    subgraph "Atomic State Flags"
        created["created<br/>(AtomicBoolean)"]
        renderable["renderable<br/>(AtomicBoolean)"]
        needClose["needClose<br/>(AtomicBoolean)"]
    end
    
    subgraph "Application Thread"
        App["Application"]
    end
    
    subgraph "Render Thread"
        RenderLoop["Render Loop"]
    end
    
    App -.reads.-> created
    App -.reads.-> renderable
    App -.sets.-> needClose
    
    RenderLoop -.sets.-> created
    RenderLoop -.sets.-> renderable
    RenderLoop -.reads.-> needClose
```

- **created**: Set when GL context successfully initialized [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:197]()
- **renderable**: Set when ready to render (surface valid) [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:384]()
- **needClose**: Signals render thread to shut down [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:432]()

The `waitFor()` method blocks until the desired state is reached [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:442-448]().

Sources: [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:71-73](), [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:442-448](), [jme3-core/src/main/java/com/jme3/system/NullContext.java:52-54]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/texture/plugins/AndroidBufferImageLoader.java
- jme3-android/src/main/resources/com/jme3/asset/Android.cfg
- jme3-core/src/main/java/com/jme3/asset/AssetConfig.java
- jme3-core/src/main/java/com/jme3/asset/AssetManager.java
- jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java
- jme3-core/src/main/java/com/jme3/asset/ImplHandler.java
- jme3-core/src/main/java/com/jme3/asset/StreamAssetInfo.java
- jme3-core/src/main/java/com/jme3/util/IntMap.java
- jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg
- jme3-core/src/main/resources/com/jme3/asset/General.cfg
- jme3-examples/src/main/java/jme3test/asset/TestOnlineJar.java
- jme3-plugins/build.gradle
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TextureWebpExtensionLoader.java
- jme3-plugins/src/main/java/com/jme3/texture/plugins/WebpImageLoader.java

</details>



The Asset Management system in jMonkeyEngine provides a centralized way to load, manage, and access game resources such as textures, models, audio files, and other assets. It handles file loading, format conversion, and caching, allowing developers to work with assets in a unified manner regardless of their source format.

## System Overview

The asset management system is built around a few core concepts:

- **AssetManager**: The central interface for all asset operations, coordinating locators, loaders, and cache [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:53-88]()
- **AssetLoader**: Interface that format-specific loaders implement (e.g., `GltfLoader`, `TextureLoader`) [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:70-77]()
- **AssetKey**: Base class for keys that specify loading parameters (e.g., `GltfModelKey`, `TextureKey`, `ModelKey`) [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:79-81]()
- **AssetInfo**: Provides access to the asset stream, key, and manager during loading [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:79-81]()
- **AssetLocator**: Resolves asset paths to actual file locations (file system, classpath, URL) [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:57-66]()

Asset Manager Architecture

```mermaid
flowchart TD
    App["Application Code"] --> AM["AssetManager"]
    AM --> Cache["Asset Cache<br/>(Smart/Weak)"]
    AM --> Locators["AssetLocator<br/>ClasspathLocator<br/>FileLocator<br/>UrlLocator"]
    AM --> Loaders["AssetLoader Registry"]
    
    Loaders --> GL["GltfLoader<br/>.gltf, .glb"]
    Loaders --> TL["TextureLoader<br/>.jpg, .png, .dds"]
    Loaders --> ML["J3MLoader<br/>.j3m"]
    Loaders --> AL["AudioLoader<br/>.wav, .ogg"]
    
    GL --> AI["AssetInfo"]
    TL --> AI
    ML --> AI
    AL --> AI
    
    AI --> Stream["InputStream"]
    AI --> AK["AssetKey<br/>GltfModelKey<br/>TextureKey"]
    
    Cache -.-> AM
```

Sources: [jme3-core/src/main/java/com/jme3/asset/AssetManager.java:53-88](), [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:60-74]()

## AssetManager

The `AssetManager` is the primary interface for loading and managing assets. It maintains registries of `AssetLoader` implementations and `AssetLocator` instances, coordinates caching strategies, and provides the public API for asset loading operations. The default implementation is `DesktopAssetManager` [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:66]().

Asset Loading Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant AM as AssetManager
    participant Cache as AssetCache
    participant Locator as AssetLocator
    participant Loader as AssetLoader
    participant Stream as InputStream
    
    App->>AM: loadModel("Models/scene.gltf")
    AM->>Cache: Check cache for key
    Cache-->>AM: Cache miss
    AM->>AM: Create GltfModelKey
    AM->>Locator: locate("Models/scene.gltf")
    Locator-->>AM: AssetInfo
    AM->>Loader: GltfLoader.load(AssetInfo)
    Loader->>Stream: openStream()
    Stream-->>Loader: Binary data
    Loader->>Loader: Parse glTF JSON
    Loader->>Loader: Load buffers/meshes/materials
    Loader->>Loader: Build scene graph
    Loader-->>AM: Return Spatial (Node)
    AM->>Cache: Store in cache
    AM-->>App: Return loaded Spatial
```

The loading process follows these steps:

1.  **Cache Check**: `AssetManager` checks if the asset is already in cache using the `AssetKey` as the lookup key [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:290-292]()
2.  **Location Resolution**: If not cached, an `AssetLocator` resolves the asset path to an actual location via `ImplHandler.tryLocate()` [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:163-180]()
3.  **Loader Selection**: `AssetManager` selects the appropriate `AssetLoader` based on file extension or key type via `ImplHandler.aquireLoader()` [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:191-193]()
4.  **Stream Creation**: An `AssetInfo` object is created containing the `InputStream`, `AssetKey`, and `AssetManager` reference [jme3-core/src/main/java/com/jme3/asset/StreamAssetInfo.java:32-46]()
5.  **Loading**: The loader's `load(AssetInfo)` method is invoked to parse and convert the asset [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:309]()
6.  **Caching**: The loaded asset is stored in the cache (if caching is enabled for the asset type) [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:316-320]()
7.  **Return**: The final asset object is returned to the caller

Sources: [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:290-320](), [jme3-core/src/main/java/com/jme3/asset/ImplHandler.java:163-193](), [jme3-core/src/main/java/com/jme3/asset/StreamAssetInfo.java:32-46]()

## Asset Types and Loaders

The asset system supports various types of assets through registered `AssetLoader` implementations. The loader is selected based on file extension or the `AssetKey` type. Loaders and locators are typically configured via `.cfg` files, such as `General.cfg` [jme3-core/src/main/resources/com/jme3/asset/General.cfg:1-26]() and platform-specific configurations like `Desktop.cfg` [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg:1-5]() or `Android.cfg` [jme3-android/src/main/resources/com/jme3/asset/Android.cfg:1-7]().

| Asset Type | File Extensions | AssetLoader Implementation | Output Class | Module |
|------------|-----------------|----------------------------|--------------|--------|
| Textures | .jpg, .png, .dds, .tga, .hdr, .pfm, .webp, .heic, .heif | `StbImageLoader`, `DDSLoader`, `PFMLoader`, `WebpImageLoader`, `AndroidBufferImageLoader` | `Image` | jme3-core, jme3-plugins, jme3-android |
| glTF Models | .gltf, .glb | `GltfLoader`, `BinLoader` | `Spatial` (Node/Geometry) | jme3-plugins |
| J3O Models | .j3o, .j3f | `BinaryLoader` | `Spatial`, `Material`, `AnimControl` | jme3-core |
| Materials | .j3m | `J3MLoader` | `Material` | jme3-core |
| Material Defs | .j3md | `J3MLoader` | `MaterialDef` | jme3-core |
| Shader Node Defs | .j3sn | `ShaderNodeDefinitionLoader` | `ShaderNodeDefinition` | jme3-core |
| Shaders | .vert, .frag, .geom, .tsctrl, .tseval, .glsl, .glsllib, .comp | `GLSLLoader` | `ShaderSource` | jme3-core |
| Audio | .wav, .ogg | `WAVLoader`, `OGGLoader` | `AudioData`, `AudioStream` | jme3-core, jme3-plugins |
| Fonts | .fnt | `BitmapFontLoader` | `BitmapFont` | jme3-core |
| Ogre Meshes | .meshxml, .mesh.xml | `MeshLoader` | `Mesh` | jme3-plugins |
| Ogre Skeletons | .skeletonxml, .skeleton.xml | `SkeletonLoader` | `Skeleton` | jme3-plugins |
| Ogre Materials | .material | `MaterialLoader` | `Material` | jme3-plugins |
| Ogre Scenes | .scene | `SceneLoader` | `Spatial` | jme3-plugins |
| Cursors | .ani, .cur, .ico | `CursorLoader` | `Image` | jme3-core |

Sources: [jme3-core/src/main/resources/com/jme3/asset/General.cfg:1-26](), [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg:1-5](), [jme3-android/src/main/resources/com/jme3/asset/Android.cfg:1-7](), [jme3-plugins/build.gradle:1-10]()

## Asset Keys

Asset keys provide additional information about how assets should be loaded. Different asset types have specialized key classes that control format-specific loading options.

### TextureKey

Controls texture loading behavior:
- Flipping (Y-axis inversion) [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:100-103]()
- Mipmap generation [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:108-111]()
- Texture compression [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:116-119]()
- Anisotropic filtering [jme3-core/src/main/java/com/jme3/asset/TextureKey.java:124-127]()

### ModelKey

Controls model loading behavior:
- Loading of animations [jme3-core/src/main/java/com/jme3/asset/ModelKey.java:100-103]()
- Material loading [jme3-core/src/main/java/com/jme3/asset/ModelKey.java:108-111]()
- Scene structure 

### GltfModelKey

Extends ModelKey with glTF-specific options:
- Material adapters for custom material mapping [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:67-70]()
- Extension loaders for glTF extensions [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:72-75]()
- Extras loaders for application-specific data [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:77-80]()

Example of creating a custom key:

```java
// Create a key for a glTF model with custom settings
GltfModelKey key = new GltfModelKey("Models/character.gltf");
key.setKeepSkeletonPose(true);
key.setExtrasLoader(new CustomExtrasLoader());
key.registerExtensionLoader("KHR_lights_punctual", new CustomLightsLoader());

// Load the model with the key
Spatial model = assetManager.loadModel(key);
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:67-104]()

## GLTF Asset Loading

glTF (GL Transmission Format) is a standard file format for 3D scenes and models. The `GltfLoader` class implements the `AssetLoader` interface and handles the complete glTF 2.0 specification. For comprehensive details on glTF loading, refer to the [GLTF Loading](#5.1) child page.

Sources: [jme3-core/src/main/resources/com/jme3/asset/General.cfg:21]()

## Other Asset Formats

jMonkeyEngine supports a variety of other asset formats through dedicated loaders. This includes common image formats, audio files, and engine-specific binary formats. For detailed information on these, refer to the [Other Asset Formats](#5.2) child page.

Sources: [jme3-core/src/main/resources/com/jme3/asset/General.cfg:5-20](), [jme3-core/src/main/resources/com/jme3/asset/General.cfg:24-26]()

## Renderer Capabilities and Texture Support

The asset system works in conjunction with the renderer to determine which texture formats are supported by the current hardware.

```mermaid
flowchart TD
    A["AssetManager"] --> B["TextureLoader"]
    B --> C["Image creation"]
    C --> D["Renderer"]
    D --> E["Check Caps"]
    E --> F["Select appropriate format"]
    F --> G["GLImageFormat"]
```

The `Caps` enum defines renderer capabilities, including texture format support:

```mermaid
classDiagram
    class Caps {
        <<enumeration>>
        TextureCompressionS3TC
        TextureCompressionETC1
        TextureCompressionETC2
        TextureCompressionBPTC
        FloatTexture
        Srgb
        TextureArray
        DepthTexture
        ...
    }
    
    class GLImageFormats {
        +getFormatsForCaps(EnumSet~Caps~)
    }
    
    GLImageFormats --> Caps : uses
```

Sources: [jme3-core/src/main/java/com/jme3/renderer/Caps.java:49-662](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLImageFormats.java:44-92]()

## Creating Custom Asset Loaders

To extend the asset system with a custom loader:

1.  Implement the `AssetLoader` interface [jme3-core/src/main/java/com/jme3/asset/AssetLoader.java:32-40]()
2.  Register your loader with the `AssetManager` via `registerLoader()` [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:140-146]()
3.  Optionally create a custom `AssetKey` subclass for your asset type

Example structure of a custom loader:

```java
public class MyCustomLoader implements AssetLoader {
    @Override
    public Object load(AssetInfo assetInfo) throws IOException {
        // Load and parse the asset
        // Convert to appropriate JME object
        // Return the loaded asset
    }
}

// Register the loader
assetManager.registerLoader(MyCustomLoader.class, "mycustom");
```

Sources: [jme3-core/src/main/java/com/jme3/asset/AssetLoader.java:32-40](), [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:140-146]()

## Performance Considerations

The asset system includes features to optimize performance:

-   **Asset Caching**: Assets are cached by default to avoid redundant loading [jme3-core/src/main/java/com/jme3/asset/DesktopAssetManager.java:316-320]()
-   **Asynchronous Loading**: Assets can be loaded asynchronously to prevent blocking the main thread
-   **Streaming**: Large assets can be streamed to reduce memory pressure
-   **Unloading**: Assets can be explicitly unloaded to free memory

## Usage Examples

### Basic glTF Loading

```java
// Simple loading via AssetManager
Spatial model = assetManager.loadModel("Models/character.gltf");
rootNode.attachChild(model);
```

Sources: [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:137]()

### Loading with GltfModelKey

```java
// Create key with custom settings
GltfModelKey key = new GltfModelKey("Models/scene.gltf");
key.setKeepSkeletonPose(true);

// Register custom material adapter
key.registerMaterialAdapter("pbrMetallicRoughness", new CustomPBRAdapter());

// Register custom extension loader
key.registerExtensionLoader("MY_extension", new MyExtensionLoader());

// Set custom extras loader
key.setExtrasLoader(new MyExtrasLoader());

// Load with key
Spatial scene = assetManager.loadModel(key);
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:67-117](), [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:232-234]()

### Accessing Animations

```java
// Load model
Spatial model = assetManager.loadModel("Models/animated.gltf");

// Get AnimComposer control
AnimComposer composer = model.getControl(AnimComposer.class);
if (composer != null) {
    // List available animations
    Collection<String> animNames = composer.getAnimClipsNames();
    
    // Play an animation
    composer.setCurrentAction(animNames.iterator().next());
}
```

Sources: [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:267-279]()

### Custom Material Adapter

```java
public class MyMaterialAdapter extends PBRMaterialAdapter {
    public MyMaterialAdapter() {
        super();
        // Add custom parameter mappings
        addParamMapping("customParam", "MyParam");
    }
    
    @Override
    protected MatParam adaptMatParam(MatParam param) {
        // Custom parameter adaptation logic
        if (param.getName().equals("MyParam")) {
            // Transform parameter value
            Object value = param.getValue();
            // ... custom logic
        }
        return super.adaptMatParam(param);
    }
}

// Register adapter
GltfModelKey key = new GltfModelKey("model.gltf");
key.registerMaterialAdapter("pbrMetallicRoughness", new MyMaterialAdapter());
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/MaterialAdapter.java:51-140](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:41-106]()

### Custom Extension Loader

```java
public class MyExtensionLoader implements ExtensionLoader {
    @Override
    public Object handleExtension(GltfLoader loader, String parentName, 
                                  JsonElement parent, JsonElement extension, 
                                  Object input) throws IOException {
        if (input instanceof Material) {
            Material material = (Material) input;
            // Read extension data from JsonElement
            JsonObject extObj = extension.getAsJsonObject();
            float customValue = GltfUtils.getAsFloat(extObj, "customValue");
            // Apply to material
            material.setFloat("CustomParam", customValue);
        }
        return input;
    }
}

// Register extension loader
GltfModelKey key = new GltfModelKey("model.gltf");
key.registerExtensionLoader("MY_custom_extension", new MyExtensionLoader());
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtensionLoader.java:42-56](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossExtensionLoader.java:45-72]()

## Summary

The jMonkeyEngine Asset Management system provides a flexible and extensible framework for loading and managing game assets. It supports a wide range of file formats, offers extensive customization options, and integrates deeply with the engine's rendering and scene graph systems.

The system is designed to be extensible, allowing developers to add support for custom file formats, implement specialized loaders, and integrate with the engine's rendering pipeline.

---

# Page: GLTF Loading

# GLTF Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/util/BufferInputStream.java
- jme3-core/src/main/resources/Common/ShaderLib/Hdr.glsllib
- jme3-effects/src/main/java/com/jme3/post/filters/KHRToneMapFilter.java
- jme3-effects/src/main/resources/Common/MatDefs/Post/KHRToneMap.frag
- jme3-effects/src/main/resources/Common/MatDefs/Post/KHRToneMap.j3md
- jme3-examples/src/main/java/jme3test/light/TestLightImportParity.java
- jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/CustomContentManager.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtrasLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GlbLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/LightsPunctualExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/MaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBREmissiveStrengthExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMetalRoughMaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossMaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TextureTransformExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/UnlitExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/UnlitMaterialAdapter.java
- jme3-plugins/src/test/java/com/jme3/scene/plugins/gltf/GltfLoaderTest.java
- jme3-plugins/src/test/resources/gltf/README.md
- jme3-plugins/src/test/resources/gltf/TriangleUnsupportedExtensionRequired.gltf
- jme3-plugins/src/test/resources/gltf/box/boxWithEmptyScene.gltf
- jme3-plugins/src/test/resources/gltf/unitSquare11x11_unsignedShortTexCoords-draco.glb
- jme3-testdata/src/main/resources/BlenderParity/env.png
- jme3-testdata/src/main/resources/BlenderParity/scene.blend
- jme3-testdata/src/main/resources/BlenderParity/scene.glb
- jme3-testdata/src/main/resources/Textures/Sky/Alien.png

</details>



## Purpose and Scope

This document describes the glTF 2.0 model loading system in jMonkeyEngine, which transforms glTF/GLB files into jME scene graphs. The loader handles JSON parsing, binary buffer reading, material conversion (including PBR workflows), skeletal animation, morph targets, and extensibility through adapters.

For information about the general asset management system that invokes this loader, see [Asset Management](#5). For details on the animation system that receives the loaded animations, see [Animation System](#2.4). For material system integration, see [Material System](#2.3).

## Loader Architecture

The glTF loader is structured around a central `GltfLoader` class that orchestrates the conversion of glTF data structures into jMonkeyEngine objects. The system supports customization through material adapters, extension loaders, and extras loaders.

```mermaid
graph TB
    AssetManager["AssetManager"]
    GltfLoader["GltfLoader<br/>(AssetLoader)"]
    GltfModelKey["GltfModelKey"]
    
    subgraph "Input Processing"
        JsonParser["JsonParser"]
        DocRoot["docRoot<br/>(JsonObject)"]
        BinData["Binary Buffer Data"]
    end
    
    subgraph "Data Arrays"
        Scenes["scenes: JsonArray"]
        Nodes["nodes: JsonArray"]
        Meshes["meshes: JsonArray"]
        Materials["materials: JsonArray"]
        Accessors["accessors: JsonArray"]
        BufferViews["bufferViews: JsonArray"]
        Buffers["buffers: JsonArray"]
        Animations["animations: JsonArray"]
        Skins["skins: JsonArray"]
    end
    
    subgraph "Conversion Systems"
        MaterialAdapter["MaterialAdapter"]
        CustomContentManager["CustomContentManager"]
        ExtensionLoader["ExtensionLoader"]
        ExtrasLoader["ExtrasLoader"]
    end
    
    subgraph "Output"
        RootNode["rootNode: Node"]
        SceneGraph["JME Scene Graph"]
    end
    
    AssetManager --> GltfLoader
    GltfModelKey --> GltfLoader
    GltfLoader --> JsonParser
    JsonParser --> DocRoot
    DocRoot --> Scenes
    DocRoot --> Nodes
    DocRoot --> Meshes
    DocRoot --> Materials
    DocRoot --> Accessors
    DocRoot --> BufferViews
    DocRoot --> Buffers
    DocRoot --> Animations
    DocRoot --> Skins
    
    GltfLoader --> BinData
    GltfLoader --> MaterialAdapter
    GltfLoader --> CustomContentManager
    CustomContentManager --> ExtensionLoader
    CustomContentManager --> ExtrasLoader
    
    GltfLoader --> RootNode
    RootNode --> SceneGraph
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:65-186]()

### Core Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `GltfLoader` | Main loader implementation | `load()`, `loadFromStream()`, `readNode()`, `readMeshPrimitives()` |
| `GlbLoader` | Extends `GltfLoader` for GLB files | `load()`, `getBytes()` |
| `GltfUtils` | Static utility functions | `parse()`, `getMeshMode()`, `getVertexBufferType()`, `populateBuffer()` |
| `GltfModelKey` | Optional asset key with customization | `registerMaterialAdapter()`, `registerExtensionLoader()`, `setExtrasLoader()` |
| `CustomContentManager` | Handles extensions and extras | `readExtensionAndExtras()`, `init()` |

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:61-104](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GlbLoader.java:47-102](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java:54-72](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:40-62](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/CustomContentManager.java:45-73]()

## Loading Pipeline

The glTF loading process follows a multi-stage pipeline that converts JSON and binary data into jMonkeyEngine objects.

```mermaid
graph TD
    Start["load(AssetInfo)"]
    ParseJSON["parse(stream)<br/>→ JsonObject docRoot"]
    ValidateVersion["Validate glTF version<br/>(must be 2.0)"]
    
    ExtractArrays["Extract JSON arrays:<br/>scenes, nodes, meshes,<br/>materials, textures, etc."]
    
    InitCustomContent["customContentManager.init()"]
    ReadSkins["readSkins()<br/>→ SkinData cache"]
    ReadCameras["readCameras()<br/>→ Camera cache"]
    
    ReadScenes["readScenes()<br/>→ Build scene hierarchy"]
    ReadNodes["For each scene node:<br/>readNode() → Spatial"]
    
    ReadMesh["readMeshPrimitives()<br/>→ Geometry[]"]
    ReadMaterial["readMaterial()<br/>→ Material"]
    ReadAnimation["readAnimation()<br/>→ AnimClip"]
    
    SetupControls["setupControls()<br/>Attach AnimComposer,<br/>SkinningControl"]
    
    ReturnRoot["Return rootNode"]
    
    Start --> ParseJSON
    ParseJSON --> ValidateVersion
    ValidateVersion --> ExtractArrays
    ExtractArrays --> InitCustomContent
    InitCustomContent --> ReadSkins
    ReadSkins --> ReadCameras
    ReadCameras --> ReadScenes
    ReadScenes --> ReadNodes
    ReadNodes --> ReadMesh
    ReadMesh --> ReadMaterial
    ReadNodes --> ReadAnimation
    ReadAnimation --> SetupControls
    SetupControls --> ReturnRoot
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:106-185]()

### Stage 1: JSON Parsing

The loader begins by parsing the glTF JSON structure using `GltfUtils.parse()`, which returns a `JsonObject` representing the entire glTF document. For `.glb` files, the `GlbLoader` first extracts the JSON chunk from the binary container before passing it to `GltfLoader`'s `loadFromStream()` method.

```mermaid
graph LR
    AssetInfo["AssetInfo"]
    GlbLoader["GlbLoader.load()"]
    GltfLoader["GltfLoader.loadFromStream()"]
    InputStream["InputStream"]
    JsonParser["JsonParser.parse()"]
    DocRoot["docRoot: JsonObject"]
    Asset["asset: {version, generator}"]
    Arrays["Top-level arrays"]
    
    AssetInfo -- ".glb" --> GlbLoader
    GlbLoader --> GltfLoader
    AssetInfo -- ".gltf" --> GltfLoader
    GltfLoader --> InputStream
    InputStream --> JsonParser
    JsonParser --> DocRoot
    DocRoot --> Asset
    DocRoot --> Arrays
```

The loader validates that the glTF version is "2.0" at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:126-132]() and rejects unsupported versions.

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:124-146](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java:64-72](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GlbLoader.java:58-95]()

### Stage 2: Data Array Extraction

The loader extracts JSON arrays from the document root and stores them as instance fields for later reference:

| Field | glTF Element | Purpose |
|-------|--------------|---------|
| `scenes` | Top-level scenes | Container for scene nodes |
| `nodes` | Scene graph nodes | Transform hierarchy with mesh/camera references |
| `meshes` | Mesh definitions | Geometry primitives with material assignments |
| `accessors` | Data accessors | Typed views into buffer data |
| `bufferViews` | Buffer views | Byte ranges within buffers |
| `buffers` | Binary buffers | Raw binary data (base64 or external .bin) |
| `materials` | Material definitions | PBR material parameters |
| `textures` | Texture references | Image and sampler pairs |
| `images` | Image sources | URI or buffer view for texture data |
| `samplers` | Sampler settings | Texture filtering and wrapping |
| `animations` | Animation clips | Keyframe data for transform/morph animations |
| `skins` | Skeletal skins | Joint hierarchies and inverse bind matrices |
| `cameras` | Camera definitions | Perspective or orthographic camera parameters |

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:71-83](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:134-146]()

### Stage 3: Buffer Data Reading

The glTF format separates data schema (accessors) from data storage (buffers). The loader converts this three-tier system into jMonkeyEngine buffers.

```mermaid
graph TD
    Accessor["Accessor<br/>{bufferView, byteOffset,<br/>componentType, count, type}"]
    BufferView["BufferView<br/>{buffer, byteOffset,<br/>byteLength, byteStride}"]
    Buffer["Buffer<br/>{uri, byteLength}"]
    
    BinFile["External .bin file<br/>or base64 data"]
    GlbChunk["GLB binary chunk"]
    
    ReadAccessor["readAccessorData()<br/>Uses Populator"]
    ReadBuffer["readBuffer()"]
    PopulateBuffer["populateBuffer()<br/>Handle stride/offset"]
    
    JMEBuffer["VertexBuffer or<br/>float[]/Vector3f[]/etc."]
    
    Accessor --> ReadAccessor
    ReadAccessor --> BufferView
    BufferView --> ReadBuffer
    ReadBuffer --> Buffer
    Buffer --> BinFile
    Buffer --> GlbChunk
    BinFile --> PopulateBuffer
    GlbChunk --> PopulateBuffer
    PopulateBuffer --> JMEBuffer
```

The `readAccessorData()` method at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:518-539]() uses the **Populator pattern** to convert raw bytes into typed arrays or vertex buffers. The `Populator` interface abstracts the target data structure, allowing the same reading logic to produce different output types.

**Populator Implementations:**

| Populator Class | Output Type | Used For |
|----------------|-------------|----------|
| `VertexBufferPopulator` | `VertexBuffer` | Mesh vertex data (positions, normals, etc.) |
| `FloatArrayPopulator` | `float[]` | Animation keyframe times, morph weights |
| `Vector3fArrayPopulator` | `Vector3f[]` | Animation translation tracks |
| `QuaternionArrayPopulator` | `Quaternion[]` | Animation rotation tracks |
| `Matrix4fArrayPopulator` | `Matrix4f[]` | Inverse bind matrices for skinning |
| `JointArrayPopulator` | `SkinBuffers.joints` | Bone indices for skinning |

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:518-570](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java:285-319]()

### Stage 4: Scene Graph Construction

The loader builds the jMonkeyEngine scene graph by traversing glTF nodes recursively. Each node may contain a mesh, camera, or simply serve as a transform node.

```mermaid
graph TD
    ReadScenes["readScenes()"]
    DefaultScene["Select default scene<br/>or scene 0"]
    SceneNode["Create Node per scene<br/>(culled if not default)"]
    
    ReadChild["readChild()<br/>Recursive traversal"]
    ReadNode["readNode(nodeIndex)"]
    
    CheckCache["Check dataCache"]
    Cached{"Cached?"}
    CloneSpatial["Clone cached Spatial"]
    
    ParseNodeData["Parse node JSON:<br/>mesh, camera, skin, children"]
    
    HasMesh{"Has mesh?"}
    ReadMeshPrims["readMeshPrimitives()<br/>→ Geometry[]"]
    WrapInNode["Wrap geometries in Node"]
    
    HasCamera{"Has camera?"}
    CreateCameraNode["Create CameraNode<br/>with Camera from cache"]
    
    CreateEmpty["Create empty Node"]
    
    ApplyTransform["readTransforms()<br/>Apply local transform"]
    ReadExtensions["customContentManager<br/>.readExtensionAndExtras()"]
    
    CacheNode["Cache node in dataCache"]
    AttachChildren["Recursively attach children"]
    
    ReadScenes --> DefaultScene
    DefaultScene --> SceneNode
    SceneNode --> ReadChild
    ReadChild --> ReadNode
    ReadNode --> CheckCache
    CheckCache --> Cached
    Cached -->|Yes| CloneSpatial
    Cached -->|No| ParseNodeData
    
    ParseNodeData --> HasMesh
    HasMesh -->|Yes| ReadMeshPrims
    ReadMeshPrims --> WrapInNode
    HasMesh -->|No| HasCamera
    
    HasCamera -->|Yes| CreateCameraNode
    HasCamera -->|No| CreateEmpty
    
    WrapInNode --> ApplyTransform
    CreateCameraNode --> ApplyTransform
    CreateEmpty --> ApplyTransform
    
    ApplyTransform --> ReadExtensions
    ReadExtensions --> CacheNode
    CacheNode --> AttachChildren
    CloneSpatial --> AttachChildren
```

**Node Cloning:** Nodes referenced multiple times in the glTF scene are cloned at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:232-240]() since jMonkeyEngine does not allow a spatial to have multiple parents.

**Transform Reading:** The `readTransforms()` method at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:324-363]() handles both matrix-based and TRS (translation/rotation/scale) transform specifications.

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:197-322]()

### Stage 5: Mesh and Geometry Creation

A glTF mesh contains one or more **primitives**, where each primitive becomes a separate `Geometry` in jMonkeyEngine. The loader handles indices, vertex attributes, skinning data, and morph targets.

```mermaid
graph TD
    ReadMeshPrims["readMeshPrimitives(meshIndex)"]
    GetPrimitives["Get 'primitives' array<br/>from mesh JSON"]
    
    ForEachPrim["For each primitive:"]
    CreateMesh["Create Mesh"]
    SetMode["setMode(getMeshMode())"]
    
    ReadIndices["Read indices accessor<br/>→ Index VertexBuffer"]
    ReadAttributes["Read attributes<br/>(POSITION, NORMAL, etc.)"]
    
    HandleSkinning["Handle JOINTS_* and<br/>WEIGHTS_* attributes"]
    MergeSkinBuffers["handleSkinningBuffers()<br/>Keep top 4 weights"]
    
    ReadMorphTargets["Read 'targets' array<br/>→ MorphTarget objects"]
    
    CreateGeometry["Create Geometry(mesh)"]
    AssignMaterial["readMaterial()<br/>Assign Material"]
    CheckAlpha["Check blend mode"]
    SetTransparent["Set Transparent bucket<br/>if alpha blend"]
    
    GenerateTangents["MikktspaceTangentGenerator<br/>if normal map present"]
    
    UpdateBounds["updateModelBound()"]
    
    ReadMeshPrims --> GetPrimitives
    GetPrimitives --> ForEachPrim
    ForEachPrim --> CreateMesh
    CreateMesh --> SetMode
    SetMode --> ReadIndices
    ReadIndices --> ReadAttributes
    ReadAttributes --> HandleSkinning
    HandleSkinning --> MergeSkinBuffers
    MergeSkinBuffers --> ReadMorphTargets
    ReadMorphTargets --> CreateGeometry
    CreateGeometry --> AssignMaterial
    AssignMaterial --> CheckAlpha
    CheckAlpha --> SetTransparent
    SetTransparent --> GenerateTangents
    GenerateTangents --> UpdateBounds
```

**Primitive Mode Mapping:**

| glTF Mode | JME Mesh.Mode |
|-----------|---------------|
| 0 | `Points` |
| 1 | `Lines` |
| 2 | `LineLoop` |
| 3 | `LineStrip` |
| 4 (default) | `Triangles` |
| 5 | `TriangleStrip` |
| 6 | `TriangleFan` |

**Vertex Attribute Mapping:**

| glTF Attribute | JME VertexBuffer.Type |
|----------------|----------------------|
| `POSITION` | `Position` |
| `NORMAL` | `Normal` |
| `TANGENT` | `Tangent` |
| `TEXCOORD_0` | `TexCoord` |
| `TEXCOORD_1` through `TEXCOORD_7` | `TexCoord2` through `TexCoord8` |
| `COLOR_0` | `Color` |
| `JOINTS_0` | `BoneIndex` |
| `WEIGHTS_0` | `BoneWeight` |

**Skinning Data Handling:** When a primitive has multiple `JOINTS_*` and `WEIGHTS_*` attribute sets (supporting more than 4 bones per vertex), the loader merges them and keeps only the 4 highest-weight bones per vertex at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java:491-546]().

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:365-506](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java:74-174]()

## Material Conversion System

The material system uses the **Adapter pattern** to convert glTF material definitions into jMonkeyEngine materials. This allows different glTF material types (e.g., metallic-roughness vs. specular-glossiness) to map to the same or different jME material definitions.

```mermaid
graph TB
    ReadMaterial["readMaterial(materialIndex)"]
    GetMatData["Get material JSON object"]
    
    CheckPBR{"Has pbrMetallicRoughness?"}
    GetAdapter["Get or create MaterialAdapter"]
    CheckCustom{"Custom adapter in<br/>GltfModelKey?"}
    UseCustom["Use custom adapter"]
    UseDefault["Use default adapter:<br/>PBRMetalRoughMaterialAdapter"]
    
    InitAdapter["adapter.init(assetManager)"]
    
    SetBaseParams["adapter.setParam():<br/>baseColorFactor,<br/>metallicFactor, etc."]
    
    ReadTextures["readTexture() for<br/>each texture parameter"]
    
    CheckExtensions["customContentManager<br/>.readExtensionAndExtras()"]
    ExtensionAdapter["Extension may provide<br/>different adapter"]
    
    AdaptParams["adapter.adaptMatParam()<br/>Convert glTF params to JME"]
    
    SetMaterial["geometry.setMaterial()"]
    
    ReadMaterial --> GetMatData
    GetMatData --> CheckPBR
    CheckPBR -->|Yes| GetAdapter
    GetAdapter --> CheckCustom
    CheckCustom -->|Yes| UseCustom
    CheckCustom -->|No| UseDefault
    UseCustom --> InitAdapter
    UseDefault --> InitAdapter
    
    InitAdapter --> SetBaseParams
    SetBaseParams --> ReadTextures
    ReadTextures --> CheckExtensions
    CheckPBR -->|No| CheckExtensions
    CheckExtensions --> ExtensionAdapter
    ExtensionAdapter --> AdaptParams
    AdaptParams --> SetMaterial
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:619-692]()

### MaterialAdapter Hierarchy

```mermaid
classDiagram
    class MaterialAdapter {
        <<abstract>>
        -Map~String, String~ paramsMapping
        -Material mat
        -AssetManager assetManager
        +getMaterialDefPath()* String
        +adaptMatParam(MatParam)* MatParam
        +initDefaultMatParams(Material)*
        +setParam(String, Object)
        +addParamMapping(String, String)
    }
    
    class PBRMaterialAdapter {
        <<abstract>>
        +MASK_ALPHA_DISCARD = 0.5f
        +getMaterialDefPath() String
        +initDefaultMatParams(Material)
        +adaptMatParam(MatParam) MatParam
    }
    
    class PBRMetalRoughMaterialAdapter {
        +Constructor()
    }
    
    class PBRSpecGlossMaterialAdapter {
        +Constructor()
        +adaptMatParam(MatParam) MatParam
    }
    
    class UnlitMaterialAdapter {
        +getMaterialDefPath() String
        +adaptMatParam(MatParam) MatParam
        +initDefaultMatParams(Material)
    }
    
    class PBREmissiveStrengthMaterialAdapter {
        +getMaterialDefPath() String
        +adaptMatParam(MatParam) MatParam
        +initDefaultMatParams(Material)
    }
    
    MaterialAdapter <|-- PBRMaterialAdapter
    PBRMaterialAdapter <|-- PBRMetalRoughMaterialAdapter
    PBRMaterialAdapter <|-- PBRSpecGlossMaterialAdapter
    MaterialAdapter <|-- UnlitMaterialAdapter
    PBRMaterialAdapter <|-- PBREmissiveStrengthMaterialAdapter
```

**Parameter Mapping:** Each `MaterialAdapter` maintains a `paramsMapping` that translates glTF parameter names to jME material parameter names. For example:

| glTF Parameter | JME Parameter (PBR Metal/Rough) |
|----------------|--------------------------------|
| `baseColorFactor` | `BaseColor` |
| `baseColorTexture` | `BaseColorMap` |
| `metallicFactor` | `Metallic` |
| `roughnessFactor` | `Roughness` |
| `metallicRoughnessTexture` | `MetallicRoughnessMap` |
| `normalTexture` | `NormalMap` |
| `occlusionTexture` | `LightMap` |
| `emissiveTexture` | `EmissiveMap` |
| `emissiveFactor` | `Emissive` |

**Adapter Method Flow:**

1. `setParam(gltfParamName, value)` - Called by `GltfLoader` for each material parameter
2. `getJmeParamName(gltfParamName)` - Looks up mapped parameter name
3. `adaptMatParam(param)` - Converts/transforms the parameter (may return null to skip)
4. `material.setParam()` or `material.setTextureParam()` - Sets the final parameter

**Special Handling:**

- **Alpha Mode**: The "alphaMode" parameter ("MASK", "BLEND", "OPAQUE") is handled specially in `adaptMatParam()` at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:72-85](). "MASK" sets `AlphaDiscardThreshold`, "BLEND" sets `BlendMode.Alpha`.
- **Double-Sided**: The "doubleSided" parameter sets `FaceCullMode.Off` at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:86-93]().
- **Normal Maps**: PBR adapters automatically set `NormalType` to 1.0 (OpenGL) at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:94-96]().
- **AO Maps**: The `LightMapAsAOMap` boolean is set when using occlusion textures at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:98-100]().

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/MaterialAdapter.java:45-140](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java:41-106](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMetalRoughMaterialAdapter.java:37-47](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossMaterialAdapter.java:39-55]()

### Texture Loading

Textures in glTF consist of an image source and sampler settings. The loader handles base64-embedded images, external files, and buffer view data.

```mermaid
graph TD
    ReadTexture["readTexture(JsonObject)"]
    GetIndex["Get texture index"]
    CheckCache["Check texture cache"]
    
    GetTextureData["Get texture JSON:<br/>{source, sampler}"]
    
    ReadImage["readImage(sourceIndex)"]
    CheckImageType{"Image type?"}
    
    Base64["Base64 embedded:<br/>data:image/..."]
    External["External file:<br/>path/to/image.png"]
    BufferView["Buffer view:<br/>Embedded in .glb"]
    
    DecodeBase64["Decode base64<br/>→ byte[]"]
    LoadExternal["loadTexture(TextureKey)"]
    ReadBufferView["readBuffer()<br/>→ byte[]"]
    
    LoadFromStream["loadAssetFromStream()<br/>→ Texture2D"]
    
    ReadSampler["readSampler(samplerIndex)"]
    SetWrapMode["Set WrapMode<br/>(default: Repeat)"]
    SetFilters["Set MinFilter/MagFilter"]
    
    ReturnTexture["Return Texture2D"]
    
    ReadTexture --> GetIndex
    GetIndex --> CheckCache
    CheckCache --> GetTextureData
    GetTextureData --> ReadImage
    ReadImage --> CheckImageType
    
    CheckImageType --> Base64
    CheckImageType --> External
    CheckImageType --> BufferView
    
    Base64 --> DecodeBase64
    External --> LoadExternal
    BufferView --> ReadBufferView
    
    DecodeBase64 --> LoadFromStream
    LoadExternal --> ReadSampler
    ReadBufferView --> LoadFromStream
    LoadFromStream --> ReadSampler
    
    ReadSampler --> SetWrapMode
    SetWrapMode --> SetFilters
    SetFilters --> ReturnTexture
```

**Sampler Parameter Mapping:**

| glTF Value | JME Enum |
|------------|----------|
| `magFilter: 9728` | `MagFilter.Nearest` |
| `magFilter: 9729` | `MagFilter.Bilinear` |
| `minFilter: 9728` | `MinFilter.NearestNoMipMaps` |
| `minFilter: 9729` | `MinFilter.BilinearNoMipMaps` |
| `minFilter: 9984` | `MinFilter.NearestNearestMipMap` |
| `minFilter: 9985` | `MinFilter.BilinearNearestMipMap` |
| `minFilter: 9986` | `MinFilter.NearestLinearMipMap` |
| `minFilter: 9987` | `MinFilter.Trilinear` |
| `wrapS/wrapT: 33071` | `WrapMode.EdgeClamp` |
| `wrapS/wrapT: 33648` | `WrapMode.MirroredRepeat` |
| `wrapS/wrapT: 10497` (default) | `WrapMode.Repeat` |

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:738-808](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java:181-228]()

## Extension System

The glTF specification supports extensions that add features beyond the core specification. jMonkeyEngine's loader provides an `ExtensionLoader` interface for handling extensions.

```mermaid
graph TB
    CustomContentMgr["CustomContentManager"]
    InitMethod["init(GltfLoader)"]
    
    CheckExtUsed["Check 'extensionsUsed'<br/>in document root"]
    CheckExtRequired["Check 'extensionsRequired'<br/>in document root"]
    
    LogWarnings["Log warnings for<br/>unsupported extensions"]
    
    ReadElement["readExtensionAndExtras()<br/>called for each element"]
    
    GetExtensions["Get 'extensions' object<br/>from element"]
    
    ForEachExt["For each extension:"]
    
    LookupLoader["Look up ExtensionLoader:<br/>1. GltfModelKey<br/>2. Loaded cache<br/>3. Default loaders"]
    
    InstantiateLoader["Instantiate if needed"]
    
    CallHandle["extensionLoader<br/>.handleExtension()"]
    
    ModifyInput["Extension modifies<br/>input object"]
    
    ReturnModified["Return modified object"]
    
    CustomContentMgr --> InitMethod
    InitMethod --> CheckExtUsed
    CheckExtUsed --> CheckExtRequired
    CheckExtRequired --> LogWarnings
    
    ReadElement --> GetExtensions
    GetExtensions --> ForEachExt
    ForEachExt --> LookupLoader
    LookupLoader --> InstantiateLoader
    InstantiateLoader --> CallHandle
    CallHandle --> ModifyInput
    ModifyInput --> ReturnModified
```

### Built-in Extensions

| Extension Name | Loader Class | Purpose |
|----------------|--------------|---------|
| `KHR_materials_pbrSpecularGlossiness` | `PBRSpecGlossExtensionLoader` | Specular-glossiness PBR workflow |
| `KHR_lights_punctual` | `LightsPunctualExtensionLoader` | Point, directional, and spot lights |
| `KHR_materials_unlit` | `UnlitExtensionLoader` | Unlit materials |
| `KHR_texture_transform` | `TextureTransformExtensionLoader` | UV coordinate transformation |
| `KHR_materials_emissive_strength` | `PBREmissiveStrengthExtensionLoader` | HDR emissive values |
| `KHR_draco_mesh_compression` | `DracoMeshCompressionExtensionLoader` | Draco mesh compression |
| `EXT_texture_webp` | `TextureWebpExtensionLoader` | WebP texture support |

**Default Registration:** Extensions are registered in `CustomContentManager` at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/CustomContentManager.java:59-67]().

### ExtensionLoader Interface

```java
public interface ExtensionLoader {
    Object handleExtension(GltfLoader loader, String parentName, 
                          JsonElement parent, JsonElement extension, 
                          Object input) throws IOException;
}
```

The `handleExtension()` method receives:
- `loader`: Full access to `GltfLoader` internals
- `parentName`: Context string (e.g., "material", "node", "texture")
- `parent`: The JSON element containing the extension
- `extension`: The extension's JSON content
- `input`: The partially-constructed object (e.g., `MaterialAdapter`, `Node`, `Texture2D`)

The method returns the modified or replaced input object.

### Extension Example: KHR_lights_punctual

The `LightsPunctualExtensionLoader` demonstrates a complex extension that adds lights to nodes. It handles two passes:

1. **Node Pass**: When a node has a `light` index, the loader queues it for later processing
2. **Root Pass**: When the root extension contains light definitions, the loader processes all queued nodes

```mermaid
graph TD
    HandleExt["handleExtension()"]
    CheckInput{"Input type?"}
    
    NodePass["Node with light index"]
    QueueNode["Add to pendingNodes:<br/>NodeNeedingLight"]
    CheckDefined{"Light already<br/>defined?"}
    AddNow["addLight() immediately"]
    
    RootPass["Root with lights array"]
    ForEachLight["For each light definition:"]
    
    CheckType{"Light type?"}
    BuildPoint["buildPointLight()"]
    BuildDir["buildDirectionalLight()"]
    BuildSpot["buildSpotLight()"]
    
    StoreLight["lightDefinitions.put(i, light)"]
    
    ProcessPending["For each pendingNode:<br/>addLight()"]
    
    AttachLight["parent.addLight(light)"]
    CreateControl["Create LightControl"]
    AttachControl["node.addControl(control)"]
    
    HandleExt --> CheckInput
    CheckInput --> NodePass
    CheckInput --> RootPass
    
    NodePass --> QueueNode
    QueueNode --> CheckDefined
    CheckDefined -->|Yes| AddNow
    CheckDefined -->|No| ProcessPending
    
    RootPass --> ForEachLight
    ForEachLight --> CheckType
    CheckType --> BuildPoint
    CheckType --> BuildDir
    CheckType --> BuildSpot
    
    BuildPoint --> StoreLight
    BuildDir --> StoreLight
    BuildSpot --> StoreLight
    
    StoreLight --> ProcessPending
    ProcessPending --> AttachLight
    AttachLight --> CreateControl
    CreateControl --> AttachControl
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/LightsPunctualExtensionLoader.java:58-217]()

### Creating Custom Extensions

To create a custom extension loader:

1. Implement `ExtensionLoader` interface
2. Register with `GltfModelKey.registerExtensionLoader(String, ExtensionLoader)`
3. Handle the extension in `handleExtension()`

Example registration:

```java
GltfModelKey key = new GltfModelKey("Models/mymodel.gltf");
key.registerExtensionLoader("MY_custom_extension", new MyExtensionLoader());
Spatial model = assetManager.loadModel(key);
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtensionLoader.java:37-57](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/CustomContentManager.java:99-128]()

## Extras System

The glTF "extras" field allows arbitrary application-specific data. The `ExtrasLoader` interface provides access to this data.

### Default Extras Loader: UserDataLoader

The default `UserDataLoader` converts glTF extras into jME `Spatial.setUserData()` calls. It handles:

- Primitive values (boolean, number, string)
- Objects (converted to `Map<String, Object>`)
- Arrays (converted to `List<Object>`)
- Nested structures

```mermaid
graph TD
    HandleExtras["handleExtras()"]
    CheckType{"Input type?"}
    
    IsSpatial["Spatial"]
    IsArray["Array (e.g., Geometry[])"]
    
    ApplyToSpatial["applyToSpatial()"]
    ForEachEntry["For each extras entry:"]
    ConvertValue["toAttribute(JsonElement)"]
    SetUserData["spatial.setUserData(key, value)"]
    
    ApplyToArray["applyToArray()"]
    ForEachElement["For each array element:<br/>recursively apply()"]
    
    ConvertPrimitive["Convert JsonPrimitive:<br/>Boolean, Double, String"]
    ConvertObject["Convert JsonObject:<br/>Map~String, Object~"]
    ConvertArray["Convert JsonArray:<br/>List~Object~"]
    
    HandleExtras --> CheckType
    CheckType --> IsSpatial
    CheckType --> IsArray
    
    IsSpatial --> ApplyToSpatial
    ApplyToSpatial --> ForEachEntry
    ForEachEntry --> ConvertValue
    ConvertValue --> ConvertPrimitive
    ConvertValue --> ConvertObject
    ConvertValue --> ConvertArray
    ConvertPrimitive --> SetUserData
    ConvertObject --> SetUserData
    ConvertArray --> SetUserData
    
    IsArray --> ApplyToArray
    ApplyToArray --> ForEachElement
```

**Number Handling:** Numbers in nested structures are converted to strings at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/UserDataLoader.java:142-156]() because jME's `Savable` system has issues saving `Map` objects with numeric values.

### Custom Extras Loader

To create a custom extras loader:

1. Implement `ExtrasLoader` interface
2. Set on `GltfModelKey.setExtrasLoader(ExtrasLoader)`
3. Handle extras in `handleExtras()`

```java
GltfModelKey key = new GltfModelKey("Models/mymodel.gltf");
key.setExtrasLoader(new MyExtrasLoader());
Spatial model = assetManager.loadModel(key);
```

To disable extras loading globally:

```java
CustomContentManager.defaultExtraLoaderClass = null;
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/UserDataLoader.java:46-174](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/CustomContentManager.java:48-97](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtrasLoader.java:36-56]()

## Animation Loading

glTF animations consist of channels (target nodes and transform paths) and samplers (keyframe interpolation data). The loader converts these into jME `AnimClip` objects.

```mermaid
graph TD
    ReadAnimation["readAnimation(animIndex)"]
    GetAnimData["Get animation JSON:<br/>{channels, samplers, name}"]
    
    CreateTrackData["Create TrackData[]<br/>per node"]
    
    ForEachChannel["For each channel:"]
    GetTarget["Get target node index<br/>and path (translation/rotation/scale/weights)"]
    GetSampler["Get sampler index"]
    
    ReadInput["Read input accessor<br/>→ float[] times"]
    ReadOutput["Read output accessor<br/>→ Vector3f[]/Quaternion[]/float[]"]
    
    PopulateTrackData["Populate TrackData:<br/>times, translations,<br/>rotations, scales, weights"]
    
    UpdateTrackData["trackData.update()<br/>Merge sparse keyframes"]
    
    CreateAnimClip["Create AnimClip"]
    
    CheckType{"Track type?"}
    CreateTransformTrack["Create TransformTrack<br/>for joint"]
    CreateMorphTrack["Create MorphTrack<br/>for geometry"]
    
    AddToClip["Add track to AnimClip"]
    
    AttachComposer["Attach to existing<br/>or create AnimComposer"]
    
    ReadAnimation --> GetAnimData
    GetAnimData --> CreateTrackData
    CreateTrackData --> ForEachChannel
    
    ForEachChannel --> GetTarget
    GetTarget --> GetSampler
    GetSampler --> ReadInput
    ReadInput --> ReadOutput
    ReadOutput --> PopulateTrackData
    
    PopulateTrackData --> UpdateTrackData
    UpdateTrackData --> CreateAnimClip
    
    CreateAnimClip --> CheckType
    CheckType --> CreateTransformTrack
    CheckType --> CreateMorphTrack
    
    CreateTransformTrack --> AddToClip
    CreateMorphTrack --> AddToClip
```

### TrackData Merging

A critical feature of the animation loader is handling **sparse keyframes**. Different transform types (translation, rotation, scale) may have keyframes at different times. The `TrackData.update()` method at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TrackData.java:58-178]() merges these into unified keyframes by:

1. Collecting all unique time values
2. Interpolating missing transforms between known keyframes
3. Ensuring all transform arrays have the same length

**Example:**

```
Translation keyframes: [0.0, 0.5, 1.0]
Rotation keyframes:    [0.0, 0.25, 0.75, 1.0]

Merged keyframes:      [0.0, 0.25, 0.5, 0.75, 1.0]
  - At 0.25: Translation interpolated between 0.0 and 0.5
  - At 0.75: Translation interpolated between 0.5 and 1.0
```

### Animation Control Setup

After loading all animations, the `setupControls()` method at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:1178-1256]() creates or updates `AnimComposer` controls on animated nodes.

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:810-1021](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TrackData.java:39-395]()

## Skinning System

Skeletal animation in glTF uses a "skin" which defines joints and inverse bind matrices. The loader creates jME `Armature` and `SkinningControl` objects.

```mermaid
graph TD
    ReadSkins["readSkins()"]
    ForEachSkin["For each skin in skins array:"]
    
    GetJoints["Get joints array<br/>(node indices)"]
    ReadIBM["Read inverseBindMatrices<br/>accessor → Matrix4f[]"]
    
    CreateSkinData["Create SkinData:<br/>{joints, ibms}"]
    
    ForEachJoint["For each joint index:"]
    CreateJointWrapper["Create JointWrapper<br/>if not cached"]
    ReadJointNode["readNode(jointIndex)<br/>→ JointWrapper"]
    
    CacheSkinData["Cache SkinData"]
    
    SetupControls["setupControls()<br/>(called after all nodes loaded)"]
    
    ForEachSkinData["For each used SkinData:"]
    CreateArmature["Create Armature<br/>from joint hierarchy"]
    
    CreateSkinningControl["Create SkinningControl"]
    AttachControl["Attach to skinned spatials"]
    
    ReadSkins --> ForEachSkin
    ForEachSkin --> GetJoints
    GetJoints --> ReadIBM
    ReadIBM --> CreateSkinData
    
    CreateSkinData --> ForEachJoint
    ForEachJoint --> CreateJointWrapper
    CreateJointWrapper --> ReadJointNode
    ReadJointNode --> CacheSkinData
    
    SetupControls --> ForEachSkinData
    ForEachSkinData --> CreateArmature
    CreateArmature --> CreateSkinningControl
    CreateSkinningControl --> AttachControl
```

**Joint Wrapper:** Joints are special nodes that become `Joint` objects in the `Armature`. The loader uses `JointWrapper` as a temporary structure at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:1258-1281]() to collect joint information before building the final armature.

**Inverse Bind Matrices:** The glTF skin provides inverse bind matrices that transform from mesh space to joint space. These are cached and later applied when creating the `Armature`.

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:1023-1100](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:1178-1256]()

## Data Caching Strategy

The loader uses a `dataCache` map at [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:70]() to store parsed objects and avoid redundant parsing. The cache key is a combination of the element type and index.

```mermaid
graph LR
    CacheKey["Cache Key:<br/>'elementType-index'"]
    
    Examples["Examples:<br/>'nodes-5'<br/>'meshes-12'<br/>'textures-3'"]
    
    CachedObject["Object[]:<br/>[parsedObject, null, ...]"]
    
    FetchFromCache["fetchFromCache()<br/>Get cached object"]
    AddToCache["addToCache()<br/>Store object"]
    
    CacheKey --> Examples
    Examples --> CachedObject
    CachedObject --> FetchFromCache
    CachedObject --> AddToCache
```

**Cache Array Size:** The cache stores objects in an array with size equal to the JSON array length (e.g., `nodes.size()`). This allows direct index lookup.

**Special Caches:** Some cache keys are used for temporary data:
- `"textureTransformData"`: Used by `TextureTransformExtensionLoader` to track UV transformations
- `"mesh"`: Used to store the current mesh being processed

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:1406-1428]()

## Complete Data Flow

The following diagram shows the complete data flow from glTF JSON to jME scene graph:

```mermaid
graph TB
    subgraph "Input"
        GltfFile["glTF File<br/>.gltf + .bin or .glb"]
        AssetKey["GltfModelKey<br/>(optional customization)"]
    end
    
    subgraph "Parsing"
        ParseJSON["JsonParser.parse()<br/>→ JsonObject docRoot"]
        ExtractArrays["Extract arrays:<br/>scenes, nodes, meshes, etc."]
        ReadBuffers["Read binary buffers:<br/>Base64 or .bin files"]
    end
    
    subgraph "Data Conversion"
        Accessors["Accessors<br/>Define data layout"]
        Populators["Populator implementations<br/>Convert to typed arrays"]
        VertexBuffers["VertexBuffer objects<br/>Position, Normal, TexCoord, etc."]
    end
    
    subgraph "Scene Construction"
        Nodes["Node hierarchy<br/>Transforms"]
        Meshes["Mesh objects<br/>Primitives + Attributes"]
        Geometries["Geometry objects<br/>Mesh + Material"]
    end
    
    subgraph "Material System"
        MaterialDefs["glTF material JSON"]
        MaterialAdapters["MaterialAdapter<br/>Convert params"]
        JMEMaterials["JME Material objects<br/>PBRLighting.j3md"]
        Textures["Texture2D objects<br/>With samplers"]
    end
    
    subgraph "Animation"
        AnimChannels["Animation channels<br/>+ samplers"]
        TrackData["TrackData<br/>Merge keyframes"]
        AnimClips["AnimClip objects"]
        AnimComposer["AnimComposer control"]
    end
    
    subgraph "Skinning"
        Skins["Skin definitions<br/>Joints + IBMs"]
        JointHierarchy["Joint hierarchy"]
        Armature["Armature object"]
        SkinningControl["SkinningControl"]
    end
    
    subgraph "Extensions & Extras"
        Extensions["Extensions JSON"]
        ExtLoaders["ExtensionLoader<br/>implementations"]
        Extras["Extras JSON"]
        ExtrasLoaders["ExtrasLoader<br/>UserDataLoader"]
    end
    
    subgraph "Output"
        RootNode["Root Node"]
        CompleteScene["Complete JME<br/>Scene Graph"]
    end
    
    GltfFile --> ParseJSON
    AssetKey --> ParseJSON
    ParseJSON --> ExtractArrays
    ExtractArrays --> ReadBuffers
    
    ReadBuffers --> Accessors
    Accessors --> Populators
    Populators --> VertexBuffers
    
    ExtractArrays --> Nodes
    VertexBuffers --> Meshes
    Meshes --> Geometries
    Nodes --> Geometries
    
    ExtractArrays --> MaterialDefs
    MaterialDefs --> MaterialAdapters
    MaterialAdapters --> JMEMaterials
    MaterialDefs --> Textures
    JMEMaterials --> Geometries
    Textures --> JMEMaterials
    
    ExtractArrays --> AnimChannels
    AnimChannels --> TrackData
    TrackData --> AnimClips
    AnimClips --> AnimComposer
    
    ExtractArrays --> Skins
    Skins --> JointHierarchy
    JointHierarchy --> Armature
    Armature --> SkinningControl
    
    ExtractArrays --> Extensions
    Extensions --> ExtLoaders
    ExtLoaders --> Geometries
    ExtLoaders --> JMEMaterials
    
    ExtractArrays --> Extras
    Extras --> ExtrasLoaders
    ExtrasLoaders --> Geometries
    
    Geometries --> RootNode
    AnimComposer --> RootNode
    SkinningControl --> RootNode
    RootNode --> CompleteScene
```

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:106-185]()

## Usage Examples

### Basic Loading

```java
// Simple loading
Spatial model = assetManager.loadModel("Models/character.gltf");
rootNode.attachChild(model);

// With asset key
GltfModelKey key = new GltfModelKey("Models/character.gltf");
Spatial model = assetManager.loadModel(key);
```

### Custom Material Adapter

```java
GltfModelKey key = new GltfModelKey("Models/character.gltf");

// Register custom adapter for metallic-roughness materials
key.registerMaterialAdapter("pbrMetallicRoughness", new MyCustomPBRAdapter());

Spatial model = assetManager.loadModel(key);
```

### Custom Extension

```java
public class MyExtensionLoader implements ExtensionLoader {
    @Override
    public Object handleExtension(GltfLoader loader, String parentName,
                                 JsonElement parent, JsonElement extension,
                                 Object input) throws IOException {
        if (input instanceof Node) {
            Node node = (Node) input;
            // Read custom data from extension
            String customValue = GltfUtils.getAsString(
                extension.getAsJsonObject(), "myCustomProperty");
            node.setUserData("customProperty", customValue);
        }
        return input;
    }
}

GltfModelKey key = new GltfModelKey("Models/character.gltf");
key.registerExtensionLoader("MY_custom_extension", new MyExtensionLoader());
Spatial model = assetManager.loadModel(key);
```

### Custom Extras Handler

```java
public class MyExtrasLoader implements ExtrasLoader {
    @Override
    public Object handleExtras(GltfLoader loader, String parentName,
                              JsonElement parent, JsonElement extras,
                              Object input) {
        if (input instanceof Spatial && extras.isJsonObject()) {
            Spatial spatial = (Spatial) input;
            JsonObject obj = extras.getAsJsonObject();
            // Process custom extras
            if (obj.has("gameplayTag")) {
                spatial.setUserData("tag", obj.get("gameplayTag").getAsString());
            }
        }
        return input;
    }
}

GltfModelKey key = new GltfModelKey("Models/character.gltf");
key.setExtrasLoader(new MyExtrasLoader());
Spatial model = assetManager.loadModel(key);
```

Sources: [jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java:228-260](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java:60-117]()

---

# Page: Other Asset Formats

# Other Asset Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/j3o-scan.yml
- jme3-android/src/main/java/com/jme3/renderer/android/RendererUtil.java
- jme3-core/src/main/java/com/jme3/export/FormatVersion.java
- jme3-core/src/main/java/com/jme3/export/JmeExporter.java
- jme3-core/src/main/java/com/jme3/export/SavableClassFilter.java
- jme3-core/src/main/java/com/jme3/export/SavableClassUtil.java
- jme3-core/src/main/java/com/jme3/scene/UserData.java
- jme3-core/src/main/java/com/jme3/util/LittleEndien.java
- jme3-core/src/plugins/java/com/jme3/audio/plugins/WAVLoader.java
- jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java
- jme3-core/src/plugins/java/com/jme3/export/binary/BinaryImporter.java
- jme3-core/src/plugins/java/com/jme3/export/binary/BinaryInputCapsule.java
- jme3-core/src/plugins/java/com/jme3/export/binary/ByteUtils.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/DXGIFormat.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/DXTFlipper.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/ETCFlipper.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/PFMLoader.java
- jme3-core/src/plugins/java/com/jme3/texture/plugins/ktx/KTXLoader.java
- jme3-desktop/build.gradle
- jme3-desktop/src/main/java/com/jme3/cursors/plugins/CursorLoader.java
- jme3-desktop/src/main/java/com/jme3/system/J3OScanner.java
- jme3-desktop/src/main/resources/com/jme3/system/j3o-baseline.txt
- jme3-examples/src/main/java/jme3test/effect/TestParticleExportingCloning.java
- jme3-examples/src/main/java/jme3test/export/TestIssue2068.java
- jme3-examples/src/main/java/jme3test/export/TestOgreConvert.java
- jme3-examples/src/main/java/jme3test/gui/TestBitmapFontLayout.java
- jme3-examples/src/main/java/jme3test/model/anim/TestModelExportingCloning.java
- jme3-examples/src/main/java/jme3test/texture/dds/TestLoadDds.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/AnimationList.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/ContentTextureKey.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/ContentTextureLocator.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxDeprecationWarnings.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneKey.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java
- jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneWithAnimationLoader.java
- jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SceneLoader.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SceneMaterialLoader.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java
- jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/matext/MaterialExtension.java
- jme3-plugins/src/test/java/com/jme3/export/InputOutputCapsuleTest.java
- jme3-plugins/src/test/java/com/jme3/texture/plugins/StbImageLoaderTest.java
- jme3-plugins/src/xml/java/com/jme3/export/xml/DOMInputCapsule.java
- jme3-plugins/src/xml/java/com/jme3/export/xml/DOMOutputCapsule.java
- jme3-plugins/src/xml/java/com/jme3/export/xml/DOMSerializer.java
- jme3-plugins/src/xml/java/com/jme3/export/xml/XMLExporter.java
- jme3-plugins/src/xml/java/com/jme3/export/xml/XMLImporter.java
- jme3-plugins/src/xml/java/com/jme3/export/xml/XMLUtils.java
- jme3-plugins/src/xml/java/com/jme3/util/xml/SecureXmlFactory.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/texture/TestSingleChannelTexture.java
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.texture.TestSingleChannelTexture.testSingleChannelTexture_f1.png
- jme3-testdata/src/main/resources/Textures/dds/Monkey_PNG_BC1_12.DDS
- jme3-testdata/src/main/resources/Textures/dds/Monkey_PNG_BC2_11.DDS
- jme3-testdata/src/main/resources/Textures/singleChannel/R16.png
- jme3-testdata/src/main/resources/Textures/singleChannel/R8.png

</details>



This page details the various asset formats supported by jMonkeyEngine beyond glTF, covering their loaders, internal representations, and specific use cases. This includes legacy 3D model formats like Ogre3D XML and FBX, various texture formats (DDS, KTX, TGA, HDR), audio formats (WAV, OGG), and jMonkeyEngine's native binary serialization format, J3O. We will also discuss the `BinaryExporter`/`BinaryImporter` for J3O files, the `J3OScanner` for security, and the XML export system.

## Ogre3D Mesh and Skeleton XML

jMonkeyEngine provides loaders for Ogre3D's XML-based mesh and skeleton formats. These formats were historically popular for game asset pipelines.

### Ogre3D Mesh Loading

The `MeshLoader` class [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:64-64]() is responsible for parsing Ogre3D `.mesh.xml` files. It extends `DefaultHandler` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:64-64]() from SAX, processing the XML document element by element.

The loading process involves:
1.  **Initialization**: When `startDocument()` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:111-111]() is called, internal data structures like `geoms`, `lodLevels`, and buffers (`sb`, `ib`, `fb`, `vb`) are cleared and reset.
2.  **Element Parsing**: The `startElement()` method [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:220-220]() handles different XML tags:
    *   `<sharedgeometry>`: If present, this defines vertex data shared across multiple submeshes. The loader creates a `sharedMesh` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:98-98]() to store this data.
    *   `<vertexbuffer>`: Reads vertex attributes such as positions, normals, texture coordinates, and colors. It allocates `FloatBuffer`s (`fb`) and `VertexBuffer`s (`vb`) for these attributes.
    *   `<geometry>`: Defines vertex data for a specific submesh.
    *   `<submesh>`: Represents a part of the mesh, often associated with a material. It creates a `Geometry` object [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:89-89]() and sets its `Mesh` and material.
    *   `<faces>`: Reads index data for triangles, lines, or points. It determines if `ShortBuffer` (`sb`) or `IntBuffer` (`ib`) is needed based on `usesBigIndices` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:95-95()].
    *   `<boneassignments>`: Links vertices to bones for skeletal animation.
3.  **Material Application**: The `applyMaterial()` method [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:206-206]() attempts to load a `.j3m` material if specified, or uses a placeholder.
4.  **Animation Data**: If the mesh contains skeletal animation, `AnimData` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:105-105]() is populated.
5.  **Scene Graph Construction**: The `load()` method [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:300-300()] ultimately returns a `Node` containing the loaded geometries.

```mermaid
graph TD
    A[AssetManager.loadModel(OgreMeshKey)] --> B{MeshLoader.load(AssetInfo)};
    B --> C[SAXParserFactory.newSAXParser().parse(InputStream, MeshLoader)];
    C --> D{MeshLoader.startDocument()};
    D --> E{MeshLoader.startElement(qName, attribs)};
    E -- "qName = 'sharedgeometry'" --> F[Create sharedMesh];
    E -- "qName = 'vertexbuffer'" --> G[Read vertex data (positions, normals, UVs)];
    E -- "qName = 'submesh'" --> H[Create Geometry, assign Mesh];
    E -- "qName = 'faces'" --> I[Read index data (triangles, lines, points)];
    E -- "qName = 'boneassignments'" --> J[Link vertices to bones];
    E --> K{MeshLoader.endElement(qName)};
    K -- "qName = 'submesh'" --> L[Apply Material to Geometry];
    K -- "qName = 'mesh'" --> M[Finalize Mesh and AnimData];
    M --> N[Return Node containing Geometries];
```
**Ogre3D Mesh Loading Process**
Sources: [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:64-64](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:111-111](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:220-220](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:98-98](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:89-89](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:95-95](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:206-206](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:105-105](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/MeshLoader.java:300-300]()

### Ogre3D Skeleton Loading

The `SkeletonLoader` class [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:51-51]() handles `.skeleton.xml` files, which define the bone hierarchy and animations. It also extends `DefaultHandler`.

Key aspects of skeleton loading:
1.  **Bone Definition**: The `<bone>` tag [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:105-112]() defines individual `Joint` objects, storing their name, ID, and local transform (position, rotation, scale). These are stored in `indexToJoint` and `nameToJoint` maps.
2.  **Bone Hierarchy**: The `<boneparent>` tag [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:98-104]() establishes parent-child relationships between bones, building the `Armature` structure.
3.  **Animations**:
    *   `<animation>`: Defines an `AnimClip` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:120-122]() with a name.
    *   `<tracks>`: Contains multiple `<track>` elements.
    *   `<track>`: Associates an animation track with a specific bone (`joint`). A `TransformTrack` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:93-96]() is created.
    *   `<keyframes>`: Contains `<keyframe>` elements, each defining a `time`, `position`, `rotation`, and `scale` for the bone at that specific point in the animation.
4.  **Armature Creation**: After parsing, an `Armature` [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:157-160]() is constructed from the root joints.
5.  **Animation Conversion**: The loaded `AnimClip`s are converted into jMonkeyEngine's `Animation` objects.

Sources: [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:51-51](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:105-112](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:98-104](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:120-122](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:93-96](), [jme3-plugins/src/ogre/java/com/jme3/scene/plugins/ogre/SkeletonLoader.java:157-160]()

## FBX Scenes

jMonkeyEngine includes an FBX loader, though it is officially deprecated in favor of glTF. The `FbxLoader` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:79-79]() and `SceneLoader` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:53-53]() classes handle the parsing and conversion of FBX files into jMonkeyEngine scene graphs.

The FBX loading process is complex due to the FBX format's versatility and proprietary nature.
1.  **File Reading**: `FbxReader.readFBX()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:157-157]() parses the binary or ASCII FBX file into a tree of `FbxElement` objects.
2.  **Global Settings**: `loadGlobalSettings()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:143-165]() extracts scene-wide properties like unit scale, animation frame rate, and coordinate system axes.
3.  **Object Loading**: `loadObjects()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:168-168]() iterates through FBX elements, creating corresponding `FbxObject` instances (e.g., `FbxMesh`, `FbxMaterial`, `FbxNode`, `FbxAnimCurve`). These are stored in various maps within the `SceneLoader` (e.g., `allObjects`, `modelMap`, `geomMap`).
4.  **Connections**: `loadConnections()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:135-137]() resolves relationships between objects (e.g., a mesh being connected to a node, a material to a mesh, or an animation curve to a property).
5.  **Bind Poses**: `applyBindPoses()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:121-121]() uses `FbxBindPose` data to compute the initial world transforms of bones.
6.  **World Transforms**: `updateWorldTransforms()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:124-124]() calculates the world transformations for all nodes.
7.  **Skeleton Construction**: `constructSkeletons()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:128-128]() builds jMonkeyEngine `Skeleton` objects from the FBX bone hierarchy.
8.  **Scene Graph Construction**: `constructSceneGraph()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:132-132]() converts `FbxNode`s and `FbxMesh`es into jMonkeyEngine `Node`s and `Geometry` objects, applying materials and `SkeletonControl`s.
9.  **Animation Conversion**: `constructAnimations()` [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:135-135]() converts FBX animation data (`FbxAnimStack`, `FbxAnimLayer`, `FbxAnimCurveNode`) into jMonkeyEngine `Animation` and `AnimControl` objects.

```mermaid
graph TD
    A[AssetManager.loadModel(ModelKey)] --> B{FbxLoader.load(AssetInfo)};
    B --> C[FbxReader.readFBX(InputStream)];
    C --> D[Parse FbxElements];
    D -- "GlobalSettings" --> E[Load FbxGlobalSettings];
    D -- "Objects" --> F[Load FbxObject instances (Mesh, Material, Node, AnimCurve)];
    D -- "Connections" --> G[Connect FbxObjects based on relationships];
    G --> H[Apply FbxBindPose to bones];
    H --> I[Compute world transforms for all FbxNodes];
    I --> J[Construct jME3 Skeletons];
    J --> K[Construct jME3 Scene Graph (Nodes, Geometries, Materials, SkeletonControls)];
    K --> L[Construct jME3 Animations and AnimControls];
    L --> M[Return jME3 Spatial (Node)];
```
**FBX Loading Pipeline**
Sources: [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:79-79](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:53-53](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:157-157](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:143-165](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:168-168](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/SceneLoader.java:135-137](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:121-121](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:124-124](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:128-128](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:132-132](), [jme3-plugins/src/fbx/java/com/jme3/scene/plugins/fbx/FbxLoader.java:135-135]()

## Texture Formats

jMonkeyEngine supports a variety of texture formats, each with its own loader.

### DDS (DirectDraw Surface)

The `DDSLoader` class [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:62-62]() loads DDS files, which are commonly used for compressed textures (DXT1, DXT3, DXT5) and cubemaps.

The loading process involves:
1.  **Header Reading**: `loadHeader()` [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:127-127]() reads the DDS header to determine image dimensions (`width`, `height`, `depth`), mipmap count (`mipMapCount`), pixel format (`pixelFormat`), and flags (e.g., `DDSCAPS2_CUBEMAP` for cubemaps, `DX10DIM_TEXTURE3D` for 3D textures). It handles both legacy DDS and DX10 extended headers.
2.  **Pixel Format Mapping**: The loader maps DDS-specific pixel formats (e.g., `PF_DXT1`, `PF_DXT5`, `DXGI_FORMAT_R8G8B8A8_UNORM`) to jMonkeyEngine's `Image.Format` enum [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:168-400]().
3.  **Data Reading**: `readData()` [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:133-133]() reads the raw image data, including all mipmap levels, into `ByteBuffer`s.
4.  **Y-Flip**: If `TextureKey.isFlipY()` is true, `DXTFlipper.flipDXT()` [jme3-core/src/plugins/java/com/jme3/texture/plugins/DXTFlipper.java:207-207]() is used to vertically flip DXT-compressed data.
5.  **Image Creation**: Finally, an `Image` object [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:134-134]() is created with the extracted format, dimensions, and data.

Sources: [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:62-62](), [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:127-127](), [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:168-400](), [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:133-133](), [jme3-core/src/plugins/java/com/jme3/texture/plugins/DXTFlipper.java:207-207](), [jme3-core/src/plugins/java/com/jme3/texture/plugins/DDSLoader.java:134-134]()

### KTX (Khronos Texture)

The `KTXLoader` class [jme3-core/src/plugins/java/com/jme3/texture/plugins/ktx/KTXLoader.java:57-57]() loads KTX files, another container format for textures, often used for OpenGL ES. It supports various internal formats, including compressed ones like ETC.

The loader reads the KTX header, determines the OpenGL internal format, and extracts the image data and mipmaps. It then maps the OpenGL format to jMonkeyEngine's `Image.Format`.

Sources: [jme3-core/src/plugins/java/com/jme3/texture/plugins/ktx/KTXLoader.java:57-57]()

### TGA (Truevision Targa)

TGA files are loaded by the `TGALoader` class. This loader supports various TGA image types (uncompressed, RLE compressed, grayscale, color-mapped) and bit depths. It reads the header, decompresses RLE data if necessary, and converts the pixel data into a `ByteBuffer` suitable for jMonkeyEngine's `Image` class.

### HDR (High Dynamic Range)

The `PFMLoader` class [jme3-core/src/plugins/java/com/jme3/texture/plugins/PFMLoader.java:49-49]() loads PFM (Portable FloatMap) files, which are a simple format for storing HDR images. It reads the header to determine width, height, and number of channels, then parses the floating-point pixel data.

### Other Image Formats (PNG, JPEG, BMP, GIF)

The `StbImageLoader` class [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:22-22]() leverages the `stb_image` native library to load common image formats like PNG, JPEG, BMP, GIF, and others.

Key features:
*   **Unified Loading**: It provides a single interface to load multiple formats.
*   **Y-Flip Support**: It can flip images vertically during loading if `TextureKey.isFlipY()` [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:87-87]() is true.
*   **Format Selection**: `selectFormat()` [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:94-122]() maps the decoded image's channels and bit-depth (8-bit, 16-bit, float) to an appropriate `Image.Format`.
*   **Data Conversion**: `convertImageData()` [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:124-151]() handles conversion of the raw image data from `stb_image` into a `ByteBuffer` for jMonkeyEngine, including converting 16-bit or float data to half-float if necessary.

Sources: [jme3-core/src/plugins/java/com/jme3/texture/plugins/PFMLoader.java:49-49](), [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:22-22](), [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:87-87](), [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:94-122](), [jme3-plugins/src/main/java/com/jme3/texture/plugins/StbImageLoader.java:124-151]()

## Audio Formats

jMonkeyEngine supports common audio formats for sound effects and music.

### WAV (Waveform Audio File Format)

The `WAVLoader` class [jme3-core/src/plugins/java/com/jme3/audio/plugins/WAVLoader.java:49-49]() loads WAV files. It parses the RIFF header, extracts audio properties like sample rate, bit depth, and number of channels, and reads the audio data into a `ByteBuffer`. It supports both PCM and ADPCM formats.

Sources: [jme3-core/src/plugins/java/com/jme3/audio/plugins/WAVLoader.java:49-49]()

### OGG (Ogg Vorbis)

OGG Vorbis audio is typically handled by the `OGGLoader` class (part of `jme3-jogg` module, not provided in this context). It uses the JOGG library to decode OGG streams, providing raw audio data to the engine. OGG is often preferred for music due to its good compression ratio.

## J3O Binary Serialization Format

J3O is jMonkeyEngine's native binary serialization format, designed for efficient storage and loading of engine objects (`Savable` instances).

### BinaryExporter

The `BinaryExporter` class [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java:125-125]() is responsible for writing `Savable` objects to a binary stream.

The J3O format structure is well-defined [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java:55-122]():
1.  **Signature and Version**: Starts with a magic number `0x4A4D4533` and a version `0x00000002`.
2.  **Class Table**: Contains metadata for all `Savable` classes referenced in the file. Each entry includes:
    *   `class alias`: A numeric ID for the class.
    *   `full class name`: The fully qualified Java class name (e.g., `com.jme3.math.Vector3f`).
    *   `number of fields`: Count of saved fields.
    *   `field alias`: Numeric ID for each field.
    *   `field type`: Type of data (e.g., `int`, `float`, `Savable`).
    *   `field name`: The tag used when saving the field.
3.  **Location Table**: Maps object IDs to their byte offsets within the capsule-data section.
4.  **Root ID**: The ID of the top-level `Savable` object.
5.  **Capsule-Data Section**: Contains the actual serialized data for each `Savable` object. Each object's data is stored in a `BinaryOutputCapsule` [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryOutputCapsule.java:49-49](), which writes primitive types and references to other `Savable` objects.

The `save()` method [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java:185-185]() orchestrates the serialization:
*   It traverses the object graph, identifying all unique `Savable` instances and their classes.
*   It builds the class table and location table.
*   It then writes the header, tables, and finally the serialized data for each object.

`SavableClassUtil.remapClass()` [jme3-core/src/main/java/com/jme3/export/SavableClassUtil.java:89-96]() handles class remappings for backward compatibility, allowing older J3O files to load even if class paths have changed.

Sources: [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java:125-125](), [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java:55-122](), [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryOutputCapsule.java:49-49](), [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryExporter.java:185-185](), [jme3-core/src/main/java/com/jme3/export/SavableClassUtil.java:89-96]()

### BinaryImporter

The `BinaryImporter` class [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryImporter.java:50-50]() reads J3O files and reconstructs the `Savable` objects.

The `load()` method [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryImporter.java:100-100]() performs the deserialization:
1.  **Header Reading**: Reads the signature and version to verify the file format.
2.  **Table Reading**: Reads the class table and location table to understand the file's structure and object layout.
3.  **Object Instantiation**: For each `Savable` object, it uses `SavableClassUtil.from  Name()` [jme3-core/src/main/java/com/jme3/export/SavableClassUtil.java:171-171]() to instantiate the correct class, potentially applying remappings.
4.  **Data Loading**: It then uses `BinaryInputCapsule` [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryInputCapsule.java:49-49]() to read the serialized data for each object, populating its fields.
5.  **Asset Manager**: The `AssetManager` is crucial for resolving references to other assets (e.g., textures, materials) that might be referenced within the J3O file.

Sources: [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryImporter.java:50-50](), [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryImporter.java:100-100](), [jme3-core/src/main/java/com/jme3/export/SavableClassUtil.java:171-171](), [jme3-core/src/plugins/java/com/jme3/export/binary/BinaryInputCapsule.java:49-49]()

### J3OScanner Security

The `J3OScanner` [jme3-desktop/src/main/java/com/jme3/system/J3OScanner.java:40-40]() is a security tool designed to prevent deserialization vulnerabilities in J3O files. It scans J3O files for potentially malicious classes that could be used for arbitrary code execution.

*   **Baseline File**: It uses a `j3o-baseline.txt` [jme3-desktop/src/main/resources/com/jme3/system/j3o-baseline.txt:1-1]() file, which lists allowed classes and their expected `SAVABLE_VERSION`s.
*   **Scanning Process**: The `scanJ3O()` method [jme3-desktop/src/main/java/com/jme3/system/J3OScanner.java:100-100]() reads the J3O file's class table and compares each class against the baseline.
*   **Whitelisting**: Only classes present in the baseline with matching versions are considered safe.
*   **CI Integration**: The `j3o-scan.yml` [jme3-desktop/src/main/resources/com/jme3/system/j3o-baseline.txt:1-1]() GitHub Actions workflow automatically runs the `scanJ3O` Gradle task [jme3-desktop/build.gradle:100-100]() on pull requests and pushes to `master`/`main` that modify J3O files or the scanner itself. This ensures that no new, unapproved classes are introduced into J3O assets.

```mermaid
graph TD
    A[J3O File] --> B{J3OScanner.scanJ3O()};
    B --> C[Read J3O Class Table];
    C --> D[Load j3o-baseline.txt];
    D --> E{For each class in J3O Class Table};
    E --> F{Is class in baseline?};
    F -- Yes --> G{Does SAVABLE_VERSION match?};
    G -- Yes --> H[Class is safe];
    G -- No --> I[Report Version Mismatch Error];
    F -- No --> J[Report Unknown Class Error];
    B --> K[Generate Scan Report];
```
**J3O Security Scanning Process**
Sources: [jme3-desktop/src/main/java/com/jme3/system/J3OScanner.java:40-40](), [jme3-desktop/src/main/resources/com/jme3/system/j3o-baseline.txt:1-1](), [jme3-desktop/src/main/java/com/jme3/system/J3OScanner.java:100-100](), [jme3-desktop/src/main/resources/com/jme3/system/j3o-baseline.txt:1-1](), [jme3-desktop/build.gradle:100-100]()

## XML Export System

jMonkeyEngine also supports an XML-based serialization system, primarily for debugging and human-readable inspection, though it's less efficient than J3O for runtime loading.

### XMLExporter

The `XMLExporter` class [jme3-plugins/src/xml/java/com/jme3/export/xml/XMLExporter.java:49-49]() writes `Savable` objects to an XML file. It uses `DOMOutputCapsule` [jme3-plugins/src/xml/java/com/jme3/export/xml/DOMOutputCapsule.java:49-49]() to represent the object's fields as XML elements and attributes.

### XMLImporter

The `XMLImporter` class [jme3-plugins/src/xml/java/com/jme3/export/xml/XMLImporter.java:49-49]() reads XML files and reconstructs `Savable` objects. It uses `DOMInputCapsule` [jme3-plugins/src/xml/java/com/jme3/export/xml/DOMInputCapsule.java:49-49]() to parse the XML structure and populate object fields. The `SecureXmlFactory` [jme3-plugins/src/xml/java/com/jme3/util/xml/SecureXmlFactory.java:49-49]() is used to create SAX parsers, mitigating XML external entity (XXE) vulnerabilities.

Sources: [jme3-plugins/src/xml/java/com/jme3/export/xml/XMLExporter.java:49-49](), [jme3-plugins/src/xml/java/com/jme3/export/xml/DOMOutputCapsule.java:49-49](), [jme3-plugins/src/xml/java/com/jme3/export/xml/XMLImporter.java:49-49](), [jme3-plugins/src/xml/java/com/jme3/export/xml/DOMInputCapsule.java:49-49](), [jme3-plugins/src/xml/java/com/jme3/util/xml/SecureXmlFactory.java:49-49]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/audio/AudioBuffer.java
- jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java
- jme3-core/src/main/java/com/jme3/audio/AudioStream.java
- jme3-core/src/main/java/com/jme3/audio/Listener.java
- jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java
- jme3-core/src/main/java/com/jme3/audio/openal/AL.java
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java
- jme3-core/src/main/java/com/jme3/audio/openal/ALC.java
- jme3-core/src/main/java/com/jme3/audio/openal/EFX.java
- jme3-core/src/main/java/com/jme3/ui/Picture.java
- jme3-examples/src/main/java/jme3test/animation/SubtitleTrack.java
- jme3-examples/src/main/java/jme3test/audio/TestAmbient.java
- jme3-examples/src/main/java/jme3test/audio/TestIssue1761.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicStreaming.java
- jme3-examples/src/main/java/jme3test/audio/TestReverb.java
- jme3-examples/src/main/java/jme3test/audio/TestWav.java
- jme3-examples/src/main/java/jme3test/bullet/BombControl.java
- jme3-examples/src/main/java/jme3test/bullet/TestPhysicsCharacter.java

</details>



jMonkeyEngine provides a robust audio system built upon OpenAL, offering features such as 3D positional audio, streaming, and various effects. This page gives a high-level overview of the audio architecture, including `AudioNode`s, the `Listener`, and the `ALAudioRenderer`. Detailed explanations of the OpenAL implementation and supported audio formats are covered in dedicated child pages.

## Core Audio Components

The audio system revolves around a few key components:
- **`AudioNode`**: A `Spatial` node that can play audio assets, supporting both positional and ambient sounds.
- **`Listener`**: Represents the player's ear in the 3D world, determining how sounds are perceived.
- **`ALAudioRenderer`**: The OpenAL backend responsible for managing audio sources, effects, and device interaction.

### AudioNode

The `AudioNode` [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:50-67]() is a `Node` subclass that allows attaching audio data to the scene graph. It can be configured as either positional or ambient. Positional audio nodes are affected by their location and velocity relative to the `Listener`, enabling 3D sound effects. Ambient audio nodes play in "headspace" and are not affected by their position [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:50-67](). `AudioNode`s can play either buffered audio (`AudioData.DataType.Buffer`) or streamed audio (`AudioData.DataType.Stream`) [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:140-146]().

For details on `AudioNode` and its properties, see [OpenAL Audio Renderer](#6.1).

Sources:
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java

### Listener

The `Listener` [jme3-core/src/main/java/com/jme3/audio/Listener.java:42-48]() represents the point of view from which all sounds are heard. Its position, velocity, and rotation in the 3D world directly influence spatial audio effects like panning and Doppler shift [jme3-core/src/main/java/com/jme3/audio/Listener.java:38-41](). The `AudioListenerState` [jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java:47-60]() automatically updates the `Listener`'s properties based on the application's `Camera`.

Sources:
- jme3-core/src/main/java/com/jme3/audio/Listener.java
- jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java

### Audio Renderer

The `ALAudioRenderer` [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:64-66]() is the primary interface for interacting with the OpenAL audio system. It manages audio sources, applies effects, and handles the low-level communication with the audio device. It supports features like EFX (Effects Extension) for advanced audio processing, including reverb and filters [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:99-101](). The renderer also manages a pool of OpenAL channels to play multiple sounds concurrently [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:86-89]().

For a deep dive into the `ALAudioRenderer` and its functionalities, see [OpenAL Audio Renderer](#6.1).

Sources:
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java

## Audio Streaming

jMonkeyEngine supports streaming audio, which is crucial for playing long audio tracks like background music without consuming excessive memory. The `AudioStream` class [jme3-core/src/main/java/com/jme3/audio/AudioStream.java:47-57]() handles reading audio data from an `InputStream` in chunks. This is particularly useful for formats like OGG Vorbis. When `streamCache` is enabled for an `AudioKey`, the stream becomes seekable, allowing features like looping and duration determination [jme3-core/src/main/java/com/jme3/audio/AudioStream.java:209-221]().

Title: Audio Streaming Process
```mermaid
graph TD
    A[AudioNode] --> B{AudioData.DataType.Stream?};
    B -- Yes --> C[AudioKey with stream=true];
    C --> D[AssetManager.loadAsset(AudioKey)];
    D --> E[AudioStream];
    E -- readSamples() --> F[ALAudioRenderer];
    F -- queue buffers --> G[OpenAL Source];
    G -- playback --> H[Speaker];
    E -- isSeekable() --> I{SeekableStream?};
    I -- Yes --> J[setTime() for seeking];
    J --> E;
```
Sources:
- jme3-core/src/main/java/com/jme3/audio/AudioStream.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java

## Audio Effects (EFX)

The audio system leverages OpenAL's EFX extension to provide advanced audio effects. These include:
- **Reverb**: Simulates environmental acoustics, such as a cavern or a closet [jme3-examples/src/main/java/jme3test/audio/TestReverb.java:74-80](). The `Environment` class defines various reverb presets [jme3-examples/src/main/java/jme3test/audio/TestReverb.java:87-88]().
- **Filters**: Such as `LowPassFilter` [jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java:47-58](), `HighPassFilter`, and `BandPassFilter`, which can be applied to individual `AudioNode`s or the global `Listener`.

Title: Audio Effects Integration
```mermaid
graph TD
    A[AudioNode] --> B{setReverbEnabled(true)};
    B --> C[setReverbFilter(Filter)];
    C --> D[ALAudioRenderer];
    D -- applies EFX --> E[OpenAL];
    F[Listener] --> D;
    D -- setEnvironment(Environment) --> E;
    E -- output --> G[Speaker];
```
Sources:
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java
- jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java
- jme3-examples/src/main/java/jme3test/audio/TestReverb.java

## Platform-Specific Audio Backends

jMonkeyEngine's audio system is designed to be cross-platform. The `ALAudioRenderer` [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:64-66]() acts as an abstraction layer over the underlying OpenAL implementation. It interacts with platform-specific OpenAL interfaces (`AL`, `ALC`, `EFX`) [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:109-123](), allowing the engine to run on various operating systems that support OpenAL. If OpenAL initialization fails, the audio system can be disabled gracefully [jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:131-137]().

For detailed information on the OpenAL implementation and its interfaces, see [OpenAL Audio Renderer](#6.1).

## Audio Formats and Plugins

jMonkeyEngine supports various audio formats through its asset loading system. Common formats like WAV are supported natively, while others like OGG Vorbis are handled via plugins. The `AudioKey` [jme3-core/src/main/java/com/jme3/audio/AudioNode.java:165-166]() is used to specify loading parameters, including whether to stream or buffer the audio.

For a comprehensive guide on supported audio formats, loading mechanisms, and the audio plugin architecture, see [Audio Formats and Plugins](#6.2).

Sources:
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java

---

# Page: OpenAL Audio Renderer

# OpenAL Audio Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/audio/AudioBuffer.java
- jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java
- jme3-core/src/main/java/com/jme3/audio/AudioNode.java
- jme3-core/src/main/java/com/jme3/audio/AudioStream.java
- jme3-core/src/main/java/com/jme3/audio/Listener.java
- jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java
- jme3-core/src/main/java/com/jme3/audio/openal/AL.java
- jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java
- jme3-core/src/main/java/com/jme3/audio/openal/ALC.java
- jme3-core/src/main/java/com/jme3/audio/openal/EFX.java
- jme3-core/src/main/java/com/jme3/ui/Picture.java
- jme3-examples/src/main/java/jme3test/animation/SubtitleTrack.java
- jme3-examples/src/main/java/jme3test/audio/TestAmbient.java
- jme3-examples/src/main/java/jme3test/audio/TestIssue1761.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicStreaming.java
- jme3-examples/src/main/java/jme3test/audio/TestReverb.java
- jme3-examples/src/main/java/jme3test/audio/TestWav.java
- jme3-examples/src/main/java/jme3test/bullet/BombControl.java
- jme3-examples/src/main/java/jme3test/bullet/TestPhysicsCharacter.java

</details>



The OpenAL Audio Renderer subsystem in jMonkeyEngine is a fundamental component responsible for handling audio playback, spatial audio, streaming, and audio effects through the OpenAL (Open Audio Library) API. This documentation covers the key classes and interfaces related to the `ALAudioRenderer`, `AudioNode`, `Listener`, `AudioStream`, `LowPassFilter`, EFX effects, and the low-level AL/ALC abstraction interfaces. The subsystem enables 3D positional audio with realistic environmental effects and manages the entire audio source lifecycle efficiently.

---

## 1. Overview and Purpose

The `ALAudioRenderer` class is the core backend implementation interfacing with OpenAL to manage sound playback on supported platforms. It provides the following features and capabilities:

- Playback of buffered and streamed audio sources.
- 3D spatial sound including positioning, velocity, orientation, and Doppler effect.
- Management of multiple audio channels (sound sources).
- Audio source lifecycle including play, pause, stop, and instance playback.
- Support for OpenAL Effects Extension (EFX) providing environmental effects like reverb.
- Filters such as low-pass filters to simulate audio environmental changes.
- Handling of audio listeners representing the user’s auditory point of view.

The audio scene is composed of `AudioNode` instances attached to the scene graph representing audio sources, and a `Listener` representing the player's auditory position and orientation.

---

## 2. ALAudioRenderer

### 2.1 Class Role and Initialization

`ALAudioRenderer` implements the `AudioRenderer` interface and runs as part of the audio subsystem. It wraps the low-level OpenAL functionality to manage audio buffers, sources, and effects. Created with OpenAL interfaces `AL`, `ALC`, and `EFX`, it initializes the audio device, queries capabilities, and configures audio channels.

Key initialization steps include:

- Creating and managing an OpenAL context via `ALC` interface.
- Enumerating available audio channels up to `MAX_NUM_CHANNELS` (typically 64).
- Creating OpenAL sound sources (channels) to be bound to `AudioNode`s.
- Detecting support for device pause/resume and disconnect extensions.
- Initializing optional EFX support for environmental audio effects.
- Maintaining an update thread dedicated to managing streaming audio buffers at ~50ms intervals.

```java
public ALAudioRenderer(AL al, ALC alc, EFX efx) {
    this.al = al;
    this.alc = alc;
    this.efx = efx;
}
```

The method `initOpenAL()` handles context creation, device querying, and capability checking for OpenAL features to adapt behavior accordingly.

### 2.2 Channel and Source Management

OpenAL channels correspond to native OpenAL source IDs used to play audio. The `ALAudioRenderer`:

- Manages an array of OpenAL source IDs (`channels`) and their associated `AudioSource` wrappers (`channelSources`).
- Keeps track of free channels and allocates the next available channel on demand.
- Prevents oversubscription above maximum supported channels with warnings.

### 2.3 Audio Playback and Streaming

The renderer provides methods to:

- Play audio buffers (fully loaded audio).
- Play streaming audio via `AudioStream` objects, handling buffer queuing and dequeuing on the OpenAL sources.
- Support audio source parameters such as pitch, volume, position, velocity, looping, and filters.
- Manage playback instances (`playSourceInstance`) allowing quick playback of the same sound multiple times without interference.

Playback internally involves:

- Binding an `AudioData` buffer or stream to an OpenAL source.
- Setting OpenAL source parameters like position and gain.
- Queuing buffers for streaming data continuously, expanding with multiple buffers for smooth audio.

### 2.4 Update Thread and Streaming Buffering

A dedicated Java thread runs continually to update streaming audio sources, feeding new audio data from the `AudioStream` input streams into OpenAL buffers to maintain uninterrupted playback.

The update rate is approximately every 50 milliseconds to balance performance and audio smoothness. The thread management ensures thread-safety when accessing OpenAL resources.

### 2.5 Environmental Effects (EFX)

If supported, the `ALAudioRenderer` enables the OpenAL Effects Extension (EFX), allowing:

- Creation and management of reverb effects using built-in presets or customized parameters.
- Applying reverb effects to audio sources for realistic environmental echo and filtering.
- Attaching effects to auxiliary effect slots on OpenAL sources.
- Applying filters like `LowPassFilter` as part of the effect chain.

---

## 3. AudioNode

### 3.1 Overview

`AudioNode` extends the scene graph `Node` class to represent an audio-emitting entity in the 3D world. It implements the `AudioSource` interface to integrate with `ALAudioRenderer`.

AudioNodes can be:

- **Positional (default)**: Their spatial location, velocity, and orientation affect how sounds are heard. Perfect for sound effects attached to objects.
- **Ambient**: Play audio "in the headspace" unaffected by position or velocity, allowing stereo playback.

### 3.2 Audio Data and Playback

`AudioNode` manages:

- The associated `AudioData` (buffered or streamed).
- Playback control methods such as `play()`, `pause()`, `stop()`.
- Looping and volume adjustments.
- 3D sound properties like maximum distance, reference distance, and Doppler settings.
- Directional audio cones to simulate audio directionality.

### 3.3 Reverb and Filters

`AudioNode` supports:

- Enabling reverb via `setReverbEnabled()`.
- Applying `Filter` instances such as `LowPassFilter` for environmental sound modifications.
- The reverb filter applied is sent to the renderer to update native effect objects accordingly.

### 3.4 Velocity Calculation

The node can automatically compute velocity based on translation changes between updates if `velocityFromTranslation` is enabled, affecting Doppler calculations.

---

## 4. Listener

The `Listener` class represents the audio listener's position and orientation—the user's point of hearing in the 3D audio environment.

### 4.1 Parameters

It manages:

- Location (3D vector).
- Velocity (used for Doppler effects).
- Orientation as a quaternion.
- Volume scaling.

### 4.2 Interaction with Renderer

The listener updates its parameters on the `ALAudioRenderer` through `setRenderer()`, and when position, rotation, velocity, or volume changes occur, the renderer is notified to update the native OpenAL listener state.

### 4.3 Updates from Camera

In typical usage, `Listener` parameters are synchronized with the camera in the scene via the `AudioListenerState` app state. This state queries the camera location and rotation each frame updating the listener accordingly.

---

## 5. AudioStream

`AudioStream` extends `AudioData` and represents audio that is streamed from an `InputStream` (like disk or network). It is for uncompressed, streaming audio data that is not fully loaded in memory.

### 5.1 Buffering and Reading

- Supports buffer reading from the stream with `readSamples(byte[], int, int)`.
- Maintains an internal EOF state.
- Supports seeking if the stream is `SeekableStream`.
- Manages multiple OpenAL buffer IDs for streaming.

### 5.2 Integration with Renderer

`ALAudioRenderer` reads data from the `AudioStream` input stream to fill OpenAL buffers on a streaming channel. The adaptive buffer queueing mechanism handles streaming smoothly.

---

## 6. LowPassFilter

`LowPassFilter` is a built-in audio filter that attenuates high frequencies, simulating effects like muffling or underwater acoustics.

### 6.1 Parameters

- `volume`: overall scaling of the filter’s output.
- `highFreqVolume`: scaling of high frequencies passed through (0.0–1.0).

### 6.2 Usage

Applied to `AudioNode`s or as part of the environmental effect chain, this filter alters sound before it is output.

---

## 7. OpenAL Abstraction Interfaces: AL, ALC, EFX

These interfaces abstract the native OpenAL API calls:

- `AL`: Core OpenAL functions for sources, buffers, playback.
- `ALC`: Context/device management functions.
- `EFX`: OpenAL Effects Extension functions.

The `ALAudioRenderer` is initialized with these interfaces to perform audio operations while abstracting platform-specific OpenAL bindings.

---

## 8. 3D Positional Audio and Source Lifecycle

### 8.1 Positioning and Orientation

Sound sources (`AudioNode`s) have position (`Vector3f`), velocity, and direction parameters that affect spatial audio calculations. The listener’s similar parameters influence how sound is perceived.

### 8.2 Lifecycle States

Audio sources track their playback state:

- `Playing`
- `Paused`
- `Stopped`

The renderer uses these states to update sound playback and recycling of channels.

---

## 9. Data Flow and Architectural Diagram

The following diagram illustrates the relationship and data flow from the conceptual audio system components to their implementation classes and interfaces.

```mermaid
graph TD
    NaturalAudio["Natural Language Audio System"]
    ALInterfaces["AL, ALC, EFX Interfaces"]
    Renderer["ALAudioRenderer"]
    SourceNode["AudioNode (AudioSource)"]
    ListenerNode["Listener"]
    StreamData["AudioStream"]
    FilterLib["LowPassFilter and other Filters"]
    EnvironmentFX["Environment (EFX Effects)"]

    NaturalAudio --> Renderer
    NaturalAudio --> SourceNode
    NaturalAudio --> ListenerNode
    NaturalAudio --> StreamData
    NaturalAudio --> FilterLib
    NaturalAudio --> EnvironmentFX

    Renderer -->|Uses| ALInterfaces
    Renderer -->|Manages Channels| SourceNode
    Renderer -->|Applies Effects/Filters| EnvironmentFX
    Renderer -->|Streams Data| StreamData
    SourceNode -->|Can be| StreamData
    SourceNode -->|Uses| FilterLib
    ListenerNode -->|Position & Orientation| Renderer
```

---

## 10. Component Class-Responsibility Mapping

```mermaid
classDiagram
    class ALAudioRenderer {
        +playSource(AudioSource)
        +stopSource(AudioSource)
        +playSourceInstance(AudioNode)
        +update()
        -initOpenAL()
        -initEfx()
        -channelSources: AudioSource[]
        -channels: int[]
    }

    class AudioNode {
        +play()
        +pause()
        +stop()
        +setReverbEnabled(boolean)
        +setAudioData(AudioData, AudioKey)
        -volume: float
        -positional: boolean
        -loop: boolean
    }

    class Listener {
        +setVolume(float)
        +setLocation(Vector3f)
        +setRotation(Quaternion)
        +setVelocity(Vector3f)
    }

    class AudioStream {
        +readSamples(byte[], int, int): int
        +close()
        -InputStream in
        -duration: float
    }

    class LowPassFilter {
        +setHighFreqVolume(float)
        +setVolume(float)
        -highFreqVolume: float
        -volume: float
    }

    class AL {
        <<interface>>
        +alGenSources(int)
        +alSourcePlay(int)
        +alSourceStop(int)
        +alListener3f(int, float, float, float)
        ...
    }

    class ALC {
        <<interface>>
        +createALC()
        +destroyALC()
        +alcGetString(int)
        +alcIsExtensionPresent(String): boolean
        ...
    }

    class EFX {
        <<interface>>
        +efxGenEffects(int)
        +efxEffecti(int, int, int)
        +efxGenAuxiliaryEffectSlots(int)
        +efxAuxiliaryEffectSloti(int, int, int)
        ...
    }

    ALAudioRenderer --> "uses" AL
    ALAudioRenderer --> "uses" ALC
    ALAudioRenderer --> "uses" EFX
    ALAudioRenderer --> "manages" AudioNode
    AudioNode --> "may use" AudioStream
    AudioNode --> "may have" LowPassFilter
    Listener --> "works with" ALAudioRenderer
```

---

## 11. Source Lifecycle Sequence

This simplified sequential flow shows key interactions when playing a sound source:

```mermaid
sequenceDiagram
    participant App as Application
    participant Node as AudioNode
    participant Renderer as ALAudioRenderer
    participant OpenAL as OpenAL (AL Interface)

    App->>Node: call play()
    Node->>Renderer: playSource(this)
    Renderer->>Renderer: findFreeChannel()
    Renderer->>OpenAL: alSourcei(source, AL_BUFFER, audioBuffer)
    Renderer->>OpenAL: alSourcePlay(source)
    Renderer-->>Node: update status to Playing
    loop StreamingAudio
      Renderer->>Stream: readSamples()
      Renderer->>OpenAL: alSourceQueueBuffers()
      Renderer->>OpenAL: alSourceUnqueueBuffers()
    end
    App->>Node: call stop()
    Node->>Renderer: stopSource(this)
    Renderer->>OpenAL: alSourceStop(source)
    Renderer-->>Node: update status to Stopped
```

---

## 12. Observations from Example Usage

- `AudioNode` can load either streamed or buffered audio via `AudioKey` and `AssetManager`.
- 3D audio effects and environmental reverb can be enabled by setting `setReverbEnabled(true)` and assigning `LowPassFilter` filters.
- `Listener` is typically updated each frame to match the camera's position and orientation via `AudioListenerState`.
- The renderer gracefully handles lack of channels by logging warnings and discarding instances that cannot play.

---

# Summary

jMonkeyEngine's OpenAL-based audio system provides rich audio playback capabilities with 3D spatialization, environmental effects, and streaming support. The `ALAudioRenderer` drives the low-level communication with OpenAL while managing audio resource lifecycles and an audio update thread. `AudioNode` combines audio data with scene graph positioning enabling immersive soundscapes, enhanced by `Listener` updates and per-source filters like `LowPassFilter`. The modular design with AL/ALC/EFX interfaces abstracts platform-specific detail, making the audio system both powerful and extensible.

---

## Sources

- `jme3-core/src/main/java/com/jme3/audio/openal/ALAudioRenderer.java:32-703`  
- `jme3-core/src/main/java/com/jme3/audio/AudioNode.java:32-257`  
- `jme3-core/src/main/java/com/jme3/audio/Listener.java:32-233`  
- `jme3-core/src/main/java/com/jme3/audio/AudioStream.java:32-227`  
- `jme3-core/src/main/java/com/jme3/audio/LowPassFilter.java:32-171`  
- `jme3-core/src/main/java/com/jme3/audio/openal/ALC.java:1-139`  
- `jme3-core/src/main/java/com/jme3/audio/openal/EFX.java` (implied usage)  
- `jme3-examples/src/main/java/jme3test/audio/TestReverb.java`  
- `jme3-examples/src/main/java/jme3test/audio/TestAmbient.java`  
- `jme3-examples/src/main/java/jme3test/audio/TestWav.java`  
- `jme3-core/src/main/java/com/jme3/audio/AudioListenerState.java`

---

# Page: Audio Formats and Plugins

# Audio Formats and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/texture/plugins/AndroidBufferImageLoader.java
- jme3-android/src/main/resources/com/jme3/asset/Android.cfg
- jme3-core/src/main/java/com/jme3/collision/bih/BIHTriangle.java
- jme3-core/src/main/java/com/jme3/font/StringBlock.java
- jme3-core/src/main/java/com/jme3/shadow/EdgeFilteringMode.java
- jme3-core/src/main/resources/Common/ShaderLib/Shadows.glsllib
- jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg
- jme3-core/src/main/resources/com/jme3/asset/General.cfg
- jme3-examples/src/main/java/jme3test/bullet/TestRagDoll.java
- jme3-examples/src/main/java/jme3test/light/TestShadowsPerf.java
- jme3-examples/src/main/java/jme3test/stress/TestLodGeneration.java
- jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java
- jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java
- jme3-plugins/build.gradle
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TextureWebpExtensionLoader.java
- jme3-plugins/src/main/java/com/jme3/texture/plugins/WebpImageLoader.java
- jme3-terrain/src/main/java/com/jme3/terrain/heightmap/RawHeightMap.java

</details>



This page details the audio format support within jMonkeyEngine, focusing on OGG Vorbis and WAV files. It covers the specific loaders responsible for these formats, their implementation details, and how the audio plugin architecture integrates them into the engine's asset management system.

## Audio Format Support

jMonkeyEngine provides built-in support for common audio formats, primarily WAV and OGG Vorbis. These formats are handled by dedicated asset loaders that convert the raw audio data into a format usable by the engine's OpenAL audio renderer.

### WAV Loading

WAV (Waveform Audio File Format) is a standard audio file format for storing uncompressed audio data. jMonkeyEngine supports WAV files through the `WAVLoader` class. This loader is registered by default in the `General.cfg` asset configuration file.

The `WAVLoader` is responsible for parsing the WAV file header and extracting the audio data. It then converts this data into a `AudioBuffer` or `AudioStream` object, depending on whether the audio is intended for static playback or streaming.

Sources:
* [jme3-core/src/main/resources/com/jme3/asset/General.cfg:5-5]()

### OGG Vorbis Loading

OGG Vorbis is a free and open-source lossy audio compression format. jMonkeyEngine supports OGG Vorbis files via the `jme3-jogg` module, which provides the `OGGLoader` class. This loader leverages the `de.jarnbjo.ogg` and `de.jarnbjo.vorbis` libraries for OGG and Vorbis decoding.

The `OGGLoader` can load OGG files into either an `AudioBuffer` for short, non-streaming sounds, or an `AudioStream` for longer, streaming audio. For streaming OGG files, it utilizes a `CachedOggStream` to efficiently manage the audio data.

#### `OGGLoader` Implementation Details

The `OGGLoader` class implements the `AssetLoader` interface [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:53-53](). Its `load` method handles the parsing of OGG Vorbis files.

The loading process involves:
1.  **Opening the OGG stream**: An `InputStream` from the `AssetInfo` is used to create a `PhysicalOggStream`. If the audio is streaming, a `CachedOggStream` is used, which reads and caches all OGG pages from the input stream [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:179-180]().
2.  **Initializing Vorbis stream**: A `VorbisStream` is created from the `LogicalOggStream` to handle Vorbis decoding [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:181-181]().
3.  **Extracting audio information**: The `IdentificationHeader` provides details like sample rate, channels, and bit depth [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:62-62]().
4.  **Reading audio data**:
    *   For non-streaming audio, the entire audio data is read into a `ByteArrayOutputStream` and then converted to a `ByteBuffer` for an `AudioBuffer` [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:200-206]().
    *   For streaming audio, a `SeekableJOggInputStream` (or `JOggInputStream`) is created, which wraps the `VorbisStream` and allows for on-demand reading of PCM data [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:210-211](). This `InputStream` is then used to construct an `AudioStream`.
5.  **Byte Swapping**: The `swapBytes` method is called to convert the audio data from little-endian (as produced by Vorbis) to big-endian if necessary, ensuring compatibility with OpenAL [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:300-300]().

#### `CachedOggStream`

The `CachedOggStream` class [jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java:52-52]() is a crucial component for streaming OGG Vorbis audio. Unlike `UncachedOggStream`, it reads and caches all OGG pages from the input stream during initialization [jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java:70-73](). This allows for efficient seeking within the stream, which is essential for looping streaming audio.

When `setTime(0)` is called on a `SeekableJOggInputStream` (which wraps a `CachedOggStream`), the `reloadLogicalOggStream()` method is invoked [jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java:110-121](). This method reconstructs the `LogicalOggStream` and `VorbisStream` from the cached pages, effectively resetting the stream to the beginning without re-reading the entire file from disk.

```mermaid
graph TD
    A[AssetManager.loadAudio(AudioKey)] --> B{AudioKey.isStream()?}
    B -- Yes --> C[OGGLoader.load(AssetInfo)]
    C --> D[new CachedOggStream(InputStream)]
    D -- Reads all OGG pages --> E[oggPages: IntMap<OggPage>]
    E --> F[new LogicalOggStreamImpl(CachedOggStream)]
    F --> G[new VorbisStream(LogicalOggStream)]
    G --> H[new SeekableJOggInputStream(CachedOggStream, LogicalOggStream, VorbisStream)]
    H --> I[new AudioStream(SeekableJOggInputStream)]
    B -- No --> J[OGGLoader.load(AssetInfo)]
    J --> K[new UncachedOggStream(InputStream)]
    K --> L[new LogicalOggStreamImpl(UncachedOggStream)]
    L --> M[new VorbisStream(LogicalOggStream)]
    M --> N[Read all PCM data into ByteBuffer]
    N --> O[new AudioBuffer(ByteBuffer)]

    subgraph OGGLoader Internal Flow
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
        O
    end
```
Title: OGG Audio Loading Flow
Sources:
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:53-53]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:179-181]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:62-62]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:200-206]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:210-211]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/OGGLoader.java:300-300]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java:52-52]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java:70-73]()
* [jme3-jogg/src/main/java/com/jme3/audio/plugins/CachedOggStream.java:110-121]()

## Audio Plugin Architecture

jMonkeyEngine uses a plugin-based architecture for loading various asset types, including audio. This system is configured through `.cfg` files, which define which `AssetLoader` classes are responsible for specific file extensions.

### Asset Configuration Files

The core of the asset loading system is defined in configuration files located in `src/main/resources/com/jme3/asset/`.

*   **`General.cfg`**: This file [jme3-core/src/main/resources/com/jme3/asset/General.cfg]() defines generic locators and loaders that are supported across all platforms.
    *   `LOADER com.jme3.audio.plugins.WAVLoader : wav` [jme3-core/src/main/resources/com/jme3/asset/General.cfg:5-5]() registers the `WAVLoader` for `.wav` files.
    *   `LOADER com.jme3.audio.plugins.OGGLoader : ogg` [jme3-core/src/main/resources/com/jme3/asset/General.cfg:25-25]() registers the `OGGLoader` for `.ogg` files.

*   **Platform-specific configurations**: Files like `Desktop.cfg` [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg]() and `Android.cfg` [jme3-android/src/main/resources/com/jme3/asset/Android.cfg]() include `General.cfg` and then add platform-specific loaders. For audio, the `General.cfg` already covers the main formats, so no additional audio loaders are typically defined here.

```mermaid
graph TD
    A[AssetManager] --> B{Request for "sound.ogg"}
    B --> C[AssetKey("sound.ogg")]
    C --> D[AssetManager.getLoader(AssetKey)]
    D --> E[AssetConfig.loadAssetConfig(General.cfg)]
    E --> F[AssetConfig.loadAssetConfig(Desktop.cfg)]
    F --> G[AssetConfig.loadAssetConfig(Android.cfg)]
    G --> H{Lookup loader for "ogg" extension}
    H --> I[OGGLoader.class]
    I --> J[AssetManager.loadAsset(AssetInfo)]
    J --> K[OGGLoader.load(AssetInfo)]
    K --> L[AudioData (AudioBuffer or AudioStream)]
```
Title: Audio Asset Loading Process
Sources:
* [jme3-core/src/main/resources/com/jme3/asset/General.cfg]()
* [jme3-core/src/main/resources/com/jme3/asset/General.cfg:5-5]()
* [jme3-core/src/main/resources/com/jme3/asset/General.cfg:25-25]()
* [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg]()
* [jme3-android/src/main/resources/com/jme3/asset/Android.cfg]()

This configuration system allows for flexible and extensible asset loading, where new audio formats can be supported by simply adding a new `LOADER` entry in a configuration file and providing the corresponding `AssetLoader` implementation.

Sources:
* [jme3-core/src/main/resources/com/jme3/asset/General.cfg:1-26]()
* [jme3-core/src/main/resources/com/jme3/asset/Desktop.cfg:1-5]()
* [jme3-android/src/main/resources/com/jme3/asset/Android.cfg:1-7]()

---

# Page: Physics (jBullet)

# Physics (jBullet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeCluster.java
- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickWall.java
- jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java
- jme3-examples/src/main/java/jme3test/bullet/TestHoveringTank.java
- jme3-examples/src/main/java/jme3test/bullet/TestIssue1120.java
- jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloInput.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloPhysics.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloTerrainCollision.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTest.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestAdvanced.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestAndroid.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestCollision.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestModifyHeight.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestReadWrite.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestTile.java
- jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionEvent.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/infos/RigidBodyMotionState.java
- jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java

</details>



jMonkeyEngine integrates the jBullet physics library to provide robust physics simulation capabilities. This system allows developers to add realistic physical behavior to objects within their 3D scenes, including rigid body dynamics, collision detection, and specialized physics objects like vehicles and characters. The core of the jBullet integration revolves around the `PhysicsSpace` class, which manages the physics world, and various `PhysicsCollisionObject` subclasses that represent physical entities.

This page provides a high-level overview of the jBullet physics system in jMonkeyEngine. For detailed information on specific components, refer to the linked child pages.

## Physics Architecture Overview

The jBullet physics system in jMonkeyEngine is built around the concept of a `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104](). This space is responsible for managing all physical objects, processing collisions, and advancing the physics simulation. It interacts with the jMonkeyEngine scene graph through `PhysicsControl` implementations, allowing visual scene elements to be synchronized with their physical counterparts.

The `BulletAppState` [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:36]() is typically used to integrate the `PhysicsSpace` into a jMonkeyEngine application's `AppState` management system, handling initialization, updates, and cleanup.

### Physics System Components

The jBullet physics system comprises several key components:

*   **`PhysicsSpace`**: The central class managing the physics world.
*   **`BulletAppState`**: An `AppState` for easy integration of physics into an application.
*   **`PhysicsCollisionObject`**: The base class for all physical objects in the `PhysicsSpace`.
*   **Rigid Bodies**: Objects that respond to forces and collisions, represented by `PhysicsRigidBody` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:79]().
*   **Collision Shapes**: Define the geometric form of physical objects for collision detection.
*   **Special Physics Objects**: Such as `PhysicsVehicle` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:80]() for car-like behavior, `PhysicsCharacter` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78]() for player movement, and `PhysicsGhostObject` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78]() for trigger zones.
*   **Joints/Constraints**: Connect multiple rigid bodies, like `SixDofJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java]().

```mermaid
graph TD
    A[jMonkeyEngine Application] --> B(BulletAppState)
    B --> C(PhysicsSpace)
    C --> D{Physics Objects}
    D --> D1[PhysicsRigidBody]
    D --> D2[PhysicsVehicle]
    D --> D3[PhysicsCharacter]
    D --> D4[PhysicsGhostObject]
    D1 --> E[CollisionShape]
    D2 --> E
    D3 --> E
    D4 --> E
    D1 --> F[PhysicsJoint]
    D2 --> F
    D3 --> F
    D4 --> F
    C --> G[PhysicsTickListener]
    C --> H[PhysicsCollisionListener]
    C --> I[PhysicsCollisionGroupListener]
```
Sources: [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104](), [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:36](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:79](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:80](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78](), [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java]()

## Physics Space and Rigid Bodies

The `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104]() is the core of the jBullet integration. It manages the physics simulation, including collision detection and response, and the movement of rigid bodies. You typically initialize it via `BulletAppState` [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:36]().

`PhysicsRigidBody` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:79]() objects are the fundamental building blocks for physical interactions. They represent objects that have mass, velocity, and can collide with other objects. Their behavior is defined by their `CollisionShape` and properties like mass, friction, and restitution. The `RigidBodyControl` [jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java:39]() is a common way to attach physics to a `Spatial` in the scene graph.

For details on setting up the physics space, managing rigid bodies, collision shapes, and listening to physics events, see [Physics Space and Rigid Bodies](#7.1).

## Special Physics Objects

jMonkeyEngine's jBullet integration provides specialized physics objects for common game scenarios:

*   **`PhysicsVehicle`**: Simulates realistic vehicle dynamics, including wheel suspension, steering, and engine forces. This is demonstrated in `TestFancyCar.java` [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:56]().
*   **`PhysicsCharacter`**: Designed for player-controlled characters, offering features like step height, jumping, and gravity, as seen in `HelloCollision.java` [jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java:105]().
*   **`PhysicsGhostObject`**: Used for trigger zones or non-physical collision detection, where objects can pass through but still register collisions. An example is in `RollingTheMonkey.java` [jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java:43]().
*   **Joints/Constraints**: Allow multiple rigid bodies to be connected, simulating hinges, sliders, or other mechanical connections. `SixDofJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java]() is a versatile joint type.

The `DebugShapeFactory` [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java]() can be used to visualize the collision shapes of these objects, which is invaluable for debugging.

```mermaid
graph TD
    A[PhysicsSpace] --> B{Special Physics Objects}
    B --> B1["PhysicsVehicle (com.jme3.bullet.objects.PhysicsVehicle)"]
    B --> B2["PhysicsCharacter (com.jme3.bullet.objects.PhysicsCharacter)"]
    B --> B3["PhysicsGhostObject (com.jme3.bullet.objects.PhysicsGhostObject)"]
    B --> B4["PhysicsJoint (e.g., SixDofJoint)"]

    B1 -- "Simulates car physics" --> C1["VehicleControl (jme3test.bullet.TestFancyCar)"]
    B2 -- "Player movement" --> C2["CharacterControl (jme3test.helloworld.HelloCollision)"]
    B3 -- "Trigger zones" --> C3["GhostControl (jme3test.games.RollingTheMonkey)"]
    B4 -- "Connects rigid bodies" --> C4["RigidBodyControl (jme3test.bullet.TestBrickTower)"]

    style B1 fill:#f9f,stroke:#333,stroke-width:2px
    style B2 fill:#f9f,stroke:#333,stroke-width:2px
    style B3 fill:#f9f,stroke:#333,stroke-width:2px
    style B4 fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:80](), [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:56](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78](), [jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java:105](), [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java](), [jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java:43](), [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java](), [jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java:39](), [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java]()

For a comprehensive guide on using these specialized physics objects, refer to [Special Physics Objects](#7.2).

---

# Page: Physics Space and Rigid Bodies

# Physics Space and Rigid Bodies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickWall.java
- jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java
- jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloPhysics.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloTerrainCollision.java
- jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionEvent.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/infos/RigidBodyMotionState.java
- jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java

</details>



This page details the core components of jMonkeyEngine's jBullet physics integration, focusing on the `PhysicsSpace`, `BulletAppState`, `PhysicsCollisionObject`, rigid body motion states, collision shapes, and the physics tick listener interface. It also covers how physics objects are integrated into the scene graph using physics controls.

## PhysicsSpace

The `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104-104]() is the central component for managing all physics simulations in jMonkeyEngine. It acts as a wrapper around the jBullet `DiscreteDynamicsWorld` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:132-132](), providing an interface for adding, removing, and interacting with physics objects.

Key responsibilities of `PhysicsSpace` include:
*   **World Management**: It initializes and manages the jBullet `DiscreteDynamicsWorld`, which is responsible for the actual physics simulation. This includes setting up the broadphase, collision dispatcher, and constraint solver [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:133-137]().
*   **Object Registration**: It maintains collections of `PhysicsGhostObject` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:138-138](), `PhysicsCharacter` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:139-139](), `PhysicsRigidBody` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:140-140](), `PhysicsJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:141-141](), and `PhysicsVehicle` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:142-142]() instances, allowing them to participate in the simulation.
*   **Simulation Step**: The `update(float tpf)` method [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:400-400]() advances the physics simulation by a given time step (`tpf`). It can be configured to use a fixed or variable time step.
*   **Collision Detection**: It handles collision detection and dispatches `PhysicsCollisionEvent` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:154-154]() to registered listeners.
*   **Ray Casting and Sweeps**: Provides methods for performing ray tests (`rayTest`) [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:600-600]() and convex sweep tests (`sweepTest`) [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:640-640]() against the physics world.
*   **Tick Listeners**: Supports `PhysicsTickListener` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:150-150]() for pre- and post-physics step callbacks.

### Broadphase Types

`PhysicsSpace` supports different broadphase collision detection algorithms, which determine how potential collision pairs are identified. The available types are defined by the `BroadphaseType` enum [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:134-134]():
*   `DBVT`: Dynamic Bounding Volume Tree. This is the default and generally recommended for most scenarios [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:135-135]().
*   `AXIS_SWEEP_3`: Axis-aligned Bounding Box (AABB) sweep-and-prune algorithm. Requires defining the world's AABB.
*   `SIMPLE`: A basic broadphase, suitable for very few objects.

```mermaid
graph TD
    subgraph "jBullet Physics Integration"
        PhysicsSpace["PhysicsSpace (com.jme3.bullet.PhysicsSpace)"]
        DiscreteDynamicsWorld["DiscreteDynamicsWorld (com.bulletphysics.dynamics.DiscreteDynamicsWorld)"]
        BroadphaseInterface["BroadphaseInterface (com.bulletphysics.collision.broadphase.BroadphaseInterface)"]
        CollisionDispatcher["CollisionDispatcher (com.bulletphysics.collision.dispatch.CollisionDispatcher)"]
        ConstraintSolver["ConstraintSolver (com.bulletphysics.dynamics.constraintsolver.ConstraintSolver)"]
        DefaultCollisionConfiguration["DefaultCollisionConfiguration (com.bulletphysics.collision.dispatch.DefaultCollisionConfiguration)"]

        PhysicsSpace --> DiscreteDynamicsWorld
        DiscreteDynamicsWorld --> BroadphaseInterface
        DiscreteDynamicsWorld --> CollisionDispatcher
        DiscreteDynamicsWorld --> ConstraintSolver
        CollisionDispatcher --> DefaultCollisionConfiguration

        subgraph "Broadphase Types"
            BroadphaseType["BroadphaseType (enum)"]
            DBVT["DBVT (Dynamic Bounding Volume Tree)"]
            AXIS_SWEEP_3["AXIS_SWEEP_3 (Axis-aligned Bounding Box)"]
            SIMPLE["SIMPLE"]

            BroadphaseType --> DBVT
            BroadphaseType --> AXIS_SWEEP_3
            BroadphaseType --> SIMPLE
            BroadphaseInterface -- "Implemented by" --> DBVT
            BroadphaseInterface -- "Implemented by" --> AXIS_SWEEP_3
            BroadphaseInterface -- "Implemented by" --> SIMPLE
        end
    end
```
Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104-104]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:132-137]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:138-142]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:150-150]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:154-154]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:400-400]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:600-600]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:640-640]()

## BulletAppState

The `BulletAppState` [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:50-50]() is an `AppState` that integrates the `PhysicsSpace` into the jMonkeyEngine application lifecycle. It manages the creation, initialization, and updating of the physics world.

When `BulletAppState` is attached to the `AppStateManager`, it:
1.  Creates a `PhysicsSpace` instance [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:100-100]().
2.  Initializes the `PhysicsSpace` during `initialize()` [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:102-102]().
3.  Calls `PhysicsSpace.update()` during its own `update()` method, advancing the physics simulation [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:126-126]().
4.  Cleans up the `PhysicsSpace` when detached [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:136-136]().

`BulletAppState` also provides options for:
*   **Debugging**: Enabling physics debug visualization (`setDebugEnabled(true)`) [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:150-150]().
*   **Threading**: Configuring the physics simulation to run in parallel (`ThreadingType.PARALLEL`) or sequentially (`ThreadingType.SEQUENTIAL`) [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:160-160]().

```mermaid
graph TD
    A[Application] --> B[AppStateManager]
    B --> C[BulletAppState]
    C -- "getPhysicsSpace()" --> D[PhysicsSpace]
    C -- "update(tpf)" --> D
    D -- "add(PhysicsControl)" --> E[PhysicsControl]
    E -- "attach(Spatial)" --> F[Spatial]
    F -- "addControl(PhysicsControl)" --> E
```
Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:50-50]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:100-100]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:102-102]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:126-126]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:136-136]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:150-150]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/BulletAppState.java:160-160]()

## PhysicsCollisionObject

`PhysicsCollisionObject` [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:42-42]() is the abstract base class for all objects that can participate in the physics simulation. It encapsulates properties common to all physics entities, such as their `CollisionShape` and collision filtering settings.

Key properties and methods:
*   **CollisionShape**: Every `PhysicsCollisionObject` must have a `CollisionShape` [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:44-44]() which defines its physical bounds.
*   **Collision Groups**: Objects can be assigned to `collisionGroup` [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:62-62]() and `collisionGroupsMask` [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:63-63]() to control which other groups they collide with. This is a bitmask system, allowing for flexible collision filtering. Predefined groups like `COLLISION_GROUP_01` to `COLLISION_GROUP_16` are available [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:46-61]().
*   **User Object**: A generic `userObject` [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:144-144]() can be associated with the physics object, often used to link back to the `Spatial` it controls.

Subclasses of `PhysicsCollisionObject` include:
*   `PhysicsRigidBody`: For dynamic and static objects that respond to forces.
*   `PhysicsGhostObject`: For trigger volumes that detect collisions without physical response.
*   `PhysicsCharacter`: For kinematic character controllers.
*   `PhysicsVehicle`: For vehicle simulations.

Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:44-44]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:46-61]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:62-62]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:63-63]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java:144-144]()

## Rigid Body Motion States

`PhysicsRigidBody` objects have a `RigidBodyMotionState` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/infos/RigidBodyMotionState.java:42-42]() which acts as a bridge between the jBullet physics world and the jMonkeyEngine scene graph. It's responsible for synchronizing the position and rotation of the physics object with its corresponding `Spatial`.

The `RigidBodyMotionState` implements the jBullet `MotionState` interface. Its primary methods are:
*   `getWorldTransform(Transform worldTrans)`: Called by jBullet to get the initial transform of the rigid body.
*   `setWorldTransform(Transform worldTrans)`: Called by jBullet to update the rigid body's transform after a physics step. This method then updates the `Spatial`'s local translation and rotation.

This synchronization is crucial for rendering the physics objects correctly in the scene.

Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/objects/infos/RigidBodyMotionState.java:42-42]()

## Collision Shapes

`CollisionShape` [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CollisionShape.java:42-42]() defines the geometric bounds of a `PhysicsCollisionObject` for collision detection purposes. jBullet provides various primitive and complex shapes.

Common `CollisionShape` types include:
*   **BoxCollisionShape**: A simple box shape [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/BoxCollisionShape.java:42-42]().
*   **SphereCollisionShape**: A spherical shape [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/SphereCollisionShape.java:42-42]().
*   **CapsuleCollisionShape**: A capsule shape, often used for characters [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CapsuleCollisionShape.java:42-42]().
*   **ConeCollisionShape**: A cone shape [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java:42-42]().
*   **CylinderCollisionShape**: A cylinder shape [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CylinderCollisionShape.java:42-42]().
*   **MeshCollisionShape**: A shape derived from a `Mesh`, suitable for static, complex geometry like terrain [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/MeshCollisionShape.java:42-42]().
*   **HeightfieldCollisionShape**: Optimized for terrain heightmaps [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/HeightfieldCollisionShape.java:42-42]().
*   **CompoundCollisionShape**: Allows combining multiple `CollisionShape` instances into a single, more complex shape [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java:42-42](). This is useful for creating collision hulls for complex models.

The `CollisionShapeFactory` utility class [jme3-jbullet/src/main/java/com/jme3/bullet/util/CollisionShapeFactory.java:42-42]() provides convenient methods for creating collision shapes from `Spatial` objects, such as `createMeshShape()` [jme3-jbullet/src/main/java/com/jme3/bullet/util/CollisionShapeFactory.java:100-100]() and `createDynamicMeshShape()` [jme3-jbullet/src/main/java/com/jme3/bullet/util/CollisionShapeFactory.java:110-110]().

```mermaid
graph TD
    A[CollisionShape] --> B[BoxCollisionShape]
    A --> C[SphereCollisionShape]
    A --> D[CapsuleCollisionShape]
    A --> E[ConeCollisionShape]
    A --> F[CylinderCollisionShape]
    A --> G[MeshCollisionShape]
    A --> H[HeightfieldCollisionShape]
    A --> I[CompoundCollisionShape]

    subgraph "CollisionShapeFactory"
        J[createMeshShape(Spatial)] --> G
        K[createDynamicMeshShape(Spatial)] --> G
    end
```
Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/BoxCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/SphereCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CapsuleCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CylinderCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/MeshCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/HeightfieldCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/util/CollisionShapeFactory.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/util/CollisionShapeFactory.java:100-100]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/util/CollisionShapeFactory.java:110-110]()

## Physics Tick Listener Interface

The `PhysicsTickListener` interface [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsTickListener.java:42-42]() allows custom code to be executed immediately before and after the physics simulation step. This is useful for applying forces, updating game logic based on physics, or performing other time-sensitive operations.

The interface defines two methods:
*   `prePhysicsTick(PhysicsSpace space, float tpf)`: Called before the physics simulation step.
*   `physicsTick(PhysicsSpace space, float tpf)`: Called after the physics simulation step.

To use a tick listener, an object implementing this interface must be registered with the `PhysicsSpace` using `addTickListener()` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:300-300]().

Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsTickListener.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:300-300]()

## Physics Controls and Scene Graph Integration

Physics objects are integrated into the jMonkeyEngine scene graph using `PhysicsControl` [jme3-jbullet/src/main/java/com/jme3/bullet/control/PhysicsControl.java:42-42]() implementations. These controls attach to `Spatial` objects and manage the corresponding `PhysicsCollisionObject` in the `PhysicsSpace`.

The most common `PhysicsControl` is `RigidBodyControl` [jme3-jbullet/src/main/java/com/jme3/bullet/control/RigidBodyControl.java:42-42](), which links a `Spatial` to a `PhysicsRigidBody`.

Example of integrating a `RigidBodyControl`:
```java
// Create a Geometry for the floor
Box floorBox = new Box(10f, 0.1f, 5f);
Geometry floor = new Geometry("floor", floorBox);
floor.setMaterial(floor_mat);
floor.setLocalTranslation(0, -0.1f, 0);
this.rootNode.attachChild(floor);

// Create a RigidBodyControl for the floor with mass 0 (static)
RigidBodyControl floor_phy = new RigidBodyControl(0.0f);
floor.addControl(floor_phy);

// Add the physics control to the PhysicsSpace
bulletAppState.getPhysicsSpace().add(floor_phy);
```
[jme3-examples/src/main/java/jme3test/helloworld/HelloPhysics.java:153-162]()

When a `PhysicsControl` is added to a `Spatial` and then added to the `PhysicsSpace`:
1.  The `PhysicsControl` creates or uses a `PhysicsCollisionObject` (e.g., `PhysicsRigidBody`).
2.  The `PhysicsCollisionObject` is added to the `PhysicsSpace`.
3.  The `PhysicsControl` synchronizes the `Spatial`'s transform with the `PhysicsCollisionObject`'s transform during physics updates.

Other specialized physics controls include:
*   `VehicleControl`: For `PhysicsVehicle` objects [jme3-jbullet/src/main/java/com/jme3/bullet/control/VehicleControl.java:42-42]().
*   `CharacterControl`: For `PhysicsCharacter` objects [jme3-jbullet/src/main/java/com/jme3/bullet/control/CharacterControl.java:42-42]().
*   `GhostControl`: For `PhysicsGhostObject` objects [jme3-jbullet/src/main/java/com/jme3/bullet/control/GhostControl.java:42-42]().

Sources:
*   [jme3-jbullet/src/main/java/com/jme3/bullet/control/PhysicsControl.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/control/RigidBodyControl.java:42-42]()
*   [jme3-examples/src/main/java/jme3test/helloworld/HelloPhysics.java:153-162]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/control/VehicleControl.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/control/CharacterControl.java:42-42]()
*   [jme3-jbullet/src/main/java/com/jme3/bullet/control/GhostControl.java:42-42]()

---

# Page: Special Physics Objects

# Special Physics Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeCluster.java
- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickWall.java
- jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java
- jme3-examples/src/main/java/jme3test/bullet/TestHoveringTank.java
- jme3-examples/src/main/java/jme3test/bullet/TestIssue1120.java
- jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloInput.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloPhysics.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloTerrainCollision.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTest.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestAdvanced.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestAndroid.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestCollision.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestModifyHeight.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestReadWrite.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestTile.java
- jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionEvent.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/infos/RigidBodyMotionState.java
- jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java

</details>



This page details specialized physics objects available in jMonkeyEngine's jBullet integration. It covers `PhysicsVehicle` for realistic vehicle simulation, `PhysicsCharacter` for robust player movement, `PhysicsGhostObject` for trigger zones, and `SixDofJoint` for complex constraints. Additionally, it touches upon ragdoll physics and the `DebugShapeFactory` for visualizing collision shapes.

## PhysicsVehicle

The `PhysicsVehicle` class [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:62-62]() provides a simplified yet effective model for vehicle simulation, commonly used in commercial driving games. Instead of simulating each wheel and chassis as separate rigid bodies connected by constraints, it treats the entire vehicle as a single rigid body (the chassis). Wheel collision detection is approximated using ray casts, and tire friction is modeled with an anisotropic friction model.

A `PhysicsVehicle` is a specialized `PhysicsRigidBody` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:78-78]() that encapsulates a Bullet `RaycastVehicle` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:65-65]().

### Key Components

*   **Chassis:** The main body of the vehicle, represented by a `PhysicsRigidBody` with a `CollisionShape` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:73-79]().
*   **Wheels:** Added using `addWheel()` methods [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:146-161](). Each wheel is represented by a `VehicleWheel` object [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:66-66](), which stores its properties like connection point, direction, axle, suspension length, and radius [jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java:73-87]().
*   **VehicleTuning:** An object that holds various tuning parameters for the vehicle's behavior, such as suspension stiffness, damping, and friction slip [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:65-65, jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java:54-60]().
*   **VehicleRaycaster:** Used by Bullet to perform ray casts for wheel collision detection [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:66-66, jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:127-127]().

### Lifecycle and Usage

1.  **Instantiation:** Create a `PhysicsVehicle` with a `CollisionShape` for its chassis and a mass [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:77-79]().
2.  **Adding Wheels:** Use `addWheel()` to define each wheel's properties and associate it with a `Spatial` for visual representation [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:161-161]().
3.  **Adding to PhysicsSpace:** When the `PhysicsVehicle` is added to a `PhysicsSpace`, the internal Bullet `RaycastVehicle` is created, and its wheels are initialized [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:123-134]().
4.  **Updating Wheels:** The `updateWheels()` method [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:84-91]() updates the physics state of the wheels, and `applyWheelTransforms()` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:94-115]() applies these physics transformations to the visual `Spatial` objects of the wheels.

### Example: `TestFancyCar`

The `TestFancyCar` example demonstrates how to set up a `PhysicsVehicle` [jme3test/bullet/TestFancyCar.java:53-53]():

```java
// Load model and get chassis Geometry
carNode = (Node) assetManager.loadModel("Models/Ferrari/Car.scene");
carNode.setShadowMode(ShadowMode.Cast);
Geometry chassis = findGeom(carNode, "Car");

// Create a hull collision shape for the chassis
CollisionShape carHull = CollisionShapeFactory.createDynamicMeshShape(chassis);

// Create a vehicle control
player = new VehicleControl(carHull, mass); // VehicleControl wraps PhysicsVehicle
carNode.addControl(player);

// Setting default values for wheels
player.setSuspensionCompression(compValue * 2.0f * FastMath.sqrt(stiffness));
player.setSuspensionDamping(dampValue * 2.0f * FastMath.sqrt(stiffness));
player.setSuspensionStiffness(stiffness);
player.setMaxSuspensionForce(10000);

// Create four wheels and add them at their locations.
Vector3f wheelDirection = new Vector3f(0, -1, 0);
Vector3f wheelAxle = new Vector3f(-1, 0, 0);

// Add front right wheel
Geometry wheel_fr = findGeom(carNode, "WheelFrontRight");
wheel_fr.center();
BoundingBox box = (BoundingBox) wheel_fr.getModelBound();
float wheelRadius = box.getYExtent();
float front_wheel_h = (wheelRadius * 1.9f) - 1f;
player.addWheel(wheel_fr.getParent(), box.getCenter().add(0, -front_wheel_h, 0),
        wheelDirection, wheelAxle, 0.2f, wheelRadius, true);

// ... add other wheels similarly
```
Sources:
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:62-62]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:78-78]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:65-65]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:66-66]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:127-127]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:73-79]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:146-161]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java:73-87]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java:54-60]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:77-79]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:161-161]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:123-134]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:84-91]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java:94-115]()
[jme3test/bullet/TestFancyCar.java:53-53]()

## PhysicsCharacter

`PhysicsCharacter` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:39-39]() is designed for player-controlled characters that need to move and interact with the physics world without falling over. Unlike a regular `PhysicsRigidBody`, a `PhysicsCharacter` does not use torque or angular velocity, preventing it from tipping. It relies on a `CapsuleCollisionShape` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:42-42]() for its collision bounds.

### Key Features

*   **Non-tilting:** The character remains upright, as it only responds to linear forces and gravity, not rotational forces.
*   **Step Height:** Allows the character to automatically step over small obstacles.
*   **Jump and Fall Speed:** Configurable parameters for vertical movement.
*   **Gravity:** The character is affected by gravity, pulling it downwards.
*   **Walk Direction:** Movement is controlled by setting a `walkDirection` vector [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:100-100]().

### Usage

1.  **Instantiation:** Create a `PhysicsCharacter` with a `CapsuleCollisionShape`, step height, and mass [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:60-60]().
2.  **Setting Properties:** Configure jump speed, fall speed, and gravity [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:108-110]().
3.  **Movement:** Update the `walkDirection` vector in the `simpleUpdate()` loop based on user input [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:100-100, jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:104-104]().
4.  **Jumping:** Call `jump()` to make the character jump [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:112-112]().

### Example: `HelloCollision`

The `HelloCollision` example demonstrates a basic player character using `PhysicsCharacter` [jme3test/helloworld/HelloCollision.java:60-60]():

```java
// We set up collision detection for the player by creating
// a capsule collision shape and a CharacterControl.
// The CharacterControl offers extra settings for
// size, step height, jumping, falling, and gravity.
// We also put the player in its starting position.
CapsuleCollisionShape capsuleShape = new CapsuleCollisionShape(1.5f, 6f, 1);
player = new CharacterControl(capsuleShape, 0.05f);
player.setJumpSpeed(20);
player.setFallSpeed(30);
player.setGravity(30);
player.setPhysicsLocation(new Vector3f(0, 10, 0));

// We attach the scene and the player to the rootnode and the physics space,
// to make them appear in the game world.
rootNode.attachChild(sceneModel);
bulletAppState.getPhysicsSpace().add(landscape);
bulletAppState.getPhysicsSpace().add(player);
```
Sources:
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:39-39]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:42-42]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:100-100]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:60-60]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:108-110]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:104-104]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java:112-112]()
[jme3test/helloworld/HelloCollision.java:60-60]()

## PhysicsGhostObject

A `PhysicsGhostObject` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:39-39]() is a special type of `PhysicsCollisionObject` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:41-41]() that detects collisions but does not participate in physics simulations (i.e., it doesn't have mass or respond to forces). This makes them ideal for creating trigger zones or sensors in a game.

### Key Features

*   **Collision Detection Only:** `PhysicsGhostObject`s can detect when other physics objects enter or exit their volume.
*   **No Physics Response:** They do not exert forces on other objects and are not affected by gravity or collisions.
*   **Overlap Queries:** You can query which `PhysicsCollisionObject`s are currently overlapping with a `PhysicsGhostObject` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:100-100]().

### Usage

1.  **Instantiation:** Create a `PhysicsGhostObject` with a `CollisionShape` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:50-50]().
2.  **Adding to PhysicsSpace:** Add the `PhysicsGhostObject` to the `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:138-138]().
3.  **Checking Overlaps:** In your game loop or a `PhysicsTickListener`, you can retrieve the list of overlapping objects using `getOverlappingObjects()` [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:100-100]().

### Example: `RollingTheMonkey`

The `RollingTheMonkey` example uses `GhostControl` (which internally uses `PhysicsGhostObject`) to detect when the player collects spinning cubes [jme3test/games/RollingTheMonkey.java:43-43]():

```java
// Create a ghost control for the pickup
GhostControl ghostControl = new GhostControl(new BoxCollisionShape(PICKUP_SIZE, PICKUP_SIZE, PICKUP_SIZE));
pickup.addControl(ghostControl);
space.add(ghostControl);

// In the collision listener:
@Override
public void collision(PhysicsCollisionEvent event) {
    if (event.getObjectA().getUserObject() instanceof GhostControl) {
        GhostControl ghost = (GhostControl) event.getObjectA().getUserObject();
        if (ghost.getSpatial().getName().equals("Pickup")) {
            // Handle pickup logic
        }
    }
    // ... similar for event.getObjectB()
}
```
Sources:
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:39-39]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:41-41]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:100-100]()
[jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java:50-50]()
[jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:138-138]()
[jme3test/games/RollingTheMonkey.java:43-43]()

## Joints and Constraints: SixDofJoint

Joints (also known as constraints) are used to connect two `PhysicsRigidBody` objects or to fix a `PhysicsRigidBody` to the world. jBullet provides various joint types, with `SixDofJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:40-40]() being one of the most versatile. "Six Degrees of Freedom" means it can control movement along and rotation around all three axes.

### SixDofJoint

A `SixDofJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:40-40]() allows you to define linear and angular limits for each axis.

### Key Features

*   **Linear Limits:** Restrict movement along the X, Y, and Z axes [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:120-120]().
*   **Angular Limits:** Restrict rotation around the X, Y, and Z axes [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:124-124]().
*   **Motorization:** Can be configured with motors to apply forces or torques along specific axes.

### Usage

1.  **Instantiation:** Create a `SixDofJoint` by specifying the two `PhysicsRigidBody` objects to connect, and their respective pivot points and axes in their local frames [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:60-60]().
2.  **Setting Limits:** Use `setLinearLimit()` and `setAngularLimit()` to define the allowed range of motion [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:120-124]().
3.  **Adding to PhysicsSpace:** Add the joint to the `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:141-141]().

### Example: `TestHoveringTank` (Implicit Joint)

While `TestHoveringTank` doesn't explicitly use `SixDofJoint`, it demonstrates a custom `PhysicsHoverControl` [jme3test/bullet/TestHoveringTank.java:71-71]() that simulates hovering by applying forces, which is a common use case for custom physics behavior that might otherwise be achieved with complex joints. The `PhysicsHoverControl` acts as a custom constraint, keeping the tank at a certain height above the terrain.

```java
// In PhysicsHoverControl (simplified concept)
// For each hover point, cast a ray downwards
// If terrain is hit, apply an upward force to counteract gravity and maintain hover height
// This effectively creates a "soft" constraint or joint with the ground.
```
Sources:
[jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:40-40]()
[jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:120-120]()
[jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:124-124]()
[jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java:60-60]()
[jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:141-141]()
[jme3test/bullet/TestHoveringTank.java:71-71]()

## Ragdoll Physics

Ragdoll physics involves connecting multiple `PhysicsRigidBody` objects (representing body parts) with joints to simulate a floppy, articulated character. When external forces are applied, the ragdoll reacts realistically.

### Implementation Overview

1.  **Model Preparation:** A 3D model with a skeletal animation system (armature) is required. Each bone in the skeleton will correspond to a `PhysicsRigidBody`.
2.  **Collision Shapes:** Create a `CollisionShape` for each body part (e.g., `BoxCollisionShape`, `CapsuleCollisionShape`, `SphereCollisionShape`) [jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/BoxCollisionShape.java:39-39, jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java:39-39, jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java:39-39]().
3.  **Rigid Bodies:** Create a `PhysicsRigidBody` for each body part, associating it with its `CollisionShape` and mass.
4.  **Joints:** Connect adjacent body parts using `SixDofJoint`s or other joint types. Configure the linear and angular limits of each joint to mimic the natural range of motion of human joints.
5.  **Control:** A `RagdollControl` (not explicitly shown in provided files but a common pattern) would manage the synchronization between the visual model's bones and the physics rigid bodies/joints.

### Data Flow for Ragdoll Setup

```mermaid
graph TD
    A[3D Model with Armature] --> B{Iterate through Bones};
    B --> C{Create CollisionShape for Bone};
    C --> D{Create PhysicsRigidBody for Bone};
    D --> E{Attach RigidBody to Bone's Spatial};
    E --> F{Add RigidBody to PhysicsSpace};
    F --> G{If Bone has Parent Bone};
    G -- Yes --> H{Create SixDofJoint between Bone and Parent Bone};
    H --> I{Configure Joint Limits};
    I --> J{Add Joint to PhysicsSpace};
    G -- No --> B;
    J --> B;
    B -- All Bones Processed --> K[Ragdoll Setup Complete];
```
Sources:
[jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/BoxCollisionShape.java:39-39]()
[jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java:39-39]()
[jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java:39-39]()

## Debug Shape Factory

The `DebugShapeFactory` [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java:39-39]() is a utility class that helps visualize the collision shapes of physics objects. This is invaluable for debugging physics interactions and ensuring that collision bounds accurately represent the visual geometry.

### Key Functionality

*   **`getDebugShape(CollisionShape shape)`:** This static method [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java:100-100]() generates a `Mesh` that visually represents the provided `CollisionShape`.
*   **`getDebugShape(PhysicsCollisionObject collisionObject)`:** Overloaded method to get the debug shape directly from a `PhysicsCollisionObject` [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java:104-104]().

### Usage

To use the `DebugShapeFactory`, you typically enable the `BulletDebugAppState` [jme3-jbullet/src/main/java/com/jme3/bullet/debug/BulletDebugAppState.java:40-40](). This AppState automatically uses the `DebugShapeFactory` to draw the collision shapes of all physics objects in the `PhysicsSpace`.

```java
BulletAppState bulletAppState = new BulletAppState();
bulletAppState.setDebugEnabled(true); // Enable debug drawing
stateManager.attach(bulletAppState);
```

When `setDebugEnabled(true)` is called, `BulletDebugAppState` [jme3-jbullet/src/main/java/com/jme3/bullet/debug/BulletDebugAppState.java:40-40]() will iterate through the physics objects and use `DebugShapeFactory` to create and display their wireframe representations.

### Debugging Workflow

1.  **Enable Debugging:** Attach `BulletAppState` and call `setDebugEnabled(true)`.
2.  **Observe Collision Shapes:** Run your application and observe the wireframe outlines of your physics objects.
3.  **Adjust Collision Shapes:** If the debug shapes do not align with your visual models or if collisions are not behaving as expected, adjust your `CollisionShape` definitions. For complex meshes, `CollisionShapeFactory.createMeshShape()` or `CollisionShapeFactory.createDynamicMeshShape()` can be used to generate shapes that closely match the visual geometry.

### Example: `TestIssue1120`

The `TestIssue1120` example shows how `BulletDebugAppState` is enabled [jme3test/bullet/TestIssue1120.java:70-70]():

```java
private final boolean physicsDebug = true;

// ... inside simpleInitApp()
bulletAppState = new BulletAppState();
bulletAppState.setDebugEnabled(physicsDebug); // This line enables debug drawing
stateManager.attach(bulletAppState);
```

### Relationship between Physics Objects and Debug Shapes

```mermaid
graph TD
    A[PhysicsSpace] --> B{PhysicsCollisionObject};
    B --> C[CollisionShape];
    C --> D[DebugShapeFactory.getDebugShape(CollisionShape)];
    D --> E[Mesh (Wireframe)];
    E --> F[Geometry (Debug Visual)];
    F --> G[BulletDebugAppState.debugNode];
    G --> H[RootNode];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
[jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java:39-39]()
[jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java:100-100]()
[jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java:104-104]()
[jme3-jbullet/src/main/java/com/jme3/bullet/debug/BulletDebugAppState.java:40-40]()
[jme3test/bullet/TestIssue1120.java:70-70]()

---

# Page: Networking (SpiderMonkey)

# Networking (SpiderMonkey)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglAbstractDisplay.java
- jme3-networking/src/main/java/com/jme3/network/Client.java
- jme3-networking/src/main/java/com/jme3/network/Server.java
- jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java
- jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java
- jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java
- jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageListenerRegistry.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java
- jme3-networking/src/main/java/com/jme3/network/kernel/AbstractKernel.java
- jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java
- jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpConnector.java
- jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java
- jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java
- jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedConnectionService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java
- jme3-networking/src/main/java/com/jme3/network/service/ClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/HostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/Service.java
- jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java
- jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java
- jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java
- jme3-networking/src/main/java/com/jme3/network/util/AbstractMessageDelegator.java
- jme3-networking/src/main/java/com/jme3/network/util/ObjectMessageDelegator.java
- jme3-networking/src/main/java/com/jme3/network/util/SessionDataDelegator.java

</details>



The jMonkeyEngine networking library, codenamed "SpiderMonkey," provides a robust framework for building client-server applications. It handles the complexities of network communication, including connection management, message serialization, and a flexible service layer for higher-level features like Remote Procedure Calls (RPC). This page offers a high-level overview of the SpiderMonkey architecture, with links to child pages for detailed explanations of its core components and service-oriented design.

## Client/Server Architecture

SpiderMonkey implements a traditional client-server model. The `Client` interface [jme3-networking/src/main/java/com/jme3/network/Client.java]() and `Server` interface [jme3-networking/src/main/java/com/jme3/network/Server.java]() define the primary roles.

The `DefaultClient` [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]() and `DefaultServer` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]() classes provide concrete implementations, managing connections, message dispatching, and integrating with the underlying network kernels.

### Client-Server Interaction Flow

The following diagram illustrates the basic flow of a client connecting to a server and exchanging messages:

```mermaid
graph TD
    subgraph Client
        ClientApp[("Client Application")]
        ClientServiceManager(ClientServiceManager)
        DefaultClient(DefaultClient)
        ConnectorAdapter(ConnectorAdapter)
        ClientConnector(Connector)
    end

    subgraph Server
        ServerApp[("Server Application")]
        HostedServiceManager(HostedServiceManager)
        DefaultServer(DefaultServer)
        KernelAdapter(KernelAdapter)
        ServerKernel(Kernel)
    end

    ClientApp --> DefaultClient
    DefaultClient --> ClientServiceManager
    DefaultClient -- "connect()" --> ConnectorAdapter
    ConnectorAdapter -- "start()" --> ClientConnector

    ServerApp --> DefaultServer
    DefaultServer --> HostedServiceManager
    DefaultServer -- "start()" --> KernelAdapter
    KernelAdapter -- "initialize()" --> ServerKernel

    ClientConnector -- "TCP/UDP" --> ServerKernel
    ClientConnector -- "send(Message)" --> ConnectorAdapter
    ConnectorAdapter -- "toByteBuffer()" --> MessageProtocol
    MessageProtocol -- "send bytes" --> ClientConnector

    ServerKernel -- "receive bytes" --> KernelAdapter
    KernelAdapter -- "toMessage()" --> MessageProtocol
    MessageProtocol -- "dispatch Message" --> DefaultServer
    DefaultServer -- "notify MessageListeners" --> HostedServiceManager

    HostedServiceManager -- "process Message" --> ServerApp
    ServerApp -- "send(Message)" --> DefaultServer
    DefaultServer -- "toByteBuffer()" --> MessageProtocol
    MessageProtocol -- "send bytes" --> ServerKernel

    ServerKernel -- "TCP/UDP" --> ClientConnector
    ClientConnector -- "receive bytes" --> ConnectorAdapter
    ConnectorAdapter -- "toMessage()" --> MessageProtocol
    MessageProtocol -- "dispatch Message" --> DefaultClient
    DefaultClient -- "notify MessageListeners" --> ClientServiceManager
    ClientServiceManager -- "process Message" --> ClientApp

    style ClientApp fill:#fff,stroke:#333,stroke-width:2px
    style ServerApp fill:#fff,stroke:#333,stroke-width:2px
    style DefaultClient fill:#f9f,stroke:#333,stroke-width:2px
    style DefaultServer fill:#f9f,stroke:#333,stroke-width:2px
    style ClientServiceManager fill:#ccf,stroke:#333,stroke-width:2px
    style HostedServiceManager fill:#ccf,stroke:#333,stroke-width:2px
    style ConnectorAdapter fill:#afa,stroke:#333,stroke-width:2px
    style KernelAdapter fill:#afa,stroke:#333,stroke-width:2px
    style ClientConnector fill:#ffc,stroke:#333,stroke-width:2px
    style ServerKernel fill:#ffc,stroke:#333,stroke-width:2px
    style MessageProtocol fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- [jme3-networking/src/main/java/com/jme3/network/Client.java]()
- [jme3-networking/src/main/java/com/jme3/network/Server.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java]()

## Message Serialization

Central to SpiderMonkey's communication is the `Serializer` class [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:57-57](), which handles converting Java objects into byte buffers for network transmission and vice-versa. This allows arbitrary Java objects to be sent as messages.

The `Serializer` maintains a registry of classes and their corresponding serialization logic. It supports primitive types, common Java collections, and custom `Serializable` classes. For details on how to register custom classes and the underlying serialization mechanisms, see [Network Core](#8.1).

The `MessageProtocol` interface [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java:50-72]() defines the contract for converting `Message` objects to `ByteBuffer` and back, and for creating `MessageBuffer` instances to handle rolling message accumulation. The `SerializerMessageProtocol` (used by `DefaultClient` [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:87-87] and `DefaultServer` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:92-92]) is the default implementation that leverages the `Serializer` for this purpose.

### Dynamic Serializer Registration

To ensure compatibility between clients and servers, especially when dealing with dynamically loaded or service-provided classes, SpiderMonkey includes a mechanism for dynamic serializer registration. The `SerializerRegistrationsMessage` [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java]() is used to send serializer registration information from the server to connected clients.

The `ServerSerializerRegistrationsService` [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java]() on the server compiles the current serializer registry into a `SerializerRegistrationsMessage` [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:154-179]() and sends it to new clients. The `ClientSerializerRegistrationsService` [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java]() on the client receives this message and applies the registrations, ensuring that both ends of the connection can correctly serialize and deserialize messages.

Sources:
- [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]()
- [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]()
- [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java]()

## The Service Layer

The SpiderMonkey networking library provides a flexible service layer built around `ServiceManager` [jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java]() instances. This layer allows for modular extension of networking functionality, such as RPC, without modifying the core client/server implementations.

`ClientServiceManager` [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java]() and `HostedServiceManager` [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java]() manage `ClientService` [jme3-networking/src/main/java/com/jme3/network/service/ClientService.java]() and `HostedService` [jme3-networking/src/main/java/com/jme3/network/service/HostedService.java]() implementations, respectively. These services can listen for messages, send messages, and interact with the underlying `Client` or `Server` objects.

### Remote Procedure Calls (RPC)

A key feature of the service layer is its support for Remote Procedure Calls (RPC). The `RpcConnection` class [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java]() wraps a `MessageConnection` to provide RPC capabilities. It handles the marshalling of method calls and arguments into `RpcCallMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcCallMessage.java]() and the unmarshalling of results or exceptions from `RpcResponseMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java]().

The `RpcClientService` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java]() and `RpcHostedService` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java]() are concrete service implementations that leverage `RpcConnection` to enable RPC between clients and servers. This allows developers to define interfaces and have their methods called remotely as if they were local.

For a detailed guide on how to implement and use network services and RPC, see [Network Services and RPC](#8.2).

Sources:
- [jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/ClientService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/HostedService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcCallMessage.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java]()
- [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java]()

## Further Reading

For a deeper dive into the core components of the SpiderMonkey networking library, including the `Network` API, `MessageProtocol`, and `Serializer` framework, refer to:
- [Network Core](#8.1)

To understand how to build higher-level networking features using the service layer, including RPC and custom services, consult:
- [Network Services and RPC](#8.2)

---

# Page: Network Core

# 8.1. Network Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglAbstractDisplay.java
- jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java
- jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java
- jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java
- jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageListenerRegistry.java
- jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java
- jme3-networking/src/main/java/com/jme3/network/kernel/AbstractKernel.java
- jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java
- jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpConnector.java
- jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java
- jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java
- jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java
- jme3-networking/src/main/java/com/jme3/network/service/ServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/util/AbstractMessageDelegator.java
- jme3-networking/src/main/java/com/jme3/network/util/ObjectMessageDelegator.java
- jme3-networking/src/main/java/com/jme3/network/util/SessionDataDelegator.java

</details>



The jMonkeyEngine Network Core provides the foundational API and implementations for client-server communication. It encompasses the `Network` utility class for creating client and server instances, the `DefaultClient` and `DefaultServer` implementations, the `MessageProtocol` for message serialization, TCP/UDP kernel implementations for transport, and the `Serializer` framework for encoding and decoding messages. This core layer handles the low-level details of network communication, allowing higher-level services and RPC mechanisms to be built upon it.

Sources:
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:1-82]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:1-118]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:1-101]()
* [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java:1-72]()

## Network API: `Network.createClient` and `Network.createServer`

The `Network` class serves as the primary entry point for setting up network clients and servers. It provides static factory methods to instantiate `Client` and `Server` objects, abstracting away the underlying implementation details.

### Creating a Server

To create a server, you use `Network.createServer()`. This method typically takes the game name, protocol version, and the ports for reliable (TCP) and unreliable (UDP) communication.

```java
// Example: Creating a server
Server myServer = Network.createServer("MyGame", 1, 6143, 6143);
myServer.start();
```

The `Network.createServer()` method internally instantiates a `DefaultServer` and configures its `Kernel` instances.

Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:92-118]()

### Creating a Client

Similarly, to create a client, you use `Network.createClient()`. This method requires the game name, protocol version, and the host and ports to connect to.

```java
// Example: Creating a client
Client myClient = Network.createClient("MyGame", 1, "localhost", 6143, 6143);
myClient.start();
```

The `Network.createClient()` method internally instantiates a `DefaultClient` and configures its `Connector` instances.

Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:90-114]()

## `DefaultClient` and `DefaultServer`

`DefaultClient` and `DefaultServer` are the concrete implementations of the `Client` and `Server` interfaces, respectively. They manage the lifecycle of network connections, message dispatching, and integration with the `ServiceManager`.

### `DefaultServer`

The `DefaultServer` manages multiple `HostedConnection` objects, each representing a connected client. It uses `KernelAdapter` instances to wrap underlying `Kernel` implementations (e.g., TCP and UDP) and dispatches incoming messages to registered `MessageListener`s.

Key aspects of `DefaultServer`:
*   **Initialization**: In its constructor, it sets up the game name, version, and initializes a `HostedServiceManager` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:109-110](). It then creates `KernelAdapter` instances for reliable (TCP) and unreliable (UDP) communication [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:112-116]().
*   **Channels**: It supports adding additional channels (ports) via `addChannel()` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:148-175]().
*   **Message Handling**: It uses a `MessageListenerRegistry` to manage message listeners [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:87-88] and a `Redispatch` object to dispatch messages [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:78]().
*   **Connection Management**: It tracks `HostedConnection` objects in `connections` and `endpointConnections` maps [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:79-81](). When a client connects, a `ClientRegistrationMessage` is handled to assign an ID and establish the connection [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:300-319]().
*   **Services**: It integrates with `HostedServiceManager` to provide extensible server-side functionality [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:91](). Standard services like `ServerSerializerRegistrationsService` are added by default [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:125]().

Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:58-940]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:109-110]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:112-116]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:148-175]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:87-88]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:78]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:79-81]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:300-319]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:91]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:125]()

### `DefaultClient`

The `DefaultClient` manages its connection to a server. It uses `ConnectorAdapter` instances to wrap underlying `Connector` implementations and dispatches incoming messages to registered `MessageListener`s.

Key aspects of `DefaultClient`:
*   **Initialization**: Similar to the server, it takes a game name and version, and initializes a `ClientServiceManager` [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:99-100](). It can be configured with primary reliable (TCP) and optional fast (UDP) connectors [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:134-151]().
*   **Message Handling**: It uses a `MessageListenerRegistry` for message listeners [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:78]() and a `Redispatch` object for message dispatching [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:80]().
*   **Connection Lifecycle**: The `start()` method initiates the connection process, sending a `ClientRegistrationMessage` to the server [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:163-170](). It waits for a `ChannelInfoMessage` from the server to establish additional channels [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:290-309]().
*   **Services**: It integrates with `ClientServiceManager` for client-side services [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:86](). `ClientSerializerRegistrationsService` is added by default [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:125]().

Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:58-700]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:99-100]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:134-151]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:78]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:80]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:163-170]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:290-309]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:86]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java:125]()

### Network Core Architecture

The following diagram illustrates the high-level architecture of the jMonkeyEngine Network Core, showing the interaction between `Network`, `DefaultClient`, `DefaultServer`, and their underlying components.

```mermaid
graph TD
    subgraph "Application Layer"
        A[Network.createClient()] --> B(Client Application)
        C[Network.createServer()] --> D(Server Application)
    end

    subgraph "Network Core"
        B --> DC(DefaultClient)
        D --> DS(DefaultServer)

        DC -- "Manages" --> CA(ConnectorAdapter)
        DS -- "Manages" --> KA(KernelAdapter)

        CA -- "Wraps" --> Conn(Connector)
        KA -- "Wraps" --> Kern(Kernel)

        Conn -- "Uses" --> MP_C(MessageProtocol)
        Kern -- "Uses" --> MP_S(MessageProtocol)

        MP_C -- "Uses" --> Ser_C(Serializer)
        MP_S -- "Uses" --> Ser_S(Serializer)

        DC -- "Dispatches to" --> MLR_C(MessageListenerRegistry<Client>)
        DS -- "Dispatches to" --> MLR_S(MessageListenerRegistry<HostedConnection>)

        DC -- "Manages" --> CSM(ClientServiceManager)
        DS -- "Manages" --> HSM(HostedServiceManager)
    end

    subgraph "Transport Layer"
        Conn -- "TCP/UDP" --> K_TCP_C(TCP Connector)
        Conn -- "TCP/UDP" --> K_UDP_C(UDP Connector)
        Kern -- "TCP/UDP" --> K_TCP_S(TCP Kernel)
        Kern -- "TCP/UDP" --> K_UDP_S(UDP Kernel)
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style DC fill:#bbf,stroke:#333,stroke-width:2px
    style DS fill:#bbf,stroke:#333,stroke-width:2px
    style CA fill:#eef,stroke:#333,stroke-width:1px
    style KA fill:#eef,stroke:#333,stroke-width:1px
    style Conn fill:#ddf,stroke:#333,stroke-width:1px
    style Kern fill:#ddf,stroke:#333,stroke-width:1px
    style MP_C fill:#fcf,stroke:#333,stroke-width:1px
    style MP_S fill:#fcf,stroke:#333,stroke-width:1px
    style Ser_C fill:#ffc,stroke:#333,stroke-width:1px
    style Ser_S fill:#ffc,stroke:#333,stroke-width:1px
    style MLR_C fill:#cfc,stroke:#333,stroke-width:1px
    style MLR_S fill:#cfc,stroke:#333,stroke-width:1px
    style CSM fill:#fcc,stroke:#333,stroke-width:1px
    style HSM fill:#fcc,stroke:#333,stroke-width:1px
    style K_TCP_C fill:#eee,stroke:#333,stroke-width:1px
    style K_UDP_C fill:#eee,stroke:#333,stroke-width:1px
    style K_TCP_S fill:#eee,stroke:#333,stroke-width:1px
    style K_UDP_S fill:#eee,stroke:#333,stroke-width:1px
```
Title: Network Core Architecture Overview
Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/MessageListenerRegistry.java]()
* [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java]()
* [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java]()

## MessageProtocol

The `MessageProtocol` interface [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java:50-72]() defines the contract for converting `Message` objects to `ByteBuffer`s and vice-versa. It also provides a way to create `MessageBuffer` instances for accumulating incoming byte data.

The default implementation used by `DefaultClient` and `DefaultServer` is `SerializerMessageProtocol` [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:92](), which leverages the `Serializer` framework.

Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/MessageProtocol.java:50-72]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java:92]()

## TCP/UDP Kernel Implementations

The jMonkeyEngine networking library provides kernel implementations for both TCP and UDP protocols. These kernels are responsible for the actual low-level socket communication.

### `Kernel` and `Connector`

*   **`Kernel`**: Represents the server-side abstraction for network communication. Implementations like `SelectorKernel` (for TCP) and `UdpKernel` (for UDP) manage listening for connections, sending, and receiving data.
*   **`Connector`**: Represents the client-side abstraction for network communication. Implementations like `NioClientConnector` (for TCP) and `UdpConnector` (for UDP) handle connecting to a server, sending, and receiving data.

### `KernelAdapter` (Server-side)

The `KernelAdapter` [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:65-103]() wraps a `Kernel` instance on the server side. It runs in its own thread, continuously reading `Envelope`s from the `Kernel` and processing them.
*   It uses a `MessageProtocol` to deserialize incoming `ByteBuffer` data into `Message` objects [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:220-221]().
*   It dispatches decoded messages to the `messageDispatcher` (which is the `Redispatch` object in `DefaultServer`) [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:230-231]().
*   It handles `EndpointEvent`s (add/remove) from the kernel and forwards them to the `DefaultServer` [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:240-241]().

Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:65-103]()
* [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:220-221]()
* [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:230-231]()
* [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java:240-241]()

### `ConnectorAdapter` (Client-side)

The `ConnectorAdapter` [jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java]() wraps a `Connector` instance on the client side. Similar to `KernelAdapter`, it runs in its own thread, reads `Envelope`s, deserializes messages, and dispatches them.

### `SelectorKernel` (TCP Server)

`SelectorKernel` [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:57-107]() is the TCP server-side kernel implementation. It uses Java NIO `Selector` to manage multiple client connections efficiently.
*   It binds to a specified `InetSocketAddress` [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:94]().
*   It uses a `SelectorThread` to handle `ServerSocketChannel` for accepting new connections and `SocketChannel`s for reading/writing data [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:101-105]().
*   It maintains a map of `NioEndpoint` objects, each representing a connected client [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:65]().
*   Broadcasts are handled by iterating through connected `NioEndpoint`s and sending data [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:156-165]().

Sources:
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:57-107]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:94]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:101-105]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:65]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java:156-165]()

### `UdpKernel` (UDP Server)

`UdpKernel` [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:53-107]() is the UDP server-side kernel implementation.
*   It binds to a specified `InetSocketAddress` [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:95]().
*   It uses a `HostThread` to receive UDP datagrams via a `DatagramChannel` [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:117-121]().
*   It maintains a map of `UdpEndpoint` objects, indexed by `SocketAddress`, to track clients [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:65]().
*   Broadcasts are handled by iterating through `UdpEndpoint`s and sending data [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:163-171]().

Sources:
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:53-107]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:95]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:117-121]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:65]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java:163-171]()

### Kernel and Connector Interaction

```mermaid
graph TD
    subgraph "Server Side"
        DS[DefaultServer] --> KA[KernelAdapter]
        KA --> K[Kernel]
        K -- "TCP" --> SK[SelectorKernel (TCP)]
        K -- "UDP" --> UK[UdpKernel (UDP)]
        SK -- "Manages" --> NE[NioEndpoint]
        UK -- "Manages" --> UE[UdpEndpoint]
    end

    subgraph "Client Side"
        DC[DefaultClient] --> CA[ConnectorAdapter]
        CA --> C[Connector]
        C -- "TCP" --> NCC[NioClientConnector (TCP)]
        C -- "UDP" --> UC[UdpConnector (UDP)]
    end

    KA -- "Reads Envelopes" --> K
    CA -- "Reads Envelopes" --> C
    K -- "Sends/Receives ByteBuffers" --> Network(Network Interface)
    C -- "Sends/Receives ByteBuffers" --> Network

    style DS fill:#bbf,stroke:#333,stroke-width:2px
    style KA fill:#eef,stroke:#333,stroke-width:1px
    style K fill:#ddf,stroke:#333,stroke-width:1px
    style SK fill:#eee,stroke:#333,stroke-width:1px
    style UK fill:#eee,stroke:#333,stroke-width:1px
    style NE fill:#fff,stroke:#333,stroke-width:1px
    style UE fill:#fff,stroke:#333,stroke-width:1px

    style DC fill:#bbf,stroke:#333,stroke-width:2px
    style CA fill:#eef,stroke:#333,stroke-width:1px
    style C fill:#ddf,stroke:#333,stroke-width:1px
    style NCC fill:#eee,stroke:#333,stroke-width:1px
    style UC fill:#eee,stroke:#333,stroke-width:1px
    style Network fill:#f0f0f0,stroke:#333,stroke-width:1px
```
Title: Kernel and Connector Interaction
Sources:
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultServer.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/KernelAdapter.java]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/Kernel.java]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/SelectorKernel.java]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpKernel.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/DefaultClient.java]()
* [jme3-networking/src/main/java/com/jme3/network/base/ConnectorAdapter.java]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/Connector.java]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/tcp/NioClientConnector.java]()
* [jme3-networking/src/main/java/com/jme3/network/kernel/udp/UdpConnector.java]()

## Serializer Framework

The `Serializer` framework is central to how jMonkeyEngine's networking handles message encoding and decoding. It allows for efficient and flexible serialization of Java objects into byte streams for network transmission.

### `Serializer` Class

The abstract `Serializer` class [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:57]() is the base for all serialization logic. It maintains a global registry of `SerializerRegistration` objects, mapping class types to their corresponding `Serializer` instances and unique short IDs.

Key features:
*   **Registration**: Classes can be registered with a specific `Serializer` instance and an optional ID using `registerClass()` or `registerClassForId()` [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:200-219]().
*   **Built-in Serializers**: `Serializer` includes static initialization that registers serializers for primitive types, common Java classes (e.g., `String`, `Date`, `Collection`, `Map`), and core network messages (e.g., `DisconnectMessage`, `ClientRegistrationMessage`) [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:108-152]().
*   **Serialization/Deserialization**: The `readObject()` and `writeObject()` methods are the core of the serialization process, using the registered serializers to convert objects to/from `ByteBuffer`s [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:300-340]().
*   **`@Serializable` Annotation**: Classes annotated with `@Serializable` are automatically registered with a `FieldSerializer` if no custom serializer is provided [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:221-229]().
*   **Strict Registration**: The `strictRegistration` flag [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:74]() controls whether unregistered classes can be serialized (defaults to `true` for safety).
*   **Locking**: The `locked` flag [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:76]() prevents further registrations after the serializer has been "locked," typically after initial setup or after `SerializerRegistrationsMessage.compile()` is called.

Sources:
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:57]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:200-219]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:108-152]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:300-340]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:221-229]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:74]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java:76]()

### `SerializerRegistration`

The `SerializerRegistration` class [jme3-networking/src/main/java/com/jme3/network/serializing/SerializerRegistration.java]() holds the mapping between a class, its unique ID, and the `Serializer` instance responsible for it.

### `FieldSerializer`

`FieldSerializer` [jme3-networking/src/main/java/com/jme3/network/serializing/serializers/FieldSerializer.java]() is a general-purpose serializer that uses Java Reflection to serialize and deserialize fields of an object. It's used by default for classes annotated with `@Serializable`.

### `SerializerRegistrationsMessage`

The `SerializerRegistrationsMessage` [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:66]() is a special message used to synchronize serializer registrations between the server and clients.
*   The server compiles its current set of registrations into this message via `SerializerRegistrationsMessage.compile()` [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:155-179]().
*   This message is then sent to new clients, allowing them to register the same classes with the same IDs, ensuring compatibility without requiring identical registration code on both ends [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:57-62]().
*   It ignores classes that are already built into the `Serializer`'s static initialization [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:73-120]().

Sources:
* [jme3-networking/src/main/java/com/jme3/network/serializing/SerializerRegistration.java]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/serializers/FieldSerializer.java]()
* [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:66]()
* [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:155-179]()
* [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:57-62]()
* [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java:73-120]()

### Serializer Framework Data Flow

```mermaid
graph TD
    subgraph "Application Code"
        A[Custom Message Class] -- "@Serializable" --> FS(FieldSerializer)
        B[Custom Message Class] -- "Serializer.registerClass(..., CustomSerializer)" --> CS(CustomSerializer)
    end

    subgraph "Serializer Framework"
        S[Serializer] -- "Manages Registrations" --> SR(SerializerRegistration)
        SR -- "Maps Class to ID and Serializer" --> FS
        SR -- "Maps Class to ID and Serializer" --> CS

        S -- "writeObject(Object obj)" --> FindSerializer(Find Serializer for obj.getClass())
        FindSerializer --> FS_Write(FS.writeObject(ByteBuffer, Object))
        FindSerializer --> CS_Write(CS.writeObject(ByteBuffer, Object))
        FS_Write --> BB_Out(ByteBuffer Output)
        CS_Write --> BB_Out

        S -- "readObject(ByteBuffer buffer)" --> ReadID(Read Class ID from ByteBuffer)
        ReadID --> FindClass(Find Class for ID)
        FindClass --> FS_Read(FS.readObject(ByteBuffer))
        FindClass --> CS_Read(CS.readObject(ByteBuffer))
        FS_Read --> Obj_In(Object Input)
        CS_Read --> Obj_In

        SRM_Compile(SerializerRegistrationsMessage.compile()) --> S_Registrations(Current Serializer Registrations)
        S_Registrations --> SRM_Instance(SerializerRegistrationsMessage.INSTANCE)
    end

    subgraph "Network Communication"
        BB_Out --> Network_Send(Send over Network)
        Network_Receive(Receive from Network) --> Obj_In
        SRM_Instance --> Client_Receive(Client receives SerializerRegistrationsMessage)
        Client_Receive --> Client_Register(Client registers classes based on message)
    end

    style S fill:#ffc,stroke:#333,stroke-width:2px
    style FS fill:#eef,stroke:#333,stroke-width:1px
    style CS fill:#eef,stroke:#333,stroke-width:1px
    style SR fill:#ddf,stroke:#333,stroke-width:1px
    style SRM_Compile fill:#f9f,stroke:#333,stroke-width:1px
    style SRM_Instance fill:#f9f,stroke:#333,stroke-width:1px
```
Title: Serializer Framework Data Flow
Sources:
* [jme3-networking/src/main/java/com/jme3/network/serializing/Serializer.java]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/SerializerRegistration.java]()
* [jme3-networking/src/main/java/com/jme3/network/serializing/serializers/FieldSerializer.java]()
* [jme3-networking/src/main/java/com/jme3/network/message/SerializerRegistrationsMessage.java]()

---

# Page: Network Services and RPC

# Network Services and RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java
- jme3-examples/src/main/java/jme3test/app/TestAppStateLifeCycle.java
- jme3-examples/src/main/java/jme3test/app/TestReleaseDirectMemory.java
- jme3-examples/src/main/java/jme3test/awt/TestAwtPanels.java
- jme3-networking/src/main/java/com/jme3/network/Client.java
- jme3-networking/src/main/java/com/jme3/network/Server.java
- jme3-networking/src/main/java/com/jme3/network/base/protocol/GreedyMessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/protocol/LazyMessageBuffer.java
- jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedConnectionService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java
- jme3-networking/src/main/java/com/jme3/network/service/ClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/HostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java
- jme3-networking/src/main/java/com/jme3/network/service/Service.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java
- jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java
- jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java
- jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java

</details>



This page details jMonkeyEngine's higher-level networking features, building upon the core message layer. It covers the hosted/client service architecture, Remote Procedure Calls (RPC) via `RpcConnection`, serializer registration services, and the `ServiceManager` pattern.

## Service Architecture

jMonkeyEngine's networking module provides a service-oriented architecture for both client and server applications. This allows for modular and extensible network functionality. Services are managed by a `ServiceManager` and can be either client-side (`ClientService`) or server-side (`HostedService`).

### Service Manager

The `ServiceManager` is responsible for initializing, starting, and stopping services. There are two main implementations:
*   `ClientServiceManager`: Manages `ClientService` instances for a `Client` [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java]().
*   `HostedServiceManager`: Manages `HostedService` instances for a `Server` [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java]().

Services typically extend `AbstractService` [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java]() which provides common lifecycle methods like `initialize()`, `start()`, `stop()`, and `terminate()`.

#### Service Lifecycle
The lifecycle of a service is similar to an `AppState` [jme3-core/src/main/java/com/jme3/app/state/AppStateManager.java:50-63]().
1.  `initialize(S serviceManager)`: Called when the service is added to the `ServiceManager`. This is where the service can register listeners or perform initial setup [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java:83-86]().
2.  `start()`: Called after all services have been initialized. This is for actions that depend on other services being ready [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java:99-100]().
3.  `stop()`: Called when the service is being stopped [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java:107-108]().
4.  `terminate(S serviceManager)`: Called when the service is being removed or the application is shutting down [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java:116-117]().

```mermaid
graph TD
    A[Service Added] --> B{initialize()};
    B --> C{start()};
    C --> D[Service Running];
    D --> E{stop()};
    E --> F{terminate()};
    F --> G[Service Removed];
```
**Diagram: Service Lifecycle**
Sources: [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java:83-117]()

### Client Services

`ClientService` instances are attached to a `Client` [jme3-networking/src/main/java/com/jme3/network/Client.java:100](). They extend `AbstractClientService` [jme3-networking/src/main/java/com/jme3/network/service/AbstractClientService.java]().

### Hosted Services

`HostedService` instances run on the `Server` [jme3-networking/src/main/java/com/jme3/network/Server.java](). They extend `AbstractHostedService` [jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedService.java](). A specialized version, `AbstractHostedConnectionService` [jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedConnectionService.java](), provides methods to manage services on a per-connection basis, such as `startHostingOnConnection()` and `stopHostingOnConnection()`.

Sources: [jme3-networking/src/main/java/com/jme3/network/service/ClientServiceManager.java](), [jme3-networking/src/main/java/com/jme3/network/service/HostedServiceManager.java](), [jme3-networking/src/main/java/com/jme3/network/service/AbstractService.java](), [jme3-networking/src/main/java/com/jme3/network/service/AbstractClientService.java](), [jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedService.java](), [jme3-networking/src/main/java/com/jme3/network/service/AbstractHostedConnectionService.java]()

## Remote Procedure Calls (RPC)

The RPC system allows methods to be invoked on remote objects as if they were local. This simplifies network programming by abstracting away the message passing details.

### RpcConnection

The `RpcConnection` class wraps a `MessageConnection` (either a `Client` or `HostedConnection`) to provide RPC capabilities [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:49-61](). It manages the sending of `RpcCallMessage`s and the reception of `RpcResponseMessage`s.

#### RPC Call Flow
1.  **Client initiates call**: A client-side proxy (generated by the RPC system) invokes a method.
2.  **`RpcClientService`**: The `RpcClientService` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java]() intercepts this call and uses its internal `RpcConnection` to create an `RpcCallMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:116-117]().
3.  **Message ID**: A unique `sequenceNumber` is assigned to the `RpcCallMessage` for tracking responses [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:74]().
4.  **Send Message**: The `RpcCallMessage` is sent over the network via `connection.send()` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:134-136]().
5.  **Server receives call**: The `RpcHostedService` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java]() on the server receives the `RpcCallMessage`.
6.  **Delegate to `RpcConnection`**: The `RpcHostedService` uses a `SessionDataDelegator` to forward the message to the correct `RpcConnection` associated with the `HostedConnection` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java:109-112]().
7.  **Invoke Handler**: The `RpcConnection` on the server looks up the appropriate `RpcHandler` using the `objId` from the `RpcCallMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:171](). The `RpcHandler` then invokes the actual method on the target object.
8.  **Send Response**: The result of the invocation (or an error) is encapsulated in an `RpcResponseMessage` [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java:68-71]() and sent back to the client.
9.  **Client receives response**: The `RpcClientService` receives the `RpcResponseMessage`.
10. **Match Response**: The `RpcConnection` on the client uses the `messageId` to match the response to the original call, updating the `ResponseHolder` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:76-79]().
11. **Return Result**: The waiting client-side proxy receives the result or throws an exception.

#### Synchronous vs. Asynchronous Calls
*   `callAndWait(byte channel, short objId, short procId, Object... args)`: Performs a synchronous RPC call, blocking until a response is received [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:114-139]().
*   `callAsync(byte channel, short objId, short procId, Object... args)`: Performs an asynchronous RPC call, sending the message without waiting for a response [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java:151-156]().

```mermaid
sequenceDiagram
    participant ClientApp as "Client Application"
    participant RpcClientSvc as "RpcClientService"
    participant RpcClientConn as "RpcConnection (Client)"
    participant Network as "Network (TCP/UDP)"
    participant RpcHostedConn as "RpcConnection (Server)"
    participant RpcHostedSvc as "RpcHostedService"
    participant ServerApp as "Server Application"

    ClientApp->>RpcClientSvc: Invoke remote method (e.g., `remoteObject.doSomething()`)
    RpcClientSvc->>RpcClientConn: `callAndWait(channel, objId, procId, args)`
    RpcClientConn->>RpcClientConn: Generate `messageId`
    RpcClientConn->>RpcClientConn: Create `ResponseHolder` and store it
    RpcClientConn->>RpcClientConn: Create `RpcCallMessage(messageId, ...)`
    RpcClientConn->>Network: Send `RpcCallMessage`
    Network->>RpcHostedSvc: `RpcCallMessage` received
    RpcHostedSvc->>RpcHostedConn: Delegate `RpcCallMessage` to connection's `RpcConnection`
    RpcHostedConn->>RpcHostedConn: Look up `RpcHandler` for `objId`
    RpcHostedConn->>ServerApp: Invoke local method via `RpcHandler`
    ServerApp-->>RpcHostedConn: Return result or throw exception
    RpcHostedConn->>RpcHostedConn: Create `RpcResponseMessage(messageId, result/error)`
    RpcHostedConn->>Network: Send `RpcResponseMessage`
    Network->>RpcClientSvc: `RpcResponseMessage` received
    RpcClientSvc->>RpcClientConn: Delegate `RpcResponseMessage` to connection's `RpcConnection`
    RpcClientConn->>RpcClientConn: Retrieve `ResponseHolder` using `messageId`
    RpcClientConn->>RpcClientConn: Set result/error on `ResponseHolder`
    RpcClientConn-->>RpcClientSvc: Return result from `ResponseHolder`
    RpcClientSvc-->>ClientApp: Return result or re-throw exception
```
**Diagram: RPC Call Flow**
Sources: [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcCallMessage.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java]()

### RpcHostedService and RpcClientService

*   `RpcHostedService`: This service runs on the server. It initializes a `RpcConnection` for each `HostedConnection` [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java:143-144]() and registers a `SessionDataDelegator` to handle incoming `RpcCallMessage`s [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java:109-112]().
*   `RpcClientService`: This service runs on the client. It manages the client's `RpcConnection` and provides the interface for making remote calls.

Sources: [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcConnection.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcClientService.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/RpcHostedService.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcCallMessage.java](), [jme3-networking/src/main/java/com/jme3/network/service/rpc/msg/RpcResponseMessage.java]()

## Serializer Registration Services

The jMonkeyEngine networking library uses a `Serializer` class to convert `Message` objects to and from byte buffers. For custom message types, these classes must be registered with the `Serializer`. To ensure both client and server have consistent registrations, special services are provided.

### `SerializerMessageProtocol`

The `SerializerMessageProtocol` is a `MessageProtocol` implementation that uses the `Serializer` for encoding and decoding messages [jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java:40](). It uses a simple length + data format, where the first two bytes indicate the length of the serialized message [jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java:74-81](). The maximum message size is `Short.MAX_VALUE` (32767 bytes) [jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java:54]().

It can use either a `GreedyMessageBuffer` or `LazyMessageBuffer` for buffering incoming bytes.
*   `GreedyMessageBuffer`: Deserializes all complete messages as soon as byte data arrives [jme3-networking/src/main/java/com/jme3/network/base/protocol/GreedyMessageBuffer.java:44-52]().
*   `LazyMessageBuffer`: Buffers the raw byte data for complete messages and deserializes them only when `pollMessage()` is called [jme3-networking/src/main/java/com/jme3/network/base/protocol/LazyMessageBuffer.java:44-50](). This is the default behavior [jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java:105-106]().

### `ServerSerializerRegistrationsService`

This service runs on the server and is responsible for compiling all registered `Serializer` classes into a `SerializerRegistrationsMessage` [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java:66](). When a new client connects, this message is sent to the client to ensure it has the same serializer registrations as the server [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java:74-75]().

### `ClientSerializerRegistrationsService`

This service runs on the client. It listens for `SerializerRegistrationsMessage`s from the server. Upon receiving such a message, it applies the registrations to its local `Serializer` instance, ensuring that the client can correctly deserialize messages from the server [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java:82-83](). It also ensures that `SerializerRegistrationsMessage` itself is registered so it can be received [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java:65-70]().

```mermaid
sequenceDiagram
    participant ServerApp as "Server Application"
    participant SrvSerializerRegSvc as "ServerSerializerRegistrationsService"
    participant ClientApp as "Client Application"
    participant CliSerializerRegSvc as "ClientSerializerRegistrationsService"
    participant Network as "Network"

    ServerApp->>SrvSerializerRegSvc: Add `ServerSerializerRegistrationsService`
    SrvSerializerRegSvc->>SrvSerializerRegSvc: `onInitialize()`: Register `SerializerRegistrationsMessage`
    SrvSerializerRegSvc->>SrvSerializerRegSvc: `start()`: `Serializer.compile()`
    ClientApp->>CliSerializerRegSvc: Add `ClientSerializerRegistrationsService`
    CliSerializerRegSvc->>CliSerializerRegSvc: `onInitialize()`: Register `SerializerRegistrationsMessage`
    CliSerializerRegSvc->>CliSerializerRegSvc: Add `MessageListener` for `SerializerRegistrationsMessage`
    ClientApp->>Network: Connect to Server
    Network->>ServerApp: New `HostedConnection`
    ServerApp->>SrvSerializerRegSvc: `connectionAdded(hc)`
    SrvSerializerRegSvc->>Network: Send `SerializerRegistrationsMessage.INSTANCE` to client
    Network->>CliSerializerRegSvc: `SerializerRegistrationsMessage` received
    CliSerializerRegSvc->>CliSerializerRegSvc: `messageReceived()`: `msg.registerAll()`
    CliSerializerRegSvc->>ClientApp: Serializer registrations updated
```
**Diagram: Serializer Registration Flow**
Sources: [jme3-networking/src/main/java/com/jme3/network/base/protocol/SerializerMessageProtocol.java](), [jme3-networking/src/main/java/com/jme3/network/base/protocol/GreedyMessageBuffer.java](), [jme3-networking/src/main/java/com/jme3/network/base/protocol/LazyMessageBuffer.java](), [jme3-networking/src/main/java/com/jme3/network/service/serializer/ServerSerializerRegistrationsService.java](), [jme3-networking/src/main/java/com/jme3/network/service/serializer/ClientSerializerRegistrationsService.java]()

---

# Page: Special Effects and GUI

# Special Effects and GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/animation/AnimChannel.java
- jme3-core/src/main/java/com/jme3/animation/AnimControl.java
- jme3-core/src/main/java/com/jme3/animation/Animation.java
- jme3-core/src/main/java/com/jme3/animation/AnimationUtils.java
- jme3-core/src/main/java/com/jme3/animation/AudioTrack.java
- jme3-core/src/main/java/com/jme3/animation/Bone.java
- jme3-core/src/main/java/com/jme3/animation/BoneTrack.java
- jme3-core/src/main/java/com/jme3/animation/EffectTrack.java
- jme3-core/src/main/java/com/jme3/animation/Skeleton.java
- jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java
- jme3-core/src/main/java/com/jme3/animation/SpatialTrack.java
- jme3-core/src/main/java/com/jme3/animation/Track.java
- jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java
- jme3-core/src/main/java/com/jme3/cinematic/KeyFrame.java
- jme3-core/src/main/java/com/jme3/cinematic/events/AbstractCinematicEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/AnimationEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/SoundEvent.java
- jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java
- jme3-core/src/main/java/com/jme3/effect/influencers/RadialParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/scene/control/BillboardControl.java
- jme3-core/src/main/java/com/jme3/scene/control/CameraControl.java
- jme3-core/src/main/java/com/jme3/scene/control/UpdateControl.java
- jme3-core/src/main/java/com/jme3/scene/debug/Arrow.java
- jme3-core/src/main/java/com/jme3/shadow/PssmShadowUtil.java
- jme3-core/src/main/java/com/jme3/util/xml/SAXUtil.java
- jme3-core/src/test/java/com/jme3/cinematic/CinematicTest.java
- jme3-examples/src/main/java/jme3test/effect/TestIssue1773.java
- jme3-examples/src/main/java/jme3test/material/TestColoredTexture.java
- jme3-networking/src/main/java/com/jme3/network/Network.java
- jme3-niftygui/src/main/java/com/jme3/cinematic/events/GuiEvent.java
- jme3-niftygui/src/main/java/com/jme3/cinematic/events/GuiTrack.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/RenderDeviceJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/RenderFontJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/RenderImageJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/SoundDeviceJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/SoundHandleJme.java

</details>



This section provides an overview of the systems used to enhance the visual and interactive experience of a jMonkeyEngine application. It covers the simulation of environmental phenomena via particle systems, the orchestration of scripted sequences through the Cinematic system, and the integration of 2D user interfaces.

## Particle Systems and Cinematics

The engine provides a robust framework for simulating non-rigid visual effects and scripted events. These systems allow developers to create dynamic environments ranging from simple fire effects to complex, multi-layered cutscenes.

### Particle Systems
The `ParticleEmitter` is a specialized `Geometry` that manages a collection of `Particle` objects [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:77-87](). It uses a `ParticleInfluencer` to define how particles behave over their lifetime (e.g., velocity, gravity, and color changes) [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:69-74](). Emitters are attached to the scene graph and can be controlled via a `ParticleEmitterControl` [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:114-116]().

### Cinematic Scripting
The `Cinematic` class acts as an `AppState` for composing and playing cutscenes [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:57-59](). It manages a `TimeLine` and schedules various `CinematicEvent` implementations, such as:
*   **`MotionEvent`**: Moves a `Spatial` along a `MotionPath` [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:55-57]().
*   **`AnimationEvent`**: Plays skeletal or spatial animations on a model [jme3-core/src/main/java/com/jme3/cinematic/events/AnimationEvent.java:47-50]().
*   **`SoundEvent`**: Triggers audio playback at specific timestamps [jme3-core/src/main/java/com/jme3/cinematic/events/SoundEvent.java:1-10]().

For details on configuration and implementation, see [Particle System and Cinematics](#9.1).

### Cinematic Entity Mapping
The following diagram illustrates how high-level cinematic concepts map to the underlying code entities.

| Concept | Code Entity |
| :--- | :--- |
| **Timeline Manager** | `com.jme3.cinematic.Cinematic` |
| **Path Following** | `com.jme3.cinematic.events.MotionEvent` |
| **Animation Trigger** | `com.jme3.cinematic.events.AnimationEvent` |
| **Particle Trigger** | `com.jme3.animation.EffectTrack` |

```mermaid
graph TD
    subgraph "Cinematic System"
        C["Cinematic (AppState)"] -- "manages" --> TL["TimeLine"]
        TL -- "schedules" --> CE["CinematicEvent (Interface)"]
    end

    subgraph "Event Implementations"
        CE <|-- ME["MotionEvent"]
        CE <|-- AE["AnimationEvent"]
        CE <|-- GE["GuiEvent"]
    end

    subgraph "Target Entities"
        ME -- "controls" --> S["Spatial"]
        AE -- "interacts with" --> AC["AnimControl / AnimComposer"]
        GE -- "triggers" --> N["Nifty (GUI)"]
    end
```
Sources: [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:90-101](), [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:61-71](), [jme3-core/src/main/java/com/jme3/cinematic/events/AnimationEvent.java:57-67]().

---

## GUI: NiftyGUI and Bitmap Fonts

jMonkeyEngine integrates NiftyGUI to provide a full-featured 2D user interface system. This integration allows for XML-defined layouts, styling, and interactive controls that overlay the 3D scene.

### NiftyGUI Integration
The bridge between the engine and the GUI library is the `NiftyJmeDisplay` class, which implements `SceneProcessor` to render the UI within the jME3 pipeline [jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java:58-60](). 
*   **Rendering**: `JmeBatchRenderBackend` handles the actual drawing, optimizing performance by batching UI elements into texture atlases [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:76-91]().
*   **Input**: `InputSystemJme` forwards mouse and keyboard events from jME's `InputManager` to NiftyGUI [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:53-64]().

### Text Rendering
Text in jME3 is handled via `BitmapFont` and `BitmapText`. These systems use sprite sheets (bitmap fonts) to render high-performance text in the 2D `GuiBucket` or as part of the 3D scene.

For details on UI creation and text management, see [GUI: NiftyGUI and Bitmap Fonts](#9.2).

### GUI System Architecture
The following diagram maps the GUI interaction layers from the input source to the rendering backend.

```mermaid
graph LR
    subgraph "Input Layer"
        IM["InputManager"] -- "raw events" --> ISJ["InputSystemJme"]
    end

    subgraph "Logic Layer"
        ISJ -- "consumes" --> N["Nifty (Core)"]
        N -- "updates" --> NJD["NiftyJmeDisplay"]
    end

    subgraph "Render Layer"
        NJD -- "delegates" --> JBRB["JmeBatchRenderBackend"]
        JBRB -- "draws" --> RM["RenderManager"]
    end
```
Sources: [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:120-130](), [jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java:118-129](), [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:132-148]().

---

## Sky Factory
The `SkyFactory` utility (located in `com.jme3.util`) is the primary way to create environmental backgrounds. It generates a `Spatial` (usually a large box or sphere) with a specialized material that renders a cubemap or a procedurally generated sky, ensuring it is always centered on the camera and rendered behind all other objects.

Sources: [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:1-10]() (Package context), [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:82-87]().

---

# Page: Particle System and Cinematics

# Particle System and Cinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/anim/util/HasLocalTransform.java
- jme3-core/src/main/java/com/jme3/anim/util/Weighted.java
- jme3-core/src/main/java/com/jme3/animation/AnimChannel.java
- jme3-core/src/main/java/com/jme3/animation/AnimControl.java
- jme3-core/src/main/java/com/jme3/animation/Animation.java
- jme3-core/src/main/java/com/jme3/animation/AnimationUtils.java
- jme3-core/src/main/java/com/jme3/animation/AudioTrack.java
- jme3-core/src/main/java/com/jme3/animation/Bone.java
- jme3-core/src/main/java/com/jme3/animation/BoneTrack.java
- jme3-core/src/main/java/com/jme3/animation/CompactArray.java
- jme3-core/src/main/java/com/jme3/animation/EffectTrack.java
- jme3-core/src/main/java/com/jme3/animation/Skeleton.java
- jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java
- jme3-core/src/main/java/com/jme3/animation/SpatialTrack.java
- jme3-core/src/main/java/com/jme3/animation/Track.java
- jme3-core/src/main/java/com/jme3/app/state/CompositeAppState.java
- jme3-core/src/main/java/com/jme3/asset/CloneableSmartAsset.java
- jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java
- jme3-core/src/main/java/com/jme3/cinematic/KeyFrame.java
- jme3-core/src/main/java/com/jme3/cinematic/MotionPathListener.java
- jme3-core/src/main/java/com/jme3/cinematic/events/AbstractCinematicEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/AnimEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/AnimationEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java
- jme3-core/src/main/java/com/jme3/cinematic/events/SoundEvent.java
- jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java
- jme3-core/src/main/java/com/jme3/effect/influencers/DefaultParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/effect/influencers/EmptyParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/effect/influencers/NewtonianParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/effect/influencers/ParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/effect/influencers/RadialParticleInfluencer.java
- jme3-core/src/main/java/com/jme3/effect/shapes/EmitterBoxShape.java
- jme3-core/src/main/java/com/jme3/effect/shapes/EmitterMeshVertexShape.java
- jme3-core/src/main/java/com/jme3/effect/shapes/EmitterPointShape.java
- jme3-core/src/main/java/com/jme3/effect/shapes/EmitterShape.java
- jme3-core/src/main/java/com/jme3/effect/shapes/EmitterSphereShape.java
- jme3-core/src/main/java/com/jme3/scene/control/BillboardControl.java
- jme3-core/src/main/java/com/jme3/scene/control/CameraControl.java
- jme3-core/src/main/java/com/jme3/scene/control/UpdateControl.java
- jme3-core/src/main/java/com/jme3/shadow/PssmShadowUtil.java
- jme3-core/src/main/java/com/jme3/util/xml/SAXUtil.java
- jme3-core/src/test/java/com/jme3/cinematic/CinematicTest.java
- jme3-examples/src/main/java/jme3test/animation/TestCinematic.java
- jme3-examples/src/main/java/jme3test/animation/TestJaime.java
- jme3-examples/src/main/java/jme3test/asset/TestAssetCache.java
- jme3-examples/src/main/java/jme3test/effect/TestIssue1773.java
- jme3-examples/src/main/java/jme3test/material/TestColoredTexture.java
- jme3-examples/src/main/java/jme3test/model/anim/TestAttachmentsNode.java
- jme3-networking/src/main/java/com/jme3/network/Network.java
- jme3-plugins/src/main/java/com/jme3/scene/plugins/IrBoneWeightIndex.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/lodcalc/DistanceLodCalculator.java

</details>



The jMonkeyEngine provides a robust framework for simulating dynamic visual phenomena through its particle system and orchestrating complex scripted sequences via the Cinematics system. These systems allow for high-level control over visual effects, camera movements, and object animations.

## Particle System

The particle system is centered around the `ParticleEmitter`, which is a specialized `Geometry` [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:77](). It manages a collection of `Particle` objects, simulating their lifecycle from emission to expiration.

### Core Components

| Class | Description |
| :--- | :--- |
| `ParticleEmitter` | The main Scene Graph node managing the simulation and rendering of particles [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:77](). |
| `Particle` | A data structure representing a single particle's state (position, velocity, life, size, color) [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:87](). |
| `EmitterShape` | Defines the spatial volume where particles are born [jme3-core/src/main/java/com/jme3/effect/shapes/EmitterShape.java:39](). |
| `ParticleInfluencer` | Determines the initial velocity and direction of particles upon emission [jme3-core/src/main/java/com/jme3/effect/influencers/ParticleInfluencer.java:39](). |
| `ParticleMesh` | The underlying mesh representation (Point or Quad) used for rendering [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:84](). |

### Particle Lifecycle and Influencers

When a particle is emitted, the `ParticleEmitter` uses its assigned `EmitterShape` to determine the birth position [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:656-658](). The `ParticleInfluencer` then calculates the initial velocity [jme3-core/src/main/java/com/jme3/effect/influencers/DefaultParticleInfluencer.java:65-68]().

#### Influencer Types
*   **DefaultParticleInfluencer**: Particles move in a specific direction with configurable variation [jme3-core/src/main/java/com/jme3/effect/influencers/DefaultParticleInfluencer.java:47-49]().
*   **NewtonianParticleInfluencer**: Calculates velocity based on the surface normals of the emitter shape [jme3-core/src/main/java/com/jme3/effect/influencers/NewtonianParticleInfluencer.java:45-48]().
*   **RadialParticleInfluencer**: Particles fly outward from a central point [jme3-core/src/main/java/com/jme3/effect/influencers/RadialParticleInfluencer.java:41]().

### Emitter Shapes
Emitter shapes define the "source" of the effect:
*   **EmitterPointShape**: All particles originate from a single Vector3f point [jme3-core/src/main/java/com/jme3/effect/shapes/EmitterPointShape.java:41]().
*   **EmitterSphereShape**: Particles are born within a spherical volume [jme3-core/src/main/java/com/jme3/effect/shapes/EmitterSphereShape.java:44-47]().
*   **EmitterBoxShape**: Particles originate from within a defined bounding box [jme3-core/src/main/java/com/jme3/effect/shapes/EmitterBoxShape.java:42]().
*   **EmitterMeshVertexShape**: Particles are emitted from the vertices of a provided mesh [jme3-core/src/main/java/com/jme3/effect/shapes/EmitterMeshVertexShape.java:45]().

### Diagram: Particle System Architecture
```mermaid
graph TD
    subgraph "Particle System"
        PE["ParticleEmitter (Geometry)"] --> PM["ParticleMesh"]
        PE --> PI["ParticleInfluencer (Interface)"]
        PE --> ES["EmitterShape (Interface)"]
        PE --> PEC["ParticleEmitterControl (Control)"]
    end

    ES -- "getRandomPoint()" --> P["Particle State"]
    PI -- "influenceParticle()" --> P
    PEC -- "update(tpf)" --> PE
    
    subgraph "Influencer Implementations"
        PII["DefaultParticleInfluencer"]
        NPI["NewtonianParticleInfluencer"]
        RPI["RadialParticleInfluencer"]
    end
    
    subgraph "Shape Implementations"
        EPS["EmitterPointShape"]
        ESS["EmitterSphereShape"]
        EBS["EmitterBoxShape"]
    end

    PII -.-> PI
    NPI -.-> PI
    RPI -.-> PI
    EPS -.-> ES
    ESS -.-> ES
    EBS -.-> ES
```
**Sources:** [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:77-114](), [jme3-core/src/main/java/com/jme3/effect/influencers/DefaultParticleInfluencer.java:52](), [jme3-core/src/main/java/com/jme3/effect/shapes/EmitterSphereShape.java:47]()

---

## Cinematics System

The `Cinematic` system is an `AppState` designed for creating scripted sequences or cutscenes [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:90](). It manages a `TimeLine` and triggers `CinematicEvent` objects at specific timestamps [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:94-96]().

### Cinematic Events

All actions in a cutscene are represented as `CinematicEvent` objects. The base class `AbstractCinematicEvent` provides common functionality for duration, speed, and looping [jme3-core/src/main/java/com/jme3/cinematic/events/AbstractCinematicEvent.java:46]().

#### Key Event Types
*   **AnimEvent**: Plays an animation clip using the modern `AnimComposer` system [jme3-core/src/main/java/com/jme3/cinematic/events/AnimEvent.java:54]().
*   **MotionEvent**: Moves a spatial along a `MotionPath` [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:61]().
*   **SoundEvent**: Triggers audio playback at a specific time in the sequence [jme3-core/src/main/java/com/jme3/cinematic/events/SoundEvent.java:48]().
*   **CameraEvent**: Switches the active camera or manages camera transitions [jme3-core/src/main/java/com/jme3/cinematic/events/CameraEvent.java:46]().

### Motion Paths and Navigation

The `MotionPath` defines a complex spline or linear path in 3D space [jme3-core/src/main/java/com/jme3/cinematic/MotionPath.java:54](). A `MotionEvent` is used to bind a `Spatial` to this path.

#### MotionEvent Configuration
A `MotionEvent` can control the orientation of the spatial as it moves using the `Direction` enum [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:82]():
*   **Path**: The spatial faces the direction of the path's tangent [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:90]().
*   **LookAt**: The spatial constantly faces a specific target point [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:104]().
*   **Rotation**: The spatial maintains a fixed rotation relative to the path [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:98]().

### Diagram: Cinematic Execution Flow
```mermaid
sequenceDiagram
    participant CM as Cinematic (AppState)
    participant TL as TimeLine
    participant AE as AnimEvent
    participant ME as MotionEvent
    participant MP as MotionPath

    CM->>TL: "update(tpf)"
    TL->>CM: "getKeyFrameAtTime(time)"
    CM->>AE: "onPlay()"
    AE->>AC: "composer.setCurrentAction(name)"
    CM->>ME: "internalUpdate(tpf)"
    ME->>MP: "getInterpolatedValue(distance)"
    MP-->>ME: "Vector3f position"
    ME->>S: "spatial.setLocalTranslation(position)"
```
**Sources:** [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:173-184](), [jme3-core/src/main/java/com/jme3/cinematic/events/MotionEvent.java:177-195](), [jme3-core/src/main/java/com/jme3/cinematic/events/AnimEvent.java:137-155]()

---

## Technical Implementation Details

### Particle Update Loop
The `ParticleEmitter` update cycle occurs within `updateFromControl(float tpf)` [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:616]().
1.  **Emission**: If enabled, new particles are spawned based on `particlesPerSec` [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:628-634]().
2.  **Simulation**: Each active particle's position is updated by its velocity, and velocity is modified by gravity [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:680-685]().
3.  **Color/Size Interpolation**: Particle properties are interpolated between `startColor`/`endColor` and `startSize`/`endSize` based on the particle's remaining life [jme3-core/src/main/java/com/jme3/effect/ParticleEmitter.java:690-705]().

### Cinematic Orchestration
The `Cinematic` class manages event scheduling through two primary methods:
*   `addCinematicEvent(float time, CinematicEvent event)`: Places an event at an absolute time on the timeline [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:234]().
*   `enqueueCinematicEvent(CinematicEvent event)`: Places an event immediately after the previously enqueued event [jme3-core/src/main/java/com/jme3/cinematic/Cinematic.java:248]().

### Legacy Animation Support
While the modern system uses `AnimComposer` and `AnimEvent`, jMonkeyEngine maintains legacy support for `AnimControl` and `SkeletonControl` [jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java:64](). `AnimationEvent` (deprecated) is used to trigger these legacy animations within a `Cinematic` [jme3-core/src/main/java/com/jme3/cinematic/events/AnimationEvent.java:57]().

| Legacy Class | Modern Equivalent |
| :--- | :--- |
| `AnimControl` | `AnimComposer` |
| `SkeletonControl` | `SkinningControl` |
| `AnimationEvent` | `AnimEvent` |
| `Bone` | `Joint` |

**Sources:** [jme3-core/src/main/java/com/jme3/animation/SkeletonControl.java:61-64](), [jme3-core/src/main/java/com/jme3/cinematic/events/AnimationEvent.java:54-57](), [jme3-core/src/main/java/com/jme3/animation/Bone.java:70-73]()

---

# Page: GUI: NiftyGUI and Bitmap Fonts

# GUI: NiftyGUI and Bitmap Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-core/src/main/java/com/jme3/animation/PoseTrack.java
- jme3-core/src/main/java/com/jme3/font/BitmapFont.java
- jme3-core/src/main/java/com/jme3/font/BitmapText.java
- jme3-core/src/main/java/com/jme3/font/GlyphParser.java
- jme3-core/src/main/java/com/jme3/font/LetterQuad.java
- jme3-core/src/main/java/com/jme3/font/Letters.java
- jme3-core/src/main/java/com/jme3/scene/debug/Arrow.java
- jme3-examples/src/main/java/jme3test/app/state/TestAppStates.java
- jme3-examples/src/main/java/jme3test/gui/TestBitmapFontAlignment.java
- jme3-examples/src/main/java/jme3test/gui/TestRtlBitmapText.java
- jme3-examples/src/main/java/jme3test/niftygui/StartScreenController.java
- jme3-examples/src/main/java/jme3test/niftygui/TestIssue99.java
- jme3-examples/src/main/java/jme3test/niftygui/TestNiftyExamples.java
- jme3-examples/src/main/java/jme3test/niftygui/TestNiftyGui.java
- jme3-examples/src/main/java/jme3test/niftygui/TestNiftyToMesh.java
- jme3-examples/src/main/java/jme3test/post/TestFBOPassthrough.java
- jme3-examples/src/main/java/jme3test/post/TestPostFiltersCompositing.java
- jme3-examples/src/main/java/jme3test/post/TestRenderToCubemap.java
- jme3-examples/src/main/java/jme3test/post/TestRenderToTexture.java
- jme3-examples/src/main/java/jme3test/texture/TestImageRaster.java
- jme3-examples/src/main/resources/Interface/Nifty/test-issue-99.xml
- jme3-jogg/build.gradle
- jme3-lwjgl/build.gradle
- jme3-niftygui/build.gradle
- jme3-niftygui/src/main/java/com/jme3/cinematic/events/GuiEvent.java
- jme3-niftygui/src/main/java/com/jme3/cinematic/events/GuiTrack.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/RenderDeviceJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/RenderFontJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/RenderImageJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/SoundDeviceJme.java
- jme3-niftygui/src/main/java/com/jme3/niftygui/SoundHandleJme.java
- jme3-testdata/build.gradle
- jme3-testdata/src/main/resources/Interface/Nifty/HelloJme.xml

</details>



This page covers the integration of the NiftyGUI library for 2D user interfaces and the native jMonkeyEngine `BitmapFont` system for in-game text rendering. It details the architecture of the Nifty-jME3 bridge and the underlying text layout engine.

## NiftyGUI Integration

jMonkeyEngine integrates NiftyGUI through the `jme3-niftygui` module [jme3-niftygui/build.gradle:1-6](). The primary entry point for this integration is the `NiftyJmeDisplay` class, which implements `SceneProcessor` to inject GUI rendering into the jME3 pipeline [jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java:58]().

### NiftyJmeDisplay and Rendering Backends

`NiftyJmeDisplay` manages the lifecycle of the Nifty environment, bridging jME3's `AssetManager`, `InputManager`, and `RenderManager` to Nifty's SPI (Service Provider Interface) [jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java:61-70]().

The engine supports two rendering strategies for Nifty:
1.  **Batched Rendering (Standard):** Uses `JmeBatchRenderBackend` to group GUI elements into texture atlases, significantly reducing draw calls [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:76]().
2.  **Legacy/Standard Rendering:** Uses `RenderDeviceJme` for direct rendering of Nifty elements [jme3-niftygui/src/main/java/com/jme3/niftygui/RenderDeviceJme.java:63]().

### Data Flow: Bridge Architecture

The following diagram illustrates how NiftyGUI entities map to jME3 implementation classes.

```mermaid
graph TD
    subgraph "Nifty GUI SPI"
        NiftyCore["Nifty Core"]
        NiftyInput["InputSystem"]
        NiftyRender["RenderDevice"]
        NiftySound["SoundDevice"]
    end

    subgraph "jME3 Implementation (jme3-niftygui)"
        NJDisplay["NiftyJmeDisplay"]
        ISJme["InputSystemJme"]
        RDJme["RenderDeviceJme"]
        BRB["JmeBatchRenderBackend"]
        SDJme["SoundDeviceJme"]
    end

    subgraph "jME3 Core Systems"
        AssetMgr["AssetManager"]
        InputMgr["InputManager"]
        RenderMgr["RenderManager"]
    end

    NJDisplay --> ISJme
    NJDisplay --> BRB
    NJDisplay --> SDJme
    
    ISJme -.-> InputMgr
    BRB -.-> RenderMgr
    NJDisplay -.-> AssetMgr
    
    NiftyCore --> NJDisplay
    NiftyInput --> ISJme
    NiftyRender --> BRB
    NiftySound --> SDJme
```

**Sources:**
* [jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java:58-72]()
* [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:76-92]()
* [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:53-63]()

### Input Handling

`InputSystemJme` implements both Nifty's `InputSystem` and jME3's `RawInputListener` [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:53](). It captures raw events from the `InputManager` and converts them into Nifty-compatible events.

Key behaviors:
*   **Coordinate Conversion:** Converts jME3's bottom-left origin to Nifty's top-left origin using the viewport height [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:98-104]().
*   **Event Consumption:** If Nifty consumes a mouse event (e.g., clicking a button), the event is marked as consumed via `evt.setConsumed()` to prevent it from propagating to the game world [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:120-133]().

**Sources:**
* [jme3-niftygui/src/main/java/com/jme3/niftygui/InputSystemJme.java:53-133]()

---

## Bitmap Font System

The `BitmapFont` system is the native jME3 solution for 3D and 2D text rendering. It utilizes textures (font pages) containing glyphs and a definition file (usually `.fnt`) to map characters to UV coordinates.

### Core Components

| Class | Responsibility |
| :--- | :--- |
| `BitmapFont` | Manages the `BitmapCharacterSet` and an array of `Material` pages [com/jme3/font/BitmapFont.java:51](). |
| `BitmapText` | A `Spatial` (Node) that displays text. It manages `BitmapTextPage` children for each font texture [com/jme3/font/BitmapText.java:53](). |
| `Letters` | Handles the logical layout, word wrapping, and alignment of `LetterQuad` objects [com/jme3/font/Letters.java:45](). |
| `LetterQuad` | Represents a single character quad with specific UVs, position, and color [com/jme3/font/LetterQuad.java](). |

### Text Layout and Refresh Logic

When `BitmapText.setText()` is called, it triggers a refresh of the internal `Letters` object [jme3-core/src/main/java/com/jme3/font/BitmapText.java:179-185](). The `Letters` class iterates through characters, applying:
1.  **Glyph Parsing:** Optional support for cursive fonts or special character handling via `GlyphParser` [jme3-core/src/main/java/com/jme3/font/Letters.java:77-79]().
2.  **Color Tags:** Parsing of in-string color codes (e.g., `#f00#Red Text`) [jme3-core/src/main/java/com/jme3/font/Letters.java:68-69]().
3.  **Line Wrapping:** Supports `Character`, `Word`, `NoWrap`, and `Clip` modes [jme3-core/src/main/java/com/jme3/font/Letters.java:124-170]().

```mermaid
graph LR
    subgraph "Layout Process"
        BT["BitmapText.setText()"] --> L_Init["Letters.setText()"]
        L_Init --> CT["ColorTags.setText()"]
        CT --> LP["GlyphParser.parse()"]
        LP --> LQ_Gen["Generate LetterQuads"]
        LQ_Gen --> L_Update["Letters.update()"]
    end

    subgraph "Wrapping Logic"
        L_Update --> WrapCheck{"Wrap Mode?"}
        WrapCheck -- Word --> WordWrap["Search last blank"]
        WrapCheck -- Character --> CharWrap["Break at boundary"]
        WrapCheck -- NoWrap --> Ellipsis["Apply Ellipsis (...)"]
    end

    subgraph "Scene Graph"
        L_Update --> BTP["BitmapTextPage (Geometry)"]
        BTP --> Mesh["Update Mesh Buffers"]
    end
```

**Sources:**
* [jme3-core/src/main/java/com/jme3/font/BitmapText.java:53-110]()
* [jme3-core/src/main/java/com/jme3/font/Letters.java:45-103]()
* [jme3-core/src/main/java/com/jme3/font/Letters.java:113-170]()

### Right-to-Left (RTL) Support

The system supports RTL languages (like Arabic or Hebrew). RTL must be enabled on the `BitmapFont` instance [jme3-core/src/main/java/com/jme3/font/BitmapFont.java:144-147](). When `BitmapText` is initialized with an RTL font, the `Letters` layout engine reverses character placement and alignment logic [jme3-core/src/main/java/com/jme3/font/BitmapText.java:99-110]().

**Sources:**
* [jme3-core/src/main/java/com/jme3/font/BitmapFont.java:134-147]()
* [jme3-examples/src/main/java/jme3test/gui/TestRtlBitmapText.java:57-65]()

---

## Batch Rendering Backend

The `JmeBatchRenderBackend` is critical for NiftyGUI performance. Instead of rendering every UI element as a separate `Geometry`, it manages a `textureAtlas` [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:91]().

### Texture Management
When Nifty requests a texture load, the backend:
1.  Loads the image via `AssetManager`.
2.  Allocates space in a `Texture2D` atlas.
3.  Uploads the pixel data using `ImageRaster` or direct `Renderer` calls [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:186-210]().

### Frame Lifecycle
1.  **`beginFrame()`**: Clears previous batches and executes pending texture modifications that required a valid `Renderer` context [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:132-148]().
2.  **`renderBatch()`**: Aggregates vertex data (positions, colors, UVs) into buffers.
3.  **`endFrame()`**: Finalizes the rendering for the current frame [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:151-153]().

**Sources:**
* [jme3-niftygui/src/main/java/com/jme3/niftygui/JmeBatchRenderBackend.java:76-153]()
* [jme3-niftygui/src/main/java/com/jme3/niftygui/NiftyJmeDisplay.java:118-129]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/jacoco/jacoco-custom.css
- config/jacoco/prettify-custom.css
- gradle/jacoco.gradle
- jme3-core/src/test/groovy/com/jme3/app/state/AppStateManagerTest.groovy
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportLogCapture.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/OffScreenshotAppState.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/PixelSamenessDegree.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScenarioScreenshotRecorder.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestResolution.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestType.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/effects/TestExplosionEffect.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/effects/TestIssue1773.java
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.effects.TestIssue1773.testIssue1773_worldSpace_f45.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.material.TestSimpleBumps.testSimpleBumps_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.material.TestSimpleBumps.testSimpleBumps_f60.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromAbove_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromFront_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromRight_f1.png

</details>



The jMonkeyEngine testing infrastructure is designed to ensure engine stability across multiple platforms and hardware configurations. It combines standard unit testing with a specialized visual regression framework and a centralized test data module.

## Overview of Testing Approach

The engine utilizes a multi-layered testing strategy:
1.  **Unit Tests**: Standard JUnit and Spock tests for core logic, math, and utility classes.
2.  **Visual Regression (Screenshot Tests)**: A custom framework that renders scenes to off-screen buffers and compares them against "gold standard" images to detect rendering regressions.
3.  **Integration Examples**: The `jme3-examples` module serves as both a learning resource and a manual integration test suite.
4.  **Automated CI Reporting**: Aggregated JaCoCo code coverage and ExtentReports for visual diffs are generated during the build process [README.md:141-155]().

### Testing Architecture
The following diagram illustrates the relationship between the test framework components and the core engine.

"Testing System Architecture"
```mermaid
graph TD
    subgraph "Test Execution Space"
        A["ScreenshotTest"] -- "configures" --> B["TestDriver"]
        B -- "attaches" --> C["OffScreenshotAppState"]
        B -- "manages" --> D["App (SimpleApplication)"]
    end

    subgraph "Verification Space"
        B -- "uses" --> E["ScenarioScreenshotRecorder"]
        E -- "compares" --> F["Gold Standard Images (.png)"]
        B -- "reports to" --> G["ExtentReportExtension"]
    end

    subgraph "Code Entities"
        D -- "inherits" --> H["com.jme3.app.SimpleApplication"]
        C -- "overrides" --> I["com.jme3.renderer.Renderer"]
    end
```
Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:46-130](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:81-171](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java:45-64]()

## Visual Regression Framework

The screenshot testing framework allows developers to verify that changes to the rendering pipeline (shaders, light calculations, post-processing) do not introduce visual artifacts.

*   **TestDriver**: The central controller that injects screenshot logic into the application lifecycle. It pauses the test thread, captures frames, and performs comparisons [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:74-81]().
*   **OffScreenshotAppState**: Manages the off-screen rendering process by overriding the main `FrameBuffer` with a `renderTexture` [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:152-171]().
*   **PixelSamenessDegree**: Defines tolerance levels for image comparison, ranging from `SAME` to `EXTREMELY_DIFFERENT`, allowing for minor variations across different GPU architectures [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/PixelSamenessDegree.java:39-48]().
*   **ExtentReport Integration**: Generates a visual HTML report (`ScreenshotDiffReport.html`) that captures console logs and displays side-by-side comparisons of expected vs. actual results [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java:51-67]().

For details, see [Screenshot Test Framework](#10.1).

## Test Data and Examples

The engine maintains a dedicated module for assets used in testing to keep the core library lightweight.

*   **jme3-testdata**: Contains models (GLTF, OBJ), textures, and sounds specifically curated for unit and screenshot tests.
*   **jme3-examples**: A collection of over 200 functional examples. These can be run via Gradle using `./gradlew runExamples` or targeted individually with the `-Pexample` property [README.md:114-127]().
*   **TestChooser**: A GUI utility that allows developers to browse and launch examples across various categories like `jme3test.light`, `jme3test.material`, and `jme3test.post` [README.md:122-123]().

For details, see [Test Data and Examples](#10.2).

## Code Entities and Their Roles

| Class/Entity | Role | Source |
| :--- | :--- | :--- |
| `App` | Extends `SimpleApplication` with fixed-step `IsoTimer(60)` for deterministic testing. | [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java:45-57]() |
| `ScreenshotTest` | Fluent API for configuring resolution, frames to capture, and test types. | [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:46-92]() |
| `ExtentReportLogCapture` | Redirects `System.out` and `System.err` to the test report. | [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportLogCapture.java:45-62]() |
| `jacoco.gradle` | Configures the aggregation of coverage data across all submodules. | [gradle/jacoco.gradle:1-10]() |

"Testing Lifecycle"
```mermaid
sequenceDiagram
    participant JUnit as JUnit Engine
    participant ST as ScreenshotTest
    participant TD as TestDriver
    participant App as App (SimpleApplication)
    participant Rep as ExtentReportExtension

    JUnit->>ST: run()
    ST->>TD: bootAppForTest()
    TD->>App: start()
    App->>TD: initialize()
    TD->>App: attach(OffScreenshotAppState)
    loop Every Tick
        App->>TD: update()
        alt Tick matches framesToTakeScreenshotsOn
            TD->>App: takeScreenshot()
        end
    end
    TD->>App: stop()
    TD->>Rep: testSuccessful/testFailed
```
Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:103-114](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:124-144](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java:82-89]()

---

# Page: Screenshot Test Framework

# Screenshot Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/dependabot.yml
- .github/workflows/bounty.yml
- .github/workflows/format.yml
- .github/workflows/screenshot-test-comment.yml
- jme3-screenshot-tests/README.md
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/App.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportLogCapture.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/OffScreenshotAppState.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/PixelSamenessDegree.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScenarioScreenshotRecorder.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestResolution.java
- jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestType.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/animation/TestIssue2076.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/animation/TestMotionPath.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/effects/TestExplosionEffect.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/effects/TestIssue1773.java
- jme3-screenshot-tests/src/test/java/org/jmonkeyengine/screenshottests/material/TestSimpleBumps.java
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.animation.TestIssue2076.testIssue2076_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.animation.TestMotionPath.testMotionPath_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.animation.TestMotionPath.testMotionPath_f60.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.effects.TestIssue1773.testIssue1773_localSpace_f45.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.effects.TestIssue1773.testIssue1773_worldSpace_f45.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRLighting.testPBRLighting_DefaultDirectionalLight_f12.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRLighting.testPBRLighting_HighRoughness_f12.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRLighting.testPBRLighting_LowRoughness_f12.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRLighting.testPBRLighting_UpdatedDirectionalLight_f12.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRSimple.testPBRSimple_WithRealtimeBaking_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRSimple.testPBRSimple_WithoutRealtimeBaking_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.material.TestSimpleBumps.testSimpleBumps_f10.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.material.TestSimpleBumps.testSimpleBumps_f60.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromAbove_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromFront_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.model.shape.TestBillboard.testBillboard_fromRight_f1.png
- jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.post.TestFog.testFog_f1.png

</details>



The Screenshot Test Framework is a specialized visual regression testing system designed to ensure visual consistency across jMonkeyEngine updates. It functions as a "visual unit test" suite, capturing frame-perfect snapshots of engine features and comparing them against committed reference images.

## Core Architecture

The framework operates by intercepting the jMonkeyEngine rendering pipeline, redirecting output to an off-screen buffer, and performing pixel-by-pixel comparisons.

### System Overview Diagram
The following diagram illustrates the relationship between the test configuration and the engine runtime entities.

"Screenshot Test Entity Mapping"
```mermaid
graph TD
    subgraph "Configuration Space"
        ST["ScreenshotTest (Class)"]
        SC["Scenario (Class)"]
        TT["TestType (Enum)"]
    end

    subgraph "Execution Space"
        TD["TestDriver (BaseAppState)"]
        APP["App (SimpleApplication)"]
        OSS["OffScreenshotAppState (AppState)"]
        SSR["ScenarioScreenshotRecorder (Class)"]
    end

    ST -- "configures" --> TD
    ST -- "defines" --> SC
    TD -- "manages" --> APP
    TD -- "attaches" --> OSS
    TD -- "records via" --> SSR
    OSS -- "captures from" --> FB["FrameBuffer (jme3-core)"]
```
Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:46-130](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:81-171]()

## Key Components

### ScreenshotTest Annotation & Configuration
Tests are configured using a fluent API in the `ScreenshotTest` class. It allows developers to define:
*   **Scenarios**: Multiple setups to compare (e.g., testing if two different material techniques produce identical results) [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:51-54]().
*   **Frames**: Specific frame numbers (ticks) at which to capture images [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:74-78]().
*   **Resolution**: Standardized viewport size for consistent comparison [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:88-91]().

### TestDriver
The `TestDriver` is a `BaseAppState` that manages the test lifecycle [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:81](). It:
1.  Overrides the main `FrameBuffer` with an off-screen buffer [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:160-167]().
2.  Increments a `tick` counter every update [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:143]().
3.  Triggers image capture when the `tick` matches `framesToTakeScreenshotsOn` [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:127-136]().
4.  Terminates the application once all screenshots are collected [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:138-141]().

### OffScreenshotAppState
This component handles the actual extraction of pixel data from the GPU. It uses the `renderTexture` and `offBuffer` initialized by the `TestDriver` to capture the scene without requiring a physical window [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:165]().

## Comparison Logic and Tolerance

The framework uses `PixelSamenessDegree` to define how strictly images must match. This accounts for minor variations in GPU rasterization across different hardware.

### Tolerance Levels
| Level | Description |
| :--- | :--- |
| `MUST_PASS` | Standard test; must match the reference image within tolerance [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:48-49](). |
| `NON_DETERMINISTIC` | Tests known to have slight variations; flagged for manual review [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:95](). |
| `KNOWN_BAD` | Tests that currently fail but are documented as broken [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:91-93](). |

Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/TestDriver.java:85-96]()

## CI Integration and Reporting

The framework is integrated into the GitHub Actions pipeline to provide automated feedback on Pull Requests.

### Data Flow: Capture to Report
"Screenshot Test Reporting Pipeline"
```mermaid
sequenceDiagram
    participant GHA as GitHub Action (Build)
    participant TD as TestDriver
    participant SSR as ScenarioScreenshotRecorder
    participant ER as ExtentReportExtension
    participant Artifact as GHA Artifacts

    GHA->>TD: bootAppForTest()
    TD->>SSR: recordScreenshot(scenario, tick, path)
    TD->>TD: compare(actual, expected)
    TD->>ER: getCurrentTest().fail/pass()
    ER->>ER: flush() to ScreenshotDiffReport.html
    GHA->>Artifact: Upload "screenshot-test-report"
    Note over GHA, Artifact: screenshot-test-comment.yml monitors status
```
Sources: [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java:51-111](), [.github/workflows/screenshot-test-comment.yml:118-121]()

### ExtentReport Integration
The `ExtentReportExtension` implements JUnit 5 lifecycle callbacks (`BeforeAllCallback`, `AfterAllCallback`, `TestWatcher`) to generate a visual HTML report located at `build/reports/ScreenshotDiffReport.html` [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ExtentReportExtension.java:51-64]().

### PR Commenting System
A dedicated workflow, `screenshot-test-comment.yml`, monitors the results of the screenshot tests. If a failure is detected, it automatically posts a comment on the PR with:
1.  A direct download link to the `screenshot-test-report` artifact [.github/workflows/screenshot-test-comment.yml:119]().
2.  Instructions for reviewing "changed-images" in the build directory [.github/workflows/screenshot-test-comment.yml:127]().
3.  Guidance on when to update reference images in `src/test/resources` [.github/workflows/screenshot-test-comment.yml:127-130]().

## Reference Image Management
Reference images are stored as PNG files in `jme3-screenshot-tests/src/test/resources/`. The file naming convention follows the pattern:
`[FullyQualifiedClassName].[MethodName]_[ScenarioName]_f[FrameNumber].png`

Examples:
*   `org.jmonkeyengine.screenshottests.light.pbr.TestPBRSimple.testPBRSimple_WithRealtimeBaking_f10.png` [jme3-screenshot-tests/src/test/resources/org.jmonkeyengine.screenshottests.light.pbr.TestPBRSimple.testPBRSimple_WithRealtimeBaking_f10.png:1]()
*   `org.jmonkeyengine.screenshottests.animation.TestMotionPath.testMotionPath_f60.png`

**Note:** It is mandatory that reference images are generated on the CI infrastructure, as local GPU drivers often produce subtle pixel differences that cause CI failures [.github/workflows/screenshot-test-comment.yml:132]().

Sources: [.github/workflows/screenshot-test-comment.yml:113-134](), [jme3-screenshot-tests/src/main/java/org/jmonkeyengine/screenshottests/testframework/ScreenshotTest.java:117-124]()

---

# Page: Test Data and Examples

# Test Data and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- .gitignore
- README.md
- build.gradle
- common.gradle
- config/jacoco/jacoco-custom.css
- config/jacoco/prettify-custom.css
- gradle.properties
- gradle/jacoco.gradle
- gradle/libs.versions.toml
- jme3-android/build.gradle
- jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java
- jme3-core/build.gradle
- jme3-core/src/main/java/com/jme3/system/JmeSystem.java
- jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java
- jme3-core/src/main/java/com/jme3/system/JmeVersion.java
- jme3-core/src/main/java/com/jme3/system/Platform.java
- jme3-core/src/test/groovy/com/jme3/app/state/AppStateManagerTest.groovy
- jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java
- jme3-desktop/src/test/java/com/jme3/system/NativeLibraryLoaderTest.java
- jme3-examples/build.gradle
- jme3-examples/src/main/java/jme3test/TestChooser.java
- jme3-examples/src/main/java/jme3test/TestChooserCli.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicPlayer.java
- jme3-ios-examples/build.gradle
- jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java
- jme3-jbullet/build.gradle
- jme3-lwjgl3/build.gradle
- jme3-lwjgl3/src/main/java/com/jme3/util/LWJGLSaferAllocMemoryAllocator.java
- jme3-nativeimage-plugin/build.gradle
- jme3-nativeimage-plugin/settings.gradle
- jme3-saferallocator/build.gradle
- jme3-terrain/build.gradle
- settings.gradle
- version.gradle

</details>



This page provides a technical overview of the `jme3-testdata` and `jme3-examples` modules. These modules serve as the primary resource for engine verification, providing a standardized set of assets (models, textures, sounds) and a comprehensive suite of example applications that demonstrate engine features and prevent regressions.

## jme3-testdata Module

The `jme3-testdata` module is a dedicated asset repository included in the engine's project structure [settings.gradle:108-108](). It contains the binary and text-based assets required by the automated test suite and the interactive examples.

### Asset Organization
Assets within this module are organized by type and format to support various engine subsystems:
*   **Models:** Includes Ogre3D XML, glTF 2.0, and Wavefront OBJ files used for verifying loaders.
*   **Textures:** Includes DDS, KTX, TGA, and HDR formats for testing texture compression and high-dynamic-range rendering.
*   **Audio:** WAV and OGG files used by the OpenAL audio renderer tests.
*   **Shaders/Materials:** J3M and J3MD files for material system verification.

### Data Flow for Asset Loading
The `jme3-testdata` module is typically added to the classpath of other modules during testing or execution. When an application (like `TestChooser`) runs, the `AssetManager` locates these resources via the classpath locator.

## jme3-examples Module

The `jme3-examples` module is the central repository for interactive tests and tutorials. It is configured as a subproject in the root build [settings.gradle:111-111]().

### Module Structure
The module is structured to support both standard Java execution and specialized platform execution (Android/iOS):
*   **Source Root:** `src/main/java/jme3test/` contains subpackages categorized by feature (e.g., `jme3test.audio`, `jme3test.light.pbr`, `jme3test.material`).
*   **HelloWorld Series:** A collection of introductory tutorials designed for onboarding.
*   **Native Image Support:** The module includes configuration for GraalVM native image generation [jme3-examples/build.gradle:9-10]().

### TestChooser and Discovery
The `TestChooser` is the primary entry point for desktop users. It provides a graphical interface to browse and launch examples.

#### Automated Class Discovery
To support environments where classpath scanning is restricted (like GraalVM), the build system generates a static list of test classes during the build process.

**Test Class Metadata Generation Flow**
The task `generateTestChooserClassList` scans the compiled output and produces metadata files [jme3-examples/build.gradle:24-89]().

| Output File | Purpose |
| :--- | :--- |
| `jme3test/test-classes.txt` | A plain text list of all classes containing "Test" in their name [jme3-examples/build.gradle:54-58](). |
| `reflect-config.json` | Reflection configuration for GraalVM native images [jme3-examples/build.gradle:85-87](). |
| `reachability-metadata.json` | Metadata for the GraalVM reachability listener [jme3-examples/build.gradle:73-75](). |

**Sources:** [jme3-examples/build.gradle:24-89](), [jme3-examples/src/main/java/jme3test/TestChooser.java](), [jme3-examples/src/main/java/jme3test/TestChooserCli.java]()

## Running Examples

The engine provides several Gradle tasks to execute examples across different platforms.

### Desktop Execution
The default `run` task launches the `TestChooser` [jme3-examples/build.gradle:12-12]().
*   **Task:** `./gradlew run` or `./gradlew :jme3-examples:run` [build.gradle:117-120]().
*   **Specific Example:** Use the `example` property to bypass the chooser:
    `./gradlew runExamples -Pexample=jme3test.light.pbr.TestPBRSimple` [README.md:125-126]().

### Mobile Execution
Examples can be deployed to emulators or devices via dedicated tasks:
*   **Android:** `./gradlew runAndroidExamples` [build.gradle:122-132](). This requires the Android SDK to be configured in `local.properties` or via environment variables [settings.gradle:39-82]().
*   **iOS:** `./gradlew runIosExamples` [build.gradle:134-144]().

### Example Execution Logic
```mermaid
graph TD
    subgraph "Gradle Interface"
        A["./gradlew runExamples"] -- "-Pexample=..." --> B{"Property set?"}
    end

    subgraph "jme3-examples Logic"
        B -- "Yes" --> C["Set MainClass to Property"]
        B -- "No" --> D["Set MainClass to TestChooser"]
        C --> E["JavaExec Task"]
        D --> E
        E --> F["LwjglWindow/Display"]
    end

    subgraph "Asset Resolution"
        F --> G["AssetManager.loadModel()"]
        G --> H[("jme3-testdata.jar")]
    end
```
**Sources:** [build.gradle:117-146](), [jme3-examples/build.gradle:113-134](), [README.md:114-140]()

## Implementation Detail: TestChooser Discovery

The `TestChooser` uses the generated `test-classes.txt` as a fallback when dynamic classpath scanning is unavailable. This is critical for native image compatibility.

### Class Hierarchy and Identifiers

```mermaid
classDiagram
    class TestChooser {
        +main(args: String[])
        +findContents(packageName: String)
    }
    class TestChooserCli {
        +main(args: String[])
    }
    class generateTestChooserClassList {
        <<Gradle Task>>
        +allJme3TestClassNames: Set
        +launcherClassNames: Set
    }

    TestChooserCli ..> "test-classes.txt" : reads
    generateTestChooserClassList ..> "test-classes.txt" : writes
    TestChooser ..> "jme3test.*" : scans packages
```

**Sources:** [jme3-examples/build.gradle:12-23](), [jme3-examples/build.gradle:24-89](), [jme3-examples/src/main/java/jme3test/TestChooser.java](), [jme3-examples/src/main/java/jme3test/TestChooserCli.java]()

## Native Library Integration in Examples
When running examples like `TestMusicPlayer` [jme3-examples/src/main/java/jme3test/audio/TestMusicPlayer.java](), the engine must load native binaries for OpenAL or OpenGL. This is handled by the `NativeLibraryLoader` [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:73-73]().

1.  **Registration:** Default libraries are registered in a static block [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:93-95]().
2.  **Extraction:** On the first run, libraries are extracted from the classpath to a temporary folder [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:84-88]().
3.  **Loading:** The `System.load()` call is wrapped to handle platform-specific naming conventions (e.g., `.dll`, `.so`, `.dylib`) [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java]().

**Sources:** [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:51-136](), [jme3-lwjgl3/build.gradle:21-59]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- config/jacoco/jacoco-custom.css
- config/jacoco/prettify-custom.css
- gradle/jacoco.gradle
- jme3-android/src/main/java/com/jme3/renderer/android/AndroidGL.java
- jme3-core/src/main/java/com/jme3/anim/AnimClip.java
- jme3-core/src/main/java/com/jme3/anim/AnimComposer.java
- jme3-core/src/main/java/com/jme3/anim/AnimLayer.java
- jme3-core/src/main/java/com/jme3/anim/AnimTrack.java
- jme3-core/src/main/java/com/jme3/anim/AnimationMask.java
- jme3-core/src/main/java/com/jme3/anim/Armature.java
- jme3-core/src/main/java/com/jme3/anim/ArmatureMask.java
- jme3-core/src/main/java/com/jme3/anim/Joint.java
- jme3-core/src/main/java/com/jme3/anim/MatrixJointModelTransform.java
- jme3-core/src/main/java/com/jme3/anim/MorphControl.java
- jme3-core/src/main/java/com/jme3/anim/MorphTrack.java
- jme3-core/src/main/java/com/jme3/anim/SeparateJointModelTransform.java
- jme3-core/src/main/java/com/jme3/anim/TransformTrack.java
- jme3-core/src/main/java/com/jme3/anim/interpolator/AnimInterpolator.java
- jme3-core/src/main/java/com/jme3/anim/interpolator/AnimInterpolators.java
- jme3-core/src/main/java/com/jme3/anim/interpolator/FrameInterpolator.java
- jme3-core/src/main/java/com/jme3/anim/util/JointModelTransform.java
- jme3-core/src/main/java/com/jme3/input/event/JoyButtonEvent.java
- jme3-core/src/main/java/com/jme3/material/MatParam.java
- jme3-core/src/main/java/com/jme3/material/MatParamTexture.java
- jme3-core/src/main/java/com/jme3/material/Material.java
- jme3-core/src/main/java/com/jme3/material/MaterialDef.java
- jme3-core/src/main/java/com/jme3/material/RenderState.java
- jme3-core/src/main/java/com/jme3/material/Technique.java
- jme3-core/src/main/java/com/jme3/material/TechniqueDef.java
- jme3-core/src/main/java/com/jme3/renderer/RenderContext.java
- jme3-core/src/main/java/com/jme3/renderer/Renderer.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL3.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GL4.java
- jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java
- jme3-core/src/main/java/com/jme3/scene/AssetLinkNode.java
- jme3-core/src/main/java/com/jme3/scene/BatchNode.java
- jme3-core/src/main/java/com/jme3/scene/CameraNode.java
- jme3-core/src/main/java/com/jme3/scene/Geometry.java
- jme3-core/src/main/java/com/jme3/scene/GeometryGroupNode.java
- jme3-core/src/main/java/com/jme3/scene/LightNode.java
- jme3-core/src/main/java/com/jme3/scene/Mesh.java
- jme3-core/src/main/java/com/jme3/scene/Node.java
- jme3-core/src/main/java/com/jme3/scene/Spatial.java
- jme3-core/src/main/java/com/jme3/scene/instancing/InstancedGeometry.java
- jme3-core/src/main/java/com/jme3/scene/instancing/InstancedNode.java
- jme3-core/src/main/java/com/jme3/scene/mesh/MorphTarget.java
- jme3-core/src/main/java/com/jme3/shader/UniformBinding.java
- jme3-core/src/main/java/com/jme3/shader/UniformBindingManager.java
- jme3-core/src/main/java/com/jme3/shader/VarType.java
- jme3-core/src/main/java/com/jme3/system/NullRenderer.java
- jme3-core/src/main/java/com/jme3/util/BufferInputStream.java
- jme3-core/src/main/java/com/jme3/util/NativeObject.java
- jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.frag
- jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md
- jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.vert
- jme3-core/src/main/resources/Common/MatDefs/Misc/ShowNormals.j3md
- jme3-core/src/main/resources/Common/MatDefs/Misc/ShowNormals.vert
- jme3-core/src/main/resources/Common/ShaderLib/Instancing.glsllib
- jme3-core/src/plugins/java/com/jme3/asset/plugins/FileLocator.java
- jme3-core/src/plugins/java/com/jme3/export/binary/BinaryLoader.java
- jme3-core/src/plugins/java/com/jme3/material/plugins/J3MLoader.java
- jme3-core/src/test/groovy/com/jme3/app/state/AppStateManagerTest.groovy
- jme3-core/src/test/java/com/jme3/anim/AnimComposerTest.java
- jme3-core/src/test/java/com/jme3/material/RenderStateTest.java
- jme3-core/src/test/java/com/jme3/material/plugins/J3MLoaderTest.java
- jme3-core/src/test/java/com/jme3/scene/SpatialTest.java
- jme3-core/src/test/java/com/jme3/scene/instancing/InstancedNodeTest.java
- jme3-core/src/test/resources/texture-parameters-newstyle.j3m
- jme3-core/src/test/resources/texture-parameters-oldstyle.j3m
- jme3-core/src/tools/java/jme3tools/optimize/GeometryBatchFactory.java
- jme3-examples/src/main/java/jme3test/model/TestGltfLoading.java
- jme3-examples/src/main/java/jme3test/model/anim/TestMorph.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstanceNode.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstanceNodeWithLight.java
- jme3-examples/src/main/java/jme3test/scene/instancing/TestInstancingWithWaterFilter.java
- jme3-ios/build.gradle
- jme3-ios/src/main/java/com/jme3/renderer/ios/IosGL.java
- jme3-lwjgl/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGL.java
- jme3-lwjgl3/src/main/java/com/jme3/renderer/lwjgl/LwjglGLES.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/CustomContentManager.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/ExtrasLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GlbLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfModelKey.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/MaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBREmissiveStrengthExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRMetalRoughMaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/PBRSpecGlossMaterialAdapter.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/TextureTransformExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/UnlitExtensionLoader.java
- jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/UnlitMaterialAdapter.java
- jme3-plugins/src/test/java/com/jme3/export/JmeExporterTest.java
- jme3-plugins/src/test/java/com/jme3/scene/plugins/gltf/GltfLoaderTest.java
- jme3-plugins/src/test/resources/gltf/README.md
- jme3-plugins/src/test/resources/gltf/TriangleUnsupportedExtensionRequired.gltf
- jme3-plugins/src/test/resources/gltf/box/boxWithEmptyScene.gltf
- jme3-plugins/src/test/resources/gltf/unitSquare11x11_unsignedShortTexCoords-draco.glb
- jme3-terrain/src/main/java/com/jme3/terrain/executor/TerrainExecutorService.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/LODGeomap.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/MultiTerrainLodControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/NormalRecalcControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainGridLodControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainLodControl.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainPatch.java
- jme3-terrain/src/main/java/com/jme3/terrain/geomipmap/TerrainQuad.java
- jme3-terrain/src/test/java/com/jme3/terrain/TestTerrainExporting.java

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the jMonkeyEngine (jME3) project. It serves as a technical reference for onboarding engineers to understand the engine's internal vocabulary and implementation details.

## Scene Graph & Spatial Hierarchy

### Spatial
The base abstract class for all scene graph elements [jme3-core/src/main/java/com/jme3/scene/Spatial.java:72-73](). It maintains local and world transformations (`localTransform`, `worldTransform`) [jme3-core/src/main/java/com/jme3/scene/Spatial.java:156-157](), bounding volumes [jme3-core/src/main/java/com/jme3/scene/Spatial.java:136](), and attached `Control` objects [jme3-core/src/main/java/com/jme3/scene/Spatial.java:158]().

### Node
A `Spatial` that can contain children [jme3-core/src/main/java/com/jme3/scene/Node.java:63-68](). Nodes are used to group other Spatials and propagate transformations down the hierarchy. When a Node's transform is updated, it triggers a refresh on all children [jme3-core/src/main/java/com/jme3/scene/Node.java:117-126]().

### Geometry
A leaf `Spatial` that represents a renderable object [jme3-core/src/main/java/com/jme3/scene/Geometry.java](). It associates a `Mesh` (the data) with a `Material` (the appearance) [jme3-core/src/main/java/com/jme3/material/Material.java:76-77]().

### CullHint
An enumeration specifying how a Spatial is culled from the view frustum [jme3-core/src/main/java/com/jme3/scene/Spatial.java:80-101]().
*   `Inherit`: Use the parent's hint.
*   `Dynamic`: Perform frustum intersection testing.
*   `Always`: Always hide.
*   `Never`: Always render (if parent is not culled).

**Scene Graph Structure Diagram**
```mermaid
graph TD
    subgraph "Scene Graph Structure"
    A["Node (Root)"] --> B["Node (Child)"]
    A --> C["Geometry (Player)"]
    B --> D["Geometry (Sword)"]
    B --> E["Geometry (Shield)"]
    end

    subgraph "Code Entities"
    A -- "com.jme3.scene.Node" --> AN["Node.java"]
    C -- "com.jme3.scene.Geometry" --> CG["Geometry.java"]
    D -- "com.jme3.scene.Mesh" --> DM["Mesh.java"]
    end
```
Sources: [jme3-core/src/main/java/com/jme3/scene/Spatial.java](), [jme3-core/src/main/java/com/jme3/scene/Node.java](), [jme3-core/src/main/java/com/jme3/scene/Geometry.java]()

---

## Materials & Shading

### MaterialDef (.j3md)
The definition of a material's capabilities, parameters, and techniques [jme3-core/src/main/java/com/jme3/material/MaterialDef.java](). It specifies available `MaterialParameters` (e.g., `BaseColor`, `Metallic`) and the shaders used for different rendering passes [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md:3-162]().

### Material (.j3m)
An instance of a `MaterialDef` with specific parameter values [jme3-core/src/main/java/com/jme3/material/Material.java:86](). It maps user-defined values to shader uniforms [jme3-core/src/main/java/com/jme3/material/Material.java:78-81]().

### Technique
A specific rendering configuration within a `MaterialDef` [jme3-core/src/main/java/com/jme3/material/Technique.java](). A material can have multiple techniques (e.g., "Default", "Glow", "ShadowPass") [jme3-core/src/main/java/com/jme3/material/Material.java:97]().

### RenderState
A set of fixed-function pipeline states that cannot be controlled via shaders, such as `BlendMode`, `FaceCullMode`, `DepthTest`, and `LineWidth` [jme3-core/src/main/java/com/jme3/material/RenderState.java:39-43]().

**Material Data Flow**
```mermaid
graph LR
    subgraph "Asset Space"
    J3MD[".j3md File"]
    J3M[".j3m File"]
    end

    subgraph "Code Entity Space"
    Loader["J3MLoader.java"]
    MDef["MaterialDef"]
    Mat["Material"]
    TDef["TechniqueDef"]
    end

    J3MD --> Loader
    J3M --> Loader
    Loader --> MDef
    MDef --> TDef
    MDef --> Mat
    Mat -->|Applies| RS["RenderState"]
```
Sources: [jme3-core/src/plugins/java/com/jme3/material/plugins/J3MLoader.java](), [jme3-core/src/main/java/com/jme3/material/Material.java](), [jme3-core/src/main/java/com/jme3/material/RenderState.java]()

---

## Rendering Architecture

### GLRenderer
The primary implementation of the `Renderer` interface for OpenGL [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:86](). it handles low-level GL calls, state caching through `RenderContext` [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:97](), and `NativeObject` management [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:98]().

### NativeObject
Objects that reside in GPU memory (Textures, Buffers, Shaders). They are tracked by the `NativeObjectManager` to ensure proper disposal when the Java object is garbage collected [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:98]().

### Caps (Capabilities)
An EnumSet defining the features supported by the current graphics hardware/driver (e.g., `OpenGL30`, `GLDebug`, `Multisample`) [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:99]().

### VertexBuffer
Stores raw vertex data (Position, Normal, TexCoord) in `java.nio.Buffer` objects [jme3-core/src/main/java/com/jme3/scene/VertexBuffer.java](). It includes metadata like `Type`, `Format`, and `Usage` [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java:43-46]().

Sources: [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java](), [jme3-core/src/main/java/com/jme3/scene/Mesh.java]()

---

## Animation System

### AnimComposer
The modern central control for animations [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java](). It manages `AnimClip` objects and handles blending between different animation states via `AnimLayer`.

### Armature
The modern replacement for the legacy `Skeleton`. It contains a hierarchy of `Joint` objects [jme3-core/src/main/java/com/jme3/anim/Armature.java]().

### Joint
Represents a single bone in an `Armature` [jme3-core/src/main/java/com/jme3/anim/Joint.java](). Unlike the legacy `Bone`, `Joint` extends `HasLocalTransform`.

### MorphControl
A control that manages mesh deformation via `MorphTarget` weights [jme3-core/src/main/java/com/jme3/anim/MorphControl.java](). It is commonly used for facial expressions or shape keys.

Sources: [jme3-core/src/main/java/com/jme3/anim/AnimComposer.java](), [jme3-core/src/main/java/com/jme3/anim/Armature.java](), [jme3-core/src/main/java/com/jme3/anim/Joint.java]()

---

## Asset Pipeline

### GltfLoader
The primary loader for glTF 2.0 models [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:119](). It parses JSON/Binary glTF data and converts it into jME3 Spatials, Materials, and AnimClips [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:167-169]().

### MaterialAdapter
A bridge used during glTF loading to map glTF material properties (like `pbrMetallicRoughness`) to jME3 `MaterialDef` parameters [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java:148-149]().

### J3O
The engine's native binary format for serialized Spatials and Assets. It uses `BinaryExporter` and `BinaryImporter` to preserve the object graph efficiently.

Sources: [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfLoader.java](), [jme3-plugins/src/gltf/java/com/jme3/scene/plugins/gltf/GltfUtils.java]()

---

## Terminology Reference Table

| Term | Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **PBR** | Rendering | Physically Based Rendering. Uses Albedo, Metallic, and Roughness maps. | [PBRLighting.j3md:1]() |
| **LOD** | Geometry | Level of Detail. Different mesh resolutions for varying distances. | [Mesh.java:178]() |
| **FBO** | Rendering | Frame Buffer Object. Used for off-screen rendering. | [GLRenderer.java:102-103]() |
| **Instancing** | Rendering | Drawing multiple copies of the same mesh in one draw call. | [PBRLighting.j3md:132]() |
| **VBO** | Rendering | Vertex Buffer Object. Vertex data stored on the GPU. | [GLRenderer.java:43]() |
| **VAO** | Rendering | Vertex Array Object. Encapsulates vertex format state. | [Mesh.java:156]() |
| **World Bound** | Scene Graph | A bounding volume that encompasses a Spatial and all its children. | [Spatial.java:136]() |
| **Refresh Flags** | Scene Graph | Bitmask used to track which parts of a Spatial need updating. | [Spatial.java:123-130]() |

Sources: [jme3-core/src/main/java/com/jme3/scene/Spatial.java](), [jme3-core/src/main/java/com/jme3/renderer/opengl/GLRenderer.java](), [jme3-core/src/main/resources/Common/MatDefs/Light/PBRLighting.j3md]()