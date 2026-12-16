<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 6 Hardware Abstraction Layer · fetched 2026-11-16 -->

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/rex_pch.cmake](cmake/rex_pch.cmake)
- [include/rex/graphics/d3d12/graphics_system.h](include/rex/graphics/d3d12/graphics_system.h)
- [include/rex/graphics/graphics_system.h](include/rex/graphics/graphics_system.h)
- [include/rex/graphics/video_mode_util.h](include/rex/graphics/video_mode_util.h)
- [include/rex/graphics/vulkan/graphics_system.h](include/rex/graphics/vulkan/graphics_system.h)
- [include/rex/system/gpu_plugin.h](include/rex/system/gpu_plugin.h)
- [include/rex/system/interfaces/graphics.h](include/rex/system/interfaces/graphics.h)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/filesystem/CMakeLists.txt](src/filesystem/CMakeLists.txt)
- [src/graphics/CMakeLists.txt](src/graphics/CMakeLists.txt)
- [src/graphics/d3d12/graphics_system.cpp](src/graphics/d3d12/graphics_system.cpp)
- [src/graphics/graphics_system.cpp](src/graphics/graphics_system.cpp)
- [src/graphics/vulkan/graphics_system.cpp](src/graphics/vulkan/graphics_system.cpp)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/kernel/xboxkrnl/xboxkrnl_video.cpp](src/kernel/xboxkrnl/xboxkrnl_video.cpp)

</details>



The Hardware Abstraction Layer (HAL) provides platform-agnostic interfaces between the Xbox 360 emulation runtime and host system hardware. It consists of three major subsystems: graphics rendering, audio playback, and input device handling. Each subsystem is implemented through backend-specific drivers that translate Xbox 360 hardware operations to modern host APIs.

