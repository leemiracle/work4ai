<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 2 Architecture Overview · fetched 2026-11-22 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt](core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt)
- [docs/screenshots/home.png](docs/screenshots/home.png)
- [docs/screenshots/home_filtered.png](docs/screenshots/home_filtered.png)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt)

</details>



This page covers the high-level architecture of the Android Camera Samples Catalog. The codebase is structured around a single Compose-first application that hosts over 30 independent camera samples using either **CameraX** or **Camera2** APIs. The design emphasizes modularity, unidirectional data flow (UDF), controller-owned camera lifecycles, and a clear separation between the shared core layers and individual sample modules.

For detailed technical breakdowns, refer to the child pages:
- [CameraX API Fundamentals](#2.1) — ProcessCameraProvider, use cases, lifecycle binding, and wrappers.
- [Camera2 API Fundamentals](#2.2) — CameraDevice, CaptureSession, CaptureRequest, background threads, and `BaseCamera2Controller`.
- [Sample Module Pattern (UiState / ViewModel / Controller / Screen)](#2.3) — Canonical four-file sample structure walkthrough.

---

## Modular Gradle Graph and Module Architecture

The repository is partitioned into an acyclic Gradle module graph separating application entry, shared core services, and self-contained sample libraries. 

```mermaid
graph TD
    subgraph "App Layer"
        App[":app"]
    end

    subgraph "Shared Core Layers"
        CoreUi[":core-ui"]
        CoreCamera[":core-camera"]
        CoreTheme[":core-theme"]
    end

    subgraph "Sample Modules"
        SampleX["samples:camerax-*"]
        Sample2["samples:camera2-*"]
    end

    App --> CoreTheme
    App --> SampleX
    App --> Sample2
    SampleX --> CoreCamera
    SampleX --> CoreUi
    Sample2 --> CoreCamera
    Sample2 --> CoreUi
    CoreUi --> CoreCamera
    CoreUi --> CoreTheme
    CoreCamera --> CoreTheme
```
*Sources: [README.md:63-94](), [AGENTS.md:33-45]()*

Dependency direction is strictly acyclic:
- **`:core-theme`**: Leaf module containing the Material 3 design system, color scheme, and typography [README.md:77-83]().
- **`:core-camera`**: Leaf/re-export module supplying camera plumbing (`BaseCamera2Controller`, `CameraXPreview`, `Camera2Preview`, permissions, savers) [README.md:84-87]().
- **`:core-ui`**: Shared Compose chrome (`CameraSampleScaffold`, HUD overlays, controls, review viewers) depending on `:core-camera` and `:core-theme` [README.md:88-93]().
- **`samples/{api}-{feature}`**: Self-contained library modules for each individual feature, depending on `:core-camera` and `:core-ui` [AGENTS.md:39-41]().

---

## Unidirectional Data Flow (UDF) Triad

Every sample module follows a rigid four-file architectural pattern enforcing unidirectional data flow and strict separation of concerns between UI state, business logic, camera hardware control, and rendering.

```mermaid
graph TD
    subgraph "UDF Triad & Screen Structure"
        VM["{Feature}ViewModel<br>(Exposes StateFlow)"] -->|collectAsStateWithLifecycle| Screen["{Feature}Screen<br>(Composable UI)"]
        State["{Feature}UiState<br>(Sealed Interface)"] -->|observed by| VM
        Ctrl["{Feature}Controller<br>(State-holder / Camera API)"] -->|mutates state via callbacks| VM
        Screen -->|invokes methods| Ctrl
    end
```
*Sources: [README.md:65-76](), [AGENTS.md:64-82]()*

As detailed in [Sample Module Pattern (UiState / ViewModel / Controller / Screen)](#2.3), each sample consists of:
1. **`{Feature}UiState`**: A `sealed interface` capturing all possible UI states (`Initial`, feature-specific states like `Previewing` or `Recording`, and `Error`) [README.md:69]().
2. **`{Feature}ViewModel`**: A `@HiltViewModel` exposing a single immutable `StateFlow<{Feature}UiState>`. It contains zero references to `Context`, `Activity`, lifecycle, or `Resources` [README.md:70-71]().
3. **`{Feature}Controller`**: A `@Stable` state-holder created via a `remember{Feature}Controller(...)` composable. It owns the camera SDK lifecycle, background threads, and hardware interactions [README.md:72-73]().
4. **`{Feature}Screen`**: The top-level composable that collects UI state using `collectAsStateWithLifecycle()`, embeds the content inside `CameraSampleScaffold`, and branches rendering with a `when(state)` block [README.md:74-75]().

---

## Controller-Owned Camera Lifecycles

Camera hardware and session lifecycles are managed entirely within controller classes, isolating the Android camera APIs from Composable re-compositions and ViewModels. 

```mermaid
graph TD
    subgraph "Controller Lifecycle Management"
        Composable["{Feature}Screen"] -->|remembers| Controller["{Feature}Controller"]
        Controller -->|extends BaseCamera2Controller or wraps| CameraProvider["ProcessCameraProvider / CameraManager"]
        CameraProvider -->|opens / binds| Hardware["Camera Hardware & Preview Surface"]
        Controller -->|dispatches lifecycle events via| Effect["DisposableEffect / LifecycleObserver"]
    end
```
*Sources: [README.md:72-73](), [AGENTS.md:76-79](), [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-71]()*

Controllers coordinate asynchronous camera opening, session reconfiguration, and cleanup using coroutines and handler threads [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:83-149](). By binding camera lifecycle ownership to a `@Stable` controller instantiated at the screen level, re-compositions do not inadvertently tear down active capture or recording sessions [AGENTS.md:90-94]().

---

## CameraX vs. Camera2 Architectural Split

The catalog provides implementations across both modern high-level and low-level camera APIs.

```mermaid
graph TD
    subgraph "Camera Implementation Split"
        Catalog["Catalog Navigation / App Shell"]
        
        subgraph "CameraX Track"
            CXController["ProcessCameraProvider"]
            CXUseCases["Preview / ImageCapture / ImageAnalysis / VideoCapture"]
            CXView["CameraXPreview / CameraXViewfinder"]
        end
        
        subgraph "Camera2 Track"
            C2Controller["BaseCamera2Controller"]
            C2Pipeline["CameraDevice / CaptureSession / CaptureRequest"]
            C2View["Camera2Preview / Viewfinder"]
        end

        Catalog -->|routes to| CXController
        Catalog -->|routes to| C2Controller
        CXController --> CXUseCases --> CXView
        C2Controller --> C2Pipeline --> C2View
    end
```
*Sources: [README.md:3-6](), [AGENTS.md:98-106](), [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-74]()*

- **CameraX Track**: Built around `ProcessCameraProvider` and distinct use cases (`Preview`, `ImageCapture`, `ImageAnalysis`, `VideoCapture`). Renders via `CameraXPreview` leveraging `androidx.camera.compose.CameraXViewfinder`. For details, see [CameraX API Fundamentals](#2.1).
- **Camera2 Track**: Built around `CameraManager`, `CameraDevice`, `CameraCaptureSession`, and `CaptureRequest`. Low-level common plumbing is encapsulated inside `BaseCamera2Controller` and rendered via `Camera2Preview` using `androidx.camera.viewfinder.compose.Viewfinder`. For details, see [Camera2 API Fundamentals](#2.2).

---

