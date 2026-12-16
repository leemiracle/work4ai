<!-- source: DeepWiki mcp.deepwiki.com · repo cocos2d/cocos2d-x · page 1 Overview · fetched 2026-11-12 -->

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

