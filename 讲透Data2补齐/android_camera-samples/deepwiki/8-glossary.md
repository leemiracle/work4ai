<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 8 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [app/src/main/res/values/strings.xml](app/src/main/res/values/strings.xml)
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt](core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt)
- [docs/screenshots/home.png](docs/screenshots/home.png)
- [docs/screenshots/home_filtered.png](docs/screenshots/home_filtered.png)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt)

</details>



This page defines codebase-specific terms, architectural concepts, Jetpack APIs, build tools, and domain terminology utilized throughout the Android Camera Samples Catalog repository.

---

## 1. Catalog & Registry Terms

### sampleCatalog
The central registry list containing all registered sample items in the catalog application. It defines routes, categories, tags, and metadata for every showcased Camera2 and CameraX feature [README.md:95-97]().
- **Sources:** `[README.md:95-97]()`, `[AGENTS.md:89-90]()`

### SampleCatalogItem
A data structure representing an individual sample inside `sampleCatalog`. It specifies the sample's route name, display title, description resource, and category tag (Images, Video, ML, Graphics, Extensions, Controls).
- **Sources:** `[README.md:95-97]()`, `[app/src/main/res/values/strings.xml:23-85]()`

---

## 2. Architecture & UI Terms

### UDF Triad (UiState / ViewModel / Controller / Screen)
The canonical four-file architectural pattern enforced across every sample module [README.md:63-76](), [AGENTS.md:64-82]():
1. **`{Feature}UiState`**: A `sealed interface` representing the discrete UI states (`Initial`, previewing, capturing, recording, `Error`).
2. **`{Feature}ViewModel`**: A Hilt ViewModel exposing a single `StateFlow<UiState>` containing zero Android `Context`, `Activity`, or lifecycle references.
3. **`{Feature}Controller`**: A `@Stable` state holder owning the camera SDK lifecycle and low-level bindings.
4. **`{Feature}Screen`**: The top-level composable observing state via `collectAsStateWithLifecycle` [README.md:74]() and delegating rendering.

```mermaid
graph TD
    subgraph "UDF Triad Entities"
        UiState["FeatureUiState"]
        ViewModel["FeatureViewModel"]
        Controller["FeatureController"]
        Screen["FeatureScreen"]
    end
    Screen -->|"Observes StateFlow"| ViewModel
    ViewModel -->|"Exposes UiState"| UiState
    Screen -->|"Delegates Camera Lifecycle"| Controller
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Architectural mapping of the UDF triad and controller entity bindings.*

- **Sources:** `[README.md:63-76]`, `[AGENTS.md:64-82]()`

### CameraSampleScaffold
A shared UI component inside `:core-ui` that provides uniform screen scaffolding, permission verification flow, top bars, and status overlays for all samples [README.md:88](), [AGENTS.md:81]().
- **Sources:** `[README.md:88]`, `[AGENTS.md:81]()`

### Console Theme (`AISampleCatalogTheme`)
The Material 3 design system implemented in `:core-theme` featuring a violet accent palette, custom typography (Space Grotesk and Space Mono via Google Fonts), and dark-first styling [README.md:83](), [AGENTS.md:37]().
- **Sources:** `[README.md:83]`, `[AGENTS.md:37]()`

### Compose BOM
The Jetpack Compose Bill of Materials (`2026.06.00`) used to version-lock all Compose library dependencies consistently across the multi-module build graph [AGENTS.md:58-62]().
- **Sources:** `[AGENTS.md:58-62]()`

---

## 3. Camera Plumbing & Preview Terms

### BaseCamera2Controller
An abstract base class in `:core-camera` that encapsulates low-level Camera2 boilerplate: background `HandlerThread` management, camera discovery by lens facing, display rotation transformation math, tap-to-focus rect calculation, and `CameraCaptureSession` setup [README.md:84](), [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-66]().
- **Sources:** `[README.md:84]`, `[core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-66]()`

### CameraXPreview / Camera2Preview
Shared leaf composables inside `:core-camera` that render live camera streams using `androidx.camera.compose.CameraXViewfinder` and `androidx.camera.viewfinder.compose.Viewfinder` respectively [AGENTS.md:100-103]().
- **Sources:** `[AGENTS.md:100-103]()`

### Viewfinder Rule
A strict architectural coding convention requiring that camera previews *must* be rendered exclusively via `CameraXPreview` or `Camera2Preview` using official Jetpack Viewfinder libraries. Instantiating deprecated legacy views (`PreviewView`, `ViewfinderView`, `SurfaceView`, or `TextureView`) is explicitly prohibited [AGENTS.md:15-18]().

```mermaid
graph TD
    subgraph "Camera SDK Space"
        CameraX["CameraX ProcessCameraProvider"]
        Camera2["Camera2 CameraDevice"]
    end
    subgraph "Viewfinder Rule Enforcement"
        CXPreview["CameraXPreview"]
        C2Preview["Camera2Preview"]
        Forbidden["PreviewView / SurfaceView / TextureView"]
    end
    CameraX -->|"SurfaceRequest"| CXPreview
    Camera2 -->|"Surface"| C2Preview
    Forbidden -.->|"BANNED"| X((Error))
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Flow enforcement demonstrating compliance with the Viewfinder rule.*

