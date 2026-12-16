<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 11 Platform Abstraction Layer · fetched 2026-11-12 -->

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Online/IOnlinePlatform.h
- Source/Engine/Platform/Android/AndroidPlatform.cpp
- Source/Engine/Platform/Android/AndroidPlatform.h
- Source/Engine/Platform/Apple/ApplePlatform.cpp
- Source/Engine/Platform/Apple/ApplePlatform.h
- Source/Engine/Platform/Base/PlatformBase.cpp
- Source/Engine/Platform/Base/PlatformBase.h
- Source/Engine/Platform/GDK/GDKPlatform.cpp
- Source/Engine/Platform/GDK/GDKPlatform.h
- Source/Engine/Platform/Linux/LinuxPlatform.cpp
- Source/Engine/Platform/Linux/LinuxPlatform.h
- Source/Engine/Platform/Win32/Win32Platform.cpp
- Source/Engine/Platform/Win32/Win32Platform.h
- Source/Engine/Platform/Windows/WindowsPlatform.cpp
- Source/Engine/Platform/Windows/WindowsPlatform.h

</details>



The **Platform Abstraction Layer (PAL)** in Flax Engine provides a unified interface for engine systems to interact with diverse operating systems and hardware architectures. It abstracts low-level complexities such as window management, file system access, memory allocation, threading, and input handling across Windows, Linux, macOS, Android, iOS, and Web (WebGPU/Emscripten).

## Architecture Overview

The PAL is built upon a hierarchy of static and instance-based classes. At the core is `PlatformBase`, which defines the contract for system-level operations. Each supported platform implements this interface (e.g., `WindowsPlatform`, `LinuxPlatform`).

### Core Platform Abstraction
The engine uses a static `Platform` class (aliased to the specific platform at compile-time) to provide global services like memory management and system information.

| Entity | Description |
| :--- | :--- |
| `PlatformBase` | The foundational C++ class defining cross-platform API for memory, threading, and system info. [Source/Engine/Platform/Base/PlatformBase.h:158-160]() |
| `Platform` | A platform-specific implementation (e.g., `WindowsPlatform`) that inherits from `PlatformBase`. [Source/Engine/Platform/Windows/WindowsPlatform.cpp:5-8]() |
| `WindowBase` | Abstract base for OS window handles and lifecycle management. [Source/Engine/Platform/Base/WindowBase.h:15-20]() |

### Code-to-System Mapping
The following diagram illustrates how high-level engine requests flow through the abstraction layer to platform-specific code.

```mermaid
graph TD
    subgraph "Engine Space"
        A["Engine::Init()"] --> B["Platform::Init()"]
        C["Screen::SetIsFullscreen()"] --> D["Window::SetIsFullscreen()"]
    end

    subgraph "Abstraction Layer (PAL)"
        B --> E["PlatformBase::Init()"]
        D --> F["WindowBase::SetIsFullscreen()"]
    end

    subgraph "Platform Implementations"
        E --> G["WindowsPlatform::Init()"]
        E --> H["LinuxPlatform::Init()"]
        E --> I["ApplePlatform::Init()"]
        E --> J["AndroidPlatform::Init()"]
        F --> K["WindowsWindow::SetIsFullscreen()"]
        F --> L["SDLWindow::SetIsFullscreen()"]
    end

    G --> M["Win32 API"]
    H --> N["X11 / Wayland"]
    I --> O["Cocoa / UIKit"]
    J --> P["Android NDK"]
    L --> Q["SDL3 Library"]
```
Sources: [Source/Engine/Platform/Base/PlatformBase.cpp:134-164](), [Source/Engine/Platform/Windows/WindowsPlatform.cpp:39-40](), [Source/Engine/Platform/Linux/LinuxPlatform.cpp:207-235](), [Source/Engine/Platform/Apple/ApplePlatform.cpp:203-205](), [Source/Engine/Platform/Android/AndroidPlatform.cpp:120-133]()

## Windowing and Input

Flax supports multiple windowing backends. While Windows uses a native Win32 implementation (`WindowsWindow`), other platforms like Linux, macOS, and Web primarily utilize the **SDL (Simple DirectMedia Layer)** backend via `SDLWindow`.

