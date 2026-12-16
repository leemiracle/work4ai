<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- VisualC-GDK/SDL/SDL.vcxproj
- VisualC-GDK/SDL/SDL.vcxproj.filters
- VisualC/SDL/SDL.vcxproj
- VisualC/SDL/SDL.vcxproj.filters
- Xcode/SDL/Info-Framework.plist
- Xcode/SDL/SDL.xcodeproj/project.pbxproj
- Xcode/SDL/pkg-support/SDL.info
- android-project/app/src/main/java/org/libsdl/app/SDLActivity.java
- build-scripts/SDL_migration.cocci
- cmake/PreseedDOSCache.cmake
- cmake/PreseedEmscriptenCache.cmake
- cmake/PreseedMSVCCache.cmake
- cmake/PreseedNokiaNGageCache.cmake
- cmake/macros.cmake
- cmake/sdlchecks.cmake
- docs/README-migration.md
- docs/README-wayland.md
- include/SDL3/SDL.h
- include/SDL3/SDL_audio.h
- include/SDL3/SDL_events.h
- include/SDL3/SDL_gpu.h
- include/SDL3/SDL_hints.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_stdinc.h
- include/SDL3/SDL_test_common.h
- include/SDL3/SDL_version.h
- include/SDL3/SDL_video.h
- include/build_config/SDL_build_config.h.cmake
- src/SDL.c
- src/audio/SDL_audio.c
- src/audio/SDL_audiocvt.c
- src/audio/SDL_sysaudio.h
- src/audio/SDL_wave.c
- src/audio/disk/SDL_diskaudio.c
- src/audio/pipewire/SDL_pipewire.c
- src/audio/pipewire/SDL_pipewire.h
- src/audio/pulseaudio/SDL_pulseaudio.c
- src/audio/pulseaudio/SDL_pulseaudio.h
- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/core/windows/version.rc
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_events.c
- src/events/SDL_mouse.c
- src/events/SDL_mouse_c.h
- src/events/SDL_windowevents.c
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/joystick/SDL_gamepad.c
- src/joystick/SDL_joystick.c
- src/joystick/SDL_joystick_c.h
- src/joystick/SDL_sysjoystick.h
- src/joystick/controller_list.h
- src/joystick/controller_type.c
- src/joystick/controller_type.h
- src/joystick/hidapi/SDL_hidapi_8bitdo.c
- src/joystick/hidapi/SDL_hidapijoystick.c
- src/joystick/hidapi/SDL_hidapijoystick_c.h
- src/joystick/usb_ids.h
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/stdlib/SDL_string.c
- src/test/SDL_test_common.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- src/video/wayland/SDL_waylandevents.c
- src/video/wayland/SDL_waylandevents_c.h
- src/video/wayland/SDL_waylandmouse.c
- src/video/wayland/SDL_waylandvideo.c
- src/video/wayland/SDL_waylandvideo.h
- src/video/wayland/SDL_waylandwindow.c
- src/video/wayland/SDL_waylandwindow.h
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h
- test/loopwave.c
- test/testautomation_stdlib.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c
- wayland-protocols/xdg-session-management-v1.xml

</details>



This page defines codebase-specific terminology, architectural patterns, and domain concepts used throughout the SDL3 repository.

## Core System Concepts

### Subsystem
A logical module of SDL (e.g., Video, Audio, Joystick) that must be initialized before use. Subsystems are often abstracted behind a driver-based architecture.
*   **Code Pointers:** `SDL_Init` in [src/SDL.c:134-210](), `SDL_INIT_VIDEO`, `SDL_INIT_AUDIO` in [include/SDL3/SDL.h]().

### Driver / Backend
A platform-specific implementation of a generic subsystem interface. Drivers are selected at runtime based on availability and priority.
*   **Video Driver:** Implementations like `WINDOWS_bootstrap` [src/video/SDL_video.c:102]() or `Wayland_bootstrap` [src/video/SDL_video.c:96]().
*   **Audio Driver:** Implementations like `WASAPI_bootstrap` [src/audio/SDL_audio.c:51]() or `PULSEAUDIO_bootstrap` [src/audio/SDL_audio.c:36]().

