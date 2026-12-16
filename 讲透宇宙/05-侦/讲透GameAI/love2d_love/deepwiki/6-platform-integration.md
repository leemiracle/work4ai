<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 6 Platform Integration · fetched 2026-11-12 -->

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- extra/windows/love.rc
- platform/unix/love.6
- platform/xcode/ios/love-ios.plist
- platform/xcode/liblove.xcodeproj/project.pbxproj
- platform/xcode/love.xcodeproj/project.pbxproj
- platform/xcode/macosx/liblove-macosx.plist
- platform/xcode/macosx/love-macosx.plist
- readme-iOS.rtf
- readme.md
- src/common/config.h
- src/common/version.h
- src/love.cpp
- src/modules/event/sdl/Event.cpp
- src/modules/love/boot.lua
- src/modules/love/callbacks.lua
- src/modules/love/love.cpp
- src/modules/window/Window.cpp
- src/modules/window/Window.h
- src/modules/window/sdl/Window.cpp
- src/modules/window/sdl/Window.h
- src/modules/window/wrap_Window.cpp
- src/modules/window/wrap_Window.h

</details>



Platform integration in LÖVE refers to how the game engine interfaces with different operating systems (Windows, macOS, Linux, Android, iOS). This includes window management, event handling, file system access, graphics backend selection, and platform-specific features. For information about specific subsystems like window management or event handling, see [Window and Event System](#6.1).

## Architecture Overview

LÖVE achieves cross-platform functionality primarily through SDL3 (Simple DirectMedia Layer), which provides abstraction for window management, input handling, and other platform-specific interactions.

### Platform Integration Architecture

```mermaid
graph TD
    subgraph "User Code"
        Game["Game Code (Lua)"]
    end
    
    subgraph "LÖVE API Layer"
        LuaAPI["LÖVE Lua API"]
        Game --> LuaAPI
        LuaAPI --> WindowAPI["love.window"]
        LuaAPI --> EventAPI["love.event"]
        LuaAPI --> GraphicsAPI["love.graphics"]
        LuaAPI --> FilesystemAPI["love.filesystem"]
    end
    
    subgraph "LÖVE Module Layer"
        WindowAPI --> WindowModule["Window Module"]
        EventAPI --> EventModule["Event Module"]
        GraphicsAPI --> GraphicsModule["Graphics Module"]
        FilesystemAPI --> FilesystemModule["Filesystem Module"]
    end
    
    subgraph "Platform Abstraction Layer"
        WindowModule --> SDLWindow["SDLWindow"]
        EventModule --> SDLEvent["SDLEvent"]
        GraphicsModule --> GraphicsBackends["Graphics Backends"]
        FilesystemModule --> PhysFS["PhysFS"]
        
        SDLWindow --> SDL["SDL3"]
        SDLEvent --> SDL
        GraphicsBackends --> OpenGL["OpenGL Backend"]
        GraphicsBackends --> Vulkan["Vulkan Backend"]
        GraphicsBackends --> Metal["Metal Backend"]
    end
    
    subgraph "Operating System Layer"
        SDL --> PlatformCode["Platform APIs"]
        OpenGL --> PlatformCode
        Vulkan --> PlatformCode
        Metal --> PlatformCode
        PhysFS --> PlatformCode
        
        PlatformCode --> Windows["Windows"]
        PlatformCode --> MacOS["macOS"]
        PlatformCode --> Linux["Linux"]
        PlatformCode --> Android["Android"]
        PlatformCode --> iOS["iOS"]
    end
```

Sources: [src/common/config.h:23-133](), [src/modules/window/sdl/Window.h:39-194](), [CMakeLists.txt:31-223]()

## Platform Detection

LÖVE detects the platform at compile time using preprocessor macros defined in `config.h`:

```mermaid
graph TD
    subgraph "Platform Detection in config.h"
        PlatformCheck["Platform Check"]
        PlatformCheck --> WindowsCheck["#if defined(WIN32) || defined(_WIN32)"]
        PlatformCheck --> LinuxCheck["#if defined(linux) || defined(__linux)"]
        PlatformCheck --> AndroidCheck["#if defined(__ANDROID__)"]
        PlatformCheck --> AppleCheck["#if defined(__APPLE__)"]

        WindowsCheck --> LOVE_WINDOWS["LOVE_WINDOWS"]
        LinuxCheck --> LOVE_LINUX["LOVE_LINUX"]
        AndroidCheck --> LOVE_ANDROID["LOVE_ANDROID"]

        AppleCheck --> TargetCheck["#include <TargetConditionals.h>"]
        TargetCheck --> iOSCheck["#if TARGET_OS_IPHONE"]
        TargetCheck --> MacOSCheck["#elif TARGET_OS_MAC"]

        iOSCheck --> LOVE_IOS["LOVE_IOS"]
        MacOSCheck --> LOVE_MACOS["LOVE_MACOS"]
    end
    
    subgraph "Graphics Backend Selection"
        LOVE_WINDOWS & LOVE_LINUX & LOVE_ANDROID --> LOVE_GRAPHICS_VULKAN
        LOVE_MACOS & LOVE_IOS --> LOVE_GRAPHICS_METAL
    end
```

Sources: [src/common/config.h:24-59](), [src/common/config.h:126-132]()

## Window Management

The Window module handles creating and managing the game window across different platforms. It's implemented as an abstract `Window` class with an SDL-specific implementation (`SDLWindow`).

### Window Class Hierarchy

```mermaid
classDiagram
    class Window {
        <<abstract>>
        +setWindow(width, height, settings)
        +getWindow(width, height, settings)
        +setFullscreen(fullscreen, fstype)
        +getDisplayCount()
        +showMessageBox(title, message, type)
        +setVSync(vsync)
        +getVSync()
        +setDisplaySleepEnabled(enable)
        +toPixels(x)
        +fromPixels(x)
    }
    
    class SDLWindow {
        -SDL_Window* window
        -SDL_GLContext glcontext
        -metalView
        -createWindowAndContext()
        -updateSettings()
        +setWindow(width, height, settings)
        +getWindow(width, height, settings)
        +setFullscreen(fullscreen, fstype)
        +getDisplayCount()
        +showMessageBox(title, message, type)
    }
    
    Window <|-- SDLWindow
    
    class WindowSettings {
        +fullscreen: bool
        +fstype: FullscreenType
        +vsync: int
        +msaa: int
        +stencil: bool
        +depth: bool
        +resizable: bool
        +minwidth: int
        +minheight: int
        +borderless: bool
        +centered: bool
        +displayindex: int
        +usedpiscale: bool
        +refreshrate: int
        +x: int
        +y: int
    }
    
    SDLWindow --> WindowSettings: uses
```

Sources: [src/modules/window/Window.h:54-262](), [src/modules/window/sdl/Window.h:39-194](), [src/modules/window/sdl/Window.cpp:77-459]()

### Window Creation Process

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant API as love.window API
    participant SDLWindow as SDLWindow class
    participant SDL as SDL3
    participant OS as OS Window System
    
    Game->>API: love.window.setMode(width, height, settings)
    API->>SDLWindow: setWindow(width, height, settings)
    
    SDLWindow->>SDLWindow: Process settings
    SDLWindow->>SDL: Create window flags
    
    alt New window needed
        SDLWindow->>SDLWindow: createWindowAndContext()
        SDLWindow->>SDL: SDL_CreateWindow()
        SDL->>OS: Create OS window
        
        alt OpenGL renderer
            SDLWindow->>SDL: SDL_GL_CreateContext()
            SDL->>OS: Create OpenGL context
        else Metal renderer
            SDLWindow->>SDL: SDL_Metal_CreateView()
        else Vulkan renderer
            SDLWindow->>SDL: Set Vulkan window flag
        end
    else Update existing window
        SDLWindow->>SDL: SDL_SetWindowSize()
        SDLWindow->>SDL: SDL_SetWindowFullscreen()
        SDLWindow->>SDL: Update window properties
    end
    
    SDLWindow->>SDLWindow: updateSettings()
    SDLWindow->>API: Return result
    API->>Game: Return success/failure
```

Sources: [src/modules/window/sdl/Window.cpp:480-691](), [src/modules/window/sdl/Window.cpp:286-453]()

## Event Handling

The Event module processes system events (keyboard, mouse, touch, etc.) and makes them available to Lua code.

### Event Handling Flow

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant SDL as SDL3
    participant SDLEvent as SDLEvent class
    participant EventQueue as Event Queue
    participant Game as Game Code
    
    OS->>SDL: Generate OS event
    
    alt With pump()
        Game->>SDLEvent: love.event.pump()
        SDLEvent->>SDL: SDL_WaitEventTimeout() / SDL_PollEvent()
    end
    
    SDL->>SDLEvent: Return SDL_Event
    SDLEvent->>SDLEvent: convert(SDL_Event)
    SDLEvent->>EventQueue: Push converted Message
    
    Game->>EventQueue: love.event.poll()
    EventQueue->>Game: Return event messages
    
    opt Handle events
        Game->>Game: Call event callbacks (love.keypressed, etc.)
    end
```

Sources: [src/modules/event/sdl/Event.cpp:112-209](), [src/modules/event/sdl/Event.cpp:222-582]()

### Event Conversion

The SDL implementation of the Event module converts SDL events to LÖVE event messages. The conversion process handles various event types:

- Keyboard events
- Mouse events
- Touch events
- Joystick/gamepad events
- Window events
- System events

```mermaid
flowchart TD
    SDLEvent["SDL_Event"] --> Convert["convert() method"]
    
    Convert --> KeyboardEvents["Keyboard Events:
    - keypressed
    - keyreleased
    - textinput
    - textedited"]
    
    Convert --> MouseEvents["Mouse Events:
    - mousemoved
    - mousepressed
    - mousereleased
    - wheelmoved"]
    
    Convert --> TouchEvents["Touch Events:
    - touchpressed
    - touchreleased
    - touchmoved"]
    
    Convert --> WindowEvents["Window Events:
    - focus gained/lost
    - visible/hidden
    - resize
    - minimize/maximize"]
    
    Convert --> SystemEvents["System Events:
    - quit
    - lowmemory
    - displayrotated"]
    
    Convert --> OtherEvents["Other Events:
    - joystick/gamepad
    - dropfile
    - directory dropped"]
    
    KeyboardEvents & MouseEvents & TouchEvents & WindowEvents & SystemEvents & OtherEvents --> Message["LÖVE Message Object"]
```

Sources: [src/modules/event/sdl/Event.cpp:222-582](), [src/modules/event/sdl/Event.cpp:584-713]()

## Graphics Backend Selection

LÖVE selects the appropriate graphics backend based on the platform:

```mermaid
flowchart TD
    Platform["Platform Detection"] --> Backend["Graphics Backend Selection"]
    
    Backend --> OpenGL["OpenGL Backend
    (All platforms)"]
    
    Backend -->|"if LOVE_GRAPHICS_VULKAN defined"| Vulkan["Vulkan Backend
    (Windows, Linux, Android)"]
    
    Backend -->|"if LOVE_GRAPHICS_METAL defined"| Metal["Metal Backend
    (macOS, iOS)"]
    
    OpenGL & Vulkan & Metal --> Graphics["LÖVE Graphics Module"]
```

Sources: [src/common/config.h:126-132](), [src/modules/window/sdl/Window.cpp:366-424](), [CMakeLists.txt:626-709]()

## Multi-Platform Build System

LÖVE's build system is designed to support multiple platforms:

```mermaid
flowchart TD
    BuildSystem["LÖVE Build System"] --> CMake["CMake Configuration"]
    BuildSystem --> XcodeProj["Xcode Projects"]
    
    CMake --> LinuxBuild["Linux/Unix Build"]
    CMake --> WindowsBuild["Windows Build (with Megasource)"]
    
    XcodeProj --> MacOSBuild["macOS Build"]
    XcodeProj --> iOSBuild["iOS Build"]
    
    LinuxBuild & WindowsBuild & MacOSBuild & iOSBuild --> Deps["Platform Dependencies"]
    
    Deps --> SDL3["SDL3"]
    Deps --> Graphics["Graphics APIs:
    - OpenGL
    - Vulkan
    - Metal"]
    Deps --> Audio["Audio:
    - OpenAL"]
    Deps --> Others["Other Dependencies:
    - Lua/LuaJIT
    - FreeType
    - etc."]
```

Sources: [CMakeLists.txt:21-223](), [platform/xcode/love.xcodeproj/project.pbxproj:1-68]()

## Mobile Platform Support

LÖVE provides special handling for mobile platforms (Android and iOS):

### Mobile-Specific Features

1. **Touch Input**: Handles touch events differently from mouse events
2. **Screen Orientation**: Manages orientation changes
3. **App Lifecycle**: Handles app going into background/foreground
4. **Safe Area**: Accounts for notches, system UI bars
5. **Platform-Specific Filesystem**: Different filesystem access rules

```mermaid
flowchart TD
    MobilePlatform["Mobile Platform Integration"] --> TouchInput["Touch Input Handling"]
    MobilePlatform --> AppLifecycle["App Lifecycle Management"]
    MobilePlatform --> OrientationChanges["Screen Orientation Changes"]
    MobilePlatform --> SafeArea["Safe Area Handling"]
    MobilePlatform --> FileAccess["Platform-Specific File Access"]
    
    AppLifecycle --> Background["Background Events"]
    AppLifecycle --> Foreground["Foreground Events"]
    
    OrientationChanges --> Portrait["Portrait Mode"]
    OrientationChanges --> Landscape["Landscape Mode"]
    
    SafeArea --> Notch["Notch Detection"]
    SafeArea --> SystemUI["System UI Avoidance"]
    
    FileAccess --> AndroidFiles["Android Storage Access"]
    FileAccess --> iOSFiles["iOS File Providers"]
```

Sources: [src/modules/window/sdl/Window.cpp:84-105](), [src/modules/event/sdl/Event.cpp:84-109](), [src/modules/event/sdl/Event.cpp:364-410](), [src/modules/window/sdl/Window.cpp:1017-1041]()

## Platform-Specific Entry Points

LÖVE has different entry points for each platform:

```mermaid
flowchart TD
    MainEntry["Platform-Specific Entry"] --> Run["love.run() in Lua"]
    
    MainEntry --> Windows["Windows Entry
    (main.cpp)"]
    MainEntry --> MacOS["macOS Entry
    (SDLMain.m)"]
    MainEntry --> Linux["Linux Entry
    (main.cpp)"]
    MainEntry --> Android["Android Entry
    (Android specific)"]
    MainEntry --> iOS["iOS Entry
    (iOS specific)"]
    
    Windows & MacOS & Linux & Android & iOS --> Boot["love.boot()"]
    Boot --> Run
```

Sources: [src/love.cpp:305-335](), [src/modules/love/boot.lua:43-435]()

## Conclusion

LÖVE's platform integration is primarily built on SDL3, which provides a consistent API across different operating systems. The modular design with abstract interfaces (like the Window and Event modules) allows for platform-specific implementations while maintaining a consistent API for Lua game code.

The platform-specific differences are handled through:
1. Conditional compilation with platform detection macros
2. Platform-specific implementations of modules
3. Dedicated platform directories in the source tree
4. Graphics backend selection based on the platform

This architecture allows LÖVE to run on multiple platforms while presenting a consistent API to game developers.

---