*   **Native Windows**: Uses `WindowsWindow` to handle `HWND` and Win32 messages. [Source/Engine/Platform/Windows/WindowsPlatform.h:87]()
*   **Linux**: Supports both X11 and Wayland. On Linux, the engine can use a native `LinuxWindow` (X11) or the `SDLWindow` abstraction. The `LinuxPlatform` class manages X11 display and input events. [Source/Engine/Platform/Linux/LinuxPlatform.cpp:69-97](), [Source/Engine/Platform/Linux/LinuxPlatform.h:22]()
*   **Input**: Input is routed from OS events (e.g., `WM_KEYDOWN` in `WindowsInput` or `XEvent` in `LinuxInput`) into the `Input` service, which abstracts `Mouse`, `Keyboard`, and `Gamepad` states. [Source/Engine/Platform/Windows/WindowsPlatform.cpp:7-8](), [Source/Engine/Platform/Linux/LinuxPlatform.cpp:33-35]()

For details, see [Platform Implementations](#11.1).

## Build System (Flax.Build)

The engine utilizes a custom C#-based build tool called **Flax.Build**. This tool manages project generation (Visual Studio, VS Code), dependency resolution, and the compilation pipeline for all target platforms.

*   **Modules**: Code is organized into modules defined by `.Build.cs` files. The `Builder` collects these modules into `BuildData`. [Source/Tools/Flax.Build/Build/NativeCpp/Builder.NativeCpp.cs:17-30]()
*   **Toolchains**: Platform-specific toolchains are abstracted to allow cross-compilation. The `DotNetSdk` class manages the .NET runtime environment required for building C# scripts. [Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:28-44]()
*   **Project Generation**: Supports generating IDE projects for Visual Studio (`VisualStudioProjectGenerator`) and VS Code (`VisualStudioCodeProjectGenerator`). [Source/Tools/Flax.Build/Projects/VisualStudio/VisualStudioProjectGenerator.cs:17-18](), [Source/Tools/Flax.Build/Projects/VisualStudioCode/VisualStudioCodeProjectGenerator.cs:13-14]()

```mermaid
graph TD
    subgraph "Flax.Build Core"
        BT["Builder.cs"] --> RA["RulesAssembly"]
        RA --> M["Module Definitions (.Build.cs)"]
    end

    subgraph "Project Generators"
        VSPG["VisualStudioProjectGenerator.cs"]
        VCPG["VCProjectGenerator.cs"]
        VSCG["VisualStudioCodeProjectGenerator.cs"]
    end

    subgraph "SDK Management"
        DNSDK["DotNetSdk.cs"]
        VCENV["VCEnvironment"]
    end

    BT --> VSPG
    BT --> VSCG
    VSPG --> VCENV
    VSCG --> DNSDK
```
Sources: [Source/Tools/Flax.Build/Build/Builder.Projects.cs:32-37](), [Source/Tools/Flax.Build/Build/DotNet/Builder.DotNet.cs:18-30](), [Source/Tools/Flax.Build/Projects/VisualStudio/CSSDKProjectGenerator.cs:15-16]()

For details, see [Build System (Flax.Build)](#11.2).

## Deployment Pipeline

The **Game Cooker** is the final stage of the platform abstraction, responsible for packaging assets and binaries for a specific target. It uses `CookingData` to track the state of the deployment process across different steps.

*   **Steps**: Includes validation, asset cooking, script compilation, and data deployment.
*   **Platform Tools**: Utilizes platform-specific SDKs (e.g., Android NDK, Windows SDK) to finalize the build. [Source/Tools/Flax.Build/Build/DotNet/DotNetSdk.cs:189-210]()

For details, see [Game Cooker and Deployment](#11.3).

## Hardware Abstraction

The PAL also provides detailed hardware telemetry and resource management:
*   **CPU Info**: Access to core counts, cache sizes, and clock speeds via `CPUInfo`. [Source/Engine/Platform/Base/PlatformBase.cpp:171-175]()
*   **Memory Stats**: Tracking of physical and virtual memory usage through `MemoryStats`. [Source/Engine/Platform/Base/PlatformBase.cpp:177-180]()
*   **Battery & Network**: Monitoring device power state (`BatteryInfo`) and connectivity types (`NetworkConnectionType`). [Source/Engine/Platform/Base/PlatformBase.h:23-59]()

Sources: [Source/Engine/Platform/Base/PlatformBase.h:9-16](), [Source/Engine/Platform/Base/PlatformBase.cpp:166-180](), [Source/Engine/Platform/Windows/WindowsPlatform.cpp:161-180]()

---

