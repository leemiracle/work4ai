# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [docs/screenshots/home.png](docs/screenshots/home.png)
- [docs/screenshots/home_filtered.png](docs/screenshots/home_filtered.png)

</details>



## Purpose and Scope

The **Android Camera Samples Catalog** is a single, stand-alone Android application that demonstrates the capabilities of the **Camera2** and **CameraX** APIs through a unified catalog of small, self-contained, **Compose-first** samples [README.md:1-6](). Rather than scattering disparate codebases across multiple projects, this catalog hosts approximately 30 focused sample modules. Each sample isolates a single feature—such as still capture, video recording, machine learning analysis, or vendor extensions—while leveraging a shared scaffolding layer to eliminate boilerplate [README.md:4-6]().

As a parent overview page, this document introduces the repository's module graph, architectural philosophy, and catalog structure. For hands-on instructions, see [Getting Started](#1.1). For coding rules, the UDF triad, and contributor standards, see [Repository Conventions and AGENTS Guide](#1.2).

Sources: [README.md:1-6](), [AGENTS.md:8-12]()

---

## Module Graph and Architecture

The project is structured as an acyclic Gradle multi-module graph [AGENTS.md:33-44](). The core shared layers (`:core-theme`, `:core-camera`, `:core-ui`) encapsulate design tokens, camera controllers, and reusable UI components, allowing individual sample modules under `samples/` to concentrate strictly on feature implementation [README.md:77-94]().

```mermaid
graph TD
    subgraph AppNamespace [":app Module"]
        MainActivity["MainActivity"]
        CatalogApp["CatalogApp"]
    end

    subgraph CoreLayers ["Shared Core Modules"]
        CoreTheme[":core-theme"]
        CoreCamera[":core-camera"]
        CoreUi[":core-ui"]
    end

    subgraph SampleModules ["Sample Library Modules"]
        SampleItem["samples/{api}-{feature}"]
    end

    MainActivity --> CatalogApp
    CatalogApp --> SampleItem
    SampleItem --> CoreCamera
    SampleItem --> CoreUi
    CoreUi --> CoreTheme
    CoreUi --> CoreCamera

    style AppNamespace fill:none,stroke:#333,stroke-width:1px
    style CoreLayers fill:none,stroke:#333,stroke-width:1px
    style SampleModules fill:none,stroke:#333,stroke-width:1px
```

Sources: [README.md:77-94](), [AGENTS.md:33-44]()

---

## Catalog Registry and Navigation

The catalog is driven by a central domain registry, `sampleCatalog`, defined in [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145](). Each sample is registered as a `SampleCatalogItem` specifying its metadata, category, tags, route string, and a composable entry point [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:58-65](). The application shell dynamically constructs the Navigation-Compose `NavHost` from this list [README.md:95-97]().

```mermaid
graph TD
    subgraph DomainRegistry ["Domain Space"]
        Catalog["sampleCatalog"]
        Item["SampleCatalogItem"]
    end

    subgraph AppNavigation ["App Shell Space"]
        NavHost["NavHost"]
        CatalogScreen["CatalogHomeGrid"]
    end

    Catalog -->|Contains| Item
    Item -->|Exposes route & screen| NavHost
    CatalogScreen -->|Renders items from| Catalog

    style DomainRegistry fill:none,stroke:#333,stroke-width:1px
    style AppNavigation fill:none,stroke:#333,stroke-width:1px
```

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145](), [README.md:95-97]()

---

## Child Pages Reference

Detailed documentation for building, running, and contributing to the repository is partitioned into the following child pages:

