<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 4 Shared Core Modules · fetched 2026-11-22 -->

# Shared Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core-camera/build.gradle.kts](core-camera/build.gradle.kts)
- [core-ui/build.gradle.kts](core-ui/build.gradle.kts)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt)
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt](samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt)

</details>



The Android Camera Samples catalog is structured around three shared core modules—`:core-camera`, `:core-ui`, and `:core-theme`—that provide foundational plumbing, reusable UI components, and a consistent design system for all ~30 sample modules. By centralizing these layers, individual samples avoid boilerplates like lifecycle binding, permission handling, Jetpack Compose layouts, and Material 3 styling.

**Diagram: Shared Core Modules Dependency Graph**
```mermaid
graph TD
    subgraph "Samples"
        SampleModule["sample-module<br>(e.g. camerax-takeaphoto, camera2-takeaphoto)"]
    end

    subgraph "Core Modules"
        CoreUi[":core-ui<br>(core-ui/build.gradle.kts)"]
        CoreCamera[":core-camera<br>(core-camera/build.gradle.kts)"]
        CoreTheme[":core-theme"]
    end

    SampleModule --> CoreUi
    CoreUi --> CoreCamera
    CoreUi --> CoreTheme
```
Sources: [core-ui/build.gradle.kts:77-80](), [core-camera/build.gradle.kts:59-79]()

---

## 4.1. core-camera: Camera Plumbing

The `:core-camera` module encapsulates low-level and high-level camera integration logic. It re-exports essential Jetpack CameraX dependencies (`androidx.camera.core`, `androidx.camera.camera2`, `androidx.camera.lifecycle`, `androidx.camera.compose`, and `androidx.camera.viewfinder`) alongside coroutines-guava helpers for asynchronous camera operations [core-camera/build.gradle.kts:59-79]().

Key components hosted in `:core-camera` include:
- **`BaseCamera2Controller`**: An abstract base class managing Camera2 device lifecycles, background handler threads, repeating preview requests, focus/exposure metering, and surface transformations.
- **`Camera2Preview` & `CameraXPreview`**: Composable viewfinders built to render Camera2 and CameraX output streams efficiently.
- **`DisplayRotation` & `ImageUtils`**: Utilities for calculating device orientation, sensor rotations, and converting/scaling captured buffers.
- **`MediaStoreSaver`**: Standardized persistence utility for saving photos and recorded videos into shared MediaStore collections.
- **`CameraPermissions`**: Runtime permission checks and utility helpers for camera and audio access.

For full implementation details, see [core-camera: Camera Plumbing](#4.1).

Sources: [core-camera/build.gradle.kts:59-79]()

---

## 4.2. core-ui: Scaffold, Overlays and Controls

The `:core-ui` module depends on `:core-camera` and `:core-theme` to deliver a cohesive, reusable UI toolkit for all camera samples [core-ui/build.gradle.kts:77-80](). It standardizes the presentation of viewfinder controls, capture buttons, and post-capture previews.

Key UI components provided by `:core-ui` include:
- **`CameraSampleScaffold`**: The standard layout wrapper providing a top bar, API badges (`Camera2` vs `CameraX`), status notifications, and content slots.
- **Controls & Overlays**: `CameraControls`, `ZoomControls`, `ValueSlider`, `FocusIndicator`, and `SettingsOverlay` for manipulating zoom, exposure, torch, and manual parameters.
- **Media & Playback**: `CapturedMedia`, `VideoPlayer` (backed by ExoPlayer and Media3 Compose views), `HdrWindowColorMode`, and `SaveFeedback`.

For full implementation details, see [core-ui: Scaffold, Overlays and Controls](#4.2).

Sources: [core-ui/build.gradle.kts:59-80]()

---

## 4.3. core-theme: The "Console" Design System

The `:core-theme` module establishes the aesthetic identity of the camera samples catalog. It implements a specialized Material 3 theme tailored around a violet accent palette and high-contrast typography (utilizing Space Grotesk and Space Mono fonts) designed to evoke a professional developer console feel.

Samples apply this design system uniformly via `AISampleCatalogTheme`, ensuring that home screens, catalog grids, and sample toolbars share consistent styling, typography scales, and dark/light color schemes.

For full implementation details, see [core-theme: The "Console" Design System](#4.3).

Sources: [core-ui/build.gradle.kts:79]()

---

