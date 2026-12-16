<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 14 Platform Layers · fetched 2026-11-12 -->

# Platform Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/Makefile
- misc/dist/html/editor.html
- misc/dist/html/full-size.html
- misc/dist/html/manifest.json
- misc/dist/html/offline-export.html
- misc/dist/html/offline.html
- misc/dist/html/service-worker.js
- platform/ios/os_ios.h
- platform/ios/os_ios.mm
- platform/linuxbsd/godot_linuxbsd.cpp
- platform/macos/godot_main_macos.mm
- platform/macos/os_macos.h
- platform/macos/os_macos.mm
- platform/web/SCsub
- platform/web/emscripten_helpers.py
- platform/web/eslint.config.cjs
- platform/web/godot_webgl2.h
- platform/web/js/engine/config.js
- platform/web/js/engine/engine.js
- platform/web/js/engine/features.js
- platform/web/js/engine/iframe.js
- platform/web/js/jsdoc2rst/publish.js
- platform/web/js/libs/library_godot_os.js
- platform/web/js/libs/library_godot_webgl2.externs.js
- platform/web/js/libs/library_godot_webgl2.js
- platform/web/os_web.cpp
- platform/web/os_web.h
- platform/web/package-lock.json
- platform/web/package.json
- platform/web/web_main.cpp
- platform/windows/godot_windows.cpp
- thirdparty/libwebp/patches/0004-emscripten-cppdefine.patch
- thirdparty/libwebp/src/dsp/cpu.c

</details>



The Platform Layer in Godot provides the essential abstraction between the engine's core logic and the underlying Operating System (OS) and hardware. This layer handles window management, input events, file system access, and specialized hardware integrations like XR.

Godot utilizes a specialized inheritance structure where the `OS` class provides a generic interface, and platform-specific implementations (e.g., `OS_Android`, `OS_MacOS`, `OS_Web`) handle the concrete logic for each environment [platform/macos/os_macos.h:44](), [platform/web/os_web.cpp:57-63]().

## Architecture Overview

The platform layer bridges the engine core (Main Loop, Servers) to the host environment (Android Activity, Web Browser, macOS Application). Each platform implements a `DisplayServer` to manage graphical surfaces and a platform-specific `OS` class for system-level services.

### Core Abstractions
*   **OS**: Manages process execution, file paths, and system alerts [platform/macos/os_macos.h:44-160]().
*   **DisplayServer**: Handles windowing, mouse/keyboard input, and screen management [platform/macos/os_macos.mm:34](), [platform/web/os_web.cpp:61]().
*   **AudioDriver**: Interfaces with system audio APIs like CoreAudio on macOS [platform/macos/os_macos.h:45-47]() or web audio drivers [platform/web/SCsub:24]().

### Platform Integration Diagram
The following diagram maps engine-level abstractions to their concrete Web and macOS implementations.

```mermaid
graph TD
    subgraph "Engine_Core"
        MainLoop["MainLoop"]
        Servers["Servers"]
    end

    subgraph "Platform_Implementation_Web"
        OSW["OS_Web"]
        DSW["DisplayServerWeb"]
        WMain["godot_web_main"]
    end

    subgraph "Platform_Implementation_MacOS"
        OSM["OS_MacOS"]
        DSM["DisplayServerMacOS"]
        MMain["main"]
    end

    MainLoop --> OSW
    MainLoop --> OSM
    Servers --> DSW
    Servers --> DSM
    WMain --> OSW
    MMain --> OSM
```
Sources: [platform/macos/godot_main_macos.mm:41-41](), [platform/macos/os_macos.h:44-44](), [platform/web/os_web.cpp:57-63](), [platform/web/web_main.cpp:134-134]()

---

## Android Platform

The Android implementation relies heavily on a JNI (Java Native Interface) bridge. The engine is initialized through native entry points that set up the `OS_Android` instance and connect it to Java-side activity wrappers.

*   **JNI Bridge & Activity**: Managed via C++ and Java wrappers, facilitating communication between the engine core and the Android runtime.
*   **Input**: Converts Android motion and key events into Godot `InputEvent` types.
*   **File Access**: Utilizes specialized wrappers to read from APK assets and internal storage.