- **Getting Started (#1.1)** — Instructions on cloning the repository, required JDK/SDK toolchains, Gradle wrapper commands, and executing specific samples.
- **Repository Conventions and AGENTS Guide (#1.2)** — Enforcement of the UDF triad (`UiState` / `ViewModel` / `Controller` / `Screen`), the Viewfinder rule, Hilt dependency injection, module naming rules, and contributor guidelines defined in `AGENTS.md`.

Sources: [README.md:20-28](), [AGENTS.md:13-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.java-version](.java-version)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [samples/camera2-takeaphoto/build.gradle.kts](samples/camera2-takeaphoto/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



## Purpose and Scope

This page outlines the foundational steps required to clone, configure, build, and execute the Android Camera Samples Catalog application. It details the required toolchains, JDK/SDK versions, Gradle configurations, repository module structures, and instructions for running both the primary catalog shell and individual sample modules.

---

## Prerequisites and Toolchain Requirements

Building and executing the codebase requires specific software versions configured in the environment:

*   **Java Development Kit (JDK):** JDK 17 is strictly required to compile the project, matching the toolchain definitions and runtime targets `[.java-version:1-1]`, `[samples/camera2-takeaphoto/build.gradle.kts:58-58]`.
*   **Android SDK:** 
    *   `compileSdk` = `37` `[samples/camera2-takeaphoto/build.gradle.kts:26-26]`
    *   `minSdk` = `23` `[samples/camera2-takeaphoto/build.gradle.kts:33-33]`
*   **Build System:** Gradle wrapper included in the repository (`./gradlew`). Dependency versions are centrally managed via `[gradle/libs.versions.toml:1-84]()`.

Sources: `[.java-version:1-1]`, `[samples/camera2-takeaphoto/build.gradle.kts:26-58]`, `[gradle/libs.versions.toml:1-84]()`

---

## Repository Clone and Build Structure

To obtain the source code and initialize the project structure, clone the repository from GitHub:

```bash
git clone https://github.com/android/camera-samples.git
cd camera-samples
```

The build is coordinated by `settings.gradle.kts`, which declares the root project name as `"Camera Samples Catalog"` and registers all shared core modules and individual sample modules `[settings.gradle.kts:39-74]`.

### Module Graph Mapping

The following diagram bridges the high-level system components to their concrete Gradle module definitions within the codebase:

```mermaid
graph TD
    RootProject["RootProject (Camera Samples Catalog)"] --> AppMod["AppModule (:app)"]
    RootProject --> CoreCameraMod["CoreCameraModule (:core-camera)"]
    RootProject --> CoreUiMod["CoreUiModule (:core-ui)"]
    RootProject --> CoreThemeMod["CoreThemeModule (:core-theme)"]
    RootProject --> SampleCam2Module["SampleCamera2Module (:samples:camera2-takeaphoto)"]
    RootProject --> SampleCamXModule["SampleCameraXModule (:samples:camerax-takeaphoto)"]

    AppMod --> CoreCameraMod
    AppMod --> CoreUiMod
    AppMod --> CoreThemeMod
    SampleCam2Module --> CoreCameraMod
    SampleCam2Module --> CoreUiMod
    SampleCamXModule --> CoreCameraMod
    SampleCamXModule --> CoreUiMod
```
Sources: `[settings.gradle.kts:39-74]`, `[samples/camera2-takeaphoto/build.gradle.kts:77-78]()`

---

## Building via Gradle

The project utilizes Gradle with strict dependency resolution management `[settings.gradle.kts:31-37]`. To build all debug variants and verify compilation across the entire module graph, execute the Gradle wrapper from the project root:

```bash
./gradlew assembleDebug
```

### Build Execution Pipeline

The compilation process resolves dependencies through the version catalog and applies Java 17 toolchain settings across application and library modules:

```mermaid
graph TD
    GradleInvocation["GradleInvocation (./gradlew assembleDebug)"] --> SettingsAnalysis["SettingsAnalysis (settings.gradle.kts)"]
    SettingsAnalysis --> CatalogResolution["CatalogResolution (gradle/libs.versions.toml)"]
    CatalogResolution --> PluginLoading["PluginLoading (com.android.application / ksp / compose)"]
    PluginLoading --> CompileModules["CompileModules (Java 17 / CompileSdk 37)"]
```
Sources: `[gradle/libs.versions.toml:1-84]`, `[settings.gradle.kts:31-74]`, `[samples/camera2-takeaphoto/build.gradle.kts:17-59]()`

---

## Running the Catalog App and Specific Samples

1. **Open in Android Studio:** Open the root directory (`camera-samples`) in Android Studio (Ladybug or newer recommended with Kotlin 2.4.0 support).
2. **Sync Project:** Allow Android Studio to sync the Gradle project and fetch dependencies defined in `[gradle/libs.versions.toml:1-84]()`.
3. **Run Catalog Shell:** Select the `:app` run configuration and deploy to a connected physical device running Android 6.0 (API 23) or higher.
4. **Run a Specific Sample:** Individual samples such as `:samples:camera2-takeaphoto` or `:samples:camerax-takeaphoto` are structured as Android library modules that plug directly into the `:app` container module via dynamic navigation routing `[settings.gradle.kts:44-45]`, `[samples/camera2-takeaphoto/build.gradle.kts:77-78]()`.

Sources: `[settings.gradle.kts:40-74]`, `[samples/camera2-takeaphoto/build.gradle.kts:17-79]()`

---

# Page: Repository Conventions and AGENTS Guide

# Repository Conventions and AGENTS Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/CreateSampleTask.kt](buildSrc/src/main/kotlin/CreateSampleTask.kt)
- [docs/screenshots/home.png](docs/screenshots/home.png)
- [docs/screenshots/home_filtered.png](docs/screenshots/home_filtered.png)

</details>



## Purpose and Scope

This page outlines the strict coding conventions, architectural patterns, and contributor guidelines enforced across all modules in the Android Camera Samples Catalog. Every sample module in the repository adheres to a standardized Unidirectional Data Flow (UDF) architecture, strict viewfinder rules, dependency injection standards via Hilt, and automated formatting requirements defined in `AGENTS.md`.

Sources: `AGENTS.md:1-32`, `README.md:63-76`

---

## 1. The Layered UDF Triad and Controller Pattern

Every sample in the repository is structured as an isolated Gradle library module under `samples/{api}-{feature}/` adhering to a four-file pattern: `UiState`, `ViewModel`, `Controller`, and `Screen`. 

The data flows unidirectionally: the user interacts with the `Screen`, which invokes actions or reads state exposed by the `ViewModel`. The `ViewModel` processes business logic and updates a private `MutableStateFlow` surfaced immutably as a `StateFlow<UiState>`. The camera lifecycle and hardware operations are entirely encapsulated within a `@Stable` controller class created via a composable remember function.

```mermaid
graph TD
    sub5["User Interaction Space"]
    direction TB
    A["{Api}{Feature}Screen.kt"] -->|invokes events| B["{Api}{Feature}ViewModel.kt"]
    B -->|exposes StateFlow| A
    A -->|delegates camera ops| C["{Api}{Feature}Controller.kt"]
    C -->|controls SDK| D["ProcessCameraProvider / BaseCamera2Controller"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Component interactions bridging architectural layers to file entities.*

### Key Architectural Classes and Roles

* **`{Feature}UiState`**: Implemented as a `sealed interface` containing states such as `Initial`, feature-specific working states (e.g., `Previewing`, `Recording`, `Captured`), `Error(message)`, and `Unsupported` [AGENTS.md:69-71]().
* **`{Feature}ViewModel`**: Annotated with `@HiltViewModel` and `@Inject constructor`. It exposes a single `StateFlow<UiState>` and must **never** reference `Context`, `Activity`, `Resources`, or lifecycle handles [AGENTS.md:72-75]().
* **`{Feature}Controller`**: A `@Stable` state-holder class that owns the underlying camera SDK lifecycle (open/close, capture sessions, recording). Camera2 controllers extend `BaseCamera2Controller`, while CameraX controllers wrap `ProcessCameraProvider`. It is the sole component permitted to hold a `Context` reference [AGENTS.md:76-79]().
* **`{Feature}Screen`**: The top-level composable that collects state using `collectAsStateWithLifecycle()`, wraps layout in `CameraSampleScaffold(...)`, and branches rendering via a `when (state)` expression [AGENTS.md:80-81]().

Sources: `AGENTS.md:64-81`, `README.md:63-76`, `buildSrc/src/main/kotlin/CreateSampleTask.kt:109-116`

---

## 2. The Viewfinder Rule and Hardware Abstraction

To ensure cross-device consistency and avoid legacy Android View interop bugs, the repository enforces strict viewfinder rules across all sample codebases.

```mermaid
graph TD
    sub6["Viewfinder Rendering Path"]
    direction TB
    A["CameraX Sample"] -->|SurfaceRequest| B["CameraXPreview (:core-camera)"]
    B -->|uses| C["androidx.camera.compose.CameraXViewfinder"]
    
    D["Camera2 Sample"] -->|CaptureSession| E["Camera2Preview (:core-camera)"]
    E -->|uses| F["androidx.camera.viewfinder.compose.Viewfinder"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Concrete viewfinder component rendering path mapping physical camera frames to Compose elements.*

### Viewfinder Enforcement Rules
1. **CameraX Previews**: Must render through `CameraXPreview` (`:core-camera`), which delegates to `androidx.camera.compose.CameraXViewfinder` [AGENTS.md:15-18, AGENTS.md:100-103]().
2. **Camera2 Previews**: Must render through `Camera2Preview` (`:core-camera`), which utilizes `androidx.camera.viewfinder.compose.Viewfinder` driven by a `BaseCamera2Controller` [AGENTS.md:100-103]().
3. **Forbidden APIs**: Instantiating `PreviewView`, `ViewfinderView`, `SurfaceView`, or `TextureView` in sample or UI code is strictly prohibited [AGENTS.md:15-18, AGENTS.md:104-105]().
4. **Hardware Capability Guarding**: Samples that rely on optional hardware features (such as extensions, high-speed slow-motion, or manual sensor controls) must check capabilities at runtime and render an `UnsupportedView` state rather than crashing [README.md:60-61, AGENTS.md:29]().

Sources: `AGENTS.md:15-32,98-106`, `README.md:60-61`

---

## 3. Module Naming, Dependency Graph, and Hilt Usage

The codebase is organized into an acyclic Gradle module graph where shared infrastructure modules handle heavy boilerplate, allowing sample modules to focus purely on feature implementation.

```mermaid
graph TD
    sub7["Acyclic Module Dependency Graph"]
    direction BT
    app[":app"] --> coreTheme[":core-theme"]
    app --> coreUi[":core-ui"]
    app --> sampleMod[":samples:{api}-{feature}"]
    sampleMod --> coreCamera[":core-camera"]
    sampleMod --> coreUi
    coreUi --> coreCamera
    coreUi --> coreTheme

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Module dependency flow showing strict leaf and aggregation relationships.*

### Dependency Rules and Conventions
* **Dependency Direction**: `app` depends on `:core-theme` and sample modules; sample modules depend on `:core-camera` and `:core-ui`; `:core-ui` depends via `api` on `:core-camera` and `:core-theme`; `:core-camera` and `:core-theme` are leaf modules [AGENTS.md:37-44]().
* **Naming Convention**: A sample module named `samples/{api}-{feature}` maps to package `com.android.{api}.{feature}` and uses standard naming prefixes: `{Api}{Feature}Screen`, `{Api}{Feature}ViewModel`, `{Api}{Feature}Controller`, and `{Api}{Feature}UiState` (where `{api}` is `camerax` or `camera2`) [AGENTS.md:46-48]().
* **Dependency Injection**: Hilt is used throughout. The application is annotated with `@HiltAndroidApp`, `MainActivity` uses `@AndroidEntryPoint`, and ViewModels are resolved using `hiltViewModel()` [AGENTS.md:95-96]().

Sources: `AGENTS.md:33-49,95-96`, `README.md:77-94`

---

## 4. Contributor Rules and `AGENTS.md` Mandates

Contributors and AI agents operating within the repository must comply with the strict development guardrails outlined in `AGENTS.md`.

* **No Loose Strings**: Hardcoding user-facing strings in composables or control labels is prohibited. All strings must reside in module-level `res/values/strings.xml` files and be accessed via `stringResource(...)` or `context.getString(...)` [AGENTS.md:22-24, AGENTS.md:107-109]().
* **Single Controller Call-Site**: When multiple UI states display the live camera feed (`Previewing`, `Recording`, etc.), instantiate the controller from a single shared branch (such as an `else ->` block). Separate instantiation per `when` branch causes lifecycle disposal, re-creation, and interruption of active media recordings [AGENTS.md:90-94]().
* **License Headers & Formatting**: Every source file must include the Apache 2.0 copyright header. Code formatting is enforced via Spotless (ktlint). Developers must execute `./gradlew spotlessApply` prior to submission [AGENTS.md:30-31, AGENTS.md:54-57]().

Sources: `AGENTS.md:13-32,54-57,90-94,107-109`, `build.gradle.kts:53-69`

---

## 5. Automated Sample Generation (`createSample`)

To maintain architectural uniformity when introducing new features, the build system includes a custom Gradle task (`CreateSampleTask`) that scaffolds a compliant sample module and wires it into the project graph [README.md:101-115]().

### Generator Execution and Actions

Executing the generator task via the Gradle wrapper creates the module skeleton, package directories, boilerplate UDF classes, and integration links:

```bash
./gradlew createSample \
  -PsampleName="camera2-flash" \
  -PscreenName="Camera2FlashScreen" \
  -Ptitle="Camera2 • Flash" \
  -Pdesc="Toggle the flash with Camera2" \
  -Ptype="camera2"
```

The `CreateSampleTask` action performs the following modifications automatically:
1. Generates `build.gradle.kts`, `consumer-rules.pro`, and `proguard-rules.pro` under `samples/{sampleName}/` [buildSrc/src/main/kotlin/CreateSampleTask.kt:101-107]().
2. Generates the four standard UDF files (`UiState`, `ViewModel`, `Controller`, and `Screen`) with appropriate package declarations and copyright headers [buildSrc/src/main/kotlin/CreateSampleTask.kt:43-59,109-116]().
3. Appends `include(":samples:{sampleName}")` to `settings.gradle.kts` [buildSrc/src/main/kotlin/CreateSampleTask.kt:118-123]().
4. Adds project dependencies to `app/build.gradle.kts` [buildSrc/src/main/kotlin/CreateSampleTask.kt:125-136]().
5. Registers title and description string resources in `app/src/main/res/values/strings.xml` [buildSrc/src/main/kotlin/CreateSampleTask.kt:138-147]().
6. Instantiates and registers a `SampleCatalogItem` entry inside `SampleCatalog.kt` [buildSrc/src/main/kotlin/CreateSampleTask.kt:149-170]().

Sources: `README.md:99-116`, `buildSrc/src/main/kotlin/CreateSampleTask.kt:1-171`

---

# Page: Architecture Overview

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

# Page: CameraX API Fundamentals

# CameraX API Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt)
- [samples/camerax-takeaphoto/build.gradle.kts](samples/camerax-takeaphoto/build.gradle.kts)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoUiState.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoUiState.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt)

</details>



This page explains the CameraX architecture utilized across the sample modules in the Android Camera Samples codebase. It covers `ProcessCameraProvider`, core use cases (`Preview`, `ImageCapture`, `ImageAnalysis`, `VideoCapture`), lifecycle integration, and viewfinder wrappers like `CameraXPreview`.

## Architecture Overview and ProcessCameraProvider

CameraX abstracts the lower-level `Camera2` API into modular, lifecycle-aware use cases. At the center of this architecture is `ProcessCameraProvider`, a singleton provider retrieved asynchronously via `ProcessCameraProvider.getInstance(context)` [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:104]().

The `CameraXTakeAPhotoController` class manages camera initialization, binding, and capture operations within sample modules [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:71-179]().

```mermaid
graph TD
    subgraph "Natural Space"
        AppStartup["App Startup"] --> ProviderInit["Initialize Camera Provider"]
        ProviderInit --> LifecycleBind["Bind Use Cases to Lifecycle"]
    end

    subgraph "Code Entity Space"
        LifecycleOwner["LifecycleOwner"] -->|passed to| ProcessCameraProviderInstance["ProcessCameraProvider.getInstance()"]
        ProcessCameraProviderInstance -->|await() returns| CameraProvider["ProcessCameraProvider"]
        CameraProvider -->|bindToLifecycle()| CameraInstance["androidx.camera.core.Camera"]
        CameraInstance --> CameraControlObj["CameraControl"]
    end

    AppStartup --> LifecycleOwner
    ProviderInit --> ProcessCameraProviderInstance
    LifecycleBind --> CameraProvider
```

Sources:
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:71-134]()

## Core Use Cases

CameraX structures camera capabilities into discrete use cases that can be combined depending on sample requirements:

| Use Case | Class Name | Role in Samples |
|----------|------------|-----------------|
| Preview | `androidx.camera.core.Preview` | Streams viewfinder frames to surface requests [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:95-100]() |
| ImageCapture | `androidx.camera.core.ImageCapture` | Handles still photography, setting capture mode and target rotation [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:89-93,136-139]() |
| ImageAnalysis | `androidx.camera.core.ImageAnalysis` | Provides CPU-accessible `ImageProxy` frames for ML Kit or CV processing |
| VideoCapture | `androidx.camera.video.VideoCapture` | Manages video encoding and recording through `Recorder` |

```mermaid
graph TD
    subgraph "Use Case Pipeline"
        PreviewUseCase["Preview"] -->|setSurfaceProvider| SurfaceReq["SurfaceRequest"]
        ImageCaptureUseCase["ImageCapture"] -->|takePicture| ImageProxyObj["ImageProxy"]
        ImageAnalysisUseCase["ImageAnalysis"] -->|setAnalyzer| AnalyzerCallback["Analyzer.analyze()"]
    end
```

Sources:
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:89-100]()

## Lifecycle Binding and Controller Integration

Samples integrate CameraX lifecycle binding inside Composable UI screens using `LifecycleOwner` and Jetpack Compose side-effects [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:109-144](). 

The `CameraXTakeAPhotoController` manages the binding lifecycle by unbinding previous use cases and binding `preview` and `imageCapture` to the provided `LifecycleOwner` [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:121-128]().

```mermaid
sequenceDiagram
    participant Screen as "CameraXTakeAPhotoScreen"
    participant Controller as "CameraXTakeAPhotoController"
    participant Provider as "ProcessCameraProvider"

    Screen->>Controller: openCamera()
    Controller->>Provider: ProcessCameraProvider.getInstance(appContext).await()
    Provider-->>Controller: cameraProvider
    Controller->>Provider: unbindAll()
    Controller->>Provider: bindToLifecycle(lifecycleOwner, cameraSelector, preview, imageCapture)
    Provider-->>Controller: camera
    Controller->>Controller: cameraControl = camera.cameraControl
```

Sources:
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:124-144]()
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:102-134]()

## CameraXPreview and Viewfinder Wrappers

The core camera module supplies reusable viewfinder wrappers such as `CameraXPreview` to render `SurfaceRequest` objects seamlessly within Jetpack Compose [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:146-154](). 

`CameraXTakeAPhotoController` exposes a mutable `surfaceRequest` state variable collected by the UI layer to feed into `CameraXPreview` [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:81-82,95-100]() and [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:146-154]().

Sources:
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:81-100]()
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:146-154]()

---

# Page: Camera2 API Fundamentals

# Camera2 API Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt](core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt)
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt](core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt)

</details>



This page explains the Camera2 architecture used across the Android Camera samples catalog. It covers the fundamental low-level components (`CameraDevice`, `CameraCaptureSession`, `CaptureRequest`), background handler thread execution, and how `BaseCamera2Controller` unifies open, close, focus, and viewfinder transformation plumbing for Compose-first samples. For the higher-level abstraction, see [CameraX API Fundamentals](#2.1).

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-66]()
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:32-41]()

## Core Architecture & Components

The Camera2 API follows an asynchronous, request-based pipeline model. Applications interact with hardware through system services and device sessions rather than direct synchronous function calls.

### Architecture Overview Diagram

```mermaid
flowchart TB
    subgraph "Camera2 Plumbing Architecture"
        App["Application / Controller"]
        CM["CameraManager"]
        CD["CameraDevice"]
        CCS["CameraCaptureSession"]
        CR["CaptureRequest.Builder"]
        Surf["Viewfinder / ImageReader Surface"]
        
        App -- "1. query & open" --> CM
        CM -- "2. callbacks" --> CD
        CD -- "3. createCaptureSession" --> CCS
        App -- "4. createRequest" --> CR
        CR -- "5. target surface" --> Surf
        CCS -- "6. repeating / single requests" --> Surf
    end
```

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:80-94]()

### Key Components

- **`CameraManager`**: System service responsible for enumerating camera devices, querying `CameraCharacteristics`, and opening camera connections [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:80-81]().
- **`CameraDevice`**: Represents an active connection to a specific physical camera sensor. Opened asynchronously via `CameraDevice.StateCallback` [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:86]().
- **`CameraCaptureSession`**: Created by passing target output surfaces (`Surface`, `ImageReader`, `MediaRecorder`) to `CameraDevice`. Manages the continuous streaming of capture requests [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:87]().
- **`CaptureRequest` & `CaptureRequest.Builder`**: Encapsulates all capture parameters for a frame or stream (exposure, focus mode, zoom ratio, target surfaces) [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:88]().

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:80-94]()

---

## Background Handler Threads and Serialization

To prevent blocking the main (UI) thread during expensive camera operations and frame callbacks, Camera2 operations must be dispatched to a dedicated background thread.

### Thread Management in `BaseCamera2Controller`

`BaseCamera2Controller` provisions a dedicated `HandlerThread` named `"CameraBackground"` upon initialization and wraps its looper into a background `Handler`:

```kotlin
private val backgroundThread = HandlerThread("CameraBackground").apply { start() }
protected val backgroundHandler = Handler(backgroundThread.looper)
```

Opening and closing camera actions are explicitly posted to this background handler to serialize lifecycle transitions and protect UI frame rates:

```kotlin
fun openCamera() {
    backgroundHandler.post { openCameraLocked() }
}
```

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:83-84]()
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:145-149]()

### Thread Sequencing Diagram

```mermaid
sequenceDiagram
    participant UI as "Main / UI Thread"
    participant BC as "BaseCamera2Controller"
    participant HT as "HandlerThread: CameraBackground"
    participant CD as "CameraDevice"
    
    UI->>BC: openCamera() / closeCamera()
    BC->>HT: backgroundHandler.post { openCameraLocked() }
    Note over HT: Serialized execution off UI thread
    HT->>CD: cameraManager.openCamera(...)
    CD-->>HT: onOpened / onDisconnected callbacks
```

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:145-149]()

---

## `BaseCamera2Controller` Shared Plumbing

Every low-level Camera2 sample in the catalog inherits from `BaseCamera2Controller` in `:core-camera` [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:68-71](). This class centralizes repetitive boilerplate:

1. **Lens Facing Discovery**: Resolves the camera ID matching `isFrontCamera` (`LENS_FACING_FRONT` vs `LENS_FACING_BACK`) [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:101-113]().
2. **Transform & Rotation Mathematics**: Computes sensor orientation relative to display rotation (`Surface.ROTATION_0`, `_90`, etc.) and constructs `TransformationInfo` for the Compose `Viewfinder` [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:115-143]().
3. **Tap-to-Focus Plumbing**: Converts normalized view coordinates into metering rectangles (`MeteringRectangle`) and triggers auto-focus scan cycles.
4. **Lifecycle Resource Management**: Handles safe closure of `CameraCaptureSession` and `CameraDevice` instances.

### Code-Entity Mapping for Controller Plumbing

```mermaid
flowchart TD
    subgraph "core-camera Module"
        BCC["BaseCamera2Controller"]
        C2P["Camera2Preview"]
        TInfo["TransformationInfo"]
    end
    
    subgraph "Sample Controller (e.g. Camera2SlowMotionController)"
        SM["Camera2SlowMotionController"]
    end
    
    SM -- "extends" --> BCC
    C2P -- "observes surfaceRequest & transformationInfo" --> BCC
    BCC -- "computes rotation & crop" --> TInfo
```

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:68-143]()
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:43-98]()
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:90-97]()

---

## Viewfinder Integration with Compose

Unlike legacy Camera2 implementations that rely on `TextureView` or `SurfaceView` inside XML layouts, the sample catalog uses the Jetpack Camera Viewfinder library (`androidx.camera.viewfinder.compose.Viewfinder`) [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:18]().

### `Camera2Preview` Composable Workflow

The `Camera2Preview` composable bridges lifecycle events, display rotation changes, touch gestures, and the controller's surface requests:

```kotlin
@Composable
fun Camera2Preview(
    controller: BaseCamera2Controller,
    modifier: Modifier = Modifier,
    onFocusTap: ((Offset) -> Unit)? = null,
)
```

- **Lifecycle Observation**: Automatically calls `controller.openCamera()` on `ON_RESUME` and `controller.closeCamera()` on `ON_PAUSE` via `LifecycleEventObserver` [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:55-75]().
- **Surface Session Callback**: When the `Viewfinder` provides a native `Surface`, `onSurfaceSession` invokes `controller.runViewfinderSession(surface)` [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:94-96]().
- **Gesture Detection**: Detects tap coordinates to execute autofocus via `controller.focus(...)` [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:85-91]().

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:32-99]()

---

## Conclusion

The Camera2 API provides fine-grained hardware control through asynchronous capture sessions and request builders. By encapsulating background thread scheduling, display rotation transforms, and viewfinder session lifecycles inside `BaseCamera2Controller` and `Camera2Preview`, the camera samples avoid boilerplate while demonstrating advanced low-level features like constrained high-speed slow motion and manual controls.

Sources:
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-66]()
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:32-41]()

---

# Page: Sample Module Pattern (UiState / ViewModel / Controller / Screen)

# Sample Module Pattern (UiState / ViewModel / Controller / Screen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoUiState.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoUiState.kt)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt)
- [samples/camerax-takeaphoto/build.gradle.kts](samples/camerax-takeaphoto/build.gradle.kts)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoUiState.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoUiState.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt)

</details>



### Purpose and Scope
This section details the canonical four-file architecture pattern utilized across all sample modules in the Android Camera Samples Catalog (`:samples/*`). Each sample implements a strict Unidirectional Data Flow (UDF) triad (`UiState`, `ViewModel`, `Screen`) combined with a platform-specific camera controller (`Controller`) that encapsulates either `Camera2` or `CameraX` plumbing. This architecture cleanly separates UI composition, state management, asynchronous processing, and low-level camera lifecycle operations.

Sources: 
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:1-135]()`
- `[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:1-169]()`

---

### The Four-File Pattern Anatomy

Every sample in the repository follows a predictable structural breakdown composed of four primary entities:

1. **`UiState`**: A sealed interface representing immutable state snapshots for the sample (`Initial`, `Capturing`, `PhotoCaptured`, `Error`).
2. **`ViewModel`**: A Hilt-annotated `ViewModel` (`HiltViewModel`) that exposes a `StateFlow<UiState>` and handles business logic, asynchronous image transformations, and gallery persistence.
3. **`Screen`**: A root Jetpack Compose composable that collects the `UiState` via `collectAsStateWithLifecycle()`, renders scaffolds (`CameraSampleScaffold`), and delegates user actions to the `ViewModel` or `Controller`.
4. **`Controller`**: A stateful `@Stable` class (or remember-wrapper) managing the camera pipeline, previews, capture sessions, and focus actions.

Sources:
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoUiState.kt:20-35]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:37-126]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:50-95]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:60-172]()`

---

### Architecture Mapping (Code Entity Space)

The following diagram associates the abstract architectural layers with concrete classes implemented in `camera2-takeaphoto`.

```mermaid
graph TD
    subgraph "UiState Layer"
        A["Camera2TakeAPhotoUiState"] --> B["Camera2TakeAPhotoUiState.Capturing"]
        A --> C["Camera2TakeAPhotoUiState.PhotoCaptured"]
        A --> D["Camera2TakeAPhotoUiState.Error"]
    end

    subgraph "ViewModel Layer"
        E["Camera2TakeAPhotoViewModel"] -->|"Exposes StateFlow"| A
        E -->|"Calls MediaStoreSaver"| F["MediaStoreSaver"]
    end

    subgraph "Screen Layer"
        G["Camera2TakeAPhotoScreen"] -->|"Observes"| E
        G -->|"Renders UI"| H["CapturingContent"]
    end

    subgraph "Controller Layer"
        H -->|"Instantiates"| I["rememberCamera2TakeAPhotoController"]
        I -->|"Extends"| J["BaseCamera2Controller"]
        J -->|"Manages"| K["ImageReader & CameraDevice"]
    end
```
Sources:
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoUiState.kt:20-35]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:37-49]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:50-135]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:40-85]()`

---

### Unidirectional Data Flow (UDF) & Capture Sequence

When a user interacts with the viewfinder (e.g., tapping the shutter button or switching cameras), actions flow downward through callbacks while state updates flow upward via `StateFlow`.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Screen as "Camera2TakeAPhotoScreen"
    participant Controller as "Camera2TakeAPhotoController"
    participant VM as "Camera2TakeAPhotoViewModel"
    participant Saver as "MediaStoreSaver"

    User->>Screen: "Tap Shutter"
    Screen->>Controller: "takePicture()"
    Controller->>Controller: "Capture image to ImageReader"
    Controller->>VM: "onPhotoCaptured(Image, orientation)"
    VM->>VM: "processImage() on Dispatchers.IO"
    VM->>VM: "_uiState.value = PhotoCaptured(bitmap)"
    VM-->>Screen: "StateFlow emission update"
    Screen->>Screen: "Render CapturedImagePreview"
    User->>Screen: "Tap Done"
    Screen->>VM: "saveAndFinish()"
    VM->>Saver: "saveBitmap(context, bitmap)"
    Saver-->>VM: "Uri Result"
    VM-->>Screen: "Emit SaveEvent & Navigate Back"
```
Sources:
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:116-135]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:77-121]()`
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:116-150]()`

---

### Implementation Details: State Management (`UiState` & `ViewModel`)

The `ViewModel` manages the mutable backing property `_uiState` and exposes an immutable `StateFlow<UiState>`. It also hosts a one-shot `Channel<SaveEvent>` to report save outcomes (success or failure) to the UI toast observer (`ObserveSaveEvents`).

```kotlin
// Example snippet structure reference from Camera2TakeAPhotoViewModel.kt
```
- **State Transitions**: `initialize()` transitions from `Initial` to `Capturing`. Tapping the switch button updates `Capturing.isFrontCamera` (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:63-71]()`).
- **Re-entrancy Protection**: `isSaving` guards against double taps on the save confirmation dialog (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:52-114]()`).

Sources:
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:37-126]()`
- `[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt:34-109]()`

---

### UI Composition (`Screen` & `CapturingContent`)

The `Screen` composable acts as the router for UI states. It wraps its content inside `CameraSampleScaffold`, which provides system bar padding, permission checks, and API badges (`CameraApi.CAMERA2` or `CameraApi.CAMERAX`).

- **Persistence across state changes**: To prevent the underlying camera controller from being destroyed and recreated when transitioning from `Capturing` to `PhotoCaptured`, both states share a single `CapturingContent` invocation site (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:73-92]()`).
- **Overlays**: Composes `RuleOfThirdsGrid`, `FocusIndicator`, `ViewfinderTopBar`, and `CameraControlsBar` (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:122-134]()`).

Sources:
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:50-135]()`
- `[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt:55-169]()`

---

### Controller Mechanics (`Camera2` vs `CameraX`)

The pattern accommodates both camera APIs by abstracting session management into dedicated controller classes:

| Feature | `Camera2TakeAPhotoController` | `CameraXTakeAPhotoController` |
| :--- | :--- | :--- |
| **Base Class / Wrapper** | Extends `BaseCamera2Controller` (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:65]`) | Standalone class utilizing `ProcessCameraProvider` (`[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:71-85]`) |
| **Lifecycle Integration** | Manual open/close via `DisposableEffect` and `BaseCamera2Controller` callbacks (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:113-115]`) | Bound to Jetpack `LifecycleOwner` via `ProcessCameraProvider.bindToLifecycle` (`[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:122-128]`) |
| **Capture Pipeline** | `ImageReader` configured with `ImageFormat.JPEG` (`[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:75-84]`) | `ImageCapture` use case combined with `ImageCapture.OnImageCapturedCallback` (`[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:89-94]`) |

Sources:
- `[samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:60-172]()`
- `[samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt:70-179]()`

---

# Page: Catalog Application Shell

# Catalog Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/build.gradle.kts](app/build.gradle.kts)
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt](app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt)

</details>



The `:app` module acts as the single entry point and application shell for the Android Camera Samples Catalog [app/build.gradle.kts:16-126](). It aggregates roughly 30 individual Camera2 and CameraX sample modules, providing a unified Compose-first navigation container, a dynamic sample registry, the catalog home screen UI, and global permission handling. 

This parent page provides a high-level overview of the application shell architecture. For detailed breakdowns of specific sub-systems, refer to the child pages:
- [Sample Catalog Registry and Navigation](#3.1)
- [Home Screen UI and Cards](#3.2)
- [Permissions Handling](#3.3)

---

## 1. Module Overview and Entry Point

The `:app` module depends on `:core-theme` and every individual sample module in the workspace, wiring them into a single installable APK [app/build.gradle.kts:82-118](). The primary user interface entry point is `CatalogApp`, a root composable that manages the application's top-level lifecycle events, permission state, and navigation graph [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-160]().

```mermaid
graph TD
    sub:app[":app module"]
    MainActivity["MainActivity.kt"] --> CatalogApp["CatalogApp()"]
    CatalogApp --> NavHost["NavHost"]
    CatalogApp --> PermState["Camera Permission State"]
    NavHost --> HomeScreen["HomeScreen"]
    NavHost --> SampleRoutes["Sample Destinations"]
    
    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-160()", "app/build.gradle.kts:82-118()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-160()`, `app/build.gradle.kts:82-118()`

---

## 2. Sample Registry and Navigation Host

The catalog dynamically builds its navigation routes from a centralized registry of sample metadata. Using Jetpack Navigation Compose with Kotlin serialization, `CatalogApp` hosts both the home screen grid and the individual camera sample screens, routing user taps directly to the appropriate sample composable destination.

For details on how routes, categories, and tags are defined and dynamically loaded, see [Sample Catalog Registry and Navigation](#3.1).

```mermaid
graph LR
    Registry["sampleCatalog"] --> Items["SampleCatalogItem List"]
    Items --> NavBuilder["Navigation NavHost"]
    NavBuilder --> HomeRoute["HomeScreen"]
    NavBuilder --> SampleRoutes["Dynamic Sample Routes"]

    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:157-160()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:157-160()`

---

## 3. Home Screen UI and Cards

The catalog home screen presents the collection of samples using a responsive vertical grid layout. It features header metadata, interactive filter pills for sorting by category or API type (`CameraX` vs `Camera2`), and customized card components (`CatalogWideCard` and `CatalogRowCard`) driven by localized string resources.

For details on the UI layout, filter logic, and card designs, see [Home Screen UI and Cards](#3.2).

```mermaid
graph TD
    Grid["LazyVerticalGrid"] --> Header["Catalog Header & Filters"]
    Grid --> WideCard["CatalogWideCard"]
    Grid --> RowCard["CatalogRowCard"]
    
    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:49-52()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:49-52()`

---

## 4. Permissions Handling

Because camera samples require hardware access, the application shell implements a robust runtime permissions workflow. It checks for `Manifest.permission.CAMERA` upon launch [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-108](), launches system permission requests via `rememberLauncherForActivityResult` [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:112-122](), and monitors lifecycle resume events to handle changes made via system settings [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:125-149]().

For details on manifest declarations, rationale flows, and permanently denied states, see [Permissions Handling](#3.3).

```mermaid
graph TD
    AppLaunch["CatalogApp Launch"] --> CheckPerm["Check CAMERA Permission"]
    CheckPerm -- Granted --> ShowHome["Display Home Grid"]
    CheckPerm -- Denied --> RequestPerm["Launch Permission Request"]
    RequestPerm --> ResultHandler["Handle Result / Permanent Denial"]

    Sources: ["app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-155()"]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-155()`

---

# Page: Sample Catalog Registry and Navigation

# Sample Catalog Registry and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt](app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt)

</details>



The sample catalog registry and navigation system forms the backbone of the `:app` module. It bridges metadata definitions (titles, descriptions, categories, tags, and route strings) with Jetpack Navigation-Compose to dynamically build the app's navigation graph. This allows the catalog to host approximately thirty Camera2 and CameraX samples without hardcoding navigation destination blocks for each one.

---

## 1. Domain Data Structures: `SampleCatalogItem` and Enums

The catalog domain model is defined using Kotlin data classes and enums. Each sample in the repository is represented by a `SampleCatalogItem` instance that encapsulates metadata and a composable entry point lambda.

The core data structures include:
- `SampleCatalogItem`: Holds string resource pointers for titles and descriptions, a string `route`, a composable lambda `sampleEntryScreen`, a `SampleType` (`CAMERAX` or `CAMERA2`), a `SampleCategory` (e.g., `IMAGES`, `VIDEO`, `ML`, `GRAPHICS`, `EXTENSIONS`), and a list of `SampleTags`.
- `SampleCategory`: Classifies samples into functional domains to power the home screen filter pills and grid headers.
- `SampleType`: Distinguishes whether a sample uses the `CAMERAX` or `CAMERA2` API tier.

Sources: `app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt` [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:1-56]()

---

## 2. The Global Registry (`sampleCatalog`)

The global registry is a single immutable list named `sampleCatalog`, instantiated in the domain layer. It registers every sample module by mapping string resources, unique route identifiers, and sample entry composables.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["Home Grid Card"]
        CatTitle["String Resource (Title)"]
        CatDesc["String Resource (Description)"]
    end

    subgraph "CodeEntitySpace"
        Item["SampleCatalogItem"]
        Registry["sampleCatalog (SampleCatalog.kt)"]
        Lambda["sampleEntryScreen lambda"]
        Screen["CameraXTakeAPhotoScreen()"]
    end

    CatTitle --> Item
    CatDesc --> Item
    UI -->|Click| Item
    Item --> Registry
    Item --> Lambda
    Lambda --> Screen

    style UI fill:none,stroke:#000,stroke-width:1px
    style Item fill:none,stroke:#000,stroke-width:1px
    style Registry fill:none,stroke:#000,stroke-width:1px
    style Lambda fill:none,stroke:#000,stroke-width:1px
    style Screen fill:none,stroke:#000,stroke-width:1px
```

For example, the CameraX and Camera2 photo capture and video samples are registered with specific routes and categories:

```kotlin
SampleCatalogItem(
    title = R.string.camerax_takeaphoto_list_title,
    description = R.string.camerax_takeaphoto_list_description,
    route = "CameraXTakeAPhotoScreen",
    sampleEntryScreen = { CameraXTakeAPhotoScreen() },
    type = SampleType.CAMERAX,
    category = SampleCategory.IMAGES,
)
```

Sources: `app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt` [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145]()

---

## 3. Dynamic Navigation-Compose Host (`CatalogApp`)

The `CatalogApp` composable initializes the navigation controller via `rememberNavController()` and configures the top-level `NavHost`. Rather than declaring individual `composable` builder blocks manually for every sample, `CatalogApp` sets up the primary routes (such as `HomeScreen`) and dynamically registers sample destinations by iterating over `sampleCatalog`.

```mermaid
sequenceDiagram
    participant CatalogApp as "CatalogApp.kt"
    participant NavHost as "NavHost"
    participant Registry as "sampleCatalog (SampleCatalog.kt)"
    participant TargetScreen as "Sample Entry Screen"

    CatalogApp->>NavHost: "startDestination = HomeScreen"
    loop For each SampleCatalogItem
        Registry->>CatalogApp: "Provide route & sampleEntryScreen"
        CatalogApp->>NavHost: "composable(item.route) { item.sampleEntryScreen() }"
    end
    User->>NavHost: "Navigate to route"
    NavHost->>TargetScreen: "Invoke sampleEntryScreen lambda"
```

When a user selects a card on the home screen, the UI invokes `navController.navigate(item.route)`, transitioning smoothly to the target sample screen rendered by its encapsulated lambda.

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt` [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:94-165]()

---

# Page: Home Screen UI and Cards

# Home Screen UI and Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt](app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt)
- [app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt](app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt)
- [app/src/main/res/values/strings.xml](app/src/main/res/values/strings.xml)
- [samples/camera2-takeaphoto/README.md](samples/camera2-takeaphoto/README.md)
- [samples/camera2-takeaphoto/gemini_multimodal.png](samples/camera2-takeaphoto/gemini_multimodal.png)
- [samples/camera2-takeaphoto/proguard-rules.pro](samples/camera2-takeaphoto/proguard-rules.pro)

</details>



The catalog home screen interface provides the primary visual navigation layer for the Android Camera Samples Catalog application. It aggregates approximately thirty distinct Camera2 and CameraX samples into a responsive Jetpack Compose grid layout comprising application headers, category filter pills, section headings, a highlighted featured hero card (`CatalogWideCard`), and a multi-column grid of standard catalog tiles (`CatalogRowCard`).

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:53-62`(), `app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:56-65`().

---

## String Resources and Metadata Architecture

All catalog item titles, descriptions, section headers, and filter pill labels are fully externalized within `app/src/main/res/values/strings.xml`. Each sample entry registers a localized title (`_list_title`) and description (`_list_description`) string resource that is dynamically resolved at runtime via `stringResource()`.

```mermaid
graph TD
    StringRes[""app/src/main/res/values/strings.xml""] --> TitleRef[""catalogItem.title""]
    StringRes --> DescRef[""catalogItem.description""]
    StringRes --> SectionRef[""section_camerax / section_camera2""]
    TitleRef --> CardTitleRenderer[""CatalogRowCard / CatalogWideCard""]
    DescRef --> CardDescRenderer[""CatalogRowCard / CatalogWideCard""]
```

Sources: `app/src/main/res/values/strings.xml:1-89`(), `app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:70-114`(), `app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:64-127`().

---

## Featured Hero Card (`CatalogWideCard`)

The `CatalogWideCard` function renders a prominent, full-width Material 3 stage designed to showcase featured samples at the top of the catalog view. 

### Implementation Details
* **Container**: Uses a Material 3 `Surface` with a `RoundedCornerShape(28.dp)` and a `surfaceContainerLow` background color [app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:67-73]().
* **Key-Art Stage**: Embeds an image preview loaded from `catalogItem.keyArt` scaled with `ContentScale.Crop` inside an 152dp-height rounded `Box` [app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:75-87]().
* **Status Badge**: Overlays a translucent pill badge containing a `ReadyGreen` (`0xFF6DD58C`) indicator dot and an API type label formatted via `SampleType.apiLabel()` [app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:51-109](), [app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:150-156]().
* **Action CTA**: Includes a circular primary-colored action pill labeled with `open_sample_button` [app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:133-145]().

```mermaid
graph TD
    HeroCard[""com.android.camera.catalog.ui.CatalogWideCard""] --> SurfaceStage[""Surface(shape = RoundedCornerShape(28.dp))""]
    SurfaceStage --> ArtBox[""Box (height = 152.dp)""]
    ArtBox --> KeyArtImg[""Image(painterResource(catalogItem.keyArt))""]
    ArtBox --> StatusOverlay[""ReadyGreen indicator & apiLabel()""]
    SurfaceStage --> MetaCol[""Column(Title & Description)""]
    SurfaceStage --> ActionCta[""Surface(Open Button)""]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:51-156`().

---

## Grid Tile Card (`CatalogRowCard`)

Standard catalog samples are presented in a two-column grid using the `CatalogRowCard` composable tile.

### Implementation Details
* **Container**: Implemented as a `Surface` with `RoundedCornerShape(20.dp)` and `surfaceContainerHigh` styling [app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:74-80]().
* **Category Icon**: Features a 36dp circular background container (`CircleShape`) tinted dynamically based on whether the sample targets CameraX (`primaryContainer`) or Camera2 (`secondaryContainer`) [app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:67-96](). The vector icon is mapped from `SampleCategory` via `.icon()` [app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:125-133]().
* **Title Parsing**: Strips prefix bullet indicators from raw string resources using `rawTitle.substringAfter("•", rawTitle).trim()` to maintain clean card typography [app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:70-71]().
* **Description Clamping**: Enforces a strict two-line layout constraint (`minLines = 2`, `maxLines = 2`, `overflow = TextOverflow.Ellipsis`) for uniform card heights across the grid [app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:113-120]().

```mermaid
graph TD
    RowCard[""com.android.camera.catalog.ui.CatalogRowCard""] --> TileSurface[""Surface(surfaceContainerHigh)""]
    TileSurface --> TopRow[""Row(Category Icon & Badge)""]
    TopRow --> IconBox[""Box(CircleShape, iconContainerColor)""]
    IconBox --> CategoryIcon[""SampleCategory.icon()""]
    TopRow --> BadgeText[""catalogItem.tags or category.label""]
    TileSurface --> TitleText[""displayTitle (parsed via substringAfter)""]
    TileSurface --> DescText[""Text(description, maxLines = 2)""]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:62-133`().

---

## Natural Language Space to Code Entity Mapping

The following mapping tables and diagrams bridge conceptual home screen UI elements to their concrete codebase definitions.

| UI Concept / Natural Language | Code Entity / Symbol | File Location |
| :--- | :--- | :--- |
| Featured Hero Stage | `CatalogWideCard` | `app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt` |
| Standard Grid Tile | `CatalogRowCard` | `app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt` |
| Category Vector Icons | `SampleCategory.icon()` | `app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt` |
| API Badge Label | `SampleType.apiLabel()` | `app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt` |
| Catalog String Resources | `R.string.camerax_*` / `R.string.camera2_*` | `app/src/main/res/values/strings.xml` |

```mermaid
graph TD
    ConceptHero[""Featured Hero UI Element""] --> CodeHero[""com.android.camera.catalog.ui.CatalogWideCard""]
    ConceptGrid[""Grid Tile UI Element""] --> CodeGrid[""com.android.camera.catalog.ui.CatalogRowCard""]
    ConceptCategory[""Category Mapping""] --> CodeCategory[""com.android.camera.catalog.ui.SampleCategory.icon()""]
    ConceptApi[""API Badge Formatting""] --> CodeApi[""com.android.camera.catalog.ui.SampleType.apiLabel()""]
```

Sources: `app/src/main/java/com/android/camera/catalog/ui/CatalogWideCard.kt:59-156`(), `app/src/main/java/com/android/camera/catalog/ui/CatalogRowCard.kt:62-133`().

---

# Page: Permissions Handling

# Permissions Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/AndroidManifest.xml](app/src/main/AndroidManifest.xml)
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt](app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt)
- [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt](core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt)
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt](samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt)

</details>



This section details how camera, audio, and storage permissions are declared and managed across the `:app` catalog shell and individual sample modules using `:core-ui` (`CameraSampleScaffold`).

## 1. Manifest Declarations

The application declares its required hardware features and runtime permissions in `app/src/main/AndroidManifest.xml`. Because the catalog hosts both photo and video samples, it requests both `CAMERA` and `RECORD_AUDIO` permissions, along with legacy storage support for older API levels.

```xml
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="28" />
<uses-feature android:name="android.hardware.camera" android:required="false" />
```

Sources:
- [app/src/main/AndroidManifest.xml:5-9]()

---

## 2. Catalog Shell Permission Flow (`CatalogApp`)

At the root level of the `:app` module, `CatalogApp` manages the top-level camera permission check required to view the catalog and navigate to samples [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-155]().

### State Management and Launchers

`CatalogApp` maintains two primary states using Jetpack Compose `mutableStateOf`:
1. `hasCameraPermission`: Checked via `ContextCompat.checkSelfPermission` [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-108]().
2. `isPermanentlyDenied`: Determined when a request is denied and `ActivityCompat.shouldShowRequestPermissionRationale` evaluates to `false` [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:110-121]().

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]

    sub5 -->|"App Launch"| sub6
    sub6 --> A["CatalogApp.kt"]
    A --> B["ContextCompat.checkSelfPermission"]
    B --> C{"Granted?"}
    C -->|"Yes"| D["hasCameraPermission = true"]
    C -->|"No"| E["ActivityResultContracts.RequestPermission()"]
    E --> F{"User Action"}
    F -->|"Grants"| D
    F -->|"Denies with Rationale"| G["hasCameraPermission = false\nisPermanentlyDenied = false"]
    F -->|"Permanent Denial"| H["isPermanentlyDenied = true"]
```
Sources:
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:101-122]()

### Lifecycle and Settings Return Handling

`CatalogApp` uses a `DisposableEffect` with a `LifecycleEventObserver` to handle app transitions:
- **`ON_RESUME`**: Re-checks `ContextCompat.checkSelfPermission` to automatically clear denied flags if the user granted permissions externally via system settings [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:125-138]().
- **`ON_PAUSE`**: Pops the navigation stack back to `HomeScreen` if the user navigates away from the root [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:139-143]().

Sources:
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:125-149]()

---

## 3. Sample Scaffold Permission Flow (`CameraSampleScaffold`)

Individual sample screens do not manage raw permission launchers directly. Instead, they wrap their content in `CameraSampleScaffold` defined in `core-ui` [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:83-90]().

### Scaffold Permission Architecture

```mermaid
graph TD
    sub1["Natural Language Space"]
    sub2["Code Entity Space"]

    sub1 -->|"Sample Container"| sub2
    sub2 --> A["CameraSampleScaffold.kt"]
    A --> B["allGranted() check"]
    B --> C{"Permissions Granted?"}
    C -->|"Yes"| D["Render sample content()"]
    C -->|"No"| E["Display PermissionCard"]
    E --> F["Request via ActivityResultContracts.RequestMultiplePermissions"]
    F --> G["Evaluate shouldShowRequestPermissionRationale"]
    G -->|"Permanently Denied"| H["Show Settings Intent Action"]
```
Sources:
- [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:96-163]()

### Rationale and Permanently Denied UI

When permissions are missing, `CameraSampleScaffold` renders a top close button and a `PermissionCard` overlay [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:144-162]().
- If `permanentlyDenied` is `false`, it displays the rationale message and a **Grant** button [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:155-161]().
- If `permanentlyDenied` is `true`, it displays the denied message and an **Open Settings** button that launches `Settings.ACTION_APPLICATION_DETAILS_SETTINGS` [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:155-165]().

Sources:
- [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:144-168]()

---

## Summary Table of Permission Layers

| Layer | Component | Target Files | Mechanism |
|---|---|---|---|
| Manifest | Global Declarations | `app/src/main/AndroidManifest.xml` | `<uses-permission>` tags |
| Catalog Shell | Root Navigation & App Startup | `app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt` | `RequestPermission` launcher & `LifecycleEventObserver` |
| Sample Scaffold | Feature Modules | `core-ui/.../CameraSampleScaffold.kt` | `RequestMultiplePermissions` & `PermissionCard` UI |

Sources:
- [app/src/main/AndroidManifest.xml:5-9]()
- [app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt:95-155]()
- [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt:83-168]()

---

# Page: Shared Core Modules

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

# Page: core-camera: Camera Plumbing

# core-camera: Camera Plumbing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core-camera/build.gradle.kts](core-camera/build.gradle.kts)
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt](core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt)
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt](core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt)
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt](samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt)

</details>



## Purpose and Scope

This document details the architecture and implementation of `:core-camera`, the foundational shared module in the Android Camera Samples catalog. The `:core-camera` module abstracts away repetitive boilerplate across approximately 30 Camera2 and CameraX sample implementations. 

The scope of this module includes:
- **`BaseCamera2Controller`**: A stable abstract controller managing background threads, device discovery, lifecycle open/close sequences, coordinate transforms, and tap-to-focus for Camera2 samples.
- **`Camera2Preview`**: A Compose-first viewfinder wrapper integrating `androidx.camera.viewfinder.compose.Viewfinder` with lifecycle observers and gesture detectors.
- **`CameraXPreview`**: A standardized wrapper for CameraX preview use cases.
- **`DisplayRotation`**: A utility (`rememberDisplayRotation`) tracking runtime display orientation changes.
- **`MediaStoreSaver`**: Handles saving captured images and videos into MediaStore collections.
- **`ImageUtils`**: Format conversion and bitmap manipulation helpers.
- **`CameraPermissions`**: Runtime permission helper routines.

Sources: [core-camera/build.gradle.kts:59-79]()

---

## Module Architecture & Dependencies

The `:core-camera` module acts as a bridge between low-level camera APIs and modern Jetpack Compose UIs. Crucially, it re-exports (`api`) necessary CameraX, Camera2, lifecycle, and viewfinder libraries so that individual sample modules inherit them cleanly with a single dependency declaration.

```mermaid
classDiagram
    class CoreCameraModule {
        +BaseCamera2Controller
        +Camera2Preview
        +CameraXPreview
        +DisplayRotation
        +MediaStoreSaver
        +ImageUtils
        +CameraPermissions
    }

    class CameraXLibs {
        +androidx.camera.core
        +androidx.camera.camera2
        +androidx.camera.lifecycle
        +androidx.camera.compose
        +androidx.camera.viewfinder.core
        +androidx.camera.viewfinder.compose
    }

    class KotlinCoroutines {
        +kotlinx-coroutines-guava
    }

    CoreCameraModule --> CameraXLibs: "re-exports (api)"
    CoreCameraModule --> KotlinCoroutines: "implementation & integration"
```

Sources: [core-camera/build.gradle.kts:59-79]()

---

## Camera2 Plumbing: `BaseCamera2Controller` & `Camera2Preview`

Camera2 API usage involves complex state machines, background handlers, surface configuration, and capture session callbacks. `BaseCamera2Controller` encapsulates these mechanics so that subclasses (such as `Camera2SlowMotionController`, `Camera2ManualControlsController`, and `Camera2ExtensionsController`) only need to implement domain-specific capture logic.

```mermaid
classDiagram
    class BaseCamera2Controller {
        #Context context
        +Boolean isFrontCamera
        +ViewfinderSurfaceRequest surfaceRequest
        +TransformationInfo transformationInfo
        #CameraManager cameraManager
        #Handler backgroundHandler
        #CameraDevice cameraDevice
        #CameraCaptureSession captureSession
        +openCamera()
        +closeCamera()
        +updateDisplayRotation(displayRotation: Int)
        +focus(offset: Offset, width: Float, height: Float)
        +runViewfinderSession(surface: Surface)
    }

    class Camera2Preview {
        +Composable Camera2Preview(controller, modifier, onFocusTap)
    }

    class Camera2SlowMotionController {
        +onCameraPrepared()
        +onCameraOpened()
    }

    class Camera2ManualControlsController {
        +onCameraPrepared()
        +onCameraOpened()
    }

    class Camera2ExtensionsController {
        +onCameraPrepared()
        +onCameraOpened()
    }

    BaseCamera2Controller <|-- Camera2SlowMotionController
    BaseCamera2Controller <|-- Camera2ManualControlsController
    BaseCamera2Controller <|-- Camera2ExtensionsController
    Camera2Preview --> BaseCamera2Controller: "observes state & surfaces"
```

Sources: 
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:55-144]()
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:32-99]()
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:90-111]()
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt:71-82]()
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt:74-79]()

### Key Responsibilities of `BaseCamera2Controller`

1. **Background Thread Management**: Initializes a dedicated `HandlerThread` named `"CameraBackground"` and a corresponding `Handler` to ensure camera open, close, and session operations never block the main UI thread [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:83-84]().
2. **Lens Facing Resolution**: Inspects `CameraCharacteristics.LENS_FACING` to locate the appropriate camera identifier (`LENS_FACING_FRONT` vs `LENS_FACING_BACK`) [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:101-113]().
3. **Display Rotation & Transformation Math**: Recomputes `TransformationInfo` dynamically whenever device display rotation changes (`Surface.ROTATION_*`), ensuring the Compose `Viewfinder` correctly crops, rotates, and mirrors the preview stream [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:115-143]().
4. **Lifecycle & Session Serialization**: Serializes open and close requests on the background handler [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:145-149]().

### Lifecycle Integration via `Camera2Preview`

The `Camera2Preview` composable connects the controller's state to Jetpack Compose and the lifecycle owner:
- **Lifecycle Observation**: Automatically registers a `LifecycleEventObserver` to invoke `controller.openCamera()` on `ON_CREATE`/`ON_RESUME` and `controller.closeCamera()` on `ON_PAUSE` [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:55-75]().
- **Display Rotation Tracking**: Observes `rememberDisplayRotation()` and pushes updates to the controller [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:48-53]().
- **Tap-to-Focus Gesture Detection**: Detects tap gestures on the viewfinder surface, translating screen coordinates into normalized sensor regions and triggering `controller.focus(...)` [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:83-92]().
- **Viewfinder Binding**: Renders the preview using `androidx.camera.viewfinder.compose.Viewfinder` and forwards the underlying `Surface` to `controller.runViewfinderSession(surface)` [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:79-97]().

Sources: [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:32-99]()

---

## Data Flow & Preview Initialization Sequence

The sequence diagram below illustrates how `Camera2Preview`, `BaseCamera2Controller`, and the system Camera service interact during startup and session setup.

```mermaid
sequenceDiagram
    participant UI as "Camera2Preview.kt"
    participant Ctrl as "BaseCamera2Controller.kt"
    participant Thread as "HandlerThread"
    participant CamMgr as "CameraManager"
    participant VF as "Viewfinder (Compose)"

    UI->>Ctrl: openCamera()
    Ctrl->>Thread: backgroundHandler.post(openCameraLocked)
    Thread->>CamMgr: openCamera(cameraId, StateCallback, handler)
    CamMgr-->>Ctrl: onOpened(cameraDevice)
    Ctrl->>Ctrl: Create SurfaceRequest
    Ctrl-->>UI: surfaceRequest updated (State)
    UI->>VF: Render Viewfinder(surfaceRequest)
    VF-->>Ctrl: onSurfaceSession(surface)
    Ctrl->>Ctrl: onCameraOpened(camera, surface)
    Note over Ctrl: Subclass builds capture session & repeating request
```

Sources: 
- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:145-160]()
- [core-camera/src/main/java/com/android/camera/core/camera2/Camera2Preview.kt:43-99]()

---

## Additional Shared Core Plumbing Components

Beyond `BaseCamera2Controller` and `Camera2Preview`, the `:core-camera` module provides several utility layers used across the application:

| Component | Responsibility / Role |
| :--- | :--- |
| **`CameraXPreview`** | Provides standard CameraX preview bindings for samples built on CameraX use cases rather than Camera2 low-level APIs. |
| **`DisplayRotation`** | Exposes `rememberDisplayRotation()` to track window/display rotation changes efficiently within Compose compositions. |
| **`MediaStoreSaver`** | Manages writing captured JPEGs, RAW/DNG files, and recorded MP4 videos into Android's MediaStore with proper relative paths and content values. |
| **`ImageUtils`** | Provides YUV-to-RGB conversion routines and buffer handling utilities. |
| **`CameraPermissions`** | Simplifies runtime checks and request flows for camera and audio recording permissions. |

Sources: [core-camera/build.gradle.kts:59-79]()

---

# Page: core-ui: Scaffold, Overlays and Controls

# core-ui: Scaffold, Overlays and Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/MainActivity.kt](app/src/main/java/com/android/camera/catalog/MainActivity.kt)
- [core-theme/src/main/java/com/android/camera/coretheme/Color.kt](core-theme/src/main/java/com/android/camera/coretheme/Color.kt)
- [core-theme/src/main/java/com/android/camera/coretheme/Theme.kt](core-theme/src/main/java/com/android/camera/coretheme/Theme.kt)
- [core-theme/src/main/java/com/android/camera/coretheme/Type.kt](core-theme/src/main/java/com/android/camera/coretheme/Type.kt)
- [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt](core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt)
- [core-ui/src/main/java/com/android/camera/coreui/controls/ValueSlider.kt](core-ui/src/main/java/com/android/camera/coreui/controls/ValueSlider.kt)
- [core-ui/src/main/java/com/android/camera/coreui/controls/ZoomControls.kt](core-ui/src/main/java/com/android/camera/coreui/controls/ZoomControls.kt)
- [core-ui/src/main/java/com/android/camera/coreui/overlay/FocusIndicator.kt](core-ui/src/main/java/com/android/camera/coreui/overlay/FocusIndicator.kt)
- [core-ui/src/main/java/com/android/camera/coreui/overlay/SettingsOverlay.kt](core-ui/src/main/java/com/android/camera/coreui/overlay/SettingsOverlay.kt)
- [core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderChrome.kt](core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderChrome.kt)
- [core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderTopBar.kt](core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderTopBar.kt)
- [core-ui/src/main/java/com/android/camera/coreui/preview/CapturedMedia.kt](core-ui/src/main/java/com/android/camera/coreui/preview/CapturedMedia.kt)
- [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt](core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt)
- [core-ui/src/main/java/com/android/camera/coreui/state/StateViews.kt](core-ui/src/main/java/com/android/camera/coreui/state/StateViews.kt)
- [core-ui/src/main/java/com/android/camera/coreui/widget/HdrWindowColorMode.kt](core-ui/src/main/java/com/android/camera/coreui/widget/HdrWindowColorMode.kt)
- [core-ui/src/main/java/com/android/camera/coreui/widget/VideoPlayer.kt](core-ui/src/main/java/com/android/camera/coreui/widget/VideoPlayer.kt)
- [core-ui/src/main/res/values/strings.xml](core-ui/src/main/res/values/strings.xml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



## Purpose and Scope

The `:core-ui` module provides a Compose-first design system and reusable UI component library utilized across all Camera2 and CameraX samples in the catalog. Abandoning legacy Android `SurfaceView` and XML layouts in favor of modern Jetpack Compose, `:core-ui` encapsulates screen scaffolding, viewfinder chrome, interactive camera controls, sliders, overlays, media review surfaces, and state management widgets. 

This page details the architectural design, implementation, and data flow of every component inside `:core-ui`.

---

## 1. CameraSampleScaffold and Top Bar Chrome

Every camera sample wraps its UI inside `CameraSampleScaffold`, establishing a standardized edge-to-edge layout with a consistent top bar, API badge (`CameraX` vs `Camera2`), sample title, back navigation, and customizable bottom/overlay slots.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ScaffoldUser["Sample Screen Composable"] -->|wraps inside| CSS["CameraSampleScaffold"]
        CSS --> VTB["ViewfinderTopBar"]
        VTB --> CAB["CameraApi Badge"]
    end
    subgraph "CodeEntitySpace"
        CSS_Code["CameraSampleScaffold.kt"] -->|invokes| VTB_Code["ViewfinderTopBar.kt"]
        VTB_Code --> Badge_Code["CameraApi enum / Text"]
    end
```
Sources: [core-ui/src/main/java/com/android/camera/coreui/scaffold/CameraSampleScaffold.kt]()

### ViewfinderTopBar and API Badging

The top bar displays the active API framework (`CameraX` or `Camera2`) alongside the sample title, styled via string resources [core-ui/src/main/res/values/strings.xml:24-24](). It uses translucent dark scrims (`Color.Black.copy(alpha = 0.55f)`) and hairline borders (`Color.White.copy(alpha = 0.14f)`) to maintain legibility over any live camera preview.

Sources: [core-ui/src/main/res/values/strings.xml:24-24]()

---

## 2. Viewfinder Overlays and Visual Guides

Viewfinder overlays provide live feedback regarding camera focus, composition grids, and torch states directly over the preview surface.

### FocusIndicator

The `FocusIndicator` composable renders an accent square reticle at the user's tap coordinates (`tapOffset`), gliding smoothly between consecutive touch targets and dimming over time rather than abruptly disappearing [core-ui/src/main/java/com/android/camera/coreui/overlay/FocusIndicator.kt:53-104]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserTap["User Taps Viewfinder"] -->|reports Offset| FI["FocusIndicator"]
        FI -->|animates position & opacity| Reticle["Reticle Display"]
    end
    subgraph "CodeEntitySpace"
        Tap_Code["onFocusTap"] -->|passes Offset| FI_Code["FocusIndicator(tapOffset)"]
        FI_Code --> Anim_Code["Animatable x/y & opacity"]
    end
```
Sources: [core-ui/src/main/java/com/android/camera/coreui/overlay/FocusIndicator.kt:53-104]()

### ViewfinderChrome Elements

- **`RuleOfThirdsGrid`**: Draws subtle hairline grid lines (`Color.White.copy(alpha = 0.08f)`) dividing the preview into a 3×3 composition matrix [core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderChrome.kt:57-69]().
- **`ViewfinderTitleChip`**: A translucent pill displaying dynamic readouts or sample status [core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderChrome.kt:73-88]().
- **`TorchChip` & `TorchGlow`**: Toggles the device torch and renders a warm radial gradient glow (`WarmGlow`) across the preview when active [core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderChrome.kt:92-163]().

Sources: [core-ui/src/main/java/com/android/camera/coreui/overlay/ViewfinderChrome.kt:57-163]()

---

## 3. Camera Controls and Sliders

Interactive controls provide shutter triggers, video recording toggles, camera switching, and precision adjustments.

### ShutterButton and RecordButton

- **`ShutterButton`**: An 80dp outer ring surrounding a 64dp white core that scales down to `0.84f` when pressed, providing tactile feedback before firing `onClick` [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt:65-102]().
- **`RecordButton`**: A video recording toggle whose red core morphs between a full circle (`32.dp` radius) when idle and a rounded square (`8.dp` corner radius) when recording [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt:109-145]().
- **`CameraSwitchButton` & `ScrimIconButton`**: Circular scrim-backed icon buttons for swapping cameras or triggering secondary actions [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt:148-193]().

Sources: [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt:65-193]()

### ZoomControls and ValueSlider

- **`ZoomControls`**: Combines circular zoom stop chips (`0.5×`, `1×`, `2×`, `5×`), a live tabular zoom readout badge, and a synchronized Material 3 slider [core-ui/src/main/java/com/android/camera/coreui/controls/ZoomControls.kt:53-140]().
- **`ValueSlider`**: A generic labeled slider styled for dark camera overlays, used for exposure compensation, ISO, or manual focus adjustments with tabular font settings (`tnum`) [core-ui/src/main/java/com/android/camera/coreui/controls/ValueSlider.kt:45-100]().

Sources: [core-ui/src/main/java/com/android/camera/coreui/controls/ZoomControls.kt:53-140](), [core-ui/src/main/java/com/android/camera/coreui/controls/ValueSlider.kt:45-100]()

---

## 4. Settings and State Management

### SettingsOverlay

`SettingsOverlay` provides a dismissible Material 3 bottom sheet panel with entry/exit slide animations, drag handles, and layout configuration for sample-specific parameters (resolution, frame rate, extension modes) [core-ui/src/main/java/com/android/camera/coreui/overlay/SettingsOverlay.kt:59-117](). Sub-components include `SettingsHeader`, `SettingsRow`, and `SettingsDropdown` [core-ui/src/main/java/com/android/camera/coreui/overlay/SettingsOverlay.kt:121-186]().

Sources: [core-ui/src/main/java/com/android/camera/coreui/overlay/SettingsOverlay.kt:59-186]()

### StateViews and SaveFeedback

- **`StateViews`**: Renders loading spinners, error states, and unsupported device alerts with retry handlers using strings from [core-ui/src/main/res/values/strings.xml:21-23]().
- **`SaveFeedback`**: Displays transient confirmation chips ("Saved to Photos" / "Couldn't save") after capturing media [core-ui/src/main/res/values/strings.xml:3-4]().

Sources: [core-ui/src/main/res/values/strings.xml:3-4](), [core-ui/src/main/res/values/strings.xml:21-23]()

---

## 5. CapturedMedia, VideoPlayer and HdrWindowColorMode

### CapturedMedia and VideoPlayer

- **`VideoPlayer`**: A Compose-first ExoPlayer review surface utilizing Media3's `Player` and `PlayerSurface` with `SURFACE_TYPE_TEXTURE_VIEW` and `ContentScale.Fit` [core-ui/src/main/java/com/android/camera/coreui/widget/VideoPlayer.kt:43-67](). Tapping toggles play/pause state.
- **`HdrWindowColorMode`**: Manages window color mode settings for viewing Ultra HDR and 10-bit HDR content correctly.

Sources: [core-ui/src/main/java/com/android/camera/coreui/widget/VideoPlayer.kt:43-67]()

---

# Page: core-theme: The "Console" Design System

# core-theme: The "Console" Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/MainActivity.kt](app/src/main/java/com/android/camera/catalog/MainActivity.kt)
- [core-theme/src/main/java/com/android/camera/coretheme/Color.kt](core-theme/src/main/java/com/android/camera/coretheme/Color.kt)
- [core-theme/src/main/java/com/android/camera/coretheme/Theme.kt](core-theme/src/main/java/com/android/camera/coretheme/Theme.kt)
- [core-theme/src/main/java/com/android/camera/coretheme/Type.kt](core-theme/src/main/java/com/android/camera/coretheme/Type.kt)
- [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt](core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt)

</details>



The `:core-theme` module establishes the "Console" Design System, providing a unified Material 3 visual identity across the Android Camera Samples Catalog and all individual sample modules. It defines bespoke violet accent palettes, customized typography definitions (`AppTypography`), and high-contrast dark-first color schemes via the `AISampleCatalogTheme` composable wrapper.

---

## Theme Architecture and Color Schemes

The theme foundation centers around `AISampleCatalogTheme`, which wraps Google's Material 3 `MaterialTheme` and supplies custom light, dark, and contrast-specific color schemes [core-theme/src/main/java/com/android/camera/coretheme/Theme.kt:31-107](). 

The color tokens are anchored by a violet accent palette (`primaryLight` = `0xFF6650A4`, `primaryDark` = `0xFFD0BCFF`) [core-theme/src/main/java/com/android/camera/coretheme/Color.kt:20-128] designed to give the catalog a professional, developer-centric studio aesthetic. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CatalogAppEntryPoint"]
        B["SampleScreenScaffold"]
        C["ConsoleDesignSystem"]
    end

    subgraph "CodeEntitySpace"
        D["AISampleCatalogTheme" / "core-theme/src/main/java/com/android/camera/coretheme/Theme.kt"]
        E["darkScheme / lightScheme" / "core-theme/src/main/java/com/android/camera/coretheme/Theme.kt"]
        F["AppTypography" / "core-theme/src/main/java/com/android/camera/coretheme/Type.kt"]
    end

    A -->|"wraps content"| D
    B -->|"applies styling"| D
    D -->|"selects palette"| E
    D -->|"applies text hierarchy"| F

    classDef default stroke:#333,fill:#fff;
```
*Sources: [core-theme/src/main/java/com/android/camera/coretheme/Theme.kt:31-107](), [core-theme/src/main/java/com/android/camera/coretheme/Color.kt:20-128](), [core-theme/src/main/java/com/android/camera/coretheme/Type.kt:32-56]()*

---

## Typography Configuration

Typography is configured via `AppTypography`, extending the M3 baseline typography configuration [core-theme/src/main/java/com/android/camera/coretheme/Type.kt:30-56](). It sets up clean font mappings across display, headline, title, body, and label text styles.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TypographyHierarchy"]
        B["BodyTextStyles"]
        C["DisplayHeadlines"]
    end

    subgraph "CodeEntitySpace"
        D["AppTypography" / "core-theme/src/main/java/com/android/camera/coretheme/Type.kt"]
        E["bodyFontFamily / displayFontFamily" / "core-theme/src/main/java/com/android/camera/coretheme/Type.kt"]
        F["baseline" / "core-theme/src/main/java/com/android/camera/coretheme/Type.kt"]
    end

    D -->|"initializes with"| F
    F -->|"overrides font family"| E
    A -->|"uses"| D
    B -->|"uses bodyLarge"| D
    C -->|"uses headlineLarge"| D

    classDef default stroke:#333,fill:#fff;
```
*Sources: [core-theme/src/main/java/com/android/camera/coretheme/Type.kt:18-56]()*

---

## Application and Sample Integration

The application shell (`MainActivity`) initializes edge-to-edge drawing and forces dark theme styling by default using `AISampleCatalogTheme(darkTheme = true)` [app/src/main/java/com/android/camera/catalog/MainActivity.kt:33-51](). Individual sample modules plug into this same theme hierarchy, guaranteeing that UI overlays, camera controls, and settings menus inherit the "Console" look and feel uniformly.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CatalogHostActivity"]
        B["CameraSampleScaffold"]
    end

    subgraph "CodeEntitySpace"
        C["MainActivity" / "app/src/main/java/com/android/camera/catalog/MainActivity.kt"]
        D["AISampleCatalogTheme" / "core-theme/src/main/java/com/android/camera/coretheme/Theme.kt"]
        E["CatalogApp" / "app/src/main/java/com/android/camera/catalog/ui/CatalogApp.kt"]
    end

    C -->|"calls enableEdgeToEdge"| C
    C -->|"sets content"| D
    D -->|"contains"| E
    B -->|"inherits theme from"| D

    classDef default stroke:#333,fill:#fff;
```
*Sources: [app/src/main/java/com/android/camera/catalog/MainActivity.kt:33-51](), [core-theme/src/main/java/com/android/camera/coretheme/Theme.kt:26-30]()*

---

## Visual Controls Integration

Components defined in `:core-ui` such as `ShutterButton`, `RecordButton`, and `ScrimIconButton` rely directly on theme-aware dimensions, scrim colors, and surface strokes to maintain visual consistency over active camera viewfinders [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt:60-193]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CameraControlsOverlay"]
        B["ShutterAction"]
        C["RecordToggle"]
    end

    subgraph "CodeEntitySpace"
        D["ShutterButton" / "core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt"]
        E["RecordButton" / "core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt"]
        F["AISampleCatalogTheme" / "core-theme/src/main/java/com/android/camera/coretheme/Theme.kt"]
    end

    A -->|"renders"| D
    A -->|"renders"| E
    D -->|"provides color context to"| F

    classDef default stroke:#333,fill:#fff;
```
*Sources: [core-ui/src/main/java/com/android/camera/coreui/controls/CameraControls.kt:60-145](), [core-theme/src/main/java/com/android/camera/coretheme/Theme.kt:26-30]()*

---

# Page: CameraX Samples

# CameraX Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [app/src/main/res/values/strings.xml](app/src/main/res/values/strings.xml)

</details>



This page provides a high-level overview of the CameraX sample modules included in the Android Camera Samples Catalog [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:56-145](). These samples demonstrate the practical application of the Jetpack CameraX library across various domains, including still image capture, video recording, machine learning integration, image effects, extensions, and hardware controls. 

As a parent overview, this page summarizes the categorization of CameraX modules. For in-depth technical walkthroughs, implementations, and code snippets, refer to the dedicated child pages linked below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CatImages["Image Capture & RAW/HDR"]
        CatVideo["Video Recording & High-Speed"]
        CatML["ML & Image Analysis"]
        CatEffects["Effects & Vendor Extensions"]
        CatControls["Controls & Concurrent Camera"]
    end

    subgraph "CodeEntitySpace"
        SC["SampleCatalog.kt"]
        TakeAPhoto["CameraXTakeAPhotoScreen"]
        RawCapture["CameraXRawCaptureScreen"]
        UltraHdr["CameraXUltraHdrScreen"]
        TakeAVideo["CameraXTakeAVideoScreen"]
        SlowMotion["CameraXSlowMotionScreen"]
        HdrVideo["CameraXHdrVideo"]
        QrScanner["CameraXQrScannerScreen"]
        ImageLabeling["CameraXImageLabelingScreen"]
        Luminosity["CameraXLuminosityScreen"]
        GreenScreen["CameraXGreenScreenScreen"]
        Effects["CameraXEffectsScreen"]
        Media3Effects["CameraXMedia3EffectsScreen"]
        Extensions["CameraXExtensionsScreen"]
        LowLightBoost["CameraXLowLightBoost"]
        FeatureCombination["CameraXFeatureCombination"]
        ZoomAndTorch["CameraXZoomAndTorchScreen"]
        Exposure["CameraXExposureScreen"]
        ConcurrentCamera["CameraXConcurrentCameraScreen"]
    end

    CatImages --> SC
    CatVideo --> SC
    CatML --> SC
    CatEffects --> SC
    CatControls --> SC

    SC --> TakeAPhoto & RawCapture & UltraHdr
    SC --> TakeAVideo & SlowMotion & HdrVideo
    SC --> QrScanner & ImageLabeling & Luminosity & GreenScreen
    SC --> Effects & Media3Effects & Extensions & LowLightBoost & FeatureCombination
    SC --> ZoomAndTorch & Exposure & ConcurrentCamera
```
Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:34-54](), [app/src/main/res/values/strings.xml:23-50]()

---

## 5.1 CameraX Photo Capture (TakeAPhoto, RawCapture, UltraHDR)

The still-capture modules showcase how to leverage the CameraX `ImageCapture` use case to capture standard JPEGs, uncompressed RAW (DNG) sensor data, and high-dynamic-range Ultra HDR gain-map images. These samples illustrate proper lifecycle management, background disk saving via `MediaStoreSaver`, and advanced image viewing pipelines.

For details, see [CameraX Photo Capture (TakeAPhoto, RawCapture, UltraHDR)](#5.1).

Sources: [app/src/main/res/values/strings.xml:24-25](), [app/src/main/res/values/strings.xml:40-41](), [app/src/main/res/values/strings.xml:84-85]()

---

## 5.2 CameraX Video Samples

The video modules demonstrate the CameraX `Recorder` and `VideoCapture` APIs [app/src/main/res/values/strings.xml:26-27](). They cover standard recording, pause/resume operations [app/src/main/res/values/strings.xml:44-45](), high-speed slow-motion capture [app/src/main/res/values/strings.xml:82-83](), 10-bit HDR video [app/src/main/res/values/strings.xml:70-71](), video stabilization [app/src/main/res/values/strings.xml:76-77](), and camera flipping mid-recording [app/src/main/res/values/strings.xml:78-79]().

For details, see [CameraX Video Samples](#5.2).

Sources: [app/src/main/res/values/strings.xml:26-27](), [app/src/main/res/values/strings.xml:44-45](), [app/src/main/res/values/strings.xml:70-83]()

---

## 5.3 CameraX ML and Image Analysis Samples

Driven by the `ImageAnalysis` use case and ML Kit integrations, these samples process live camera frames in real-time [app/src/main/res/values/strings.xml:28-31](). Topics include QR code and barcode scanning [app/src/main/res/values/strings.xml:28-29](), on-device image labeling [app/src/main/res/values/strings.xml:30-31](), luminosity metering for scene brightness [app/src/main/res/values/strings.xml:38-39](), and green-screen subject segmentation combining concurrent cameras with ML Kit [app/src/main/res/values/strings.xml:48-49]().

For details, see [CameraX ML and Image Analysis Samples](#5.3).

Sources: [app/src/main/res/values/strings.xml:28-31](), [app/src/main/res/values/strings.xml:38-39](), [app/src/main/res/values/strings.xml:48-49]()

---

## 5.4 CameraX Effects and Extensions

These modules highlight advanced visual manipulation and hardware-accelerated vendor extensions. They cover `CameraEffect`-based real-time color filtering [app/src/main/res/values/strings.xml:46-47](), Media3 effects integration, OEM vendor extensions (Night, Bokeh, HDR) [app/src/main/res/values/strings.xml:32-33](), low-light boost capabilities [app/src/main/res/values/strings.xml:74-75](), and feature combination querying [app/src/main/res/values/strings.xml:80-81]().

For details, see [CameraX Effects and Extensions](#5.4).

Sources: [app/src/main/res/values/strings.xml:32-33](), [app/src/main/res/values/strings.xml:46-47](), [app/src/main/res/values/strings.xml:74-75](), [app/src/main/res/values/strings.xml:80-81]()

---

## 5.5 CameraX Camera Controls and Concurrent Camera

Focusing on `CameraControl` and `CameraInfo` APIs, these samples demonstrate fine-grained hardware manipulation such as zoom ratio and torch toggling [app/src/main/res/values/strings.xml:34-35](), exposure compensation adjustments [app/src/main/res/values/strings.xml:36-37](), and concurrent front-and-back camera previewing [app/src/main/res/values/strings.xml:42-43]().

For details, see [CameraX Camera Controls and Concurrent Camera](#5.5).

Sources: [app/src/main/res/values/strings.xml:34-43]()

---

# Page: CameraX Photo Capture (TakeAPhoto, RawCapture, UltraHDR)

# CameraX Photo Capture (TakeAPhoto, RawCapture, UltraHDR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderController.kt](samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderController.kt)
- [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureController.kt](samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureController.kt)
- [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureScreen.kt](samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureScreen.kt)
- [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureUiState.kt](samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureUiState.kt)
- [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureViewModel.kt](samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureViewModel.kt)
- [samples/camerax-rawcapture/src/main/res/values/strings.xml](samples/camerax-rawcapture/src/main/res/values/strings.xml)
- [samples/camerax-takeaphoto/build.gradle.kts](samples/camerax-takeaphoto/build.gradle.kts)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoController.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoUiState.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoUiState.kt)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrScreen.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrScreen.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrUiState.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrUiState.kt)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewModel.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewModel.kt)

</details>



This page provides a technical breakdown of the CameraX still-capture samples in the Android Camera Samples catalog: **`camerax-takeaphoto`**, **`camerax-rawcapture`**, and **`camerax-ultrahdr`**. These samples demonstrate standard photo capture, simultaneous RAW (DNG) and JPEG capture with resolution mode switching via `Camera2Interop`, and gain-map Ultra HDR capture and viewing.

---

## 1. Overview of CameraX Still-Capture Samples

The catalog groups CameraX still-capture modules under the images category. Each sample follows the canonical UDF triad (`UiState`, `ViewModel`, Controller/Screen) and relies on `:core-camera` and `:core-ui` plumbing.

| Sample Module | Primary Focus | Key CameraX APIs & Techniques |
|---------------|---------------|-------------------------------|
| `:samples:camerax-takeaphoto` | Standard single-frame photo capture | `ImageCapture`, `ProcessCameraProvider`, lens switching |
| `:samples:camerax-rawcapture` | Simultaneous RAW/DNG + JPEG capture | `ImageCapture.OUTPUT_FORMAT_RAW_JPEG`, `Camera2Interop`, sensor resolution switching |
| `:samples:camerax-ultrahdr` | Gain-map Ultra HDR capture and review | `ImageCapture.OUTPUT_FORMAT_JPEG_ULTRA_HDR`, MediaStore file output |

Sources: [samples/camerax-takeaphoto/build.gradle.kts:60-73](), [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureController.kt:88-101](), [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt:71-85]()

---

## 2. Standard Photo Capture (`camerax-takeaphoto`)

The `camerax-takeaphoto` sample establishes the foundational pattern for capturing standard JPEGs with CameraX while managing UI state transitions from preview to review.

### Architecture & Data Flow

```mermaid
graph TD
    subgraph "camerax-takeaphoto"
        Screen["CameraXTakeAPhotoScreen"] --> ViewModel["CameraXTakeAPhotoViewModel"]
        ViewModel --> UiState["CameraXTakeAPhotoUiState<br>(Capturing / PhotoCaptured)"]
        ViewModel --> Channel["Channel&lt;SaveEvent&gt;"]
        Channel --> Observe["ObserveSaveEvents"]
        ViewModel --> Saver["MediaStoreSaver.saveBitmap()"]
    end
    
    Sources: [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt:34-109]()
```

### Key ViewModel Logic

`CameraXTakeAPhotoViewModel` manages state between `Capturing` and `PhotoCaptured`, preventing re-entrant double-taps during save operations:

- `initialize()` sets initial state to `Capturing` [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt:60-64]().
- `processImage(bitmap: Bitmap)` transitions state to `PhotoCaptured` [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt:74-83]().
- `saveAndFinish(onSaved)` persists the bitmap via `MediaStoreSaver.saveBitmap()` while guarding against concurrent double-taps (`isSaving`) [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt:90-104]().

Sources: [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoViewModel.kt:34-109]()

---

## 3. RAW and DNG Capture (`camerax-rawcapture`)

The `camerax-rawcapture` sample demonstrates simultaneous capture of an uncompressed RAW (DNG) file and a companion JPEG using CameraX, combined with sensor mode toggling via `Camera2Interop`.

### Capability Verification & Sensor Modes

Before binding use cases, `CameraXRawCaptureController` inspects camera capabilities via `ImageCapture.getImageCaptureCapabilities()`. If `ImageCapture.OUTPUT_FORMAT_RAW_JPEG` is absent, it reports `onUnsupported()` [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureController.kt:139-144]().

```mermaid
graph TD
    subgraph "CameraXRawCaptureController"
        Open["openCamera()"] --> GetProvider["ProcessCameraProvider.getInstance()"]
        GetProvider --> CheckCaps["ImageCapture.getImageCaptureCapabilities()"]
        CheckCaps --> HasRaw{"Contains<br>OUTPUT_FORMAT_RAW_JPEG?"}
        HasRaw -- "No" --> Unsupported["onUnsupported()"]
        HasRaw -- "Yes" --> EvalSensor["evaluateSensorCapabilities()"]
        EvalSensor --> Bind["bindImageCapture(provider, mode)"]
    end
    
    Sources: [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureController.kt:127-155]()
```

### Dual-Format Capture State Flow

When a picture is taken, CameraX returns two files via the dual-format callback. `CameraXRawCaptureController` holds both URIs until the pair arrives before notifying the UI state (`CameraXRawCaptureUiState.Captured`) [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureUiState.kt:41-45]().

Sources: [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureController.kt:88-120](), [samples/camerax-rawcapture/src/main/java/com/android/camerax/rawcapture/CameraXRawCaptureUiState.kt:41-45]()

---

## 4. Ultra HDR Capture and Viewing (`camerax-ultrahdr`)

The `camerax-ultrahdr` sample implements gain-map Ultra HDR capture (`JPEG_R`) using CameraX and provides a specialized viewer.

### Ultra HDR Plumbing & Storage

`CameraXUltraHdrController` checks for `ImageCapture.OUTPUT_FORMAT_JPEG_ULTRA_HDR` support [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt:113-119](). When supported, it configures `ImageCapture` with `OUTPUT_FORMAT_JPEG_ULTRA_HDR` and `CAPTURE_MODE_MAXIMIZE_QUALITY` [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt:121-127]().

```mermaid
graph TD
    subgraph "CameraXUltraHdrController"
        Capture["takePicture()"] --> OutputOpts["ImageCapture.OutputFileOptions<br>(MediaStore DCIM/Camera)"]
        OutputOpts --> TakePic["imageCapture.takePicture()"]
        TakePic --> Callback["OnImageSavedCallback"]
        Callback --> Saved["onImageSaved(outputFileResults)<br>passes savedUri"]
    end
    
    Sources: [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt:143-174]()
```

Capture goes straight to `MediaStore` via `OutputFileOptions` so CameraX writes the JPEG_R file (base image + gain map) untouched. The resulting `Uri` is passed back to `UltraHdrViewer` for display, ensuring the gain map is preserved [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt:71-78]().

Sources: [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrController.kt:71-175](), [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrScreen.kt:80-86]()

---

# Page: CameraX Video Samples

# CameraX Video Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camerax-flipwhilerecording/src/main/java/com/android/camerax/flipwhilerecording/CameraXFlipWhileRecordingController.kt](samples/camerax-flipwhilerecording/src/main/java/com/android/camerax/flipwhilerecording/CameraXFlipWhileRecordingController.kt)
- [samples/camerax-hdrvideo/src/main/java/com/android/camerax/hdrvideo/CameraXHdrVideo.kt](samples/camerax-hdrvideo/src/main/java/com/android/camerax/hdrvideo/CameraXHdrVideo.kt)
- [samples/camerax-slowmotion/src/main/java/com/android/camerax/slowmotion/CameraXSlowMotionController.kt](samples/camerax-slowmotion/src/main/java/com/android/camerax/slowmotion/CameraXSlowMotionController.kt)
- [samples/camerax-slowmotion/src/main/java/com/android/camerax/slowmotion/CameraXSlowMotionScreen.kt](samples/camerax-slowmotion/src/main/java/com/android/camerax/slowmotion/CameraXSlowMotionScreen.kt)
- [samples/camerax-takeavideo/src/main/java/com/android/camerax/takeavideo/CameraXTakeAVideoScreen.kt](samples/camerax-takeavideo/src/main/java/com/android/camerax/takeavideo/CameraXTakeAVideoScreen.kt)
- [samples/camerax-videopauseresume/src/main/java/com/android/camerax/videopauseresume/CameraXVideoPauseResumeScreen.kt](samples/camerax-videopauseresume/src/main/java/com/android/camerax/videopauseresume/CameraXVideoPauseResumeScreen.kt)
- [samples/camerax-videostabilization/src/main/java/com/android/camerax/videostabilization/CameraXVideoStabilizationController.kt](samples/camerax-videostabilization/src/main/java/com/android/camerax/videostabilization/CameraXVideoStabilizationController.kt)

</details>



## Purpose and Scope

This document provides a comprehensive technical breakdown of the CameraX recorder-based video sample modules within the Android Camera Samples Catalog. These samples demonstrate advanced video recording capabilities using CameraX's `VideoCapture<Recorder>` API, including standard video capture (`camerax-takeavideo`), high dynamic range recording (`camerax-hdrvideo`), high-speed slow-motion recording (`camerax-slowmotion`), pause and resume controls (`camerax-videopauseresume`), hardware video stabilization (`camerax-videostabilization`), and dynamic lens flipping during an active recording session (`camerax-flipwhilerecording`).

Each sample adheres to the Unidirectional Data Flow (UDF) triad architecture (`UiState`, `ViewModel`, `Controller`, and `Screen`) and relies on `CameraSampleScaffold` and core plumbing from `:core-camera` and `:core-ui`.

Sources: [samples/camerax-hdrvideo/src/main/java/com/android/camerax/hdrvideo/CameraXHdrVideo.kt:62-140](), [samples/camerax-takeavideo/src/main/java/com/android/camerax/takeavideo/CameraXTakeAVideoScreen.kt:59-117]()

---

## Architecture of CameraX Recorder Samples

All CameraX video samples share a unified architectural pattern designed to prevent recording interruption during state transitions (such as switching between `Previewing`, `Recording`, and `VideoCaptured`). 

To ensure an active `Recording` session survives UI and state changes, the screen composable avoids re-creating the controller when recording state toggles. Instead, a single `CapturingContent` container hosts the camera preview and controls, maintaining the underlying camera controller's composition identity.

```mermaid
graph TD
    subgraph "Code Entity Space: UDF and Controller Binding"
        VM["CameraXTakeAVideoViewModel"] -->|"collectAsStateWithLifecycle()"| UI["CameraXTakeAVideoScreen"]
        UI -->|"rememberCameraXTakeAVideoController()"| Ctrl["CameraXTakeAVideoController"]
        Ctrl -->|"ProcessCameraProvider"| Prov["ProcessCameraProvider"]
        Ctrl -->|"VideoCapture<Recorder>"| Rec["Recorder / VideoCapture"]
        Rec -->|"MediaStoreOutputOptions"| File["MediaStore Uri"]
        File -->|"onVideoCaptured()"| VM
    end
```
*Diagram: Bridging natural language concepts to code entities for CameraX video recording flow.*

Sources: [samples/camerax-takeavideo/src/main/java/com/android/camerax/takeavideo/CameraXTakeAVideoScreen.kt:59-136]()

---

## 1. Standard Video Capture (`camerax-takeavideo`)

The `camerax-takeavideo` sample demonstrates basic recording initialization, quality selection, and output saving via `MediaStoreOutputOptions`.

### Key Implementation Classes

| Class / Function | Role |
| :--- | :--- |
| `CameraXTakeAVideoScreen` | Composable entry point managing `UiState` and scaffolding. |
| `CameraXTakeAVideoViewModel` | Manages recording states (`Initial`, `Previewing`, `Recording`, `VideoCaptured`, `Error`) and MediaStore save events. |
| `CameraXTakeAVideoController` | Encapsulates `ProcessCameraProvider`, `Preview`, and `VideoCapture<Recorder>` binding and recording lifecycle. |
| `rememberCameraXTakeAVideoController()` | Remembers the controller instance across recompositions while avoiding re-creation during lens or recording state toggles. |

### Data Flow and Lifecycle Management

```mermaid
graph TD
    subgraph "Lifecycle Flow"
        Lifecycle["LifecycleOwner (ON_RESUME)"] -->|"openCamera()"| Prov["ProcessCameraProvider.getInstance()"]
        Prov -->|"bindToLifecycle()"| Cam["CameraX LifecycleBinding"]
        Cam -->|"startRecording()"| ActiveRec["activeRecording: Recording"]
        ActiveRec -->|"VideoRecordEvent.Finalized"| Captured["VideoCaptured State with Uri"]
    end
```

Sources: [samples/camerax-takeavideo/src/main/java/com/android/camerax/takeavideo/CameraXTakeAVideoScreen.kt:120-164]()

---

## 2. High Dynamic Range Video (`camerax-hdrvideo`)

The `camerax-hdrvideo` sample demonstrates capturing HDR video by querying and setting supported `HdrDynamicRange` profiles on the camera device.

### Implementation Details

Before binding use cases, the controller checks supported dynamic ranges (such as `HDR_HLG_10` or `HDR_HDR10_10`) using CameraX capabilities. If the device does not support HDR, the UI transitions to an `UnsupportedView`.

```mermaid
graph TD
    subgraph "HDR Capability Discovery"
        Info["CameraInfo / VideoCapabilities"] -->|"getSupportedDynamicRanges()"| Ranges["List<HdrDynamicRange>"]
        Ranges -->|"Select Range"| Builder["Recorder.Builder().setDynamicRange()"]
        Builder -->|"VideoCapture.withOutput()"| Bind["bindToLifecycle()"]
    end
```

Sources: [samples/camerax-hdrvideo/src/main/java/com/android/camerax/hdrvideo/CameraXHdrVideo.kt:62-139]()

---

## 3. Slow Motion / High-Speed Video (`camerax-slowmotion`)

The `camerax-slowmotion` sample utilizes CameraX's high-speed video APIs to record high frame rate clips (e.g., 120fps or 240fps) that play back in slow motion.

### Controller Mechanics

`CameraXSlowMotionController` queries `Recorder.getHighSpeedVideoCapabilities(cameraInfo)` during initialization. If high-speed capture is unsupported (common on emulators), it invokes `onUnsupported()`.

```mermaid
graph TD
    subgraph "Slow-Motion Pipeline"
        Caps["Recorder.getHighSpeedVideoCapabilities()"] -->|"Supported Ranges"| Pick["Pick Highest Range (e.g. 120/240 fps)"]
        Pick -->|"HighSpeedVideoSessionConfig"| Config["Configures Preview + VideoCapture"]
        Config -->|"isSlowMotionEnabled = true"| Rec["Recorder Writes Normal Rate Clip"]
    end
```

Sources: [samples/camerax-slowmotion/src/main/java/com/android/camerax/slowmotion/CameraXSlowMotionController.kt:57-162](), [samples/camerax-slowmotion/src/main/java/com/android/camerax/slowmotion/CameraXSlowMotionScreen.kt:54-108]()

---

## 4. Video Pause and Resume (`camerax-videopauseresume`)

The `camerax-videopauseresume` sample demonstrates pausing and resuming an active `Recording` handle without stopping or finalizing the output file.

### Key Functions

- `Recording.pause()`: Pauses the active media stream writing.
- `Recording.resume()`: Resumes writing to the existing output file.
- `setDuration(nanos)`: Tracks elapsed recording time for UI clock display.

```mermaid
graph TD
    subgraph "Pause / Resume State Machine"
        Idle["Idle"] -->|"startRecording()"| Recording["Recording (Active)"]
        Recording -->|"pause()"| Paused["Recording (Paused)"]
        Paused -->|"resume()"| Recording
        Recording -->|"stop()"| Finalized["VideoCaptured (Uri)"]
        Paused -->|"stop()"| Finalized
    end
```

Sources: [samples/camerax-videopauseresume/src/main/java/com/android/camerax/videopauseresume/CameraXVideoPauseResumeScreen.kt:56-106]()

---

## 5. Video Stabilization (`camerax-videostabilization`)

The `camerax-videostabilization` sample demonstrates enabling hardware or software video stabilization on the `VideoCapture` use case.

### Controller Configuration

The controller queries `Recorder.getVideoCapabilities(cameraInfo).isStabilizationSupported`. When enabled, it configures the `VideoCapture.Builder` with `setVideoStabilizationEnabled(true)`.

```mermaid
graph TD
    subgraph "Video Stabilization Flow"
        Scan["Recorder.getVideoCapabilities().isStabilizationSupported"] -->|Supported| Enable["VideoCapture.Builder.setVideoStabilizationEnabled(true)"]
        Scan -->|Unsupported| Disable["StabilizationMode.OFF"]
        Enable --> Bind["bindToLifecycle()"]
    end
```

Sources: [samples/camerax-videostabilization/src/main/java/com/android/camerax/videostabilization/CameraXVideoStabilizationController.kt:60-153]()

---

## 6. Flip While Recording (`camerax-flipwhilerecording`)

The `camerax-flipwhilerecording` sample demonstrates switching between front and back camera lenses while an active recording is in progress, producing a single continuous output file spanning both cameras.

### Architectural Constraint

To keep the recording alive across lens switches, `rememberCameraXFlipWhileRecordingController()` deliberately omits `isFrontCamera` from its remember key. Recreating the controller would tear down the `VideoCapture` instance and finalize the recording prematurely.

```mermaid
graph TD
    subgraph "Lens Switching Mechanics"
        Active["Active Recording (Back Camera)"] -->|"flipCamera()"| Unbind["Provider.unbindAll()"]
        Unbind -->|"Reuse SAME VideoCapture / Recorder"| Rebind["Bind with CameraSelector.DEFAULT_FRONT_CAMERA"]
        Rebind -->|"Continuous Recording"| Output["Single MediaStore Output File"]
    end
```

Sources: [samples/camerax-flipwhilerecording/src/main/java/com/android/camerax/flipwhilerecording/CameraXFlipWhileRecordingController.kt:60-164]()

---

# Page: CameraX ML and Image Analysis Samples

# CameraX ML and Image Analysis Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerScreen.kt](samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerScreen.kt)
- [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawEditor.kt](samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawEditor.kt)
- [samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt](samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt)
- [samples/camerax-greenscreen/src/main/java/com/android/camerax/greenscreen/CameraXGreenScreenScreen.kt](samples/camerax-greenscreen/src/main/java/com/android/camerax/greenscreen/CameraXGreenScreenScreen.kt)
- [samples/camerax-imagelabeling/src/main/java/com/android/camerax/imagelabeling/CameraXImageLabelingScreen.kt](samples/camerax-imagelabeling/src/main/java/com/android/camerax/imagelabeling/CameraXImageLabelingScreen.kt)
- [samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt](samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt)
- [samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt](samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt)

</details>



## Purpose and Scope

This document provides technical documentation for the CameraX ML and Image Analysis sample modules in the Android Camera Samples Catalog. These samples demonstrate how to leverage CameraX's `ImageAnalysis` use case combined with Google ML Kit and custom frame processors to implement real-time computer vision features. The covered modules include QR code scanning, image labeling, luminosity metering, and green screen subject segmentation.

Sources: [samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt:69-98](), [samples/camerax-imagelabeling/src/main/java/com/android/camerax/imagelabeling/CameraXImageLabelingScreen.kt:61-90](), [samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt:69-98](), [samples/camerax-greenscreen/src/main/java/com/android/camerax/greenscreen/CameraXGreenScreenScreen.kt:59-93]()

---

## Overview of Image Analysis Samples

The image analysis samples use CameraX `ImageAnalysis` to tap into the live camera stream concurrently with the `Preview` use case. Frames are analyzed off the main thread using dedicated executors or lifecycle-aware controllers. 

All four samples adhere to the uniform UDF (Unidirectional Data Flow) triad architecture (`UiState`, `ViewModel`, `Screen`), utilizing `CameraSampleScaffold` and `ViewfinderTopBar` from `:core-ui`.

```mermaid
graph TD
    subgraph "ImageAnalysis Pipeline"
        A["CameraProvider"] --> B["Preview UseCase"]
        A --> C["ImageAnalysis UseCase"]
        C --> D["Analyzer / ML Kit Processor"]
        D --> E["ViewModel StateFlow"]
        E --> F["Jetpack Compose UI"]
    end
```
Sources: [samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt:69-98]()

---

## 1. QR Code Scanner (`camerax-qrscanner`)

The QR scanner sample detects 1D/2D barcodes in real time using ML Kit Barcode Scanning. `CameraXQrScannerScreen` hosts the preview and draws bounding boxes around detected codes via a custom `Canvas` overlay.

### Implementation and UI
`CameraXQrScannerScreen` collects `CameraXQrScannerUiState`, displaying a `LoadingView`, `ErrorView`, or `ScanningContent` depending on initialization state.

```kotlin
@Composable
fun CameraXQrScannerScreen(
    viewModel: CameraXQrScannerViewModel = hiltViewModel(),
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    // ...
}
```
Sources: [samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt:69-98]()

Bounding boxes are rendered using `BarcodeOverlay`, which maps analysis frame dimensions (`sourceWidth` x `sourceHeight`) to the UI coordinate space:

```kotlin
@Composable
private fun BarcodeOverlay(
    barcodes: List<DetectedBarcode>,
    sourceWidth: Int,
    sourceHeight: Int,
    modifier: Modifier = Modifier,
) {
    if (sourceWidth <= 0 || sourceHeight <= 0) return
    val strokeWidthPx = with(LocalDensity.current) { 3.dp.toPx() }
    val cornerRadiusPx = with(LocalDensity.current) { 8.dp.toPx() }
    Canvas(modifier = modifier) {
        val scaleX = size.width / sourceWidth
        val scaleY = size.height / sourceHeight
        barcodes.forEach { barcode ->
            val bounds = barcode.bounds ?: return@forEach
            drawRoundRect(
                color = Color.Green,
                topLeft = Offset(x = bounds.left * scaleX, y = bounds.top * scaleY),
                size = Size(width = bounds.width() * scaleX, height = bounds.height() * scaleY),
                cornerRadius = CornerRadius(cornerRadiusPx, cornerRadiusPx),
                style = Stroke(width = strokeWidthPx),
            )
        }
    }
}
```
Sources: [samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt:174-182]()

Sources: [samples/camerax-qrscanner/src/main/java/com/android/camerax/qrscanner/CameraXQrScannerScreen.kt:69-182]()

---

## 2. Image Labeling (`camerax-imagelabeling`)

The image labeling sample uses ML Kit Image Labeling to identify objects, scenes, and concepts in camera frames, presenting the top predictions with confidence percentages in a bottom HUD overlay.

### Implementation and UI
`CameraXImageLabelingScreen` observes `CameraXImageLabelingUiState.Analyzing`, passing detected labels to `LabelOverlay`.

```mermaid
graph TD
    subgraph "Image Labeling Data Flow"
        A["CameraXPreview"] --> B["ImageAnalysis Analyzer"]
        B --> C["ML Kit Image Labeler"]
        C --> D["List DetectedLabel"]
        D --> E["CameraXImageLabelingViewModel"]
        E --> F["LabelOverlay UI"]
    end
```
Sources: [samples/camerax-imagelabeling/src/main/java/com/android/camerax/imagelabeling/CameraXImageLabelingScreen.kt:61-148]()

The `LabelOverlay` composable restricts displayed labels to `MAX_LABELS` (5) and formats confidence scores into integer percentages:

```kotlin
@Composable
private fun LabelOverlay(
    labels: List<DetectedLabel>,
    modifier: Modifier = Modifier,
) {
    if (labels.isEmpty()) return
    val shape = RoundedCornerShape(24.dp)
    Column(
        modifier = modifier
            .clip(shape)
            .background(Color.Black.copy(alpha = 0.6f))
            .padding(horizontal = 20.dp, vertical = 16.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        // Renders top labels with confidence scores
    }
}
```
Sources: [samples/camerax-imagelabeling/src/main/java/com/android/camerax/imagelabeling/CameraXImageLabelingScreen.kt:151-185]()

Sources: [samples/camerax-imagelabeling/src/main/java/com/android/camerax/imagelabeling/CameraXImageLabelingScreen.kt:61-185]()

---

## 3. Luminosity Metering (`camerax-luminosity`)

The luminosity metering sample calculates the average luminance (brightness) of incoming camera frames in real time without relying on heavy external ML libraries.

### Implementation and UI
`CameraXLuminosityScreen` manages controller lifecycle events and renders `LuminosityHud` at the bottom of the screen.

```kotlin
@Composable
private fun BoxScope.AnalyzingContent(
    state: CameraXLuminosityUiState.Analyzing,
    onLuma: (Float, Float) -> Unit,
    onBack: () -> Unit,
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val controller = rememberCameraXLuminosityController(
        context = context,
        lifecycleOwner = lifecycleOwner,
        onLuma = onLuma,
    )
    // ...
    LuminosityHud(
        luma = state.luma,
        fps = state.fps,
        modifier = Modifier
            .align(Alignment.BottomCenter)
            .fillMaxWidth()
            .navigationBarsPadding()
            .padding(horizontal = 20.dp, vertical = 28.dp),
    )
}
```
Sources: [samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt:101-157]()

Sources: [samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt:69-157]()

---

## 4. Green Screen Segmentation (`camerax-greenscreen`)

The green screen sample demonstrates real-time subject segmentation using ML Kit, removing backgrounds from the front camera feed and compositing the segmented subject over a full-screen back camera preview.

### Implementation and UI
`CameraXGreenScreenScreen` handles unsupported device configurations via `UnsupportedView` and displays dual-camera compositing in `CompositingContent`.

```kotlin
@Composable
private fun BoxScope.CompositingContent(
    state: CameraXGreenScreenUiState.Compositing,
    onPersonOverlay: (ImageBitmap) -> Unit,
    onUnsupported: () -> Unit,
    onBack: () -> Unit,
) {
    val backRequest = controller.backSurfaceRequest
    if (backRequest != null) {
        CameraXPreview(surfaceRequest = backRequest)
    } else {
        LoadingView()
    }

    Box(
        modifier = Modifier
            .align(Alignment.BottomEnd)
            .navigationBarsPadding()
            .padding(bottom = 24.dp, end = 16.dp)
            .width(116.dp)
            .height(174.dp)
            .clip(RoundedCornerShape(18.dp)),
    ) {
        state.personOverlay?.let { overlay ->
            Image(
                bitmap = overlay,
                contentDescription = stringResource(R.string.greenscreen_overlay_description),
                modifier = Modifier.fillMaxSize(),
                contentScale = ContentScale.Crop,
            )
        }
    }

    ViewfinderTopBar(
        title = stringResource(R.string.greenscreen_title),
        onClose = onBack,
        closeIcon = Icons.AutoMirrored.Filled.ArrowBack,
    )
}
```
Sources: [samples/camerax-greenscreen/src/main/java/com/android/camerax/greenscreen/CameraXGreenScreenScreen.kt:96-170]()

Sources: [samples/camerax-greenscreen/src/main/java/com/android/camerax/greenscreen/CameraXGreenScreenScreen.kt:59-170]()

---

# Page: CameraX Effects and Extensions

# CameraX Effects and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsScreen.kt](samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsScreen.kt)
- [samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsUiState.kt](samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsUiState.kt)
- [samples/camerax-extensions/src/main/java/com/android/camerax/extensions/CameraXExtensionsScreen.kt](samples/camerax-extensions/src/main/java/com/android/camerax/extensions/CameraXExtensionsScreen.kt)
- [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombination.kt](samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombination.kt)
- [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationController.kt](samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationController.kt)
- [samples/camerax-flipwhilerecording/src/main/java/com/android/camerax/flipwhilerecording/CameraXFlipWhileRecording.kt](samples/camerax-flipwhilerecording/src/main/java/com/android/camerax/flipwhilerecording/CameraXFlipWhileRecording.kt)
- [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoost.kt](samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoost.kt)
- [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoostController.kt](samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoostController.kt)
- [samples/camerax-media3effects/src/main/java/com/android/camerax/media3effects/CameraXMedia3EffectsScreen.kt](samples/camerax-media3effects/src/main/java/com/android/camerax/media3effects/CameraXMedia3EffectsScreen.kt)
- [samples/camerax-videostabilization/src/main/java/com/android/camerax/videostabilization/CameraXVideoStabilization.kt](samples/camerax-videostabilization/src/main/java/com/android/camerax/videostabilization/CameraXVideoStabilization.kt)

</details>



This page details the implementation of advanced CameraX features across several samples in the catalog app. Specifically, it covers `CameraEffect`-based color filters, Media3 post-processing effects, vendor extensions (HDR, Night, Bokeh), low-light boost, and feature combination querying.

---

## 1. CameraEffect Color Filters (`camerax-effects`)

The `camerax-effects` sample demonstrates how to apply real-time color filters (`EffectMode`) directly to the camera pipeline using CameraX effects and surface/image processors [samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsUiState.kt:21-32]().

### Implementation and Data Flow

The user cycles through color filters (None, Grayscale, Invert, Sepia, Cool, Warm, Vivid) using the UI control bar [samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsScreen.kt:83-154](). The selected `EffectMode` updates the `CameraXEffectsViewModel` state, which propagates to `rememberCameraXEffectsController` to modify processing parameters.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserClicksCycle[""User Clicks Cycle Effect Button""] --> ViewModelUpdatesState[""ViewModel Updates EffectMode State""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ViewModelUpdatesState --> CameraXEffectsScreen[""CameraXEffectsScreen.kt (CameraXEffectsScreen)""]
        CameraXEffectsScreen --> Controller[""rememberCameraXEffectsController""]
        Controller --> EffectProcessor[""CameraX Surface / Effect Pipeline""]
        EffectProcessor --> FrameOutput[""ImageBitmap Frame Delivery""]
    end
```

Sources: [samples/camerax-effects/src/main/java/com/android/camerax-effects/](../samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsScreen.kt:50-154](), [samples/camerax-effects/src/main/java/com/android/camerax/effects/CameraXEffectsUiState.kt:21-46]()

---

## 2. Media3 Effects Integration (`camerax-media3effects`)

The `camerax-media3effects` sample integrates AndroidX Media3 video effects into the CameraX preview stream [samples/camerax-media3effects/src/main/java/com/android/camerax/media3effects/CameraXMedia3EffectsScreen.kt:51-153]().

### Key Components

- `CameraXMedia3EffectsScreen`: Renders the viewfinder and a settings overlay to switch between available `Media3EffectMode` options [samples/camerax-media3effects/src/main/java/com/android/camerax/media3effects/CameraXMedia3EffectsScreen.kt:51-153]().
- `rememberCameraXEffectsController`: Manages the lifecycle and application of Media3 processor effects onto the active `Preview` stream.

```mermaid
sequenceDiagram
    participant User
    participant Screen as "CameraXMedia3EffectsScreen.kt"
    participant VM as "CameraXMedia3EffectsViewModel"
    participant Ctrl as "rememberCameraXEffectsController"

    User->>Screen: "Selects Media3 Effect"
    Screen->>VM: "selectEffect(effect)"
    VM->>Ctrl: "applyEffect(effect)"
    Ctrl->>Ctrl: "Re-binds UseCase with Media3 Processor"
```

Sources: [samples/camerax-media3effects/src/main/java/com/android/camerax/media3effects/CameraXMedia3EffectsScreen.kt:51-153]()

---

## 3. Vendor Camera Extensions (`camerax-extensions`)

The `camerax-extensions` sample utilizes `ExtensionsManager` to query and activate vendor-specific extensions (such as HDR, Night, and Bokeh) [samples/camerax-extensions/src/main/java/com/android/camerax/extensions/CameraXExtensionsScreen.kt:59-214]().

### Extension Detection & Activation Flow

Before binding use cases, the controller checks availability using `ExtensionsManager` and applies the corresponding extension camera selector.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Init[""Initialize Camera Extensions""] --> Query[""Check Device Extension Support""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Query --> ExtensionsManager[""ExtensionsManager.getInstanceAsync()""]
        ExtensionsManager --> CheckAvailable[""isExtensionAvailable(selector, mode)""]
        CheckAvailable --> BindCamera[""ProcessCameraProvider.bindToLifecycle""]
    end
```

Sources: [samples/camerax-extensions/src/main/java/com/android/camerax/extensions/CameraXExtensionsScreen.kt:59-214]()

---

## 4. Low-Light Boost (`camerax-lowlightboost`)

The `camerax-lowlightboost` sample demonstrates CameraX's low-light enhancement capabilities via `CameraControl.enableLowLightBoostAsync()` [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoostController.kt:62-140]().

### Implementation Details

- **Support Verification**: After binding the back camera, `CameraInfo.isLowLightBoostSupported` determines if the feature is available [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoostController.kt:62-105]().
- **Toggle Control**: Toggling the UI chip invokes `enableLowLightBoostAsync(enabled)` on `CameraControl` [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoost.kt:151-185](), [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoostController.kt:113-119]().

Sources: [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoost.kt:60-148](), [samples/camerax-lowlightboost/src/main/java/com/android/camerax/lowlightboost/CameraXLowLightBoostController.kt:62-140]()

---

## 5. Feature Combination Querying (`camerax-featurecombination`)

The `camerax-featurecombination` sample tests whether advanced camera feature configurations (HDR, 60fps, Preview Stabilization, and Ultra-HDR) can be bound concurrently [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombination.kt:68-169](), [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationController.kt:77-156]().

### Matrix Probing Mechanism

`CameraXFeatureCombinationController` builds query `SessionConfig` objects and calls `CameraInfo.isSessionConfigSupported()` prior to binding, populating a support matrix displayed in the UI [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationController.kt:77-156]().

Sources: [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombination.kt:68-169](), [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationController.kt:77-156]()

---

# Page: CameraX Camera Controls and Concurrent Camera

# CameraX Camera Controls and Concurrent Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerScreen.kt](samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerScreen.kt)
- [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawEditor.kt](samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawEditor.kt)
- [samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt](samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt)
- [samples/camerax-exposure/src/main/java/com/android/camerax/exposure/CameraXExposureScreen.kt](samples/camerax-exposure/src/main/java/com/android/camerax/exposure/CameraXExposureScreen.kt)
- [samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt](samples/camerax-luminosity/src/main/java/com/android/camerax/luminosity/CameraXLuminosityScreen.kt)
- [samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt](samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt)

</details>



This page details the implementation of CameraX camera controls and concurrent camera streaming samples within the catalog. It covers zoom ratio adjustments, flash/torch control, tap-to-focus metering, exposure compensation index manipulation, and concurrent front-and-back camera streaming using CameraX `CameraControl`, `CameraInfo`, and `ProcessCameraProvider`.

---

## 1. Zoom, Torch, and Tap-to-Focus (`camerax-zoomandtorch`)

The `camerax-zoomandtorch` sample demonstrates programmatic control over optical/digital zoom, hardware torch (flash), and autofocus/auto-exposure metering regions using `CameraControl` and `CameraInfo`.

### Implementation and Data Flow

The screen composable `CameraXZoomAndTorchScreen` hosts the preview and connects gesture events and UI controls to the underlying camera controller via `CameraXZoomAndTorchViewModel` [samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt:58-87](). 

When the user interacts with the zoom slider or torch chip, state updates flow into `LaunchedEffect` blocks that invoke controller methods `setZoomRatio()` and `setTorch()` [samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt:107-112](). Tap-to-focus is wired directly through `CameraXPreview`'s `onTapToFocus` callback, which maps surface coordinates to sensor space via `CameraControl.startFocusAndMetering()` [samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt:137-144]().

```mermaid
graph TD
    UI["CameraXZoomAndTorchScreen"] -->| "onValueChange" | VM["CameraXZoomAndTorchViewModel"]
    VM -->| "state.zoomRatio / state.torchOn" | LE["LaunchedEffect"]
    LE -->| "controller.setZoomRatio() / setTorch()" | CC["CameraControl"]
    CP["CameraXPreview"] -->| "onTapToFocus" | TF["controller.focus()"]
    TF -->| "startFocusAndMetering()" | CC

    sub_classes["Code Entity Mapping"]
    style sub_classes fill:none,stroke:none
    click UI "[samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt:58-87]"
    click CC "[androidx.camera.core.CameraControl]"
```
*Diagram 1: Zoom, Torch, and Tap-to-Focus data flow connecting UI components to CameraX control interfaces.*

Sources: `samples/camerax-zoomandtorch/src/main/java/com/android/camerax/zoomandtorch/CameraXZoomAndTorchScreen.kt:58-185`

---

## 2. Exposure Compensation (`camerax-exposure`)

The `camerax-exposure` sample illustrates how to query exposure value (EV) index ranges from `CameraInfo` and apply manual exposure adjustments via `CameraControl.setExposureCompensationIndex()`.

### Implementation and Data Flow

`CameraXExposureScreen` observes `CameraXExposureUiState.Previewing` state, which holds the current `evIndex`, bounds (`minIndex`, `maxIndex`), and step size (`stepEv`) [samples/camerax-exposure/src/main/java/com/android/camerax/exposure/CameraXExposureScreen.kt:87-106](). 

The UI presents a `ValueSlider` scaled between `minIndex` and `maxIndex`. When the user drags the slider, `onExposureChange` updates the ViewModel state, triggering a `LaunchedEffect` that calls `controller.setExposureIndex()` [samples/camerax-exposure/src/main/java/com/android/camerax/exposure/CameraXExposureScreen.kt:104-106](). A `CameraControlsBar` with a `CameraSwitchButton` allows switching between front and back cameras, which resets the exposure index bounds according to the active camera's `CameraInfo` [samples/camerax-exposure/src/main/java/com/android/camerax/exposure/CameraXExposureScreen.kt:158-161]().

Sources: `samples/camerax-exposure/src/main/java/com/android/camerax/exposure/CameraXExposureScreen.kt:52-163`

---

## 3. Concurrent Front and Back Camera (`camerax-concurrentcamera`)

The `camerax-concurrentcamera` sample demonstrates streaming from two camera instances simultaneously (typically front and back cameras) using CameraX concurrent camera bindings.

### Implementation and Data Flow

`CameraXCameraConcurrentScreen` evaluates device capability upon initialization. If the device does not support concurrent camera operation, it renders an `UnsupportedView` [samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt:66-87]().

When supported, `StreamingContent` initializes `rememberCameraXConcurrentCameraController()`, binding both front and back camera providers concurrently through `ProcessCameraProvider` and rendering the back camera as a full-screen preview with the front camera overlaid as a Picture-in-Picture (PiP) tile [samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt:91-153]().

```mermaid
graph TD
    SC["CameraXConcurrentCameraScreen"] -->| "State: Streaming" | ST["StreamingContent"]
    ST -->| "rememberCameraXConcurrentCameraController()" | CC["ConcurrentCameraController"]
    CC -->| "bindToLifecycle (Back)" | CP["ProcessCameraProvider"]
    CC -->| "bindToLifecycle (Front)" | CP
    CP -->| "backSurfaceRequest" | BP["CameraXPreview (Back)"]
    CP -->| "frontSurfaceRequest" | FP["CameraXPreview (Front PiP)"]

    sub_bindings["Code Entity Mapping"]
    style sub_bindings fill:none,stroke:none
    click ST "[samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt:91-153]"
    click CP "[androidx.camera.lifecycle.ProcessCameraProvider]"
```
*Diagram 2: Concurrent camera architecture showing dual surface request bindings and PiP rendering layout.*

Sources: `samples/camerax-concurrentcamera/src/main/java/com/android/camerax/concurrentcamera/CameraXConcurrentCameraScreen.kt:56-154`

---

# Page: Camera2 Samples

# Camera2 Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt](app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt)
- [app/src/main/res/values/strings.xml](app/src/main/res/values/strings.xml)

</details>



The Camera2 samples suite provides direct, low-level access to Android camera hardware through the `CameraManager`, `CameraDevice`, `CameraCaptureSession`, and `CaptureRequest` APIs [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24-33](). Unlike CameraX, which abstracts lifecycle and threading complexity, Camera2 samples expose granular control over pipeline setup, capture templates, hardware buffers, and vendor extensions. 

The catalog hosts ten dedicated Camera2 modules, ranging from basic still capture (`camera2-takeaphoto`) to advanced RAW/DNG processing (`camera2-rawcapture`), high-speed slow motion, HDR video, and manual sensor controls [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24-55, app/src/main/res/values/strings.xml:52-73]().

```mermaid
graph TD
    subgraph "Catalog Domain Space"
        Catalog[SampleCatalog.kt] --> C2Photo[Camera2TakeAPhotoScreen]
        Catalog --> C2Video[Camera2TakeAVideoScreen]
        Catalog --> C2Slow[Camera2SlowMotionScreen]
        Catalog --> C2Ext[Camera2ExtensionsScreen]
        Catalog --> C2Man[Camera2ManualControlsScreen]
    end

    subgraph "Low-Level Camera2 API Space"
        C2Photo --> ImgReader[ImageReader JPEG/RAW]
        C2Video --> Rec[MediaRecorder / TEMPLATE_RECORD]
        C2Slow --> HighSpeed[CameraCaptureSession.createConstrainedHighSpeedCaptureSession]
        C2Ext --> ExtSession[CameraExtensionSession]
        C2Man --> ReqBuilder[CaptureRequest.Builder SENSOR_EXPOSURE_TIME / SENSOR_SENSITIVITY]
    end
```
Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24-33](), [app/src/main/res/values/strings.xml:52-73]()

---

## 6.1. Camera2 Photo Capture (TakeAPhoto, RawCapture)

The still-capture modules (`camera2-takeaphoto` and `camera2-rawcapture`) demonstrate how to configure `ImageReader` surfaces alongside preview outputs to capture compressed JPEGs or uncompressed DNG sensor data [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:29-31, app/src/main/res/values/strings.xml:52-53,68-69](). These samples manage capture session lifecycles, trigger auto-focus/auto-exposure convergence locks, and serialize raw Bayer patterns or encoded bitmaps via `MediaStoreSaver`.

For detailed implementation specifics, capture session configurations, and the RAW DNG editor pipeline, see [Camera2 Photo Capture (TakeAPhoto, RawCapture)](#6.1).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:29-31](), [app/src/main/res/values/strings.xml:52-53,68-69]()

---

## 6.2. Camera2 Video Recording

Video modules (`camera2-takeavideo` and `camera2-hdrvideo`) utilize `MediaRecorder` or `MediaCodec` integrated with `CameraCaptureSession` using `TEMPLATE_RECORD` capture requests [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:25,32, app/src/main/res/values/strings.xml:54-55,72-73](). They handle surface creation for video encoding, dynamic range profile configurations (`DynamicRangeProfiles`), orientation hints, and file finalization through `MediaStore`.

For detailed architecture on recording pipelines, multi-stream setups, and HDR profiles, see [Camera2 Video Recording](#6.2).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:25,32](), [app/src/main/res/values/strings.xml:54-55,72-73]()

---

## 6.3. Camera2 Slow Motion (High-Speed Capture)

The `camera2-slowmotion` sample demonstrates high-speed video recording by leveraging constrained high-speed capture sessions (`CameraCaptureSession.createConstrainedHighSpeedCaptureSession`) [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:30, app/src/main/res/values/strings.xml:58-59](). It queries supported high-speed FPS ranges from camera characteristics, configures fixed frame-rate batches, and synchronizes `MediaRecorder` capture rates.

For detailed explanation of constrained high-speed session setup and stream combinations, see [Camera2 Slow Motion (High-Speed Capture)](#6.3).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:30](), [app/src/main/res/values/strings.xml:58-59]()

---

## 6.4. Camera2 Extensions and Manual Controls

The `camera2-extensions` and `camera2-manualcontrols` modules expose advanced device-specific vendor features and hardware parameters [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24,27, app/src/main/res/values/strings.xml:56-57,64-65](). `Camera2ExtensionsScreen` interacts with `CameraExtensionSession` for vendor-backed HDR, Night, and Bokeh effects, while `Camera2ManualControlsScreen` allows direct manipulation of `SENSOR_EXPOSURE_TIME`, `SENSOR_SENSITIVITY` (ISO), and lens focus distance via `CaptureRequest` keys.

For detailed usage of extension sessions and manual sensor override configurations, see [Camera2 Extensions and Manual Controls](#6.4).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:24,27](), [app/src/main/res/values/strings.xml:56-57,64-65]()

---

## 6.5. Camera2 Viewfinder, Zoom and Torch Samples

This group includes `camera2-hdrviewfinder`, `camera2-zoomandtorch`, and `camera2-qrscanner` [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:26,28,33, app/src/main/res/values/strings.xml:60-63,66-67](). They demonstrate real-time frame processing pipelines without RenderScript, hardware-accelerated zoom scaling through `SCALER_CROP_REGION`, torch flash control via `FLASH_MODE`, and ML Kit barcode integration on `ImageReader` analysis streams.

For detailed analysis pipelines, zoom scaling calculations, and torch state management, see [Camera2 Viewfinder, Zoom and Torch Samples](#6.5).

Sources: [app/src/main/java/com/android/camera/catalog/domain/SampleCatalog.kt:26,28,33](), [app/src/main/res/values/strings.xml:60-63,66-67]()

---

# Page: Camera2 Photo Capture (TakeAPhoto, RawCapture)

# Camera2 Photo Capture (TakeAPhoto, RawCapture)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle.properties](gradle.properties)
- [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt](samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt)
- [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureScreen.kt](samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureScreen.kt)
- [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureUiState.kt](samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureUiState.kt)
- [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureViewModel.kt](samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureViewModel.kt)
- [samples/camera2-rawcapture/src/main/res/values/strings.xml](samples/camera2-rawcapture/src/main/res/values/strings.xml)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoUiState.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoUiState.kt)
- [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt](samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt)
- [samples/camera2-takeaphoto/src/main/res/values/strings.xml](samples/camera2-takeaphoto/src/main/res/values/strings.xml)
- [samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt](samples/camerax-takeaphoto/src/main/java/com/android/camerax/takeaphoto/CameraXTakeAPhotoScreen.kt)

</details>



## Purpose and Scope

This page details the implementation of Camera2 still-capture samples within the catalog: `camera2-takeaphoto` and `camera2-rawcapture`. These samples demonstrate low-level camera control using the Android Camera2 API, including capture session configuration, custom `ImageReader` pipelines for JPEG and RAW (`RAW_SENSOR`) formats, synchronization of metadata with `DngCreator`, and custom UI state management. Both samples inherit shared open/close/transform plumbing from `BaseCamera2Controller` located in `:core-camera`.

Sources: [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:56-65](), [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt:80-95]()

---

## Architectural Foundation (`BaseCamera2Controller`)

Rather than writing boilerplate `CameraManager.openCamera` state callbacks and background thread management for every sample, Camera2 modules extend `BaseCamera2Controller`. This shared base class handles camera device opening, surface texture transformations, focus triggers, and background handler threading (`backgroundHandler`). 

Concrete subclasses override `onCameraPrepared()` to instantiate format-specific `ImageReader` instances and `onCameraOpened()` to configure capture sessions.

Sources: [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:61-99](), [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt:88-171]()

---

## TakeAPhoto Implementation (`camera2-takeaphoto`)

The `camera2-takeaphoto` sample implements standard JPEG still capture. It configures an `ImageReader` with `ImageFormat.JPEG` at 1920x1080 resolution and manages the transition between a repeating preview request (`CameraDevice.TEMPLATE_PREVIEW`) and a one-shot capture request (`CameraDevice.TEMPLATE_STILL_CAPTURE`).

### Key Classes and Data Flow

```mermaid
graph TD
    UI["Camera2TakeAPhotoScreen"] -->|observes| VM["Camera2TakeAPhotoViewModel"]
    UI -->|renders| Prev["Camera2Preview"]
    Prev -->|uses| Ctrl["Camera2TakeAPhotoController"]
    Ctrl -->|extends| Base["BaseCamera2Controller"]
    Ctrl -->|creates| Reader["ImageReader<br>(ImageFormat.JPEG)"]
    Ctrl -->|requests| Dev["CameraDevice<br>(TEMPLATE_STILL_CAPTURE)"]
    Dev -->|captures| Reader
    Reader -->|callback| Callback["onPhotoCaptured<br>(Image, orientation)"]
    Callback -->|passes to| VM
    VM -->|decodes via| Util["MediaStoreSaver / toBitmap"]
    VM -->|emits| State["Camera2TakeAPhotoUiState.PhotoCaptured"]
```

Sources: [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:61-172](), [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:37-121](), [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoScreen.kt:50-95]()

### Capture Sequence and Lifecycle

When the user triggers a photo via `ShutterButton`, `Camera2TakeAPhotoController.takePicture()` executes the following steps:
1. Creates a `CameraDevice.TEMPLATE_STILL_CAPTURE` request targeting the JPEG `ImageReader` surface.
2. Stops the repeating preview request using `CameraCaptureSession.stopRepeating()`.
3. Submits a single capture request with `CameraCaptureSession.capture()`.
4. Upon capture completion, resets autofocus triggers and resumes the repeating preview stream via `resetFocusAndResumePreview()`.

Sources: [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoController.kt:116-166]()

---

## RawCapture Implementation (`camera2-rawcapture`)

The `camera2-rawcapture` sample demonstrates advanced sensor-level capture by acquiring uncompressed `RAW_SENSOR` data and serializing it into Adobe DNG format using `DngCreator`.

### RAW Capability Evaluation and ImageReader Pipeline

During `onCameraPrepared()`, the controller inspects camera characteristics for `CameraMetadata.REQUEST_AVAILABLE_CAPABILITIES_RAW`. If unsupported, it notifies the UI to display `Camera2RawCaptureUiState.Unsupported`.

```mermaid
graph TD
    Chars["CameraCharacteristics"] -->|checks| Cap["REQUEST_AVAILABLE_CAPABILITIES_RAW"]
    Cap -->|supported| Eval["evaluateSensorCapabilities()"]
    Eval -->|sizes| Mode["RawSensorMode<br>(PIXEL_BIN vs FULL_SENSOR)"]
    Mode -->|instantiates| RawReader["ImageReader<br>(ImageFormat.RAW_SENSOR)"]
    RawReader -->|onImageAvailable| PendingImg["pendingImage = acquireNextImage()"]
    Result["TotalCaptureResult"] -->|onCaptureCompleted| PendingRes["pendingResult = result"]
    PendingImg --> Check{"Both Ready?"}
    PendingRes --> Check
    Check -->|yes| Dng["DngCreator.writeImage()"]
    Dng -->|saves| File["MediaStore / DNG File"]
```

Sources: [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt:110-155]()

### Synchronizing `Image` and `TotalCaptureResult`

`DngCreator` requires both the RAW `Image` object from the `ImageReader` callback and the `TotalCaptureResult` from the capture callback. Because these arrive asynchronously on background threads, `Camera2RawCaptureController` holds pending references (`pendingImage` and `pendingResult`) and invokes `tryWriteDng()` only when both references are non-null.

Sources: [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt:105-108]()

### Sensor Resolution Modes

Users can toggle between standard pixel-binned mode (`RawSensorMode.PIXEL_BIN`) and native sensor resolution (`RawSensorMode.FULL_SENSOR`) via the `SettingsOverlay` dropdown in `Camera2RawCaptureScreen`. The controller dynamically re-instantiates the `RAW_SENSOR` `ImageReader` with the active `Size`.

Sources: [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureController.kt:139-174](), [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureScreen.kt:147-179]()

---

## Summary of UI States and ViewModels

Both camera samples separate camera control logic from UI state emission using Hilt-injected ViewModels and Kotlin `StateFlow`:

| Sample Module | ViewModel Class | UI States (`UiState`) | Key Actions |
|---------------|-----------------|----------------------|-------------|
| `camera2-takeaphoto` | `Camera2TakeAPhotoViewModel` | `Initial`, `Capturing`, `PhotoCaptured`, `Error` | `processImage`, `saveAndFinish`, `swapCamera` |
| `camera2-rawcapture` | `Camera2RawCaptureViewModel` | `Initial`, `Previewing`, `Editing`, `Unsupported`, `Error` | `selectMode`, `onDngSaved`, `backToCamera` |

Sources: [samples/camera2-takeaphoto/src/main/java/com/android/camera2/takeaphoto/Camera2TakeAPhotoViewModel.kt:37-121](), [samples/camera2-rawcapture/src/main/java/com/android/camera2/rawcapture/Camera2RawCaptureViewModel.kt:27-106]()

---

# Page: Camera2 Video Recording

# Camera2 Video Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/main/AndroidManifest.xml](app/src/main/AndroidManifest.xml)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt)
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt](samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt)
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideoController.kt](samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideoController.kt)
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt](samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt)
- [samples/camera2-takeavideo/consumer-rules.pro](samples/camera2-takeavideo/consumer-rules.pro)
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt](samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt)
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoScreen.kt](samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoScreen.kt)
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoUiState.kt](samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoUiState.kt)
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoViewModel.kt](samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoViewModel.kt)
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/CameraVideoConfig.kt](samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/CameraVideoConfig.kt)

</details>



## Purpose and Scope

This document details the MediaRecorder-driven video recording architecture implemented in the `camera2-takeavideo` and `camera2-hdrvideo` sample modules. These samples demonstrate how to use the low-level Android Camera2 API to record standard and 10-bit HDR video streams. Key topics covered include `CameraDevice.TEMPLATE_RECORD` capture sessions, `MediaRecorder` configuration (codecs, bitrates, frame rates), device orientation hint calculations, MediaStore finalization via `MediaStoreSaver`, and 10-bit HDR dynamic range profile scanning using `REQUEST_AVAILABLE_DYNAMIC_RANGE_PROFILES`.

Sources:
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt]()
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideoController.kt]()

---

## Architecture and Data Flow

Both recording samples follow the repository-wide Unidirectional Data Flow (UDF) triad architecture (`UiState`, `ViewModel`, `Controller`, `Screen`) layered on top of the shared core infrastructure in `:core-camera` and `:core-ui`.

```mermaid
graph TD
    subgraph "UDF_Triad_Architecture"
        Screen["Camera2TakeAVideoScreen<br>(Composes Camera2Preview)"]
        ViewModel["Camera2TakeAVideoViewModel<br>(HiltViewModel)"]
        UiState["Camera2TakeAVideoUiState<br>(Initial / Previewing / Recording / VideoCaptured / Error)"]
        Controller["Camera2TakeAVideoController<br>(Extends BaseCamera2Controller)"]
        Saver["MediaStoreSaver<br>(PendingVideo / MediaStore Finalization)"]

        Screen -->|Observes| UiState
        Screen -->|Dispatches Events| ViewModel
        ViewModel -->|Updates State| UiState
        Screen -->|Instantiates via remember| Controller
        Controller -->|Writes via MediaRecorder| Saver
    end
```

Sources:
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoScreen.kt:54-119]()
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoViewModel.kt:32-139]()
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt:67-74]()

### The Viewfinder Persistence Rule
In both `Camera2TakeAVideoScreen` and `Camera2HdrVideo`, state transitions from `Previewing` to `Recording` and subsequently to `VideoCaptured` share a single `CapturingContent` call site. Separating these states into distinct branches would cause Compose to dispose and recreate the camera controller when recording starts, immediately terminating the active `MediaRecorder` session.

Sources:
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoScreen.kt:67-118]()
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt:71-120]()

---

## `camera2-takeavideo` Implementation Details

The `Camera2TakeAVideoController` class extends `BaseCamera2Controller` and handles the lifecycle of both the preview capture session and the `MediaRecorder` instance.

```mermaid
sequenceDiagram
    participant User
    participant Screen as Camera2TakeAVideoScreen
    participant Ctrl as Camera2TakeAVideoController
    participant Recorder as MediaRecorder
    participant Store as MediaStoreSaver

    User->>Screen: Tap Record Button
    Screen->>Ctrl: startRecording()
    Ctrl->>Ctrl: setupMediaRecorder()
    Ctrl->>Store: newPendingVideo(context)
    Ctrl->>Recorder: prepare() & start()
    Ctrl->>Ctrl: createCaptureSession(TEMPLATE_RECORD)
    
    User->>Screen: Tap Stop Recording
    Screen->>Ctrl: stopRecording()
    Ctrl->>Recorder: stop() & release()
    Ctrl->>Store: Finalize PendingVideo to MediaStore
    Ctrl-->>Screen: onVideoCaptured(Uri)
```

Sources:
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt:67-189]()

### `MediaRecorder` and Orientation Configuration
When a recording session begins, `setupMediaRecorder()` calculates the correct video orientation hint by combining the sensor's static orientation (`CameraCharacteristics.SENSOR_ORIENTATION`) with the current display rotation, accounting for front-facing lens mirroring.

```kotlin
val sensorRotation = currentCharacteristics?.get(CameraCharacteristics.SENSOR_ORIENTATION) ?: 0
val rotationDegrees = when (currentDisplayRotation) {
    Surface.ROTATION_0 -> 0
    Surface.ROTATION_90 -> 90
    Surface.ROTATION_180 -> 180
    Surface.ROTATION_270 -> 270
    else -> 0
}
val sign = if (isFrontCamera) -1 else 1
val orientationHint = (sensorRotation - rotationDegrees * sign + 360) % 360
```

Sources:
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/Camera2TakeAVideoController.kt:131-145]()

### Configurable Encoding Parameters
`CameraVideoConfig` controls target resolution, frame rate, video codec (HEVC, H.264, AV1), and dynamic range parameters.

```kotlin
data class CameraVideoConfig(
    val cameraId: String = "",
    val size: Size = Size(1920, 1080),
    val fps: Int = 30,
    val useMediaRecorder: Boolean = false,
    val dynamicRange: Long = 1L, // Default Standard
    val colorSpace: Long = -1L, // Default Unspecified
    val videoCodec: Int = 1, // Default H264
)
```

Sources:
- [samples/camera2-takeavideo/src/main/java/com/android/camera2/takeavideo/CameraVideoConfig.kt:20-28]()

---

## `camera2-hdrvideo` Implementation Details

`Camera2HdrVideoController` adds support for 10-bit HDR video recording (back camera only) by querying available dynamic range profiles introduced in API level 33 (`TIRAMISU`).

### Dynamic Range Profile Scanning
During `onCameraPrepared`, the controller queries `CameraCharacteristics.REQUEST_AVAILABLE_DYNAMIC_RANGE_PROFILES` to discover advertised HDR profiles (`HLG10`, `HDR10`, `HDR10_PLUS`, `DOLBY_VISION`).

```kotlin
@RequiresApi(Build.VERSION_CODES.TIRAMISU)
private fun scanProfiles(characteristics: CameraCharacteristics) {
    val supported = characteristics
        .get(CameraCharacteristics.REQUEST_AVAILABLE_DYNAMIC_RANGE_PROFILES)
        ?.supportedProfiles
        ?: emptySet()
    val hdrRanges = HdrDynamicRange.entries.filter { it.isHdr && it.profile in supported }
    isSupported = hdrRanges.isNotEmpty()
    if (!userPicked) {
        selectedRange = hdrRanges.firstOrNull() ?: HdrDynamicRange.SDR
    }
    onRangesScanned(listOf(HdrDynamicRange.SDR) + hdrRanges)
}
```

Sources:
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideoController.kt:111-124]()

### Output Configuration Tagging
Both the preview surface and the `MediaRecorder` input surface must be tagged with the selected dynamic range profile via `OutputConfiguration.setDynamicRangeProfile()` before session creation.

```kotlin
override fun configureOutput(
    output: OutputConfiguration,
    surface: Surface,
) {
    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
        output.setDynamicRangeProfile(selectedRange.profile)
    }
}
```

Sources:
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideoController.kt:126-134]()

---

# Page: Camera2 Slow Motion (High-Speed Capture)

# Camera2 Slow Motion (High-Speed Capture)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt](core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt)
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt](samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt)
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt](samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt)
- [samples/camera2-slowmotion/src/main/res/values/strings.xml](samples/camera2-slowmotion/src/main/res/values/strings.xml)
- [samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt](samples/camerax-ultrahdr/src/main/java/com/android/camerax/ultrahdr/CameraXUltraHdrViewer.kt)

</details>



## Purpose and Scope

The `camera2-slowmotion` sample demonstrates how to implement high-speed (slow-motion) video recording using the Android Camera2 API [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:80-89](). It utilizes `CameraConstrainedHighSpeedCaptureSession` to record video streams at elevated frame rates (such as 120 fps or 240 fps) [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:100](), which `MediaRecorder` then encodes for standard playback (e.g., 30 fps) to produce a slow-motion effect. 

This document covers the Compose UI integration, `Camera2SlowMotionController` subclassing of `BaseCamera2Controller`, high-speed configuration matching via `StreamConfigurationMap` [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:112-167](), and constrained high-speed capture session management.

---

## 1. Architecture Overview & Controller Integration

The sample follows the project's standard UDF and Controller architecture. `Camera2SlowMotionScreen` hosts the Jetpack Compose UI, observing state from `Camera2SlowMotionViewModel` while delegating low-level camera operations to `Camera2SlowMotionController` [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt:55-165]().

`Camera2SlowMotionController` extends `BaseCamera2Controller`, inheriting background thread plumbing, camera opening logic, and viewfinder transformations, but overrides the session creation and request paths to support high-speed constraints [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:91-97]().

```mermaid
graph TD
    UI["Camera2SlowMotionScreen"] -->|observes| VM["Camera2SlowMotionViewModel"]
    VM -->|drives state| UI
    UI -->|invokes actions| Ctrl["Camera2SlowMotionController"]
    Ctrl -->|extends| BaseCtrl["BaseCamera2Controller"]
    BaseCtrl -->|manages| BH["HandlerThread (CameraBackground)"]
    Ctrl -->|configures| Session["CameraConstrainedHighSpeedCaptureSession"]
    Session -->|records via| MR["MediaRecorder"]

    subgraph "Code Entity Space"
        UI
        VM
        Ctrl
        BaseCtrl
        Session
        MR
    end
```
Sources: [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt:55-165](), [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:59-111](), [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:67-98]()

---

## 2. High-Speed Stream Configuration & FPS Selection

When the camera prepares, `Camera2SlowMotionController` queries the device's `CameraCharacteristics` via `SCALER_STREAM_CONFIGURATION_MAP` to determine if high-speed video recording is supported [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:112-136]().

### Configuration Selection Logic

```mermaid
flowchart TD
    Start["onCameraPrepared()"] --> GetMap["Get SCALER_STREAM_CONFIGURATION_MAP"]
    GetMap --> CheckSizes["Query highSpeedVideoSizes"]
    CheckSizes -->|Empty| MarkUnsupported["isSupported = false<br>Trigger onUnsupported()"]
    CheckSizes -->|Valid| FindRanges["Filter highSpeedVideoFpsRanges<br>where upper == lower"]
    FindRanges -->|None| MarkUnsupported
    FindRanges -->|Found| MatchSize["Select PREFERRED_SIZE (1080p)<br>or largest supported size"]
    MatchSize --> SetConfig["Store highSpeedSize & highSpeedFpsRange"]

    subgraph "Code Entity Space"
        Start
        GetMap
        CheckSizes
        FindRanges
        MatchSize
        SetConfig
    end
```
Sources: [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:112-167]()

The controller searches for fixed high-speed FPS ranges where `upper == lower` (e.g., 120/120 or 240/240 fps) [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:143-151](). It prioritizes `1920x1080` (`PREFERRED_SIZE`), falling back to the largest supported size for that range [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:53-53](), [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:160-164]().

Sources: [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:112-167]()

---

## 3. Session Creation & Repeating Burst

Unlike standard camera capture sessions (`CameraCaptureSession`), high-speed recording requires a `CameraConstrainedHighSpeedCaptureSession`. This specialized session governs batch capture requests.

Key implementation details in `Camera2SlowMotionController`:
- **Output Configuration**: Surfaces for both the preview viewfinder and `MediaRecorder` are wrapped in `OutputConfiguration` and passed to a `SessionConfiguration` [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:30-31]().
- **Repeating Burst**: High-speed sessions do not support standard repeating requests (`setRepeatingRequest`). Instead, they require `setRepeatingBurst()`, supplying pre-allocated lists of high-speed request builders generated by `createHighSpeedRequestList()`.

Sources: [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:80-111](), [core-camera/src/main/java/com/android/camera/core/camera2/BaseCamera2Controller.kt:24-31]()

---

## 4. UI Integration & Recording Workflow

The user interface displays a live FPS badge reflecting the active high-speed range and a record button that toggles recording state [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt:138-164]().

- **Unsupported Handling**: If the device lacks constrained high-speed capabilities, `onUnsupported` fires, and `UnsupportedView` is presented [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt:73-77](), [samples/camera2-slowmotion/src/main/res/values/strings.xml:6-6]().
- **Media Finalization**: Captured video is saved via `MediaStoreSaver`, and upon completion, a video preview player is displayed [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt:92-97](), [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionController.kt:45-45]().

Sources: [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt:55-165](), [samples/camera2-slowmotion/src/main/res/values/strings.xml:1-7]()

---

# Page: Camera2 Extensions and Manual Controls

# Camera2 Extensions and Manual Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core-camera/build.gradle.kts](core-camera/build.gradle.kts)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt)
- [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/ExtensionLabels.kt](samples/camera2-extensions/src/main/java/com/android/camera2/extensions/ExtensionLabels.kt)
- [samples/camera2-extensions/src/main/res/values/strings.xml](samples/camera2-extensions/src/main/res/values/strings.xml)
- [samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt](samples/camera2-hdrvideo/src/main/java/com/android/camera2/hdrvideo/Camera2HdrVideo.kt)
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt](samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt)
- [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt](samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt)
- [samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt](samples/camera2-slowmotion/src/main/java/com/android/camera2/slowmotion/Camera2SlowMotionScreen.kt)

</details>



## Purpose and Scope
This section details how low-level Camera2 samples implement vendor-optimized camera extensions (`camera2-extensions`) and fine-grained hardware parameter overrides (`camera2-manualcontrols`). Both samples build upon the shared `BaseCamera2Controller` plumbing in `:core-camera` but diverge into specialized session configurations and capture request management to unlock hardware capabilities beyond standard auto-exposure and auto-focus pipelines.

---

## 1. Architecture and Controller Abstractions

Both the extensions and manual controls samples utilize the standard Jetpack Compose UDF triad (UiState / ViewModel / Controller / Screen) and subclass `BaseCamera2Controller` to handle background handler threads, camera device opening, surface texture transformations, and lifecycle teardown.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Compose Screen"]
        VM["ViewModel State Management"]
        Ctrl["Controller Hardware Plumbing"]
    end

    subgraph "Code Entity Space"
        Camera2ExtensionsScreen["Camera2ExtensionsScreen.kt"] --> Camera2ExtensionsViewModel["Camera2ExtensionsViewModel.kt"]
        Camera2ExtensionsViewModel --> Camera2ExtensionsController["Camera2ExtensionsController.kt"]
        Camera2ExtensionsController --> BaseCamera2Controller["BaseCamera2Controller.kt"]

        Camera2ManualControlsScreen["Camera2ManualControlsScreen.kt"] --> Camera2ManualControlsViewModel["Camera2ManualControlsViewModel.kt"]
        Camera2ManualControlsViewModel --> Camera2ManualControlsController["Camera2ManualControlsController.kt"]
        Camera2ManualControlsController --> BaseCamera2Controller
    end
```

Sources:
[samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt:37-79]()
[samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt:71-81]()

---

## 2. Camera2 Vendor Extensions (`camera2-extensions`)

The `camera2-extensions` sample demonstrates how to bypass standard capture sessions to use framework-level vendor extensions (HDR, Night, Bokeh, Face Retouch, and Auto) introduced in Android 12 (API 31).

### Extension Characteristics and Querying
During `onCameraPrepared`, the controller inspects camera characteristics using `CameraManager.getCameraExtensionCharacteristics(cameraId)` to verify support, retrieve supported extension types, and pick valid still-capture sizes [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt:93-140]().

```mermaid
graph TD
    subgraph "Extension Setup Flow"
        Prep["onCameraPrepared()"] --> GetExt["getCameraExtensionCharacteristics()"]
        GetExt --> CheckSupported["supportedExtensions.isNotEmpty()"]
        CheckSupported --> |"True"| InitReader["ImageReader.newInstance()"]
        CheckSupported --> |"False"| MarkUnsupported["onUnsupported()"]
    end
```

Sources:
[samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt:93-140]()
[samples/camera2-extensions/src/main/java/com/android/camera2/extensions/ExtensionLabels.kt:30-47]()

### Session Configuration with `ExtensionSessionConfiguration`
Instead of standard `CameraCaptureSession`, extensions require an `ExtensionSessionConfiguration` passing preview surfaces and an `ImageReader` surface to an `ExtensionSessionConfiguration` bound with an extension executor [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt:154-171]().

Sources:
[samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsController.kt:154-171]()

---

## 3. Camera2 Manual Sensor Controls (`camera2-manualcontrols`)

The `camera2-manualcontrols` sample allows direct manipulation of sensor sensitivity (ISO), exposure duration, and lens focus distance.

### Device Capability Discovery
The controller checks for `CameraMetadata.REQUEST_AVAILABLE_CAPABILITIES_MANUAL_SENSOR` in `onCameraPrepared` and extracts ranges for sensitivity, exposure time, and minimum focus distance (diopters) [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt:95-124]().

```mermaid
graph TD
    subgraph "Manual Sensor Pipeline"
        Caps["CameraCharacteristics"] --> CheckCap["REQUEST_AVAILABLE_CAPABILITIES_MANUAL_SENSOR"]
        CheckCap --> GetRanges["SENSOR_INFO_SENSITIVITY_RANGE & SENSOR_INFO_EXPOSURE_TIME_RANGE"]
        GetRanges --> ApplyReq["applyRepeating() with SENSOR_SENSITIVITY & SENSOR_EXPOSURE_TIME"]
    end
```

Sources:
[samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt:95-124]()

### Repeating Request Configuration
When manual mode is enabled via the UI toggle, `applyRepeating()` disables auto-exposure (`CONTROL_AE_MODE_OFF`) and auto-focus (`CONTROL_AF_MODE_OFF`), explicitly attaching `CaptureRequest.SENSOR_SENSITIVITY`, `CaptureRequest.SENSOR_EXPOSURE_TIME`, and `CaptureRequest.LENS_FOCUS_DISTANCE` [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt:144-167]().

Sources:
[samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsController.kt:144-167]()

---

## 4. UI State and Jetpack Compose Integration

Both sample UIs leverage `CameraSampleScaffold` with `CameraApi.CAMERA2` badges and present overlay panels (dropdown selectors for extensions, sliders for manual adjustments) [samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt:56-115]() [samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt:57-88]().

Sources:
[samples/camera2-extensions/src/main/java/com/android/camera2/extensions/Camera2ExtensionsScreen.kt:56-115]()
[samples/camera2-manualcontrols/src/main/java/com/android/camera2/manualcontrols/Camera2ManualControlsScreen.kt:57-88]()

---

# Page: Camera2 Viewfinder, Zoom and Torch Samples

# Camera2 Viewfinder, Zoom and Torch Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderScreen.kt](samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderScreen.kt)
- [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderUiState.kt](samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderUiState.kt)
- [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt](samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt)
- [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchController.kt](samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchController.kt)
- [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchScreen.kt](samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchScreen.kt)

</details>



This page covers section 6.5 of the Android Camera Samples Catalog, detailing three representative Camera2 samples: `camera2-hdrviewfinder` (featuring a RenderScript-free HDR/processing viewfinder pipeline), `camera2-qrscanner` (barcode scanning via ImageReader and ML Kit), and `camera2-zoomandtorch` (optical/digital zoom ratio control and torch mode management via `CaptureRequest` keys).

---

## 1. Camera2 HDR Viewfinder (`camera2-hdrviewfinder`)

The `camera2-hdrviewfinder` sample demonstrates a custom, RenderScript-free processing pipeline for live camera frames. Historically, high-dynamic-range (HDR) or custom per-pixel processing viewfinders relied on RenderScript. Because RenderScript has been deprecated and removed in modern Android versions, this sample modernizes the concept by performing per-pixel transformations on CPU / bitmap buffers, allowing real-time video stream manipulation.

### Implementation and Data Flow
- **Controller**: `Camera2HdrViewfinderController` manages the camera lifecycle, opening sessions, and streaming raw frame buffers into processable targets.
- **UI State**: `Camera2HdrViewfinderUiState` tracks loading, error states, and the active `ProcessingMode` [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderUiState.kt:41-51] (`NORMAL`, `INVERT`, `THRESHOLD`, and `POSTERIZE`) [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderUiState.kt:25-39].
- **Screen**: `Camera2HdrViewfinderScreen` sets up the `CameraSampleScaffold` with `CameraApi.CAMERA2` and `CameraPermissions.PHOTO` [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderScreen.kt:56-84].

```mermaid
title "Camera2 HDR Viewfinder Pipeline"
graph TD
    subgraph "Code Entity Space"
        A[Camera2HdrViewfinderScreen.kt] -->|observes| B[Camera2HdrViewfinderViewModel.kt]
        B -->|emits| C[Camera2HdrViewfinderUiState.kt]
        A -->|instantiates| D[Camera2HdrViewfinderController]
        D -->|streams frames| E[ProcessingMode Transforms]
        E -->|renders bitmap| F[Compose Image Composable]
    end
    subgraph "Natural Language Space"
        N1[Lifecycle Observer & Permissions] --> N2[Camera2 Device Open]
        N2 --> N3[Per-Pixel CPU Transformation]
        N3 --> N4[Real-time Compose Bitmap Render]
    end
    D -.-> N2
    E -.-> N3
    F -.-> N4

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

> **Sources:**
> - [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderScreen.kt:56-162]()
> - [samples/camera2-hdrviewfinder/src/main/java/com/android/camera2/hdrviewfinder/Camera2HdrViewfinderUiState.kt:25-51]()

---

## 2. Camera2 QR Scanner (`camera2-qrscanner`)

The `camera2-qrscanner` sample provides an on-device barcode and QR scanning implementation using Camera2 combined with ML Kit's `BarcodeScanning` client [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt:61-85].

### Implementation Details
- **Dual Target Configuration**: `Camera2QrScannerController` extends `BaseCamera2Controller` and sets up both a preview surface and a `YUV_420_888` `ImageReader` target [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt:69-95].
- **Frame Drop / Throttling**: To prevent frame queue blockage and lag, the analysis loop guards execution using a `processing` boolean flag [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt:81-82]. If a frame is actively being processed by ML Kit, incoming frames from `acquireLatestImage()` are closed immediately [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt:109-115].
- **Characteristics Resolution**: It queries `CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP` to select an optimal analysis size capped at or below 1080p (`1920x1080`) [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt:98-106].

```mermaid
title "Camera2 QR Scanner Data Flow"
graph TD
    subgraph "Code Entity Space"
        CC[BaseCamera2Controller] --> CSC[Camera2QrScannerController]
        CSC -->|ImageFormat.YUV_420_888| IR[ImageReader]
        IR -->|acquireLatestImage| AN[analyze method]
        AN -->|InputImage.fromMediaImage| ML[BarcodeScanning Client]
        ML -->|onBarcodes callback| UI[UI Layer / Scanner Overlay]
    end
    subgraph "Natural Language Space"
        N1[Camera Frame Capture] --> N2[Throttled YUV Extraction]
        N2 --> N3[ML Kit Barcode Detection]
        N3 --> N4[UI Result Dispatch]
    end
    CSC -.-> N1
    AN -.-> N2
    ML -.-> N3
    UI -.-> N4

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

> **Sources:**
> - [samples/camera2-qrscanner/src/main/java/com/android/camera2/qrscanner/Camera2QrScannerController.kt:43-175]()

---

## 3. Camera2 Zoom and Torch Control (`camera2-zoomandtorch`)

The `camera2-zoomandtorch` sample demonstrates hardware-level control over zoom ratios and torch states using Camera2 `CaptureRequest` keys.

### Key Mechanisms
- **Zoom Ratio**: Leverages `CaptureRequest.CONTROL_ZOOM_RATIO` on API 30+ devices, bounded by the range retrieved from `CameraCharacteristics.CONTROL_ZOOM_RATIO_RANGE` [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchController.kt:74-86, 121-123].
- **Torch Control**: Toggles `CaptureRequest.FLASH_MODE` between `CaptureRequest.FLASH_MODE_TORCH` and `CaptureRequest.FLASH_MODE_OFF` on the active repeating preview request [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchController.kt:125-132].
- **Controller Plumbing**: `Camera2ZoomAndTorchController` re-issues the repeating request whenever `setZoom()` or `setTorch()` is called from the UI layer [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchController.kt:111-151].

```mermaid
title "Zoom and Torch CaptureRequest Pipeline"
graph TD
    subgraph "Code Entity Space"
        VM[Camera2ZoomAndTorchViewModel] -->|setZoom / setTorch| CTRL[Camera2ZoomAndTorchController]
        CTRL -->|applyRepeating| BUMP[CaptureRequest.Builder]
        BUMP -->|CONTROL_ZOOM_RATIO & FLASH_MODE_TORCH| REQ[CaptureRequest]
        REQ -->|setRepeatingRequest| SES[CameraCaptureSession]
    end
    subgraph "Natural Language Space"
        N1[User UI Interaction] --> N2[Controller State Update]
        N2 --> N3[Re-issue Capture Request]
        N3 --> N4[Hardware Zoom & Flash Adjustment]
    end
    CTRL -.-> N2
    REQ -.-> N3
    SES -.-> N4

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

> **Sources:**
> - [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchController.kt:60-151]()
> - [samples/camera2-zoomandtorch/src/main/java/com/android/camera2/zoomandtorch/Camera2ZoomAndTorchScreen.kt:87-157]()

---

# Page: Build Configuration and CI

# Build Configuration and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/CreateSampleTask.kt](buildSrc/src/main/kotlin/CreateSampleTask.kt)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [samples/camera2-takeaphoto/build.gradle.kts](samples/camera2-takeaphoto/build.gradle.kts)

</details>



This page provides an overview of the build configuration, dependency management, code generation tools, and continuous integration pipeline for the Android Camera Samples Catalog repository. The project utilizes a modern Gradle setup with Kotlin DSL, a centralized version catalog (`libs.versions.toml`), Spotless code formatting, a custom code generator (`createSample`), and GitHub Actions for CI validation.

For detailed technical breakdowns, refer to the child pages:
- [Gradle Modules and Version Catalog](#7.1)
- [createSample Code Generator](#7.2)
- [Continuous Integration](#7.3)

---

## Gradle Build System and Version Catalog

The repository uses Gradle with Kotlin DSL (`build.gradle.kts`) across all modules. Dependency versions are centrally managed via `gradle/libs.versions.toml` [gradle/libs.versions.toml:1-84](), ensuring version consistency for AndroidX libraries, Jetpack Compose BOM, Hilt, KSP, and Kotlin components. 

All subprojects apply the `com.diffplug.spotless` plugin [build.gradle.kts:53]() configured with `ktlint` to enforce consistent code formatting and copyright headers [build.gradle.kts:58-60]().

```mermaid
error: no colors allowed in diagrams!
```
```mermaid
flowchart TD
    subgraph "VersionCatalogAndModules"
        toml["gradle/libs.versions.toml"]
        rootBuild["build.gradle.kts"]
        settings["settings.gradle.kts"]
        appMod[":app"]
        coreMods[":core-camera, :core-ui, :core-theme"]
        sampleMods[":samples/*"]
        
        toml --> appMod
        toml --> coreMods
        toml --> sampleMods
        rootBuild --> sampleMods
        settings --> appMod
        settings --> coreMods
        settings --> sampleMods
    end
```
Sources: [gradle/libs.versions.toml:1-84](), [build.gradle.kts:46-69]()

For details, see [Gradle Modules and Version Catalog](#7.1).

---

## createSample Code Generator

To accelerate the creation of new Camera2 and CameraX samples, the repository includes a custom Gradle task defined in `buildSrc` named `CreateSampleTask` [buildSrc/src/main/kotlin/CreateSampleTask.kt:19](). Invoked via `./gradlew createSample`, it scaffolds the complete module structure, generates the UDF quad-file pattern (`UiState`, `ViewModel`, `Controller`, `Screen`), and automatically wires the module into `settings.gradle.kts`, `app/build.gradle.kts`, `strings.xml`, and `SampleCatalog.kt` [buildSrc/src/main/kotlin/CreateSampleTask.kt:101-170]().

```mermaid
flowchart TD
    subgraph "CreateSamplePipeline"
        task["CreateSampleTask<br>buildSrc/src/main/kotlin/CreateSampleTask.kt"]
        scaffold["Generate module files<br>build.gradle.kts, UiState, ViewModel, Controller, Screen"]
        wire["Wire into project<br>settings.gradle.kts, app/build.gradle.kts, strings.xml, SampleCatalog.kt"]
        
        task --> scaffold
        scaffold --> wire
    end
```
Sources: [buildSrc/src/main/kotlin/CreateSampleTask.kt:1-171]()

For details, see [createSample Code Generator](#7.2).

---

## Continuous Integration

The repository relies on GitHub Actions to automate building, testing, and formatting verification. Every push and pull request triggers validation checks including `spotlessCheck` and debug builds across all modules to maintain code quality and prevent build regressions.

```mermaid
flowchart TD
    subgraph "CIWorkflow"
        trigger["Push / PR Trigger"]
        checkout["Checkout Repository"]
        setup["Setup JDK and Android SDK"]
        build["Run Gradle Builds & spotlessCheck"]
        artifact["Upload Build Artifacts"]
        
        trigger --> checkout
        checkout --> setup
        setup --> build
        build --> artifact
    end
```
Sources: [build.gradle.kts:46-69]()

For details, see [Continuous Integration](#7.3).

---

# Page: Gradle Modules and Version Catalog

# Gradle Modules and Version Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/build.gradle.kts](app/build.gradle.kts)
- [core-ui/build.gradle.kts](core-ui/build.gradle.kts)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [samples/camera2-takeaphoto/build.gradle.kts](samples/camera2-takeaphoto/build.gradle.kts)
- [samples/camera2-takeavideo/build.gradle.kts](samples/camera2-takeavideo/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This page documents the Gradle build configuration, module graph topology, dependency management via version catalogs, plugin setups (Hilt, KSP, Compose Compiler), and formatting rules across the `Camera Samples Catalog` codebase.

---

## 1. Module Graph and `settings.gradle.kts` Layout

The project uses a multi-module Gradle project structure defined in `settings.gradle.kts` [settings.gradle.kts:1-74](). The architecture is split into a central container application (`:app`), three foundational core libraries (`:core-camera`, `:core-theme`, `:core-ui`), and approximately 30 independent camera sample library modules residing under the `samples/` directory.

Dependency resolution management is configured with `RepositoriesMode.FAIL_ON_PROJECT_REPOS`, forcing all modules to consume dependencies exclusively from the repositories declared in `settings.gradle.kts` (`google()`, `mavenCentral()`, and the Gradle Plugin Portal) [settings.gradle.kts:18-37]().

```mermaid
graph TD
    subgraph "Root Project: Camera Samples Catalog"
        AppModule["app"]
        CoreCamera["core-camera"]
        CoreTheme["core-theme"]
        CoreUi["core-ui"]
        SampleTakeAPhoto["samples:camerax-takeaphoto"]
        SampleCamera2Photo["samples:camera2-takeaphoto"]
        SampleOther["samples:..."]
    end

    AppModule --> CoreTheme
    AppModule --> SampleTakeAPhoto
    AppModule --> SampleCamera2Photo
    AppModule --> SampleOther
    
    CoreUi --> CoreCamera
    CoreUi --> CoreTheme
    
    SampleTakeAPhoto --> CoreCamera
    SampleTakeAPhoto --> CoreUi
    SampleCamera2Photo --> CoreCamera
    SampleCamera2Photo --> CoreUi

    classDef module fill:none,stroke:#000,stroke-width:2px;
    class AppModule,CoreCamera,CoreTheme,CoreUi,SampleTakeAPhoto,SampleCamera2Photo,SampleOther module;
```
*Title: Module Dependency Graph*

Sources: [settings.gradle.kts:1-74]()

---

## 2. Version Catalog (`gradle/libs.versions.toml`)

All dependency versions, libraries, and plugins are centralized in `gradle/libs.versions.toml` [gradle/libs.versions.toml:1-84](). This ensures consistency across the application shell and all isolated sample modules.

### Key Version Definitions
*   **Kotlin & AGP**: Kotlin `2.4.0` [gradle/libs.versions.toml:5](), Android Gradle Plugin (AGP) `9.2.1` [gradle/libs.versions.toml:2]().
*   **Jetpack Compose**: Compose BOM `2026.06.00` [gradle/libs.versions.toml:13](), Material 3 `1.5.0-alpha22` [gradle/libs.versions.toml:22]().
*   **CameraX & Camera2 Core**: CameraX `1.6.1` (`cameraCore`) [gradle/libs.versions.toml:3](), Camera Viewfinder `1.6.1` (`cameraViewfinder`) [gradle/libs.versions.toml:24]().
*   **Dependency Injection**: Dagger Hilt `2.59.2` [gradle/libs.versions.toml:16](), KSP `2.3.5` [gradle/libs.versions.toml:18]().
*   **Media3**: Media3 `1.10.1` (`media3`) [gradle/libs.versions.toml:19]().

```mermaid
graph LR
    subgraph "Version Catalog: libs.versions.toml"
        VersionDef["[versions]kotlin=2.4.0\ncameraCore=1.6.1\nhilt=2.59.2"]
        LibraryDef["[libraries]\nandroidx-camera-core\nhilt-android\nandroidx-compose-bom"]
        PluginDef["[plugins]\nandroid-application\nhilt-plugin\nksp"]
    end

    subgraph "Build Scripts"
        BuildGradle["build.gradle.kts"]
    end

    VersionDef --> LibraryDef
    LibraryDef --> BuildGradle
    PluginDef --> BuildGradle

    classDef catalog fill:none,stroke:#000,stroke-width:2px;
    class VersionDef,LibraryDef,PluginDef,BuildGradle catalog;
```
*Title: Version Catalog Resolution Flow*

Sources: [gradle/libs.versions.toml:1-84]()

---

## 3. Build Script Configurations

Every module defines its build configuration using Kotlin DSL (`build.gradle.kts`).

### Application Shell (`app/build.gradle.kts`)
The `:app` module acts as the container orchestrator. It applies the application plugin, Jetpack Serialization, Hilt, KSP, and Compose compiler plugins [app/build.gradle.kts:16-23](). It declares runtime dependencies on `:core-theme` and all individual sample modules (`:samples:...`) [app/build.gradle.kts:82-118]().

```kotlin
// Example wiring in app/build.gradle.kts
implementation(project(":core-theme"))
implementation(project(":samples:camerax-takeaphoto"))
implementation(project(":samples:camera2-takeaphoto"))
```
*Reference: [app/build.gradle.kts:82-108]()*

### Sample and Core Library Build Scripts
Sample libraries (such as `samples/camera2-takeaphoto/build.gradle.kts`) configure themselves as Android libraries (`com.android.library`) with `compileSdk = 37` and `minSdk = 23` [samples/camera2-takeaphoto/build.gradle.kts:17-37](). They depend on `:core-camera` and `:core-ui` for shared camera pipelines and UI scaffolding [samples/camera2-takeaphoto/build.gradle.kts:77-78]().

Core libraries like `:core-ui` expose their transitive dependencies via `api(...)` declarations to simplify sample wiring:
```kotlin
api(project(":core-camera"))
api(project(":core-theme"))
```
*Reference: [core-ui/build.gradle.kts:78-79]()*

Sources: [app/build.gradle.kts:1-126](), [samples/camera2-takeaphoto/build.gradle.kts:1-79](), [core-ui/build.gradle.kts:1-80]()

---

## 4. Compiler, Plugin, and Formatting Setup

### Hilt, KSP, and Compose Compiler
Dependency injection relies on Google Dagger Hilt, processed via Symbol Processing (KSP). Each module that utilizes ViewModels or Hilt entry points applies the following plugins and dependencies:

```kotlin
plugins {
    alias(libs.plugins.android.library)
    alias(libs.plugins.jetbrains.kotlin.android)
    alias(libs.plugins.ksp)
    alias(libs.plugins.compose.compiler)
}

dependencies {
    implementation(libs.hilt.android)
    implementation(libs.hilt.navigation.compose)
    ksp(libs.hilt.compiler)
}
```
*Reference: [samples/camera2-takeaphoto/build.gradle.kts:17-22](), [samples/camera2-takeaphoto/build.gradle.kts:71-74]()*

The Compose compiler is explicitly configured via the JetBrains Kotlin Compose compiler plugin (`org.jetbrains.kotlin.plugin.compose`) referenced in `libs.versions.toml` [gradle/libs.versions.toml:83]().

### Spotless Formatting
Code formatting across the repository is enforced via the Spotless Gradle plugin (`com.diffplug.spotless`) [gradle/libs.versions.toml:21](), ensuring consistent license headers and style guidelines across all Kotlin and build script files.

Sources: [gradle/libs.versions.toml:1-84](), [samples/camera2-takeaphoto/build.gradle.kts:1-79]()

---

# Page: createSample Code Generator

# createSample Code Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/CreateSampleTask.kt](buildSrc/src/main/kotlin/CreateSampleTask.kt)
- [samples/camerax-featurecombination/build.gradle.kts](samples/camerax-featurecombination/build.gradle.kts)
- [samples/camerax-featurecombination/consumer-rules.pro](samples/camerax-featurecombination/consumer-rules.pro)
- [samples/camerax-featurecombination/proguard-rules.pro](samples/camerax-featurecombination/proguard-rules.pro)
- [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationUiState.kt](samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationUiState.kt)
- [samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationViewModel.kt](samples/camerax-featurecombination/src/main/java/com/android/camerax/featurecombination/CameraXFeatureCombinationViewModel.kt)

</details>



## Purpose and Scope
The `createSample` Gradle task, implemented via the custom `CreateSampleTask` class inside the `buildSrc` module, automates the creation and integration of new camera sample modules within the Android Camera Samples Catalog [buildSrc/src/main/kotlin/CreateSampleTask.kt:8-19](). By passing Gradle project properties (`-PsampleName`, `-PscreenName`, `-Ptitle`, `-Ptype`), developers can scaffold a complete sample module adhering to the unidirectional data flow (UDF) triad architecture (`UiState`, `ViewModel`, `Controller`, `Screen`) and automatically wire it into the root `settings.gradle.kts`, `app/build.gradle.kts`, `strings.xml`, and `SampleCatalog.kt` registry [build.gradle.kts:29-39](), [buildSrc/src/main/kotlin/CreateSampleTask.kt:118-170]().

---

## 1. Task Definition and Input Properties

The task is registered at the root project level in `build.gradle.kts` and mapped to properties supplied via command-line arguments [build.gradle.kts:29-39](). It extends `DefaultTask` and defines mandatory and optional inputs using Gradle `Property<String>` API [buildSrc/src/main/kotlin/CreateSampleTask.kt:19-42]().

### Input Parameters Table
| Gradle Property | Task Property | Description | Default Value / Behavior |
| :--- | :--- | :--- | :--- |
| `-PsampleName` | `sampleName` | Directory and module suffix name (e.g., `camera2-flash`) | Required |
| `-PscreenName` | `screenName` | Compose screen function and class prefix (e.g., `Camera2FlashScreen`) | Required |
| `-Ptitle` | `title` | Display title string registered in `strings.xml` | Required |
| `-Pdesc` | `desc` | Display description string registered in `strings.xml` | Required |
| `-Ptype` | `type` | Target camera API type (`camera2` or `camerax`) | `"camera2"` [buildSrc/src/main/kotlin/CreateSampleTask.kt:67]() |

```mermaid
graph TD
    CLI["CommandLineInvocation"] -->|"-PsampleName, -PscreenName, -Ptitle, -Pdesc, -Ptype"| TaskReg["CreateSampleTask.action"]
    TaskReg -->|Reads| Inputs["DefaultTask Inputs"]
    Inputs --> PropSampleName["sampleName: Property<String>"]
    Inputs --> PropScreenName["screenName: Property<String>"]
    Inputs --> PropTitle["title: Property<String>"]
    Inputs --> PropDesc["desc: Property<String>"]
    Inputs --> PropType["type: Property<String>"]
```
*Sources: [build.gradle.kts:29-39](), [buildSrc/src/main/kotlin/CreateSampleTask.kt:19-42]() *

---

## 2. File Generation and Scaffolding Pipeline

When invoked, `CreateSampleTask.action()` executes a deterministic directory and file generation pipeline [buildSrc/src/main/kotlin/CreateSampleTask.kt:61-117](). It calculates package names (e.g., transforming `camera2-flash` into package `com.android.camera2.flash`) and creates the module structure under `samples/$sName` [buildSrc/src/main/kotlin/CreateSampleTask.kt:83-99]().

```mermaid
graph TD
    Action["CreateSampleTask.action"] --> MkDir["File: samples/sName"]
    MkDir --> MkSrc["File: src/main/java/pkgPath"]
    MkSrc --> WriteGradle["build.gradle.kts"]
    MkSrc --> WriteRules["consumer-rules.pro & proguard-rules.pro"]
    MkSrc --> WriteUiState["baseUiState.kt"]
    MkSrc --> WriteViewModel["baseViewModel.kt"]
    MkSrc --> WriteController["baseController.kt"]
    MkSrc --> WriteScreen["screenName.kt"]
```
*Sources: [buildSrc/src/main/kotlin/CreateSampleTask.kt:61-117]()*

The generator writes out the four files of the canonical sample architecture:
1. **`UiState`**: Defines sealed interfaces or data classes representing the screen state [buildSrc/src/main/kotlin/CreateSampleTask.kt:109]().
2. **`ViewModel`**: Hilt-injected view model managing state flow [buildSrc/src/main/kotlin/CreateSampleTask.kt:110]().
3. **`Controller`**: CameraX or Camera2 interaction controller [buildSrc/src/main/kotlin/CreateSampleTask.kt:111-113]().
4. **`Screen`**: Jetpack Compose entry point combining the components [buildSrc/src/main/kotlin/CreateSampleTask.kt:114-116]().

---

## 3. Automated Project Wiring and Integration

Beyond file creation, `CreateSampleTask` programmatically updates four critical project integration points to ensure the sample is immediately buildable, discoverable, and navigable within the `:app` shell.

### Wiring Targets
- **`settings.gradle.kts`**: Appends an `include(":samples:$sName")` statement if missing [buildSrc/src/main/kotlin/CreateSampleTask.kt:118-123]().
- **`app/build.gradle.kts`**: Injects `implementation(project(":samples:$sName"))` directly beneath `:core-ui` [buildSrc/src/main/kotlin/CreateSampleTask.kt:125-136]().
- **`app/src/main/res/values/strings.xml`**: Inserts title and description string resources using keys derived from `sName` [buildSrc/src/main/kotlin/CreateSampleTask.kt:138-147]().
- **`SampleCatalog.kt`**: Injects the required import statement and appends a new `SampleCatalogItem` entry into the global registry [buildSrc/src/main/kotlin/CreateSampleTask.kt:149-170]().

```mermaid
graph TD
    TaskAction["CreateSampleTask.action"] --> ModifySettings["settings.gradle.kts"]
    TaskAction --> ModifyAppBuild["app/build.gradle.kts"]
    TaskAction --> ModifyStrings["app/src/main/res/values/strings.xml"]
    TaskAction --> ModifyCatalog["SampleCatalog.kt"]
    ModifySettings --> SettingsInclude["include(':samples:sName')"]
    ModifyAppBuild --> AppDep["implementation(project(':samples:sName'))"]
    ModifyStrings --> StringRes["<string name='titleKey'>sTitle</string>"]
    ModifyCatalog --> CatalogItem["SampleCatalogItem registration"]
```
*Sources: [buildSrc/src/main/kotlin/CreateSampleTask.kt:118-170]()*

---

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/workflows/android.yml](.github/workflows/android.yml)
- [CODEOWNERS](CODEOWNERS)

</details>



The Android Continuous Integration (CI) infrastructure automates build validation, static code formatting checks, and artifact production for the camera-samples codebase. This page documents the GitHub Actions workflow configuration, workflow triggers, action pinning policies, JDK and Android SDK setup procedures, Gradle validation tasks (`spotlessCheck` and `assembleDebug`), artifact uploads, repository ownership (`CODEOWNERS`), and issue template protocols.

---

## 1. GitHub Actions Workflow Configuration

The core automation is defined in the workflow configuration file [`.github/workflows/android.yml`](.github/workflows/android.yml:1-60). This workflow executes on code pushes, pull requests, and manual dispatches, ensuring that all changes adhere to formatting rules and compile correctly.

### Workflow Triggers and Permissions
The workflow responds to three distinct GitHub events:
- **`workflow_dispatch`**: Allows manual execution of the CI pipeline from the GitHub Actions UI.
- **`push`**: Automatically triggers when commits are pushed to the `main` branch `[.github/workflows/android.yml:19-20]`.
- **`pull_request`**: Automatically triggers when a pull request targets the `main` branch `[.github/workflows/android.yml:21-22]`.

To follow security best practices and adhere to the principle of least privilege, the permissions block explicitly restricts GITHUB_TOKEN permissions:
```yaml
permissions:
  contents: read
```
This ensures the workflow only has read access to repository contents `[.github/workflows/android.yml:24-25]`.

### CI Pipeline Steps Architecture

The build job (`build`) executes on an `ubuntu-latest` runner [`.github/workflows/android.yml:28-30`] and follows a sequential pipeline: checkout, environment configuration, dependency caching, SDK installation, static checks, compilation, and artifact publication.

```mermaid
graph TD
    Trigger["Workflow Triggers\n(push, pull_request, workflow_dispatch)"] --> Checkout["actions/checkout\n(.github/workflows/android.yml:33)"]
    Checkout --> SetupJava["actions/setup-java\n(Zulu JDK 17 + Gradle Cache)\n(.github/workflows/android.yml:35-40)"]
    SetupJava --> SetupAndroid["android-actions/setup-android\n(.github/workflows/android.yml:43)"]
    SetupAndroid --> InstallSDK["Install compileSdk 37\nsdkmanager platforms;android-37.0\n(.github/workflows/android.yml:46-47)"]
    InstallSDK --> Spotless["Spotless Formatting Check\n./gradlew spotlessCheck\n(.github/workflows/android.yml:49-50)"]
    Spotless --> Assemble["Assemble Debug APK\n./gradlew assembleDebug\n(.github/workflows/android.yml:52-53)"]
    Assemble --> Artifact["Upload Debug APK\nactions/upload-artifact\n(.github/workflows/android.yml:55-59)"]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [.github/workflows/android.yml:15-60]*

---

## 2. Environment Setup, Pinned Actions, and SDK/JDK Configuration

To ensure reproducible builds and comply with security scanners (such as `zizmor`), all GitHub Actions are pinned to full immutable commit SHAs rather than mutable tag references [`.github/workflows/android.yml:32`].

### Pinned Actions and Versions
- **Checkout Action**: Uses `actions/checkout@11d5960a326750d5838078e36cf38b85af677262` (corresponding to version `v4.4.0`) [.github/workflows/android.yml:33].
- **Java Setup Action**: Uses `actions/setup-java@cf277c60eb25467037889841efdb72551f06f6c3` (corresponding to version `v4.9.1`) [.github/workflows/android.yml:36].
- **Android Setup Action**: Uses `android-actions/setup-android@be39fa834029ff78f1a44aa3bb0819b8fc2bd8fd` (corresponding to version `v4.0.4`) [.github/workflows/android.yml:43].
- **Upload Artifact Action**: Uses `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02` (corresponding to version `v4.6.2`) [.github/workflows/android.yml:56].

### JDK and Gradle Caching
The build environment provisions **Zulu JDK 17** and enables built-in Gradle dependency caching [.github/workflows/android.yml:35-41]:
```yaml
      - name: Set up JDK 17
        uses: actions/setup-java@cf277c60eb25467037889841efdb72551f06f6c3 # v4.9.1
        with:
          distribution: 'zulu'
          java-version: '17'
          cache: gradle
```

### Android SDK and Compile SDK 37 Installation
The workflow initializes the Android SDK environment and explicitly installs the API 37 platform platform required by the project configuration [.github/workflows/android.yml:42-47]:
```yaml
      - name: Set up Android SDK
        uses: android-actions/setup-android@be39fa834029ff78f1a44aa3bb0819b8fc2bd8fd # v4.0.4

      # The project compiles against API 37 (Android 17); install that platform.
      - name: Install compileSdk 37 platform
        run: yes | sdkmanager "platforms;android-37.0" > /dev/null
```
*Sources: [.github/workflows/android.yml:32-48]*

---

## 3. Gradle Verification Tasks and Artifact Upload

Once the build environment is provisioned, the CI pipeline runs quality assurance checks followed by a full debug build.

### Spotless Code Formatting (`spotlessCheck`)
Before compiling code, the CI pipeline verifies that all Kotlin and build script files conform to the repository's formatting standards via Spotless [.github/workflows/android.yml:49-50]:
```yaml
      - name: Check formatting (Spotless)
        run: ./gradlew spotlessCheck
```
If any file violates formatting rules (such as incorrect indentation or import ordering), `spotlessCheck` fails and halts the workflow.

### Debug Compilation (`assembleDebug`)
If formatting checks pass, the workflow compiles the entire catalog app and all submodules into a debug APK [.github/workflows/android.yml:52-53]:
```yaml
      - name: Assemble debug
        run: ./gradlew assembleDebug
```

### Artifact Publication
Upon successful compilation, the resulting debug APK located at `app/build/outputs/apk/debug/app-debug.apk` is uploaded as a build artifact named `app-debug` for inspection or testing [.github/workflows/android.yml:55-59]:
```yaml
      - name: Upload debug APK
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4.6.2
        with:
          name: app-debug
          path: app/build/outputs/apk/debug/app-debug.apk
```
*Sources: [.github/workflows/android.yml:49-60]*

---

## 4. Repository Governance: CODEOWNERS and Issue Templates

To maintain code quality and streamline issue management, the repository uses GitHub governance files alongside its CI workflows.

### Code Ownership (`CODEOWNERS`)
Repository review policies and automatic reviewer assignments are governed by the `CODEOWNERS` file [CODEOWNERS:1-2]:
```text
* @madebymozart @donovanfm
```
This entry designates `@madebymozart` and `@donovanfm` as the default code owners for all files across the entire repository (`*`).

### Issue Templates (`bug-report.md`)
Bug reports submitted against the sample collection are guided by [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md:1-16). The template enforces specific prerequisites before an issue can be filed:
1. **Scope Restriction**: GitHub issues in this repository are strictly for sample-related issues; modified sample code is generally unsupported [.github/ISSUE_TEMPLATE/bug-report.md:10-11].
2. **Library Bugs**: Issues involving core CameraX library bugs are directed to the official Android Issue Tracker (component `618491`) [.github/ISSUE_TEMPLATE/bug-report.md:12].
3. **Required Metadata**: Contributors must specify the exact sample name, target device model, and Android build number (found under *Settings > About phone*) [.github/ISSUE_TEMPLATE/bug-report.md:13].
4. **Diagnostic Logs**: Reporters are required to include `logcat` error logs and optional bug reports [.github/ISSUE_TEMPLATE/bug-report.md:14-15].

```mermaid
graph TD
    IssueSub["User Submits Bug Report\n(.github/ISSUE_TEMPLATE/bug-report.md)"] --> CheckScope{"Is it a sample-related issue\nor library bug?"}
    CheckScope -->|Sample Bug| ProvideDetails["Provide Sample Name,\nDevice Model, Build Number,\nand Logcat Logs"]
    CheckScope -->|CameraX Library Bug| RedirectTracker["Redirect to Android Issue Tracker\n(component 618491)"]
    ProvideDetails --> Review["Maintainers Review\n(@madebymozart @donovanfm)"]

    classDef default stroke:#333,stroke-width:2px;
```
*Sources: [CODEOWNERS:1-2], [.github/ISSUE_TEMPLATE/bug-report.md:1-16]*

---

# Page: Glossary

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