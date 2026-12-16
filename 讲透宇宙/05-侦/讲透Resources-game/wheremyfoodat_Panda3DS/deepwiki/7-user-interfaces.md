<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 7 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bitfield.hpp](include/bitfield.hpp)
- [include/config.hpp](include/config.hpp)
- [include/panda_qt/main_window.hpp](include/panda_qt/main_window.hpp)
- [include/panda_qt/screen.hpp](include/panda_qt/screen.hpp)
- [include/panda_sdl/frontend_sdl.hpp](include/panda_sdl/frontend_sdl.hpp)
- [include/renderer.hpp](include/renderer.hpp)
- [src/config.cpp](src/config.cpp)
- [src/libretro_core.cpp](src/libretro_core.cpp)
- [src/panda_qt/main.cpp](src/panda_qt/main.cpp)
- [src/panda_qt/main_window.cpp](src/panda_qt/main_window.cpp)
- [src/panda_qt/screen.cpp](src/panda_qt/screen.cpp)
- [src/panda_sdl/frontend_sdl.cpp](src/panda_sdl/frontend_sdl.cpp)
- [src/panda_sdl/main.cpp](src/panda_sdl/main.cpp)
- [src/renderer.cpp](src/renderer.cpp)

</details>



This page documents the user interface systems in Panda3DS, covering the different frontend implementations that allow users to interact with the emulator. For information about the core emulation architecture, see [Core Emulator Architecture](#3).

## Overview

Panda3DS supports three distinct user interface implementations:

1. **Qt Frontend** - A feature-rich graphical user interface using the Qt framework
2. **SDL Frontend** - A lightweight interface using SDL for more basic usage
3. **Libretro Core** - An implementation that allows Panda3DS to be used as a core in libretro-compatible frontends like RetroArch

Each frontend provides access to the same core emulator functionality but differs in how they present the interface, handle inputs, and manage rendering.

Sources: [src/panda_qt/main.cpp](), [src/panda_sdl/main.cpp](), [src/libretro_core.cpp]()

## User Interface Architecture

### Frontend-Core Relationship

The following diagram illustrates how the different frontends interact with the emulator core:

```mermaid
graph TD
    subgraph "User Interfaces"
        QtFrontend["Qt Frontend\n(MainWindow)"]
        SDLFrontend["SDL Frontend\n(FrontendSDL)"]
        LibretroFrontend["Libretro Core"]
    end
    
    subgraph "Core Emulation"
        Emulator["Emulator"]
        GPU["GPU"]
        Memory["Memory"]
        Renderer["Renderer"]
        HIDService["HID Service"]
        AudioDevice["Audio Device"]
    end
    
    QtFrontend --> |"creates\nEmulator instance"| Emulator
    SDLFrontend --> |"contains\nEmulator instance"| Emulator
    LibretroFrontend --> |"creates\nEmulator instance"| Emulator
    
    Emulator --> GPU
    Emulator --> Memory
    Emulator --> Renderer
    Emulator --> HIDService
    Emulator --> AudioDevice
    
    QtFrontend --> |"generates input events"| HIDService
    SDLFrontend --> |"generates input events"| HIDService
    LibretroFrontend --> |"maps libretro input"| HIDService
    
    Renderer --> |"renders to"| QtFrontend
    Renderer --> |"renders to"| SDLFrontend
    Renderer --> |"renders to framebuffer"| LibretroFrontend
    
    AudioDevice --> |"outputs audio"| QtFrontend
    AudioDevice --> |"outputs audio"| SDLFrontend
    AudioDevice --> |"outputs audio batch"| LibretroFrontend
```

Each frontend implementation serves as an interface layer between the user and the emulator core, handling:

1. **Rendering** - Displaying the emulated 3DS screens
2. **Input** - Capturing and translating user inputs to emulated 3DS inputs
3. **Configuration** - Managing emulator settings
4. **File Operations** - Loading ROMs, save files, etc.

Sources: [src/panda_qt/main_window.cpp:16-158](), [src/panda_sdl/frontend_sdl.cpp:9-159](), [src/libretro_core.cpp:14-102]()

## Qt Frontend

The Qt frontend provides a fully-featured GUI interface with menus, dialogs, and advanced options. It uses a multi-threaded architecture where the UI and emulation run in separate threads.

### Qt Frontend Architecture

```mermaid
graph TD
    MainWindow["MainWindow"] --> EmulatorThread["Emulator Thread"]
    MainWindow --> ScreenWidget["ScreenWidget"]
    MainWindow --> ConfigWindow["ConfigWindow"]
    MainWindow --> CheatsEditor["CheatsWindow"]
    MainWindow --> PatchWindow["PatchWindow"]
    MainWindow --> TextEditor["TextEditorWindow"]
    MainWindow --> ShaderEditor["ShaderEditorWindow"]
    MainWindow --> AboutWindow["AboutWindow"]
    
    MainWindow --> |"sends messages via"| MessageQueue["Message Queue"]
    EmulatorThread --> |"processes messages from"| MessageQueue
    
    EmulatorThread --> |"runs"| Emulator["Emulator"]
    ScreenWidget --> |"provides GL context"| GLContext["GL::Context"]
    EmulatorThread --> |"uses"| GLContext
    
    Emulator --> HIDService["HID Service"]
    MainWindow --> |"keyboard/mouse events"| InputEvents["Input Events"]
    InputEvents --> |"converted to"| HIDInputs["HID Inputs"]
    HIDInputs --> HIDService
    
    MainWindow --> |"polls"| SDLController["SDL Game Controller"]
    SDLController --> |"controller input"| HIDService
```

The Qt frontend employs a multi-threaded design where:

1. The main UI thread handles user interface events and input
2. A separate emulator thread runs the actual emulation
3. Communication between threads happens through a message queue system

Sources: [include/panda_qt/main_window.hpp:32-160](), [src/panda_qt/main_window.cpp:16-159](), [src/panda_qt/screen.cpp:20-145]()

### Threading and Message Passing

The Qt frontend uses a thread-safe message queue to communicate between the UI thread and emulator thread:

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant Queue as Message Queue
    participant Emu as Emulator Thread
    
    UI->>Queue: Create EmulatorMessage (LoadROM)
    UI->>Queue: Lock messageQueueMutex
    UI->>Queue: Push message to queue
    UI->>Queue: Unlock mutex
    
    Emu->>Queue: Lock messageQueueMutex
    Emu->>Queue: Get all messages
    Emu->>Queue: Clear queue
    Emu->>Queue: Unlock mutex
    
    Emu->>Emu: Process messages (dispatchMessage)
    
    Note over UI,Emu: Message types include: LoadROM, Reset, Pause, PressKey, etc.
```

Message Types are defined in the `MessageType` enum in [include/panda_qt/main_window.hpp:37-55](), with the full message structure defined in [include/panda_qt/main_window.hpp:58-92]().

Sources: [src/panda_qt/main_window.cpp:161-190](), [src/panda_qt/main_window.cpp:272-275](), [src/panda_qt/main_window.cpp:356-432]()

### Screen Rendering

The Qt frontend uses the `ScreenWidget` class to handle rendering of the emulated display:

1. The widget creates an OpenGL context using a platform-independent abstraction
2. The emulator thread uses this context to render the 3DS screens
3. Screen resizing is communicated from the UI thread to the emulator thread

Sources: [include/panda_qt/screen.hpp:10-42](), [src/panda_qt/screen.cpp:20-145]()

### Input Handling

Input handling in the Qt frontend is split between:

1. **Keyboard & Mouse** - Processed through Qt event handlers and sent to the emulator thread via messages
2. **Game Controllers** - Handled using SDL's game controller API and polled in the emulator thread

Sources: [src/panda_qt/main_window.cpp:434-570](), [src/panda_qt/main_window.cpp:572-701]()

## SDL Frontend

The SDL frontend provides a more lightweight implementation focused on simplicity. Unlike the Qt frontend, it runs in a single thread.

### SDL Frontend Architecture

```mermaid
graph TD
    FrontendSDL["FrontendSDL"] --> Emulator["Emulator"]
    FrontendSDL --> SDLWindow["SDL_Window"]
    
    FrontendSDL --> |"initializes"| GLContext["SDL_GLContext"]
    GLContext --> Renderer["Renderer"]
    Emulator --> Renderer
    
    FrontendSDL --> |"polls"| SDLEvents["SDL Events"]
    SDLEvents --> |"keyboard events"| KeyboardInput["Keyboard Input"]
    SDLEvents --> |"mouse events"| MouseInput["Mouse Input"]
    SDLEvents --> |"controller events"| ControllerInput["Controller Input"]
    
    KeyboardInput --> HIDService["HID Service"]
    MouseInput --> HIDService
    ControllerInput --> HIDService
    
    Emulator --> HIDService
    FrontendSDL --> |"main loop"| RunFrame["emu.runFrame()"]
    FrontendSDL --> |"swap buffers"| SwapWindow["SDL_GL_SwapWindow"]
```

The SDL frontend employs a simpler single-threaded design where:

1. The main thread handles both the UI and emulation
2. SDL events are polled and processed in the same loop as the emulation
3. The window is refreshed directly after each emulation frame

Sources: [include/panda_sdl/frontend_sdl.hpp:10-42](), [src/panda_sdl/frontend_sdl.cpp:9-446]()

### Input Handling

The SDL frontend handles input directly in its main loop:

1. SDL events are polled after each emulation frame
2. Keyboard, mouse, and controller inputs are mapped to HID service calls
3. There's no need for thread-safe message passing

Sources: [src/panda_sdl/frontend_sdl.cpp:137-400](), [src/panda_sdl/frontend_sdl.cpp:434-445]()

## Libretro Core

The Libretro core interface allows Panda3DS to be used with libretro-compatible frontends like RetroArch, providing a standardized way to handle emulation.

### Libretro Architecture

```mermaid
graph TD
    RetroArch["RetroArch or other\nlibretro frontend"]
    
    subgraph "Panda3DS Libretro Core"
        RetroAPI["Libretro API\nImplementation"]
        Emulator["Emulator"]
        OpenGLRenderer["OpenGL Renderer"]
        HIDService["HID Service"]
        AudioDevice["Audio Device"]
    end
    
    RetroArch --> |"calls"| RetroAPI
    RetroAPI --> |"retro_init()"| Init["Initialize Core"]
    RetroAPI --> |"retro_load_game()"| LoadGame["Load ROM"]
    RetroAPI --> |"retro_run()"| RunFrame["Run Frame"]
    
    Init --> Emulator
    LoadGame --> Emulator
    RunFrame --> Emulator
    
    Emulator --> OpenGLRenderer
    Emulator --> HIDService
    Emulator --> AudioDevice
    
    RetroArch --> |"provides input via\nretro_input_state_t"| InputMapping["Input Mapping"]
    InputMapping --> HIDService
    
    OpenGLRenderer --> |"outputs to\nrenderbuffer"| RetroArch
    AudioDevice --> |"outputs via\nretro_audio_sample_batch_t"| RetroArch
```

The Libretro core implementation:

1. Maps libretro functions to Panda3DS emulator functions
2. Translates libretro inputs to 3DS inputs
3. Renders to a framebuffer provided by the libretro frontend
4. Provides batched audio samples to the frontend

Sources: [src/libretro_core.cpp:11-446]()

### Configuration 

Libretro configuration is handled through the libretro variables system:

1. Variables are defined by the core in `configInit()`
2. The frontend exposes these settings to the user
3. The core reads updated settings in `configCheckVariables()`

Sources: [src/libretro_core.cpp:170-236]()

## Configuration System

All frontends share a common configuration system based on the `EmulatorConfig` class, which handles:

1. Loading and saving settings from a TOML file
2. Providing default values for various settings
3. Exposing configuration options to the frontends

Key configuration categories include:

| Category | Description | Settings |
|----------|-------------|----------|
| General  | General emulator settings | Discord RPC, App data paths, System language |
| Window   | UI window settings | Size, position, appearance |
| GPU      | Graphics settings | Renderer type, shader options, VSync |
| Audio    | Audio settings | DSP emulation, volume, mute |
| Battery  | Emulated battery settings | Battery percentage, charger status |
| SD       | SD card emulation | Virtual SD, write protection |
| UI       | Frontend UI settings | Theme, icon, language |

Sources: [include/config.hpp:10-126](), [src/config.cpp:18-268]()

## Frontend Comparison

| Feature | Qt Frontend | SDL Frontend | Libretro Core |
|---------|-------------|--------------|---------------|
| **Architecture** | Multi-threaded | Single-threaded | Callback-based |
| **User Interface** | Full GUI with menus, dialogs | Basic window | Provided by libretro frontend |
| **Input Handling** | Qt events + SDL controllers | SDL events | libretro input API |
| **Configuration** | GUI config dialog | Config file | libretro variables |
| **Advanced Features** | Shader editor, cheat editor, Lua scripting | Basic ROM loading | Depends on frontend |
| **Primary Use Case** | Desktop users wanting full features | Lightweight usage | Integration with RetroArch |

Sources: [src/panda_qt/main_window.cpp](), [src/panda_sdl/frontend_sdl.cpp](), [src/libretro_core.cpp]()

---