### Hint
A configuration variable used to provide runtime suggestions to SDL subsystems or drivers. Hints are essentially environment variable overrides that can be set programmatically.
*   **Code Pointers:** `SDL_HINT_APP_NAME` [include/SDL3/SDL_hints.h:196](), `SDL_HINT_RENDER_DRIVER` [include/SDL3/SDL_hints.h:1795]().

---

## Video and Graphics Terminology

### SDL_Window
An opaque handle representing a native window on the target platform.
*   **Implementation:** `struct SDL_Window` defined in [src/video/SDL_sysvideo.h]().
*   **Creation:** `SDL_CreateWindow` [src/video/SDL_video.c:2150]().

### SDL_VideoDevice
The internal structure representing the video driver's state and function table. It contains pointers to platform-specific implementations for window management, GL context creation, and display enumeration.
*   **Implementation:** `struct SDL_VideoDevice` in [src/video/SDL_sysvideo.h]().

### SDL_Renderer (2D API)
A high-level 2D graphics API that abstracts different hardware backends (D3D11, OpenGL, Metal, etc.). It supports command batching and automatic vertex allocation.
*   **Backends:** `render_drivers` array in [src/render/SDL_render.c:110-154]().
*   **Command Queue:** Uses `SDL_RenderCommand` to defer draw calls [src/render/SDL_sysrender.h]().

### SDL_GPU (Modern GPU API)
A low-level, explicit graphics API modeled after Vulkan/Metal/D3D12. It uses command buffers, render passes, and explicit pipeline state objects (PSOs).
*   **Device:** `SDL_GPUDevice` created via `SDL_CreateGPUDevice` [src/gpu/SDL_gpu.c:130]().
*   **Command Buffer:** `SDL_GPUCommandBuffer` acquired for recording instructions [include/SDL3/SDL_gpu.h:50-55]().

### Logical Presentation
A feature of `SDL_Renderer` that allows the application to render to a fixed "logical" resolution, which is then automatically scaled (letterboxed, stretched, etc.) to fit the actual window size.
*   **Code Pointers:** `SDL_RendererLogicalPresentation` enum [include/SDL3/SDL_render.h:132-139]().

### Surface vs Texture
*   **SDL_Surface:** A collection of pixels stored in CPU memory, often used for software blitting [include/SDL3/SDL_surface.h]().
*   **SDL_Texture:** An efficient, driver-specific representation of pixel data stored in GPU memory, managed by a renderer [include/SDL3/SDL_render.h:160-167]().

---

## Audio Terminology

### Physical vs Logical Device
*   **Physical Device:** Represents actual hardware (e.g., "Realtek High Definition Audio"). Identified by an `SDL_AudioDeviceID`.
*   **Logical Device:** An application-side instance of an opened physical device. Multiple logical devices can be opened on one physical device, allowing independent streams and volume control.
*   **Code Pointers:** `struct SDL_AudioDevice` (physical) and `struct SDL_LogicalAudioDevice` in [src/audio/SDL_sysaudio.h]().

### Audio Stream
The primary way to handle audio in SDL3. It manages format conversion, resampling, and buffering between the application and the hardware.
*   **Implementation:** `SDL_AudioStream` in [src/audio/SDL_audio_c.h]().
*   **Binding:** Streams are bound to devices via `SDL_BindAudioStream` [src/audio/SDL_audio.c:69]().

---

## Input Terminology

### Scancode vs Keycode
*   **Scancode:** A physical representation of a key on the keyboard based on its position, regardless of layout (e.g., `SDL_SCANCODE_A`).
*   **Keycode:** A virtual representation of a key based on the current keyboard layout and modifiers (e.g., `SDL_K_A`).
*   **Code Pointers:** `SDL_Scancode` and `SDL_Keycode` in [include/SDL3/SDL_keyboard.h]().

