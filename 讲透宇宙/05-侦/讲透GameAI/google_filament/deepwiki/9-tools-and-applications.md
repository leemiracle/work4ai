<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 9 Tools and Applications · fetched 2026-11-12 -->

# Tools and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filament-utils-android/src/main/cpp/AutomationEngine.cpp
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/AutomationEngine.java
- android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt
- android/samples/sample-gltf-viewer/src/main/java/com/google/android/filament/gltf/MainActivity.kt
- filament/include/filament/Options.h
- filament/src/materials/blitLow.mat
- libs/filagui/CMakeLists.txt
- libs/filagui/include/filagui/ImGuiHelper.h
- libs/filagui/src/ImGuiHelper.cpp
- libs/filagui/src/materials/uiBlit.mat
- libs/filagui/src/materials/uiBlitExternal.mat
- libs/filamentapp/CMakeLists.txt
- libs/filamentapp/include/filamentapp/Config.h
- libs/filamentapp/include/filamentapp/Cube.h
- libs/filamentapp/include/filamentapp/FilamentApp.h
- libs/filamentapp/src/Cube.cpp
- libs/filamentapp/src/FilamentApp.cpp
- libs/viewer/CMakeLists.txt
- libs/viewer/include/viewer/AutomationEngine.h
- libs/viewer/include/viewer/Settings.h
- libs/viewer/include/viewer/ViewerGui.h
- libs/viewer/src/AutomationEngine.cpp
- libs/viewer/src/AutomationSpec.cpp
- libs/viewer/src/Settings.cpp
- libs/viewer/src/Settings_generated.cpp
- libs/viewer/src/Settings_generated.h
- libs/viewer/src/ViewerGui.cpp
- libs/viewer/tests/test_settings.cpp
- samples/CMakeLists.txt
- samples/gltf_instances.cpp
- samples/gltf_viewer.cpp
- samples/hellostereo.cpp
- samples/image_viewer.cpp
- samples/materials/image.mat
- web/filament-js/extensions_generated.js
- web/filament-js/jsbindings_generated.cpp
- web/filament-js/jsenums_generated.cpp

</details>



This page provides a high-level overview of the included tools, sample applications, and reference implementations within the Filament repository. These components demonstrate the engine's capabilities across platforms and provide a framework for testing, automation, and asset inspection.