For details, see [Android Platform](#14.1).

Sources: [platform/android/os_android.cpp:107-135]()

---

## Web Platform

The Web platform targets WebAssembly (WASM) via the Emscripten toolchain, translating Godot's C++ calls into browser JavaScript APIs.

*   **Execution & Runtime**: The engine startup is managed by `godot_web_main` [platform/web/web_main.cpp:134]() interacting with `OS_Web` [platform/web/os_web.cpp:57](). JavaScript configuration is handled by the `Engine` class defined in `engine.js` [platform/web/js/engine/engine.js:11]() and configured via `EngineConfig` [platform/web/js/engine/config.js:10]().
*   **Display & Build**: `DisplayServerWeb` interfaces with the HTML5 Canvas [platform/web/SCsub:26](). HTML shell templates such as `editor.html` and `full-size.html` host the canvas and progressive web app loading overlays [misc/dist/html/editor.html:1-8](), [misc/dist/html/full-size.html:96-108]().

For details, see [Web Platform](#14.2).

Sources: [platform/web/os_web.cpp:57-63](), [platform/web/web_main.cpp:134-182](), [platform/web/SCsub:23-32]()

---

## macOS & Apple Platforms

Apple desktop platforms are driven by `OS_MacOS` [platform/macos/os_macos.h:44]() initialized through the application entry point `main` in `godot_main_macos.mm` [platform/macos/godot_main_macos.mm:41](). 

*   **AppKit Integration**: Manages Cocoa application delegates, window levels, sandboxing permissions, and MoltenVK environment configurations for Vulkan rendering [platform/macos/os_macos.mm:117-154](), [platform/macos/godot_main_macos.mm:51-54]().
*   **Audio and MIDI**: Integrates with CoreAudio and CoreMidi drivers [platform/macos/os_macos.h:45-50]().

---

## XR & OpenXR

The XR system is integrated into the platform layer through the `XRServer` and the `OpenXR` module, providing a unified interface for VR/AR hardware.

*   **OpenXR API**: Manages the OpenXR instance, session states, and rendering swapchains.
*   **Action Map**: Maps hardware interaction profiles to engine actions.
*   **Extensions**: A wrapper system allows Godot to support vendor-specific tracking and rendering features.

### XR Interface Hierarchy
This diagram maps the engine's generic XR abstractions to the OpenXR module structures.

```mermaid
graph TD
    subgraph "Engine_XR_Server"
        XRS["XRServer"]
        XRT["XRTracker"]
    end

    subgraph "OpenXR_Module"
        XRI["OpenXRInterface"]
        API["OpenXRAPI"]
        EWRAP["OpenXRExtensionWrapper"]
    end

    XRS --> XRI
    XRI --> API
    API --> EWRAP
    XRT <..> XRI
```
Sources: [platform/android/os_android.h:43-60]()

For details, see [XR & OpenXR](#14.3).

---

## Platform-Specific Implementation Summary

| Platform | OS Implementation | Display Server | Entry Point / Bridge |
| :--- | :--- | :--- | :--- |
| **Android** | `OS_Android` [platform/android/os_android.h:43]() | `DisplayServerAndroid` [platform/android/display_server_android.h:43]() | `java_godot_lib_jni.cpp` |
| **Web** | `OS_Web` [platform/web/os_web.h:35]() | `DisplayServerWeb` [platform/web/display_server_web.cpp:31]() | `godot_web_main` / `engine.js` [platform/web/web_main.cpp:134](), [platform/web/js/engine/engine.js:11]() |
| **macOS** | `OS_MacOS` [platform/macos/os_macos.h:44]() | `DisplayServerMacOS` [platform/macos/display_server_macos.h:71]() | `godot_main_macos.mm` [platform/macos/godot_main_macos.mm:41]() |
| **Windows** | `OS_Windows` | `DisplayServerWindows` [platform/windows/display_server_windows.h:195]() | `godot_windows.cpp` |
| **Linux/BSD**| `OS_Unix` | `DisplayServerX11` / `DisplayServerWayland` | `godot_linuxbsd.cpp` |

Sources: [platform/macos/os_macos.h:44](), [platform/macos/godot_main_macos.mm:41](), [platform/web/web_main.cpp:134](), [platform/web/js/engine/engine.js:11]()

---