This page provides an overview of the HAL architecture and backend selection. For detailed information about specific backends, see:
- Graphics implementation details: [Graphics System](#6.1)
- Audio implementation: [Audio System](#6.2)
- Input driver architecture: [Input System](#6.3)

---

## HAL Architecture Overview

The Hardware Abstraction Layer isolates platform-specific code into swappable backend implementations. The runtime selects backends at initialization based on platform capabilities and configuration. The `GraphicsSystem` and its associated `CommandProcessor` are the most complex components, handling the translation of guest PM4 command packets into host draw calls.

### System Entity Mapping
The following diagram maps the high-level HAL components to their corresponding classes and implementation files.

```mermaid
graph TB
    subgraph "Runtime & Kernel Interface"
        Runtime["rex::Runtime<br/>(Coordinator)"]
        KernelAudio["xboxkrnl_audio.cpp<br/>(XAudio* Exports)"]
        KernelVideo["xboxkrnl_video.cpp<br/>(Vd* Exports)"]
    end
    
    subgraph "Hardware Abstraction Interfaces"
        GraphicsIface["rex::system::IGraphicsSystem<br/>(Interface)"]
        AudioIface["rex::audio::AudioSystem<br/>(IAudioSystem)"]
        InputIface["rex::input::InputSystem<br/>(IInputSystem)"]
    end
    
    subgraph "Concrete Implementations"
        D3D12Sys["D3D12GraphicsSystem<br/>(d3d12/graphics_system.cpp)"]
        VulkanSys["VulkanGraphicsSystem<br/>(vulkan/graphics_system.cpp)"]
        AudioBase["AudioSystem Implementation<br/>(audio_system.cpp)"]
        InputBase["InputSystem Coordinator<br/>(input_system.cpp)"]
    end

    Runtime --> GraphicsIface
    Runtime --> AudioIface
    Runtime --> InputIface
    
    KernelAudio -.->|"RegisterClient"| AudioIface
    KernelVideo -.->|"VdQueryVideoMode"| GraphicsIface
    
    GraphicsIface --> D3D12Sys
    GraphicsIface --> VulkanSys
    AudioIface --> AudioBase
    InputIface --> InputBase
```
**Sources:** [src/graphics/graphics_system.cpp:118-122](), [include/rex/system/interfaces/graphics.h:34-49](), [src/input/input_system.cpp:4-10](), [src/kernel/xboxkrnl/xboxkrnl_video.cpp:150-158]()

---

## Backend Selection and Initialization

Backend selection occurs during runtime initialization. Graphics backends are platform-specific, while audio and input backends use cross-platform libraries like SDL3 and FFmpeg with platform-specific optimizations.

### Graphics Backend Selection
The graphics system is created through factory functions that instantiate a `CommandProcessor` to handle the guest ringbuffer. The `IGraphicsSystem::Setup` method handles the two-stage initialization: setting up host presentation (windows/swapchains) and wiring the guest GPU into the virtual address space.

| Platform | Backend | Graphics System Class | Notes |
|----------|---------|-------------------|-------|
| Windows | Direct3D 12 | `D3D12GraphicsSystem` | Enabled via `REXGLUE_USE_D3D12` [src/graphics/CMakeLists.txt:58-86]() |
| Linux/Win | Vulkan | `VulkanGraphicsSystem` | Enabled via `REXGLUE_USE_VULKAN` [src/graphics/CMakeLists.txt:88-90]() |

**Sources:** [include/rex/system/interfaces/graphics.h:43-52](), [src/graphics/graphics_system.cpp:79-116](), [src/graphics/d3d12/graphics_system.cpp:40-49]()

### Audio and XMA Decoding
The audio subsystem uses `XmaDecoder` for guest XMA stream processing and a driver-based architecture for host output.

*   **XMA Decoding**: Handled by `XmaDecoder` and `XmaContext` [src/audio/CMakeLists.txt:9-10](). The implementation uses FFmpeg (`libavcodec`) for decoding [src/audio/CMakeLists.txt:40]().
*   **Audio Drivers**: The system supports multiple backends, including an `SDLAudioDriver` for cross-platform output [src/audio/CMakeLists.txt:15-16]().
*   **MMIO Handlers**: Hardware registers are managed via `XmaRegisterFile` [src/audio/CMakeLists.txt:11]().

**Sources:** [src/audio/CMakeLists.txt:4-17](), [src/audio/CMakeLists.txt:40-41]()

### Input Backend Selection
The input system supports multiple simultaneous drivers. The selection is determined by the host platform, with SDL3 serving as the primary cross-platform provider.

| Driver | Backend Name | Implementation Class |
|--------|--------------|----------------------|
| **SDL** | "sdl" | `SDLInputDriver` [src/input/CMakeLists.txt:33-35]() |
| **XInput** | "xinput" | `XinputInputDriver` (Windows only) [src/input/CMakeLists.txt:33]() |
| **MnK** | N/A | `MnkInputDriver` (Mouse/Keyboard emulation) [src/input/CMakeLists.txt:8]() |

**Sources:** [src/input/CMakeLists.txt:4-10](), [src/input/CMakeLists.txt:32-38]()

---

## Subsystem Summaries

### Graphics System
The graphics backend translates Xbox 360 Xenos GPU commands (PM4 packets) to modern APIs. The `GraphicsSystem` base class manages the `RegisterFile` and provides thunks for guest MMIO access [include/rex/graphics/graphics_system.h:102-107](). It coordinates with the `ui::Presenter` and `ui::GraphicsProvider` to handle host windowing and surface management [src/graphics/graphics_system.cpp:79-116]().

For details, see [Graphics System](#6.1).

### Audio System
The audio system manages guest audio clients and XMA decoding. It exports kernel functions to allow guest code to register clients and submit frames. The system uses FFmpeg (`libavcodec` and `libavutil`) for XMA/WMA Pro decoding [src/audio/CMakeLists.txt:40](). It supports cross-platform playback through an SDL3 backend [src/audio/CMakeLists.txt:15-16]().

For details, see [Audio System](#6.2).

### Input System
The input system coordinates multiple input drivers. It supports standard gamepads via SDL3 and XInput, as well as a keyboard/mouse driver (`MnkInputDriver`) that maps host input to virtual Xbox 360 controller states [src/input/CMakeLists.txt:4-10]().

For details, see [Input System](#6.3).

---

## Platform Abstraction Patterns

### 1. Presentation vs. Guest GPU
The HAL separates the concept of "Host Presentation" (the window and swapchain) from the "Guest GPU" (the MMIO registers and command processor). This allows the SDK to stand up a window for UI/Installers without fully initializing the guest hardware state [include/rex/system/interfaces/graphics.h:43-49]().

```mermaid
graph LR
    subgraph "SetupPresentation"
        Provider["GraphicsProvider"]
        Presenter["Presenter"]
    end
    
    subgraph "SetupGuestGpu"
        CmdProc["CommandProcessor"]
        MMIO["MMIO Handlers"]
        VSync["VSync Worker"]
    end
    
    Provider --> Presenter
    CmdProc --> MMIO
    CmdProc --> VSync
```
**Sources:** [include/rex/system/interfaces/graphics.h:43-49](), [src/graphics/graphics_system.cpp:79-116]()

### 2. MMIO Mapping
Hardware registers for the GPU and other subsystems are mapped into the guest virtual address space using `AddVirtualMappedRange`. This allows the HAL to intercept guest reads/writes to hardware registers and update internal state [src/graphics/graphics_system.cpp:142-147]().

*   **GPU Registers**: Base address `0x7FC80000` with a 64KB size [src/graphics/graphics_system.cpp:142-144]().
*   **Video Mode**: Guest vblank timing is derived from the `VdQueryVideoMode` results [src/graphics/graphics_system.cpp:153-158]().

**Sources:** [src/graphics/graphics_system.cpp:140-148](), [src/kernel/xboxkrnl/xboxkrnl_video.cpp:150-158]()

---