### Gamepad Mapping
A string format used to map raw joystick axes and buttons to a standardized layout (e.g., "a:b0,b:b1,x:b2,y:b3").
*   **Code Pointers:** `SDL_GamepadBinding` in [src/joystick/SDL_gamepad.c]().

---

## Infrastructure and Utilities

### Dynamic API (DynAPI)
A mechanism that allows SDL to jump through a function pointer table for every API call. This enables replacing the SDL shared library at runtime without recompiling the application.
*   **Jump Table:** Defined in [src/dynapi/SDL_dynapi_procs.h]().
*   **Symbol Overrides:** Handled in [src/dynapi/SDL_dynapi_overrides.h]().

### Properties
A generic dictionary-like system used to attach metadata or platform-specific handles to SDL objects.
*   **Code Pointers:** `SDL_PropertiesID` and functions in [include/SDL3/SDL_properties.h]().

---

## Diagrams

### Video Subsystem Component Mapping
This diagram bridges the natural language "Video System" to the specific code entities that implement it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Window Management"]
        B["Graphics Backend"]
        C["Hardware Display"]
    end

    subgraph "Code Entity Space"
        A --> Window["SDL_Window (src/video/SDL_sysvideo.h)"]
        B --> Device["SDL_VideoDevice (src/video/SDL_sysvideo.h)"]
        B --> Driver["WINDOWS_bootstrap (src/video/SDL_video.c:102)"]
        C --> Display["SDL_VideoDisplay (src/video/SDL_sysvideo.h)"]
        
        Window -- "Uses" --> Device
        Device -- "Dispatches to" --> Driver
        Device -- "Manages" --> Display
    end
```
**Sources:** [src/video/SDL_sysvideo.h:1-100](), [src/video/SDL_video.c:82-159]()

### Audio Data Flow
This diagram illustrates how data moves from application code to the hardware via the `SDL_AudioStream` abstraction.

```mermaid
graph LR
    subgraph "Application Space"
        App["App Buffer"]
    end

    subgraph "SDL3 Audio Pipeline"
        Stream["SDL_AudioStream (src/audio/SDL_audio_c.h)"]
        Cvt["SDL_AudioCVT (src/audio/SDL_audiocvt.c)"]
        Logical["SDL_LogicalAudioDevice (src/audio/SDL_sysaudio.h)"]
    end

    subgraph "Driver Space"
        Phys["SDL_AudioDevice (src/audio/SDL_sysaudio.h)"]
        Backend["WASAPI/ALSA/PulseAudio Driver"]
    end

    App -- "SDL_PutAudioStreamData" --> Stream
    Stream -- "Resample/Convert" --> Cvt
    Cvt -- "Mix" --> Logical
    Logical -- "Callback/Thread" --> Phys
    Phys -- "DMA" --> Backend
```
**Sources:** [src/audio/SDL_audio.c:188-240](), [src/audio/SDL_sysaudio.h:1-150](), [src/audio/SDL_audiocvt.c:1-50]()

### Rendering API Hierarchy
Comparison of the 2D Renderer and the modern GPU API layers.

| Concept | SDL_Renderer (2D) | SDL_GPU (Modern) |
| :--- | :--- | :--- |
| **Abstraction Level** | High (Task-based) | Low (Resource-based) |
| **Primary Entity** | `SDL_Renderer` [src/render/SDL_render.c:157]() | `SDL_GPUDevice` [src/gpu/SDL_gpu.c:130]() |
| **Command Execution** | Immediate/Batched [src/render/SDL_sysrender.h]() | Explicit Command Buffers [include/SDL3/SDL_gpu.h:50]() |
| **Resource Management** | Automatic (Textures) | Manual (Buffers/Pipelines) |
| **Backend Drivers** | `D3D11_RenderDriver`, `GL_RenderDriver` [src/render/SDL_render.c:110]() | `Vulkan_DeviceFunctions`, `D3D12_DeviceFunctions` [src/gpu/SDL_sysgpu.h]() |

**Sources:** [src/render/SDL_render.c:110-154](), [include/SDL3/SDL_gpu.h:24-129](), [src/gpu/SDL_sysgpu.h:1-100]()