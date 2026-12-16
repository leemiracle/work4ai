# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AUTHORS
- CHANGELOG
- README.md
- cmake/README.md
- cocos/cocos2d.cpp
- cocos/cocos2d.h
- cocos/scripting/lua-bindings/CMakeLists.txt
- docs/RELEASE_NOTES.md
- docs/RELEASE_NOTES_CN.md
- docs/doxygen.config
- docs/framework_architecture_v4.png
- external/config.json
- templates/cocos2dx_files.json
- tests/cpp-tests/Classes/controller.cpp
- tests/cpp-tests/Classes/controller.h
- tests/cpp-tests/Classes/tests.h

</details>



Cocos2d-x is a cross-platform, open-source game engine written in C++ for developing 2D games, interactive books, and graphical applications. It provides a unified API that works across multiple platforms including iOS, Android, macOS, Windows, and Linux, allowing developers to write code once and deploy to different platforms.

This page provides a high-level overview of the Cocos2d-x engine architecture, its major components, and key features. For detailed information about specific subsystems, see other pages in this documentation, such as [Scene Graph System](#2), [Rendering System](#3), [UI System](#4), and [Scripting Interfaces](#5).

Sources: [README.md:12-14](), [cocos/cocos2d.cpp:33-36]()

## Engine Architecture

Cocos2d-x follows a modular architecture with clear separation of concerns. At its center is the Director class, which manages the game flow, and a scene graph system built around the Node class hierarchy.

```mermaid
graph TD
    subgraph "Core Components"
        Director["Director"]
        SceneGraph["Scene Graph"]
        Renderer["Renderer"]
        Scheduler["Scheduler"]
        ActionManager["Action Manager"]
    end
    
    subgraph "Node Types"
        Node["Node"]
        Sprite["Sprite"]
        Layer["Layer"]
        Scene["Scene"]
        Label["Label"]
        Particle["Particle System"]
        TileMap["Tile Map"]
        Sprite3D["Sprite3D"]
    end
    
    subgraph "Rendering"
        RenderCommand["Render Commands"]
        Backend["Rendering Backend"]
        OpenGL["OpenGL"]
        Metal["Metal"]
    end
    
    Director --> SceneGraph
    Director --> Renderer
    Director --> Scheduler
    Director --> ActionManager
    
    SceneGraph --> Node
    Node --> Sprite
    Node --> Layer
    Node --> Scene
    Node --> Label
    Node --> Particle
    Node --> TileMap
    Node --> Sprite3D
    
    Renderer --> RenderCommand
    RenderCommand --> Backend
    Backend --> OpenGL
    Backend --> Metal
    
    Scheduler --> Action["Actions"]
    
    Physics["Physics System"] --> SceneGraph
    Audio["Audio Engine"] --> Director
    Input["Input Events"] --> EventDispatcher["Event Dispatcher"]
    EventDispatcher --> Node
```

The `Director` ([cocos/base/CCDirector.h]()) is the central controller that:
- Manages scene flow and transitions
- Controls the rendering process through the `Renderer` ([cocos/renderer/CCRenderer.h]())
- Schedules game logic via the `Scheduler` ([cocos/base/CCScheduler.h]())
- Coordinates actions through the `ActionManager` ([cocos/2d/CCActionManager.h]())

Sources: [cocos/cocos2d.h:41-107](), [cocos/base/CCDirector.h](), [cocos/2d/CCNode.h]()

## Scene Graph System

The scene graph provides a hierarchical structure for organizing game objects. Every visual element in Cocos2d-x is a `Node` or extends from it.

```mermaid
classDiagram
    class Node {
        +Vec2 position
        +float rotation
        +Vec2 scale
        +bool visible
        +addChild(Node* child)
        +removeFromParent()
        +setPosition(Vec2 position)
        +setRotation(float rotation)
        +setScale(float scale)
        +update(float dt)
        +draw()
    }
    
    class Scene {
        +create()
        +createWithPhysics()
    }
    
    class Layer {
        +create()
        +setTouchEnabled(bool)
    }
    
    class Sprite {
        +create(const std::string& filename)
        +createWithSpriteFrame(SpriteFrame* frame)
        +setTexture(Texture2D* texture)
    }
    
    class Label {
        +createWithTTF(TTFConfig config, const std::string& text)
        +createWithBMFont(const std::string& bmfontFilePath, const std::string& text)
        +setString(const std::string& text)
    }
    
    Node <|-- Scene
    Node <|-- Layer
    Node <|-- Sprite
    Node <|-- Label
```

Key classes in the scene graph:

- `Node` ([cocos/2d/CCNode.h]()) - Base class for all scene elements
- `Scene` ([cocos/2d/CCScene.h]()) - Root container for all content
- `Layer` ([cocos/2d/CCLayer.h]()) - Groups nodes for organizational purposes
- `Sprite` ([cocos/2d/CCSprite.h]()) - Displays 2D images
- `Label` ([cocos/2d/CCLabel.h]()) - Renders text

Sources: [cocos/2d/CCNode.h](), [cocos/2d/CCScene.h](), [cocos/2d/CCLayer.h](), [cocos/2d/CCSprite.h]()

## Rendering System

Cocos2d-x 4.0 introduces a redesigned rendering system that supports Metal alongside OpenGL. The rendering system uses a command-based architecture where render commands are queued and then processed by the appropriate backend.

```mermaid
graph TD
    Director["Director"] -->|visit nodes| Draw["Node::draw()"]
    Draw -->|create commands| RenderCommands["Render Commands"]
    RenderCommands -->|queue| Renderer["Renderer"]
    Renderer -->|sort| CommandQueue["Command Queue"]
    CommandQueue -->|execute| Backend["Backend Interface"]
    Backend --> OpenGL["OpenGL Implementation"]
    Backend --> Metal["Metal Implementation"]
    OpenGL -->|draw calls| GPU["GPU"]
    Metal -->|draw calls| GPU
```

Key components:

- `Renderer` ([cocos/renderer/CCRenderer.h]()) - Manages the rendering pipeline
- `RenderCommand` ([cocos/renderer/CCRenderCommand.h]()) - Base class for all rendering commands
  - `QuadCommand` ([cocos/renderer/CCQuadCommand.h]()) - For rendering quads (sprites)
  - `TrianglesCommand` ([cocos/renderer/CCTrianglesCommand.h]()) - For rendering triangles
  - `CustomCommand` ([cocos/renderer/CCCustomCommand.h]()) - For custom rendering
- `Texture2D` ([cocos/renderer/CCTexture2D.h]()) - Manages texture resources

Sources: [cocos/renderer/CCRenderer.h](), [cocos/renderer/CCRenderCommand.h](), [docs/RELEASE_NOTES.md:19]()

## Physics System

Cocos2d-x integrates with Box2D and Chipmunk physics engines for realistic physical interactions in games.

```mermaid
graph TD
    Scene["Scene"] -->|createWithPhysics()| PhysicsWorld["PhysicsWorld"]
    Node["Node"] -->|setPhysicsBody()| PhysicsBody["PhysicsBody"]
    PhysicsBody -->|addShape()| PhysicsShape["PhysicsShape"]
    PhysicsWorld -->|addJoint()| PhysicsJoint["PhysicsJoint"]
    
    PhysicsShape --> BoxShape["BoxShape"]
    PhysicsShape --> CircleShape["CircleShape"]
    PhysicsShape --> PolygonShape["PolygonShape"]
    
    PhysicsJoint --> PinJoint["PinJoint"]
    PhysicsJoint --> DistanceJoint["DistanceJoint"]
    PhysicsJoint --> SpringJoint["SpringJoint"]
    
    PhysicsWorld -->|contactListener| PhysicsContact["PhysicsContact"]
```

The physics system allows nodes to have physical properties:

- `PhysicsWorld` ([cocos/physics/CCPhysicsWorld.h]()) - Manages the physics simulation
- `PhysicsBody` ([cocos/physics/CCPhysicsBody.h]()) - Physical representation of a node
- `PhysicsShape` ([cocos/physics/CCPhysicsShape.h]()) - Collision geometry
- `PhysicsJoint` ([cocos/physics/CCPhysicsJoint.h]()) - Connects bodies together
- `PhysicsContact` ([cocos/physics/CCPhysicsContact.h]()) - Handles collision events

Sources: [cocos/physics/CCPhysicsWorld.h](), [cocos/physics/CCPhysicsBody.h](), [tests/cpp-tests/Classes/controller.cpp:90-92]()

## Audio System

Cocos2d-x 4.0 introduces a new audio engine, replacing the deprecated SimpleAudioEngine.

```mermaid
graph TD
    AudioEngine["AudioEngine"] -->|play2d()| AudioID["Audio ID"]
    AudioEngine -->|preload()| AudioCache["AudioCache"]
    AudioEngine -->|pause()/resume()/stop()| AudioID
    AudioID --> AudioPlayer["AudioPlayer"]
    AudioPlayer --> AudioCache
    AudioCache -->|loading| AudioData["Audio Data"]
    AudioPlayer --> AudioBackend["Audio Backend"]
    AudioBackend -->|platform specific| Playback["Sound Playback"]
```

Key features:

- Playing sound effects and background music
- Preloading audio files
- Controlling volume, looping, and pitch
- Callback support for playback completion

Main interface:
- `AudioEngine` ([cocos/audio/include/AudioEngine.h]()) - Primary API for audio operations

Platform-specific implementations:
- iOS/macOS: ([cocos/audio/apple/AudioEngine-inl.h]())
- Android: ([cocos/audio/android/AudioEngine-inl.h]())
- Windows: ([cocos/audio/win32/AudioEngine-win32.h]())

Sources: [cocos/audio/include/AudioEngine.h](), [tests/cpp-tests/Classes/controller.cpp:51]()

## Event System

Cocos2d-x uses an event system to handle user input and custom events.

```mermaid
graph TD
    EventDispatcher["EventDispatcher"] -->|addEventListenerWithXXX()| EventListenerTypes["Event Listener Types"]
    
    EventListenerTypes --> TouchListener["TouchEventListener"]
    EventListenerTypes --> KeyboardListener["KeyboardEventListener"]
    EventListenerTypes --> AccelerometerListener["AccelerometerListener"]
    EventListenerTypes --> MouseListener["MouseEventListener"]
    EventListenerTypes --> CustomListener["CustomEventListener"]
    EventListenerTypes --> ControllerListener["ControllerEventListener"]
    
    InputDevices["Input Devices"] -->|generate| Events["Events"]
    Events --> EventQueue["Event Queue"]
    EventQueue -->|dispatch| EventDispatcher
    EventDispatcher -->|notify| EventListenerTypes
    EventListenerTypes -->|callback| Node["Nodes/Callbacks"]
```

The event system uses a dispatcher-listener pattern:

- `EventDispatcher` ([cocos/base/CCEventDispatcher.h]()) - Dispatches events to registered listeners
- Event Listeners:
  - `EventListenerTouch` ([cocos/base/CCEventListenerTouch.h]()) - Touch events
  - `EventListenerKeyboard` ([cocos/base/CCEventListenerKeyboard.h]()) - Keyboard events
  - `EventListenerMouse` ([cocos/base/CCEventListenerMouse.h]()) - Mouse events
  - `EventListenerCustom` ([cocos/base/CCEventListenerCustom.h]()) - Custom events

Sources: [cocos/base/CCEventDispatcher.h](), [cocos/base/CCEventListenerTouch.h](), [tests/cpp-tests/Classes/controller.cpp:64]()

## UI System

Cocos2d-x provides a comprehensive UI framework with various widgets for creating user interfaces.

```mermaid
classDiagram
    class Widget {
        +addTouchEventListener(callback)
        +setPosition(Vec2 position)
        +setSize(Size size)
        +setEnabled(bool)
        +setVisible(bool)
    }
    
    class Button {
        +create(normalImage, selectedImage, disableImage)
        +setTitleText(text)
        +setTitleFontSize(size)
    }
    
    class Layout {
        +create()
        +setLayoutType(LayoutType)
        +setBackGroundImage(image)
    }
    
    class ScrollView {
        +create()
        +addChild(node)
        +setDirection(Direction)
        +setInnerContainerSize(size)
    }
    
    class ListView {
        +create()
        +setItemModel(model)
        +pushBackDefaultItem()
        +addEventListener(callback)
    }
    
    Widget <|-- Button
    Widget <|-- Layout
    Layout <|-- ScrollView
    ScrollView <|-- ListView
```

Key UI components:

- `Widget` - Base class for all UI components
- Layout containers - `Layout`, `ScrollView`, `ListView`, `PageView`
- Interactive elements - `Button`, `CheckBox`, `Slider`, `TextField`
- Text display - `Text`, `TextBMFont`, `TextAtlas`

Sources: [tests/cpp-tests/Classes/controller.cpp:104]()

## Scripting Support (Lua)

Cocos2d-x provides Lua scripting support, allowing developers to write game logic in Lua instead of C++.

```mermaid
graph TD
    LuaEngine["LuaEngine"] -->|executeString()| LuaStack["LuaStack"]
    LuaEngine -->|executeScriptFile()| LuaStack
    LuaStack -->|luaL_dofile()| LuaState["Lua State"]
    
    LuaBindings["Lua Bindings"] --> AutoBindings["Auto-generated Bindings"]
    LuaBindings --> ManualBindings["Manual Bindings"]
    AutoBindings -->|generated from C++ headers| CppClasses["C++ Classes"]
    ManualBindings -->|custom implementation| CppClasses
    
    LuaScripts["Lua Scripts"] -->|require()| LuaModules["Lua Modules"]
    LuaScripts -->|call| BoundFunctions["Bound C++ Functions"]
    BoundFunctions --> LuaBindings
```

Key components:

- `LuaEngine` ([cocos/scripting/lua-bindings/manual/CCLuaEngine.h]()) - Main interface for Lua integration
- `LuaStack` ([cocos/scripting/lua-bindings/manual/CCLuaStack.h]()) - Manages Lua state and C++/Lua conversions
- Auto-generated bindings - Generated from C++ header files
- Manual bindings - Custom implementations for complex functionality

Cocos2d-x 4.0 uses LuaJIT for improved performance on all platforms including Android arm64.

Sources: [cocos/scripting/lua-bindings/CMakeLists.txt:1-185]()

## Platform Support

Cocos2d-x provides platform-specific implementations for various features, enabling consistent behavior across different platforms.

| Platform | Supported Versions | Main Files |
|----------|-------------------|------------|
| iOS      | iOS 8.0+          | [cocos/platform/ios/CCApplication-ios.h](), [cocos/platform/ios/CCGLViewImpl-ios.h]() |
| Android  | Android 3.0.0+    | [cocos/platform/android/CCApplication-android.h](), [cocos/platform/android/CCGLViewImpl-android.h]() |
| macOS    | macOS 10.9+       | [cocos/platform/mac/CCApplication-mac.h](), [cocos/platform/desktop/CCGLViewImpl-desktop.h]() |
| Windows  | Windows 7+        | [cocos/platform/win32/CCApplication-win32.h](), [cocos/platform/desktop/CCGLViewImpl-desktop.h]() |
| Linux    | Modern distros    | [cocos/platform/linux/CCApplication-linux.h](), [cocos/platform/desktop/CCGLViewImpl-desktop.h]() |

Platform abstraction is provided through:

- `Application` - Main application lifecycle management
- `GLViewImpl` - OpenGL context and window management
- `FileUtils` ([cocos/platform/CCFileUtils.h]()) - File system operations
- `Device` ([cocos/platform/CCDevice.h]()) - Device-specific functionality

Sources: [cocos/cocos2d.h:174-217](), [README.md:99-104]()

## Build System

Cocos2d-x 4.0 uses CMake as its primary build system for all platforms.

```mermaid
graph TD
    CMake["CMake"] -->|generates| ProjectFiles["Platform Project Files"]
    ProjectFiles -->|Xcode| XcodeProj["Xcode Project"]
    ProjectFiles -->|Visual Studio| VSProj["Visual Studio Project"]
    ProjectFiles -->|make| Makefile["Makefile"]
    ProjectFiles -->|Android Studio| GradleFile["Gradle Project"]
    
    XcodeProj -->|build| XcodeBuild["Xcode Build"]
    VSProj -->|build| MSBuild["MSBuild"]
    Makefile -->|build| Make["make"]
    GradleFile -->|build| Gradle["Gradle"]
    
    XcodeBuild --> Binary["Executable/Library"]
    MSBuild --> Binary
    Make --> Binary
    Gradle --> Binary
```

Basic steps to build a Cocos2d-x project:

1. Create a build directory outside the source directory
2. Run CMake to generate platform-specific project files
3. Build using the native tools for the target platform

Platform-specific build commands:

**macOS/iOS**:
```bash
mkdir build && cd build
cmake .. -GXcode
open Cocos2d-x.xcodeproj
```

**Windows**:
```bash
mkdir build && cd build
cmake .. -G"Visual Studio 15 2017" -Tv141
cmake --build . --config Release
```

**Linux**:
```bash
mkdir build && cd build
cmake ..
make
```

**Android**:
Android projects use Gradle with CMake integration. Open the project in Android Studio for building.

Sources: [cmake/README.md:15-62](), [README.md:125-146](), [docs/RELEASE_NOTES.md:4]()

## Key Features

Cocos2d-x provides a comprehensive set of features for game development:

| Category | Features |
|----------|----------|
| Scene Management | Scenes, layers, transitions |
| Graphics | Sprites, animations, particles, effects |
| Physics | Box2D and Chipmunk integration |
| Audio | Sound effects, background music, 3D audio |
| Input | Touch, accelerometer, keyboard, mouse |
| UI | Buttons, text fields, scrolling views |
| Actions | Move, rotate, scale, sequence, spawn, ease |
| Scripting | Lua support with bindings |
| Rendering | OpenGL, Metal backends, custom shaders |
| File I/O | Resource loading, data persistence |
| Tile Maps | Orthogonal, isometric, hexagonal |

Sources: [README.md:56-86]()

## Version 4.0 Highlights

Version 4.0 of Cocos2d-x introduces several significant changes:

- **Metal rendering support** for iOS and macOS
- **CMake build system** for all platforms
- **Updated dependencies** (GLFW 3.3, minizip 1.2)
- **Removal of deprecated features**
- **Removal of JavaScript bindings and HTML5 engine**
- **Removal of experimental namespace**
- **Bug fixes** for iOS 13 and macOS 15
- **Performance improvements**

Sources: [docs/RELEASE_NOTES.md:11-33](), [CHANGELOG:1-18]()

## Conclusion

Cocos2d-x 4.0 is a major update to the engine, introducing Metal rendering support, streamlining the build process with CMake, and cleaning up the API by removing deprecated features. It continues to provide a comprehensive set of tools for 2D and 3D game development across multiple platforms.

For detailed information about specific systems, refer to the respective documentation pages:
- [Scene Graph System](#2)
- [Rendering System](#3)
- [UI System](#4)
- [Scripting Interfaces](#5)

Sources: [README.md](), [docs/RELEASE_NOTES.md]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AUTHORS
- CHANGELOG
- README.md
- cmake/README.md
- cocos/2d/CCAtlasNode.cpp
- cocos/2d/CCAtlasNode.h
- cocos/2d/CCLayer.cpp
- cocos/2d/CCLayer.h
- cocos/2d/CCMotionStreak.cpp
- cocos/2d/CCMotionStreak.h
- cocos/2d/CCNode.cpp
- cocos/2d/CCNode.h
- cocos/2d/CCParallaxNode.h
- cocos/2d/CCParticleBatchNode.cpp
- cocos/2d/CCParticleBatchNode.h
- cocos/2d/CCParticleExamples.h
- cocos/2d/CCParticleSystem.cpp
- cocos/2d/CCParticleSystem.h
- cocos/2d/CCParticleSystemQuad.cpp
- cocos/2d/CCParticleSystemQuad.h
- cocos/2d/CCProgressTimer.cpp
- cocos/2d/CCProgressTimer.h
- cocos/2d/CCProtectedNode.cpp
- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/2d/CCSprite.cpp
- cocos/2d/CCSprite.h
- cocos/2d/CCSpriteBatchNode.cpp
- cocos/2d/CCSpriteBatchNode.h
- cocos/2d/CCTransition.cpp
- cocos/2d/CCTransition.h
- cocos/2d/CCTransitionPageTurn.cpp
- cocos/2d/CCTransitionPageTurn.h
- cocos/2d/CCTransitionProgress.cpp
- cocos/2d/CCTransitionProgress.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/cocos2d.cpp
- cocos/cocos2d.h
- cocos/physics/CCPhysicsBody.cpp
- cocos/physics/CCPhysicsBody.h
- cocos/physics/CCPhysicsContact.cpp
- cocos/physics/CCPhysicsContact.h
- cocos/physics/CCPhysicsHelper.h
- cocos/physics/CCPhysicsJoint.cpp
- cocos/physics/CCPhysicsJoint.h
- cocos/physics/CCPhysicsShape.cpp
- cocos/physics/CCPhysicsShape.h
- cocos/physics/CCPhysicsWorld.cpp
- cocos/physics/CCPhysicsWorld.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- docs/RELEASE_NOTES.md
- docs/RELEASE_NOTES_CN.md
- docs/doxygen.config
- docs/framework_architecture_v4.png
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h
- tests/cpp-tests/Classes/NodeTest/NodeTest.cpp
- tests/cpp-tests/Classes/NodeTest/NodeTest.h
- tests/cpp-tests/Classes/SceneTest/SceneTest.cpp
- tests/cpp-tests/Classes/SceneTest/SceneTest.h

</details>



This document explains the high-level architecture and key components of the Cocos2d-x game engine. It provides an overview of how the core systems interact, including the scene graph, rendering pipeline, game loop, and physics integration. For information about specific features like UI systems, see [UI System](#4.0) or for scripting support, see [Scripting Interfaces](#5.0).

## Overview

Cocos2d-x is a multi-platform 2D game engine written in C++ that provides a consistent API across different platforms. Version 4.0 introduces significant architectural changes, including Metal support for iOS/macOS, a unified CMake build system, and a completely refactored rendering system.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Engine Core"
        Director["Director<br>(Singleton)"]
        Scheduler["Scheduler"]
        ActionManager["ActionManager"]
        EventDispatcher["EventDispatcher"]
        Renderer["Renderer"]
    end
    
    subgraph "Scene Graph"
        Node["Node"]
        Scene["Scene"]
        Layer["Layer"]
        Sprite["Sprite"]
        Camera["Camera"]
    end
    
    subgraph "Rendering"
        RenderCommand["RenderCommand"]
        CommandBuffer["CommandBuffer"]
        Backends["Backend Abstraction"]
        OpenGL["OpenGL Backend"]
        Metal["Metal Backend"]
    end
    
    subgraph "Physics"
        PhysicsWorld["PhysicsWorld"]
        PhysicsBody["PhysicsBody"]
    end

    Director --> Scheduler
    Director --> ActionManager
    Director --> EventDispatcher
    Director --> Renderer
    Director --> Scene
    
    Scene --> Node
    Layer --> Node
    Sprite --> Node
    Camera --> Node
    
    Node --> PhysicsBody
    Scene --> PhysicsWorld
    
    Renderer --> RenderCommand
    RenderCommand --> CommandBuffer
    CommandBuffer --> Backends
    Backends --> OpenGL
    Backends --> Metal
```

Sources: [cocos/cocos2d.h](), [cocos/cocos2d.cpp](), [cocos/base/CCDirector.cpp](), [cocos/2d/CCNode.cpp](), [README.md]()

## Director: The Central Controller

The Director is the most important class that coordinates all the engine components. As a singleton, it manages the game loop, scenes, and rendering process.

```mermaid
classDiagram
    class Director {
        +static Director* getInstance()
        +void drawScene()
        +void runWithScene(Scene*)
        +void replaceScene(Scene*)
        +void pushScene(Scene*)
        +void popScene()
        +Scene* getRunningScene()
        +Scheduler* getScheduler()
        +ActionManager* getActionManager()
        +EventDispatcher* getEventDispatcher()
        +Renderer* getRenderer()
        +float getDeltaTime()
        -Scene* _runningScene
        -Scheduler* _scheduler
        -ActionManager* _actionManager
        -EventDispatcher* _eventDispatcher
        -Renderer* _renderer
    }
```

The Director:
- Initializes core systems (Renderer, Scheduler, ActionManager, EventDispatcher)
- Manages the active scene and scene transitions
- Controls the game loop through the `drawScene()` method
- Dispatches key events during the game loop (before/after update, before/after draw)
- Provides access to global engine components

Sources: [cocos/base/CCDirector.h](), [cocos/base/CCDirector.cpp:100-201](), [cocos/base/CCDirector.cpp:248-334]()

## Scene Graph System

The scene graph is a tree structure of nodes that represents all the visual elements in your game. 

### Node Hierarchy

```mermaid
classDiagram
    class Ref {
        +void retain()
        +void release()
        +Ref* autorelease()
    }
    
    class Node {
        +setPosition(float x, float y)
        +setRotation(float rotation)
        +setScale(float scale)
        +setVisible(bool visible)
        +addChild(Node* child)
        +removeChild(Node* child)
        +runAction(Action* action)
        +scheduleUpdate()
        +update(float dt)
        +Vector~Node*~ getChildren()
        #Vector~Node*~ _children
        #Node* _parent
    }
    
    class Scene {
        +static Scene* create()
        +static Scene* createWithPhysics()
        +Camera* getDefaultCamera()
        +PhysicsWorld* getPhysicsWorld()
        -Camera* _defaultCamera
        -PhysicsWorld* _physicsWorld
    }
    
    class Layer {
        +bool isTouchEnabled()
        +void setTouchEnabled(bool)
        +bool isKeyboardEnabled()
        +void setKeyboardEnabled(bool)
    }
    
    class Sprite {
        +static Sprite* create(const std::string& filename)
        +void setTexture(Texture2D* texture)
        +setTextureRect(const Rect& rect)
        -Texture2D* _texture
    }
    
    Ref <|-- Node
    Node <|-- Scene
    Node <|-- Layer
    Node <|-- Sprite
```

Key components:
- **Node**: Base class for all scene graph elements with properties for position, rotation, scale, and visibility
- **Scene**: Root of the scene graph; only one can be active at a time
- **Layer**: Specialized Node that handles user input (touch, keyboard, accelerometer)
- **Sprite**: Specialized Node that displays 2D images

The scene graph facilitates:
- Hierarchical transformations (a child's position is relative to its parent)
- Automatic rendering order based on z-order
- Propagation of visibility and other properties
- Traversal during the rendering cycle

Sources: [cocos/2d/CCNode.h](), [cocos/2d/CCNode.cpp:62-134](), [cocos/2d/CCScene.cpp:52-90](), [cocos/2d/CCSprite.cpp:50-145](), [cocos/2d/CCLayer.cpp:55-67]()

## Rendering System

In version 4.0, the rendering system was refactored to support Metal on iOS/macOS along with OpenGL. This was achieved through an abstraction layer that separates the high-level rendering logic from the backend implementation details.

### Rendering Pipeline

```mermaid
sequenceDiagram
    participant Director
    participant Scene
    participant Node
    participant Renderer
    participant CommandBuffer
    participant Backend
    
    Director->>Renderer: beginFrame()
    Director->>Director: calculateDeltaTime()
    Director->>EventDispatcher: dispatchEvent(EVENT_BEFORE_UPDATE)
    Director->>Scheduler: update(_deltaTime)
    Director->>EventDispatcher: dispatchEvent(EVENT_AFTER_UPDATE)
    Director->>Renderer: clear()
    Director->>EventDispatcher: dispatchEvent(EVENT_BEFORE_DRAW)
    Director->>Scene: visit(_renderer, identity, 0)
    Scene->>Node: visit(_renderer, transform, flags) (recursive)
    Node->>Renderer: addCommand(command)
    Director->>Renderer: render()
    Renderer->>Renderer: sort()
    Renderer->>Renderer: processRenderCommands()
    Renderer->>CommandBuffer: render()
    CommandBuffer->>Backend: execute()
    Director->>EventDispatcher: dispatchEvent(EVENT_AFTER_DRAW)
    Director->>Renderer: endFrame()
```

The rendering process flows through these stages:
1. **Frame Preparation**: The Director begins a new frame and calculates the delta time
2. **Update Logic**: The Scheduler executes scheduled updates with the calculated delta time
3. **Scene Graph Traversal**: Each Node in the scene is visited recursively, generating render commands
4. **Command Processing**: The Renderer sorts and processes all render commands
5. **Backend Execution**: The commands are translated to backend API calls (OpenGL or Metal)

### Render Commands

```mermaid
classDiagram
    class RenderCommand {
        +enum Type
        +Type getType()
        +float getGlobalOrder()
        +void setTransparent(bool)
        +bool isTransparent()
    }
    
    class TrianglesCommand {
        +setVertexBuffer(V3F_C4B_T2F* verts)
        +setIndexBuffer(unsigned short* indices)
        +setTexture(Texture2D* texture)
        +setProgramState(backend::ProgramState*)
    }
    
    class GroupCommand {
        +GroupCommand()
        +void init(int renderQueueID)
    }
    
    class CustomCommand {
        +void init(float globalOrder)
        +void setBeforeCallback(std::function<void()>)
        +void setAfterCallback(std::function<void()>)
    }
    
    class MeshCommand {
        +void init(float globalOrder)
        +void setDisplayColor(const Vec4&)
        +void setMatrixPalette(const float* palette)
    }
    
    RenderCommand <|-- TrianglesCommand
    RenderCommand <|-- GroupCommand
    RenderCommand <|-- CustomCommand
    RenderCommand <|-- MeshCommand
```

The rendering system uses various command types:
- **TrianglesCommand**: Used for rendering triangle primitives (Sprites, etc.)
- **GroupCommand**: Manages a group of commands with shared state
- **CustomCommand**: Allows custom rendering logic
- **MeshCommand**: Used for rendering 3D meshes

Sources: [cocos/renderer/CCRenderer.cpp:159-327](), [cocos/renderer/CCRenderer.h](), [cocos/2d/CCNode.cpp:960-972](), [cocos/2d/CCSprite.cpp:336-391]()

## Game Loop

The game loop is the heart of the engine, managed by the Director. It's responsible for advancing the simulation, processing input, and rendering the scene.

```mermaid
graph LR
    A["mainLoop"] --> B["calculateDeltaTime"]
    B --> C["update"]
    C --> D["render"]
    D --> E["swapBuffers"]
    E --> A
```

The `drawScene()` method implements this loop:
1. Begin a new frame with the renderer
2. Calculate the delta time since the last frame
3. Process events and update scheduled callbacks via the Scheduler
4. Clear the screen and prepare for rendering
5. Perform scene graph traversal and render commands processing
6. Swap buffers to present the rendered frame
7. End the frame and prepare for the next one

Sources: [cocos/base/CCDirector.cpp:248-334]()

## Event System

The event system provides a way for objects to communicate without direct coupling. It's based on the observer pattern and is managed by the EventDispatcher.

```mermaid
classDiagram
    class EventDispatcher {
        +addEventListenerWithSceneGraphPriority(EventListener*, Node*)
        +addEventListenerWithFixedPriority(EventListener*, int)
        +removeEventListener(EventListener*)
        +dispatchEvent(Event*)
        +setEnabled(bool)
    }
    
    class EventListener {
        +bool checkAvailable()
        +void setEnabled(bool)
        +bool isEnabled()
    }
    
    class EventListenerTouch {
        +void onTouchBegan(callback)
        +void onTouchMoved(callback)
        +void onTouchEnded(callback)
    }
    
    class EventListenerKeyboard {
        +void onKeyPressed(callback)
        +void onKeyReleased(callback)
    }
    
    class EventListenerCustom {
        +EventListenerCustom(const std::string& eventName, callback)
    }
    
    class Event {
        +Type getType()
        +void stopPropagation()
    }
    
    EventListener <|-- EventListenerTouch
    EventListener <|-- EventListenerKeyboard
    EventListener <|-- EventListenerCustom
    EventDispatcher --> EventListener : manages
    EventDispatcher --> Event : dispatches
```

Key event types include:
- **Touch events**: User interaction with the screen
- **Keyboard events**: Key presses and releases
- **Custom events**: Developer-defined events for game-specific communication
- **Engine events**: Predefined events dispatched by the engine (e.g., before/after update)

Sources: [cocos/base/CCEventDispatcher.h](), [cocos/2d/CCLayer.cpp:82-153]()

## Physics Integration

Cocos2d-x includes a physics system integrated with the scene graph, based on the Chipmunk physics engine.

```mermaid
classDiagram
    class Scene {
        +static Scene* createWithPhysics()
        +PhysicsWorld* getPhysicsWorld()
    }
    
    class PhysicsWorld {
        +void setGravity(Vec2)
        +void setSpeed(float)
        +void step(float)
        +void addBody(PhysicsBody*)
        +void removeBody(PhysicsBody*)
        +PhysicsBody* getBody(int tag)
    }
    
    class PhysicsBody {
        +static PhysicsBody* createCircle(float radius)
        +static PhysicsBody* createBox(Size size)
        +static PhysicsBody* createEdgeBox(Size size)
        +void setVelocity(Vec2)
        +void applyForce(Vec2)
        +void applyImpulse(Vec2)
        +void setDynamic(bool)
        +Vector~PhysicsShape*~ getShapes()
    }
    
    class PhysicsShape {
        +float getArea()
        +float getMoment()
        +void setDensity(float)
        +void setFriction(float)
        +void setRestitution(float)
    }
    
    class Node {
        +void setPhysicsBody(PhysicsBody*)
        +PhysicsBody* getPhysicsBody()
    }
    
    Scene "1" --> "1" PhysicsWorld : owns
    PhysicsWorld "1" --> "*" PhysicsBody : manages
    PhysicsBody "1" --> "*" PhysicsShape : contains
    Node "1" --> "0..1" PhysicsBody : has
```

The physics system allows:
- Creation of physics bodies with various shapes (circle, box, polygon)
- Realistic physics simulation (gravity, friction, restitution)
- Collision detection and response
- Application of forces and impulses to bodies
- Integration with the scene graph through Node-PhysicsBody relationships

To use physics:
1. Create a physics-enabled scene with `Scene::createWithPhysics()`
2. Create physics bodies with `PhysicsBody::create*()`
3. Attach physics bodies to nodes with `node->setPhysicsBody(body)`
4. Configure physics properties like gravity, density, friction, etc.

Sources: [cocos/physics/CCPhysicsWorld.cpp:80-180](), [cocos/physics/CCPhysicsBody.cpp:82-109](), [cocos/2d/CCScene.cpp:134-171]()

## Platform Abstraction

Cocos2d-x provides a unified API across different platforms through abstraction layers.

```mermaid
graph TD
    A["Application Code"] --> B["Cocos2d-x API"]
    B --> C["Platform Abstraction Layer"]
    C --> D["iOS/macOS<br>Implementation"]
    C --> E["Android<br>Implementation"]
    C --> F["Windows<br>Implementation"]
    C --> G["Linux<br>Implementation"]
    
    subgraph "Rendering Backend"
        H["RenderCommand API"]
        H --> I["OpenGL Backend"]
        H --> J["Metal Backend<br>(iOS/macOS only)"]
    end
```

Key abstraction layers include:
- **Application**: Lifecycle management, orientation, etc.
- **FileUtils**: File system operations
- **GLView**: Window and OpenGL context
- **Device**: Platform-specific features
- **Rendering Backend**: Graphics API abstraction (OpenGL/Metal)

In version 4.0, a significant change was the addition of Metal support for iOS and macOS platforms, requiring a complete refactor of the rendering system to abstract away the differences between OpenGL and Metal.

Sources: [cocos/renderer/backend/metal/CommandBufferMTL.mm](), [cocos/renderer/backend/opengl/CommandBufferGL.cpp](), [CHANGELOG:1-12](), [docs/RELEASE_NOTES.md:11-33]()

## Conclusion

The Cocos2d-x core architecture provides a comprehensive framework for game development with:

- A flexible scene graph system for organizing game objects
- A robust rendering pipeline with backend abstraction (OpenGL/Metal)
- An efficient game loop for simulation and rendering
- A versatile event system for handling input and communication
- Physics integration for realistic simulation
- Platform abstraction for cross-platform development

Version 4.0 brings significant architectural changes, including Metal support, unified CMake build system, and removal of deprecated functionality, making the engine more modern and maintainable.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- cmake/Modules/CocosBuildHelpers.cmake
- cmake/Modules/CocosBuildSet.cmake
- cocos/2d/CMakeLists.txt
- cocos/3d/Android.mk
- cocos/3d/CMakeLists.txt
- cocos/CMakeLists.txt
- cocos/audio/CMakeLists.txt
- cocos/base/CMakeLists.txt
- cocos/editor-support/cocostudio/CMakeLists.txt
- cocos/editor-support/spine/CMakeLists.txt
- cocos/network/CMakeLists.txt
- cocos/renderer/CMakeLists.txt
- cocos/scripting/lua-bindings/CMakeLists.txt
- cocos/scripting/lua-bindings/manual/lua_module_register.h
- cocos/ui/CMakeLists.txt
- extensions/CMakeLists.txt
- external/config.json
- setup.py
- templates/cocos2dx_files.json
- templates/cpp-template-default/CMakeLists.txt
- templates/lua-template-default/CMakeLists.txt
- tests/cpp-empty-test/.cocos-project.json
- tests/cpp-empty-test/CMakeLists.txt
- tests/cpp-tests/.cocos-project.json
- tests/cpp-tests/CMakeLists.txt
- tests/cpp-tests/Classes/controller.cpp
- tests/cpp-tests/Classes/controller.h
- tests/cpp-tests/Classes/tests.h
- tests/lua-empty-test/.cocos-project.json
- tests/lua-empty-test/project/CMakeLists.txt
- tests/lua-tests/.cocos-project.json
- tests/lua-tests/project/CMakeLists.txt

</details>



This guide provides step-by-step instructions for setting up Cocos2d-x and creating your first project. By the end of this document, you will have a functional Cocos2d-x development environment and a basic running application.

For information about the core architecture of Cocos2d-x, see [Core Architecture](#1.1). For details about specific systems like the Scene Graph, see [Scene Graph System](#2).

## Prerequisites

Before getting started with Cocos2d-x, ensure your system meets the following requirements:

| Platform | Requirements |
|----------|-------------|
| All Platforms | Python 2.7+, CMake 3.6+, Git |
| Windows | Visual Studio 2015+ |
| macOS | Xcode 8.0+, Command Line Tools |
| Linux | GCC 5+, GLX, GLEW |
| iOS | Xcode 8.0+, iOS SDK 8.0+ |
| Android | Android Studio, SDK, NDK r16+ |

Sources: [CMakeLists.txt:29-39](), [setup.py:63-72]()

## Installation Process

The following diagram shows the overall installation process for Cocos2d-x:

```mermaid
flowchart TD
    A["Download Cocos2d-x"] --> B["Extract Archive"]
    B --> C["Run setup.py"]
    C --> D["Set Environment Variables"]
    D --> E["Verify Installation"]
```

Sources: [setup.py:28-49]()

### 1. Download and Extract

1. Download the latest stable version of Cocos2d-x from the official website
2. Extract the archive to a location on your hard drive (avoid paths with spaces)

### 2. Set up Environment Variables

Run the setup script to configure the necessary environment variables:

```bash
# Navigate to the cocos2d-x root directory
cd /path/to/cocos2d-x
python setup.py
```

This script sets up the following environment variables:

- `COCOS_CONSOLE_ROOT`: Path to the Cocos console tools
- `COCOS_X_ROOT`: Path to the Cocos2d-x root directory
- `COCOS_TEMPLATES_ROOT`: Path to project templates
- `NDK_ROOT`: Path to Android NDK (required for Android development)
- `ANDROID_SDK_ROOT`: Path to Android SDK (required for Android development)

Sources: [setup.py:449-513]()

### 3. Verify Installation

After setup completes, verify the installation by checking if the `cocos` command is available:

```bash
cocos -v
```

This should display the version information for the Cocos2d-x console tools.

## Creating a New Project

Cocos2d-x provides templates for quickly creating new projects. You can create projects using either C++ or Lua.

```mermaid
flowchart LR
    A["cocos new"] --> B["Project Templates"]
    B --> C1["cpp-template-default"]
    B --> C2["lua-template-default"]
    C1 --> D["New C++ Project"]
    C2 --> D2["New Lua Project"]
    D --> E["Open in IDE / Build"]
    D2 --> E
```

Sources: [templates/cpp-template-default/CMakeLists.txt:28-31](), [templates/lua-template-default/CMakeLists.txt:26-29]()

### Creating a C++ Project

To create a new C++ project, use the following command:

```bash
cocos new MyGame -p com.your-company.mygame -l cpp -d /path/to/projects
```

Parameters:
- `MyGame`: Name of your project
- `-p com.your-company.mygame`: Package name/identifier
- `-l cpp`: Language (cpp for C++)
- `-d /path/to/projects`: Directory where to create the project

### Creating a Lua Project

To create a new Lua project:

```bash
cocos new MyGame -p com.your-company.mygame -l lua -d /path/to/projects
```

## Project Structure

After creating a project, you'll have a directory structure similar to the following:

```mermaid
graph TD
    Root["Project Root"] --> Classes["Classes/"]
    Root --> Resources["Resources/"]
    Root --> CMake["CMakeLists.txt"]
    Root --> PlatformDirs["Platform-specific directories"]
    
    Classes --> AppDelegate["AppDelegate.h/cpp"]
    Classes --> GameCode["Game Code (.h/.cpp files)"]
    
    Resources --> Images["Images"]
    Resources --> Audio["Audio"]
    Resources --> Fonts["Fonts"]
    
    PlatformDirs --> ProjAndroid["proj.android/"]
    PlatformDirs --> ProjIOS["proj.ios_mac/"]
    PlatformDirs --> ProjWin32["proj.win32/"]
    PlatformDirs --> ProjLinux["proj.linux/"]
```

Sources: [templates/cpp-template-default/CMakeLists.txt:50-65](), [templates/lua-template-default/CMakeLists.txt:45-53]()

### Key Files and Directories

| File/Directory | Description |
|----------------|-------------|
| `Classes/` | Contains all C++ source code for your game |
| `Resources/` | Contains game assets like images, sounds, and fonts |
| `proj.android/` | Android-specific project files |
| `proj.ios_mac/` | iOS and macOS specific project files |
| `proj.win32/` | Windows specific project files |
| `proj.linux/` | Linux specific project files |
| `CMakeLists.txt` | CMake configuration file for building the project |
| `Classes/AppDelegate.h/cpp` | Main application delegate that initializes the game |

For C++ projects, the entry point is in:
- `AppDelegate.cpp`: Initializes the application
- `HelloWorldScene.h/cpp`: A simple scene that's created by default

For Lua projects:
- `src/main.lua`: Entry point for Lua code
- Core C++ initialization is in `Classes/AppDelegate.cpp`

Sources: [templates/cpp-template-default/CMakeLists.txt:58-65](), [templates/lua-template-default/CMakeLists.txt:58-65]()

## Building and Running

Cocos2d-x uses CMake to generate platform-specific project files. The build process varies by platform:

```mermaid
flowchart TD
    A["CMakeLists.txt"] --> B["Generate Platform Projects"]
    B --> C1["Visual Studio Project<br>(Windows)"]
    B --> C2["Xcode Project<br>(macOS/iOS)"]
    B --> C3["Gradle/Android Studio<br>(Android)"]
    B --> C4["Makefile<br>(Linux)"]
    
    C1 --> D["Build and Run"]
    C2 --> D
    C3 --> D
    C4 --> D
```

Sources: [CMakeLists.txt:57-67](), [cocos/CMakeLists.txt:110-141]()

### Building for Windows

```bash
cd /path/to/your/project
mkdir build && cd build
cmake .. -G "Visual Studio 15 2017" -A Win32
```

Open the generated solution file in Visual Studio and build/run the project.

### Building for macOS/iOS

```bash
cd /path/to/your/project
mkdir build && cd build
cmake .. -GXcode
```

Open the generated Xcode project and build/run the application.

### Building for Android

```bash
cd /path/to/your/project
cocos compile -p android
```

This will build an APK file that can be installed on an Android device.

### Building for Linux

```bash
cd /path/to/your/project
mkdir build && cd build
cmake ..
make
```

Run the application with:

```bash
./bin/your-project-name/your-project-name
```

Sources: [CMakeLists.txt:52-64]()

## Configuring Your Project

Cocos2d-x applications are configured through the `AppDelegate` class, where you can set parameters like:

- Screen resolution
- Frame rate
- Enable/disable features
- Asset search paths

For C++ projects, these settings are in `Classes/AppDelegate.cpp`.

For Lua projects, configuration can be split between `Classes/AppDelegate.cpp` (engine initialization) and Lua scripts (game logic configuration).

## Project Testing

Cocos2d-x includes example test projects that demonstrate various features:

- `tests/cpp-tests`: Demonstrates C++ features
- `tests/cpp-empty-test`: Minimal C++ example
- `tests/lua-tests`: Demonstrates Lua bindings
- `tests/lua-empty-test`: Minimal Lua example

You can study these examples to learn how to use different Cocos2d-x features.

Sources: [tests/cpp-tests/CMakeLists.txt:1-10](), [tests/lua-tests/project/CMakeLists.txt:1-20]()

## Next Steps

Once you have your project up and running, you can start exploring more advanced features:

- Learn about the [Scene Graph System](#2) to understand how to structure your game
- Explore the [UI System](#4) for building user interfaces
- Check out the [Rendering System](#3) for graphics programming
- If using Lua, see the [Scripting Interfaces](#5) section for more information

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Environment variables not set | Re-run `setup.py` and restart your terminal/command prompt |
| Build errors | Make sure all prerequisites are installed and properly configured |
| Missing dependencies | Check the console output for missing libraries and install them |
| Android build failure | Verify that NDK_ROOT and ANDROID_SDK_ROOT are set correctly |

If you encounter persistent issues, check the official Cocos2d-x forum or GitHub repository for support.

Sources: [setup.py:428-454]()

---

# Page: Scene Graph System

# Scene Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCAtlasNode.cpp
- cocos/2d/CCAtlasNode.h
- cocos/2d/CCLayer.cpp
- cocos/2d/CCLayer.h
- cocos/2d/CCMotionStreak.cpp
- cocos/2d/CCMotionStreak.h
- cocos/2d/CCNode.cpp
- cocos/2d/CCNode.h
- cocos/2d/CCParallaxNode.h
- cocos/2d/CCParticleBatchNode.cpp
- cocos/2d/CCParticleBatchNode.h
- cocos/2d/CCParticleExamples.h
- cocos/2d/CCParticleSystem.cpp
- cocos/2d/CCParticleSystem.h
- cocos/2d/CCParticleSystemQuad.cpp
- cocos/2d/CCParticleSystemQuad.h
- cocos/2d/CCProgressTimer.cpp
- cocos/2d/CCProgressTimer.h
- cocos/2d/CCProtectedNode.cpp
- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/2d/CCSprite.cpp
- cocos/2d/CCSprite.h
- cocos/2d/CCSpriteBatchNode.cpp
- cocos/2d/CCSpriteBatchNode.h
- cocos/2d/CCTransition.cpp
- cocos/2d/CCTransition.h
- cocos/2d/CCTransitionPageTurn.cpp
- cocos/2d/CCTransitionPageTurn.h
- cocos/2d/CCTransitionProgress.cpp
- cocos/2d/CCTransitionProgress.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/physics/CCPhysicsBody.cpp
- cocos/physics/CCPhysicsBody.h
- cocos/physics/CCPhysicsContact.cpp
- cocos/physics/CCPhysicsContact.h
- cocos/physics/CCPhysicsHelper.h
- cocos/physics/CCPhysicsJoint.cpp
- cocos/physics/CCPhysicsJoint.h
- cocos/physics/CCPhysicsShape.cpp
- cocos/physics/CCPhysicsShape.h
- cocos/physics/CCPhysicsWorld.cpp
- cocos/physics/CCPhysicsWorld.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h
- tests/cpp-tests/Classes/NodeTest/NodeTest.cpp
- tests/cpp-tests/Classes/NodeTest/NodeTest.h
- tests/cpp-tests/Classes/SceneTest/SceneTest.cpp
- tests/cpp-tests/Classes/SceneTest/SceneTest.h

</details>



The Scene Graph System is the core architecture for organizing and rendering visual elements in Cocos2d-x. It provides a hierarchical structure for game objects, efficiently handling transformations, rendering order, event propagation, and visual state inheritance.

## Core Concepts

The Scene Graph in Cocos2d-x is implemented as a tree structure where each node can have multiple children but only one parent. This hierarchy controls how objects are positioned, scaled, rotated, and rendered relative to each other.

```mermaid
graph TD
    subgraph "Scene Graph Hierarchy"
        Scene["Scene (Root)"]
        Layer1["Layer"]
        Layer2["Layer"]
        Sprite1["Sprite"]
        Sprite2["Sprite"]
        Sprite3["Sprite"]
        Sprite4["Sprite"]
        
        Scene --> Layer1
        Scene --> Layer2
        Layer1 --> Sprite1
        Layer1 --> Sprite2
        Layer2 --> Sprite3
        Layer2 --> Sprite4
    end
```

Sources: [cocos/2d/CCNode.h:84-109](), [cocos/2d/CCScene.h:1-50](), [cocos/2d/CCLayer.h:1-50](), [cocos/2d/CCSprite.h:65-93]()

## Key Components

### Node

`Node` is the fundamental building block of the Scene Graph. All visual elements in Cocos2d-x inherit from `Node`, including sprites, layers, and scenes.

Key characteristics of `Node`:
- Can contain other nodes as children
- Has transform properties (position, rotation, scale, skew)
- Has rendering properties (z-order, visibility, opacity)
- Provides lifecycle management through events
- Can execute actions and schedule callbacks

```mermaid
classDiagram
    class Node {
        +Vec2 position
        +float rotationX/Y/Z
        +float scaleX/Y/Z
        +Vec2 anchorPoint
        +Size contentSize
        +int localZOrder
        +float globalZOrder
        +bool visible
        +Vector~Node*~ children
        +addChild(Node*)
        +removeChild(Node*)
        +setPosition(Vec2)
        +setRotation(float)
        +setScale(float)
        +visit(Renderer*)
        +draw(Renderer*)
    }
```

Sources: [cocos/2d/CCNode.h:111-133](), [cocos/2d/CCNode.cpp:63-134]()

### Scene

`Scene` is the root container of the Scene Graph. It represents a complete screen or level in your game.

Key characteristics:
- Entry point for the rendering process
- Contains at least one default camera
- Can integrate with physics systems
- Managed by the `Director` class

Sources: [cocos/2d/CCScene.h:50-100](), [cocos/2d/CCScene.cpp:52-91]()

### Director

The `Director` manages the Scene Graph's lifecycle and rendering process. It's implemented as a singleton and serves as the bridge between the Scene Graph and the rendering system.

Key responsibilities:
- Controls the active scene
- Manages the main game loop
- Coordinates rendering and updates
- Handles window and viewport configuration

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Director as "Director"
    participant Scene as "Current Scene"
    participant Renderer as "Renderer"
    
    App->>Director: drawScene()
    Director->>Director: calculateDeltaTime()
    Director->>Director: dispatchEvents()
    
    alt Scene is not paused
        Director->>Scene: update(deltaTime)
    end
    
    Director->>Renderer: beginFrame()
    Director->>Scene: visit(renderer)
    
    Scene->>Scene: sortAllChildren()
    Scene->>Scene: draw()
    
    Director->>Renderer: render()
    Director->>Renderer: endFrame()
```

Sources: [cocos/base/CCDirector.cpp:248-334](), [cocos/base/CCDirector.h:100-150]()

## Node Hierarchy and Transformations

### Parent-Child Relationship

In the Scene Graph, when a node is added as a child of another node:
1. The child's position/rotation/scale is relative to its parent
2. The child inherits opacity and visibility properties from its parent
3. The child's transformations are concatenated with its parent's transformations
4. When a parent is removed, all its children are also removed

```mermaid
graph TD
    subgraph "Transform Inheritance"
        Parent["Parent Node<br>(pos: 100,100)<br>(scale: 2.0)<br>(rotation: 45°)"]
        Child["Child Node<br>(pos: 50,50)<br>(scale: 0.5)<br>(rotation: 30°)"]
        World["World Position:<br>(100,100) + (50,50) * 2.0 with rotation<br>= (175.36, 152.68)<br>World Scale: 2.0 * 0.5 = 1.0<br>World Rotation: 45° + 30° = 75°"]
        
        Parent --> Child
        Child -.-> World
    end
```

Sources: [cocos/2d/CCNode.cpp:904-971](), [cocos/2d/CCNode.cpp:1264-1267]()

### Coordinate Systems

The Scene Graph uses two main coordinate systems:
1. **Local Coordinates**: Relative to the parent node
2. **World Coordinates**: Absolute positions in the scene

When a node's properties change, the transformations are applied in this order:
1. Scale
2. Rotation
3. Position translation

Sources: [cocos/2d/CCNode.cpp:500-531](), [cocos/2d/CCNode.cpp:1264-1267]()

## Rendering Process

The rendering process of the Scene Graph follows these steps:

1. The `Director` calls `drawScene()` in the main game loop
2. Each node's `visit()` method is called recursively
3. Nodes are rendered according to their z-order
4. During visitation, rendering commands are collected by the `Renderer`
5. The `Renderer` executes all commands at the end of the frame

```mermaid
flowchart TD
    subgraph "Scene Graph Rendering Pipeline"
        Start["Start Frame"]
        DispatchEvents["Dispatch Events"]
        Update["Update Logic"]
        VisitScene["Visit Scene"]
        SortChildren["Sort Children by Z-Order"]
        DrawNegZ["Draw Children with Z < 0"]
        DrawSelf["Draw Self"]
        DrawPosZ["Draw Children with Z > 0"]
        CollectCommands["Collect Render Commands"]
        ExecuteCommands["Execute Render Commands"]
        End["End Frame"]
        
        Start --> DispatchEvents
        DispatchEvents --> Update
        Update --> VisitScene
        VisitScene --> SortChildren
        SortChildren --> DrawNegZ
        DrawNegZ --> DrawSelf
        DrawSelf --> DrawPosZ
        DrawPosZ --> CollectCommands
        CollectCommands --> ExecuteCommands
        ExecuteCommands --> End
    end
```

Sources: [cocos/renderer/CCRenderer.cpp:359-375](), [cocos/2d/CCNode.cpp:1211-1256](), [cocos/base/CCDirector.cpp:248-334]()

## Z-Order and Rendering Priority

Nodes in the Scene Graph are rendered based on their z-order. There are two types of z-ordering:

1. **Local Z-Order**: Determines the rendering order among siblings
2. **Global Z-Order**: Used to override the rendering order across the entire scene

The Scene Graph organizes rendering in these queues:
- GLOBALZ_NEG: Nodes with negative global Z
- OPAQUE_3D: 3D objects with zero global Z
- TRANSPARENT_3D: Transparent 3D objects
- GLOBALZ_ZERO: 2D objects with zero global Z
- GLOBALZ_POS: Nodes with positive global Z

Sources: [cocos/renderer/CCRenderer.cpp:97-97](), [cocos/renderer/CCRenderer.h:74-87](), [cocos/2d/CCNode.h:155-228]()

## Node Lifecycle

Nodes in the Scene Graph have a well-defined lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: create()
    Created --> Running: addChild()
    Running --> Paused: Director::pause()
    Paused --> Running: Director::resume()
    Running --> Removed: removeFromParent()
    Removed --> [*]
    
    Created: Node is initialized
    Running: onEnter() called
    Running: onEnterTransitionDidFinish() called
    Paused: All updates paused
    Removed: onExitTransitionDidStart() called 
    Removed: onExit() called
    Removed: cleanup() called
```

The lifecycle events:
- `onEnter`: Called when a node enters the active scene
- `onEnterTransitionDidFinish`: Called after the transition to a scene completes
- `onExitTransitionDidStart`: Called before transitioning away from a scene
- `onExit`: Called when a node exits the scene
- `cleanup`: Called to clean up resources

Sources: [cocos/2d/CCNode.cpp:1271-1393]()

## Physics Integration

The Scene Graph can integrate with a physics engine through the `PhysicsBody` class:

```mermaid
classDiagram
    class Node {
        +addChild()
        +removeChild()
    }
    
    class PhysicsBody {
        +setDynamic(bool)
        +addShape(PhysicsShape*)
        +applyForce(Vec2)
        +applyImpulse(Vec2)
        +setVelocity(Vec2)
    }
    
    class PhysicsWorld {
        +setGravity(Vec2)
        +setSpeed(float)
        +addBody(PhysicsBody*)
        +removeBody(PhysicsBody*)
    }
    
    class Scene {
        +createWithPhysics()
        +getPhysicsWorld()
    }
    
    class PhysicsShape {
        +createCircle(float)
        +createBox(Size)
        +createPolygon(Vec2*, int)
    }
    
    Node --> "0..1" PhysicsBody: has
    PhysicsBody --> "1..*" PhysicsShape: contains
    Scene --> "0..1" PhysicsWorld: manages
    PhysicsWorld --> "*" PhysicsBody: contains
```

When a physics body is attached to a node:
1. The node's position, rotation, and scale affect the physics body
2. The physics simulation can update the node's position and rotation
3. Collision detection and response is handled by the physics engine

Sources: [cocos/physics/CCPhysicsBody.cpp:82-175](), [cocos/physics/CCPhysicsWorld.cpp:300-396](), [cocos/2d/CCScene.cpp:242-301]()

## Common Operations

### Adding and Removing Children

```cpp
// Adding a child
node->addChild(childNode);
node->addChild(childNode, zOrder);
node->addChild(childNode, zOrder, tag);
node->addChild(childNode, zOrder, name);

// Removing children
node->removeChild(childNode);
node->removeChildByTag(tag);
node->removeChildByName(name);
node->removeAllChildren();
```

Sources: [cocos/2d/CCNode.cpp:904-984](), [cocos/2d/CCNode.cpp:1003-1083]()

### Transformations

```cpp
// Position
node->setPosition(Vec2(x, y));
node->setPositionX(x);
node->setPositionY(y);
node->setPositionZ(z);  // 3D position

// Rotation
node->setRotation(degrees);  // Around Z axis
node->setRotation3D(Vec3(x, y, z));  // 3D rotation

// Scale
node->setScale(scale);  // Uniform scale
node->setScale(scaleX, scaleY);  // Non-uniform scale
node->setScaleX(scaleX);
node->setScaleY(scaleY);
node->setScaleZ(scaleZ);  // 3D scale
```

Sources: [cocos/2d/CCNode.cpp:500-607](), [cocos/2d/CCNode.cpp:300-418](), [cocos/2d/CCNode.cpp:418-491]()

## Best Practices

1. **Optimize the scene graph hierarchy**: Keep it as shallow as possible
2. **Use batch nodes**: Use `SpriteBatchNode` to batch similar sprites for better performance
3. **Manage z-order carefully**: Set appropriate z-order for proper rendering
4. **Use appropriate anchor points**: Set anchor points to make positioning and rotation more intuitive
5. **Reuse nodes**: Create node pools for frequently created/destroyed objects
6. **Use scheduling carefully**: Don't create too many scheduled callbacks
7. **Minimize scene changes**: Scene transitions can be expensive

Sources: [cocos/2d/CCSpriteBatchNode.cpp:1-80](), [cocos/2d/CCNode.h:514-542]()

## Conclusion

The Scene Graph System is the backbone of Cocos2d-x's visual architecture. Understanding how nodes are organized, transformed, and rendered is crucial for developing efficient and visually consistent games. By properly utilizing the scene graph's parent-child relationships, coordinate systems, and rendering capabilities, developers can create complex visual hierarchies while maintaining good performance.

For more information about specific integration with physics, see [Physics Integration](#2.3).

---

# Page: Nodes and Scenes

# Nodes and Scenes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCAtlasNode.cpp
- cocos/2d/CCAtlasNode.h
- cocos/2d/CCLayer.cpp
- cocos/2d/CCLayer.h
- cocos/2d/CCMotionStreak.cpp
- cocos/2d/CCMotionStreak.h
- cocos/2d/CCNode.cpp
- cocos/2d/CCNode.h
- cocos/2d/CCParallaxNode.h
- cocos/2d/CCParticleBatchNode.cpp
- cocos/2d/CCParticleBatchNode.h
- cocos/2d/CCParticleExamples.h
- cocos/2d/CCParticleSystem.cpp
- cocos/2d/CCParticleSystem.h
- cocos/2d/CCParticleSystemQuad.cpp
- cocos/2d/CCParticleSystemQuad.h
- cocos/2d/CCProgressTimer.cpp
- cocos/2d/CCProgressTimer.h
- cocos/2d/CCProtectedNode.cpp
- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/2d/CCSprite.cpp
- cocos/2d/CCSprite.h
- cocos/2d/CCSpriteBatchNode.cpp
- cocos/2d/CCSpriteBatchNode.h
- cocos/2d/CCTransition.cpp
- cocos/2d/CCTransition.h
- cocos/2d/CCTransitionPageTurn.cpp
- cocos/2d/CCTransitionPageTurn.h
- cocos/2d/CCTransitionProgress.cpp
- cocos/2d/CCTransitionProgress.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/physics/CCPhysicsBody.cpp
- cocos/physics/CCPhysicsBody.h
- cocos/physics/CCPhysicsContact.cpp
- cocos/physics/CCPhysicsContact.h
- cocos/physics/CCPhysicsHelper.h
- cocos/physics/CCPhysicsJoint.cpp
- cocos/physics/CCPhysicsJoint.h
- cocos/physics/CCPhysicsShape.cpp
- cocos/physics/CCPhysicsShape.h
- cocos/physics/CCPhysicsWorld.cpp
- cocos/physics/CCPhysicsWorld.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h
- tests/cpp-tests/Classes/NodeTest/NodeTest.cpp
- tests/cpp-tests/Classes/NodeTest/NodeTest.h
- tests/cpp-tests/Classes/SceneTest/SceneTest.cpp
- tests/cpp-tests/Classes/SceneTest/SceneTest.h

</details>



This document explains the core components of Cocos2d-x's scene graph system: Nodes and Scenes. These classes are the foundation for all visual elements in Cocos2d-x games and serve as the building blocks for structuring your game's visual hierarchy.

For information about how the Director manages scenes, see Director. For details about physics integration with the scene graph, see Physics Integration.

## The Scene Graph System

Cocos2d-x organizes all visual elements in a tree structure called the scene graph. At the root of this tree is a Scene, and all other visual elements (like sprites, labels, etc.) are added as child nodes or descendants of this Scene.

Scene Graph Hierarchy:

```mermaid
graph TD
    A["Scene"] --> B["Layer 1"]
    A --> C["Layer 2"]
    B --> D["Sprite 1"]
    B --> E["Sprite 2"]
    C --> F["Label"]
    C --> G["Menu"]
    G --> H["MenuItem 1"]
    G --> I["MenuItem 2"]
```

The scene graph provides these key benefits:
- Automatic propagation of transformations from parent to children
- Efficient rendering through hierarchical culling
- Intuitive organization of game elements

Sources:
- [cocos/2d/CCNode.h]()
- [cocos/2d/CCScene.h]()

## Node Class

The Node class is the fundamental building block of the scene graph. All visual elements in Cocos2d-x are either Nodes or subclasses of Node.

### Creating Nodes

A basic Node can be created with the `create()` method:

```cpp
auto node = Node::create();
anotherNode->addChild(node);
```

Looking at the implementation, we can see that `create()` returns an autoreleased Node instance:

[cocos/2d/CCNode.cpp:136-148]()

### Key Properties

| Property | Description | Methods |
|----------|-------------|---------|
| Position | Where the node is located in its parent's coordinate system | `setPosition()`, `getPosition()` |
| Scale | How much the node is scaled | `setScale()`, `getScale()` |
| Rotation | How much the node is rotated (in degrees) | `setRotation()`, `getRotation()` |
| Content Size | The size of the node in points | `setContentSize()`, `getContentSize()` |
| Anchor Point | The point (0-1 range) that serves as the origin for transformations | `setAnchorPoint()`, `getAnchorPoint()` |
| Z-Order | Determines rendering order among siblings | `setLocalZOrder()`, `getLocalZOrder()` |
| Visibility | Whether the node is visible | `setVisible()`, `isVisible()` |

Node Properties and Methods:

```mermaid
classDiagram
    class Node {
        +Vec2 position
        +float scaleX, scaleY
        +float rotation
        +Size contentSize
        +Vec2 anchorPoint
        +int zOrder
        +bool visible
        +setPosition(Vec2)
        +setScale(float)
        +setRotation(float)
        +addChild(Node*)
        +removeChild(Node*)
        +runAction(Action*)
        +scheduleUpdate()
    }
```

Sources:
- [cocos/2d/CCNode.h:110-704]()
- [cocos/2d/CCNode.cpp:63-134]()

### Parent-Child Relationships

Nodes can have child nodes, forming a hierarchy:

```cpp
auto parent = Node::create();
auto child = Node::create();
parent->addChild(child);
// Now when parent moves, child moves with it
```

The implementation of `addChild` shows how children are managed:

[cocos/2d/CCNode.cpp:904-918]()

Children can also be added with z-order and tags for identification:

```cpp
parent->addChild(child, 5);  // z-order 5
parent->addChild(child, 0, 100);  // z-order 0, tag 100
parent->addChild(child, 1, "myChild");  // z-order 1, name "myChild"
```

Children can be retrieved by tag or name:

```cpp
auto childByTag = parent->getChildByTag(100);
auto childByName = parent->getChildByName("myChild");
```

When a parent node's properties change (position, scale, rotation), these changes affect all its children. This cascade effect allows complex objects to be moved and transformed as a unit.

Sources:
- [cocos/2d/CCNode.cpp:719-735]()
- [cocos/2d/CCNode.cpp:904-984]()

### Transformations and Coordinate Systems

Nodes have two coordinate systems:
- Local: Relative to the parent node
- World: Absolute coordinates in the scene

Coordinate Systems:

```mermaid
graph TD
    A["World Coordinates"] -->|"convertToNodeSpace()"| B["Node Local Coordinates"]
    B -->|"convertToWorldSpace()"| A
    
    subgraph "Transformation Chain"
    D["Position"] --> E["Rotation"]
    E --> F["Scale"]
    F --> G["Skew"]
    end
```

The node's transformation matrix is computed in `getNodeToParentTransform()` and cached for efficiency. When you modify a node's position, scale, or rotation, its transform is marked as dirty and will be recomputed the next time it's needed.

Sources:
- [cocos/2d/CCNode.cpp:495-568]()
- [cocos/2d/CCNode.cpp:1170-1202]()

### Visit and Draw Process

The rendering process involves two main methods:
- `visit()`: Traverses the node and its children, sorting them by z-order
- `draw()`: Renders the node

This process is triggered each frame by the Director:

1. Director calls `Scene::visit()`
2. Each node's `visit()` sorts children by z-order and calls `visit()` on each one
3. Before and after visiting children, a node calls its own `draw()` method

The implementation of `visit()` shows this process:

[cocos/2d/CCNode.cpp:1211-1257]()

The rendering order respects the z-order of each node. Children with negative z-order are drawn first, then the node itself, then children with zero or positive z-order.

Sources:
- [cocos/2d/CCNode.cpp:1153-1162]()
- [cocos/2d/CCNode.cpp:1211-1257]()
- [cocos/renderer/CCRenderer.cpp:247-308]()

## Scene Class

A Scene is a special type of Node that represents a complete screen or level in your game. It serves as the root of the scene graph and is managed by the Director.

### Creating Scenes

A basic Scene can be created with:

```cpp
auto scene = Scene::create();
Director::getInstance()->runWithScene(scene);
```

The implementation shows how a Scene is initialized:

[cocos/2d/CCScene.cpp:117-138]()

Scenes differ from regular Nodes in that they:
- Ignore the anchor point for positioning
- Have a default camera
- Can integrate with the physics system

Sources:
- [cocos/2d/CCScene.h:41-99]()
- [cocos/2d/CCScene.cpp:52-66]()

### Scene Management

The Director manages which Scene is active:

```cpp
// Replace the current scene
Director::getInstance()->replaceScene(newScene);

// Pause the current scene and run another one
Director::getInstance()->pushScene(pauseScene);

// Return to the previous scene
Director::getInstance()->popScene();
```

Scene and Director Relationship:

```mermaid
graph TD
    A["Director"] -->|"manages"| B["Current Scene"]
    A -->|"stores"| C["Scene Stack"]
    A -->|"calls"| D["Scene::render()"]
    D -->|"uses"| E["Renderer"]
    B -->|"contains"| F["Nodes (Layers, Sprites, etc.)"]
```

The Director maintains a stack of scenes, allowing you to push and pop scenes for things like pause menus or level transitions.

Sources:
- [cocos/base/CCDirector.cpp:98-108]()
- [cocos/base/CCDirector.cpp:248-327]()

### Camera System

Scenes have a default camera that defines the view:

```cpp
auto camera = scene->getDefaultCamera();
camera->setPosition(Vec2(100, 100));
```

The Scene's constructor shows it creates a default camera:

[cocos/2d/CCScene.cpp:52-66]()

The rendering process for multiple cameras is handled in the `render` method:

[cocos/2d/CCScene.cpp:175-224]()

Multiple cameras can be used for effects like split-screen or mini-maps.

Sources:
- [cocos/2d/CCScene.cpp:52-66]()
- [cocos/2d/CCScene.cpp:175-224]()

### Physics Integration

Scenes can integrate with the physics system:

```cpp
auto scene = Scene::createWithPhysics();
auto physicsWorld = scene->getPhysicsWorld();
physicsWorld->setGravity(Vec2(0, -98));
```

This enables physics simulations and collision detection:

[cocos/physics/CCPhysicsWorld.cpp:300-358]()

Physics bodies can be attached to nodes to make them participate in the physics simulation. The physics world updates the positions and rotations of nodes based on physics calculations.

Sources:
- [cocos/physics/CCPhysicsWorld.cpp:80-96]()
- [cocos/physics/CCPhysicsBody.cpp:126-155]()

## Common Design Patterns

### Typical Scene Organization

A common pattern is to organize a scene into layers:

```cpp
auto scene = Scene::create();
auto backgroundLayer = Layer::create();
auto gameLayer = Layer::create();
auto uiLayer = Layer::create();

scene->addChild(backgroundLayer, 0); // Bottom layer
scene->addChild(gameLayer, 1);       // Middle layer
scene->addChild(uiLayer, 2);         // Top layer
```

Typical Scene Organization:

```mermaid
graph TD
    A["Scene"] -->|"z-order 0"| B["Background Layer"]
    A -->|"z-order 1"| C["Game Layer"]
    A -->|"z-order 2"| D["UI Layer"]
    B -->|"contains"| E["Background Sprites"]
    C -->|"contains"| F["Game Objects"]
    D -->|"contains"| G["UI Elements"]
```

This approach separates concerns and allows for easy management of different parts of your game screen.

Sources:
- [cocos/2d/CCLayer.h:63-94]()
- [cocos/2d/CCLayer.cpp:54-94]()

### Performance Considerations

- **Minimize node count**: Each node adds overhead to the rendering process
- **Batch similar sprites**: Use `SpriteBatchNode` for sprites sharing the same texture
- **Limit the depth of your scene graph**: Deep hierarchies can slow down transform calculations
- **Be careful with custom draw methods**: They can bypass optimizations
- **Use node culling**: Set `node->setCascadeVisibleTest(true)` to skip rendering invisible branches

The rendering system is designed to be efficient, but it's still important to be mindful of how you structure your scene graph.

Sources:
- [cocos/renderer/CCRenderer.cpp:310-356]()
- [cocos/2d/CCNode.cpp:1211-1257]()

## Relationship with Other Systems

Nodes and Scenes interact with several other systems in Cocos2d-x:

- **Director**: Manages the active scene and the game loop
- **Renderer**: Handles the actual drawing of nodes to the screen
- **Action System**: Provides animations and movements for nodes
- **Event System**: Allows nodes to receive touch, keyboard, and custom events
- **Physics System**: Integrates physics simulation with the scene graph

Understanding these relationships is key to making the most of Cocos2d-x's architecture.

Sources:
- [cocos/base/CCDirector.cpp:248-327]()
- [cocos/renderer/CCRenderer.cpp:197-224]()

---

# Page: Director

# Director

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AUTHORS
- CHANGELOG
- README.md
- cmake/README.md
- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/cocos2d.cpp
- cocos/cocos2d.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- docs/RELEASE_NOTES.md
- docs/RELEASE_NOTES_CN.md
- docs/doxygen.config
- docs/framework_architecture_v4.png
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h

</details>



The Director is a core component in the Cocos2d-x game engine that manages the game's lifecycle, scene transitions, rendering, and the main game loop. As a singleton, it serves as the central controller for the entire application, coordinating the execution of scenes and controlling how and when they are rendered.

## Overview

The Director handles several critical aspects of a Cocos2d-x application:

- Initializes and manages the OpenGL/Metal rendering context
- Controls the game loop and frame timing
- Manages scenes and transitions between them
- Coordinates rendering and update processes
- Provides matrix transformations and projection settings
- Dispatches events for various stages of the frame lifecycle

```mermaid
graph TD
    subgraph "Director Core Responsibilities"
        A["Game Loop"] --> B["Scene Management"]
        A --> C["Rendering Coordination"]
        A --> D["Event Dispatching"]
        A --> E["Matrix Transformations"]
        A --> F["Projection Management"]
    end
```

Sources: [cocos/base/CCDirector.h:90-92](). [cocos/base/CCDirector.cpp:247-334]()

## Singleton Pattern and Initialization

The Director follows the singleton pattern, providing a globally accessible instance through the `getInstance()` method. The Director is initialized when first accessed and remains active until the application terminates.

```cpp
Director* Director::getInstance()
{
    if (!s_SharedDirector)
    {
        s_SharedDirector = new (std::nothrow) Director;
        CCASSERT(s_SharedDirector, "FATAL: Not enough memory");
        s_SharedDirector->init();
    }

    return s_SharedDirector;
}
```

During initialization, the Director sets up critical components including:

- Scheduler (for timing and callbacks)
- ActionManager (for scene animations)
- EventDispatcher (for event handling)
- Renderer (for graphics rendering)
- TextureCache (for texture management)

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Dir as "Director"
    participant Sched as "Scheduler"
    participant Action as "ActionManager"
    participant Event as "EventDispatcher"
    participant Rend as "Renderer"
    
    App->>Dir: getInstance()
    activate Dir
    Dir->>Dir: init()
    Dir->>Sched: create
    Dir->>Action: create
    Dir->>Sched: scheduleUpdate(ActionManager)
    Dir->>Event: create
    Dir->>Event: create custom events
    Dir->>Rend: create
    deactivate Dir
    App->>Dir: runWithScene(scene)
```

Sources: [cocos/base/CCDirector.cpp:98-156]()

## Game Loop

The game loop is the heart of any game engine, and in Cocos2d-x, the Director manages this process through the `drawScene()` method. This method is called repeatedly during runtime to update game logic and render visuals.

The game loop performs the following key operations:

1. Calculate delta time between frames
2. Poll for input events
3. Update game logic (via Scheduler)
4. Clear the rendering buffer
5. Transition to next scene (if needed)
6. Render the current scene
7. Present the frame to the screen

```mermaid
flowchart TD
    subgraph "Director::drawScene()"
        A["beginFrame()"] --> B["calculateDeltaTime()"]
        B --> C["pollEvents()"]
        C --> D{"paused?"}
        D -->|No| E["dispatchEvent(EVENT_BEFORE_UPDATE)"]
        E --> F["scheduler->update(deltaTime)"]
        F --> G["dispatchEvent(EVENT_AFTER_UPDATE)"]
        D -->|Yes| H["clear buffers"]
        G --> H
        H --> I["dispatchEvent(EVENT_BEFORE_DRAW)"]
        I --> J{"nextScene?"}
        J -->|Yes| K["setNextScene()"]
        J -->|No| L
        K --> L["render runningScene"]
        L --> M["render notification node"]
        M --> N["updateFrameRate()"]
        N --> O{"displayStats?"}
        O -->|Yes| P["showStats()"]
        O -->|No| Q
        P --> Q["renderer->render()"]
        Q --> R["dispatchEvent(EVENT_AFTER_DRAW)"]
        R --> S["swapBuffers()"]
        S --> T["endFrame()"]
    end
```

Sources: [cocos/base/CCDirector.cpp:247-334](), [cocos/base/CCDirector.cpp:336-369]()

## Scene Management

The Director manages a stack of Scene objects, with only one scene being active at a time. It provides methods to transition between scenes:

- `runWithScene`: Initialize the Director with the first scene
- `replaceScene`: Replace the current scene with a new one
- `pushScene`: Pause current scene and push a new scene onto the stack
- `popScene`: Remove the current scene and resume the previous one
- `popToRootScene`: Pop scenes until reaching the first scene
- `popToSceneStackLevel`: Pop scenes until reaching the specified level

```mermaid
stateDiagram-v2
    [*] --> Empty: Initialize Director
    Empty --> SceneA: runWithScene(SceneA)
    SceneA --> SceneB: replaceScene(SceneB)
    SceneB --> SceneC: pushScene(SceneC)
    SceneC --> SceneB: popScene()
    SceneB --> SceneD: replaceScene(SceneD)
    SceneD --> SceneA: popToRootScene()
    SceneA --> [*]: end

    state "Scene Stack" as Stack {
        Empty: Empty Stack
        SceneA: Scene A (running)
        SceneB: Scene B (running)
        SceneC: Scene C (running)
             : Scene B (paused)
        SceneD: Scene D (running)
    }
```

Sources: [cocos/base/CCDirector.cpp:779-978]()

## Rendering Pipeline Coordination

The Director works closely with the Renderer to manage the rendering pipeline:

1. The Director calls `drawScene()` in each frame
2. It prepares the rendering state (projection, viewport, etc.)
3. It triggers the scene to render itself via the renderer
4. The rendering commands are collected and executed
5. The final image is presented to the screen

```mermaid
sequenceDiagram
    participant Dir as "Director"
    participant Scene as "Scene"
    participant Rend as "Renderer"
    participant GL as "Graphics API"
    
    Dir->>Rend: beginFrame()
    Dir->>Dir: calculateDeltaTime()
    Dir->>Dir: updateLogic()
    Dir->>Rend: clear()
    Dir->>Scene: visit(renderer)
    Scene->>Rend: addCommand(command)
    loop for all RenderCommands
        Rend->>Rend: process commands
    end
    Dir->>Rend: render()
    Rend->>GL: execute graphics commands
    Dir->>Rend: endFrame()
    Dir->>GL: swapBuffers()
```

Sources: [cocos/base/CCDirector.cpp:247-334](), [cocos/renderer/CCRenderer.cpp:359-375]()

## Matrix Transformations

The Director maintains separate matrix stacks for model-view, projection, and texture transformations. These matrices are essential for translating 3D objects into the 2D screen space.

```mermaid
graph TD
    subgraph "Matrix Stack Types"
        MV["Model-View Matrix Stack"]
        PM["Projection Matrix Stack"]
        TM["Texture Matrix Stack"]
    end
    
    subgraph "Matrix Operations"
        PUSH["pushMatrix()"]
        POP["popMatrix()"]
        LOAD["loadMatrix()"]
        IDENT["loadIdentityMatrix()"]
        MULT["multiplyMatrix()"]
    end
    
    MV --- PUSH
    MV --- POP
    MV --- LOAD
    MV --- IDENT
    MV --- MULT
    
    PM --- PUSH
    PM --- POP
    PM --- LOAD
    PM --- IDENT
    PM --- MULT
    
    TM --- PUSH
    TM --- POP
    TM --- LOAD
    TM --- IDENT
    TM --- MULT
```

Sources: [cocos/base/CCDirector.cpp:443-588]()

## Projection Types

The Director supports three types of projections:

1. `_2D`: Orthographic projection (flat, no perspective)
2. `_3D`: Perspective projection (with depth and foreshortening)
3. `CUSTOM`: User-defined projection

```mermaid
graph LR
    subgraph "Director::setProjection()"
        P["Projection"] --> P2D["2D Orthographic"]
        P --> P3D["3D Perspective"]
        P --> PC["Custom"]
    end
    
    P2D --> ORT["Create orthographic matrix"]
    P3D --> PER["Create perspective matrix"]
    PC --> CUST["Use custom projection"]
    
    ORT --> LOAD["Load matrix to stack"]
    PER --> LOAD
    CUST --> LOAD
    
    LOAD --> EVENT["Dispatch EVENT_PROJECTION_CHANGED"]
```

Sources: [cocos/base/CCDirector.cpp:590-644]()

## Event System

The Director manages several key events that are dispatched at specific points in the game loop:

| Event Name | Description | Timing |
|------------|-------------|--------|
| EVENT_BEFORE_UPDATE | Dispatched before Scheduler updates | Before game logic update |
| EVENT_AFTER_UPDATE | Dispatched after Scheduler updates | After game logic update |
| EVENT_BEFORE_DRAW | Dispatched before scene rendering | After clear, before draw |
| EVENT_AFTER_DRAW | Dispatched after scene rendering | After renderer finishes |
| EVENT_AFTER_VISIT | Dispatched after scene visits | After scene traversal |
| EVENT_BEFORE_SET_NEXT_SCENE | Dispatched before scene change | Before changing scenes |
| EVENT_AFTER_SET_NEXT_SCENE | Dispatched after scene change | After changing scenes |
| EVENT_PROJECTION_CHANGED | Dispatched when projection changes | After projection change |
| EVENT_RESET | Dispatched when Director resets | During reset |

Sources: [cocos/base/CCDirector.h:95-112](), [cocos/base/CCDirector.cpp:88-97](), [cocos/base/CCDirector.cpp:133-149]()

## Coordinate Transformations

The Director provides utility methods to convert between different coordinate systems:

- `convertToGL`: Converts screen coordinates to OpenGL coordinates
- `convertToUI`: Converts OpenGL coordinates to screen coordinates

These methods are essential for handling touch inputs and positioning UI elements correctly.

```mermaid
graph TD
    subgraph "Coordinate Systems"
        UI["UI Coordinates<br>(Top-Left Origin)"]
        GL["GL Coordinates<br>(Bottom-Left Origin)"]
    end
    
    UI -->|"convertToGL()"| GL
    GL -->|"convertToUI()"| UI
```

Sources: [cocos/base/CCDirector.cpp:685-730]()

## Director Lifecycle

The Director has a well-defined lifecycle:

1. **Creation**: When `getInstance()` is first called
2. **Initialization**: Sets up default values and core components
3. **First Scene**: `runWithScene()` starts the first scene
4. **Runtime**: Main loop runs continuously, processing updates and rendering
5. **Pause/Resume**: Can pause and resume the game loop
6. **End**: Director is released when the application terminates

```mermaid
stateDiagram-v2
    [*] --> Initialized: getInstance()
    Initialized --> Running: runWithScene()
    Running --> Paused: pause()
    Paused --> Running: resume()
    Running --> CleanUp: end()
    CleanUp --> [*]
```

Sources: [cocos/base/CCDirector.cpp:100-107](), [cocos/base/CCDirector.cpp:114-156](), [cocos/base/CCDirector.cpp:159-198]()

## Integration with Renderer

The Director works closely with the Renderer component to manage the graphics pipeline. The Renderer is responsible for collecting and executing rendering commands, while the Director orchestrates when and how rendering occurs.

```mermaid
graph TD
    subgraph "Director"
        DGL["drawScene()"]
        DRP["setProjection()"]
        DMT["Matrix Transforms"]
    end
    
    subgraph "Renderer"
        RBF["beginFrame()"]
        RR["render()"]
        REF["endFrame()"]
        RC["addCommand()"]
        RPC["process commands"]
    end
    
    DGL --> RBF
    DGL --> DRP
    DGL --> DMT
    DGL --> RR
    RR --> RPC
    DGL --> REF
    
    subgraph "Scene Graph"
        SV["Scene::visit()"]
        NV["Node::visit()"]
    end
    
    DGL --> SV
    SV --> NV
    NV --> RC
```

Sources: [cocos/base/CCDirector.cpp:247-334](), [cocos/renderer/CCRenderer.cpp:247-375]()

## Best Practices

When working with the Director:

1. Use `Director::getInstance()` to access the singleton instance
2. For scene transitions, prefer built-in methods like `replaceScene()` or `pushScene()`
3. Use the event system to hook into specific points in the frame lifecycle
4. Be careful when manipulating matrix stacks directly
5. Use `setAnimationInterval()` to control frame rate instead of custom timing logic
6. Always check if the Director is paused before performing time-sensitive operations

## Related Pages

- For more about Scene management, see [Nodes and Scenes](#2.1)
- For details on the rendering pipeline, see [Rendering System](#3)
- For information about the coordinate system, see [2D Graphics](#3.1)

---

# Page: Physics Integration

# Physics Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCAtlasNode.cpp
- cocos/2d/CCAtlasNode.h
- cocos/2d/CCLayer.cpp
- cocos/2d/CCLayer.h
- cocos/2d/CCMotionStreak.cpp
- cocos/2d/CCMotionStreak.h
- cocos/2d/CCNode.cpp
- cocos/2d/CCNode.h
- cocos/2d/CCParallaxNode.h
- cocos/2d/CCParticleBatchNode.cpp
- cocos/2d/CCParticleBatchNode.h
- cocos/2d/CCParticleExamples.h
- cocos/2d/CCParticleSystem.cpp
- cocos/2d/CCParticleSystem.h
- cocos/2d/CCParticleSystemQuad.cpp
- cocos/2d/CCParticleSystemQuad.h
- cocos/2d/CCProgressTimer.cpp
- cocos/2d/CCProgressTimer.h
- cocos/2d/CCProtectedNode.cpp
- cocos/2d/CCSprite.cpp
- cocos/2d/CCSprite.h
- cocos/2d/CCSpriteBatchNode.cpp
- cocos/2d/CCSpriteBatchNode.h
- cocos/2d/CCTransition.cpp
- cocos/2d/CCTransition.h
- cocos/2d/CCTransitionPageTurn.cpp
- cocos/2d/CCTransitionPageTurn.h
- cocos/2d/CCTransitionProgress.cpp
- cocos/2d/CCTransitionProgress.h
- cocos/physics/CCPhysicsBody.cpp
- cocos/physics/CCPhysicsBody.h
- cocos/physics/CCPhysicsContact.cpp
- cocos/physics/CCPhysicsContact.h
- cocos/physics/CCPhysicsHelper.h
- cocos/physics/CCPhysicsJoint.cpp
- cocos/physics/CCPhysicsJoint.h
- cocos/physics/CCPhysicsShape.cpp
- cocos/physics/CCPhysicsShape.h
- cocos/physics/CCPhysicsWorld.cpp
- cocos/physics/CCPhysicsWorld.h
- tests/cpp-tests/Classes/NodeTest/NodeTest.cpp
- tests/cpp-tests/Classes/NodeTest/NodeTest.h
- tests/cpp-tests/Classes/SceneTest/SceneTest.cpp
- tests/cpp-tests/Classes/SceneTest/SceneTest.h

</details>



The Cocos2d-x physics system provides a way to simulate realistic physical interactions in your game. This document explains how the physics system is integrated with the scene graph, allowing game objects to be affected by gravity, collisions, and other physical forces.

## Introduction

The Cocos2d-x physics engine is built on top of Chipmunk Physics, a fast and lightweight 2D rigid body physics library. The physics integration allows developers to add realistic physical behaviors to their game objects by attaching physics bodies to nodes in the scene graph.

Sources: [cocos/physics/CCPhysicsWorld.cpp:26-46](), [cocos/physics/CCPhysicsBody.cpp:25-46]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Scene Graph"
        Node["Node"]
        Scene["Scene"]
        Sprite["Sprite"]
    end
    
    subgraph "Physics System"
        PhysicsWorld["PhysicsWorld"]
        PhysicsBody["PhysicsBody"]
        PhysicsShape["PhysicsShape"]
        PhysicsJoint["PhysicsJoint"]
        PhysicsContact["PhysicsContact"]
    end
    
    Scene -- "contains" --> PhysicsWorld
    Node -- "has" --> PhysicsBody
    Sprite -- "is a" --> Node
    PhysicsWorld -- "manages" --> PhysicsBody
    PhysicsWorld -- "manages" --> PhysicsJoint
    PhysicsWorld -- "detects" --> PhysicsContact
    PhysicsBody -- "has one or more" --> PhysicsShape
    PhysicsJoint -- "connects" --> PhysicsBody
    PhysicsContact -- "involves" --> PhysicsShape
```

The physics system consists of several key components:

1. **PhysicsWorld**: The environment where all physics simulations take place
2. **PhysicsBody**: A body affected by physics forces and collisions
3. **PhysicsShape**: Defines the collision geometry of a physics body
4. **PhysicsJoint**: Connects two physics bodies with constraints
5. **PhysicsContact**: Represents a collision between two physics shapes

Sources: [cocos/physics/CCPhysicsWorld.h:99-107](). [cocos/physics/CCPhysicsBody.h:64-68](). [cocos/physics/CCPhysicsShape.h](), [cocos/physics/CCPhysicsJoint.h](), [cocos/physics/CCPhysicsContact.h]()

## Node and PhysicsBody Integration

```mermaid
classDiagram
    class Node {
        +setPosition()
        +getPosition()
        +setRotation()
        +getRotation()
        -_physicsBody
    }
    
    class PhysicsBody {
        +setPosition()
        +getPosition()
        +setRotation()
        +getRotation()
        +isDynamic()
        +setDynamic()
        -_node
    }
    
    Node "1" --> "0..1" PhysicsBody : has
```

In Cocos2d-x, a `Node` can have a `PhysicsBody` attached to it. This connection is established through a member variable in the `Node` class that references a `PhysicsBody` instance. This design creates a bidirectional relationship:

1. When you move or rotate a node, the attached physics body moves and rotates accordingly
2. When physics simulation updates a physics body's position and rotation, the corresponding node automatically updates its position and rotation

This bidirectional relationship ensures that the visual representation (node) and physical representation (physics body) stay synchronized.

Sources: [cocos/2d/CCNode.h:5344-5346](). [cocos/2d/CCNode.cpp:116-118](), [cocos/physics/CCPhysicsBody.cpp:369-402]()

## Creating and Using Physics Bodies

Physics bodies can be created with various shapes and attached to nodes. Cocos2d-x provides several factory methods for creating common physics body shapes:

| Creation Method | Description | Example Use Case |
|-----------------|-------------|------------------|
| `PhysicsBody::create()` | Creates a basic physics body | Generic objects |
| `PhysicsBody::createCircle()` | Creates a circle-shaped body | Balls, wheels |
| `PhysicsBody::createBox()` | Creates a box-shaped body | Crates, platforms |
| `PhysicsBody::createPolygon()` | Creates a polygon-shaped body | Complex shapes |
| `PhysicsBody::createEdgeSegment()` | Creates a line segment | Boundaries, platforms |
| `PhysicsBody::createEdgeBox()` | Creates a hollow box | Enclosed areas |

Example usage:

```cpp
// Create a sprite
auto sprite = Sprite::create("ball.png");
scene->addChild(sprite);

// Create a circular physics body
auto physicsBody = PhysicsBody::createCircle(sprite->getContentSize().width/2);
physicsBody->setDynamic(true);

// Attach the physics body to the sprite
sprite->setPhysicsBody(physicsBody);
```

Sources: [cocos/physics/CCPhysicsBody.cpp:126-281](). [cocos/physics/CCPhysicsBody.h:76-144]()

## Physics Simulation Cycle

```mermaid
sequenceDiagram
    participant Director
    participant Scene
    participant PhysicsWorld
    participant Node
    participant PhysicsBody
    
    Director->>Scene: update(dt)
    Scene->>PhysicsWorld: update(dt)
    PhysicsWorld->>PhysicsWorld: simulate physics
    PhysicsWorld->>PhysicsBody: update position/rotation
    PhysicsBody->>Node: sync position/rotation
    Node->>Node: updateTransform()
```

The physics simulation follows a specific cycle:

1. During each frame, the game's main loop calls the scene's update method
2. The scene updates the physics world with the time delta
3. The physics world simulates all physical interactions (gravity, collisions, etc.)
4. After simulation, physics bodies update their positions and rotations
5. Nodes attached to physics bodies synchronize their transforms with the updated physics bodies
6. The scene graph is rendered with the updated transforms

Sources: [cocos/physics/CCPhysicsWorld.cpp:588-643](). [cocos/physics/CCPhysicsBody.cpp:369-402]()

## Collision Detection and Response

The physics system provides a comprehensive collision detection and response mechanism. When two physics bodies collide, several callbacks are triggered at different stages of the collision:

```mermaid
sequenceDiagram
    participant PhysicsWorld
    participant BodyA
    participant BodyB
    participant EventDispatcher
    participant UserCallbacks
    
    BodyA->>BodyB: contact begins
    PhysicsWorld->>PhysicsWorld: collisionBeginCallback()
    PhysicsWorld->>EventDispatcher: dispatchEvent(BEGIN)
    EventDispatcher->>UserCallbacks: onContactBegin()
    
    Note over PhysicsWorld,UserCallbacks: Physics engine prepares to solve collision
    PhysicsWorld->>PhysicsWorld: collisionPreSolveCallback()
    PhysicsWorld->>EventDispatcher: dispatchEvent(PRESOLVE)
    EventDispatcher->>UserCallbacks: onContactPreSolve()
    
    Note over PhysicsWorld,UserCallbacks: Physics engine solves collision
    PhysicsWorld->>PhysicsWorld: collisionPostSolveCallback()
    PhysicsWorld->>EventDispatcher: dispatchEvent(POSTSOLVE)
    EventDispatcher->>UserCallbacks: onContactPostSolve()
    
    Note over PhysicsWorld,UserCallbacks: Bodies separate
    BodyA->>BodyB: contact ends
    PhysicsWorld->>PhysicsWorld: collisionSeparateCallback()
    PhysicsWorld->>EventDispatcher: dispatchEvent(SEPARATE)
    EventDispatcher->>UserCallbacks: onContactSeparate()
```

The collision events are:

1. **BEGIN**: Triggered when two bodies start to collide
2. **PRESOLVE**: Triggered before the physics engine solves the collision
3. **POSTSOLVE**: Triggered after the physics engine solves the collision
4. **SEPARATE**: Triggered when two bodies separate

You can listen for these events and implement custom collision responses:

```cpp
auto contactListener = EventListenerPhysicsContact::create();
contactListener->onContactBegin = [](PhysicsContact& contact) {
    // Handle collision begin
    return true; // Return true to process this collision, false to ignore
};
```

Sources: [cocos/physics/CCPhysicsWorld.cpp:300-396](). [cocos/physics/CCPhysicsContact.h](), [cocos/physics/CCPhysicsContact.cpp]()

## Physics Material and Filtering

Physics materials define how bodies interact with each other during collisions, while collision filtering determines which bodies can collide with each other.

### Physics Material

Physics material properties include:

- **Density**: Affects the mass of the body
- **Restitution**: Controls how bouncy the body is (0.0 = no bounce, 1.0 = perfect bounce)
- **Friction**: Controls how much bodies resist sliding across each other

```cpp
PhysicsMaterial material(density, restitution, friction);
auto body = PhysicsBody::createCircle(radius, material);
```

### Collision Filtering

Collision filtering is done using category and mask bits:

- **Category Bitmask**: Defines what category this body belongs to
- **Contact Test Bitmask**: Defines which categories this body wants to receive contact notifications for
- **Collision Bitmask**: Defines which categories this body can collide with

```cpp
// Setup collision groups
const int PLAYER_CATEGORY = 1;
const int ENEMY_CATEGORY = 2;
const int WALL_CATEGORY = 4;

// Player collides with walls but not enemies
playerBody->setCategoryBitmask(PLAYER_CATEGORY);
playerBody->setCollisionBitmask(WALL_CATEGORY);
playerBody->setContactTestBitmask(ENEMY_CATEGORY | WALL_CATEGORY);
```

Sources: [cocos/physics/CCPhysicsBody.h:620-658](). [cocos/physics/CCPhysicsWorld.cpp:330-348]()

## Physics Debugging

Cocos2d-x provides a way to visualize physics bodies, joints, and contacts for debugging purposes:

```cpp
// Enable physics debug drawing
scene->getPhysicsWorld()->setDebugDrawMask(PhysicsWorld::DEBUGDRAW_ALL);
```

The debug draw modes include:

- **DEBUGDRAW_NONE**: Draw nothing
- **DEBUGDRAW_SHAPE**: Draw shapes
- **DEBUGDRAW_JOINT**: Draw joints
- **DEBUGDRAW_CONTACT**: Draw contacts
- **DEBUGDRAW_ALL**: Draw everything

Sources: [cocos/physics/CCPhysicsWorld.cpp:48-52](). [cocos/physics/CCPhysicsWorld.cpp:268-298]()

## Best Practices and Tips

1. **Performance considerations**:
   - Avoid using too many complex physics bodies in a scene
   - Use simple shapes like circles and boxes when possible
   - Consider using edge shapes for static boundaries instead of solid shapes

2. **Memory management**:
   - Physics bodies are automatically released when their node is destroyed
   - To manually remove a physics body from a node: `node->setPhysicsBody(nullptr)`

3. **Simulation stability**:
   - Avoid very small or very large physics bodies
   - Tune the world update frequency if needed using `setUpdateRate()`
   - Avoid extreme force values that could cause instability

4. **Important note on transformation**:
   - Scale and skew operations on nodes don't properly affect physics bodies
   - Best practice is to create appropriately sized physics bodies rather than scaling them

Sources: [cocos/physics/CCPhysicsBody.cpp](). [cocos/physics/CCPhysicsWorld.cpp]()

## Conclusion

The physics integration in Cocos2d-x provides a powerful way to add realistic physical interactions to your games. By attaching physics bodies to nodes in the scene graph, you can create dynamic and interactive gameplay experiences with minimal effort.

For more information about specific physics components, refer to these related pages:
- For detailed information on physics bodies, see [Physics Bodies](#2.3.1)
- For information on joints and constraints, see [Physics Joints](#2.3.2)
- For advanced collision detection, see [Physics Contacts](#2.3.3)

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/3d/CCAnimate3D.cpp
- cocos/3d/CCAnimate3D.h
- cocos/3d/CCAnimation3D.cpp
- cocos/3d/CCAnimation3D.h
- cocos/3d/CCAnimationCurve.h
- cocos/3d/CCAnimationCurve.inl
- cocos/3d/CCBundle3D.cpp
- cocos/3d/CCBundle3D.h
- cocos/3d/CCBundle3DData.h
- cocos/3d/CCBundleReader.cpp
- cocos/3d/CCBundleReader.h
- cocos/3d/CCMesh.cpp
- cocos/3d/CCMesh.h
- cocos/3d/CCMeshSkin.cpp
- cocos/3d/CCMeshSkin.h
- cocos/3d/CCObjLoader.h
- cocos/3d/CCSkeleton3D.cpp
- cocos/3d/CCSkeleton3D.h
- cocos/3d/CCSprite3D.cpp
- cocos/3d/CCSprite3D.h
- cocos/3d/CCSprite3DMaterial.cpp
- cocos/3d/CCSprite3DMaterial.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/renderer/CCMaterial.cpp
- cocos/renderer/CCMaterial.h
- cocos/renderer/CCMeshCommand.cpp
- cocos/renderer/CCMeshCommand.h
- cocos/renderer/CCPass.cpp
- cocos/renderer/CCPass.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderState.cpp
- cocos/renderer/CCRenderState.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTechnique.cpp
- cocos/renderer/CCTechnique.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/3D_positionNormalTexture.vert
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- tests/cpp-tests/Classes/MaterialSystemTest/MaterialSystemTest.cpp
- tests/cpp-tests/Classes/MaterialSystemTest/MaterialSystemTest.h
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.h
- tests/cpp-tests/Resources/Materials/3d_effects.material
- tests/cpp-tests/Resources/Materials/auto_binding_test.material
- tests/cpp-tests/Resources/Shaders3D/3d_color_normal_tex.frag
- tests/cpp-tests/Resources/Shaders3D/3d_color_tex.frag

</details>



The Cocos2d-x rendering system is responsible for drawing all visible elements on screen, managing the rendering pipeline, and providing interfaces for 2D and 3D graphics. This document explains how the rendering architecture works, from high-level command generation to low-level graphics API execution.

## Overview

The rendering system follows a command-based architecture where visual elements (such as sprites, meshes, and particles) generate rendering commands that are collected, sorted, and processed by a central renderer. The system supports both 2D and 3D rendering within the same scene graph and provides abstractions over different graphics backends (OpenGL, Metal).

### Rendering Pipeline

```mermaid
flowchart LR
    subgraph Input["Input Data"]
        Nodes["Nodes<br>(Sprites, Sprite3D)"]
        Materials["Materials/Textures"]
        Shaders["Shaders"]
    end

    subgraph Pipeline["Rendering Pipeline"]
        Director["Director"]
        Scene["Scene"]
        Visit["Visit/Draw"]
        Renderer["Renderer"]
        Commands["Command Queue"]
        Backend["Backend Renderer"]
    end

    Nodes --> Visit
    Materials --> Visit
    Shaders --> Visit
    
    Director -->|"drawScene()"| Scene
    Scene -->|"render()"| Visit
    Visit -->|"addCommand()"| Commands
    Renderer -->|"process"| Commands
    Commands -->|"execute"| Backend
    Director -->|"beginFrame/endFrame"| Renderer
```

Sources: cocos/base/CCDirector.cpp:247-326, cocos/renderer/CCRenderer.cpp:358-374

## Core Components

### Director

The Director class orchestrates the rendering process. It manages the active scene, controls the game loop, and initiates rendering by calling the Renderer. 

Key responsibilities related to rendering:
- Starts and ends the rendering of each frame
- Controls the projection matrix (2D/3D)
- Maintains the matrix stacks
- Calls the renderer to draw the scene

```cpp
// In Director::drawScene()
_renderer->beginFrame();
// Update logic, event processing, etc.
_renderer->clear(ClearFlag::ALL, _clearColor, 1, 0, -10000.0);
// Scene rendering
_renderer->render();
_renderer->endFrame();
```

Sources: cocos/base/CCDirector.cpp:247-326, cocos/base/CCDirector.h:590-619

### Renderer

The Renderer is responsible for collecting, sorting, and executing rendering commands. It interfaces with the backend rendering systems, manages render queues, and applies state changes.

```mermaid
classDiagram
    class Renderer {
        -RenderQueue _renderGroups[]
        -CommandBuffer* _commandBuffer
        +init()
        +beginFrame()
        +endFrame()
        +addCommand(RenderCommand*)
        +render()
        +clear(ClearFlag, Color4F, float, int, float)
        -visitRenderQueue(RenderQueue&)
        -processRenderCommand(RenderCommand*)
    }
    
    class RenderQueue {
        -vector<RenderCommand*> _commands[QUEUE_COUNT]
        +push_back(RenderCommand*)
        +sort()
        +clear()
    }
    
    class RenderCommand {
        +Type _type
        +float _globalOrder
        +bool _isTransparent
        +virtual void execute()
    }
    
    RenderCommand <|-- TrianglesCommand
    RenderCommand <|-- MeshCommand
    RenderCommand <|-- CustomCommand
    RenderCommand <|-- GroupCommand
    
    Renderer "1" o-- "n" RenderQueue
    RenderQueue "1" o-- "n" RenderCommand
```

Sources: cocos/renderer/CCRenderer.cpp:159-202, cocos/renderer/CCRenderer.h:128-140

### Render Command Types

The rendering system uses different command types for different rendering tasks:

1. **TrianglesCommand**: Used for efficient batching of 2D triangles (sprites, etc.)
2. **MeshCommand**: For rendering 3D meshes
3. **CustomCommand**: For user-defined rendering operations
4. **GroupCommand**: For grouping render commands that should be processed together
5. **CallbackCommand**: For executing callback functions in the render thread
6. **CaptureScreenCommand**: For capturing the screen to an image

Sources: cocos/renderer/CCRenderer.cpp:246-307

### Render Queues

Render commands are sorted into different queues based on their z-order and type to ensure correct rendering order:

```mermaid
flowchart TD
    subgraph "RenderQueue Processing Order"
        GlobalNeg["1. GLOBALZ_NEG<br>(z < 0)"]
        Opaque3D["2. OPAQUE_3D<br>(z = 0, opaque 3D)"]
        Transparent3D["3. TRANSPARENT_3D<br>(z = 0, transparent 3D)"]
        GlobalZero["4. GLOBALZ_ZERO<br>(z = 0, 2D objects)"]
        GlobalPos["5. GLOBALZ_POS<br>(z > 0)"]
    end
```

Sources: cocos/renderer/CCRenderer.cpp:315-346, cocos/renderer/CCRenderer.h:74-87

## Scene Rendering

### Scene Graph Traversal

During rendering, the scene graph is traversed in a specific order:

1. Scene starts the rendering process for each active camera
2. Nodes are visited in order of z-value (negative to positive)
3. Each node's `draw` method generates render commands
4. Commands are sorted and executed by the renderer

```mermaid
flowchart TD
    Scene -->|"render()"| Camera
    Camera -->|"apply()"| Visit["Visit Scene Graph"]
    Visit -->|"For each child"| SortChildren["Sort Children by Z"]
    SortChildren --> ProcessNegativeZ["Process Children with Z < 0"]
    ProcessNegativeZ --> DrawSelf["Draw Self"]
    DrawSelf --> ProcessPositiveZ["Process Children with Z > 0"]
    ProcessPositiveZ --> Renderer["Renderer::render()"]
```

Sources: cocos/2d/CCScene.cpp:175-250

### 3D Rendering

The 3D rendering process involves several components:

1. **Sprite3D**: Represents a 3D model with meshes, materials, and animations
2. **Mesh**: Contains vertex data, indices, and rendering properties
3. **MeshSkin**: Handles skeletal animation for skinned meshes
4. **Material**: Defines the visual appearance through textures and shaders

```mermaid
classDiagram
    class Sprite3D {
        -Vector<Mesh*> _meshes
        -Skeleton3D* _skeleton
        +draw(Renderer*, Mat4, uint32_t)
        +initWithFile(string)
        +getMeshByIndex(int)
        +getMeshByName(string)
        +setMaterial(Material*)
    }
    
    class Mesh {
        -MeshIndexData* _meshIndexData
        -Material* _material
        -MeshSkin* _skin
        +draw(Renderer*, float, Mat4, uint32_t, uint, Vec4, bool)
        +setTexture(Texture2D*)
        +getMaterial()
    }
    
    class Material {
        -Technique* _currentTechnique
        +getTechnique()
        +setTechnique(string)
        +getStateBlock()
    }
    
    Sprite3D "1" o-- "n" Mesh
    Mesh "1" o-- "1" Material
    Mesh "1" o-- "0..1" MeshSkin
```

Sources: cocos/3d/CCSprite3D.cpp:759-803, cocos/3d/CCMesh.cpp:292-535

## Material System

Materials control how objects are rendered by defining:
- Shaders to use
- Texture mappings
- Render states (blending, depth testing, etc.)
- Uniform values for shader parameters

```mermaid
flowchart TD
    Material["Material"] -->|"contains"| Technique["Technique"]
    Technique -->|"contains"| Pass["Pass"]
    Pass -->|"uses"| ProgramState["ProgramState (Shader)"]
    Pass -->|"contains"| RenderState["RenderState"]
    ProgramState -->|"sets"| Uniforms["Uniform Values"]
    ProgramState -->|"sets"| TextureBinding["Texture Bindings"]
    RenderState -->|"controls"| DepthTest["Depth Testing"]
    RenderState -->|"controls"| Blending["Blend Mode"]
    RenderState -->|"controls"| Culling["Face Culling"]
```

Sources: cocos/renderer/CCMaterial.cpp, cocos/3d/CCMesh.cpp:268-290

## Backend Rendering

The rendering system abstracts the underlying graphics API through a backend interface. Currently supported backends are:

1. **OpenGL**: On most platforms
2. **Metal**: On Apple platforms

The backend interface includes:
- **CommandBuffer**: Collects rendering commands
- **RenderPipeline**: Defines the graphics pipeline state
- **Buffers**: For vertex and index data
- **Textures**: For image data
- **Program/Shader**: For GPU code execution

Sources: cocos/renderer/backend/opengl/CommandBufferGL.cpp, cocos/renderer/backend/metal/CommandBufferMTL.mm

## Light Integration

The rendering system integrates with the lighting system:

1. Sprite3D checks if lighting is needed when drawing
2. Light uniform values are passed to shaders
3. Different light types are supported (directional, point, spot)

```cpp
// In Sprite3D::draw
const auto& scene = Director::getInstance()->getRunningScene();
if (scene) {
    const auto lights = scene->getLights();
    bool usingLight = false;
    for (const auto light : lights) {
        usingLight = light->isEnabled() && 
            ((static_cast<unsigned int>(light->getLightFlag()) & _lightMask) > 0);
        if (usingLight) break;
    }
    // Update shaders if lighting has changed
    if (usingLight != _shaderUsingLight) {
        genMaterial(usingLight);
    }
}
```

Sources: cocos/3d/CCSprite3D.cpp:770-791, cocos/3d/CCMesh.cpp:69-92

## Performance Optimizations

Several optimizations are used in the rendering system:

1. **Command Batching**: Similar TrianglesCommands are batched to reduce draw calls
2. **Render Queue Sorting**: Minimizes state changes by grouping similar commands
3. **View Frustum Culling**: Skips rendering of objects outside the camera view
4. **Depth Sorting**: Ensures proper rendering of transparent objects

Sources: cocos/renderer/CCRenderer.cpp:552-658

## Common 3D Features

The rendering system supports various 3D features:

### Model Loading

Supports multiple 3D model formats:
- **.c3b**: Binary format (preferred for production)
- **.c3t**: Text-based format (JSON)
- **.obj**: Common 3D model format

Sources: cocos/3d/CCBundle3D.cpp:230-254

### Animation System

Animate3D class provides 3D animation capabilities:
- Skeletal animation
- Keyframe interpolation
- Blending between animations
- Weight and speed control

Sources: cocos/3d/CCAnimate3D.cpp:42-59

### Skinned Mesh

For animated 3D models:
- Bone-vertex skinning
- Skeletal hierarchy
- Pose transformation

Sources: cocos/3d/CCMeshSkin.cpp

## Advanced Usage Examples

From the test files, we can see examples of advanced rendering techniques:

1. **UV Animation**: Animated texture coordinates
   ```cpp
   // Update texture coordinates
   _cylinder_texture_offset += 0.3*dt;
   auto offsetLoc = _state->getUniformLocation("offset");
   _state->setUniform(offsetLoc, &_cylinder_texture_offset, sizeof(_cylinder_texture_offset));
   ```

2. **Fake Shadows**: Shadow simulation for 3D objects
   ```cpp
   // Pass the newest orc position to shader
   auto location = _state->getUniformLocation("u_target_pos");
   auto position = _orc->getPosition3D();
   _state->setUniform(location, &position, sizeof(position));
   ```

3. **Custom Shaders**: Example with a toon shader effect
   ```cpp
   auto teapot = Sprite3D::create("Sprite3DTest/teapot.c3b");
   auto mat = Sprite3DMaterial::createWithFilename("Sprite3DTest/BasicToon.material");
   teapot->setMaterial(mat);
   ```

Sources: tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:294-315, tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:471-474, tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:562-572

## Relationship with Other Systems

The rendering system interacts with several other systems in the engine:

- **Scene Graph System** ([2](#2)): Provides the hierarchy and traversal order for rendering
- **Director** ([2.2](#2.2)): Controls the game loop and initiates rendering
- **Camera System**: Defines view and projection matrices for rendering
- **Animation System**: Updates visual state for animated objects
- **Material System**: Defines visual appearance of rendered objects
- **Resource Loading**: Loads textures, models, and shaders

## Debugging and Troubleshooting

The engine provides several tools for debugging rendering issues:

1. **Debug Drawing**: For physics shapes, bounding boxes, etc.
2. **State Inspection**: Through the debug console
3. **Performance Statistics**: FPS counter, draw call statistics
4. **Render Tests**: Sample scenes demonstrating renderer features

## Common Pitfalls

1. **Z-Fighting**: When two surfaces are rendered at the same depth
   - Solution: Use `setDepthTest()` and ensure proper depth sorting

2. **Missing Textures**: If textures fail to load
   - Solution: Check file paths and format support

3. **Transparency Issues**: Incorrect rendering of transparent objects
   - Solution: Set proper blending modes and ensure correct depth sorting
   
4. **Performance Problems**: Too many draw calls
   - Solution: Use batching, reduce number of state changes, implement culling

Sources: tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:96-125

## Conclusion

The Cocos2d-x rendering system provides a flexible, high-performance graphics pipeline that supports both 2D and 3D content. By separating the rendering logic into a command-based system, it allows for efficient batching, proper depth sorting, and abstraction over different graphics APIs.

Understanding the rendering pipeline is essential for optimizing graphics performance and implementing custom visual effects in Cocos2d-x applications.

---

# Page: 2D Graphics

# 2D Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCAtlasNode.cpp
- cocos/2d/CCAtlasNode.h
- cocos/2d/CCLayer.cpp
- cocos/2d/CCLayer.h
- cocos/2d/CCMotionStreak.cpp
- cocos/2d/CCMotionStreak.h
- cocos/2d/CCNode.cpp
- cocos/2d/CCNode.h
- cocos/2d/CCParallaxNode.h
- cocos/2d/CCParticleBatchNode.cpp
- cocos/2d/CCParticleBatchNode.h
- cocos/2d/CCParticleExamples.h
- cocos/2d/CCParticleSystem.cpp
- cocos/2d/CCParticleSystem.h
- cocos/2d/CCParticleSystemQuad.cpp
- cocos/2d/CCParticleSystemQuad.h
- cocos/2d/CCProgressTimer.cpp
- cocos/2d/CCProgressTimer.h
- cocos/2d/CCProtectedNode.cpp
- cocos/2d/CCScene.cpp
- cocos/2d/CCScene.h
- cocos/2d/CCSprite.cpp
- cocos/2d/CCSprite.h
- cocos/2d/CCSpriteBatchNode.cpp
- cocos/2d/CCSpriteBatchNode.h
- cocos/2d/CCTransition.cpp
- cocos/2d/CCTransition.h
- cocos/2d/CCTransitionPageTurn.cpp
- cocos/2d/CCTransitionPageTurn.h
- cocos/2d/CCTransitionProgress.cpp
- cocos/2d/CCTransitionProgress.h
- cocos/base/CCDirector.cpp
- cocos/base/CCDirector.h
- cocos/base/ccUtils.cpp
- cocos/base/ccUtils.h
- cocos/physics/CCPhysicsBody.cpp
- cocos/physics/CCPhysicsBody.h
- cocos/physics/CCPhysicsContact.cpp
- cocos/physics/CCPhysicsContact.h
- cocos/physics/CCPhysicsHelper.h
- cocos/physics/CCPhysicsJoint.cpp
- cocos/physics/CCPhysicsJoint.h
- cocos/physics/CCPhysicsShape.cpp
- cocos/physics/CCPhysicsShape.h
- cocos/physics/CCPhysicsWorld.cpp
- cocos/physics/CCPhysicsWorld.h
- cocos/renderer/CCQuadCommand.cpp
- cocos/renderer/CCQuadCommand.h
- cocos/renderer/CCRenderCommand.cpp
- cocos/renderer/CCRenderCommand.h
- cocos/renderer/CCRenderer.cpp
- cocos/renderer/CCRenderer.h
- cocos/renderer/CCTextureCube.cpp
- cocos/renderer/CCTextureUtils.cpp
- cocos/renderer/CCTextureUtils.h
- cocos/renderer/CCTrianglesCommand.cpp
- cocos/renderer/CCTrianglesCommand.h
- cocos/renderer/backend/CommandBuffer.h
- cocos/renderer/backend/Program.cpp
- cocos/renderer/backend/Program.h
- cocos/renderer/backend/ProgramCache.cpp
- cocos/renderer/backend/ProgramCache.h
- cocos/renderer/backend/ProgramState.cpp
- cocos/renderer/backend/ProgramState.h
- cocos/renderer/backend/RenderPipeline.h
- cocos/renderer/backend/RenderPipelineDescriptor.h
- cocos/renderer/backend/ShaderCache.cpp
- cocos/renderer/backend/ShaderModule.h
- cocos/renderer/backend/Texture.cpp
- cocos/renderer/backend/Texture.h
- cocos/renderer/backend/Types.h
- cocos/renderer/backend/VertexLayout.cpp
- cocos/renderer/backend/VertexLayout.h
- cocos/renderer/backend/metal/CommandBufferMTL.h
- cocos/renderer/backend/metal/CommandBufferMTL.mm
- cocos/renderer/backend/metal/DepthStencilStateMTL.h
- cocos/renderer/backend/metal/ProgramMTL.h
- cocos/renderer/backend/metal/ProgramMTL.mm
- cocos/renderer/backend/metal/RenderPipelineMTL.h
- cocos/renderer/backend/metal/RenderPipelineMTL.mm
- cocos/renderer/backend/metal/ShaderModuleMTL.h
- cocos/renderer/backend/metal/ShaderModuleMTL.mm
- cocos/renderer/backend/metal/TextureMTL.h
- cocos/renderer/backend/metal/TextureMTL.mm
- cocos/renderer/backend/metal/Utils.h
- cocos/renderer/backend/metal/Utils.mm
- cocos/renderer/backend/opengl/CommandBufferGL.cpp
- cocos/renderer/backend/opengl/CommandBufferGL.h
- cocos/renderer/backend/opengl/DepthStencilStateGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.cpp
- cocos/renderer/backend/opengl/ProgramGL.h
- cocos/renderer/backend/opengl/TextureGL.cpp
- cocos/renderer/backend/opengl/TextureGL.h
- cocos/renderer/shaders/lineColor.vert
- cocos/renderer/shaders/ui_Gray.frag
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.cpp
- tests/cpp-tests/Classes/NewRendererTest/NewRendererTest.h
- tests/cpp-tests/Classes/NodeTest/NodeTest.cpp
- tests/cpp-tests/Classes/NodeTest/NodeTest.h
- tests/cpp-tests/Classes/SceneTest/SceneTest.cpp
- tests/cpp-tests/Classes/SceneTest/SceneTest.h

</details>



The 2D Graphics system in Cocos2d-x provides a comprehensive framework for rendering sprites, particles, and other 2D elements in games. This document explains the architecture, core components, and rendering pipeline of Cocos2d-x's 2D graphics system.

For information about 3D graphics capabilities, see [3D Graphics](#3.2). For text rendering specifically, see [Text Rendering](#3.3).

## Core Components

The 2D graphics system in Cocos2d-x is built around several key components that work together to provide efficient rendering:

### Node Architecture

At the heart of Cocos2d-x's 2D graphics system is the `Node` class, which serves as the foundation for all visible elements in a scene.

```mermaid
classDiagram
    class Node {
        +_position: Vec2
        +_scale: float
        +_rotation: float
        +_contentSize: Size
        +_anchorPoint: Vec2
        +visit(Renderer*)
        +draw(Renderer*)
        +setPosition(Vec2)
        +setScale(float)
        +setRotation(float)
    }
    
    class Sprite {
        +_texture: Texture2D*
        +_renderMode: RenderMode
        +setTexture(Texture2D*)
        +setTextureRect(Rect)
        +setDisplayFrame(SpriteFrame*)
    }
    
    class Layer {
        +_touchEnabled: bool
        +_keyboardEnabled: bool
        +init()
    }
    
    class Scene {
        +_defaultCamera: Camera*
        +render(Renderer*)
    }
    
    Node <|-- Sprite
    Node <|-- Layer
    Node <|-- Scene
```

The `Node` class provides the following key functionalities:

- Hierarchical scene graph management with parent-child relationships
- Transformation capabilities (position, scale, rotation, skew)
- Coordinate system conversion utilities
- Visibility control
- Event handling infrastructure

Sources: [cocos/2d/CCNode.h:84-110](), [cocos/2d/CCNode.cpp:63-134]()

### Sprites

Sprites are the primary visual elements in 2D games, representing textured rectangles that can be transformed.

```mermaid
classDiagram
    class Sprite {
        +RenderMode: enum
        +_texture: Texture2D*
        +_quad: V3F_C4B_T2F_Quad
        +_renderMode: RenderMode
        +createWithTexture(Texture2D*)
        +createWithSpriteFrame(SpriteFrame*)
        +createWithFile(string)
        +setTexture(Texture2D*)
        +setTextureRect(Rect)
        +setCenterRect(Rect)
        +draw(Renderer*)
    }
    
    class SpriteFrame {
        +_texture: Texture2D*
        +_rect: Rect
        +_rotated: bool
        +getTexture()
        +getRect()
    }
    
    class SpriteBatchNode {
        +_textureAtlas: TextureAtlas*
        +addChild(Sprite*)
        +draw(Renderer*)
    }
    
    Sprite --> SpriteFrame: uses
    SpriteBatchNode o-- Sprite: contains
```

Sprites in Cocos2d-x have four rendering modes:

| Rendering Mode | Description | Use Case |
|----------------|-------------|----------|
| QUAD | Renders using 2 triangles (1 rectangle) | Standard sprites with rectangular shapes |
| POLYGON | Renders using multiple triangles | Irregular shapes, more efficient for non-rectangular sprites |
| SLICE9 | Renders using 18 triangles (9 rectangles) | UI elements that need scaling without distortion |
| QUAD_BATCHNODE | Renders using 2 triangles with batch rendering | High-performance rendering of multiple sprites |

Sources: [cocos/2d/CCSprite.h:97-102](), [cocos/2d/CCSprite.cpp:253-294]()

## Rendering Pipeline

Cocos2d-x employs a sophisticated rendering pipeline that efficiently processes and renders 2D elements.

### Rendering Flow

```mermaid
flowchart TD
    subgraph "Game Loop"
        A["Director::drawScene()"]
    end
    
    subgraph "Scene Traversal"
        B["Scene::render()"]
        C["Node::visit()"]
        D["Node::draw()"]
    end
    
    subgraph "Command Generation"
        E["Sprite::draw()"]
        F["Custom::draw()"]
    end
    
    subgraph "Rendering"
        G["Renderer::render()"]
        H["Renderer::processRenderCommand()"]
        I["Renderer::drawBatchedTriangles()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
```

The rendering process follows these steps:

1. **Director**: Initiates the rendering process through `drawScene()`
2. **Scene**: Manages cameras and rendering contexts
3. **Nodes**: Each node in the scene graph is visited in order
4. **Draw Commands**: Nodes generate render commands based on their visual properties
5. **Renderer**: Sorts and processes commands, batching where possible
6. **Backend Rendering**: Actual GPU commands are generated and executed

Sources: [cocos/base/CCDirector.cpp:248-334](), [cocos/renderer/CCRenderer.cpp:359-375]()

### Command Queuing

The Renderer organizes render commands into queues based on their global Z order:

```mermaid
flowchart LR
    subgraph "Renderer"
        A["addCommand()"]
        B["render()"]
        
        subgraph "RenderQueue"
            C["GLOBALZ_NEG"]
            D["OPAQUE_3D"]
            E["TRANSPARENT_3D"]
            F["GLOBALZ_ZERO"]
            G["GLOBALZ_POS"]
        end
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    C --> B
    D --> B
    E --> B
    F --> B
    G --> B
```

Commands are sorted within their queues:
- Global Z < 0: Sorted by Z value
- Global Z = 0: Drawn in order of addition
- Global Z > 0: Sorted by Z value
- 3D objects: Sorted by depth

Sources: [cocos/renderer/CCRenderer.h:74-86](), [cocos/renderer/CCRenderer.cpp:110-116]()

## Coordinate Systems and Transformations

### Coordinate System

Cocos2d-x uses a right-handed coordinate system with the origin at the bottom-left corner of the screen by default.

```mermaid
graph LR
    subgraph "Screen Coordinate System"
        O["(0,0)"] --- X["X+"]
        O --- Y["Y+"]
    end
    
    style O fill:#f9f,stroke:#333,stroke-width:1px
    style X fill:#fff,stroke:#333,stroke-width:1px
    style Y fill:#fff,stroke:#333,stroke-width:1px
```

### Node Transformation Hierarchy

Transformations in Cocos2d-x follow the scene graph hierarchy:

```mermaid
flowchart TD
    subgraph "World Space"
        A["Scene (Root)"]
    end
    
    subgraph "Local Space"
        B["Parent Node"]
        C["Child Node"]
        D["Grandchild Node"]
    end
    
    A --> B
    B --> C
    C --> D
    
    E["Local Transform Attributes<br>- position<br>- rotation<br>- scale<br>- skew<br>- anchor point"]
    
    C --- E
```

Each node maintains several transformation-related properties:

| Property | Description | Default Value |
|----------|-------------|---------------|
| position | Position relative to parent | (0, 0) |
| scale | Scale factor (x, y) | (1, 1) |
| rotation | Rotation angle in degrees | 0 |
| skew | Horizontal and vertical skew angles | (0, 0) |
| anchorPoint | Point around which transformations occur | (0.5, 0.5) |

The transformation matrix hierarchy is managed by the Node's `transform()` method, which combines its local transform with its parent's world transform.

Sources: [cocos/2d/CCNode.cpp:1264-1267](), [cocos/2d/CCNode.h:99-104]()

## Sprites and Textures

### Sprite Creation

Cocos2d-x offers several ways to create sprites:

```mermaid
flowchart TD
    A["Sprite Creation"]
    B["From File<br>Sprite::create(filename)"]
    C["From Texture<br>Sprite::createWithTexture(texture)"]
    D["From SpriteFrame<br>Sprite::createWithSpriteFrame(frame)"]
    E["From SpriteFrameName<br>Sprite::createWithSpriteFrameName(name)"]
    F["From Polygon<br>Sprite::create(polygonInfo)"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
```

Example of sprite creation and manipulation:

```cpp
// Create from file
auto sprite = Sprite::create("sprites/player.png");

// Set position and add to scene
sprite->setPosition(Vec2(100, 100));
scene->addChild(sprite);

// Rotate the sprite
sprite->setRotation(45.0f);

// Scale the sprite
sprite->setScale(2.0f);
```

Sources: [cocos/2d/CCSprite.cpp:74-145]()

### Texture Management

Textures in Cocos2d-x are managed by the `TextureCache` class, which provides efficient texture loading and caching:

```mermaid
flowchart LR
    A["Director"] --> B["TextureCache"]
    B --> C["addImage(filename)"]
    B --> D["addImageAsync(filename, callback)"]
    B --> E["removeUnusedTextures()"]
    C --> F["Texture2D"]
    D --> F
```

Sources: [cocos/base/CCDirector.cpp:405-413]()

## Optimizations

### Sprite Batching

For improved performance, Cocos2d-x offers sprite batching through `SpriteBatchNode`:

```mermaid
flowchart TD
    A["SpriteBatchNode"]
    B["TextureAtlas"]
    C["Sprite 1"]
    D["Sprite 2"]
    E["Sprite 3"]
    F["Single Draw Call"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    B --> F
    C --> F
    D --> F
    E --> F
```

SpriteBatchNode combines multiple sprites using the same texture into a single draw call, reducing CPU overhead.

Sources: [cocos/2d/CCSpriteBatchNode.cpp:149-214]()

### Rendering Modes

Selecting the appropriate rendering mode can significantly impact performance:

| Mode | Memory Usage | Rendering Speed | Use Case |
|------|--------------|----------------|----------|
| QUAD | Low | Medium | Regular rectangular sprites |
| POLYGON | High | High | Irregular shapes with transparency |
| SLICE9 | Medium | Medium | UI elements with varying sizes |
| QUAD_BATCHNODE | Low | Very High | Many sprites with the same texture |

Sources: [cocos/2d/CCSprite.h:65-92]()

## Physics Integration

The 2D graphics system integrates with the physics system, allowing sprites to have physical properties:

```mermaid
flowchart LR
    A["Sprite"] --> B["Node"]
    C["PhysicsBody"] --> B
    D["PhysicsShape"] --> C
    E["PhysicsWorld"] --> C
    
    F["Scene"] --> E
    F --> B
```

A sprite can be associated with a physics body for collision detection and physics simulation.

Sources: [cocos/physics/CCPhysicsBody.cpp:178-265](), [cocos/physics/CCPhysicsWorld.cpp:267-298]()

## Conclusion

The 2D graphics system in Cocos2d-x provides a powerful and flexible framework for rendering 2D game elements. By leveraging the scene graph architecture, efficient batching, and various optimization techniques, developers can create visually rich games with good performance.

Key takeaways:
- The `Node` class is the foundation of all visual elements
- `Sprite` provides flexible 2D image rendering
- The rendering pipeline efficiently processes render commands
- Multiple optimization techniques are available for different scenarios
- Integration with other systems like physics is seamless

---

# Page: 3D Graphics

# 3D Graphics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/3d/CCAnimate3D.cpp
- cocos/3d/CCAnimate3D.h
- cocos/3d/CCAnimation3D.cpp
- cocos/3d/CCAnimation3D.h
- cocos/3d/CCAnimationCurve.h
- cocos/3d/CCAnimationCurve.inl
- cocos/3d/CCBundle3D.cpp
- cocos/3d/CCBundle3D.h
- cocos/3d/CCBundle3DData.h
- cocos/3d/CCBundleReader.cpp
- cocos/3d/CCBundleReader.h
- cocos/3d/CCMesh.cpp
- cocos/3d/CCMesh.h
- cocos/3d/CCMeshSkin.cpp
- cocos/3d/CCMeshSkin.h
- cocos/3d/CCObjLoader.h
- cocos/3d/CCSkeleton3D.cpp
- cocos/3d/CCSkeleton3D.h
- cocos/3d/CCSprite3D.cpp
- cocos/3d/CCSprite3D.h
- cocos/3d/CCSprite3DMaterial.cpp
- cocos/3d/CCSprite3DMaterial.h
- cocos/renderer/CCMaterial.cpp
- cocos/renderer/CCMaterial.h
- cocos/renderer/CCMeshCommand.cpp
- cocos/renderer/CCMeshCommand.h
- cocos/renderer/CCPass.cpp
- cocos/renderer/CCPass.h
- cocos/renderer/CCRenderState.cpp
- cocos/renderer/CCRenderState.h
- cocos/renderer/CCTechnique.cpp
- cocos/renderer/CCTechnique.h
- cocos/renderer/shaders/3D_positionNormalTexture.vert
- tests/cpp-tests/Classes/MaterialSystemTest/MaterialSystemTest.cpp
- tests/cpp-tests/Classes/MaterialSystemTest/MaterialSystemTest.h
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.h
- tests/cpp-tests/Resources/Materials/3d_effects.material
- tests/cpp-tests/Resources/Materials/auto_binding_test.material
- tests/cpp-tests/Resources/Shaders3D/3d_color_normal_tex.frag
- tests/cpp-tests/Resources/Shaders3D/3d_color_tex.frag

</details>



This page documents the 3D graphics capabilities of Cocos2d-x, including 3D models, meshes, materials, animations, and skinning. For information on basic 2D graphics, see [2D Graphics](#3.1), or for text rendering, see [Text Rendering](#3.3).

## Overview of 3D Graphics System

Cocos2d-x provides a robust 3D graphics system that enables developers to create and display 3D models, apply materials and textures, implement animations, and integrate 3D objects within 2D scenes. The 3D system is built on top of the existing 2D system, allowing for seamless integration between 2D and 3D elements.

### 3D Graphics Architecture

```mermaid
graph TD
    subgraph "Core Rendering"
        Renderer["Renderer"]
        MeshCommand["MeshCommand"]
        Material["Material"]
        ProgramState["ProgramState"]
    end
    
    subgraph "3D Object System"
        Sprite3D["Sprite3D"]
        Mesh["Mesh"]
        MeshSkin["MeshSkin"]
        Skeleton3D["Skeleton3D"]
        Bone3D["Bone3D"]
    end
    
    subgraph "Animation System"
        Animation3D["Animation3D"]
        Animate3D["Animate3D"]
    end
    
    subgraph "Asset Loading"
        Bundle3D["Bundle3D"]
        MeshData["MeshData"]
        MaterialData["MaterialData"]
        NodeData["NodeData"]
    end
    
    Sprite3D -->|"contains"| Mesh
    Sprite3D -->|"uses"| Material
    Sprite3D -->|"may have"| Skeleton3D
    Mesh -->|"deformed by"| MeshSkin
    MeshSkin -->|"references"| Skeleton3D
    Skeleton3D -->|"contains"| Bone3D
    
    Animate3D -->|"animates"| Sprite3D
    Animate3D -->|"uses"| Animation3D
    
    Bundle3D -->|"loads"| MeshData
    Bundle3D -->|"loads"| MaterialData
    Bundle3D -->|"loads"| NodeData
    
    MeshData -->|"creates"| Mesh
    MaterialData -->|"creates"| Material
    NodeData -->|"creates"| Sprite3D
    
    Sprite3D -->|"creates"| MeshCommand
    MeshCommand -->|"submitted to"| Renderer
    Material -->|"sets"| ProgramState
```

Sources:
- cocos/3d/CCSprite3D.h:53-277
- cocos/3d/CCMesh.h:62-203
- cocos/3d/CCAnimate3D.h:58-183
- cocos/3d/CCBundle3D.h:51-196

## Sprite3D

`Sprite3D` is the main class for displaying 3D models, similar to how `Sprite` is used for 2D images. It manages meshes, materials, textures, and animations for 3D objects.

### Creating Sprite3D Objects

```cpp
// Create an empty Sprite3D
auto sprite = Sprite3D::create();

// Create from model file
auto sprite = Sprite3D::create("path/to/model.c3b");

// Create with model and texture
auto sprite = Sprite3D::create("path/to/model.c3b", "path/to/texture.png");

// Asynchronous loading (useful for large models)
Sprite3D::createAsync("path/to/model.c3b", CC_CALLBACK_2(MyClass::onModelLoaded, this), userData);
```

Sources:
- cocos/3d/CCSprite3D.cpp:53-119
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:157-216

### 3D Model File Formats

Cocos2d-x supports multiple 3D model file formats:

1. **C3B** (.c3b): Binary format specific to Cocos2d-x, optimized for performance and loading speed
2. **C3T** (.c3t): Text-based JSON format for Cocos2d-x models
3. **OBJ** (.obj): Standard 3D model format with MTL material support

```mermaid
flowchart LR
    subgraph "3D Model Formats"
        OBJ["OBJ Format (.obj)"]
        C3B["C3B Format (.c3b)"]
        C3T["C3T Format (.c3t)"]
    end
    
    subgraph "Loading Process"
        Bundle3D["Bundle3D"]
        
        subgraph "Loading Result"
            MeshDatas["MeshDatas"]
            MaterialDatas["MaterialDatas"]
            NodeDatas["NodeDatas"]
            AnimationData["AnimationData"]
        end
        
        subgraph "Sprite3D Components"
            Meshes["Meshes"]
            Materials["Materials"]
            Skeleton["Skeleton"]
            Animation["Animation"]
        end
    end
    
    OBJ -->|"loadObj()"| Bundle3D
    C3B -->|"load()"| Bundle3D
    C3T -->|"load()"| Bundle3D
    
    Bundle3D -->|"loadMeshDatas()"| MeshDatas
    Bundle3D -->|"loadMaterials()"| MaterialDatas
    Bundle3D -->|"loadNodes()"| NodeDatas
    Bundle3D -->|"loadAnimationData()"| AnimationData
    
    MeshDatas -->|"createFrom()"| Meshes
    MaterialDatas -->|"createFrom()"| Materials
    NodeDatas -->|"createFrom()"| Skeleton
    AnimationData -->|"createFrom()"| Animation
```

Sources:
- cocos/3d/CCBundle3D.cpp:232-256
- cocos/3d/CCBundle3D.cpp:205-326

## Mesh System

A mesh represents the geometry of a 3D model, including vertices, normals, texture coordinates, and indices. The mesh system in Cocos2d-x handles the storage and rendering of this geometry.

### Mesh Structure and Components

```mermaid
graph TD
    subgraph "Mesh System"
        Mesh["Mesh"]
        MeshIndexData["MeshIndexData"]
        MeshVertexData["MeshVertexData"]
        
        MeshVertexAttrib["MeshVertexAttrib<br>Position<br>Normal<br>TexCoord<br>etc."]
        VertexBuffer["Vertex Buffer"]
        IndexBuffer["Index Buffer"]
    end
    
    Mesh -->|"references"| MeshIndexData
    MeshIndexData -->|"references"| MeshVertexData
    MeshVertexData -->|"contains"| MeshVertexAttrib
    MeshVertexData -->|"manages"| VertexBuffer
    MeshIndexData -->|"manages"| IndexBuffer
    
    Mesh -->|"uses"| Material
    Mesh -->|"may have"| MeshSkin
    
    Material -->|"defines appearance"| Mesh
    MeshSkin -->|"deforms"| Mesh
```

Sources:
- cocos/3d/CCMesh.h:62-266
- cocos/3d/CCMesh.cpp:112-190
- cocos/3d/CCBundle3DData.h:48-189

### Vertex Attributes

Vertex data in Cocos2d-x 3D meshes can include various attributes:

| Attribute Type | Description | Usage |
|----------------|-------------|-------|
| VERTEX_ATTRIB_POSITION | 3D position (x, y, z) | Defines vertex positions in 3D space |
| VERTEX_ATTRIB_NORMAL | Normal vector | For lighting calculations |
| VERTEX_ATTRIB_TEX_COORD | Texture coordinates | For mapping textures to the mesh |
| VERTEX_ATTRIB_COLOR | Vertex color | For per-vertex coloring |
| VERTEX_ATTRIB_BLEND_WEIGHT | Skinning weights | For skeletal animation weight |
| VERTEX_ATTRIB_BLEND_INDEX | Skinning indices | For skeletal animation bone indices |

Sources:
- cocos/3d/CCBundle3DData.h:48-53
- cocos/3d/CCBundle3D.cpp:500-558

## Materials and Textures

Materials define the visual appearance of 3D models, including textures, shaders, lighting properties, and rendering states.

### Material System Structure

```mermaid
graph TD
    subgraph "Material System"
        Material["Material"]
        Technique["Technique"]
        Pass["Pass"]
        RenderState["RenderState"]
        ProgramState["ProgramState"]
        Texture["Texture2D"]
    end
    
    Material -->|"has one or more"| Technique
    Technique -->|"has one or more"| Pass
    Pass -->|"has"| RenderState
    Pass -->|"has"| ProgramState
    Pass -->|"uses"| Texture
    
    Sprite3D -->|"applies"| Material
    Mesh -->|"renders with"| Material
```

Sources:
- cocos/renderer/CCMaterial.h
- cocos/renderer/CCMaterial.cpp:74-112
- cocos/3d/CCSprite3DMaterial.cpp

### Setting Textures

```cpp
// Set diffuse texture by path
sprite3d->setTexture("path/to/texture.png");

// Set diffuse texture by Texture2D object
Texture2D* texture = Director::getInstance()->getTextureCache()->addImage("path/to/texture.png");
sprite3d->setTexture(texture);

// Set specific texture for a usage type (e.g., normal map)
sprite3d->getMesh()->setTexture("path/to/normal_map.png", NTextureData::Usage::Normal);
```

Sources:
- cocos/3d/CCSprite3D.cpp:660-671
- cocos/3d/CCMesh.cpp:256-309

### Custom Materials

You can create custom materials for special effects:

```cpp
// Create a material from a .material file
auto material = Material::createWithFilename("Materials/custom_effect.material");
sprite3d->setMaterial(material);

// Or create a material programmatically with a ProgramState
auto programState = new backend::ProgramState(program);
auto material = Material::createWithProgramState(programState);
sprite3d->setMaterial(material);
```

Sources:
- cocos/3d/CCSprite3D.cpp:455-480
- tests/cpp-tests/Classes/MaterialSystemTest/MaterialSystemTest.cpp:61-75

## Animation System

The 3D animation system allows for animating models using keyframe animations and skeletal animations.

### Animation Components

```mermaid
graph TD
    subgraph "3D Animation System"
        Animation3D["Animation3D"]
        Animate3D["Animate3D"]
        
        subgraph "Animation Data"
            Curve["Animation Curve"]
            Keyframe["Keyframe"]
            TranslationKeys["Translation Keys"]
            RotationKeys["Rotation Keys"]
            ScaleKeys["Scale Keys"]
        end
    end
    
    Animation3D -->|"contains"| Curve
    Curve -->|"contains"| Keyframe
    Keyframe -->|"stores"| TranslationKeys
    Keyframe -->|"stores"| RotationKeys
    Keyframe -->|"stores"| ScaleKeys
    
    Animate3D -->|"uses"| Animation3D
    Sprite3D -->|"animated by"| Animate3D
```

Sources:
- cocos/3d/CCAnimate3D.h:58-183
- cocos/3d/CCAnimation3D.h
- cocos/3d/CCAnimationCurve.h

### Using Animations

```cpp
// Load animation with model
auto sprite = Sprite3D::create("character.c3b");
auto animation = Animation3D::create("character.c3b");

// Create animation action
auto animate = Animate3D::create(animation);
sprite->runAction(RepeatForever::create(animate));

// Animation with custom range
auto partialAnimate = Animate3D::create(animation, 1.0f, 2.0f); // From 1s to 2s
sprite->runAction(partialAnimate);

// Animation by frames
auto frameAnimate = Animate3D::createWithFrames(animation, 10, 20, 30.0f); // Frames 10-20 at 30 FPS
sprite->runAction(frameAnimate);
```

Sources:
- cocos/3d/CCAnimate3D.cpp:42-104
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:1097-1146

### Animation Quality Control

The animation system provides quality settings to balance performance and visual quality:

| Quality Level | Description | Use Case |
|---------------|-------------|----------|
| QUALITY_NONE | Skips animation curve evaluation | For off-screen animations or very distant objects |
| QUALITY_LOW | Less precise evaluation, more efficient | For numerous animated objects or mobile devices |
| QUALITY_HIGH | Precise animation curve evaluation | For hero characters or close-up animations |

Sources:
- cocos/3d/CCAnimate3D.h:44-48
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:915-982

## Skeletal Animation and Skinning

Skeletal animation uses a hierarchical bone system to deform a mesh, creating realistic character animations.

### Skeletal System Structure

```mermaid
graph TD
    subgraph "Skeletal Animation System"
        Skeleton3D["Skeleton3D"]
        Bone3D["Bone3D"]
        MeshSkin["MeshSkin"]
        
        Matrix["Matrix Palette"]
        InvBindPose["Inverse Bind Pose"]
    end
    
    Skeleton3D -->|"contains"| Bone3D
    Bone3D -->|"can have"| Bone3D
    
    MeshSkin -->|"references"| Skeleton3D
    MeshSkin -->|"stores"| InvBindPose
    MeshSkin -->|"computes"| Matrix
    
    Sprite3D -->|"has"| Skeleton3D
    Mesh -->|"deformed by"| MeshSkin
    
    Animation3D -->|"animates"| Bone3D
```

Sources:
- cocos/3d/CCSkeleton3D.h
- cocos/3d/CCMeshSkin.h:51-114
- cocos/3d/CCMeshSkin.cpp:47-161

### AttachNode System

The AttachNode system allows attaching objects (like weapons, accessories) to specific bones of a character:

```cpp
// Get an attachment node for a specific bone
auto attachNode = sprite->getAttachNode("hand_right_joint");

// Attach a weapon to the hand
auto weapon = Sprite3D::create("weapon.c3b");
attachNode->addChild(weapon);
```

Sources:
- cocos/3d/CCSprite3D.cpp:672-709
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:298-313

## Advanced Features

### Lighting

Sprite3D objects can interact with lights in a scene:

```cpp
// Add a directional light
auto light = DirectionLight::create(Vec3(-1.0f, -1.0f, 0.0f), Color3B(255, 255, 255));
this->addChild(light);

// Add a point light
auto pointLight = PointLight::create(Vec3(0, 0, 0), Color3B(255, 255, 0), 100);
this->addChild(pointLight);

// Set light mask for selective lighting
sprite->setLightMask(1);
light->setLightFlag(1);
```

Sources:
- cocos/3d/CCSprite3D.cpp:776-790
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:631-635

### Normal Mapping

Normal mapping enhances visual detail without adding more geometry:

```cpp
// Set normal map texture
auto normalMapTex = Director::getInstance()->getTextureCache()->addImage("normal_map.png");
sprite->getMesh()->setTexture(normalMapTex, NTextureData::Usage::Normal);
```

Sources:
- cocos/3d/CCMesh.cpp:267-269
- cocos/3d/CCSprite3D.cpp:548-580

### Custom Effects

Custom shader effects can be applied through materials:

```cpp
// Load a material with custom effects
auto material = Sprite3DMaterial::createWithFilename("Materials/outline.material");
material->setTechnique("outline_skinned");
sprite->setMaterial(material);
```

Sources:
- cocos/3d/CCSprite3DMaterial.cpp
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:1050-1057

### Blending and Transparency

Control blend modes for translucent effects:

```cpp
// Set custom blend function
BlendFunc blend;
blend.src = backend::BlendFactor::SRC_ALPHA;
blend.dst = backend::BlendFactor::ONE_MINUS_SRC_ALPHA;
sprite->setBlendFunc(blend);
```

Sources:
- cocos/3d/CCSprite3D.cpp:813-828
- cocos/3d/CCMesh.cpp:397-404

## Performance Considerations

### Optimization Techniques

1. **LOD (Level of Detail)**: Use simpler models for distant objects
2. **Animation Quality**: Adjust animation quality based on importance and distance
3. **Async Loading**: Load large models asynchronously to avoid frame drops
4. **Sprite3D Caching**: Reuse models with `Sprite3DCache`
5. **Batching**: Combine similar meshes when possible

Sources:
- cocos/3d/CCSprite3D.cpp:90-175
- cocos/3d/CCAnimate3D.h:44-48

### Memory Management

```cpp
// Force cleanup cached models
Sprite3DMaterial::releaseCachedMaterial();
Sprite3DCache::getInstance()->removeAllSprite3DData();

// Unload textures
Director::getInstance()->getTextureCache()->removeUnusedTextures();
```

Sources:
- cocos/3d/CCSprite3D.cpp:282-293
- cocos/3d/CCSprite3D.h:283-336

## Integration with 2D

Cocos2d-x allows seamless integration between 2D and 3D elements:

```cpp
// Add 3D model to 2D scene
auto scene = Scene::create();  // 2D scene
auto sprite3d = Sprite3D::create("model.c3b");
scene->addChild(sprite3d);

// Add 2D sprite as child of 3D node
auto sprite2d = Sprite::create("sprite.png");
sprite3d->addChild(sprite2d);

// Use 3D model as container for 2D children
auto container = Sprite3D::create();  // Empty 3D sprite
auto label = Label::create();
label->setString("Text on 3D");
container->addChild(label);
```

Sources:
- tests/cpp-tests/Classes/Sprite3DTest/Sprite3DTest.cpp:132-150

## Debugging Tools

### AABB Visualization

```cpp
// Get the bounding box (AABB) of a 3D model
const AABB& aabb = sprite3d->getAABB();

// Debug drawing of AABB
DrawNode3D* drawNode = DrawNode3D::create();
drawNode->drawAABB(aabb, Color4F(1,0,0,1));
this->addChild(drawNode);
```

Sources:
- cocos/3d/CCSprite3D.cpp:830-862
- cocos/3d/CCSprite3D.h:130-139

The 3D graphics system in Cocos2d-x provides a comprehensive set of tools for creating 3D games and applications, with support for various model formats, materials, animations, and advanced rendering techniques. By integrating 3D elements with the existing 2D system, developers can create rich, visually appealing games that combine the best of both worlds.

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCFont.cpp
- cocos/2d/CCFont.h
- cocos/2d/CCFontAtlas.cpp
- cocos/2d/CCFontAtlas.h
- cocos/2d/CCFontAtlasCache.cpp
- cocos/2d/CCFontAtlasCache.h
- cocos/2d/CCFontCharMap.cpp
- cocos/2d/CCFontCharMap.h
- cocos/2d/CCFontFNT.cpp
- cocos/2d/CCFontFNT.h
- cocos/2d/CCFontFreeType.cpp
- cocos/2d/CCFontFreeType.h
- cocos/2d/CCLabel.cpp
- cocos/2d/CCLabel.h
- cocos/2d/CCLabelTextFormatter.cpp
- tests/cpp-tests/Classes/LabelTest/LabelTestNew.cpp
- tests/cpp-tests/Classes/LabelTest/LabelTestNew.h

</details>



This document provides an overview of the text rendering system in Cocos2d-x, detailing the architecture, components, and usage patterns for displaying text in your game. The text rendering system supports various font types including TrueType (TTF), Bitmap Fonts (FNT), Character Maps, and System Fonts, as well as text styling and layout features.

## Architecture Overview

The text rendering system in Cocos2d-x consists of several core components that work together to efficiently display text with various styles and layouts.

```mermaid
classDiagram
    class Label{
        -Font* _font
        -FontAtlas* _fontAtlas
        -LabelType _currentLabelType
        -createWithTTF()
        -createWithBMFont()
        -createWithCharMap()
        -createWithSystemFont()
        -setString()
        -enableEffects()
        -alignText()
    }
    
    class Font{
        <<abstract>>
        +createFontAtlas()
        +getHorizontalKerningForTextUTF32()
        +getFontMaxHeight()
    }
    
    class FontAtlas{
        -Font* _font
        -std::unordered_map _letterDefinitions
        -std::unordered_map _atlasTextures
        +getLetterDefinitionForChar()
        +prepareLetterDefinitions()
    }
    
    class FontAtlasCache{
        +getFontAtlasTTF()
        +getFontAtlasFNT()
        +getFontAtlasCharMap()
        +releaseFontAtlas()
    }
    
    class FontFreeType{
        -FT_Face _fontRef
        -distanceFieldEnabled
        +getGlyphBitmap()
        +renderCharAt()
    }
    
    class FontFNT{
        -BMFontConfiguration* _configuration
        +getOriginalFontSize()
    }
    
    class FontCharMap{
        -Texture2D* _texture
        -int _itemWidth
        -int _itemHeight
    }
    
    Label --> Font : uses
    Label --> FontAtlas : contains
    Font <|-- FontFreeType : implements
    Font <|-- FontFNT : implements
    Font <|-- FontCharMap : implements
    FontAtlasCache --> FontAtlas : manages
    Font --> FontAtlas : creates
    FontAtlas --> Texture2D : uses
```

Sources:
- cocos/2d/CCLabel.h:108-109
- cocos/2d/CCFont.h:40-46
- cocos/2d/CCFontAtlas.h:61-161
- cocos/2d/CCFontAtlasCache.h:41-77
- cocos/2d/CCFontFreeType.h:42-105
- cocos/2d/CCFontFNT.h:138-183
- cocos/2d/CCFontCharMap.h:37-66

## Label API

The `Label` class is the primary interface for creating and displaying text in Cocos2d-x. It provides several factory methods to create labels with different font types:

```mermaid
flowchart TB
    subgraph "Label Creation Methods"
        A["Label::create()"]
        B["Label::createWithSystemFont()"]
        C["Label::createWithTTF()"]
        D["Label::createWithBMFont()"]
        E["Label::createWithCharMap()"]
    end
    
    subgraph "Font Types"
        F["TrueType Fonts (.ttf)"]
        G["Bitmap Fonts (.fnt)"]
        H["Character Maps"]
        I["System Fonts"]
    end
    
    A --> I
    B --> I
    C --> F
    D --> G
    E --> H
```

Sources:
- cocos/2d/CCLabel.h:137-285
- cocos/2d/CCLabel.cpp:223-378

## Font Types

Cocos2d-x supports four main font types, each with its own characteristics, advantages, and use cases:

| Font Type | Class | Description | Best For | Creation Method |
|-----------|-------|-------------|----------|-----------------|
| TrueType (TTF) | `FontFreeType` | Vector-based fonts that can be scaled to any size | High-quality text that requires scaling or dynamic changes | `Label::createWithTTF()` |
| Bitmap Font (FNT) | `FontFNT` | Pre-rendered textures of characters | Fixed-size text with consistent appearance, better performance | `Label::createWithBMFont()` |
| Character Map | `FontCharMap` | Sprite sheet containing characters | Simple text with custom visual style | `Label::createWithCharMap()` |
| System Font | N/A (platform-specific) | Native fonts provided by the operating system | Simple text that should match system appearance | `Label::createWithSystemFont()` |

Sources:
- cocos/2d/CCLabel.h:139-265
- cocos/2d/CCFontFreeType.cpp:53-69
- cocos/2d/CCFontFNT.cpp:85-95
- cocos/2d/CCFontCharMap.cpp:35-64

### TrueType Fonts (TTF)

TrueType fonts use FreeType library for rendering. They provide high-quality text that can be scaled to any size while maintaining sharp edges.

```mermaid
flowchart LR
    subgraph "TTF Label Creation"
        A["Label::createWithTTF()"] --> B["FontFreeType::create()"]
        B --> C["FT_New_Memory_Face()"]
        C --> D["FontFreeType::createFontAtlas()"]
        D --> E["prepareLetterDefinitions()"]
    end
```

Sources:
- cocos/2d/CCLabel.cpp:254-280
- cocos/2d/CCFontFreeType.cpp:53-69

### Bitmap Fonts (FNT)

Bitmap fonts use pre-rendered textures for characters. They provide consistent appearance and better performance for fixed-size text.

```mermaid
flowchart TD
    subgraph "Bitmap Font Creation"
        A["Label::createWithBMFont()"] --> B["FontFNT::create()"]
        B --> C["BMFontConfiguration::create()"]
        C --> D["parse .fnt file"]
        D --> E["FontAtlas creation"]
    end
```

Sources:
- cocos/2d/CCLabel.cpp:282-336
- cocos/2d/CCFontFNT.cpp:85-95
- cocos/2d/CCFontFNT.cpp:152-230

## Text Rendering Pipeline

The following diagram illustrates how text gets rendered from initialization to display on screen:

```mermaid
flowchart TB
    A["Label::setString()"] --> B["Label::updateContent()"]
    B --> C["FontAtlas::prepareLetterDefinitions()"]
    C --> D["FreeType processing or bitmap loading"]
    D --> E["Generate texture atlas"]
    E --> F["Label::alignText()"]
    F --> G["Label::updateLabelLetters()"]
    G --> H["Create/update letter sprites"]
    H --> I["Label::draw()"]
    I --> J["Render to screen"]
    
    subgraph "Text Preparation"
        A
        B
        C
        D
        E
    end
    
    subgraph "Text Layout"
        F
        G
        H
    end
    
    subgraph "Rendering"
        I
        J
    end
```

Sources:
- cocos/2d/CCLabel.cpp:928-941
- cocos/2d/CCLabel.cpp:1066-1141
- cocos/2d/CCFontAtlas.cpp:360-473
- cocos/2d/CCLabelTextFormatter.cpp:150-313

## Label Configuration

### Font Configuration

For TrueType fonts, you can configure additional properties using the `TTFConfig` structure:

```cpp
TTFConfig config;
config.fontFilePath = "fonts/arial.ttf";
config.fontSize = 24;
config.glyphs = GlyphCollection::DYNAMIC;
config.outlineSize = 2;
config.italics = false;
config.bold = true;
config.underline = false;
config.distanceFieldEnabled = false;

auto label = Label::createWithTTF(config, "Hello World");
```

Sources:
- cocos/2d/CCLabel.h:49-84
- cocos/2d/CCLabel.cpp:268-280

### Text Alignment

The `Label` class provides methods to align text horizontally and vertically:

```cpp
// Horizontal alignment
label->setAlignment(TextHAlignment::LEFT);
label->setAlignment(TextHAlignment::CENTER);
label->setAlignment(TextHAlignment::RIGHT);

// Vertical alignment
label->setVerticalAlignment(TextVAlignment::TOP);
label->setVerticalAlignment(TextVAlignment::CENTER);
label->setVerticalAlignment(TextVAlignment::BOTTOM);

// Set both at once
label->setAlignment(TextHAlignment::CENTER, TextVAlignment::CENTER);
```

Sources:
- cocos/2d/CCLabel.h:482-501
- cocos/2d/CCLabel.cpp:943-952
- cocos/2d/CCLabelTextFormatter.cpp:36-74

### Text Effects

The `Label` class supports several text effects:

```cpp
// Shadow
label->enableShadow(Color4B::BLACK, Size(2, -2), 0);

// Outline
label->enableOutline(Color4B::RED, 2);

// Glow
label->enableGlow(Color4B(255, 255, 0, 255));

// Text style
label->enableBold();
label->enableItalics();
label->enableUnderline();
label->enableStrikethrough();
```

Sources:
- cocos/2d/CCLabel.h:395-433

## Text Layout

The text layout system handles text wrapping, line breaks, and overflow handling:

### Text Wrapping

```cpp
// Enable/disable text wrapping
label->enableWrap(true);

// Line breaking
label->setLineBreakWithoutSpace(false); // Break at spaces (word wrap)
label->setLineBreakWithoutSpace(true);  // Break anywhere (character wrap)

// Maximum line width
label->setMaxLineWidth(200);
```

Sources:
- cocos/2d/CCLabel.h:508-544
- cocos/2d/CCLabel.cpp:999-1006
- cocos/2d/CCLabelTextFormatter.cpp:150-313

### Overflow Handling

```cpp
// Set overflow type
label->setOverflow(Label::Overflow::NONE);           // Expand to fit content
label->setOverflow(Label::Overflow::CLAMP);          // Clip text outside bounds
label->setOverflow(Label::Overflow::SHRINK);         // Scale text to fit
label->setOverflow(Label::Overflow::RESIZE_HEIGHT);  // Auto-adjust height
```

Sources:
- cocos/2d/CCLabel.h:111-127
- cocos/2d/CCLabel.h:546-559

## Font Atlas System

The `FontAtlas` class manages the texture atlases for font glyphs:

```mermaid
flowchart TD
    A["FontAtlas"] --> B["Font"]
    A --> C["Texture2D (atlas textures)"]
    A --> D["Letter Definitions Map"]
    
    B --> E["FontFreeType"]
    B --> F["FontFNT"]
    B --> G["FontCharMap"]
    
    H["FontAtlasCache"] --> A
    
    subgraph "Caching System"
        H
    end
    
    subgraph "Font Atlas Contents"
        C
        D
    end
    
    subgraph "Font Types"
        E
        F
        G
    end
```

Sources:
- cocos/2d/CCFontAtlas.h:61-161
- cocos/2d/CCFontAtlas.cpp:47-78
- cocos/2d/CCFontAtlasCache.cpp:54-89

### Letter Definition

Each character in the font atlas has a definition containing its rendering information:

```cpp
struct FontLetterDefinition
{
    float U;               // Texture U coordinate
    float V;               // Texture V coordinate
    float width;           // Width of the character
    float height;          // Height of the character
    float offsetX;         // X offset of the character
    float offsetY;         // Y offset of the character
    int textureID;         // ID of the texture in the atlas
    bool validDefinition;  // Whether the definition is valid
    int xAdvance;          // How much to advance cursor after this character
    bool rotated;          // Whether the texture is rotated
};
```

Sources:
- cocos/2d/CCFontAtlas.h:47-59

## Performance Considerations

1. **Bitmap Fonts vs. TTF**:
   - Bitmap fonts are faster to render but fixed in size
   - TTF fonts are flexible but require more processing

2. **Distance Field**:
   - Enables smooth scaling of text
   - Enabled through `TTFConfig.distanceFieldEnabled = true`

3. **Font Atlas Caching**:
   - FontAtlasCache prevents duplicate atlases
   - Use same fonts across the application to reduce memory usage

4. **Batch Rendering**:
   - Labels with the same font and texture are batched to reduce draw calls

Sources:
- cocos/2d/CCFontFreeType.h:52-54
- cocos/2d/CCFontAtlasCache.cpp:54-89
- cocos/2d/CCLabel.cpp:638-747

## Common Examples

### Creating Different Types of Labels

```cpp
// TTF font
auto ttfLabel = Label::createWithTTF("fonts/arial.ttf", "Hello TTF", 24);

// TTF with config
TTFConfig ttfConfig;
ttfConfig.fontFilePath = "fonts/arial.ttf";
ttfConfig.fontSize = 24;
ttfConfig.outlineSize = 1;
auto ttfConfigLabel = Label::createWithTTF(ttfConfig, "Hello TTF Config");

// Bitmap font
auto bmfLabel = Label::createWithBMFont("fonts/bitmapFont.fnt", "Hello BMF");

// CharMap font
auto charMapLabel = Label::createWithCharMap("fonts/charmap.png", 16, 16, ' ');

// System font
auto systemLabel = Label::createWithSystemFont("Hello System", "Arial", 24);
```

Sources:
- cocos/2d/CCLabel.cpp:223-378
- tests/cpp-tests/Classes/LabelTest/LabelTestNew.cpp:155-170
- tests/cpp-tests/Classes/LabelTest/LabelTestNew.cpp:470-477

### Text Formatting and Effects

```cpp
// Text alignment
label->setAlignment(TextHAlignment::CENTER, TextVAlignment::CENTER);

// Text color
label->setTextColor(Color4B::RED);

// Shadow effect
label->enableShadow(Color4B::BLACK, Size(2, -2), 3);

// Outline effect
label->enableOutline(Color4B::BLUE, 2);

// Text dimensions and wrapping
label->setDimensions(300, 200);
label->enableWrap(true);
```

Sources:
- tests/cpp-tests/Classes/LabelTest/LabelTestNew.cpp:338-347
- tests/cpp-tests/Classes/LabelTest/LabelTestNew.cpp:367-370

## Conclusion

The text rendering system in Cocos2d-x provides a flexible and powerful way to display text in games, supporting various font types, styling options, and layout capabilities. By understanding the architecture and components of this system, developers can create visually appealing and performant text displays.

---

# Page: UI System

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCTextFieldTTF.cpp
- cocos/2d/CCTextFieldTTF.h
- cocos/ui/CocosGUI.h
- cocos/ui/UIButton.cpp
- cocos/ui/UIButton.h
- cocos/ui/UICheckBox.cpp
- cocos/ui/UICheckBox.h
- cocos/ui/UIImageView.cpp
- cocos/ui/UIImageView.h
- cocos/ui/UILayout.cpp
- cocos/ui/UILayout.h
- cocos/ui/UILayoutParameter.cpp
- cocos/ui/UILayoutParameter.h
- cocos/ui/UIListView.cpp
- cocos/ui/UIListView.h
- cocos/ui/UILoadingBar.cpp
- cocos/ui/UILoadingBar.h
- cocos/ui/UIPageView.cpp
- cocos/ui/UIPageView.h
- cocos/ui/UIPageViewIndicator.cpp
- cocos/ui/UIPageViewIndicator.h
- cocos/ui/UIScale9Sprite.cpp
- cocos/ui/UIScale9Sprite.h
- cocos/ui/UIScrollView.cpp
- cocos/ui/UIScrollView.h
- cocos/ui/UIScrollViewBar.cpp
- cocos/ui/UIScrollViewBar.h
- cocos/ui/UISlider.cpp
- cocos/ui/UISlider.h
- cocos/ui/UIText.cpp
- cocos/ui/UIText.h
- cocos/ui/UITextAtlas.cpp
- cocos/ui/UITextAtlas.h
- cocos/ui/UITextBMFont.cpp
- cocos/ui/UITextBMFont.h
- cocos/ui/UITextField.cpp
- cocos/ui/UITextField.h
- cocos/ui/UIWidget.cpp
- cocos/ui/UIWidget.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/CocosGUIScene.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIButtonTest/UIButtonTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIButtonTest/UIButtonTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UICheckBoxTest/UICheckBoxTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UICheckBoxTest/UICheckBoxTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIFocusTest/UIFocusTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIFocusTest/UIFocusTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIImageViewTest/UIImageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIImageViewTest/UIImageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UILoadingBarTest/UILoadingBarTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UILoadingBarTest/UILoadingBarTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScale9SpriteTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScale9SpriteTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISceneManager.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISceneManager.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISliderTest/UISliderTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISliderTest/UISliderTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UITextFieldTest/UITextFieldTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UITextFieldTest/UITextFieldTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIWidgetAddNodeTest/UIWidgetAddNodeTest.cpp
- tests/cpp-tests/Resources/Images/blocks9cr.png
- tests/cpp-tests/Resources/Images/blocks9ss.plist
- tests/cpp-tests/Resources/hd/Images/blocks9c.png
- tests/cpp-tests/Resources/hd/Images/blocks9cr.png
- tests/cpp-tests/Resources/hd/Images/blocks9r.png
- tests/cpp-tests/Resources/hd/Images/blocks9ss.plist

</details>



The Cocos2d-x UI System provides a comprehensive framework for creating interactive user interfaces in games and applications. This document covers the core UI components, their hierarchy, and how to use them to build dynamic interfaces.

For information about the rendering system that powers the UI visuals, see the [Rendering System](#3).

## Core Architecture

The UI system in Cocos2d-x follows a hierarchical design with a common base class that provides shared functionality across all UI components.

```mermaid
classDiagram
    ProtectedNode <|-- Widget
    Widget <|-- Layout
    Layout <|-- ScrollView
    ScrollView <|-- ListView
    ListView <|-- PageView
    Widget <|-- Button
    Widget <|-- Text
    Widget <|-- TextField
    Widget <|-- ImageView
    Widget <|-- Slider
    Widget <|-- LoadingBar
    Widget <|-- CheckBox
    
    class Widget {
        +setEnabled()
        +setTouchEnabled()
        +setBright()
        +setPosition()
        +setContentSize()
        +addTouchEventListener()
        #_touchEnabled
        #_bright
        #_highlight
    }
    
    class Layout {
        +setClippingEnabled()
        +setBackGroundImage()
        +setBackGroundColor()
        +setLayoutType()
        #_layoutType
        #_clippingEnabled
    }
    
    class ScrollView {
        +setDirection()
        +setInnerContainerSize()
        +scrollToTop()
        +scrollToBottom()
        +setBounceEnabled()
        #_direction
        #_innerContainer
    }
    
    class ListView {
        +pushBackDefaultItem()
        +pushBackCustomItem()
        +insertDefaultItem()
        +setItemModel()
        +setGravity()
        #_items
    }
    
    class PageView {
        +addPage()
        +scrollToPage()
        +setIndicatorEnabled()
        +getCurrentPageIndex()
        #_indicator
    }
```

Sources: [cocos/ui/UIWidget.h](), [cocos/ui/UILayout.h](), [cocos/ui/UIScrollView.h](), [cocos/ui/UIListView.h](), [cocos/ui/UIPageView.h]()

## Widget Base Class

The `Widget` class serves as the foundation for all UI components in Cocos2d-x. It inherits from `ProtectedNode` and provides common functionality for handling touch events, visual states, and positioning.

### Key Properties

| Property | Description |
|----------|-------------|
| Touch Enabled | Controls whether the widget responds to touch events |
| Focus Enabled | Controls whether the widget can receive focus for keyboard navigation |
| Position Type | Can be ABSOLUTE or PERCENT, affecting how position is calculated |
| Size Type | Can be ABSOLUTE or PERCENT, affecting how size is calculated |
| Bright Style | Controls the visual state (NORMAL, HIGHLIGHT) |

### Touch Events

Widgets can receive and handle touch events through a callback mechanism:

```mermaid
sequenceDiagram
    participant User
    participant Widget
    participant Callback

    User->>Widget: Touch on widget
    Widget->>Widget: onTouchBegan()
    Widget->>Widget: setHighlighted(true)
    
    User->>Widget: Move finger
    Widget->>Widget: onTouchMoved()
    
    User->>Widget: Lift finger
    Widget->>Widget: onTouchEnded()
    Widget->>Widget: setHighlighted(false)
    Widget->>Callback: Invoke touch callback
```

To register a touch event listener:

```cpp
button->addTouchEventListener([&](Ref* sender, Widget::TouchEventType type) {
    // Handle different touch events here
    switch (type) {
        case Widget::TouchEventType::BEGAN:
            // Touch began
            break;
        case Widget::TouchEventType::ENDED:
            // Touch ended
            break;
        // More cases...
    }
});
```

Sources: [cocos/ui/UIWidget.cpp:761-844](), [cocos/ui/UIWidget.h:121-125]()

## Container Widgets

### Layout

The `Layout` class is a container widget that provides various ways to arrange its children. It extends `Widget` and adds support for background customization, clipping, and different layout types.

#### Layout Types

```mermaid
graph TD
    subgraph "Layout Types"
        A["ABSOLUTE<br>(Free positioning)"]
        B["VERTICAL<br>(Stack vertically)"]
        C["HORIZONTAL<br>(Stack horizontally)"]
        D["RELATIVE<br>(Position relative to others)"]
    end
    
    Layout-->A
    Layout-->B
    Layout-->C
    Layout-->D
```

#### Usage Example

```cpp
auto layout = Layout::create();
layout->setLayoutType(Layout::Type::VERTICAL);
layout->setContentSize(Size(300, 200));
layout->setBackGroundColorType(Layout::BackGroundColorType::SOLID);
layout->setBackGroundColor(Color3B(50, 50, 50));
layout->setClippingEnabled(true);
```

Sources: [cocos/ui/UILayout.h:110-125](), [cocos/ui/UILayout.cpp:891-953]()

### ScrollView

The `ScrollView` class extends `Layout` to provide scrolling functionality. It creates an inner container that can be larger than the visible area and allows the user to scroll through the content.

#### Key Features

- Directional scrolling (VERTICAL, HORIZONTAL, or BOTH)
- Inertial scrolling with momentum
- Bounce effect at boundaries
- Customizable scrollbars
- Programmatic scrolling methods

```mermaid
graph TD
    subgraph "ScrollView"
        Visible["Visible Area<br>(ScrollView size)"]
        Inner["Inner Container<br>(Can be larger)"]
        
        Visible-->Inner
        
        subgraph "Inner Container"
            C1["Child 1"]
            C2["Child 2"]
            C3["..."]
            CN["Child N"]
        end
    end
```

Sources: [cocos/ui/UIScrollView.h:46-116](), [cocos/ui/UIScrollView.cpp:53-102]()

### ListView

The `ListView` class extends `ScrollView` to provide a scrollable list of items. It supports both vertical and horizontal orientations, item models for repeated items, and various gravity options.

#### Key Features

- Item selection and events
- Item model for creating repeated items
- Gravity options for alignment
- Magnetic scrolling to align items

```cpp
auto listView = ListView::create();
listView->setDirection(ScrollView::Direction::VERTICAL);
listView->setGravity(ListView::Gravity::CENTER_HORIZONTAL);
listView->setItemsMargin(10);

// Using an item model
auto model = Button::create("normal.png");
listView->setItemModel(model);
listView->pushBackDefaultItem(); // Adds a clone of the model
```

Sources: [cocos/ui/UIListView.h:47-92](), [cocos/ui/UIListView.cpp:36-83]()

### PageView

The `PageView` class extends `ListView` to provide a paging interface. It organizes content into discrete pages and allows the user to flip between them.

#### Key Features

- Page indicators
- Page turning events
- Methods for adding, removing, and navigating pages

```cpp
auto pageView = PageView::create();
pageView->setDirection(PageView::Direction::HORIZONTAL);
pageView->setIndicatorEnabled(true);

// Add pages
auto page1 = Layout::create();
page1->setContentSize(Size(200, 200));
pageView->addPage(page1);

// Navigate programmatically
pageView->scrollToPage(1); // Scroll to page with index 1
```

Sources: [cocos/ui/UIPageView.h:46-69](), [cocos/ui/UIPageView.cpp:36-102]()

## Interactive Widgets

### Button

The `Button` class provides a standard button implementation with normal, pressed, and disabled states.

```mermaid
graph TD
    subgraph "Button"
        N["Normal Renderer"]
        C["Clicked Renderer"]
        D["Disabled Renderer"]
        T["Title Renderer<br>(Label)"]
    end
    
    Click["User Click"]-->C
    Disable["Disabled State"]-->D
    Normal["Normal State"]-->N
    
    N-->T
    C-->T
    D-->T
```

#### Key Features

- Support for normal, pressed, and disabled textures
- Text labels
- Scale9 support for resizable buttons
- Zoom effect on press

```cpp
auto button = Button::create("normal.png", "pressed.png", "disabled.png");
button->setTitleText("Button");
button->setTitleColor(Color3B::WHITE);
button->setScale9Enabled(true);
button->setContentSize(Size(200, 80));
button->addTouchEventListener([](Ref* sender, Widget::TouchEventType type) {
    if (type == Widget::TouchEventType::ENDED) {
        // Handle button press
    }
});
```

Sources: [cocos/ui/UIButton.h:49-84](), [cocos/ui/UIButton.cpp:48-134]()

### Slider

The `Slider` class provides a way to select a value from a range using a sliding ball.

#### Key Features

- Ball thumb for sliding
- Progress bar display
- Value range control (0-100 by default)
- Event callback for value changes

```cpp
auto slider = Slider::create("bar.png", "thumb.png");
slider->setPercent(50); // Set to middle position
slider->addEventListener([](Ref* sender, Slider::EventType type) {
    if (type == Slider::EventType::ON_PERCENTAGE_CHANGED) {
        auto slider = dynamic_cast<Slider*>(sender);
        int percent = slider->getPercent();
        // Use the percentage value
    }
});
```

Sources: [cocos/ui/UISlider.cpp:48-134]()

### TextField

The `TextField` class provides text input functionality.

#### Key Features

- Text input handling
- Password mode
- Maximum length constraint
- Placeholder text
- Event callbacks for text changes

```cpp
auto textField = TextField::create("Placeholder", "fonts/arial.ttf", 30);
textField->setMaxLength(10);
textField->setPasswordEnabled(true); // For password input
textField->addEventListener([](Ref* sender, TextField::EventType type) {
    if (type == TextField::EventType::INSERT_TEXT) {
        // Text was inserted
    } else if (type == TextField::EventType::DELETE_BACKWARD) {
        // Text was deleted
    }
});
```

Sources: [cocos/ui/UITextField.cpp:46-163]()

## Display Widgets

### Text

The `Text` class provides static text display with various formatting options.

#### Key Features

- System and TTF font support
- Text alignment options
- Rich text support
- Shadow and outline effects

```cpp
auto text = Text::create("Hello World", "fonts/arial.ttf", 30);
text->setTextColor(Color4B::WHITE);
text->setTextHorizontalAlignment(TextHAlignment::CENTER);
text->enableShadow(Color4B::BLACK, Size(2, -2));
```

Sources: [cocos/ui/UIText.cpp:38-70]()

### ImageView

The `ImageView` class displays images with various options.

#### Key Features

- Support for local files and sprite frames
- Scale9 support for resizable images
- Touch events for interactive images

```cpp
auto imageView = ImageView::create("image.png");
imageView->setScale9Enabled(true);
imageView->setContentSize(Size(200, 100));
```

Sources: [cocos/ui/UIImageView.cpp:1-30]()

### LoadingBar

The `LoadingBar` class provides a progress indicator.

#### Key Features

- Left-to-right or right-to-left progress
- Percentage-based progress control

```cpp
auto loadingBar = LoadingBar::create("progress_bar.png");
loadingBar->setDirection(LoadingBar::Direction::LEFT);
loadingBar->setPercent(75); // 75% complete
```

Sources: [cocos/ui/UILoadingBar.cpp:45-59]()

## Advanced Features

### Scale9Sprite

The `Scale9Sprite` class provides a way to create resizable sprites without distortion using 9-slice scaling.

```mermaid
graph TD
    subgraph "Scale9Sprite Slicing"
        TL["Top Left"]
        TC["Top Center"]
        TR["Top Right"]
        ML["Middle Left"]
        MC["Middle Center"]
        MR["Middle Right"]
        BL["Bottom Left"]
        BC["Bottom Center"]
        BR["Bottom Right"]
    end
    
    TL --- TC --- TR
    |      |      |
    ML --- MC --- MR
    |      |      |
    BL --- BC --- BR
    
    MC-->Stretch["Stretches in<br>both directions"]
    TC-->StretchH["Stretches<br>horizontally"]
    ML-->StretchV["Stretches<br>vertically"]
    TL-->Fixed["Fixed size"]
```

The corners remain fixed in size, while the edges and center stretch to fit the desired dimensions.

```cpp
auto sprite = Scale9Sprite::create("button.png", Rect(0, 0, 100, 100), Rect(20, 20, 60, 60));
sprite->setContentSize(Size(200, 80));
```

Sources: [cocos/ui/UIScale9Sprite.h:26-35](), [cocos/ui/UIScale9Sprite.cpp:131-236]()

### Focus Navigation

The UI system supports keyboard and gamepad navigation through a focus system.

```mermaid
graph LR
    subgraph "Focus Navigation"
        Up["Up"]
        Down["Down"]
        Left["Left"]
        Right["Right"]
        
        Widget1["Widget 1<br>(Focused)"]
        Widget2["Widget 2"]
        Widget3["Widget 3"]
        Widget4["Widget 4"]
        
        Widget1 -- "Right" --> Widget2
        Widget1 -- "Down" --> Widget3
        Widget3 -- "Right" --> Widget4
    end
```

To enable focus:

```cpp
widget->setFocusEnabled(true);
```

Sources: [cocos/ui/UIWidget.cpp:44-138]()

## Layout Examples

### Creating a Basic UI Layout

```cpp
// Create a root layout
auto rootLayout = Layout::create();
rootLayout->setContentSize(Director::getInstance()->getVisibleSize());
rootLayout->setLayoutType(Layout::Type::VERTICAL);
rootLayout->setGravity(LinearLayoutParameter::LinearGravity::CENTER_HORIZONTAL);

// Add a title
auto titleText = Text::create("Game Title", "fonts/arial.ttf", 40);
rootLayout->addChild(titleText);

// Add buttons
auto startButton = Button::create("button_normal.png", "button_pressed.png");
startButton->setTitleText("Start Game");
startButton->addTouchEventListener([](Ref* sender, Widget::TouchEventType type) {
    if (type == Widget::TouchEventType::ENDED) {
        // Start game
    }
});
rootLayout->addChild(startButton);

// Add to scene
scene->addChild(rootLayout);
```

### Creating a Scrollable List

```cpp
// Create a ListView
auto listView = ListView::create();
listView->setDirection(ScrollView::Direction::VERTICAL);
listView->setContentSize(Size(300, 400));
listView->setBounceEnabled(true);

// Add items
for (int i = 0; i < 20; i++) {
    auto item = Layout::create();
    item->setContentSize(Size(300, 60));
    
    auto text = Text::create("Item " + std::to_string(i), "fonts/arial.ttf", 30);
    text->setPosition(Vec2(150, 30));
    item->addChild(text);
    
    listView->pushBackCustomItem(item);
}

// Add to scene
scene->addChild(listView);
```

Sources: [cocos/ui/UIListView.cpp:244-296]()

## Best Practices

1. **Widget Hierarchy**: Organize your UI elements using Layouts for proper organization and responsiveness
2. **Touch Event Handling**: Use callbacks rather than subclassing for handling touch events
3. **Memory Management**: Set textures using resource paths when possible instead of creating new sprites
4. **Responsive Design**: Use percentage positioning and sizing for adaptable interfaces
5. **Focus Navigation**: Enable focus on interactive elements for keyboard/gamepad support

By understanding and utilizing these UI components, you can create complex, interactive interfaces for your Cocos2d-x applications.

---

# Page: UI Framework Fundamentals

# UI Framework Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/ui/UILayout.cpp
- cocos/ui/UILayout.h
- cocos/ui/UILayoutParameter.cpp
- cocos/ui/UILayoutParameter.h
- cocos/ui/UIListView.cpp
- cocos/ui/UIListView.h
- cocos/ui/UIPageView.cpp
- cocos/ui/UIPageView.h
- cocos/ui/UIPageViewIndicator.cpp
- cocos/ui/UIPageViewIndicator.h
- cocos/ui/UIScrollView.cpp
- cocos/ui/UIScrollView.h
- cocos/ui/UIScrollViewBar.cpp
- cocos/ui/UIScrollViewBar.h
- cocos/ui/UIWidget.cpp
- cocos/ui/UIWidget.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.h

</details>



This document explains the core concepts and components of the Cocos2d-x UI framework. It covers the essential building blocks that form the foundation of UI development in Cocos2d-x, including the base Widget class, Layout containers, and scrollable containers such as ScrollView, ListView, and PageView. For information about specific UI components like buttons and text fields, see [UI Components](#4.2).

## Widget Hierarchy

At the center of the UI framework is a hierarchical class structure built on top of the core Cocos2d-x scene graph. Understanding this hierarchy is crucial to working effectively with the UI system.

```mermaid
classDiagram
    Node <|-- ProtectedNode
    ProtectedNode <|-- Widget
    Widget <|-- Layout
    Layout <|-- ScrollView
    ScrollView <|-- ListView
    ListView <|-- PageView
    
    class Node {
        +addChild()
        +removeChild()
    }
    
    class ProtectedNode {
        +addProtectedChild()
        +removeProtectedChild()
    }
    
    class Widget {
        +setEnabled()
        +setTouchEnabled()
        +setBright()
        +setPosition()
        +setPositionPercent()
        +setContentSize()
        +setSizePercent()
    }
    
    class Layout {
        +setLayoutType()
        +setBackGroundColor()
        +setBackGroundImage()
        +setClippingEnabled()
    }
    
    class ScrollView {
        +setDirection()
        +setInnerContainerSize()
        +scrollToPercentBothDirection()
        +setScrollBarEnabled()
        +setBounceEnabled()
    }
    
    class ListView {
        +setItemModel()
        +pushBackDefaultItem()
        +pushBackCustomItem()
        +setGravity()
        +setItemsMargin()
    }
    
    class PageView {
        +addPage()
        +scrollToPage()
        +getCurrentPageIndex()
        +setIndicatorEnabled()
    }
```

Sources: 
- [cocos/ui/UIWidget.h:52-87]()
- [cocos/ui/UILayout.h:110-145]()
- [cocos/ui/UIScrollView.h:49-84]()
- [cocos/ui/UIListView.h:47-88]()
- [cocos/ui/UIPageView.h:46-88]()

## Widget Fundamentals

The `Widget` class serves as the base class for all UI components in Cocos2d-x. It inherits from `ProtectedNode` and provides core functionality such as touch handling, focus management, and layout positioning.

### Key Properties and Features

- **Touch Handling**: Widgets can process touch events (began, moved, ended, cancelled)
- **Focus System**: Widgets support keyboard focus navigation for platforms that require it
- **Size Management**: Widgets can be sized using absolute or percentage dimensions
- **Position Control**: Widgets can be positioned using absolute coordinates or percentages
- **Appearance States**: Widgets have different visual states (normal, highlighted, disabled)

```mermaid
flowchart TB
    subgraph "Widget States"
        A["Enabled State"] --> B["true: Interactive"]
        A --> C["false: Non-interactive"]
        D["Bright State"] --> E["true: Normal color"]
        D --> F["false: Darkened"]
        G["Touch State"] --> H["true: Receives touch events"]
        G --> I["false: Does not receive touch events"] 
        J["Highlight State"] --> K["true: Visually highlighted"]
        J --> L["false: Normal appearance"]
    end
```

Sources:
- [cocos/ui/UIWidget.cpp:143-169]()
- [cocos/ui/UIWidget.h:158-224]()

### Touch Event System

Widgets provide a comprehensive touch event system that enables user interaction. Touch events can be propagated through the widget hierarchy, allowing parent widgets to intercept and handle events from their children.

```mermaid
sequenceDiagram
    participant User
    participant Widget
    participant Parent
    participant EventCallback
    
    User->>Widget: Touch
    activate Widget
    Widget->>Widget: onTouchBegan()
    
    alt Touch Enabled and Hit
        Widget->>Widget: setHighlighted(true)
        
        alt Propagate Touch Events
            Widget->>Parent: propagateTouchEvent()
        end
        
        Widget->>EventCallback: Push DOWN event
        Widget-->>User: Return true (consume touch)
    else
        Widget-->>User: Return false (ignore touch)
    end
    deactivate Widget
    
    User->>Widget: Move
    activate Widget
    Widget->>Widget: onTouchMoved()
    Widget->>Widget: setHighlighted(hitTest())
    
    alt Propagate Touch Events
        Widget->>Parent: propagateTouchEvent()
    end
    
    Widget->>EventCallback: MOVE event
    deactivate Widget
    
    User->>Widget: Release
    activate Widget
    Widget->>Widget: onTouchEnded()
    
    alt Propagate Touch Events
        Widget->>Parent: propagateTouchEvent()
    end
    
    Widget->>Widget: setHighlighted(false)
    
    alt Was Highlighted
        Widget->>EventCallback: UP event
    else
        Widget->>EventCallback: CANCEL event
    end
    deactivate Widget
```

Sources:
- [cocos/ui/UIWidget.cpp:761-845]()
- [cocos/ui/UIWidget.h:456-478]()

## Layout System

The Layout class extends Widget to provide container functionality for organizing and arranging UI elements. It serves as the foundation for creating complex UI interfaces.

### Layout Types

```mermaid
graph TD
    subgraph "Layout Types"
        absolute["Absolute Layout<br>Precise positioning"]
        vertical["Vertical Layout<br>Stack vertically"]
        horizontal["Horizontal Layout<br>Stack horizontally"] 
        relative["Relative Layout<br>Position elements relative to others"]
    end
    
    layout["Layout"] --- absolute
    layout --- vertical
    layout --- horizontal
    layout --- relative
```

Sources:
- [cocos/ui/UILayout.h:119-125]()
- [cocos/ui/UILayout.cpp:891-953]()

### Key Features

- **Layout Types**: Absolute (default), Vertical, Horizontal, and Relative
- **Background Customization**: Solid color, gradient, or image
- **Clipping Support**: Can clip children that extend beyond its boundaries
- **Layout Parameters**: Determines how child widgets are positioned
- **Borders and Padding**: Can apply borders and padding around content

### Layout Parameters

Layout Parameters define how widgets are positioned within a layout. Different layout types use specific layout parameter classes.

```mermaid
classDiagram
    class LayoutParameter {
        +setMargin(Margin)
        +getMargin()
        +Type getLayoutType()
    }
    
    class LinearLayoutParameter {
        +setGravity(LinearGravity)
        +LinearGravity getGravity()
    }
    
    class RelativeLayoutParameter {
        +setAlign(RelativeAlign)
        +setRelativeToWidgetName(string)
        +setRelativeName(string)
    }
    
    LayoutParameter <|-- LinearLayoutParameter
    LayoutParameter <|-- RelativeLayoutParameter
    
    class LinearGravity {
        NONE
        LEFT
        TOP
        RIGHT
        BOTTOM
        CENTER_VERTICAL
        CENTER_HORIZONTAL
    }
    
    class RelativeAlign {
        NONE
        PARENT_TOP_LEFT
        PARENT_TOP_CENTER_HORIZONTAL
        PARENT_TOP_RIGHT
        PARENT_LEFT_CENTER_VERTICAL
        CENTER_IN_PARENT
        PARENT_RIGHT_CENTER_VERTICAL
        PARENT_LEFT_BOTTOM
        PARENT_BOTTOM_CENTER_HORIZONTAL
        PARENT_RIGHT_BOTTOM
    }
    
    LinearLayoutParameter --> LinearGravity
    RelativeLayoutParameter --> RelativeAlign
```

Sources:
- [cocos/ui/UILayoutParameter.h:101-124]()
- [cocos/ui/UILayout.cpp:639-672]()

## Scrollable Containers

Scrollable containers allow content that's larger than the visible area to be scrolled.

### ScrollView

The `ScrollView` class provides the foundation for scrollable containers. It allows content to scroll horizontally, vertically, or in both directions.

```mermaid
graph TB
    subgraph "ScrollView Structure"
        sv["ScrollView<br>(Layout container)"] --- ic["_innerContainer<br>(Content container)"]
        sv --- vsb["_verticalScrollBar<br>(optional)"]
        sv --- hsb["_horizontalScrollBar<br>(optional)"]
        
        ic --- c1["Child 1"]
        ic --- c2["Child 2"]
        ic --- cn["Child n"]
    end
    
    subgraph "Key Properties"
        dir["Direction:<br>NONE, VERTICAL, HORIZONTAL, BOTH"]
        bounce["Bounce:<br>enabled/disabled"]
        inertia["Inertia:<br>enabled/disabled"]
        scrollbar["ScrollBar:<br>enabled/disabled"]
    end
    
    sv --- dir
    sv --- bounce
    sv --- inertia
    sv --- scrollbar
```

Sources:
- [cocos/ui/UIScrollView.h:58-63]()
- [cocos/ui/UIScrollView.cpp:53-82]()
- [cocos/ui/UIScrollView.cpp:132-156]()

### Key Features of ScrollView

- **Directional Scrolling**: Can scroll horizontally, vertically, or both
- **Bounce Effect**: Can bounce when scrolled beyond boundaries
- **Inertia Scrolling**: Continues scrolling with deceleration after a swipe
- **Scroll Bars**: Optional visual indicators for scroll position
- **Programmatic Scrolling**: Methods to scroll to specific positions
- **Event Callbacks**: Notifications for scrolling events

### ListView

`ListView` extends `ScrollView` to provide specialized functionality for displaying items in a list format.

```mermaid
graph TB
    subgraph "ListView Features"
        model["Item Model<br>Template for new items"]
        items["Items Management<br>Add, remove, insert items"]
        gravity["Item Gravity<br>Alignment within list"]
        magnetic["Magnetic Effect<br>Snap to items"]
        margin["Items Margin<br>Space between items"]
    end
    
    subgraph "Item Manipulation"
        push["pushBackDefaultItem()<br>Add using template"]
        pushCustom["pushBackCustomItem()<br>Add custom widget"]
        insert["insertCustomItem()<br>Insert at position"]
        remove["removeItem()<br>Remove by index"]
    end
    
    ListView --- model
    ListView --- items
    ListView --- gravity
    ListView --- magnetic
    ListView --- margin
    
    items --- push
    items --- pushCustom
    items --- insert
    items --- remove
```

Sources:
- [cocos/ui/UIListView.h:46-89]()
- [cocos/ui/UIListView.cpp:37-50]()
- [cocos/ui/UIListView.cpp:244-377]()

### PageView

`PageView` extends `ListView` to provide a paging interface, where only one full page is visible at a time and users can flip between pages.

```mermaid
graph TB
    subgraph "PageView Features"
        pages["Pages Management<br>Add, remove, navigate pages"]
        indicators["Page Indicators<br>Visual page indicators"]
        turning["Page Turning<br>Smooth transitions"]
        current["Current Page<br>Track current page"]
    end
    
    subgraph "Navigation Methods"
        add["addPage()<br>Add a page"]
        scroll["scrollToPage()<br>Animate to page"]
        jump["setCurrentPageIndex()<br>Jump to page"]
    end
    
    PageView --- pages
    PageView --- indicators
    PageView --- turning
    PageView --- current
    
    pages --- add
    pages --- scroll
    pages --- jump
    
    indicators --- enabled["setIndicatorEnabled()<br>Show/hide indicators"]
    indicators --- position["setIndicatorPosition()<br>Position indicators"]
    indicators --- color["setIndicatorSelectedIndexColor()<br>Color customization"]
```

Sources:
- [cocos/ui/UIPageView.h:46-88]()
- [cocos/ui/UIPageView.cpp:35-44]()
- [cocos/ui/UIPageView.cpp:110-173]()

## Using the UI Framework

### Common UI Patterns

Here's a table of common layout patterns and their implementations:

| Pattern | Implementation | Key Methods |
|---------|---------------|-------------|
| Basic UI Panel | `Layout` with `ABSOLUTE` type | `Layout::create()`, `setContentSize()`, `addChild()` |
| Vertical Menu | `Layout` with `VERTICAL` type | `setLayoutType(Type::VERTICAL)`, `addChild()` |
| Horizontal Toolbar | `Layout` with `HORIZONTAL` type | `setLayoutType(Type::HORIZONTAL)`, `addChild()` |
| Scrollable Content | `ScrollView` | `setDirection()`, `setInnerContainerSize()`, `addChild()` |
| List of Items | `ListView` | `setItemModel()`, `pushBackDefaultItem()` |
| Paged Content | `PageView` | `addPage()`, `setIndicatorEnabled()` |

### Widget Lifecycle

Understanding the lifecycle of UI widgets is crucial for proper management:

1. **Creation**: Use `create()` static method to instantiate widgets
2. **Configuration**: Set properties like position, size, and appearance
3. **Hierarchy**: Add to parent using `addChild()`
4. **Event Handling**: Register callbacks for touch events
5. **Update**: Widgets update with the scene graph
6. **Removal**: Remove with `removeFromParent()` or parent's `removeChild()`

### Example Widget Hierarchy

Here's a typical widget hierarchy for a scrollable UI panel:

```mermaid
graph TB
    scene["Scene"] --> panel["Layout (Panel)"]
    panel --> title["Text (Title)"]
    panel --> scrollView["ScrollView"]
    panel --> button["Button (Close)"]
    
    scrollView --> innerContainer["Inner Container (Layout)"]
    innerContainer --> item1["Layout (Item 1)"]
    innerContainer --> item2["Layout (Item 2)"]
    innerContainer --> item3["Layout (Item 3)"]
    
    item1 --> icon1["ImageView (Icon)"]
    item1 --> label1["Text (Label)"]
    item2 --> icon2["ImageView (Icon)"]
    item2 --> label2["Text (Label)"]
    item3 --> icon3["ImageView (Icon)"]
    item3 --> label3["Text (Label)"]
```

Sources:
- [cocos/ui/UILayout.cpp:139-162]()
- [cocos/ui/UIScrollView.cpp:132-145]()
- [cocos/ui/UIListView.cpp:73-142]()

## Best Practices

1. **Use Layouts for Organization**: Utilize layouts to organize UI elements rather than manually positioning them.

2. **Optimize ScrollView Content**: Only create visible items for large lists to improve performance.

3. **Leverage Layout Parameters**: Use appropriate layout parameters to ensure proper positioning in different layouts.

4. **Manage Touch Propagation**: Set `setPropagateTouchEvents(false)` on containers where you want to prevent touch events from reaching children.

5. **Respect the Hierarchy**: Follow the widget hierarchy and use the appropriate container for each use case.

6. **Handle Resize Events**: Implement proper resizing logic to ensure your UI looks good on different screen sizes.

7. **Use Percentage Positioning**: For responsive UIs, use percentage-based positioning and sizing.

Sources:
- [cocos/ui/UIWidget.cpp:734-742]()
- [cocos/ui/UILayout.cpp:953-972]()
- [cocos/ui/UIScrollView.cpp:179-201]()

## Common Pitfalls

- **Adding to Wrong Container**: Always add child elements to the inner container of ScrollView/ListView, not directly to the ScrollView itself.

- **Missing Clipping**: Enable clipping on layouts where content might exceed boundaries with `setClippingEnabled(true)`.

- **Incorrect Size Setting**: Ensure the inner container size is properly set for ScrollViews to enable scrolling.

- **Touch Propagation Issues**: Be aware of how touch events propagate through the widget hierarchy.

- **Memory Management**: Properly manage widget lifecycles, especially when creating and removing widgets dynamically.

Sources:
- [cocos/ui/UIScrollView.cpp:272-297]()
- [cocos/ui/UILayout.cpp:411-457]()

By understanding these UI framework fundamentals, you'll be able to create complex and responsive user interfaces in your Cocos2d-x applications.

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCTextFieldTTF.cpp
- cocos/2d/CCTextFieldTTF.h
- cocos/ui/CocosGUI.h
- cocos/ui/UIButton.cpp
- cocos/ui/UIButton.h
- cocos/ui/UICheckBox.cpp
- cocos/ui/UICheckBox.h
- cocos/ui/UIImageView.cpp
- cocos/ui/UIImageView.h
- cocos/ui/UILayout.cpp
- cocos/ui/UILayout.h
- cocos/ui/UILayoutParameter.cpp
- cocos/ui/UILayoutParameter.h
- cocos/ui/UIListView.cpp
- cocos/ui/UIListView.h
- cocos/ui/UILoadingBar.cpp
- cocos/ui/UILoadingBar.h
- cocos/ui/UIPageView.cpp
- cocos/ui/UIPageView.h
- cocos/ui/UIPageViewIndicator.cpp
- cocos/ui/UIPageViewIndicator.h
- cocos/ui/UIScale9Sprite.cpp
- cocos/ui/UIScale9Sprite.h
- cocos/ui/UIScrollView.cpp
- cocos/ui/UIScrollView.h
- cocos/ui/UIScrollViewBar.cpp
- cocos/ui/UIScrollViewBar.h
- cocos/ui/UISlider.cpp
- cocos/ui/UISlider.h
- cocos/ui/UIText.cpp
- cocos/ui/UIText.h
- cocos/ui/UITextAtlas.cpp
- cocos/ui/UITextAtlas.h
- cocos/ui/UITextBMFont.cpp
- cocos/ui/UITextBMFont.h
- cocos/ui/UITextField.cpp
- cocos/ui/UITextField.h
- cocos/ui/UIWidget.cpp
- cocos/ui/UIWidget.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/CocosGUIScene.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIButtonTest/UIButtonTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIButtonTest/UIButtonTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UICheckBoxTest/UICheckBoxTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UICheckBoxTest/UICheckBoxTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIFocusTest/UIFocusTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIFocusTest/UIFocusTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIImageViewTest/UIImageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIImageViewTest/UIImageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UILoadingBarTest/UILoadingBarTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UILoadingBarTest/UILoadingBarTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScale9SpriteTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScale9SpriteTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISceneManager.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISceneManager.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISliderTest/UISliderTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISliderTest/UISliderTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UITextFieldTest/UITextFieldTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UITextFieldTest/UITextFieldTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIWidgetAddNodeTest/UIWidgetAddNodeTest.cpp
- tests/cpp-tests/Resources/Images/blocks9cr.png
- tests/cpp-tests/Resources/Images/blocks9ss.plist
- tests/cpp-tests/Resources/hd/Images/blocks9c.png
- tests/cpp-tests/Resources/hd/Images/blocks9cr.png
- tests/cpp-tests/Resources/hd/Images/blocks9r.png
- tests/cpp-tests/Resources/hd/Images/blocks9ss.plist

</details>



This page documents the UI components available in the Cocos2d-x engine, providing a comprehensive guide to creating interactive user interfaces for your games. These components allow you to build complex UI layouts with buttons, text fields, sliders, scrollable areas, and more. For information about the underlying UI framework architecture, see [UI Framework Fundamentals](#4.1).

## UI Component Hierarchy

The UI system in Cocos2d-x is built upon a hierarchical class structure where all UI components inherit from the base `Widget` class, which provides core functionality such as touch handling, positioning, and visual state management.

```mermaid
classDiagram
    Node <|-- ProtectedNode
    ProtectedNode <|-- Widget
    Widget <|-- Button
    Widget <|-- Text
    Widget <|-- TextField
    Widget <|-- CheckBox
    Widget <|-- ImageView
    Widget <|-- Slider
    Widget <|-- LoadingBar
    Widget <|-- Layout
    Layout <|-- ScrollView
    ScrollView <|-- ListView
    ListView <|-- PageView
    
    class Widget {
        +setTouchEnabled()
        +setEnabled()
        +setBright()
        +setSizeType()
        +setPositionType()
        +addTouchEventListener()
        #onPressStateChangedToNormal()
        #onPressStateChangedToPressed()
        #onPressStateChangedToDisabled()
    }
    
    class Button {
        +setTitleText()
        +loadTextures()
        +setPressedActionEnabled()
        +setScale9Enabled()
    }
    
    class ScrollView {
        +setDirection()
        +setInnerContainerSize()
        +scrollToBottom()
        +scrollToTop()
        +setBounceEnabled()
    }
    
    class ListView {
        +pushBackCustomItem()
        +insertCustomItem()
        +removeItem()
        +setGravity()
    }
    
    class PageView {
        +addPage()
        +removePage()
        +scrollToPage()
        +setIndicatorEnabled()
    }
```

Sources: [cocos/ui/UIWidget.h:53-1472](), [cocos/ui/UIButton.h:49-369](), [cocos/ui/UIScrollView.h:49-687](), [cocos/ui/UIListView.h:47-352](), [cocos/ui/UIPageView.h:46-278]()

## Core Components

### Button

`Button` is a basic interactive component that responds to user touches. It supports multiple states (normal, pressed, disabled) with different textures for each state and can display text.

Key features:
- Customizable textures for different states
- Optional title text
- Scale9 rendering for resizable buttons
- Visual feedback effect when pressed

```mermaid
graph TD
    subgraph "Button Structure"
        Button["Button"]
        NormalRenderer["_buttonNormalRenderer\n(Scale9Sprite)"]
        PressedRenderer["_buttonClickedRenderer\n(Scale9Sprite)"]
        DisabledRenderer["_buttonDisabledRenderer\n(Scale9Sprite)"]
        TitleRenderer["_titleRenderer\n(Label)"]
        
        Button --> NormalRenderer
        Button --> PressedRenderer
        Button --> DisabledRenderer
        Button --> TitleRenderer
    end
```

Example usage:
```cpp
auto button = Button::create("normal.png", "pressed.png", "disabled.png");
button->setTitleText("Click Me");
button->addTouchEventListener([](Ref* sender, Widget::TouchEventType type) {
    if (type == Widget::TouchEventType::ENDED) {
        // Handle button click
    }
});
```

Sources: [cocos/ui/UIButton.cpp:48-1775](), [cocos/ui/UIButton.h:49-369]()

### Text

`Text` displays static text with various formatting options including font, size, color, and alignment.

Key features:
- Support for system fonts and TTF fonts
- Text alignment options
- Shadow and outline effects
- Overflow handling (truncation, shrinking, etc.)

Sources: [cocos/ui/UIText.cpp:38-542](), [cocos/ui/UIText.h:1-345]()

### TextField

`TextField` is an editable text input component that supports keyboard input.

Key features:
- Touch-based keyboard input activation
- Password mode with customizable display character
- Placeholder text
- Maximum length limitation
- Text change events

Sources: [cocos/ui/UITextField.cpp:36-800](), [cocos/ui/UITextField.h:1-357]()

### ImageView

`ImageView` displays images with support for different scaling modes.

Key features:
- Loading images from files or sprite frames
- Scale9 rendering for resizable images
- Content scaling options

Sources: [cocos/ui/UIImageView.cpp:1-424]()

### Slider

`Slider` allows selecting a value within a range by moving a handle along a track.

```mermaid
graph LR
    subgraph "Slider Structure"
        Slider["Slider"]
        BarRenderer["_barRenderer\n(Scale9Sprite)"]
        ProgressBarRenderer["_progressBarRenderer\n(Scale9Sprite)"]
        BallRenderer["_slidBallRenderer\n(Node)"]
        BallNormal["_slidBallNormalRenderer\n(Sprite)"]
        BallPressed["_slidBallPressedRenderer\n(Sprite)"]
        BallDisabled["_slidBallDisabledRenderer\n(Sprite)"]
        
        Slider --> BarRenderer
        Slider --> ProgressBarRenderer
        Slider --> BallRenderer
        BallRenderer --> BallNormal
        BallRenderer --> BallPressed
        BallRenderer --> BallDisabled
    end
```

Key features:
- Customizable bar and ball textures
- Percentage-based value (0-100)
- Value change events

Example usage:
```cpp
auto slider = Slider::create("bar.png", "ball.png");
slider->setPercent(50);
slider->addEventListener([](Ref* sender, Slider::EventType type) {
    if (type == Slider::EventType::ON_PERCENTAGE_CHANGED) {
        auto slider = dynamic_cast<Slider*>(sender);
        int percent = slider->getPercent();
        // Handle percentage change
    }
});
```

Sources: [cocos/ui/UISlider.cpp:48-1057](), [cocos/ui/UISlider.h:1-324]()

### LoadingBar

`LoadingBar` displays progress as a filling bar, useful for loading screens or progress indicators.

Key features:
- Left-to-right or right-to-left filling direction
- Percentage-based progress (0-100)
- Customizable texture

Sources: [cocos/ui/UILoadingBar.cpp:45-451](), [cocos/ui/UILoadingBar.h:1-145]()

### CheckBox

`CheckBox` provides a toggleable selection control with selected and unselected states.

Key features:
- Different textures for various states
- Selection change events

Sources: [cocos/ui/UICheckBox.cpp:1-421]()

## Container Components

Container components hold and organize other UI components, allowing for complex layouts.

### Layout

`Layout` is a container widget that arranges its children according to different layout types.

```mermaid
graph TD
    subgraph "Layout Types"
        Layout["Layout"]
        Absolute["ABSOLUTE\n(Default positioning)"]
        Vertical["VERTICAL\n(Top to bottom)"]
        Horizontal["HORIZONTAL\n(Left to right)"]
        Relative["RELATIVE\n(Position relative to others)"]
        
        Layout --> Absolute
        Layout --> Vertical
        Layout --> Horizontal
        Layout --> Relative
    end
```

Key features:
- Multiple layout types: Absolute, Vertical, Horizontal, Relative
- Background color or image
- Content clipping option
- Different clipping modes (stencil or scissor)

Example usage:
```cpp
auto layout = Layout::create();
layout->setContentSize(Size(300, 200));
layout->setLayoutType(Layout::Type::VERTICAL);
layout->setBackGroundColorType(Layout::BackGroundColorType::SOLID);
layout->setBackGroundColor(Color3B::GRAY);
```

Sources: [cocos/ui/UILayout.cpp:51-1011](), [cocos/ui/UILayout.h:110-548]()

### ScrollView

`ScrollView` allows content larger than the view to be scrolled, supporting both touch-based and programmatic scrolling.

```mermaid
graph TD
    subgraph "ScrollView Structure"
        ScrollView["ScrollView"]
        InnerContainer["_innerContainer\n(Layout)"]
        ScrollBar["ScrollViewBar\n(Optional)"]
        
        ScrollView --> InnerContainer
        ScrollView --> ScrollBar
        
        subgraph "Direction Types"
            Horizontal["HORIZONTAL"]
            Vertical["VERTICAL"]
            Both["BOTH"]
        end
        
        ScrollView --- Direction
        Direction --- Horizontal
        Direction --- Vertical
        Direction --- Both
    end
```

Key features:
- Horizontal, vertical, or both-direction scrolling
- Content larger than view area
- Bounce effects when scrolling beyond boundaries
- Inertia scrolling
- Optional scroll bars
- Extensive scrolling events

Example usage:
```cpp
auto scrollView = ScrollView::create();
scrollView->setDirection(ScrollView::Direction::VERTICAL);
scrollView->setContentSize(Size(300, 200));
scrollView->setBounceEnabled(true);

// Add content to inner container
auto content = Widget::create();
content->setContentSize(Size(300, 500));
scrollView->addChild(content);
scrollView->setInnerContainerSize(content->getContentSize());
```

Sources: [cocos/ui/UIScrollView.cpp:53-1466](), [cocos/ui/UIScrollView.h:49-687]()

### ListView

`ListView` is a specialized scrollable view that arranges items in a linear fashion, either vertically or horizontally.

Key features:
- Item management (add, insert, remove)
- Vertical or horizontal orientation
- Item gravity (alignment) options
- Item selection events
- Magnetic scrolling to snap to items

Example usage:
```cpp
auto listView = ListView::create();
listView->setDirection(ScrollView::Direction::VERTICAL);
listView->setContentSize(Size(300, 200));
listView->setItemsMargin(10);

// Add items
for (int i = 0; i < 10; i++) {
    auto item = Button::create("button.png");
    item->setTitleText("Item " + std::to_string(i));
    listView->pushBackCustomItem(item);
}
```

Sources: [cocos/ui/UIListView.cpp:37-888](), [cocos/ui/UIListView.h:47-352]()

### PageView

`PageView` allows flipping through pages of content, similar to a book or carousel.

```mermaid
graph TD
    subgraph "PageView Structure"
        PageView["PageView"]
        Pages["Pages\n(Widget items)"]
        Indicator["PageViewIndicator\n(Optional)"]
        
        PageView --> Pages
        PageView --> Indicator
    end
```

Key features:
- Page management (add, insert, remove)
- Horizontal or vertical page flipping
- Optional page indicators
- Page turning events

Example usage:
```cpp
auto pageView = PageView::create();
pageView->setContentSize(Size(300, 200));
pageView->setIndicatorEnabled(true);

// Add pages
for (int i = 0; i < 3; i++) {
    auto page = Layout::create();
    page->setContentSize(pageView->getContentSize());
    
    auto label = Text::create("Page " + std::to_string(i), "fonts/Arial.ttf", 30);
    label->setPosition(Vec2(page->getContentSize().width/2, page->getContentSize().height/2));
    page->addChild(label);
    
    pageView->addPage(page);
}
```

Sources: [cocos/ui/UIPageView.cpp:35-464](), [cocos/ui/UIPageView.h:46-278]()

## Touch Event Handling

UI components in Cocos2d-x use a consistent touch event system that allows responding to various touch states.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Widget as "Widget"
    participant Callback as "Event Callback"
    
    User->>Widget: Touch Down
    Widget->>Widget: onTouchBegan()
    Widget->>Widget: setHighlighted(true)
    Widget->>Callback: TouchEventType::BEGAN
    
    User->>Widget: Touch Move
    Widget->>Widget: onTouchMoved()
    Widget->>Callback: TouchEventType::MOVED
    
    User->>Widget: Touch Release
    Widget->>Widget: onTouchEnded()
    Widget->>Widget: setHighlighted(false)
    Widget->>Callback: TouchEventType::ENDED
    
    User->>Widget: Touch Cancel
    Widget->>Widget: onTouchCancelled()
    Widget->>Widget: setHighlighted(false)
    Widget->>Callback: TouchEventType::CANCELED
```

Touch event handling can be added to any widget using a callback function:

```cpp
widget->addTouchEventListener([](Ref* sender, Widget::TouchEventType type) {
    switch (type) {
        case Widget::TouchEventType::BEGAN:
            // Touch began
            break;
        case Widget::TouchEventType::MOVED:
            // Touch moved
            break;
        case Widget::TouchEventType::ENDED:
            // Touch ended (successful click)
            break;
        case Widget::TouchEventType::CANCELED:
            // Touch canceled
            break;
    }
});
```

Sources: [cocos/ui/UIWidget.cpp:761-845](), [cocos/ui/UIWidget.h:88-94]()

## Layout Management

Cocos2d-x provides several layout types to organize UI components:

| Layout Type | Description | Use Case |
|-------------|-------------|----------|
| **Absolute** | Default layout where child positions are set explicitly | Custom, free-form layouts |
| **Vertical** | Children arranged from top to bottom | Menus, lists, forms |
| **Horizontal** | Children arranged from left to right | Toolbars, button groups |
| **Relative** | Children positioned relative to each other | Complex adaptive layouts |

Layout parameters can be assigned to widgets to control how they behave within a specific layout type:

```cpp
// For a widget inside a vertical layout
auto linearParam = LinearLayoutParameter::create();
linearParam->setGravity(LinearLayoutParameter::LinearGravity::CENTER_HORIZONTAL);
linearParam->setMargin(Margin(10, 5, 10, 5));  // left, top, right, bottom
widget->setLayoutParameter(linearParam);
```

Sources: [cocos/ui/UILayout.cpp:641-672](), [cocos/ui/UILayout.h:119-125]()

## Scale9 Sprites

Many UI components use Scale9Sprites, which divide an image into nine regions that scale differently, allowing components to resize while preserving their borders.

```mermaid
graph TD
    subgraph "Scale9Sprite Regions"
        TopLeft["Top\nLeft"]
        TopCenter["Top\nCenter"]
        TopRight["Top\nRight"]
        MiddleLeft["Middle\nLeft"]
        MiddleCenter["Middle\nCenter"]
        MiddleRight["Middle\nRight"]
        BottomLeft["Bottom\nLeft"]
        BottomCenter["Bottom\nCenter"]
        BottomRight["Bottom\nRight"]
        
        TopLeft --- TopCenter --- TopRight
        |            |            |
        MiddleLeft --- MiddleCenter --- MiddleRight
        |            |            |
        BottomLeft --- BottomCenter --- BottomRight
    end
```

The cap insets define where the image gets divided:

```cpp
// Enable Scale9 mode
button->setScale9Enabled(true);

// Set the cap insets (left, top, width, height)
button->setCapInsets(Rect(20, 20, 50, 50));

// Now the button can be resized while preserving borders
button->setContentSize(Size(200, 80));
```

Sources: [cocos/ui/UIScale9Sprite.cpp:131-606](), [cocos/ui/UIScale9Sprite.h:1-339]()

## Best Practices

1. **Use layouts for organization**: Nest layouts to create complex UI structures
2. **Handle different resolutions**: Use percentage positioning and appropriate content scaling
3. **Minimize UI nesting depth**: Deep hierarchies can impact performance
4. **Use consistent event handling**: Implement a standard approach to UI interactions
5. **Preload textures**: Load UI textures early to avoid delays when showing UI elements

Sources: [cocos/ui/UILayout.cpp:51-1011](), [cocos/ui/UIWidget.cpp:335-449]()

---

# Page: Layout and Containers

# Layout and Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/ui/UILayout.cpp
- cocos/ui/UILayout.h
- cocos/ui/UILayoutParameter.cpp
- cocos/ui/UILayoutParameter.h
- cocos/ui/UIListView.cpp
- cocos/ui/UIListView.h
- cocos/ui/UIPageView.cpp
- cocos/ui/UIPageView.h
- cocos/ui/UIPageViewIndicator.cpp
- cocos/ui/UIPageViewIndicator.h
- cocos/ui/UIScrollView.cpp
- cocos/ui/UIScrollView.h
- cocos/ui/UIScrollViewBar.cpp
- cocos/ui/UIScrollViewBar.h
- cocos/ui/UIWidget.cpp
- cocos/ui/UIWidget.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.h

</details>



This page documents the layout system and container widgets in Cocos2d-x UI framework. These components allow you to organize and arrange UI elements in a structured way, with support for scrolling, paging, and various layout algorithms. If you're looking for information about basic UI components, see [UI Components](#4.2).

## Overview of Layout and Container Classes

Cocos2d-x provides a hierarchical system of layout and container classes that build upon each other to provide increasingly specialized functionality:

```mermaid
classDiagram
    Widget <|-- Layout
    Layout <|-- ScrollView
    ScrollView <|-- ListView
    ListView <|-- PageView
    
    class Widget {
        +setContentSize()
        +setPosition()
        +addChild()
        +setTouchEnabled()
    }
    class Layout {
        +Type: ABSOLUTE, VERTICAL, HORIZONTAL, RELATIVE
        +ClippingType: STENCIL, SCISSOR
        +setBackGroundImage()
        +setLayoutType()
    }
    class ScrollView {
        +Direction: VERTICAL, HORIZONTAL, BOTH
        +setBounceEnabled()
        +setInertiaScrollEnabled()
        +scrollToTop(), scrollToBottom()
    }
    class ListView {
        +Gravity: LEFT, RIGHT, CENTER_HORIZONTAL, etc.
        +MagneticType: NONE, CENTER, BOTH_END, etc.
        +pushBackItem()
        +setItemsMargin()
    }
    class PageView {
        +addPage()
        +scrollToPage()
        +setIndicatorEnabled()
        +getCurrentPageIndex()
    }
```

Sources: [cocos/ui/UILayout.h:110-145](), [cocos/ui/UIScrollView.h:49-64](), [cocos/ui/UIListView.h:47-88](), [cocos/ui/UIPageView.h:46-68]()

## Layout

Layout is the base container class that provides functionality for arranging child widgets. It acts as the foundation for more specialized containers like ScrollView, ListView, and PageView.

### Layout Types

Layout supports four different arrangement types:

```mermaid
graph TD
    subgraph "Layout Types"
        A["ABSOLUTE<br>(Default)"] --> B["Child widgets positioned<br>by absolute coordinates"]
        C["VERTICAL"] --> D["Children arranged<br>vertically in sequence"]
        E["HORIZONTAL"] --> F["Children arranged<br>horizontally in sequence"]
        G["RELATIVE"] --> H["Children positioned<br>relative to each other"]
    end
```

Sources: [cocos/ui/UILayout.h:119-125](), [cocos/ui/UILayout.cpp:891-911]()

### Background Customization

Layout allows customizing the background with solid colors, gradients, or images:

- **BackGroundColorType**: NONE, SOLID, GRADIENT
- **setBackGroundImage()**: Set an image as background
- **setBackGroundImageScale9Enabled()**: Enable 9-slice scaling for background
- **setBackGroundColor()**: Set solid or gradient background colors

### Clipping Options

Layout supports two clipping mechanisms to prevent children from drawing outside its boundaries:

- **STENCIL**: Uses stencil buffer for complex shape clipping
- **SCISSOR**: Uses scissor test for rectangular clipping (more efficient)

Example of enabling clipping:

```cpp
layout->setClippingEnabled(true);
layout->setClippingType(Layout::ClippingType::SCISSOR);
```

Sources: [cocos/ui/UILayout.h:129-134](), [cocos/ui/UILayout.cpp:411-457]()

## ScrollView

ScrollView extends Layout to allow scrolling of content that is larger than the visible area. It's the foundation for more complex components like ListView and PageView.

```mermaid
graph TD
    subgraph "ScrollView Components"
        A["ScrollView"]
        B["Inner Container"]
        C["Scroll Bars"]
        D["Touch Processing"]
        
        A --- B
        A --- C
        A --- D
        
        B --- E["Holds all child widgets"]
        C --- F["Visual feedback for scrolling"]
        D --- G["Handles inertia, bounce, auto-scroll"]
    end
```

Sources: [cocos/ui/UIScrollView.h:49-64](), [cocos/ui/UIScrollView.cpp:53-88]()

### Scrolling Directions

ScrollView supports three scrolling directions:

- **VERTICAL**: Content can scroll up and down
- **HORIZONTAL**: Content can scroll left and right
- **BOTH**: Content can scroll in all directions

```cpp
scrollView->setDirection(ScrollView::Direction::VERTICAL);
```

### Key Features

- **Bounce Effect**: Content can bounce when reaching boundaries
- **Inertia Scrolling**: Content continues scrolling with momentum after release
- **Auto Scrolling**: Programmatically scroll to specific positions
- **Scrollbars**: Visual indicators for scroll position

```cpp
// Configure scrolling behavior
scrollView->setBounceEnabled(true);
scrollView->setInertiaScrollEnabled(true);
scrollView->setScrollBarEnabled(true);

// Programmatic scrolling methods
scrollView->scrollToTop(0.5f, true);  // Scroll to top in 0.5 seconds with easing
scrollView->scrollToBottom(0.5f, true);
scrollView->scrollToLeft(0.5f, true);
scrollView->scrollToRight(0.5f, true);
```

Sources: [cocos/ui/UIScrollView.cpp:366-373](), [cocos/ui/UIScrollView.cpp:722-783]()

### Inner Container

ScrollView uses an inner container (Layout) to hold all its child elements. The inner container's size determines the scrollable area:

```cpp
// Set the size of the scrollable area
scrollView->setInnerContainerSize(Size(1000, 1000));

// Add children to the inner container
scrollView->addChild(myWidget);  // This adds to the inner container
```

Sources: [cocos/ui/UIScrollView.cpp:181-217](), [cocos/ui/UIScrollView.cpp:262-282]()

### Scroll Events

ScrollView provides a comprehensive event system for tracking scrolling actions:

```mermaid
graph TD
    subgraph "ScrollView Events"
        A["SCROLLING_BEGAN"] --- B["Scrolling starts"]
        C["SCROLLING"] --- D["Scrolling in progress"]
        E["SCROLLING_ENDED"] --- F["Scrolling ends"]
        G["BOUNCE_TOP/BOTTOM/LEFT/RIGHT"] --- H["Bouncing at boundary"]
        I["CONTAINER_MOVED"] --- J["Inner container position changed"]
        K["AUTOSCROLL_ENDED"] --- L["Auto-scrolling completed"]
    end
```

Sources: [cocos/ui/UIScrollView.h:68-84](), [cocos/ui/UIScrollView.cpp:1153-1180]()

## ListView

ListView extends ScrollView to provide a specialized container for displaying a list of items. It adds features for item management, alignment, and magnetic scrolling.

```mermaid
graph TD
    subgraph "ListView Structure"
        A["ListView"]
        B["Items Management"]
        C["Item Alignment (Gravity)"]
        D["Magnetic Scrolling"]
        E["Margins & Padding"]
        
        A --- B
        A --- C
        A --- D
        A --- E
        
        B --- B1["Add/Remove/Insert Items"]
        C --- C1["LEFT, RIGHT, CENTER_HORIZONTAL,<br>TOP, BOTTOM, CENTER_VERTICAL"]
        D --- D1["Snap items to view center<br>or boundaries"]
        E --- E1["Space between items and<br>container edges"]
    end
```

Sources: [cocos/ui/UIListView.h:47-88](), [cocos/ui/UIListView.cpp:37-51]()

### Item Management

ListView provides methods to add, insert, and remove items:

```cpp
// Set an item model (template)
listView->setItemModel(myItemTemplate);

// Add items
listView->pushBackDefaultItem();  // Clone from template
listView->pushBackCustomItem(myCustomItem);  // Add custom widget

// Insert items
listView->insertDefaultItem(2);  // Insert at index 2
listView->insertCustomItem(myCustomItem, 2);

// Remove items
listView->removeItem(2);  // Remove item at index 2
listView->removeLastItem();
listView->removeAllItems();
```

Sources: [cocos/ui/UIListView.cpp:83-93](), [cocos/ui/UIListView.cpp:244-371]()

### Gravity and Alignment

ListView uses "gravity" to control how items are aligned within the container:

```mermaid
graph TD
    subgraph "Vertical ListView Gravity"
        A["LEFT"] --- A1["Items aligned to left side"]
        B["RIGHT"] --- B1["Items aligned to right side"]
        C["CENTER_HORIZONTAL"] --- C1["Items centered horizontally"]
    end
    
    subgraph "Horizontal ListView Gravity"
        D["TOP"] --- D1["Items aligned to top"]
        E["BOTTOM"] --- E1["Items aligned to bottom"]
        F["CENTER_VERTICAL"] --- F1["Items centered vertically"]
    end
```

Sources: [cocos/ui/UIListView.h:55-63](), [cocos/ui/UIListView.cpp:149-195]()

### Magnetic Scrolling

ListView supports "magnetic" scrolling, which automatically aligns items to specific positions when scrolling ends:

- **NONE**: No automatic alignment
- **CENTER**: Aligns items to the center of the visible area
- **BOTH_END**: Aligns items to the start or end of the visible area
- **LEFT/RIGHT/TOP/BOTTOM**: Aligns items to the specified edge

Sources: [cocos/ui/UIListView.h:79-88](), [cocos/ui/UIListView.cpp:416-421]()

### Margins and Padding

ListView allows configuring the space between items and the container edges:

```cpp
// Set margins between items
listView->setItemsMargin(10);

// Set padding around all edges
listView->setPadding(left, top, right, bottom);

// Set individual paddings
listView->setLeftPadding(10);
listView->setTopPadding(10);
listView->setRightPadding(10);
listView->setBottomPadding(10);
```

Sources: [cocos/ui/UIListView.cpp:438-463](), [cocos/ui/UIListView.cpp:117-143]()

## PageView

PageView extends ListView to provide page-based navigation where users can flip between full-page items. It's ideal for implementing page-turning interfaces like tutorials or tabbed content.

```mermaid
graph TD
    subgraph "PageView Components"
        A["PageView"]
        B["Pages (Full-Screen Items)"]
        C["Page Indicator"]
        D["Touch Handling"]
        E["Navigation Methods"]
        
        A --- B
        A --- C
        A --- D
        A --- E
        
        B --- B1["Add/Remove/Insert Pages"]
        C --- C1["Visual indicator showing<br>current page and total pages"]
        D --- D1["Page turning with<br>touch or swipe"]
        E --- E1["scrollToPage(), setCurrentPageIndex()"]
    end
```

Sources: [cocos/ui/UIPageView.h:46-68](), [cocos/ui/UIPageView.cpp:35-44]()

### Page Management

PageView provides methods to add, insert, and remove pages:

```cpp
// Add pages
pageView->addPage(page1);

// Insert pages
pageView->insertPage(page2, 1);  // Insert at index 1

// Remove pages
pageView->removePage(page2);
pageView->removePageAtIndex(1);
pageView->removeAllPages();
```

Sources: [cocos/ui/UIPageView.cpp:110-133]()

### Page Navigation

PageView offers methods to navigate between pages:

```cpp
// Get current page index
ssize_t currentIndex = pageView->getCurrentPageIndex();

// Navigate to specific page
pageView->setCurrentPageIndex(2);  // Jump to page immediately
pageView->scrollToPage(2);  // Scroll to page with animation
pageView->scrollToPage(2, 0.5f);  // Scroll with custom duration (0.5 seconds)
```

Sources: [cocos/ui/UIPageView.cpp:134-173]()

### Page Indicator

PageView can display a page indicator showing the current page and total number of pages:

```cpp
// Enable/disable page indicator
pageView->setIndicatorEnabled(true);

// Customize indicator position
pageView->setIndicatorPositionAsAnchorPoint(Vec2(0.5f, 0.1f));  // Center bottom

// Customize indicator appearance
pageView->setIndicatorSpaceBetweenIndexNodes(10);  // Space between dots
pageView->setIndicatorSelectedIndexColor(Color3B(255, 0, 0));  // Selected dot color
pageView->setIndicatorIndexNodesColor(Color3B(128, 128, 128));  // Unselected dots color
```

Sources: [cocos/ui/UIPageView.cpp:331-357](), [cocos/ui/UIPageView.cpp:380-414]()

### Page Turning Events

PageView provides events to track page turning:

```cpp
// Register a callback for page turning events
pageView->addEventListener([](Ref* sender, PageView::EventType type) {
    if (type == PageView::EventType::TURNING) {
        PageView* pageView = dynamic_cast<PageView*>(sender);
        CCLOG("Turned to page %d", pageView->getCurrentPageIndex());
    }
});
```

Sources: [cocos/ui/UIPageView.cpp:278-301]()

## Common Usage Patterns

Here are some typical ways to use these containers together:

### Scrollable Menu with Sections

```mermaid
graph TD
    A["ScrollView (vertical)"] --> B["Layout (section 1)"]
    A --> C["Layout (section 2)"]
    A --> D["Layout (section 3)"]
    
    B --> B1["Button 1"]
    B --> B2["Button 2"]
    
    C --> C1["ListView (horizontal)"]
    
    D --> D1["Text Info"]
    
    C1 --> C11["Item 1"]
    C1 --> C12["Item 2"]
    C1 --> C13["Item 3"]
```

### Tabbed Interface with PageView

```mermaid
graph TD
    A["Layout (main)"] --> B["Tab Bar (horizontal Layout)"]
    A --> C["PageView (content area)"]
    
    B --> B1["Tab 1 Button"]
    B --> B2["Tab 2 Button"]
    B --> B3["Tab 3 Button"]
    
    C --> C1["Page 1 Content"]
    C --> C2["Page 2 Content"]
    C --> C3["Page 3 Content"]
    
    B1 -.-> |"click scrolls to"| C1
    B2 -.-> |"click scrolls to"| C2
    B3 -.-> |"click scrolls to"| C3
```

## Performance Considerations

When working with these containers, keep the following performance tips in mind:

1. **Clipping**: Scissor clipping is more efficient than stencil clipping for rectangular areas
2. **Child Count**: Minimize the number of children in ScrollView and ListView
3. **Inner Container Size**: Set inner container size explicitly for better performance
4. **Nested Containers**: Avoid deeply nested containers as they can impact performance

Sources: [cocos/ui/UILayout.cpp:217-249](), [cocos/ui/UIScrollView.cpp:336-349]()

## Conclusion

The layout and container classes in Cocos2d-x provide a flexible system for organizing UI elements. By understanding how Layout, ScrollView, ListView, and PageView work together, you can create complex UI arrangements while maintaining clean code structure. Each container builds upon the capabilities of its parent class, offering specialized functionality for different UI needs.

---

# Page: Scripting Interfaces

# Scripting Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.hpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_backend_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_backend_auto.hpp
- cocos/scripting/lua-bindings/manual/3d/lua_cocos2dx_3d_manual.cpp
- cocos/scripting/lua-bindings/manual/CCLuaBridge.cpp
- cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp
- cocos/scripting/lua-bindings/manual/LuaBasicConversions.cpp
- cocos/scripting/lua-bindings/manual/LuaBasicConversions.h
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_deprecated.cpp
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_manual.cpp
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_physics_manual.cpp
- cocos/scripting/lua-bindings/manual/cocostudio/lua_cocos2dx_coco_studio_manual.cpp
- cocos/scripting/lua-bindings/manual/extension/lua_cocos2dx_extension_manual.cpp
- cocos/scripting/lua-bindings/manual/navmesh/lua_cocos2dx_navmesh_conversions.cpp
- cocos/scripting/lua-bindings/manual/network/Lua_web_socket.cpp
- cocos/scripting/lua-bindings/manual/network/Lua_web_socket.h
- cocos/scripting/lua-bindings/manual/network/lua_cocos2dx_network_manual.cpp
- cocos/scripting/lua-bindings/manual/network/lua_downloader.cpp
- cocos/scripting/lua-bindings/manual/network/lua_downloader.h
- cocos/scripting/lua-bindings/manual/network/lua_extensions.h
- cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.cpp
- cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.h
- cocos/scripting/lua-bindings/manual/physics3d/lua_cocos2dx_physics3d_manual.cpp
- cocos/scripting/lua-bindings/manual/spine/LuaSkeletonAnimation.cpp
- cocos/scripting/lua-bindings/manual/spine/LuaSkeletonAnimation.h
- cocos/scripting/lua-bindings/manual/spine/lua_cocos2dx_spine_manual.cpp
- cocos/scripting/lua-bindings/manual/ui/lua_cocos2dx_ui_manual.cpp
- cocos/scripting/lua-bindings/script/cocos2d/Cocos2d.lua
- cocos/scripting/lua-bindings/script/cocos2d/Cocos2dConstants.lua
- cocos/scripting/lua-bindings/script/spine/SpineConstants.lua
- tests/cpp-tests/Classes/Scene3DTest/Scene3DTest.cpp
- tests/cpp-tests/Resources/ActionTimeline/DemoPlayer_skeleton.json
- tests/lua-tests/project/Classes/lua_test_bindings.cpp
- tests/lua-tests/src/Camera3DTest/Camera3DTest.lua
- tests/lua-tests/src/NavMeshTest/NavMeshTest.lua
- tests/lua-tests/src/Physics3DTest/Physics3DTest.lua
- tests/lua-tests/src/Scene3DTest/Scene3DTest.lua
- tests/lua-tests/src/SpineTest/SpineTest.lua
- tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua
- tests/lua-tests/src/TerrainTest/TerrainTest.lua
- tests/lua-tests/src/mainMenu.lua
- tests/lua-tests/src/testResource.lua
- tools/tolua/cocos2dx.ini
- tools/tolua/cocos2dx_3d.ini
- tools/tolua/cocos2dx_backend.ini
- tools/tolua/cocos2dx_controller.ini
- tools/tolua/cocos2dx_extension.ini
- tools/tolua/cocos2dx_physics.ini
- tools/tolua/cocos2dx_spine.ini
- tools/tolua/cocos2dx_studio.ini
- tools/tolua/cocos2dx_ui.ini

</details>



The Scripting Interfaces in Cocos2d-x enable developers to write games using Lua or JavaScript instead of C++. This system provides bindings between the engine's C++ core and scripting languages, allowing access to engine features through higher-level languages while maintaining performance.

For detailed information about specific language implementations, see [Lua Bindings](#5.1) or [JavaScript Bindings](#5.2).

## Architecture Overview

The scripting support in Cocos2d-x follows a binding architecture where C++ classes and functions are exposed to scripting languages through a combination of auto-generated and manually written binding code.

```mermaid
graph TD
    subgraph Engine["Core Engine Components"]
        Director["Director"]
        Scene["Scene Graph"]
        Renderer["Renderer"]
        UI["UI System"]
    end
    
    subgraph BindingSystem["Binding System"]
        BindingGen["Binding Generator"]
        Config["Configuration Files"]
        AutoBindings["Auto-Generated Bindings"]
        ManualBindings["Manual Bindings"]
        TypeConversion["Type Conversion System"]
    end
    
    subgraph ScriptRuntime["Script Runtimes"]
        LuaEngine["LuaEngine"]
        JSEngine["JSBindings"]
    end
    
    Config --> BindingGen
    BindingGen --> AutoBindings
    AutoBindings --> LuaEngine
    AutoBindings --> JSEngine
    ManualBindings --> LuaEngine
    ManualBindings --> JSEngine
    
    LuaEngine --> TypeConversion
    JSEngine --> TypeConversion
    
    TypeConversion --> Engine
```

Sources: 
- [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp]()
- [cocos/scripting/lua-bindings/manual/LuaBasicConversions.h]()
- [tools/tolua/cocos2dx.ini]()

## Binding Generation System

Cocos2d-x uses a tool-based approach to generate bindings automatically from C++ code. This reduces the manual work required to expose engine functionality to scripting languages.

### Configuration Files

Binding generation is controlled by configuration files (`*.ini`) that specify which C++ classes and methods to expose:

```mermaid
graph LR
    subgraph Configuration
        Headers["C++ Headers"]
        Classes["Classes to Bind"]
        Skip["Methods to Skip"]
        Rename["Name Mappings"]
    end
    
    subgraph Generator
        ToLua["tolua Tool"]
        Templates["Binding Templates"]
    end
    
    subgraph Output
        AutoCpp["*_auto.cpp Files"]
        AutoH["*_auto.hpp Files"]
    end
    
    Headers --> ToLua
    Classes --> ToLua
    Skip --> ToLua
    Rename --> ToLua
    Templates --> ToLua
    
    ToLua --> AutoCpp
    ToLua --> AutoH
```

Example configuration from `cocos2dx.ini`:

```ini
# Target namespace in script
target_namespace = cc

# Headers to parse
headers = %(cocosdir)s/cocos/cocos2d.h %(cocosdir)s/cocos/2d/CCProtectedNode.h

# Classes to generate bindings for
classes = Sprite.* Scene Node.* Director Layer.* Menu.*

# Methods to skip
skip = Node::[setGLServerState description getUserObject]
```

Sources:
- [tools/tolua/cocos2dx.ini]()
- [tools/tolua/cocos2dx_3d.ini]()
- [tools/tolua/cocos2dx_ui.ini]()

### Generated Binding Code

The binding generator produces C++ files that register classes with the scripting engine:

| File | Purpose |
|------|---------|
| `lua_cocos2dx_auto.cpp/hpp` | Core engine bindings for Lua |
| `lua_cocos2dx_3d_auto.cpp/hpp` | 3D system bindings for Lua |
| `lua_cocos2dx_ui_auto.cpp/hpp` | UI system bindings for Lua |
| `lua_cocos2dx_physics_auto.cpp/hpp` | Physics system bindings for Lua |

Each file contains registration functions like this:

```cpp
int lua_register_cocos2dx_Sprite(lua_State* tolua_S)
{
    tolua_usertype(tolua_S, "cc.Sprite");
    tolua_cclass(tolua_S, "Sprite", "cc.Sprite", "cc.Node", nullptr);

    tolua_beginmodule(tolua_S, "Sprite");
        tolua_function(tolua_S, "create", lua_cocos2dx_Sprite_create);
        tolua_function(tolua_S, "setTexture", lua_cocos2dx_Sprite_setTexture);
        // More methods...
    tolua_endmodule(tolua_S);
    
    // Type registration for casting
    g_luaType[typeid(cocos2d::Sprite).name()] = "cc.Sprite";
    
    return 1;
}
```

Sources:
- [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp]()
- [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp]()

## Type Conversion System

A critical component of the scripting interfaces is the type conversion system that translates between C++ and script types:

```mermaid
flowchart LR
    subgraph LuaTypes["Lua Types"]
        LuaNumber["Number"]
        LuaString["String"]
        LuaTable["Table"]
        LuaFunction["Function"]
        LuaUserdata["Userdata"]
    end
    
    subgraph CppTypes["C++ Types"]
        Number["int/float/double"]
        String["std::string"]
        Vector["Vec2/Vec3/Vec4"]
        Object["Cocos2d Objects"]
        Callback["Callbacks"]
    end
    
    LuaNumber <--"luaval_to_number()"--> Number
    LuaString <--"luaval_to_std_string()"--> String
    LuaTable <--"luaval_to_vec3()"--> Vector
    LuaUserdata <--"object_to_luaval()"--> Object
    LuaFunction <--"ScriptHandlerMgr"--> Callback
```

Key conversion functions include:

| Function | Purpose |
|----------|---------|
| `luaval_to_int32(L, idx, &outValue)` | Convert Lua number to C++ int |
| `luaval_to_vec3(L, idx, &outValue)` | Convert Lua table to Vec3 |
| `luaval_to_std_string(L, idx, &outValue)` | Convert Lua string to std::string |
| `object_to_luaval<T>(L, className, object)` | Convert C++ object to Lua userdata |

Sources:
- [cocos/scripting/lua-bindings/manual/LuaBasicConversions.h]()
- [cocos/scripting/lua-bindings/manual/LuaBasicConversions.cpp]()

## Lua Runtime Integration

The Lua runtime integration is handled by the `LuaEngine` class:

```mermaid
classDiagram
    class LuaEngine {
        -lua_State* _state
        -int _callFromLua()
        +executeString(code)
        +executeScriptFile(filename)
        +executeFunction(handler)
        +getLuaStack()
    }
    
    class LuaStack {
        -lua_State* _state
        +pushInt(number)
        +pushString(str)
        +pushObject(obj, type)
        +executeFunctionByHandler(handler)
    }
    
    class ScriptHandlerMgr {
        +addObjectHandler(obj, handler, type)
        +removeObjectHandler(obj, type)
        +getObjectHandler(obj, type)
    }
    
    LuaEngine --> LuaStack
    LuaEngine --> ScriptHandlerMgr
```

The `LuaEngine` provides:
- Script execution (files and strings)
- Function calling between C++ and Lua
- Error handling
- Integration with the engine's event system

Sources:
- [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp]()

## Manual Bindings

While most bindings are auto-generated, some functionality requires manual bindings for:
- Complex parameter handling
- Overloaded method resolution
- Custom object lifecycle management
- Performance-critical operations

Manual bindings are implemented in files like:
- `lua_cocos2dx_manual.cpp` - Core manual bindings
- `lua_cocos2dx_3d_manual.cpp` - 3D system manual bindings
- `lua_cocos2dx_ui_manual.cpp` - UI system manual bindings

For example, this manual binding for `MenuItemImage`:

```cpp
static int tolua_cocos2d_MenuItemImage_create(lua_State* tolua_S)
{
    // Parses arguments and handles different create() overloads
    if (argc == 0)
    {
        MenuItemImage* tolua_ret = MenuItemImage::create();
        object_to_luaval(tolua_S, "cc.MenuItemImage", tolua_ret);
        return 1;
    }
    else if (argc == 2) // normalImage, selectedImage
    {
        // Handle two-parameter version
    }
    // ...
}
```

Sources:
- [cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_manual.cpp]()
- [cocos/scripting/lua-bindings/manual/3d/lua_cocos2dx_3d_manual.cpp]()

## JavaScript Bindings

Similar to Lua bindings, JavaScript bindings expose Cocos2d-x functionality to JavaScript. The architecture follows similar principles but uses different implementation details specific to JavaScript.

JavaScript bindings include:
- JS binding registration system
- Type conversion between JS and C++
- Script callback management
- Integration with the JavaScript runtime

Sources:
- [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:50-60]()

## Using the Scripting Interfaces

From a developer's perspective, the scripting interfaces allow writing Cocos2d-x games in Lua or JavaScript with a similar API to the C++ version:

### Lua Example:

```lua
-- Create a sprite
local sprite = cc.Sprite:create("sprite.png")
sprite:setPosition(cc.p(100, 100))
self:addChild(sprite)

-- Register a touch event
local function onTouch(touch, event)
    sprite:setPosition(touch:getLocation())
    return true
end

local listener = cc.EventListenerTouchOneByOne:create()
listener:registerScriptHandler(onTouch, cc.Handler.EVENT_TOUCH_BEGAN)
self:getEventDispatcher():addEventListenerWithSceneGraphPriority(listener, sprite)
```

### Key Concepts for Developers

When using the scripting interfaces:

1. **Namespace**: Most Cocos2d-x classes are available under the `cc` namespace in scripts
2. **Callbacks**: Register script functions for events using the appropriate registration methods
3. **Memory Management**: Object lifecycle is usually managed automatically
4. **Type Conversion**: Complex types like vectors are represented as tables in Lua

Sources:
- [tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua]()
- [tests/lua-tests/src/Scene3DTest/Scene3DTest.lua]()

## Creating Custom Bindings

Game developers can create custom bindings for their own C++ classes:

1. **Using the Binding Generator**:
   - Create a configuration file based on existing examples
   - Add your headers and classes to the configuration
   - Run the binding generator tool
   - Register the generated bindings

2. **Writing Manual Bindings**:
   - Create binding functions following the patterns in existing manual bindings
   - Implement type conversions for your custom types
   - Register your bindings with the script engine

Sources:
- [tools/tolua/cocos2dx.ini]()
- [tests/lua-tests/project/Classes/lua_test_bindings.cpp]()

## Performance Considerations

When using scripting interfaces:

- **Complex Calculations**: Performance-critical code should remain in C++
- **Memory Management**: Be aware of object ownership between languages
- **Hot Reloading**: Scripts can be reloaded during development for faster iteration
- **Binding Overhead**: There's a small overhead for crossing the language boundary

Sources:
- [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp:150-200]()

## Conclusion

Cocos2d-x's scripting interfaces provide a powerful way to leverage the engine's capabilities using Lua or JavaScript. The binding system automatically exposes most engine functionality, while manual bindings handle special cases. This approach gives developers the flexibility to write games in higher-level languages while maintaining access to the full feature set of the engine.

---

# Page: Lua Bindings

# Lua Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.hpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_ui_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_ui_auto.hpp

</details>



## Overview

Lua Bindings in Cocos2d-x provide the mechanism for accessing and controlling the C++ engine through Lua scripts. This system enables developers to write game logic in Lua while leveraging the performance and features of the C++ core. This page explains the architecture, implementation, and usage of the Lua Bindings system.

For information about JavaScript Bindings, see [JavaScript Bindings](#5.2).

## Architecture

The Lua Bindings system bridges the gap between Lua scripts and the Cocos2d-x C++ engine through a layer of binding code. This binding code is primarily auto-generated and handles the translation of data types and function calls between the two languages.

```mermaid
flowchart TB
    subgraph "Lua Runtime"
        LuaScript["Lua Scripts"]
        LuaEngine["Lua Engine"]
    end
    
    subgraph "Bindings Layer"
        AutoBindings["Auto-generated Bindings"]
        ManualBindings["Manual Bindings"]
        LuaConversions["Type Conversions"]
    end
    
    subgraph "Cocos2d-x Engine"
        CoreEngine["Core Engine\n(Director, Scene Graph)"]
        Rendering["Rendering System"]
        Physics["Physics System"]
        UI["UI System"]
    end
    
    LuaScript --> LuaEngine
    LuaEngine --> AutoBindings
    LuaEngine --> ManualBindings
    
    AutoBindings --> LuaConversions
    ManualBindings --> LuaConversions
    
    LuaConversions --> CoreEngine
    LuaConversions --> Rendering
    LuaConversions --> Physics
    LuaConversions --> UI
```

**Architecture of Lua Bindings in Cocos2d-x**

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:1-12](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp:1-14]()

## Binding System Components

The Lua Bindings system consists of several key components that work together to expose the C++ API to Lua:

```mermaid
classDiagram
    class "LuaEngine" {
        +getLuaStack()
        +executeString()
        +executeScriptFile()
    }
    
    class "LuaStack" {
        +pushInt()
        +pushFloat()
        +pushString()
        +pushObject()
        +luaval_to_object()
        +object_to_luaval()
    }
    
    class "tolua++" {
        +tolua_open()
        +tolua_module()
        +tolua_beginmodule()
        +tolua_function()
        +tolua_endmodule()
    }
    
    class "AutoBindings" {
        +register_all_cocos2dx()
        +register_all_cocos2dx_ui()
        +register_all_cocos2dx_3d()
    }
    
    class "ClassBindings" {
        +lua_register_cocos2dx_Ref()
        +lua_register_cocos2dx_Console()
        +lua_register_cocos2dx_EventListener()
    }
    
    LuaEngine --> LuaStack
    LuaStack --> tolua++
    AutoBindings --> ClassBindings
    ClassBindings --> tolua++
```

**Components of the Lua Binding System**

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:158-172](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:574-593](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:792-806]()

## Auto-Generated Bindings

Most of the binding code is automatically generated, which ensures consistency and reduces maintenance effort. The auto-generated binding files follow a consistent pattern.

### Binding Process

```mermaid
flowchart LR
    subgraph "Auto Binding Generation"
        direction TB
        CPPAPI["C++ API Headers"] --> BindingGenerator["Binding Generator Tool"]
        BindingGenerator --> AutoCPP["lua_cocos2dx_auto.cpp"]
        BindingGenerator --> AutoHPP["lua_cocos2dx_auto.hpp"]
    end
    
    subgraph "Registration" 
        direction TB
        AutoCPP --> RegisterFunc["register_all_cocos2dx()"]
        RegisterFunc --> ClassReg["Class Registration Functions\nlua_register_cocos2dx_XXX()"]
    end
    
    subgraph "Runtime Execution"
        direction TB
        LuaCode["Lua Code\ne.g., cc.Director:getInstance()"] --> LookupTable["Lua Type Lookup Table"]
        LookupTable --> BindingFunc["Binding Function\ne.g., lua_cocos2dx_Director_getInstance()"]
        BindingFunc --> CPPCall["C++ Function Call\nDirector::getInstance()"]
        CPPCall --> ReturnConversion["Result Conversion\nC++ to Lua"]
        ReturnConversion --> LuaReturn["Return Value to Lua"]
    end
```

**Lua Binding Generation and Execution Process**

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:11-57](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:158-172]()

### Class Registration

Each C++ class is registered into the Lua environment through a registration function. For example, the `Ref` class is registered as follows:

```
int lua_register_cocos2dx_Ref(lua_State* tolua_S)
{
    tolua_usertype(tolua_S,"cc.Ref");
    tolua_cclass(tolua_S,"Ref","cc.Ref","",nullptr);

    tolua_beginmodule(tolua_S,"Ref");
        tolua_function(tolua_S,"release",lua_cocos2dx_Ref_release);
        tolua_function(tolua_S,"retain",lua_cocos2dx_Ref_retain);
        tolua_function(tolua_S,"getReferenceCount",lua_cocos2dx_Ref_getReferenceCount);
    tolua_endmodule(tolua_S);
    std::string typeName = typeid(cocos2d::Ref).name();
    g_luaType[typeName] = "cc.Ref";
    g_typeCast["Ref"] = "cc.Ref";
    return 1;
}
```

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:158-172]()

### Method Binding

For each C++ method, a corresponding binding function is generated that:
1. Extracts arguments from the Lua stack
2. Converts them to C++ types
3. Calls the C++ method
4. Converts the result back to Lua
5. Pushes the result onto the Lua stack

```
int lua_cocos2dx_Ref_getReferenceCount(lua_State* tolua_S)
{
    int argc = 0;
    cocos2d::Ref* cobj = nullptr;
    bool ok  = true;

#if COCOS2D_DEBUG >= 1
    tolua_Error tolua_err;
#endif

#if COCOS2D_DEBUG >= 1
    if (!tolua_isusertype(tolua_S,1,"cc.Ref",0,&tolua_err)) goto tolua_lerror;
#endif

    cobj = (cocos2d::Ref*)tolua_tousertype(tolua_S,1,0);

#if COCOS2D_DEBUG >= 1
    if (!cobj) 
    {
        tolua_error(tolua_S,"invalid 'cobj' in function 'lua_cocos2dx_Ref_getReferenceCount'", nullptr);
        return 0;
    }
#endif

    argc = lua_gettop(tolua_S)-1;
    if (argc == 0) 
    {
        if(!ok)
        {
            tolua_error(tolua_S,"invalid arguments in function 'lua_cocos2dx_Ref_getReferenceCount'", nullptr);
            return 0;
        }
        unsigned int ret = cobj->getReferenceCount();
        tolua_pushnumber(tolua_S,(lua_Number)ret);
        return 1;
    }
    luaL_error(tolua_S, "%s has wrong number of arguments: %d, was expecting %d \n", "cc.Ref:getReferenceCount",argc, 0);
    return 0;

#if COCOS2D_DEBUG >= 1
    tolua_lerror:
    tolua_error(tolua_S,"#ferror in function 'lua_cocos2dx_Ref_getReferenceCount'.",&tolua_err);
#endif

    return 0;
}
```

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:105-151]()

## Type Conversion System

A critical part of the Lua bindings is the type conversion system that translates between Lua values and C++ types.

### Core Type Conversions

The Lua Bindings include conversions for:

| C++ Type | Lua Type | Conversion Functions |
|----------|----------|---------------------|
| bool | boolean | `luaval_to_boolean`, `tolua_pushboolean` |
| int | number | `luaval_to_int32`, `tolua_pushnumber` |
| float/double | number | `luaval_to_number`, `tolua_pushnumber` |
| std::string | string | `luaval_to_std_string`, `lua_pushlstring` |
| cocos2d::Vec2 | table | `luaval_to_vec2`, `vec2_to_luaval` |
| cocos2d::Size | table | `luaval_to_size`, `size_to_luaval` |
| cocos2d::Rect | table | `luaval_to_rect`, `rect_to_luaval` |
| C++ Object | userdata | `luaval_to_object`, `object_to_luaval` |

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:138-140](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:725-727]()

### Object Handling

For C++ objects, the bindings maintain two global lookup tables:
- `g_luaType`: Maps C++ type names to Lua class names
- `g_typeCast`: Maps class names to their Lua representation

```mermaid
flowchart LR
    subgraph "C++ Type Registry"
        g_luaType["g_luaType Map\nC++ typeid → Lua classname"]
        g_typeCast["g_typeCast Map\nClass name → Lua classname"]
    end
    
    subgraph "C++ → Lua"
        CPPObj["C++ Object"] --> GetTypeId["Get typeid name"]
        GetTypeId --> LookupType["Lookup in g_luaType"]
        LookupType --> CreateUserdata["Create Lua userdata"]
        CreateUserdata --> PushObject["Push to Lua stack"]
    end
    
    subgraph "Lua → C++"
        LuaObj["Lua userdata"] --> CheckType["Check usertype"]
        CheckType --> ExtractPtr["Extract C++ pointer"]
        ExtractPtr --> UseCPPObj["Use C++ object"]
    end
```

**Object Conversion Between C++ and Lua**

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:168-170](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:589-591](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:803-805]()

## Subsystem Bindings

Cocos2d-x provides bindings for various subsystems, each with its dedicated auto-generated files:

| Subsystem | Binding Files | Description |
|-----------|---------------|-------------|
| Core Engine | lua_cocos2dx_auto.cpp/hpp | Basic classes like Director, Node, Scene |
| UI System | lua_cocos2dx_ui_auto.cpp/hpp | UI widgets like Button, Layout, ScrollView |
| 3D System | lua_cocos2dx_3d_auto.cpp/hpp | 3D features like Animation3D, Sprite3D |
| Physics | lua_cocos2dx_physics_auto.cpp/hpp | Physics engine integration |
| Audio | lua_cocos2dx_audioengine_auto.cpp/hpp | Audio playback and effects |

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp:13](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_ui_auto.hpp:13](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.hpp:13]()

## Using Lua with Cocos2d-x

### Namespace Convention

In Lua, Cocos2d-x classes are organized under namespaces:

- `cc`: Core engine classes (e.g., `cc.Director`, `cc.Node`)
- `ccui`: UI classes (e.g., `ccui.Button`, `ccui.Layout`)
- `ccb`: Backend classes (e.g., `ccb.ShaderCache`)

```mermaid
graph TD
    subgraph "Lua Namespaces"
        cc["cc Namespace"]
        ccui["ccui Namespace"]
        ccb["ccb Namespace"]
    end
    
    subgraph "Core Classes"
        cc --> Director["cc.Director"]
        cc --> Node["cc.Node"]
        cc --> Scene["cc.Scene"]
        cc --> Sprite["cc.Sprite"]
        cc --> Action["cc.Action"]
    end
    
    subgraph "UI Classes"
        ccui --> Widget["ccui.Widget"]
        ccui --> Button["ccui.Button"]
        ccui --> Layout["ccui.Layout"]
        ccui --> ScrollView["ccui.ScrollView"]
    end
    
    subgraph "Backend Classes"
        ccb --> ShaderCache["ccb.ShaderCache"]
        ccb --> ProgramState["ccb.ProgramState"]
        ccb --> TextureBackend["ccb.TextureBackend"]
    end
```

**Lua Namespace Organization**

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:160](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_ui_auto.cpp:276-277](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:1061-1062]()

### Class Registration

When a Lua script is first executed, the Cocos2d-x engine registers all available C++ classes with the Lua environment through `register_all_cocos2dx()` and similar functions. This makes all engine functionality accessible from Lua.

### Memory Management

The Lua bindings system integrates with Cocos2d-x's reference counting mechanism:

1. C++ objects created in Lua are properly reference-counted
2. The `retain()` and `release()` methods are bound to Lua
3. The Lua garbage collector works with C++ objects through finalization methods

```
int lua_cocos2dx_Ref_retain(lua_State* tolua_S)
{
    // ... (parameter checking code)
    cobj->retain();
    lua_settop(tolua_S, 1);
    return 1;
}

int lua_cocos2dx_Ref_release(lua_State* tolua_S)
{
    // ... (parameter checking code)
    cobj->release();
    lua_settop(tolua_S, 1);
    return 1;
}
```

Sources: [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:11-57](), [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:58-104]()

## Performance Considerations

### Overhead of Bindings

While Lua Bindings offer convenience, they introduce some overhead:

1. **Type conversion costs**: Converting between Lua and C++ types takes time
2. **Function call overhead**: Each Lua → C++ call involves stack manipulation and parameter checking
3. **Debug checks**: Error checking code in the bindings (in debug mode) adds some overhead

For performance-critical code, consider implementing it in C++ and then exposing only the high-level API to Lua.

### Optimizing Lua Bindings Usage

To get the best performance when using Lua Bindings:

1. **Minimize cross-boundary calls**: Reduce frequent calls between Lua and C++
2. **Cache references**: Store references to frequently used objects rather than retrieving them repeatedly
3. **Use appropriate data structures**: Prefer Lua tables for data that's mainly used in Lua
4. **Batch operations**: Combine multiple operations where possible to reduce the number of boundary crossings

## Extending the Bindings

For custom C++ classes, you can either:

1. Use the automatic binding generator to create bindings
2. Write manual bindings following the same pattern as the auto-generated code

Manual bindings require:
- Creating binding functions for each method
- Registering the class and its methods with Lua
- Adding type conversion support if needed

## Conclusion

The Lua Bindings system in Cocos2d-x provides a powerful way to script game logic in Lua while leveraging the performance of the C++ engine. Understanding how the bindings work helps developers use them effectively and extend them when needed.

By following the patterns established in the auto-generated code, you can create custom bindings for your own C++ classes, extending the capabilities of your Lua scripts while maintaining the performance benefits of C++.

---

# Page: JavaScript Bindings

# JavaScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/auto/lua_cocos2dx_backend_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_backend_auto.hpp
- cocos/scripting/lua-bindings/manual/3d/lua_cocos2dx_3d_manual.cpp
- cocos/scripting/lua-bindings/manual/CCLuaBridge.cpp
- cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp
- cocos/scripting/lua-bindings/manual/LuaBasicConversions.cpp
- cocos/scripting/lua-bindings/manual/LuaBasicConversions.h
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_deprecated.cpp
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_manual.cpp
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_physics_manual.cpp
- cocos/scripting/lua-bindings/manual/cocostudio/lua_cocos2dx_coco_studio_manual.cpp
- cocos/scripting/lua-bindings/manual/extension/lua_cocos2dx_extension_manual.cpp
- cocos/scripting/lua-bindings/manual/navmesh/lua_cocos2dx_navmesh_conversions.cpp
- cocos/scripting/lua-bindings/manual/network/Lua_web_socket.cpp
- cocos/scripting/lua-bindings/manual/network/Lua_web_socket.h
- cocos/scripting/lua-bindings/manual/network/lua_cocos2dx_network_manual.cpp
- cocos/scripting/lua-bindings/manual/network/lua_downloader.cpp
- cocos/scripting/lua-bindings/manual/network/lua_downloader.h
- cocos/scripting/lua-bindings/manual/network/lua_extensions.h
- cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.cpp
- cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.h
- cocos/scripting/lua-bindings/manual/physics3d/lua_cocos2dx_physics3d_manual.cpp
- cocos/scripting/lua-bindings/manual/spine/LuaSkeletonAnimation.cpp
- cocos/scripting/lua-bindings/manual/spine/LuaSkeletonAnimation.h
- cocos/scripting/lua-bindings/manual/spine/lua_cocos2dx_spine_manual.cpp
- cocos/scripting/lua-bindings/manual/ui/lua_cocos2dx_ui_manual.cpp
- cocos/scripting/lua-bindings/script/cocos2d/Cocos2d.lua
- cocos/scripting/lua-bindings/script/cocos2d/Cocos2dConstants.lua
- cocos/scripting/lua-bindings/script/spine/SpineConstants.lua
- tests/cpp-tests/Classes/Scene3DTest/Scene3DTest.cpp
- tests/cpp-tests/Resources/ActionTimeline/DemoPlayer_skeleton.json
- tests/lua-tests/project/Classes/lua_test_bindings.cpp
- tests/lua-tests/src/Camera3DTest/Camera3DTest.lua
- tests/lua-tests/src/NavMeshTest/NavMeshTest.lua
- tests/lua-tests/src/Physics3DTest/Physics3DTest.lua
- tests/lua-tests/src/Scene3DTest/Scene3DTest.lua
- tests/lua-tests/src/SpineTest/SpineTest.lua
- tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua
- tests/lua-tests/src/TerrainTest/TerrainTest.lua
- tests/lua-tests/src/mainMenu.lua
- tests/lua-tests/src/testResource.lua
- tools/tolua/cocos2dx.ini
- tools/tolua/cocos2dx_3d.ini
- tools/tolua/cocos2dx_backend.ini
- tools/tolua/cocos2dx_controller.ini
- tools/tolua/cocos2dx_extension.ini
- tools/tolua/cocos2dx_physics.ini
- tools/tolua/cocos2dx_spine.ini
- tools/tolua/cocos2dx_studio.ini
- tools/tolua/cocos2dx_ui.ini

</details>



JavaScript Bindings (JSB) in Cocos2d-x provide a bridge between JavaScript and the C++ engine core, allowing developers to write games using JavaScript while leveraging the performance benefits of the native engine. This document details how the JavaScript bindings work internally and how to use them in your development process.

For information about Lua scripting, see [Lua Bindings](#5.1).

## Overview

The JavaScript Bindings system exposes Cocos2d-x C++ APIs to JavaScript through an automated binding generation process. This enables developers to write game logic in JavaScript while the core engine functions run in C++, providing both flexibility and performance.

```mermaid
graph TD
    subgraph "JavaScript Land"
        JSCode["JavaScript Code"]
        JSEngine["JavaScript Engine\n(SpiderMonkey)"]
    end
    
    subgraph "Native Land"
        JSB["JavaScript Bindings"]
        Engine["Cocos2d-x Engine Core"]
    end
    
    JSCode -->|"calls"| JSEngine
    JSEngine -->|"invokes"| JSB
    JSB -->|"calls"| Engine
    Engine -->|"callbacks"| JSB
    JSB -->|"events"| JSEngine
    JSEngine -->|"events"| JSCode
```

Sources: [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp](), [tools/tolua/cocos2dx.ini]()

## Binding Generation Process

Similar to Lua bindings, JavaScript bindings use an automated binding generation process. Configuration files specify which C++ classes and methods should be bound to JavaScript, and a binding generator creates the necessary binding code.

```mermaid
flowchart LR
    subgraph "Input"
        Config["Binding Configuration Files"]
        Headers["C++ Header Files"]
    end
    
    subgraph "Process"
        Generator["Binding Generator"]
    end
    
    subgraph "Output"
        Bindings["JavaScript Binding Code"]
        API["JavaScript API"]
    end
    
    Config -->|"specifies classes\nand methods"| Generator
    Headers -->|"provides definitions"| Generator
    Generator -->|"generates"| Bindings
    Bindings -->|"exposes"| API
```

Sources: [tools/tolua/cocos2dx.ini]()

## Binding Configuration

The binding generation is controlled by configuration files that specify:

1. Which C++ classes to expose to JavaScript
2. Which methods to skip (not expose)
3. How to rename functions or classes for better JavaScript API design
4. How to handle abstract classes

The structure is similar to what we see in the Lua binding configuration:

```
classes = New.* Sprite.* Scene Node.* Director Layer.* Menu.* Touch .*Action.*
```

This pattern specifies which C++ classes should be bound to JavaScript.

```
skip = Node::[setGLServerState description getUserObject .*UserData]
```

This specifies methods that should not be bound.

Sources: [tools/tolua/cocos2dx.ini](), [tools/tolua/cocos2dx_studio.ini]()

## Type Conversion System

The JavaScript binding system includes conversion functions to bridge between JavaScript and C++ types:

| JavaScript Type | C++ Type |
|----------------|----------|
| Number | int, float, double |
| Boolean | bool |
| String | std::string, const char* |
| Object | Custom C++ classes |
| Array | std::vector, cocos2d::Vector |
| null/undefined | nullptr |

Sources: [cocos/scripting/lua-bindings/manual/LuaBasicConversions.cpp](), [cocos/scripting/lua-bindings/manual/LuaBasicConversions.h]()

## Runtime Architecture

At runtime, the JavaScript bindings provide a bridge between JavaScript code and the C++ engine:

```mermaid
sequenceDiagram
    participant JS as "JavaScript Code"
    participant JSB as "JavaScript Bindings"
    participant Engine as "Cocos2d-x Engine"
    
    JS->>JSB: Call method (e.g., sprite.setPosition(100, 100))
    JSB->>JSB: Convert JS arguments to C++ types
    JSB->>Engine: Invoke C++ method with converted args
    Engine->>JSB: Return result
    JSB->>JSB: Convert C++ result to JS type
    JSB->>JS: Return converted result
    
    Note over JS,Engine: For Callbacks/Events
    Engine->>JSB: Trigger event
    JSB->>JS: Invoke registered JS callback
```

Sources: [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp]()

## Using JavaScript in Cocos2d-x

### Project Setup

To use JavaScript in your Cocos2d-x project, you need to:

1. Create a project with JavaScript support
2. Structure your code with main.js as the entry point
3. Write game logic using the JavaScript API

### Core Classes and APIs

The JavaScript API closely mirrors the C++ API but with JavaScript conventions:

```javascript
// Create a scene
var scene = new cc.Scene();

// Create a sprite
var sprite = new cc.Sprite("path/to/image.png");
sprite.setPosition(100, 100);

// Add the sprite to the scene
scene.addChild(sprite);

// Run animations
var action = cc.MoveTo.create(2, cc.p(200, 200));
sprite.runAction(action);
```

### Event Handling

Event handling in JavaScript uses a callback-based approach:

```javascript
// Register a touch event listener
var listener = cc.EventListenerTouchOneByOne.create();
listener.setSwallowTouches(true);

listener.onTouchBegan = function(touch, event) {
    // Handle touch began
    return true;
};

listener.onTouchMoved = function(touch, event) {
    // Handle touch moved
};

cc.eventManager.addListener(listener, sprite);
```

Sources: [tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua](), [tests/lua-tests/src/mainMenu.lua]()

## 3D Support

JavaScript bindings support Cocos2d-x's 3D features, allowing you to create 3D games with JavaScript:

```javascript
// Create a 3D sprite
var sprite3d = new cc.Sprite3D("path/to/model.c3b");
sprite3d.setScale(10.0);
scene.addChild(sprite3d);

// Play animation
var animation = new cc.Animation3D("path/to/model.c3b");
var animate = new cc.Animate3D(animation);
sprite3d.runAction(cc.RepeatForever.create(animate));
```

Sources: [tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua](), [cocos/scripting/lua-bindings/manual/3d/lua_cocos2dx_3d_manual.cpp]()

## UI Components

The JavaScript API also provides access to the Cocos2d-x UI system:

```javascript
// Create a button
var button = new ccui.Button("normal.png", "pressed.png", "disabled.png");
button.setPosition(100, 100);
button.addTouchEventListener(function(sender, type) {
    if (type === ccui.Widget.TOUCH_ENDED) {
        // Handle button click
    }
});
scene.addChild(button);
```

Sources: [tools/tolua/cocos2dx_ui.ini](), [cocos/scripting/lua-bindings/manual/ui/lua_cocos2dx_ui_manual.cpp]()

## JSB Memory Management

JavaScript uses garbage collection, but the C++ objects that JavaScript objects wrap have manual memory management. The binding system manages this automatically in most cases:

1. When you create an object in JavaScript, the corresponding C++ object is created
2. When the JavaScript object is garbage collected, the C++ object's reference count is decreased
3. When the C++ object's reference count reaches zero, it is destroyed

In some cases, you may need to manually manage retention/release of objects.

Sources: [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp]()

## Performance Considerations

While JavaScript provides flexibility and ease of development, it has performance implications:

1. Type conversion between JavaScript and C++ incurs overhead
2. JavaScript is generally slower than C++
3. For performance-critical parts of your game, consider using C++

To optimize performance:

1. Minimize calls across the JavaScript/C++ boundary
2. Batch operations where possible
3. Consider moving performance-critical code to C++

## Advanced Topics

### Custom Bindings

For advanced users who need to extend the bindings:

1. Create manual binding files for custom classes
2. Add binding configuration entries
3. Regenerate bindings

### Debugging

Debugging JavaScript in Cocos2d-x:

1. Use console.log() for basic logging
2. Remote debugging is available on supported platforms
3. Runtime errors are reported through the binding layer

Sources: [cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.cpp]()

## Platform Support

JavaScript bindings work across all platforms supported by Cocos2d-x:

- iOS
- Android
- Windows
- macOS
- Linux

This enables truly cross-platform development with a single JavaScript codebase.

Sources: [tests/lua-tests/project/Classes/lua_test_bindings.cpp]()

## Integration with Web Technologies

JavaScript bindings allow for integration with web technologies:

```javascript
// Make an HTTP request
var xhr = new XMLHttpRequest();
xhr.open("GET", "https://example.com/api", true);
xhr.onreadystatechange = function() {
    if (xhr.readyState === 4 && xhr.status === 200) {
        // Handle response
    }
};
xhr.send();
```

Sources: [cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.cpp](), [cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.h]()

## Conclusion

JavaScript Bindings provide a powerful way to develop Cocos2d-x games using JavaScript. While they introduce some performance overhead compared to pure C++, they offer significant advantages in terms of development speed, flexibility, and cross-platform support.

By understanding how the bindings work and following best practices, you can create high-performance games that leverage the strengths of both JavaScript and the native Cocos2d-x engine.

---

# Page: Tools and Build System

# Tools and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- cmake/Modules/CocosBuildHelpers.cmake
- cmake/Modules/CocosBuildSet.cmake
- cocos/2d/CMakeLists.txt
- cocos/3d/Android.mk
- cocos/3d/CMakeLists.txt
- cocos/CMakeLists.txt
- cocos/audio/CMakeLists.txt
- cocos/base/CMakeLists.txt
- cocos/editor-support/cocostudio/CMakeLists.txt
- cocos/editor-support/spine/CMakeLists.txt
- cocos/network/CMakeLists.txt
- cocos/renderer/CMakeLists.txt
- cocos/scripting/lua-bindings/manual/lua_module_register.h
- cocos/ui/CMakeLists.txt
- extensions/CMakeLists.txt
- setup.py
- templates/cpp-template-default/CMakeLists.txt
- templates/lua-template-default/CMakeLists.txt
- tests/cpp-empty-test/.cocos-project.json
- tests/cpp-empty-test/CMakeLists.txt
- tests/cpp-tests/.cocos-project.json
- tests/cpp-tests/CMakeLists.txt
- tests/lua-empty-test/.cocos-project.json
- tests/lua-empty-test/project/CMakeLists.txt
- tests/lua-tests/.cocos-project.json
- tests/lua-tests/project/CMakeLists.txt

</details>



This page documents the Cocos2d-x build system infrastructure and associated tools, explaining how the project is configured, built, and deployed across various platforms. It provides detailed information about the CMake-based build system, the Cocos2d-console tool, and how to manage your development environment.

For information about the actual project organization and structure, see [Project Organization](#7).

## Table of Contents

- [Build System Overview](#build-system-overview)
- [CMake Build Configuration](#cmake-build-configuration)
- [Build Helpers and Utilities](#build-helpers-and-utilities)
- [Setting Up Your Environment](#setting-up-your-environment)
- [Cocos2d-console](#cocos2d-console)
- [Building Projects](#building-projects)
- [Cross-Platform Configuration](#cross-platform-configuration)
- [Continuous Integration](#continuous-integration)

## Build System Overview

Cocos2d-x uses CMake as its primary build system, enabling cross-platform development with a unified configuration approach. The build system organizes the compilation of multiple modules, manages dependencies, and provides platform-specific optimizations.

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMake["CMake Configuration"]
        Helpers["Build Helper Functions"]
        Console["Cocos2d-console"]
        Scripts["Build Scripts"]
    end
    
    subgraph "Build Process"
        Config["Configure Build\n(CMake)"]
        Generate["Generate Project Files"]
        Compile["Compile Code"]
        Package["Package Application"]
    end
    
    subgraph "Platforms"
        Windows["Windows"]
        macOS["macOS"]
        iOS["iOS"]
        Android["Android"]
        Linux["Linux"]
    end
    
    CMake --> Config
    Helpers --> Config
    Scripts --> Config
    
    Config --> Generate
    Generate --> Compile
    Compile --> Package
    
    Console --> Config
    Console --> Generate
    Console --> Compile
    Console --> Package
    
    Package --> Windows
    Package --> macOS
    Package --> iOS
    Package --> Android
    Package --> Linux
```

The build system is designed to be modular and extensible, with main components stored in the root and specialized configurations in each module directory.

Sources: [CMakeLists.txt:1-68](), [cocos/CMakeLists.txt:1-30](), [cmake/Modules/CocosBuildSet.cmake:1-63]()

## CMake Build Configuration

Cocos2d-x uses a hierarchical CMake structure with a main CMakeLists.txt file at the root and individual module-specific CMakeLists.txt files in subdirectories.

### Main CMake Configuration

The main CMakeLists.txt defines the project settings and includes module-specific configurations:

```mermaid
flowchart LR
    Root["Root CMakeLists.txt"] --> BuildSet["CocosBuildSet.cmake\n(Common settings)"]
    Root --> CoreLib["cocos/CMakeLists.txt\n(Engine core)"]
    
    CoreLib --> Modules["Module-specific CMake files"]
    Modules --> 2D["2d/CMakeLists.txt"]
    Modules --> 3D["3d/CMakeLists.txt"]
    Modules --> UI["ui/CMakeLists.txt"]
    Modules --> Audio["audio/CMakeLists.txt"]
    Modules --> Network["network/CMakeLists.txt"]
    
    Root --> Tests["tests/*/CMakeLists.txt"]
    Root --> Templates["templates/*/CMakeLists.txt"]
```

Key aspects of the CMake configuration:

- Minimum required CMake version: 3.6
- Engine version: 4.0 (defined in cocos/CMakeLists.txt)
- Prevention of in-source builds
- Modular compilation of engine components
- Optional build flags for extensions and editor support
- Platform-specific configurations

Sources: [CMakeLists.txt:29-67](), [cocos/CMakeLists.txt:32-35](), [cocos/CMakeLists.txt:50-71]()

### Engine Modules and Libraries

The build system compiles the following major components:

| Module | Description | CMake File |
|--------|-------------|------------|
| Core (cocos2d) | Main engine library | cocos/CMakeLists.txt |
| 2D | 2D graphics, sprites, actions | cocos/2d/CMakeLists.txt |
| 3D | 3D models, animations, effects | cocos/3d/CMakeLists.txt |
| UI | User interface components | cocos/ui/CMakeLists.txt |
| Audio | Audio playback and effects | cocos/audio/CMakeLists.txt |
| Network | HTTP, WebSocket, networking | cocos/network/CMakeLists.txt |
| Physics | Physics simulation | cocos/physics/CMakeLists.txt |
| Scripting | Lua and JavaScript bindings | cocos/scripting/*/CMakeLists.txt |
| Extensions | Additional functionalities | extensions/CMakeLists.txt |

Each module defines its headers and source files, which are then aggregated into the final `cocos2d` library.

Sources: [cocos/CMakeLists.txt:37-48](), [cocos/CMakeLists.txt:73-105](), [cocos/CMakeLists.txt:110-123]()

## Build Helpers and Utilities

Cocos2d-x provides several helper functions to simplify the build process, especially for handling resources, copying files, and setting up projects.

### Key Helper Functions

```mermaid
classDiagram
    class CocosBuildHelpers {
        +cocos_copy_target_res()
        +cocos_mark_resources()
        +cocos_mark_multi_resources()
        +cocos_copy_lua_scripts()
        +cocos_get_resource_path()
        +search_depend_libs_recursive()
        +get_target_depends_ext_dlls()
        +cocos_copy_target_dll()
        +cocos_mark_code_files()
        +setup_cocos_app_config()
    }
    
    class CocosConfigDefine {
        +use_cocos2dx_compile_define()
        +use_cocos2dx_compile_options()
    }
    
    class CocosConfigDepend {
        +use_cocos2dx_libs_depend()
        +cocos_use_pkg()
    }
    
    CocosBuildHelpers -- CocosConfigDefine
    CocosBuildHelpers -- CocosConfigDepend
```

These helper functions automate common tasks in the build process:

1. `cocos_copy_target_res`: Copies resources to the target output directory
2. `cocos_mark_resources`: Marks files as resources for bundling
3. `cocos_copy_lua_scripts`: Copies and potentially compiles Lua scripts
4. `setup_cocos_app_config`: Sets up an application's build configuration

Sources: [cmake/Modules/CocosBuildHelpers.cmake:4-377]()

### Build Configuration Process

The build process involves several steps:

1. Define common settings via `CocosBuildSet.cmake`
2. Include helper functions via `CocosBuildHelpers.cmake`
3. Set compiler definitions and options
4. Configure dependencies
5. Build the core engine as a library
6. Build applications, tests, or examples that link against the core library

Sources: [cmake/Modules/CocosBuildSet.cmake:11-63](), [CMakeLists.txt:42-52](), [cocos/CMakeLists.txt:110-123]()

## Setting Up Your Environment

Before building Cocos2d-x projects, you need to set up your development environment. The `setup.py` script helps configure necessary environment variables.

### Environment Variables

```mermaid
flowchart TD
    setuppy["setup.py"] --> env_vars["Environment Variables"]
    
    env_vars --> COCOS_CONSOLE_ROOT["COCOS_CONSOLE_ROOT\n(Path to cocos2d-console tools)"]
    env_vars --> COCOS_X_ROOT["COCOS_X_ROOT\n(Path to cocos2d-x installation)"]
    env_vars --> COCOS_TEMPLATES_ROOT["COCOS_TEMPLATES_ROOT\n(Path to templates directory)"]
    env_vars --> NDK_ROOT["NDK_ROOT\n(Android NDK path)"]
    env_vars --> ANDROID_SDK_ROOT["ANDROID_SDK_ROOT\n(Android SDK path)"]
    
    COCOS_CONSOLE_ROOT --> PATH["System PATH"]
    NDK_ROOT --> PATH
    ANDROID_SDK_ROOT --> PATH
```

The script detects the operating system and shell environment, then sets up the appropriate environment variables in the correct configuration files.

Sources: [setup.py:28-49](), [setup.py:58-63](), [setup.py:660-692]()

### Platform-Specific Setup

The setup script handles differences between:

- Windows (using registry)
- macOS (using .bash_profile, .bash_login, or .profile)
- Linux (using .bashrc)
- Zsh shells (using .zshrc)

It also attempts to auto-detect existing Android SDK and NDK installations.

Sources: [setup.py:95-134](), [setup.py:146-196](), [setup.py:577-640]()

## Cocos2d-console

Cocos2d-console is a command-line tool that simplifies project creation, compilation, and deployment. It integrates with the CMake build system to provide a more user-friendly interface.

### Console Tool Functionality

```mermaid
flowchart LR
    subgraph "Cocos2d-console Commands"
        new["new\n(Create project)"]
        build["build\n(Build project)"]
        run["run\n(Run project)"]
        deploy["deploy\n(Package for deployment)"]
        compile["compile\n(Compile scripts)"]
    end
    
    new --> Templates["Project Templates"]
    Templates --> cpp["C++ Template"]
    Templates --> lua["Lua Template"]
    
    build --> CMake["CMake Build System"]
    
    run --> Platforms["Target Platforms"]
    deploy --> Platforms
    
    Platforms --> Windows
    Platforms --> iOS
    Platforms --> Android
    Platforms --> macOS
    Platforms --> Linux
```

The console tool is referenced in the build system through the `COCOS_COMMAND` variable in `CocosBuildSet.cmake`, which uses it to locate LuaJIT for Lua script compilation.

Sources: [cmake/Modules/CocosBuildSet.cmake:18-19](), [cmake/Modules/CocosBuildSet.cmake:45-56]()

## Building Projects

Cocos2d-x supports building both the engine itself and applications that use the engine. The process varies slightly depending on what you're building.

### Building the Engine

The engine is built as a library called `cocos2d` (defined in cocos/CMakeLists.txt). The process is:

1. Configure CMake with options (lua support, extensions, etc.)
2. Generate platform-specific project files
3. Build the engine library

### Building Applications

Applications link against the `cocos2d` library and include their own resources. The build process is managed through CMake:

```mermaid
flowchart TD
    AppCMake["Application CMakeLists.txt"] --> CoreEngine["Link to cocos2d library"]
    AppCMake --> Resources["Mark resources"]
    AppCMake --> AppConfig["Configure app settings"]
    AppCMake --> Platform["Platform-specific settings"]
    
    Resources --> ResourceCopy["Copy resources to output"]
    
    AppConfig --> OutputDir["Set output directory"]
    AppConfig --> BuildType["Set build type"]
    
    Platform --> Win["Windows .exe"]
    Platform --> Mac["macOS .app"]
    Platform --> iOS["iOS .app"]
    Platform --> Android["Android .apk"]
    Platform --> Linux["Linux binary"]
```

Application CMakeLists.txt files follow a common pattern:

1. Define project name and sources
2. Mark resources
3. Set up platform-specific configurations
4. Link against cocos2d library
5. Set up application configuration via `setup_cocos_app_config`
6. Copy resources to output directory

Sources: [templates/cpp-template-default/CMakeLists.txt:26-160](), [tests/cpp-empty-test/CMakeLists.txt:24-153](), [tests/cpp-tests/CMakeLists.txt:1-432]()

### Template Projects

Cocos2d-x provides template projects for C++ and Lua:

- C++ template: `templates/cpp-template-default/`
- Lua template: `templates/lua-template-default/`

These templates include pre-configured CMakeLists.txt files that demonstrate proper project setup.

Sources: [templates/cpp-template-default/CMakeLists.txt:26-160](), [templates/lua-template-default/CMakeLists.txt:24-153]()

## Cross-Platform Configuration

The build system includes specialized configurations for each supported platform.

### Platform-Specific Build Components

```mermaid
flowchart TD
    subgraph "Platform-Specific Code"
        direction LR
        Windows["Windows\n- Win32 APIs\n- DirectX support"]
        macOS["macOS\n- Cocoa APIs\n- Metal backend"]
        iOS["iOS\n- UIKit integration\n- Metal backend"]
        Android["Android\n- JNI interface\n- Activity lifecycle"]
        Linux["Linux\n- X11 integration\n- System APIs"]
    end
    
    subgraph "Platform Detection"
        CMake["CMake detection variables\n- WINDOWS\n- APPLE\n- ANDROID\n- LINUX"]
    end
    
    CMake --> Windows
    CMake --> macOS
    CMake --> iOS
    CMake --> Android
    CMake --> Linux
    
    Windows --> WinBuild["- win32 project\n- Visual Studio"]
    macOS --> MacBuild["- Xcode project\n- .app bundle"]
    iOS --> iOSBuild["- Xcode project\n- Code signing\n- Asset catalogs"]
    Android --> AndroidBuild["- Gradle build\n- .apk package\n- JNI"]
    Linux --> LinuxBuild["- Makefile\n- Static linking"]
```

Platform detection is handled by CMake variables like `WINDOWS`, `APPLE`, `IOS`, `ANDROID`, and `LINUX`.

Each platform has specific source files and configurations:

| Platform | Key Files | Special Configurations |
|----------|-----------|------------------------|
| Windows | win32 directories, .exe output | Visual Studio project generation |
| macOS | mac directories, .app output | Xcode project, bundle resources |
| iOS | ios directories, .app output | Code signing, device deployment |
| Android | android directories, .apk output | JNI, Activity lifecycle, manifest |
| Linux | linux directories, binary output | X11 dependencies |

Sources: [tests/cpp-tests/CMakeLists.txt:42-57](), [tests/cpp-tests/CMakeLists.txt:389-426](), [cocos/ui/CMakeLists.txt:1-145](), [cocos/audio/CMakeLists.txt:6-140]()

## Continuous Integration

Cocos2d-x includes a CI/CD pipeline configuration to automate testing and deployment.

The CI process:
1. Builds the engine on multiple platforms
2. Runs tests to ensure functionality
3. Verifies that template projects build correctly

Sources: [.travis.yml (not provided, but referenced in system diagrams)]()

## Summary

Cocos2d-x's build system provides a flexible, cross-platform infrastructure for building both the engine and applications that use it. The CMake-based system, combined with helper functions and the Cocos2d-console tool, creates a powerful but approachable development environment.

Key takeaways:
- Use CMake for all build configuration
- Leverage the Cocos2d-console for project management
- Follow the template projects for proper application setup
- Understand platform-specific configurations for deployment

For more detailed information about the Cocos2d-console tool specifically, see [Cocos2d-console](#6.1).

---

# Page: Cocos2d-console

# Cocos2d-console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/manual/lua_module_register.h
- setup.py
- tests/cpp-empty-test/.cocos-project.json
- tests/cpp-tests/.cocos-project.json
- tests/lua-empty-test/.cocos-project.json
- tests/lua-tests/.cocos-project.json

</details>



## Overview

Cocos2d-console is a command-line tool suite that provides essential project management capabilities for Cocos2d-x development. It enables developers to create, compile, run, and deploy Cocos2d-x projects across multiple platforms from a unified command-line interface. This tool serves as the primary entry point for developers working with Cocos2d-x projects through the terminal.

For information about the build system that Cocos2d-console uses internally, see [Build System](#6.2).

Sources: [setup.py:27-35]()

## Architecture

The Cocos2d-console tool sits between the developer and the various platform-specific build systems. It processes command-line arguments, reads project configuration, and invokes the appropriate build tools for the target platform.

```mermaid
flowchart TD
    subgraph "Cocos2d-console"
        cocos["cocos command"]
        creator["Project Creator"]
        compiler["Project Compiler"]
        runner["Project Runner"]
        deployer["Project Deployer"]
    end
    
    subgraph "Build Systems"
        cmake["CMake Build"]
        xcode["Xcode Build"]
        vs["Visual Studio Build"]
        android["Android Studio/Gradle"]
    end
    
    subgraph "Project Configuration"
        config[".cocos-project.json"]
    end
    
    developer["Developer"] --> cocos
    cocos --> creator
    cocos --> compiler
    cocos --> runner
    cocos --> deployer
    
    creator --> config
    config --> compiler
    
    compiler --> cmake
    compiler --> xcode
    compiler --> vs
    compiler --> android
    
    runner --> compiler
```

Sources: [setup.py:449-473](), [tests/cpp-empty-test/.cocos-project.json:1-24]()

## Setup and Environment Variables

Cocos2d-console requires specific environment variables to function properly. The setup script in the Cocos2d-x repository configures these automatically.

### Key Environment Variables

| Variable | Description | Set By |
|----------|-------------|--------|
| COCOS_CONSOLE_ROOT | Path to the cocos2d-console binary directory | setup.py |
| COCOS_X_ROOT | Path to the cocos2d-x root directory | setup.py |
| COCOS_TEMPLATES_ROOT | Path to the project templates directory | setup.py |
| NDK_ROOT | Path to Android NDK (for Android development) | setup.py (optional) |
| ANDROID_SDK_ROOT | Path to Android SDK (for Android development) | setup.py (optional) |

The setup script automatically detects and configures these variables during the initial setup of Cocos2d-x.

```mermaid
graph TD
    subgraph "Environment Setup"
        setup["setup.py"]
        envVars["Environment Variables"]
        paths["System PATH"]
    end
    
    subgraph "Cocos2d-x Structure"
        root["Cocos2d-x Root"]
        console["tools/cocos2d-console/bin"]
        templates["templates"]
    end
    
    setup --> |"sets"| envVars
    setup --> |"updates"| paths
    
    envVars --> |"COCOS_CONSOLE_ROOT"| console
    envVars --> |"COCOS_X_ROOT"| root
    envVars --> |"COCOS_TEMPLATES_ROOT"| templates
    
    console --> paths
```

Sources: [setup.py:58-62](), [setup.py:449-513]()

## Project Configuration

Cocos2d-console uses a JSON configuration file (`.cocos-project.json`) to store project-specific settings. This file defines:

- Project type (C++, Lua, etc.)
- Platform-specific project paths and names
- Engine directory location
- Other build configuration options

Example of a `.cocos-project.json` file:

```json
{
    "win32_cfg": {
        "project_path": "proj.win32",
        "project_name": "cpp-tests"
    }, 
    "ios_cfg": {
        "project_path": "proj.ios",
        "project_name": "cpp-tests"
    }, 
    "project_type": "cpp", 
    "android_cfg": {
        "project_path": "proj.android",
        "studio_proj_path" : "proj.android-studio"
    },
    "engine_dir": "../../"
}
```

Cocos2d-console uses this configuration to locate and manage projects across different platforms.

Sources: [tests/cpp-tests/.cocos-project.json:1-24](), [tests/cpp-empty-test/.cocos-project.json:1-24]()

## Project Types Support

Cocos2d-console supports multiple project types, with different configurations for each:

| Project Type | Description | Configuration Differences |
|--------------|-------------|---------------------------|
| C++ | Native C++ projects | Basic configuration |
| Lua | Lua scripting projects | Additional has_native flag, cmake_path settings |
| JavaScript | JavaScript projects | Similar to Lua projects |

For Lua projects, the configuration typically includes a `has_native` flag indicating if the project has native components, and a `cmake_path` pointing to the native code directory for building.

```mermaid
graph TD
    subgraph "Project Types"
        cpp["C++ Project"]
        lua["Lua Project"]
        js["JavaScript Project"]
    end
    
    subgraph "Project Structure"
        cppStruct["Simple Structure"]
        luaStruct["Script + Native Structure"]
    end
    
    subgraph "Compilation Process"
        cppCompile["Direct Compilation"]
        luaCompile["Compile Native + Package Scripts"]
    end
    
    cpp --> cppStruct
    lua --> luaStruct
    
    cppStruct --> cppCompile
    luaStruct --> luaCompile
```

Sources: [tests/cpp-tests/.cocos-project.json:14](), [tests/lua-tests/.cocos-project.json:17-18]()

## Cross-Platform Support

Cocos2d-console provides unified commands that work across multiple platforms. The tool handles platform-specific details internally, allowing developers to use the same commands regardless of the target platform.

### Supported Platforms:

- Windows (win32)
- macOS (mac)
- iOS
- Android
- Linux

Each platform has specific configuration settings in the `.cocos-project.json` file that Cocos2d-console uses to locate and manage platform-specific project files.

```mermaid
flowchart LR
    subgraph "Cocos2d-console"
        cmd["cocos command"]
    end
    
    subgraph "Platform Projects"
        win["Windows Project"]
        mac["macOS Project"]
        ios["iOS Project"]
        android["Android Project"]
        linux["Linux Project"]
    end
    
    cmd --> |"compile -p win32"| win
    cmd --> |"compile -p mac"| mac
    cmd --> |"compile -p ios"| ios
    cmd --> |"compile -p android"| android
    cmd --> |"compile -p linux"| linux
```

Sources: [tests/cpp-tests/.cocos-project.json:2-23](), [tests/lua-tests/.cocos-project.json:2-27]()

## Android-Specific Configuration

For Android projects, Cocos2d-console supports both traditional Android projects and Android Studio projects. The `.cocos-project.json` file specifies paths for both:

- `project_path`: Path to the traditional Android project
- `studio_proj_path`: Path to the Android Studio project

During setup, Cocos2d-console also helps configure the necessary Android development environment variables:

- `NDK_ROOT`: Path to the Android NDK
- `ANDROID_SDK_ROOT`: Path to the Android SDK

Sources: [tests/cpp-tests/.cocos-project.json:19-22](), [setup.py:337-377]()

## Integration with Cocos2d-x Engine

Cocos2d-console is tightly integrated with the Cocos2d-x engine through the environment variables and project configuration. The `.cocos-project.json` file's `engine_dir` property specifies the relative path to the engine.

```mermaid
graph TD
    subgraph "Cocos2d-console Integration"
        console["Cocos2d-console"]
        project["Project Files"]
        config[".cocos-project.json"]
        engine["Cocos2d-x Engine"]
    end
    
    console --> config
    config --> |"engine_dir"| engine
    console --> project
    project --> |"uses"| engine
```

Sources: [tests/cpp-tests/.cocos-project.json:23](), [tests/lua-tests/.cocos-project.json:28]()

## Usage with Scripting Languages

For Lua and JavaScript projects, Cocos2d-console manages both the native code compilation and the script packaging. The `.cocos-project.json` file for these projects includes additional configuration to handle the dual-nature of these projects:

- The `has_native` flag indicates that the project includes native code components
- The `cmake_path` specifies where the native code should be built

This configuration allows Cocos2d-console to properly handle both the native code compilation and script packaging in a single workflow.

Sources: [tests/lua-tests/.cocos-project.json:17-18](), [cocos/scripting/lua-bindings/manual/lua_module_register.h:1-34]()

## Conclusion

Cocos2d-console is a crucial developer tool in the Cocos2d-x ecosystem that simplifies project management across multiple platforms. By providing a unified command-line interface for project creation, compilation, running, and deployment, it enables developers to work efficiently with Cocos2d-x projects without needing to manage platform-specific tools directly.

The tool integrates with the overall engine architecture through environment variables and project configuration files, connecting developers to the various build systems and platform-specific project structures that Cocos2d-x supports.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- cmake/Modules/CocosBuildHelpers.cmake
- cmake/Modules/CocosBuildSet.cmake
- cocos/2d/CMakeLists.txt
- cocos/3d/Android.mk
- cocos/3d/CMakeLists.txt
- cocos/CMakeLists.txt
- cocos/audio/CMakeLists.txt
- cocos/base/CMakeLists.txt
- cocos/editor-support/cocostudio/CMakeLists.txt
- cocos/editor-support/spine/CMakeLists.txt
- cocos/network/CMakeLists.txt
- cocos/renderer/CMakeLists.txt
- cocos/ui/CMakeLists.txt
- extensions/CMakeLists.txt
- templates/cpp-template-default/CMakeLists.txt
- templates/lua-template-default/CMakeLists.txt
- tests/cpp-empty-test/CMakeLists.txt
- tests/cpp-tests/CMakeLists.txt
- tests/lua-empty-test/project/CMakeLists.txt
- tests/lua-tests/project/CMakeLists.txt

</details>



## Purpose and Overview

The Cocos2d-x build system provides a cross-platform build infrastructure that compiles the engine, its modules, tests, and applications across multiple platforms. Built on CMake, it creates platform-specific project files and manages dependencies, allowing developers to build and maintain Cocos2d-x projects for Windows, macOS, iOS, Android, and Linux from a single codebase.

For information about using command-line tools for project creation and management, see [Cocos2d-console](#6.1).

## Architecture

The build system is organized as a hierarchy of CMake files that define how the engine and applications are compiled:

```mermaid
graph TD
    A["Root CMakeLists.txt"] --> B["cocos/CMakeLists.txt"]
    A --> C["tests/cpp-tests/CMakeLists.txt"]
    A --> D["tests/lua-tests/project/CMakeLists.txt"]
    A --> E["templates/cpp-template-default/CMakeLists.txt"]
    
    B --> F["cocos/2d/CMakeLists.txt"]
    B --> G["cocos/3d/CMakeLists.txt"]
    B --> H["cocos/ui/CMakeLists.txt"]
    B --> I["cocos/audio/CMakeLists.txt"]
    B --> J["cocos/network/CMakeLists.txt"]
    B --> K["cocos/physics/CMakeLists.txt"]
    B --> L["cocos/renderer/CMakeLists.txt"]
    B --> M["cocos/base/CMakeLists.txt"]
    B --> N["extensions/CMakeLists.txt"]
    
    A --> O["cmake/Modules/CocosBuildSet.cmake"]
    O --> P["cmake/Modules/CocosBuildHelpers.cmake"]
    O --> Q["cmake/Modules/CocosConfigDefine.cmake"]
    O --> R["cmake/Modules/CocosConfigDepend.cmake"]
```

Sources:
- [CMakeLists.txt:29-68]()
- [cocos/CMakeLists.txt:27-49]()
- [cmake/Modules/CocosBuildSet.cmake:1-63]()

### Core Components

1. **Root CMakeLists.txt**: Defines the project, minimum CMake version, prevents in-source builds, and configures global build settings.

2. **cocos/CMakeLists.txt**: Generates the core cocos2d library by including and compiling all subsystems.

3. **Module-specific CMakeLists.txt files**: Define sources, headers, and platform-specific implementations for each engine component.

4. **Build Helper Modules**: Provide utility functions for resource management, platform-specific configurations, and common build tasks.

## Build Process Flow

The build sequence for Cocos2d-x proceeds through several stages:

```mermaid
flowchart TB
    A["CMake Configuration"] --> B["Generate Platform Projects"]
    B --> C["Build cocos2d Core Library"]
    C --> D["Build External Dependencies"]
    C --> E["Build Module Libraries"]
    
    subgraph "Optional Components"
        F["Build Lua Bindings"]
        G["Build Editor Support"]
        H["Build Extensions"]
    end
    
    C --> F
    C --> G
    C --> H
    
    C --> I["Build Tests"]
    C --> J["Build Template Projects"]
    
    subgraph "Target Platforms"
        K["Windows (.exe, .dll)"]
        L["macOS (.app)"]
        M["iOS (.app)"]
        N["Android (.so, .apk)"]
        O["Linux (executable)"]
    end
    
    B --> K
    B --> L
    B --> M
    B --> N
    B --> O
```

Sources:
- [CMakeLists.txt:50-67]()
- [cocos/CMakeLists.txt:110-156]()
- [tests/cpp-tests/CMakeLists.txt:383-432]()

## Module Organization

The engine is modularized into several components, all compiled into the cocos2d library:

```mermaid
graph TD
    A["cocos2d Library"] --> B["2D System"]
    A --> C["3D System"]
    A --> D["UI System"]
    A --> E["Audio System"]
    A --> F["Network System"]
    A --> G["Physics System"]
    A --> H["Renderer"]
    A --> I["Base"]
    A --> J["Extensions"]
    
    B --> B1["Node"]
    B --> B2["Scene"]
    B --> B3["Sprite"]
    B --> B4["Action"]
    
    C --> C1["Mesh"]
    C --> C2["Terrain"]
    C --> C3["Skybox"]
    
    D --> D1["Widgets"]
    D --> D2["Layouts"]
    
    H --> H1["Backend"]
    H --> H2["Shader"]
    H --> H3["Texture"]
    
    I --> I1["Event System"]
    I --> I2["Scheduler"]
    I --> I3["Data Structures"]
```

Sources:
- [cocos/CMakeLists.txt:73-106]()
- [cocos/2d/CMakeLists.txt:1-139]()
- [cocos/3d/CMakeLists.txt:1-57]()
- [cocos/ui/CMakeLists.txt:1-145]()

## Platform Support

The build system automatically detects the target platform and configures the build appropriately:

| Platform | Build Output | Project Format | Special Handling |
|----------|--------------|----------------|------------------|
| Windows  | .exe, .dll   | Visual Studio  | DLL copying, resource linking |
| macOS    | .app bundle  | Xcode          | Resource bundling, code signing |
| iOS      | .app bundle  | Xcode          | Code signing, device deployment |
| Android  | .so, .apk    | Gradle + CMake | JNI integration, APK packaging |
| Linux    | executable   | Makefiles      | Library dependencies |

Sources:
- [tests/cpp-tests/CMakeLists.txt:42-85]()
- [cmake/Modules/CocosBuildHelpers.cmake:156-170]()
- [cmake/Modules/CocosBuildHelpers.cmake:234-257]()

## Key Build Functions

The build system provides several helper functions to simplify common tasks:

### Resource Management

```mermaid
flowchart TD
    A["cocos_mark_resources"] --> B["Mark files as resources"]
    C["cocos_copy_target_res"] --> D["Copy resources to output"]
    E["cocos_mark_multi_resources"] --> F["Process multiple resource folders"]
    G["cocos_copy_lua_scripts"] --> H["Process and copy Lua scripts"]
```

Sources:
- [cmake/Modules/CocosBuildHelpers.cmake:4-24]()
- [cmake/Modules/CocosBuildHelpers.cmake:39-70]()
- [cmake/Modules/CocosBuildHelpers.cmake:80-101]()
- [cmake/Modules/CocosBuildHelpers.cmake:172-197]()

### Project Configuration

```mermaid
flowchart TD
    A["setup_cocos_app_config"] --> B["Configure app properties"]
    C["cocos_copy_target_dll"] --> D["Copy DLLs to output directory"]
    E["cocos_mark_code_files"] --> F["Organize sources in IDE"]
    G["source_group_single_file"] --> H["Group file in IDE"]
```

Sources:
- [cmake/Modules/CocosBuildHelpers.cmake:234-257]()
- [cmake/Modules/CocosBuildHelpers.cmake:156-170]()
- [cmake/Modules/CocosBuildHelpers.cmake:200-218]()
- [cmake/Modules/CocosBuildHelpers.cmake:220-232]()

## Build Options

The build system provides several configuration options that can be set when running CMake:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_LUA_LIBS` | Build Lua bindings and libraries | OFF |
| `BUILD_EDITOR_COCOSTUDIO` | Build CocoStudio editor support | ON |
| `BUILD_EDITOR_SPINE` | Build Spine animation support | ON |
| `BUILD_EXTENSIONS` | Build extension library | ON |

Sources:
- [CMakeLists.txt:50]()
- [cocos/CMakeLists.txt:51-53]()
- [cmake/Modules/CocosBuildSet.cmake:32]()

## Using the Build System

### Building the Engine

To build the Cocos2d-x engine:

1. Create a build directory outside the source tree
2. Run CMake to generate platform-specific project files
3. Build the generated project using the platform's native tools

```bash
mkdir build && cd build
cmake -G "Visual Studio 16 2019" -A x64 /path/to/cocos2d-x
cmake --build . --config Release
```

### Building an Application

To build a Cocos2d-x application:

1. Create a CMakeLists.txt file in your project (see templates for examples)
2. Define your application sources and resources
3. Link against the cocos2d library
4. Use the provided helper functions for resource management and app configuration

```cmake
# Example application CMakeLists.txt structure
cmake_minimum_required(VERSION 3.6)
project(MyGame)

# Include Cocos2d-x
set(COCOS2DX_ROOT_PATH /path/to/cocos2d-x)
include(${COCOS2DX_ROOT_PATH}/cmake/Modules/CocosBuildSet.cmake)
add_subdirectory(${COCOS2DX_ROOT_PATH}/cocos ${ENGINE_BINARY_PATH}/cocos/core)

# Add your sources
set(GAME_SOURCE Classes/AppDelegate.cpp Classes/HelloWorldScene.cpp)
set(GAME_HEADER Classes/AppDelegate.h Classes/HelloWorldScene.h)

# Create the application
add_executable(${PROJECT_NAME} ${GAME_SOURCE} ${GAME_HEADER})
target_link_libraries(${PROJECT_NAME} cocos2d)
target_include_directories(${PROJECT_NAME} PRIVATE Classes)

# Configure the application
setup_cocos_app_config(${PROJECT_NAME})
```

Sources:
- [templates/cpp-template-default/CMakeLists.txt:26-160]()
- [templates/lua-template-default/CMakeLists.txt:24-153]()

## Platform-Specific Considerations

### Android

Android builds use the NDK to compile C++ code into shared libraries (.so files) that are packaged with Java code in an APK. The build system provides special handling for Android:

```mermaid
flowchart TD
    A["CMake Build"] --> B["Generate .so Libraries"]
    B --> C["Generate Java wrapper"]
    C --> D["Package APK with Gradle"]
```

Sources:
- [tests/cpp-tests/CMakeLists.txt:392-394]()
- [cocos/audio/CMakeLists.txt:32-106]()

### iOS/macOS

Apple platform builds generate Xcode projects that handle code signing, resource bundling, and deployment. Special configuration includes:

```mermaid
flowchart TD
    A["CMake Build"] --> B["Generate Xcode Project"]
    B --> C["Configure App Bundle Info"]
    C --> D["Set Code Signing"]
    D --> E["Build and Package .app"]
```

Sources:
- [tests/cpp-tests/CMakeLists.txt:404-416]()
- [cmake/Modules/CocosBuildHelpers.cmake:277-289]()

### Windows

Windows builds typically generate Visual Studio projects with special handling for resource copying and DLL dependencies:

```mermaid
flowchart TD
    A["CMake Build"] --> B["Generate Visual Studio Project"]
    B --> C["Configure Resource Copying"]
    C --> D["Setup DLL Dependencies"]
    D --> E["Build .exe and Copy DLLs"]
```

Sources:
- [tests/cpp-tests/CMakeLists.txt:417-420]()
- [cmake/Modules/CocosBuildHelpers.cmake:156-170]()

## Example: Adding Custom Modules

To add a custom module to the build system:

1. Create a CMakeLists.txt file in your module directory
2. Define your module's sources and headers
3. Include your module in the main CMakeLists.txt file

```cmake
# In your module's CMakeLists.txt
set(MY_MODULE_HEADER
    my_module/MyClass.h
    my_module/MyOtherClass.h
)

set(MY_MODULE_SRC
    my_module/MyClass.cpp
    my_module/MyOtherClass.cpp
)

# In the main CMakeLists.txt
include(path/to/my_module/CMakeLists.txt)
target_sources(cocos2d PRIVATE ${MY_MODULE_SRC} ${MY_MODULE_HEADER})
```

Sources:
- [cocos/editor-support/cocostudio/CMakeLists.txt:1-182]()
- [cocos/editor-support/spine/CMakeLists.txt:1-10]()

## Conclusion

The Cocos2d-x build system provides a flexible, cross-platform way to build the engine and applications. By using CMake, it abstracts away platform-specific build details and allows developers to focus on their game code rather than build configuration. The modular design enables selective inclusion of engine components and easy extension with custom modules.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .appveyor.yml
- .travis.yml
- cocos/platform/mac/cocos2d-prefix.pch
- templates/cpp-template-default/proj.win32/main.cpp
- tests/cpp-empty-test/proj.win32/main.cpp
- tests/cpp-tests/proj.win32/main.cpp
- tests/lua-tests/project/proj.win32/main.cpp
- tests/performance-tests/proj.win32/main.cpp
- tools/appveyor-scripts/before-build.ps1
- tools/appveyor-scripts/build.ps1
- tools/appveyor-scripts/git_retry.py
- tools/appveyor-scripts/setup_android.py
- tools/travis-scripts/before-install.sh
- tools/travis-scripts/for-each-file-in-dir.sh
- tools/travis-scripts/run-script.sh

</details>



This page documents the Continuous Integration and Continuous Delivery (CI/CD) pipeline of the Cocos2d-x engine. It covers the automated build and testing infrastructure used to ensure code quality and maintain compatibility across multiple platforms. For information about the build system itself, see [Build System](#6.2).

## Overview

Cocos2d-x uses a multi-platform CI/CD approach with two primary continuous integration services:

1. **Travis CI** - Handles Linux, macOS, iOS, and Android builds
2. **AppVeyor** - Handles Windows builds and additional Android testing

The CI/CD pipeline automatically:
- Builds the engine on every supported platform
- Runs the test suites
- Generates binding code for scripting languages
- Updates template files
- Creates pull requests for auto-generated code when necessary

Sources: [.travis.yml:1-93](), [.appveyor.yml:1-43]()

## CI Platform Configuration

### Travis CI Configuration

Travis CI is configured to build multiple targets in a build matrix, with different environments for each target:

| Build Target | OS | Purpose |
|--------------|-------|---------|
| linux | Linux/Xenial | Build Linux version and generate bindings |
| mac_cmake | macOS/Xcode 10.3 | Build macOS version using CMake |
| ios_cmake | macOS/Xcode 11 | Build iOS version using CMake |
| android_cmake | Linux | Build Android version using CMake |
| android_lua_cmake | Linux | Build Android Lua tests using CMake |
| android_cocos_new_test | Linux | Test new project creation for Android |
| linux_cocos_new_test | Linux | Test new project creation for Linux |
| ios_cocos_new_lua_test | macOS | Test new Lua project creation for iOS |
| ios_cocos_new_cpp_test | macOS | Test new C++ project creation for iOS |

Sources: [.travis.yml:1-69]()

### AppVeyor Configuration

AppVeyor builds the engine for Windows and performs additional tests:

| Build Type | Purpose |
|------------|---------|
| windows32_cmake_test | Build tests using CMake for Windows 32-bit |
| android_cpp_tests | Build C++ tests for Android |
| android_lua_tests | Build Lua tests for Android |

Sources: [.appveyor.yml:4-16]()

## CI Pipeline Workflow

### Travis CI Pipeline

```mermaid
flowchart TD
    PR["Pull Request or Commit"]
    TravisInit["Travis CI Initialization"]
    BeforeInstall["before-install.sh"]
    RunScript["run-script.sh"]
    
    subgraph "Build Targets"
        Linux["linux Build"]
        MacCMake["mac_cmake Build"]
        iOSCMake["ios_cmake Build"]
        AndroidCMake["android_cmake Build"]
        AndroidLua["android_lua_cmake Build"]
        NewTests["*_new_test Builds"]
    end
    
    subgraph "Special Processing"
        BindingGen["Generate Binding Codes"]
        TemplateUpdate["Update cocos_files.json"]
        AutoPR["Create Auto PR for Bindings"]
    end
    
    PR --> TravisInit
    TravisInit --> BeforeInstall
    BeforeInstall --> RunScript
    
    RunScript --> Linux
    RunScript --> MacCMake
    RunScript --> iOSCMake
    RunScript --> AndroidCMake
    RunScript --> AndroidLua
    RunScript --> NewTests
    
    Linux --> BindingGen
    Linux --> TemplateUpdate
    BindingGen --> AutoPR
    TemplateUpdate --> AutoPR
```

Sources: [.travis.yml:70-74](), [tools/travis-scripts/before-install.sh:1-117](), [tools/travis-scripts/run-script.sh:1-338]()

### AppVeyor Pipeline

```mermaid
flowchart TD
    PR["Pull Request or Commit"]
    AppveyorInit["AppVeyor Initialization"]
    BeforeBuild["before-build.ps1"]
    Build["build.ps1"]
    
    subgraph "Build Targets"
        WinCMake["windows32_cmake_test"]
        AndroidCPP["android_cpp_tests"]
        AndroidLua["android_lua_tests"]
    end
    
    subgraph "Special Processing"
        SetupAndroid["setup_android.py"]
        DownloadDeps["Download Dependencies"]
        GenBindings["Generate Lua Bindings"]
    end
    
    PR --> AppveyorInit
    AppveyorInit --> BeforeBuild
    BeforeBuild --> DownloadDeps
    BeforeBuild --> SetupAndroid
    BeforeBuild --> GenBindings
    BeforeBuild --> Build
    
    Build --> WinCMake
    Build --> AndroidCPP
    Build --> AndroidLua
```

Sources: [.appveyor.yml:25-29](), [tools/appveyor-scripts/before-build.ps1:1-51](), [tools/appveyor-scripts/build.ps1:1-125]()

## Build Process Components

### Environment Setup

The environment setup scripts (`before-install.sh` for Travis and `before-build.ps1` for AppVeyor) perform the following tasks:

1. Install required system dependencies
2. Set up Android SDK and NDK when needed
3. Download engine dependencies
4. Configure environment variables for build scripts

For Android builds specifically, `setup_android.py` is used to:
- Download and install Android SDK tools
- Download Android NDK
- Install required Android SDK components
- Set up environment variables

Sources: [tools/travis-scripts/before-install.sh:11-77](), [tools/appveyor-scripts/setup_android.py:65-120]()

### Build Script Functions

The main build script `run-script.sh` contains specialized functions for each platform:

| Function | Purpose |
|----------|---------|
| `build_linux()` | Build the engine for Linux using CMake |
| `build_mac_cmake()` | Build the engine for macOS using CMake and Xcode |
| `build_ios_cmake()` | Build the engine for iOS using CMake and Xcode |
| `build_android_cmake()` | Build CPP tests for Android using Gradle |
| `build_android_lua_cmake()` | Build Lua tests for Android using Gradle |
| `genernate_binding_codes()` | Generate Lua binding code |
| `update_cocos_files()` | Update the template files JSON |

Sources: [tools/travis-scripts/run-script.sh:31-140]()

### Code Architecture Diagram

```mermaid
classDiagram
    class TravisBuild {
        +before-install.sh
        +run-script.sh
        +for-each-file-in-dir.sh
        +generate-template-files.py
    }
    
    class AppveyorBuild {
        +before-build.ps1
        +build.ps1
        +git_retry.py
    }
    
    class SharedScripts {
        +setup_android.py
    }
    
    class BuildTargets {
        +Linux
        +macOS
        +iOS
        +Android
        +Windows
    }
    
    class PullRequestLogic {
        +run_pull_request()
        +run_after_merge()
    }
    
    class BindingGeneration {
        +genernate_binding_codes()
        +generate_pull_request_for_binding_codes_and_cocosfiles()
    }
    
    TravisBuild --> SharedScripts
    AppveyorBuild --> SharedScripts
    TravisBuild --> BuildTargets
    AppveyorBuild --> BuildTargets
    TravisBuild --> PullRequestLogic
    TravisBuild --> BindingGeneration
```

Sources: [tools/travis-scripts/run-script.sh:196-337](), [tools/appveyor-scripts/build.ps1:42-124]()

## Pull Request vs. Main Branch Workflows

The CI pipeline behaves differently for pull requests versus direct commits to the main branch:

### Pull Request Workflow

For pull requests, the pipeline:
1. Executes the `run_pull_request()` function in `run-script.sh`
2. Builds and tests the code on all supported platforms
3. Ensures the PR doesn't break any existing functionality
4. Does NOT create automatic PRs for binding code changes

### Main Branch Workflow

After a merge to the main branch, the pipeline:
1. Executes the `run_after_merge()` function in `run-script.sh`
2. Generates new binding codes if necessary
3. Updates template files
4. Creates an automatic PR for binding code and template file changes

```mermaid
flowchart TD
    Commit["Code Commit"]
    IsPR{"Is Pull Request?"}
    
    subgraph "Pull Request Flow"
        PR_Build["Build & Test Only"]
        PR_Results["Report Results"]
    end
    
    subgraph "Main Branch Flow"
        Main_Build["Build & Test"]
        Gen_Bindings["Generate Binding Codes"]
        Update_Templates["Update Template Files"]
        Auto_PR["Create Automatic PR"]
    end
    
    Commit --> IsPR
    IsPR -->|Yes| PR_Build
    IsPR -->|No| Main_Build
    
    PR_Build --> PR_Results
    
    Main_Build --> Gen_Bindings
    Main_Build --> Update_Templates
    Gen_Bindings --> Auto_PR
    Update_Templates --> Auto_PR
```

Sources: [tools/travis-scripts/run-script.sh:196-337](), [tools/travis-scripts/before-install.sh:101-114]()

## Retry Mechanisms

Both Travis and AppVeyor configurations implement retry mechanisms for commands that might fail due to network issues or transient errors. This makes the CI process more robust:

1. In Travis scripts, the `do_retry()` function:
   - Retries a command up to 5 times with a 3-second wait between attempts
   - Used for Gradle builds and other network-dependent operations

2. In AppVeyor scripts:
   - The `Retry-Command` PowerShell function provides similar functionality
   - Gradlew builds are wrapped in this retry mechanism

3. For Git operations, the `git_retry.py` script:
   - Handles common transient Git errors
   - Implements exponential backoff
   - Retries operations up to 5 times by default

Sources: [tools/travis-scripts/run-script.sh:11-29](), [tools/appveyor-scripts/build.ps1:12-41](), [tools/appveyor-scripts/git_retry.py:14-42]()

## Automatic Code Generation

A key feature of the CI/CD pipeline is the ability to automatically generate binding code and create pull requests:

1. Lua binding generation:
   - The `genernate_binding_codes()` function runs the binding generator
   - Creates Lua binding code from C++ headers
   - Updates template files

2. Automatic PR creation:
   - The `generate_pull_request_for_binding_codes_and_cocosfiles()` function:
   - Creates a new branch with updated binding code
   - Commits changes with "[ci skip][AUTO]" tag
   - Pushes to a bot account
   - Creates a pull request to the main repo

This automation ensures that binding code is always in sync with C++ code changes.

Sources: [tools/travis-scripts/run-script.sh:107-194]()

## Artifact Storage

The CI scripts upload build artifacts for distribution and testing:

1. In AppVeyor:
   - APK files from Android builds
   - ZIP archives of Windows builds
   - Uses the `PushAndroidArtifacts` function and `Push-AppveyorArtifact` command

2. Travis CI artifacts:
   - Not explicitly pushed to Travis artifacts storage
   - Generated bindings are instead committed to GitHub via automated PRs

Sources: [tools/appveyor-scripts/build.ps1:43-47](), [tools/appveyor-scripts/build.ps1:117-120]()

## Best Practices for Developers

When working with the Cocos2d-x CI/CD pipeline, developers should:

1. Test locally before submitting PRs
2. Be aware that binding code will be auto-generated
3. Use "[ci skip]" in commit messages when changes don't require CI validation
4. Check CI logs for build failures on all platforms
5. Be patient with Android builds which typically take longer
6. Note that some branches are excluded from CI builds to save resources

Sources: [.travis.yml:85-93](), [.appveyor.yml:31-38]()

---

# Page: Debug Console

# Debug Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/base/CCConsole.cpp
- cocos/base/CCConsole.h
- tests/cpp-tests/Classes/ConsoleTest/ConsoleTest.cpp
- tests/cpp-tests/Classes/ConsoleTest/ConsoleTest.h

</details>



The Debug Console is a runtime debugging and monitoring tool in Cocos2d-x that allows developers to interact with a running application through a TCP-based console interface. It provides a command-line interface for executing commands that can inspect and modify the application state during execution, making it a valuable tool for debugging, testing, and runtime inspection.

For information about other development tools, see [Tools and Build System](#6).

## Overview

The Debug Console creates a TCP server within your Cocos2d-x application that listens for incoming connections. Developers can connect to this server using telnet or other TCP clients and execute various commands to monitor the application state, modify parameters, debug issues, and even upload files.

```mermaid
flowchart TD
    subgraph "Cocos2d-x Application"
        Director["Director"]
        Console["Debug Console"]
        Game["Game Components"]
    end
    
    subgraph "External Tools"
        Telnet["Telnet Client"]
        TCP["TCP Client"]
    end

    Director --> Console
    Console --> Game
    Telnet --> |"TCP Connection\n(port 5678)"| Console
    TCP --> |"Custom TCP Connection"| Console
```

Sources: [cocos/base/CCConsole.h:73-75](), [cocos/base/CCConsole.cpp:513-617]()

## Architecture

The Debug Console consists of several key components that work together to provide the debugging interface:

```mermaid
classDiagram
    class Console {
        -_commands: map
        -_fds: vector
        -_listenfd: int
        -_thread: thread
        -_running: bool
        +listenOnTCP(port: int): bool
        +addCommand(cmd: Command): void
        +log(buf: char*): void
        +stop(): void
    }
    
    class Command {
        -_name: string
        -_help: string
        -_callback: function
        -_subCommands: map
        +commandGeneric(fd: int, args: string): void
        +addSubCommand(subCmd: Command): void
    }
    
    class Utility {
        +trim(s: string): string
        +split(s: string, delim: char): vector~string~
        +sendToConsole(fd: int, buffer: void*, length: size_t): ssize_t
        +mydprintf(sock: int, format: char*, ...): ssize_t
    }
    
    Console o-- Command : contains
    Console --> Utility : uses
    Command --> Utility : uses
```

Sources: [cocos/base/CCConsole.h:79-112](), [cocos/base/CCConsole.h:114-168](), [cocos/base/CCConsole.cpp:479-503]()

The Console class is the main component that:
1. Creates a TCP server
2. Manages connections from clients
3. Parses and executes commands
4. Maintains a registry of available commands

The Command class represents a command that can be executed through the console, with:
1. Name and help text
2. Callback function for execution
3. Optional subcommands for hierarchical command structure

The Utility class provides helper functions for string manipulation, console communication, and other utility tasks.

## Initialization and Connection

### Starting the Console Server

The Debug Console is automatically created when the Director is initialized, but you need to start listening for connections explicitly:

```cpp
// Get the console instance
auto console = cocos2d::Director::getInstance()->getConsole();

// Start listening on TCP port 5678 (default)
console->listenOnTCP(5678);

// Optionally, set a specific binding address (e.g., for security)
console->setBindAddress("127.0.0.1");
```

Sources: [cocos/base/CCConsole.cpp:513-604](), [cocos/base/CCConsole.h:177-178]()

### Connecting to the Console

Once the console server is running, you can connect to it using telnet:

```
telnet localhost 5678
```

After connecting, you'll be presented with the console prompt (`> `) where you can type commands.

Sources: [cocos/base/CCConsole.cpp:601-602](), [tests/cpp-tests/Classes/ConsoleTest/ConsoleTest.cpp:103]()

## Command System

The Debug Console uses a command-based system with built-in commands and the ability to add custom commands.

```mermaid
flowchart LR
    Client["Telnet Client"] -->|"send command"| ConsoleServer["Console Server"]
    ConsoleServer -->|"parse command"| CommandRegistry["Command Registry"]
    CommandRegistry -->|"find command"| CommandExecution["Command Execution"]
    CommandExecution -->|"execute callback"| GameState["Game State Modification"]
    CommandExecution -->|"send response"| Client
```

Sources: [cocos/base/CCConsole.cpp:898-957](), [cocos/base/CCConsole.cpp:959-983]()

### Built-in Commands

The Debug Console comes with a comprehensive set of built-in commands:

| Command | Description | Subcommands |
|---------|-------------|-------------|
| `help` | Lists all available commands | None |
| `director` | Controls the game director | `pause`, `resume`, `stop`, `start`, `end` |
| `config` | Shows configuration information | None |
| `debugmsg` | Toggles debug message forwarding | `on`, `off` |
| `exit` | Closes the console connection | None |
| `fileutils` | File utility operations | `flush` |
| `fps` | Controls FPS display | `on`, `off` |
| `projection` | Sets or displays projection mode | `2d`, `3d` |
| `resolution` | Changes or displays window resolution | None |
| `scenegraph` | Shows scene graph information | None |
| `texture` | Texture cache operations | `flush` |
| `touch` | Simulates touch events | `tap`, `swipe` |
| `upload` | Uploads files to the application | None |
| `version` | Displays version information | None |
| `allocator` | Shows allocator diagnostics | None |

Sources: [cocos/base/CCConsole.cpp:1020-1127](), [cocos/base/CCConsole.cpp:1133-1547]()

### Command Examples

Here are some examples of using the built-in commands:

```
// List all available commands
> help

// Show current FPS setting
> fps

// Turn on FPS display
> fps on

// Pause the director
> director pause

// Show configuration information
> config

// Show scene graph
> scenegraph

// Change resolution
> resolution 1280 720 0

// Simulate a touch at (100, 100)
> touch tap 100 100

// Show version information
> version
```

Sources: [cocos/base/CCConsole.cpp:1133-1547]()

## Adding Custom Commands

You can extend the Debug Console by adding your own custom commands:

```cpp
// Get the console instance
auto console = Director::getInstance()->getConsole();

// Create and add a simple command
Console::Command command("mycommand", "Description of my command", 
    [](int fd, const std::string& args) {
        // Command implementation
        Console::Utility::mydprintf(fd, "My command executed with args: %s\n", args.c_str());
    }
);
console->addCommand(command);

// Create a command with subcommands
Console::Command cmdWithSub("parent", "Parent command");
Console::Command subCmd("child", "Child command", 
    [](int fd, const std::string& args) {
        // Subcommand implementation
        Console::Utility::mydprintf(fd, "Child command executed\n");
    }
);
console->addSubCommand("parent", subCmd);
```

Sources: [cocos/base/CCConsole.h:186-188](), [cocos/base/CCConsole.cpp:630-655](), [tests/cpp-tests/Classes/ConsoleTest/ConsoleTest.cpp:76-85]()

## Command Implementation Flow

When a command is received, the Debug Console processes it through several steps:

```mermaid
sequenceDiagram
    participant Client as "Telnet Client"
    participant Console as "Console"
    participant Parser as "Command Parser"
    participant Command as "Command Object"
    participant Director as "Director"
    
    Client->>Console: Send command text
    Console->>Parser: parseCommand()
    Parser->>Parser: split into command and args
    Parser->>Console: performCommand()
    Console->>Command: Find command in registry
    Console->>Command: commandGeneric()
    Command->>Command: Parse subcommands if any
    
    alt Game thread required
        Command->>Director: Schedule on game thread
        Director->>Command: Execute callback
    else Direct execution
        Command->>Command: Execute callback
    end
    
    Command->>Client: Send response
    Console->>Client: Send prompt
```

Sources: [cocos/base/CCConsole.cpp:898-957](), [cocos/base/CCConsole.cpp:959-983](), [cocos/base/CCConsole.cpp:434-473]()

## File Upload Feature

The Debug Console includes a file upload feature that allows uploading files to the application's writable directory:

```mermaid
flowchart TD
    Client["Telnet Client"] -->|"upload filename"| Console["Console"]
    Console -->|"Receive base64 data"| Decoder["Base64 Decoder"]
    Decoder -->|"Decoded binary data"| FileSystem["File System"]
    FileSystem -->|"Write file"| WritableDir["Writable Directory"]
```

Sources: [cocos/base/CCConsole.cpp:1464-1541](), [tests/cpp-tests/Classes/ConsoleTest/ConsoleTest.cpp:113-264]()

To upload a file using telnet:
1. Connect to the console using telnet
2. Type `upload filename` where filename is the name to save the file as
3. Paste the base64-encoded content of the file
4. End with a newline

The file will be saved to the application's writable directory.

## Debugging Messages

You can send debug messages to all connected console clients using the `log` function:

```cpp
// In your code
cocos2d::log("Debug message: %d", someValue);
```

To control whether debug messages are displayed:
```
// In the console
> debugmsg on    // Enable debug messages
> debugmsg off   // Disable debug messages
```

Sources: [cocos/base/CCConsole.cpp:122-198](), [cocos/base/CCConsole.cpp:705-712](), [cocos/base/CCConsole.cpp:1152-1160]()

## Security Considerations

The Debug Console opens a TCP port that anyone can connect to if they know the IP address and port. In production builds, you should either:

1. Disable the Debug Console completely
2. Set a specific bind address (e.g., localhost) to prevent external connections
3. Implement authentication for console connections

```cpp
// Restrict connections to localhost only
console->setBindAddress("127.0.0.1");
```

Sources: [cocos/base/CCConsole.h:208-208](), [cocos/base/CCConsole.cpp:714-717]()

## Example: Creating a Test Case

Here's an example of how to create a test case that uses a custom command:

```cpp
class ConsoleTest : public TestCase {
public:
    void onEnter() override {
        TestCase::onEnter();
        
        // Get the console instance
        auto console = Director::getInstance()->getConsole();
        
        // Add a custom command
        Console::Command command("test", "Test command", 
            [](int fd, const std::string& args) {
                Console::Utility::mydprintf(fd, "Test command executed with args: %s\n", args.c_str());
            }
        );
        console->addCommand(command);
    }
};
```

Sources: [tests/cpp-tests/Classes/ConsoleTest/ConsoleTest.cpp:73-85]()

## Internal Implementation Details

The Debug Console runs in a separate thread that:
1. Listens for incoming connections
2. Accepts new clients
3. Reads commands from connected clients
4. Dispatches commands to appropriate handlers
5. Sends responses back to clients

It uses non-blocking I/O with `select()` to handle multiple clients simultaneously.

Sources: [cocos/base/CCConsole.cpp:727-845](), [cocos/base/CCConsole.cpp:851-896]()

## Conclusion

The Debug Console is a powerful tool for runtime debugging and monitoring of Cocos2d-x applications. It provides a convenient way to inspect and modify the application state during development and testing. By understanding its capabilities and how to extend it with custom commands, developers can significantly improve their debugging workflow.

---

# Page: Project Organization

# Project Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/CMakeLists.txt
- cocos/scripting/lua-bindings/manual/lua_module_register.h
- external/config.json
- setup.py
- templates/cocos2dx_files.json
- tests/cpp-empty-test/.cocos-project.json
- tests/cpp-tests/.cocos-project.json
- tests/cpp-tests/Classes/controller.cpp
- tests/cpp-tests/Classes/controller.h
- tests/cpp-tests/Classes/tests.h
- tests/lua-empty-test/.cocos-project.json
- tests/lua-tests/.cocos-project.json

</details>



This page explains how projects are structured in Cocos2d-x, including the templating system, configuration files, and directory conventions. Understanding this organization is essential for effectively creating, maintaining, and building Cocos2d-x projects. For information about building projects with the build system, see [Build System](#6.2), and for details on the command-line tools for project management, see [Cocos2d-console](#6.1).

## Environment Variables and Initial Setup

Cocos2d-x relies on several environment variables to locate resources and tools. These variables are set during installation using the `setup.py` script.

```mermaid
flowchart TD
    subgraph "Environment Variables"
        COCOS_X_ROOT["COCOS_X_ROOT<br>(Engine Root Directory)"]
        COCOS_CONSOLE_ROOT["COCOS_CONSOLE_ROOT<br>(Console Tools Directory)"]
        COCOS_TEMPLATES_ROOT["COCOS_TEMPLATES_ROOT<br>(Templates Directory)"]
        ANDROID_SDK_ROOT["ANDROID_SDK_ROOT<br>(Optional - Android SDK)"]
        NDK_ROOT["NDK_ROOT<br>(Optional - Android NDK)"]
    end
    
    Setup["setup.py"] --> COCOS_X_ROOT
    Setup --> COCOS_CONSOLE_ROOT
    Setup --> COCOS_TEMPLATES_ROOT
    Setup --> ANDROID_SDK_ROOT
    Setup --> NDK_ROOT
    
    COCOS_TEMPLATES_ROOT --> Templates["Project Templates"]
    COCOS_CONSOLE_ROOT --> Tools["cocos Command-line Tools"]
    
    Templates --> NewProject["New Project Creation"]
    Tools --> NewProject
```

Sources: [setup.py:58-62](), [setup.py:448-513]()

The environment setup is handled automatically by the `setup.py` script, which:
- Sets `COCOS_X_ROOT` pointing to the root directory of the Cocos2d-x installation
- Sets `COCOS_CONSOLE_ROOT` pointing to the console tools directory
- Sets `COCOS_TEMPLATES_ROOT` pointing to the templates directory
- Optionally sets Android-related variables if developing for Android

## Project Configuration File

Every Cocos2d-x project contains a `.cocos-project.json` file that defines its structure, type, and platform-specific settings.

Example structure of a `.cocos-project.json` file:

```json
{
    "win32_cfg": {
        "project_path": "proj.win32",
        "project_name": "project-name"
    },
    "ios_cfg": {
        "project_path": "proj.ios",
        "project_name": "project-name"
    },
    "project_type": "cpp",
    "android_cfg": {
        "project_path": "proj.android",
        "studio_proj_path": "proj.android-studio"
    },
    "engine_dir": "../../"
}
```

This configuration file is used by the Cocos2d-console tools to:
- Identify the project type (C++, Lua, JS)
- Locate platform-specific project files
- Determine the relative path to the engine
- Set project names for different platforms

Sources: [tests/cpp-empty-test/.cocos-project.json:1-24](), [tests/cpp-tests/.cocos-project.json:1-24](), [tests/lua-empty-test/.cocos-project.json:1-29](), [tests/lua-tests/.cocos-project.json:1-29]()

## Project Structure Overview

Cocos2d-x projects follow a standardized directory structure that organizes source code, resources, and platform-specific project files.

```mermaid
flowchart TD
    Root["Project Root"] --> Classes["Classes/<br>(C++ Source Code)"]
    Root --> Resources["Resources/<br>(Game Assets)"]
    Root --> ProjDirs["Platform-specific<br>Project Directories"]
    
    ProjDirs --> ProjWin["proj.win32/<br>(Visual Studio)"]
    ProjDirs --> ProjIOS["proj.ios/<br>(Xcode - iOS)"]
    ProjDirs --> ProjMac["proj.mac/<br>(Xcode - macOS)"]
    ProjDirs --> ProjAndroid["proj.android/<br>(Eclipse)"]
    ProjDirs --> ProjAndroidStudio["proj.android-studio/<br>(Android Studio)"]
    ProjDirs --> ProjLinux["proj.linux/<br>(CMake)"]
    
    Classes --> AppDelegate["AppDelegate<br>(Application Entry)"]
    Classes --> GameClasses["Game-specific<br>Classes"]
    
    Resources --> Images["Images"]
    Resources --> Sounds["Sounds"]
    Resources --> Fonts["Fonts"]
    Resources --> DataFiles["Data Files"]
    
    Root --> CocosProjJson[".cocos-project.json<br>(Project Configuration)"]
```

Sources: [tests/cpp-tests/.cocos-project.json:2-22](), [tests/lua-tests/.cocos-project.json:2-27]()

## Template System

The template system provides starter projects that serve as the foundation for new Cocos2d-x applications. Templates are stored in the `templates` directory, which is referenced by the `COCOS_TEMPLATES_ROOT` environment variable.

```mermaid
flowchart TD
    subgraph "Template System"
        TemplatesRoot["templates/"] --> CPPTemplates["cpp-template-default/<br>C++ Templates"]
        TemplatesRoot --> LuaTemplates["lua-template-default/<br>Lua Templates"]
        TemplatesRoot --> JSTemplates["js-template-default/<br>JavaScript Templates"]
        TemplatesRoot --> CocosList["cocos2dx_files.json<br>(Engine Files Manifest)"]
    end
    
    subgraph "Console Tools"
        CocosCmd["cocos command"] --> CreateCmd["cocos new"]
    end
    
    CreateCmd --> |"Uses templates to<br>create new projects"| TemplatesRoot
    
    CPPTemplates --> |"Copy"| NewCPPProject["New C++ Project"]
    LuaTemplates --> |"Copy"| NewLuaProject["New Lua Project"]
    JSTemplates --> |"Copy"| NewJSProject["New JS Project"]
    CocosList --> |"Lists files to<br>include from engine"| NewCPPProject
    CocosList --> |"Lists files to<br>include from engine"| NewLuaProject
    CocosList --> |"Lists files to<br>include from engine"| NewJSProject
```

Sources: [templates/cocos2dx_files.json:1-1000](), [setup.py:493-513]()

The `cocos2dx_files.json` is a comprehensive manifest that lists all the engine files that should be included when creating a new project. This ensures that projects have access to all necessary engine components.

## Project Types and Scripting Interfaces

Cocos2d-x supports multiple programming language interfaces for development:

```mermaid
flowchart TD
    subgraph "Project Types"
        CPP["C++ Projects"]
        Lua["Lua Projects"]
        JS["JavaScript Projects"]
    end
    
    subgraph "Engine Core (C++)"
        CoreEngine["Cocos2d-x Engine<br>C++ Implementation"]
    end
    
    subgraph "Bindings"
        LuaBindings["Lua Bindings"]
        JSBindings["JavaScript Bindings"]
    end
    
    CoreEngine --> CPP
    CoreEngine --> LuaBindings --> Lua
    CoreEngine --> JSBindings --> JS
```

Sources: [cocos/scripting/lua-bindings/CMakeLists.txt:1-191](), [cocos/scripting/lua-bindings/manual/lua_module_register.h:1-34]()

Different project types use different configuration approaches:

| Project Type | Configuration | Scripting Engine | Main File |
| ------------ | ------------ | ---------------- | --------- |
| C++ | Native C++ with direct engine access | None (direct C++) | `AppDelegate.cpp` |
| Lua | C++ core with Lua bindings | Lua | `main.lua` |
| JavaScript | C++ core with JS bindings | JavaScript (JSB) | `main.js` |

Sources: [tests/cpp-empty-test/.cocos-project.json:14](), [tests/lua-empty-test/.cocos-project.json:17-18]()

## Test Organization

The test projects in Cocos2d-x demonstrate the recommended project organization patterns and provide examples for various engine features.

```mermaid
classDiagram
    class TestList {
        +std::string _childTestNames
        +std::vector<callbackFunction> _testCallbacks
        +runThisTest()
        +addTest(name, callback)
    }
    
    class TestSuite {
        +std::string _childTestNames
        +std::vector<callbackFunction> _testCallbacks
        +runThisTest()
        +addTestCase(name, callback)
    }
    
    class TestCase {
        +TestSuite* _parentTest
        +runThisTest()
        +getDuration()
        +getTestCaseName()
    }
    
    TestList <-- TestSuite: parent-child
    TestSuite <-- TestCase: parent-child
```

Sources: [tests/cpp-tests/Classes/controller.h:34-36](), [tests/cpp-tests/Classes/controller.cpp:41-131](), [tests/cpp-tests/Classes/tests.h:1-121]()

The tests are organized hierarchically:
- `TestList`: A top-level collection of test categories
- `TestSuite`: A group of related test cases
- `TestCase`: Individual tests demonstrating specific functionality

This hierarchical organization is also recommended for structuring large Cocos2d-x projects, with logical grouping of related features.

## Third-Party Libraries Management

Cocos2d-x manages third-party dependencies through a separate repository, referenced by the `external/config.json` file.

```mermaid
flowchart LR
    subgraph "Project Structure"
        ProjectRoot["Project Root"]
        External["external/"]
        Config["external/config.json"]
    end
    
    subgraph "Remote Repository"
        ThirdPartyRepo["cocos2d-x-3rd-party-libs-bin"]
    end
    
    Config --> |"References"| ThirdPartyRepo
    ThirdPartyRepo --> |"Downloaded to"| External
```

Sources: [external/config.json:1-10]()

The `external/config.json` file contains:
- The version of third-party libraries
- The repository name where libraries are stored
- The parent repository URL
- Optional directory moving instructions

## Platform-Specific Project Files

Each platform supported by Cocos2d-x has its own project directory with specific build files and settings.

| Platform | Directory | Build System | IDE |
| -------- | --------- | ----------- | --- |
| Windows | proj.win32 | Visual Studio | Visual Studio |
| iOS | proj.ios | Xcode | Xcode |
| macOS | proj.mac | Xcode | Xcode |
| Android (legacy) | proj.android | Ant | Eclipse |
| Android (modern) | proj.android-studio | Gradle | Android Studio |
| Linux | proj.linux | CMake | Various |

Sources: [tests/cpp-tests/.cocos-project.json:2-22](), [tests/lua-tests/.cocos-project.json:2-27]()

## Common Directory Structure of a Cocos2d-x Project

A typical Cocos2d-x project has this structure:

```
project-root/
├── Classes/                  # C++ source code
│   ├── AppDelegate.cpp       # Application entry point
│   ├── AppDelegate.h
│   └── [Game-specific .cpp/.h files]
├── Resources/                # Game assets
│   ├── fonts/
│   ├── images/
│   ├── music/
│   ├── sfx/
│   └── [Other asset files]
├── proj.win32/              # Windows project files
├── proj.ios/                # iOS project files
├── proj.mac/                # macOS project files
├── proj.android/            # Eclipse Android project
├── proj.android-studio/     # Android Studio project
├── proj.linux/              # Linux project files
└── .cocos-project.json      # Project configuration
```

For Lua or JavaScript projects, additional directories for scripts are included:

```
# For Lua projects
project-root/
├── src/                     # Lua script files
│   └── main.lua             # Lua entry point
├── res/                     # Resources
└── [Platform project directories]

# For JavaScript projects
project-root/
├── src/                     # JavaScript files
│   └── main.js              # JavaScript entry point
├── res/                     # Resources
└── [Platform project directories]
```

Sources: [tests/lua-empty-test/.cocos-project.json:17-18](), [tests/cpp-empty-test/.cocos-project.json:14]()

## Summary

Cocos2d-x's project organization is designed to support cross-platform development while maintaining clear separation between:

1. Game-specific code (in `Classes/`)
2. Resources (in `Resources/` or `res/`)
3. Platform-specific project files (in `proj.*` directories)
4. Scripting code (for Lua/JS projects, in `src/`)

The `.cocos-project.json` file serves as the central configuration that ties these elements together, letting the Cocos2d-console tools correctly handle the project across different platforms. The template system provides consistent starting points for new projects, ensuring proper organization from the beginning.