- **Sources:** `[AGENTS.md:15-18]`

### MediaStoreSaver
A utility component in `:core-camera` responsible for writing captured image, video, and RAW/DNG files directly into the Android `MediaStore` collection under `DCIM/Camera` [README.md:38](), [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:45]().
- **Sources:** `[README.md:38]`, `[samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:45]()`

---

## 4. Advanced Camera Features

### Ultra HDR / Gain Map
An image capture format (`JPEG_R`) that embeds a high-dynamic-range gain map alongside a standard SDR base image [README.md:49](), [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt:84-95](). This allows compatible displays on Android 14+ to dynamically lift highlights when rendered using HDR window color modes.
- **Sources:** `[README.md:49]`, `[samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt:84-95]()`

### Constrained High-Speed Session (`CameraConstrainedHighSpeedCaptureSession`)
A specialized Camera2 capture session used for slow-motion recording that configures fixed high frame-rate ranges (e.g., 120 fps or 240 fps) paired with `MediaRecorder` [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:80-89]().
- **Sources:** `[samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:80-89]()`

### DynamicRange
A CameraX configuration parameter used to query, negotiate, and record 10-bit HDR video streams (`DYNAMIC_RANGE_HLG_10` or `DYNAMIC_RANGE_HDR10`) [README.md:41]().
- **Sources:** `[README.md:41]()`

### CameraEffect
A CameraX processing abstraction enabling real-time stream alterations (such as color filters, graphics, or ML-driven overlays) applied directly to the viewfinder and capture pipelines [README.md:50]().
- **Sources:** `[README.md:50]()`

### Extensions (`CameraX` extensions / `CameraExtensionSession`)
APIs providing access to vendor-implemented device capabilities such as Night mode, Bokeh (portrait blur), HDR, and face retouching across both CameraX and Camera2 [README.md:48]().
- **Sources:** `[README.md:48]()`

---

## 5. Build, CI & Tooling Terms

### KSP (Kotlin Symbol Processing)
The annotation processing tool utilized by Hilt and other modern Kotlin compiler plugins for efficient metadata generation during the build [AGENTS.md:58-62]().
- **Sources:** `[AGENTS.md:58-62]()`

### createSample (`CreateSampleTask`)
A custom Gradle buildSrc task that programmatically scaffolds a new sample module, updates `settings.gradle.kts`, wires app dependencies, adds string resources, and updates `SampleCatalog.kt` [README.md:99-111]().
- **Sources:** `[README.md:99-111]()`

### Spotless
The code formatting plugin enforcing ktlint rules and Apache 2.0 license headers across all source files [README.md:117-120](), [AGENTS.md:30-31](). Code formatting is strictly enforced by CI via `./gradlew spotlessCheck` [AGENTS.md:54]().
- **Sources:** `[README.md:117-120]`, `[AGENTS.md:30-31]`, `[AGENTS.md:54]()`