<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · page 9 Cross-Platform Support · fetched 2026-11-12 -->

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework.Content.Pipeline/MonoGame.Framework.Content.Pipeline.csproj
- MonoGame.Framework.Content.Pipeline/README.md
- MonoGame.Framework.DesktopGL.sln
- MonoGame.Framework.WindowsDX.sln
- MonoGame.Framework/MonoGame.Framework.Android.targets
- MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj
- MonoGame.Framework/MonoGame.Framework.DesktopGL.targets
- MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj
- MonoGame.Framework/MonoGame.Framework.WindowsDX.targets
- MonoGame.Framework/MonoGame.Framework.iOS.targets
- Tools/MonoGame.Content.Builder.Editor/MonoGame.Content.Builder.Editor.Linux.csproj
- Tools/MonoGame.Content.Builder.Editor/MonoGame.Content.Builder.Editor.Mac.csproj
- Tools/MonoGame.Content.Builder.Editor/MonoGame.Content.Builder.Editor.Windows.csproj
- Tools/MonoGame.Content.Builder.Task/MonoGame.Content.Builder.Task.csproj
- Tools/MonoGame.Content.Builder/MonoGame.Content.Builder.csproj
- Tools/MonoGame.Tools.Tests/MonoGame.Tools.Tests.csproj

</details>



This page explains how MonoGame achieves cross-platform compatibility and details the per-platform project and backend matrix. MonoGame enables platform-agnostic game development while maintaining efficient, direct access to platform-specific windowing, input, and graphics subsystems.

For detailed breakdowns of specific target tiers, refer to the following child pages:
- Desktop Platforms: See [Desktop Platforms (Windows, macOS, Linux)](#9.1)
- Mobile Platforms: See [Mobile Platforms (iOS, Android)](#9.2)
- Graphics Backends: See [Graphics Backends: OpenGL and DirectX](#9.3)
- Native Layer: See [Native Layer (Vulkan, DirectX 12, SDL)](#9.4)

## Project and Backend Matrix

MonoGame uses dedicated MSBuild projects and conditional targets to bundle runtime implementations for each platform category. The primary runtime projects include `MonoGame.Framework.DesktopGL.csproj` [MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj:1-95]() and `MonoGame.Framework.WindowsDX.csproj` [MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj:1-83]().

```mermaid
flowchart TD
    subgraph "MonoGame.Framework Projects"
        WindowsDX["WindowsDX\n(SharpDX / WinForms)"]
        DesktopGL["DesktopGL\n(SDL2 / OpenGL)"]
        Mobile["Mobile Projects\n(iOS / Android)"]
    end
    
    subgraph "Graphics Backends"
        DX11["DirectX 11"]
        OGL["OpenGL / OpenGL ES"]
        Vulkan["Vulkan (Native Layer)"]
    end
    
    subgraph "Platform OS"
        Win["Windows"]
        Mac["macOS"]
        Linux["Linux"]
        IOS["iOS"]
        Android["Android"]
    end
    
    WindowsDX --> DX11
    DesktopGL --> OGL
    Mobile --> OGL
    
    DX11 --> Win
    OGL --> Win
    OGL --> Mac
    OGL --> Linux
    OGL --> IOS
    OGL --> Android
```

Sources: [MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj:1-95](), [MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj:1-83]()

## Desktop Platforms (Windows, macOS, Linux)

Desktop target support is split into two primary paradigms: **WindowsDX**, which targets Windows using WinForms [MonoGame.Framework/Platform/Windows/WinFormsGameForm.cs]() and SharpDX bindings [MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj:73-78](), and **DesktopGL**, which targets Windows, macOS, and Linux using SDL2 [MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj:21] and managed OpenGL contexts [MonoGame.Framework/Platform/Graphics/GraphicsContext.SDL.cs]().

For a complete explanation of window management, event loops, and platform-specific desktop initialization, see [Desktop Platforms (Windows, macOS, Linux)](#9.1).

Sources: [MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj:1-95](), [MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj:1-83]()

## Mobile Platforms (iOS, Android)

Mobile environments require specialized lifecycle integration, touch input handling, and view controllers. MonoGame abstracts mobile activities and view hierarchies so that `Game` execution hooks into native resume, pause, and surface-creation callbacks.

For details on game activities, views, and platform media/input integration on mobile devices, see [Mobile Platforms (iOS, Android)](#9.2).

Sources: [MonoGame.Framework/MonoGame.Framework.iOS.targets:1-8]()

## Graphics Backends: OpenGL and DirectX

MonoGame uses a managed graphics abstraction layer centered around `GraphicsDevice` and `GraphicsDeviceManager`. Depending on the compilation configuration, these classes interact with either the managed DirectX 11 implementation (via SharpDX) or the cross-platform OpenGL/OpenGL ES implementation (`OpenGL.Common.cs`, `OpenGL.SDL.cs`).

For detailed coverage of graphics contexts, device capabilities, surface formats, and state management, see [Graphics Backends: OpenGL and DirectX](#9.3).

Sources: [MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj:45-70](), [MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj:73-78]()

## Native Layer (Vulkan, DirectX 12, SDL)

The C++ `native/` layer provides low-level performance-critical subsystems, including the `MGG`, `MGP`, `MGA`, and `MGM` C APIs, Vulkan and DirectX 12 renderers, and SDL-backed platform services. These libraries are compiled via premake scripts and integrated into the managed runtime through interop wrappers under `Platform/Native`.

For information on the C APIs, renderers, and native build configurations, see [Native Layer (Vulkan, DirectX 12, SDL)](#9.4).

Sources: [MonoGame.Framework.Content.Pipeline/MonoGame.Framework.Content.Pipeline.csproj:85-114]()

## Platform Detection and Abstraction Strategies

### Platform Detection

The `CurrentPlatform` class identifies the host operating system at runtime to determine runtime identifiers (`Rid`) and load appropriate native libraries:

```mermaid
classDiagram
    class "CurrentPlatform" {
        <<static>>
        +OS: OS
        +Rid: string
    }
```

Sources: [MonoGame.Framework/Platform/Utilities/CurrentPlatform.cs:1-50]()

### Partial Classes and Conditional Compilation

MonoGame uses partial classes to separate core API declarations from platform implementations. Conditional compilation symbols (such as `DESKTOPGL`, `WINDOWS`, `OPENGL`) isolate platform blocks within shared files.

```mermaid
flowchart LR
    Base["Mouse.cs\n(Common API)"]
    SDL["Mouse.SDL.cs\n(SDL Implementation)"]
    Win["Mouse.Windows.cs\n(Windows Implementation)"]
    
    Base --> SDL
    Base --> Win
```

Sources: [MonoGame.Framework/MonoGame.Framework.DesktopGL.csproj:59-67](), [MonoGame.Framework/MonoGame.Framework.WindowsDX.csproj:43-48]()

---