For detailed documentation on specific areas, see the following child pages:
- **[Command-Line Tools](#9.1)**: Documentation for `matc`, `cmgen`, `mipgen`, `filamesh`, and other build-time utilities.
- **[glTF Viewer Application](#9.2)**: Details on the reference `gltf_viewer` implementation and the `FilamentApp` framework.
- **[Viewer Settings and Automation](#9.3)**: Information on the JSON-driven `Settings` system and the `AutomationEngine`.

## 1. Overview of Filament Tools and Samples

Filament provides a tiered ecosystem of applications and utility frameworks:

1.  **Sample Applications**: Functional programs demonstrating specific engine features.
    - `gltf_viewer`: The primary reference implementation for 3D model rendering [samples/gltf_viewer.cpp:152-202]().
    - `image_viewer`: Demonstrates 2D image processing and color grading [samples/image_viewer.cpp]().
    - `hellotriangle`, `suzanne`: Minimalist examples for onboarding and basic testing [samples/CMakeLists.txt:231-250]().
2.  **Viewer Frameworks**: Shared libraries that simplify building cross-platform Filament apps.
    - `FilamentApp`: Handles windowing (via SDL), engine lifecycle, and basic input [libs/filamentapp/src/FilamentApp.cpp:155-218]().
    - `ViewerGui`: Provides a comprehensive ImGui-based interface for engine parameters [libs/viewer/src/ViewerGui.cpp:17-102]().
3.  **Automation & Validation**: Tools for batch processing and regression testing.
    - `AutomationEngine`: Drives the engine through predefined states for testing [libs/viewer/src/AutomationEngine.cpp:142-162]().
    - `Settings`: A serialized configuration system mapping UI controls to engine state [libs/viewer/src/Settings.cpp:100-250]().

### Application Framework Architecture

The diagram below illustrates how sample applications bridge the gap between user input and the core Filament Engine using the Viewer frameworks.

**Sample Application Dependency Flow**
```mermaid
flowchart TB
    subgraph "Core Engine Space"
        Engine["filament::Engine"]
        Renderer["filament::Renderer"]
        View["filament::View"]
    end

    subgraph "Framework Space"
        FApp["filamentapp::FilamentApp
        (Window/Input Management)"]
        VGui["filament::viewer::ViewerGui
        (ImGui Control Panel)"]
        Auto["filament::viewer::AutomationEngine
        (Test Execution)"]
    end

    subgraph "Application Space"
        GLTFViewer["gltf_viewer.cpp"]
        ModelViewer["com.google.android.filament.utils.ModelViewer
        (Android Wrapper)"]
    end

    GLTFViewer --> FApp
    GLTFViewer --> VGui
    VGui --> Auto
    FApp --> Engine
    ModelViewer --> Engine
    ModelViewer --> View
```
Sources: [samples/gltf_viewer.cpp:93-148](), [libs/filamentapp/src/FilamentApp.cpp:138-160](), [android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt:65-103]()

## 2. Desktop Reference Implementation

The `gltf_viewer` is the definitive example of how to use Filament's high-level libraries (`gltfio`, `camutils`) alongside the core engine. It supports multiple backends (OpenGL, Vulkan, Metal) and provides a "Showcase" mode for stress-testing rendering features [samples/gltf_viewer.cpp:152-202]().

### Key Frameworks
- **FilamentApp**: Manages the `SDL_Window`, `SwapChain`, and the main render loop [libs/filamentapp/src/FilamentApp.cpp:155-162]().
- **ImGuiHelper**: Integrates the Dear ImGui library into the Filament pipeline, rendering UI elements as a separate overlay pass [libs/filagui/src/ImGuiHelper.cpp:49-102]().

Sources: [samples/gltf_viewer.cpp:19-43](), [libs/filagui/src/ImGuiHelper.cpp:180-194]()

## 3. Mobile and Android Utilities

For Android, Filament provides the `ModelViewer` utility class in `filament-utils-android`. This class abstracts the boilerplate of setting up a `SurfaceView` or `TextureView`, creating a `Renderer`, and managing a `CameraManipulator` [android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt:65-154]().

**Android ModelViewer Entity Association**
```mermaid
flowchart LR
    subgraph "Java / Kotlin Space"
        MV["ModelViewer.kt"]
        Activity["MainActivity.kt"]
    end

    subgraph "JNI / C++ Space"
        AssetLoader["gltfio::AssetLoader"]
        ResourceLoader["gltfio::ResourceLoader"]
    end

    Activity -- "owns" --> MV
    MV -- "wraps" --> AssetLoader
    MV -- "wraps" --> ResourceLoader
    MV -- "manages" --> Camera["filament::Camera"]
```
Sources: [android/filament-utils-android/src/main/java/com/google/android/filament/utils/ModelViewer.kt:128-154](), [android/samples/sample-gltf-viewer/src/main/java/com/google/android/filament/gltf/MainActivity.kt:95-108]()

## 4. Configuration and Automation

The `viewer` library contains a sophisticated `Settings` system. This system allows nearly every engine parameter—from `BloomOptions` to `ColorGrading`—to be serialized to JSON and applied at runtime [libs/viewer/include/viewer/Settings.h:99-113]().

- **Settings**: Structs mirroring engine options like `ViewSettings` and `LightSettings` [libs/viewer/include/viewer/Settings.h:204-250]().
- **JsonSerializer**: Handles the conversion between JSON strings and `Settings` objects [libs/viewer/src/Settings.cpp:189-210]().
- **AutomationEngine**: Uses `AutomationSpec` to run batch tests, permuting settings (e.g., testing every `ToneMapping` mode) and capturing screenshots for visual regression [libs/viewer/src/AutomationEngine.cpp:142-162]().

For details, see **[Viewer Settings and Automation](#9.3)**.

Sources: [libs/viewer/src/Settings.cpp:74-150](), [libs/viewer/src/AutomationEngine.cpp:90-140](), [libs/viewer/tests/test_settings.cpp:26-152]()

---

