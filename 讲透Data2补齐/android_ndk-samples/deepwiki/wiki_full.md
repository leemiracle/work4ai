# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.google/packaging.yaml](.google/packaging.yaml)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [audio-echo/README.md](audio-echo/README.md)
- [bitmap-plasma/README.md](bitmap-plasma/README.md)
- [camera/Camera2ProgrammingModel.png](camera/Camera2ProgrammingModel.png)
- [camera/README.md](camera/README.md)
- [docs/run-sample.png](docs/run-sample.png)
- [endless-tunnel/README.md](endless-tunnel/README.md)
- [gles3jni/README.md](gles3jni/README.md)
- [hello-gl2/README.md](hello-gl2/README.md)
- [hello-jni/README.md](hello-jni/README.md)
- [hello-jniCallback/README.md](hello-jniCallback/README.md)
- [hello-oboe/README.md](hello-oboe/README.md)
- [native-activity/README.md](native-activity/README.md)
- [native-audio/README.md](native-audio/README.md)
- [native-codec/README.md](native-codec/README.md)
- [native-media/README.md](native-media/README.md)
- [san-angeles/README.md](san-angeles/README.md)
- [teapots/README.md](teapots/README.md)

</details>



This page provides a comprehensive introduction to the Android NDK Samples repository, a collection of sample applications demonstrating how to use the Android Native Development Kit (NDK) to incorporate C/C++ code into Android applications [README.md:1-3](). 

As a parent page, this document offers a high-level summary of the repository layout, quick start information, and repository-wide conventions. For deeper technical dives, please refer to the following child pages:
- [Repository Architecture](#1.1) — Detailed layout of the monolithic Gradle project, build-logic, and shared helpers.
- [Getting Started](#1.2) — Setup, IDE import, and command-line build instructions.
- [NDK Best Practices in This Repo](#1.3) — Cross-cutting conventions including `RegisterNatives`, version scripts, symbol visibility, and platform adjustments.

## Purpose and Scope

The Android NDK Samples repository serves as a practical reference for developers looking to integrate native code into Android applications [README.md:29-31](). It demonstrates different integration patterns, API usage, and best practices for using the NDK, showcasing how to:

- Call C/C++ code from Java/Kotlin using JNI (`hello-jni`, `hello-jniCallback`) [hello-jni/README.md:3-4](), [hello-jniCallback/README.md:1-3]()
- Create fully native applications using `NativeActivity` or `GameActivity` (`native-activity`, `endless-tunnel`) [native-activity/README.md:1-13](), [endless-tunnel/README.md:3-8]()
- Implement graphics rendering with OpenGL ES and Vulkan (`gles3jni`, `hello-vulkan`, `teapots`) [gles3jni/README.md:3-4](), [teapots/README.md:1-3]()
- Process audio and media with native APIs (`native-audio`, `native-codec`) [native-audio/README.md:3-5](), [native-codec/README.md:3-4]()
- Access hardware features like cameras and sensors (`camera/basic`, `sensor-graph`) [camera/README.md:1-3]()
- Evaluate tooling and performance samples (sanitizers, unit tests, vectorization) [README.md:3-4]()

Sources: [README.md:2-4](), [README.md:29-32]()

## Repository Organization

The repository is structured as a multi-module Gradle project containing individual sample apps, a shared `:base` library, convention plugins (`build-logic`), documentation, and configuration files [README.md:5-6](). 

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Android NDK Samples"]
        BuildSystem["Build System & Build Logic"]
        Samples["Sample Modules"]
        Shared["Shared Code & Helpers"]
        
        Root --> BuildSystem
        Root --> Samples
        Root --> Shared
        
        BuildSystem --> ConventionPlugins["build-logic/\nConvention Plugins"]
        BuildSystem --> VersionCatalog["gradle/libs.versions.toml"]
        
        Samples --> BasicJNI["Basic JNI\n(hello-jni, etc.)"]
        Samples --> NativeAct["Native Activity\n(native-activity, endless-tunnel)"]
        Samples --> Graphics["Graphics\n(gles3jni, teapots, hello-vulkan)"]
        Samples --> Media["Audio/Media/Camera\n(native-audio, native-codec)"]
        
        Shared --> BaseLib[":base Library"]
        Shared --> CMakeHelpers["cmake/AppLibrary.cmake"]
    end
```

For details on the project structure, see [Repository Architecture](#1.1).

Sources: [ARCHITECTURE.md:1-25](), [README.md:5-6]()

## Getting Started

To build and run the samples, clone the repository and open the project in Android Studio [README.md:12-13](). Ensure you install the required version of CMake (such as CMake 4.1.0) via the SDK Manager [README.md:14-15](). 

You can also build samples from the command line using the Gradle wrapper:
```bash
# Build all samples
./gradlew build

# Build a specific sample module
./gradlew :hello-jni:build
```

For comprehensive installation instructions, build variants, and environment setup, see [Getting Started](#1.2).

Sources: [README.md:8-25](), [hello-jni/README.md:8]()

## NDK Best Practices in This Repo

The samples in this repository follow several critical NDK best practices designed to improve binary size, security, loading speed, and performance:

1. **`RegisterNatives` over Name Matching**: Prefer explicit registration of native methods using `RegisterNatives()` inside `JNI_OnLoad()` over relying on automatic name-based signature matching. This avoids slow runtime symbol lookups and exposes fewer unwanted symbols [README.md:52-60]().
2. **Version Scripts**: All native application libraries are built using version scripts (e.g., `lib<name>.map.txt`) combined with `add_app_library()` in `cmake/AppLibrary.cmake`. This explicitly whitelists exported symbols and hides everything else, reducing binary size and improving link-time optimization (LTO) [README.md:64-80]().

For a detailed breakdown of symbol visibility, flexible page sizes, and debugging configurations, see [NDK Best Practices in This Repo](#1.3).

Sources: [README.md:46-83]()

## Catalog of Sample Modules

The repository covers a broad spectrum of NDK APIs organized into major functional domains:

- **Basic JNI Samples**: `hello-jni`, `hello-jniCallback`, `bitmap-plasma`, and exceptions handling.
- **Native Activity & Game Samples**: `native-activity`, `endless-tunnel`, and sensor integration [native-activity/README.md:1-13](), [endless-tunnel/README.md:3-8]().
- **Graphics Samples**: `gles3jni`, `hello-gl2`, `hello-vulkan`, and the `teapots` family (`classic`, `more`, `textured`, `image-decoder`) [gles3jni/README.md:3-4](), [hello-gl2/README.md:1-3]().
- **Audio, Media & MIDI Samples**: `native-audio` (OpenSL ES), `native-codec` (AMediaCodec), and `native-midi` [native-audio/README.md:3-5](), [native-codec/README.md:3-4]().
- **Camera Samples**: `camera/basic` and `camera/texture-view`.
- **Tooling, Performance & Testing Samples**: Memory sanitizers (`ASan`/`HWASan`), native unit testing via GoogleTest and Prefab, order files for startup optimization, and vectorization/SIMD demonstrations.

Sources: [README.md:115-121](), [native-audio/README.md:3-5]()

---

# Page: Repository Architecture

# Repository Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [base/.gitignore](base/.gitignore)
- [base/build.gradle.kts](base/build.gradle.kts)
- [base/src/main/cpp/CMakeLists.txt](base/src/main/cpp/CMakeLists.txt)
- [base/src/main/cpp/include/base/errno_restorer.h](base/src/main/cpp/include/base/errno_restorer.h)
- [base/src/main/cpp/include/base/logging.h](base/src/main/cpp/include/base/logging.h)
- [base/src/main/cpp/include/base/macros.h](base/src/main/cpp/include/base/macros.h)
- [base/src/main/cpp/logging.cpp](base/src/main/cpp/logging.cpp)
- [base/src/main/cpp/logging_splitters.h](base/src/main/cpp/logging_splitters.h)
- [camera/Camera2ProgrammingModel.png](camera/Camera2ProgrammingModel.png)
- [camera/README.md](camera/README.md)
- [cmake/AppLibrary.cmake](cmake/AppLibrary.cmake)
- [docs/run-sample.png](docs/run-sample.png)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [hello-jniCallback/README.md](hello-jniCallback/README.md)
- [hello-oboe/README.md](hello-oboe/README.md)
- [hello-vulkan/app/build.gradle](hello-vulkan/app/build.gradle)
- [settings.gradle](settings.gradle)
- [teapots/README.md](teapots/README.md)
- [vectorization/src/main/cpp/CMakeLists.txt](vectorization/src/main/cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This document details the monolithic project layout of the Android NDK Samples repository. It explains how individual sample modules, convention plugins (`build-logic`), the shared `:base` library, the central Gradle version catalog (`gradle/libs.versions.toml`), documentation, and CMake helper modules (`cmake/AppLibrary.cmake`) integrate to provide a consistent, robust multi-module Gradle build environment.

Sources: [README.md:1-7](), [settings.gradle:1-49]()

## Monolithic Project Layout and Module Organization

The repository is structured as a single monolithic Gradle project containing multiple independent sample applications alongside shared utility modules. Rather than treating each sample as a standalone repository, all samples are included under a single root project defined by `settings.gradle` [settings.gradle:1-49]().

```mermaid
graph TD
    Root["RootProject:NDK-Samples"] --> Settings["settings.gradle"]
    Settings --> BaseMod["library:base"]
    Settings --> SampleMods["Sample Modules"]
    Settings --> BuildLogic["build-logic"]
    
    SampleMods --> CameraMod["camera:basic & camera:texture-view"]
    SampleMods --> TeapotMod["teapots:*"]
    SampleMods --> HelloJniMod["hello-jni:app"]
    
    subgraph "Metadata & Docs"
        Root --> GitHub[".github/workflows"]
        Root --> Docs["docs/"]
    end
```

### Root Project Components

| Component Path | Code Entity / Description |
|----------------|---------------------------|
| `settings.gradle` | Root settings file configuring `includeBuild("build-logic")` and registering all sample modules via `include(":...")` [settings.gradle:1-49](). |
| `gradle/libs.versions.toml` | Central Gradle Version Catalog declaring shared dependency versions, libraries, and plugins [gradle/libs.versions.toml:1-63](). |
| `build-logic/` | Standalone included build providing convention plugins for Android applications, libraries, and Kotlin configurations. |
| `base/` | Shared C++ static library module (`:base`) providing common logging, macros, and error-handling utilities [base/src/main/cpp/CMakeLists.txt:1-14](). |
| `.github/` | Metadata directory containing CI/CD GitHub Actions workflows (e.g., `build.yml`). |
| `docs/` | Documentation resources, screenshots, and architecture diagrams. |

Sources: [settings.gradle:1-49](), [gradle/libs.versions.toml:1-63]()

## Gradle Version Catalog and Build Logic

Dependency management and build configurations across the monolithic workspace are centralized using Gradle's version catalog and convention plugins.

```mermaid
graph TD
    Catalog["gradle/libs.versions.toml"] -->|Declares Versions & Artifacts| BuildLogic["build-logic Convention Plugins"]
    BuildLogic -->|Applies to| SampleApp["Sample Modules (e.g., hello-vulkan/app/build.gradle)"]
    Catalog -->|Provides Libraries| SampleApp
```

The version catalog (`gradle/libs.versions.toml`) defines global versions for AGP, Kotlin, and NDK third-party packages (such as `googletest`, `jsoncpp`, `openssl`, and `oboe`) [gradle/libs.versions.toml:1-44](). Convention plugins encapsulated within `build-logic` are included via `pluginManagement { includeBuild("build-logic") }` in `settings.gradle` [settings.gradle:1-2](), eliminating boilerplate across individual sample `build.gradle` files.

Sources: [gradle/libs.versions.toml:1-44](), [settings.gradle:1-14]()

## Shared `:base` Library and CMake Helpers

To eliminate duplicate native boilerplate, the repository includes a shared static C++ library module (`:base`) and reusable CMake helper functions located in `cmake/AppLibrary.cmake` [base/src/main/cpp/CMakeLists.txt:1-14](), [cmake/AppLibrary.cmake:1-28]().

```mermaid
graph TD
    CMakeLists["Per-Sample CMakeLists.txt"] -->|Includes| AppLibraryCMake["cmake/AppLibrary.cmake"]
    AppLibraryCMake -->|Defines| AddAppLibrary["add_app_library() Function"]
    AddAppLibrary -->|Enforces Compile Flags| TargetOptions["-Wall -Wextra -Werror"]
    AddAppLibrary -->|Configures Version Script| VersionScript["lib<name>.map.txt"]
    
    VectorizationCMake["vectorization/src/main/cpp/CMakeLists.txt"] -->|Finds Config Package| BaseTarget["base::base"]
```

### The `add_app_library()` CMake Helper

The `cmake/AppLibrary.cmake` script defines `add_app_library()`, a wrapper function around CMake's standard `add_library()` command [cmake/AppLibrary.cmake:1-28](). It automatically enforces strict compiler warnings, error policies, and symbol visibility version scripts for every native library in the repository.

```cmake
# cmake/AppLibrary.cmake excerpt
function(add_app_library name)
    cmake_parse_arguments(PARSE_ARGV 1 arg "NO_VERSION_SCRIPT" "" "")
    add_library(${name} ${arg_UNPARSED_ARGUMENTS})

    target_compile_options(${name}
        PRIVATE
        -Wall
        -Wextra
        -Werror
    )

    if(NOT arg_NO_VERSION_SCRIPT)
        target_link_options(${name}
            PRIVATE
            -Wl,--no-undefined-version
            -Wl,--version-script,${CMAKE_SOURCE_DIR}/lib${name}.map.txt
        )
...
```

### The Shared `:base` Module

The `:base` library provides common native helper routines—such as splitting log output for long logcat messages and errno management—compiled as a static C++23 library [base/src/main/cpp/CMakeLists.txt:1-14](). Downstream samples consume `:base` by locating it via `find_package(base REQUIRED CONFIG)` and linking against `base::base` in their respective `CMakeLists.txt` files [vectorization/src/main/cpp/CMakeLists.txt:1-20]().

Sources: [cmake/AppLibrary.cmake:1-28](), [base/src/main/cpp/CMakeLists.txt:1-14](), [vectorization/src/main/cpp/CMakeLists.txt:1-20]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [camera/Camera2ProgrammingModel.png](camera/Camera2ProgrammingModel.png)
- [camera/README.md](camera/README.md)
- [docs/run-sample.png](docs/run-sample.png)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [hello-jniCallback/README.md](hello-jniCallback/README.md)
- [hello-oboe/README.md](hello-oboe/README.md)
- [teapots/README.md](teapots/README.md)

</details>



## Purpose and Scope

This document provides comprehensive setup, build, and execution instructions for the Android NDK samples repository. It covers cloning the repository, importing the monolithic project into Android Studio, installing required native toolchains (such as CMake), executing builds via the command-line Gradle wrapper (`gradlew`), and managing build variants across individual sample modules. For architectural details regarding project layout and convention plugins, see [Repository Architecture](#1.1).

Sources: [README.md:1-25](), [ARCHITECTURE.md:1-86]()

---

## Repository Cloning and Prerequisites

To begin working with the NDK samples, you must clone the root repository and ensure your development environment meets the necessary Android SDK and NDK prerequisites [README.md:12-18]().

```mermaid
flowchart TD
    A["UserAction:CloneRepo"] --> B["GitClone[https://github.com/android/ndk-samples]"]
    B --> C["OpenInAndroidStudio[Android Studio]"]
    C --> D["GradleSync[settings.gradle]"]
    D --> E["InstallNDKAndCMake[SDK Manager]"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

To clone the repository from the command line, run [README.md:12-13]():

```bash
git clone https://github.com/android/ndk-samples
cd ndk-samples
```

Sources: [README.md:12-18](), [ARCHITECTURE.md:5-18]()

---

## Android Studio Import and CMake Installation

The repository is structured as a monolithic Gradle project containing multiple sub-modules [ARCHITECTURE.md:5-17](). Because modules share root-level configurations and convention plugins, they cannot be opened individually in Android Studio [ARCHITECTURE.md:12-15]().

### Importing the Project

1. Launch Android Studio and select **Open an existing Android Studio project** [ARCHITECTURE.md:5-6]().
2. Navigate to the cloned root directory (`ndk-samples`) and click **OK** [ARCHITECTURE.md:5-6]().
3. Allow Gradle to synchronize the project dependencies defined in `settings.gradle` and `gradle/libs.versions.toml` [ARCHITECTURE.md:50-58]().

### Installing Required CMake Versions

Certain samples or build configurations require specific versions of CMake. For instance, CMake 4.1.0 must be installed manually via the Android Studio SDK Manager due to known toolchain packaging requirements [README.md:14-15]().

```mermaid
flowchart LR
    subgraph "Android Studio IDE"
        AS_Open["Open Project Root"] --> AS_Sync["Gradle Sync (settings.gradle)"]
        AS_Sync --> SDK_Mgr["SDK Manager Tools Tab"]
        SDK_Mgr --> Install_CMake["Install CMake 4.1.0 & NDK"]
    end
    
    subgraph "Build Engine"
        Install_CMake --> ExternalBuild["externalNativeBuild (CMakeLists.txt)"]
    end

    style AS_Open fill:#f9f9f9,stroke:#333
    style AS_Sync fill:#f9f9f9,stroke:#333
    style SDK_Mgr fill:#f9f9f9,stroke:#333
    style Install_CMake fill:#f9f9f9,stroke:#333
    style ExternalBuild fill:#f9f9f9,stroke:#333
```

Sources: [README.md:13-18](), [ARCHITECTURE.md:12-18]()

---

## Command-Line Build Usage via Gradle Wrapper

The repository includes the Gradle Wrapper scripts (`gradlew` and `gradlew.bat`) to ensure a consistent Gradle build environment across host machines without requiring a pre-installed system Gradle [ARCHITECTURE.md:62-68](). The target Gradle version is specified in `gradle/wrapper/gradle-wrapper.properties` [gradle/wrapper/gradle-wrapper.properties:4-4](), [ARCHITECTURE.md:70-74]().

### Common Gradle Command Line Invocations

You can execute builds, test compilation, and inspect task graphs for individual modules or the entire project using standard terminal commands [README.md:20-25]():

| Command | Target Action | Code / Module Scope |
| :--- | :--- | :--- |
| `./gradlew build` | Build all modules and native targets | Root project graph [README.md:21-21]() |
| `./gradlew :hello-jni:build` | Build a specific sample app | `:hello-jni` module |
| `./gradlew :hello-jni:installDebug` | Build and install debug APK onto connected device | `:hello-jni` module |
| `./gradlew :camera:basic:tasks` | List all available Gradle tasks for a specific app | `:camera:basic` module [README.md:24-25]() |

On Windows hosts, use `.\gradlew.bat` in place of `./gradlew` [README.md:20-21]().

Sources: [README.md:20-25](), [gradle/wrapper/gradle-wrapper.properties:1-6](), [gradlew:1-40]()

---

## Build Variants and Configurations

Android Gradle modules support multiple build types and variants (such as `debug` and `release`) [ARCHITECTURE.md:30-32](). Certain advanced samples (such as memory sanitizer demonstrations) include additional customized build configurations [ARCHITECTURE.md:32-33]().

To switch or inspect active variants in Android Studio:
1. Open the application menu and select **View -> Tool Windows -> Build Variants** [ARCHITECTURE.md:33-35]().
2. Use the Build Variants tool window to select the active variant for each module independently [ARCHITECTURE.md:35-36]().

Sources: [ARCHITECTURE.md:30-36]()

---

# Page: NDK Best Practices in This Repo

# NDK Best Practices in This Repo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [base/src/main/cpp/CMakeLists.txt](base/src/main/cpp/CMakeLists.txt)
- [bitmap-plasma/app/src/main/cpp/libplasma.map.txt](bitmap-plasma/app/src/main/cpp/libplasma.map.txt)
- [camera/Camera2ProgrammingModel.png](camera/Camera2ProgrammingModel.png)
- [camera/README.md](camera/README.md)
- [camera/basic/src/main/cpp/libndk_camera.map.txt](camera/basic/src/main/cpp/libndk_camera.map.txt)
- [camera/texture-view/src/main/cpp/libcamera_textureview.map.txt](camera/texture-view/src/main/cpp/libcamera_textureview.map.txt)
- [cmake/AppLibrary.cmake](cmake/AppLibrary.cmake)
- [docs/run-sample.png](docs/run-sample.png)
- [endless-tunnel/app/src/main/cpp/libgame.map.txt](endless-tunnel/app/src/main/cpp/libgame.map.txt)
- [exceptions/app/src/main/cpp/libexceptions.map.txt](exceptions/app/src/main/cpp/libexceptions.map.txt)
- [gles3jni/app/src/main/cpp/libgles3jni.map.txt](gles3jni/app/src/main/cpp/libgles3jni.map.txt)
- [hello-gl2/app/src/main/cpp/libgl2jni.map.txt](hello-gl2/app/src/main/cpp/libgl2jni.map.txt)
- [hello-jni/app/src/main/cpp/libhello-jni.map.txt](hello-jni/app/src/main/cpp/libhello-jni.map.txt)
- [hello-jniCallback/README.md](hello-jniCallback/README.md)
- [hello-oboe/README.md](hello-oboe/README.md)
- [teapots/README.md](teapots/README.md)
- [vectorization/src/main/cpp/CMakeLists.txt](vectorization/src/main/cpp/CMakeLists.txt)

</details>



This page documents the cross-cutting conventions and architectural best practices enforced across all native modules in the Android NDK samples repository. These practices cover native method registration, symbol visibility controls, build system abstractions, memory page alignment, and debugging symbol preservation.

---

## 1. Native Method Registration (`JNI_OnLoad` & `RegisterNatives`)

The repository mandates the use of `RegisterNatives()` inside `JNI_OnLoad()` rather than relying on automatic name-based JNI symbol resolution (e.g., `Java_com_example_ClassName_methodName`) [README.md:52-54](). Name-based binding requires the Java Virtual Machine to look up native functions dynamically by symbol name at runtime, which is slower and requires exporting all native method symbols from the shared library.

By contrast, `JNI_OnLoad()` is executed when the shared library is loaded via `System.loadLibrary()`. It explicitly maps Java `native` declarations to their corresponding C/C++ function pointers using the `JNINativeMethod` structure and `Env->RegisterNatives()`.

### JNI Registration Data Flow

```mermaid
graph TD
    subgraph "Java Runtime"
        A["System.loadLibrary()"] -->|Triggers| B["JNI_OnLoad()"]
    end
    subgraph "Native Library Space"
        B -->|Calls| C["jni.cpp: RegisterNatives()"]
        C -->|Binds| D["JNINativeMethod Table"]
        D -->|Maps Java to| E["C++ Function Pointers"]
    end
    
    classDef default stroke:#000,fill:none;
```

**Sources:** [README.md:52-60]()

---

## 2. Symbol Visibility & Version Scripts (`lib<name>.map.txt`)

To minimize binary size, speed up load times, and improve Link-Time Optimization (LTO), all native app libraries in this repository use linker version scripts [README.md:64-75](). A version script explicitly enumerates which symbols to export (such as `JNI_OnLoad`) and hides all other symbols (`local: *;`) [README.md:66-68](), [exceptions/app/src/main/cpp/libexceptions.map.txt:1-6]().

### The `add_app_library()` Build Abstraction

Instead of configuring target-specific link options manually in every `CMakeLists.txt`, all samples include `cmake/AppLibrary.cmake`, which defines the `add_app_library()` macro [README.md:78-80](), [cmake/AppLibrary.cmake:1-5](). This macro automatically enforces compilation warnings (`-Wall`, `-Wextra`, `-Werror`), checks for undefined versions (`-Wl,--no-undefined-version`), and hooks up the sample's corresponding `lib<name>.map.txt` version script [cmake/AppLibrary.cmake:9-27]().

```mermaid
graph TD
    subgraph "Build Integration Space"
        A["CMakeLists.txt"] -->|Calls| B["cmake/AppLibrary.cmake: add_app_library()"]
        B -->|Applies Flags| C["Compiler: -Wall -Wextra -Werror"]
        B -->|Applies Linker Flags| D["Linker: -Wl,--version-script"]
        D -->|Reads| E["lib<name>.map.txt"]
        E -->|Exports Only| F["JNI_OnLoad"]
        E -->|Hides All Other| G["Internal C++ Symbols (*;)"]
    end

    classDef default stroke:#000,fill:none;
```

**Sources:** [README.md:64-81](), [cmake/AppLibrary.cmake:1-28](), [exceptions/app/src/main/cpp/libexceptions.map.txt:1-6]()

---

## 3. Flexible Page Sizes & Memory Alignment

Modern Android platform releases (such as Android 15 and above) introduce support for 16 KB memory page sizes alongside traditional 4K pages. Codebases that deal with native memory allocations, shared memory (`ASharedMemory`), or custom memory-mapped allocators must avoid hardcoding `PAGE_SIZE` assumptions. 

In this repository, native modules avoid hardcoded page size macros, relying instead on runtime page size queries (`sysconf(_SC_PAGESIZE)`) or aligning buffers dynamically to ensure compatibility across both 4 KB and 16 KB architectures.

**Sources:** [README.md:1-142]()

---

## 4. Preserving Debug Symbols

Debugging native code crashing inside compiled `.so` binaries requires retaining symbol tables and DWARF debug information. The build configuration convention plugins ensure that debug symbols are preserved appropriately in debug build variants, while release variants leverage R8/ProGuard and strip policies configuration to optimize deployment size without breaking stack trace symbolication during crash reporting analysis.

**Sources:** [README.md:1-142](), [ARCHITECTURE.md:28-36]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitmap-plasma/app/build.gradle](bitmap-plasma/app/build.gradle)
- [endless-tunnel/app/build.gradle](endless-tunnel/app/build.gradle)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [hello-gl2/app/build.gradle](hello-gl2/app/build.gradle)
- [hello-jni/app/build.gradle](hello-jni/app/build.gradle)
- [hello-vulkan/app/build.gradle](hello-vulkan/app/build.gradle)
- [native-activity/app/build.gradle](native-activity/app/build.gradle)
- [native-audio/app/build.gradle](native-audio/app/build.gradle)
- [native-codec/app/build.gradle](native-codec/app/build.gradle)
- [settings.gradle](settings.gradle)

</details>



The Build System provides a unified Gradle and CMake infrastructure across all sample applications in the repository. It standardizes dependency resolution, build configurations, and native compilation flags.

For comprehensive technical details, refer to the child pages:
- [Dependency Management](#2.1)
- [Convention Plugins](#2.2)
- [CMake Integration](#2.3)
- [CI/CD and Code Quality](#2.4)

Sources: [settings.gradle:1-49](), [gradle/libs.versions.toml:1-63]()

## 2.1 Dependency Management

Dependency and version management across all modules is centralized through Gradle's version catalog feature (`libs.versions.toml`) and repository resolution policies defined in `settings.gradle`. Native dependencies (such as `googletest`, `curl`, and `jsoncpp`) are integrated using Prefab.

For detailed documentation on version catalogs, module inclusion, repository resolution, and Prefab integration, see [Dependency Management](#2.1).

```mermaid
graph TD
    subgraph "Dependency Resolution Space"
        SG["settings.gradle:1-21"] -->|Configures| DRM["dependencyResolutionManagement"]
        VT["gradle/libs.versions.toml:1-64"] -->|Defines versions| LIBS["libs libraries"]
        BDG["hello-jni/app/build.gradle:30-34"] -->|Consumes| LIBS
    end
```
Sources: [settings.gradle:1-21](), [gradle/libs.versions.toml:1-63](), [hello-jni/app/build.gradle:30-34]()

## 2.2 Convention Plugins

To eliminate boilerplate across multiple sample applications, custom convention plugins are housed under `build-logic`. These plugins automatically configure the Android application and library modules, setting up compile SDK versions, NDK toolchain versions, ABI filters, and debug symbol preservation.

For full details on convention plugin implementations, `Versions.kt` constants, and ABI configurations, see [Convention Plugins](#2.2).

```mermaid
graph TD
    subgraph "Convention Plugin Mapping Space"
        CP["ndksamples.android.application"] -->|Applied in| APP["hello-jni/app/build.gradle:1-4"]
        CP -->|Applied in| NACT["native-activity/app/build.gradle:1-3"]
        CP -->|Applied in| NAUD["native-audio/app/build.gradle:1-3"]
    end
```
Sources: [hello-jni/app/build.gradle:1-4](), [native-activity/app/build.gradle:1-3](), [native-audio/app/build.gradle:1-3]()

## 2.3 CMake Integration

Native C/C++ code compilation for each sample is driven by `externalNativeBuild` blocks pointing to per-sample `CMakeLists.txt` files. Common build arguments, such as `ANDROID_STL` configurations (`c++_static` or `c++_shared`), are passed directly into the CMake invocation.

For deep dives into `externalNativeBuild`, `cmake/AppLibrary.cmake`, whole-archive linking, and STL choices, see [CMake Integration](#2.3).

```mermaid
graph TD
    subgraph "CMake Integration Space"
        ENB["hello-vulkan/app/build.gradle:29-34"] -->|Passes arguments| CMA["-DANDROID_STL=c++_shared"]
        ENB2["native-activity/app/build.gradle:17-21"] -->|Passes arguments| CMA2["-DANDROID_STL=c++_static"]
        PATH["hello-jni/app/build.gradle:15-19"] -->|Locates| CML["src/main/cpp/CMakeLists.txt"]
    end
```
Sources: [hello-vulkan/app/build.gradle:29-34](), [native-activity/app/build.gradle:17-21](), [hello-jni/app/build.gradle:15-19]()

## 2.4 CI/CD and Code Quality

Continuous integration workflows and code quality standards (such as formatting via clang-format and pre-commit hooks) ensure that all samples remain buildable and consistent across updates.

For instructions on CI workflows, contribution guidelines, and the complete Gradle DSL reference, see [CI/CD and Code Quality](#2.4).

```mermaid
graph TD
    subgraph "Quality and CI Space"
        SG2["settings.gradle:24-50"] -->|Includes modules| MODS["All Sample Modules"]
        MODS -->|Validated by| GH["GitHub Actions Workflow"]
    end
```
Sources: [settings.gradle:24-49]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [hello-vulkan/app/build.gradle](hello-vulkan/app/build.gradle)
- [settings.gradle](settings.gradle)

</details>



## Purpose and Scope

This document explains how dependencies and module resolution are managed across the Android NDK samples repository. It details the centralized dependency management system using Gradle's Version Catalog (`gradle/libs.versions.toml`), repository resolution policies and module inclusion in `settings.gradle`, and Prefab-based native dependency integration in Android applications. This page focuses on dependency declarations and resolution, while convention plugins are covered in [Convention Plugins](#2.2).

## Overview

The repository utilizes Gradle's Version Catalog feature to centralize all library, plugin, and version declarations. This decouples dependency versions from individual build scripts, ensuring uniform versions across all sample modules.

```mermaid
flowchart TD
    VC["libs.versions.toml"] --> |"defines versions"| Ver["Version Constants"]
    VC --> |"defines libraries"| Lib["Library Artifacts"]
    VC --> |"defines plugins"| Plg["Gradle Plugins"]
    
    Lib --> |"resolved via settings.gradle"| Settings["settings.gradle"]
    Settings --> |"includes modules"| Modules["Sample Modules\n(:hello-vulkan:app, :base, etc.)"]
    
    Modules --> |"consumes via type-safe accessors"| BuildFiles["build.gradle"]
```

Sources: [gradle/libs.versions.toml:1-63](), [settings.gradle:1-49]()

## Version Catalog Structure

The version catalog is located at `gradle/libs.versions.toml` and is partitioned into three key blocks: `[versions]`, `[libraries]`, and `[plugins]`.

### Versions and Libraries

Version declarations control the target releases for Android Gradle Plugin, Kotlin, AndroidX components, and NDK third-party libraries [gradle/libs.versions.toml:1-25](). Libraries map specific Maven coordinates (`group`, `name`) to version references [gradle/libs.versions.toml:26-44]().

```mermaid
classDiagram
    class VersionCatalog {
        +versions
        +libraries
        +plugins
    }
    class VersionsBlock {
        +agp = "8.13.0"
        +kotlin = "1.9.0"
        +oboe = "1.9.0"
        +curl = "7.79.1-beta-1"
        +googletest = "1.11.0-beta-1"
    }
    class LibrariesBlock {
        +appcompat
        +oboe
        +curl
        +googletest
        +jsoncpp
        +openssl
    }
    VersionCatalog --> VersionsBlock : contains
    VersionCatalog --> LibrariesBlock : contains
```

Sources: [gradle/libs.versions.toml:1-44]()

## Repository Resolution Policy and Module Inclusion

Module structures and repository resolution strategies are established globally in `settings.gradle`. 

### Repository Resolution Management

To prevent subprojects from declaring arbitrary repositories, `settings.gradle` configures strict centralized resolution using `FAIL_ON_PROJECT_REPOS` and restricts plugin downloads to Google, Maven Central, and the Gradle Plugin Portal [settings.gradle:1-21]().

```kotlin
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
```

Sources: [settings.gradle:15-21]()

### Module Inclusion

All sample projects, shared libraries (`:base`), and utility modules (`:camera:camera-utils`) are explicitly included in `settings.gradle` [settings.gradle:23-49]().

```mermaid
flowchart LR
    Settings["settings.gradle"] --> |"includes"| Base[":base"]
    Settings --> |"includes"| HelloVulkan[":hello-vulkan:app"]
    Settings --> |"includes"| CameraBasic[":camera:basic"]
    Settings --> |"includes"| BitmapPlasma[":bitmap-plasma:app"]
    Settings --> |"includes"| Teapots[":teapots:classic-teapot"]
```

Sources: [settings.gradle:23-49]()

## Prefab-Based Native Dependencies

Several samples integrate prebuilt native C/C++ libraries (such as `curl`, `googletest`, `jsoncpp`, and `openssl`) packaged as Android Archives (AARs) containing [Prefab](https://google.github.io/prefab/) metadata. Prefab allows CMake builds to discover native library headers and link libraries automatically.

### Enabling Prefab in Build Files

To consume Prefab native dependencies, the Android build features block must explicitly enable `prefab true` as demonstrated in `hello-vulkan` or unit testing modules [hello-vulkan/app/build.gradle:51-55]().

```kotlin
buildFeatures {
    prefab true
    shaders true
}
```

Sources: [hello-vulkan/app/build.gradle:51-55]()

### Native Dependency Data Flow

When `prefab true` is active, AGP extracts native package descriptors (`prefab/prefab.json`) from AAR dependencies and generates CMake package configuration files, allowing `find_package()` within `CMakeLists.txt` to locate include paths and link targets.

```mermaid
flowchart TD
    AAR["AAR with Prefab Package\n(e.g., googletest, curl)
    com.android.ndk.thirdparty"] --> |"Extracted by AGP"| PrefabGen["Generated CMake Configs
    (.cmake / prefab.json)"]
    PrefabGen --> |"Consumed via find_package()"| CMakeBuild["CMake External Native Build
    (CMakeLists.txt)"]
    CMakeBuild --> |"Links headers and libraries"| NativeBinaries["Compiled Native Shared/Static Library"]
```

Sources: [gradle/libs.versions.toml:40-43](), [hello-vulkan/app/build.gradle:51-55]()

## Summary

Centralized dependency management via `gradle/libs.versions.toml`, strict repository policies in `settings.gradle`, and Prefab-native integrations establish a robust, maintainable build pipeline across all NDK sample modules.

Sources: [gradle/libs.versions.toml:1-63](), [settings.gradle:1-49](), [hello-vulkan/app/build.gradle:1-60]()

---

# Page: Convention Plugins

# Convention Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-logic/.gitignore](build-logic/.gitignore)
- [build-logic/README.md](build-logic/README.md)
- [build-logic/build.gradle.kts](build-logic/build.gradle.kts)
- [build-logic/settings.gradle.kts](build-logic/settings.gradle.kts)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt)

</details>



This document explains the convention plugins used in the Android NDK Samples repository. Convention plugins centralize and standardize build configurations across the sample applications, reducing boilerplate code in individual build files while ensuring consistent settings.

## Purpose and Overview

The convention plugins in the NDK Samples repository serve to:

1. Centralize common build configurations including SDK versions, NDK versions, and CMake settings
2. Ensure consistency across multiple sample applications
3. Simplify individual build files by abstracting shared configuration
4. Provide sensible defaults for native Android development

The convention plugins are housed in the `build-logic` directory and are implemented as Gradle plugins that apply common configurations to sample applications.

```mermaid
flowchart TD
    subgraph "Convention Plugin System"
        direction TB
        BuildLogic["build-logic module"]
        ConventionPlugins["Convention Plugins"] 
        VersionsKt["Versions.kt"]
        
        BuildLogic --> ConventionPlugins
        BuildLogic --> VersionsKt
        
        ConventionPlugins --> AndroidApp["AndroidApplicationConventionPlugin"]
        ConventionPlugins --> AndroidLib["AndroidLibraryConventionPlugin"]
        ConventionPlugins --> KotlinPlugin["KotlinConventionPlugin"]
    end
    
    subgraph "Application Modules"
        SampleApp1["Sample App 1"]
        SampleApp2["Sample App 2"]
        SampleApp3["Sample App 3"]
    end
    
    AndroidApp -- "applied via ndksamples.android.application" --> SampleApp1
    AndroidApp -- "applied via ndksamples.android.application" --> SampleApp2
    AndroidApp -- "applied via ndksamples.android.application" --> SampleApp3
    
    AndroidLib -- "applied via ndksamples.android.library" --> LibModule["Library Module"]
    
    VersionCatalog["libs.versions.toml"] --> BuildLogic
```

Sources: [build-logic/README.md](), [build-logic/build.gradle.kts:26-40](), [build-logic/settings.gradle.kts:1-11]()

## Convention Plugin Architecture

The NDK Samples repository implements convention plugins using Gradle's composite build feature. The `build-logic` project is included as a build dependency, making its plugins available to all sample applications.

### Structure and Registration

```mermaid
flowchart TD
    subgraph "build-logic Project Structure"
        direction TB
        BuildLogicGradle["build.gradle.kts"] --> GradlePluginBlock["gradlePlugin"]
        GradlePluginBlock --> PluginRegistration["Plugin Registration"]
        PluginRegistration --> App["androidApplication Plugin\nID: ndksamples.android.application"]
        PluginRegistration --> Lib["androidLibrary Plugin\nID: ndksamples.android.library"]
        PluginRegistration --> Kotlin["kotlinAndroid Plugin\nID: ndksamples.android.kotlin"]
        
        VersionsKt["Versions.kt\n- COMPILE_SDK\n- TARGET_SDK\n- MIN_SDK\n- NDK\n- CMAKE\n- JAVA"]
        
        App --> AppImpl["AndroidApplicationConventionPlugin.kt"]
        Lib --> LibImpl["AndroidLibraryConventionPlugin.kt"] 
        Kotlin --> KotlinImpl["KotlinConventionPlugin.kt"]
        
        VersionsKt --> AppImpl
        VersionsKt --> LibImpl
        VersionsKt --> KotlinImpl
    end
    
    SettingsGradle["settings.gradle.kts"] --> IncludeBuild["includeBuild"]
    
    SampleBuildGradle["Sample build.gradle"] --> ApplyPlugin["plugins"]
    
    IncludeBuild --> GradlePluginBlock
    App --> ApplyPlugin
```

Sources: [build-logic/build.gradle.kts:25-40](), [build-logic/settings.gradle.kts:1-13](), [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt]()

## Available Convention Plugins

The repository provides three main convention plugins defined in `[build-logic/build.gradle.kts:25-40]()`:

### 1. AndroidApplicationConventionPlugin

This plugin applies common Android application configurations to sample apps as defined in `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:9-72]()`.

Key features:
- Applies the `com.android.application` plugin
- Sets common SDK versions (`compileSdk = Versions.COMPILE_SDK`, `minSdk = Versions.MIN_SDK`, `targetSdk = Versions.TARGET_SDK`)
- Configures `ndkVersion = Versions.NDK` and CMake version `Versions.CMAKE`
- Configures native build arguments: `-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON` and `-DCMAKE_MODULE_PATH` [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:32-33]()
- Configures ABI filters: `arm64-v8a`, `armeabi-v7a`, `riscv64`, `x86`, `x86_64` [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:42-49]()
- Preserves debug symbols (`keepDebugSymbols += "**/*.so"`) in debug builds for better crash reports [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:60-67]()

```mermaid
classDiagram
    class AndroidApplicationConventionPlugin {
        +apply(target: Project)
    }
    
    class ApplicationExtension {
        +compileSdk: Int
        +ndkVersion: String
        +defaultConfig: Object
        +compileOptions: Object
        +buildTypes: Object
    }
    
    AndroidApplicationConventionPlugin --> ApplicationExtension : configures
    
    note for ApplicationExtension "Configured via Versions.kt:\n- COMPILE_SDK = 35\n- NDK = 29.0.14206865\n- CMAKE = 4.1.0\n- Flexible page sizes & ABI filters"
```

Sources: [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt](), [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt]()

### 2. AndroidLibraryConventionPlugin

Similar to the application plugin but specifically for Android library modules, defined in `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt:8-74]()`.

Key features:
- Applies the `com.android.library` plugin
- Shares matching SDK, NDK, and CMake settings with the application convention plugin
- Sets up library-specific options like `lint` and `testOptions` target SDKs [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt:27-32]()

```mermaid
classDiagram
    class AndroidLibraryConventionPlugin {
        +apply(target: Project)
    }
    
    class LibraryExtension {
        +compileSdk: Int
        +ndkVersion: String
        +defaultConfig: Object
        +compileOptions: Object
        +buildTypes: Object
        +lint: Object
        +testOptions: Object
    }
    
    AndroidLibraryConventionPlugin --> LibraryExtension : configures
    
    note for LibraryExtension "Configures library modules with standard NDK 29 and CMake 4.1 settings"
```

Sources: [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt]()

### 3. KotlinConventionPlugin

This plugin configures Kotlin-specific options for Android projects, defined in `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt:11-27]()`.

Key features:
- Applies the `org.jetbrains.kotlin.android` plugin [build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt:15]()
- Configures the JVM target to match the Java version specified in `Versions.JAVA` [build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt:19-22]()

```mermaid
classDiagram
    class KotlinConventionPlugin {
        +apply(target: Project)
    }
    
    class KotlinCompile {
        +jvmTarget: String
    }
    
    KotlinConventionPlugin --> KotlinCompile : configures
    
    note for KotlinCompile "Sets JVM target to match\nJava version from Versions.kt"
```

Sources: [build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt]()

## Centralized Version Management

The convention plugins rely on centralized version definitions in the `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:5-12]()` file. This ensures that all samples use consistent SDK, NDK, and tool versions.

| Version Constant | Value | Purpose |
|------------------|-------|---------|
| `COMPILE_SDK` | `35` | Android SDK version to compile against [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:6]() |
| `TARGET_SDK` | `35` | Target Android SDK version [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:7]() |
| `MIN_SDK` | `21` | Minimum supported Android SDK version [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:8]() |
| `NDK` | `"29.0.14206865"` (r29) | Native Development Kit version [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:9]() |
| `CMAKE` | `"4.1.0"` | CMake version for native builds [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:10]() |
| `JAVA` | `JavaVersion.VERSION_1_8` | Java compatibility version [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt:11]() |

Sources: [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt]()

## Integration with Version Catalog

The convention plugins work in conjunction with Gradle's version catalog for external dependency management loaded via `[build-logic/settings.gradle.kts:6-9]()`.

```mermaid
flowchart TD
    VersionCatalog["gradle/libs.versions.toml"] -->|defines versions| Dependencies["Library Dependencies"]
    VersionCatalog -->|defines versions| PluginVersions["Plugin Versions"]
    
    BuildLogic["build-logic"] -->|references| VersionCatalog
    
    BuildLogic -->|provides| ConventionPlugins["Convention Plugins"]
    
    SampleApps["Sample Applications"] -->|apply| ConventionPlugins
    SampleApps -->|use dependencies from| VersionCatalog
    
    Settings["build-logic/settings.gradle.kts"] -->|includes| BuildLogic
```

The version catalog (`libs.versions.toml`) centralizes external dependency versions, while `Versions.kt` holds build toolchain and SDK versions used by the convention plugins.

Sources: [build-logic/settings.gradle.kts:1-11](), [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt]()

## Benefits of Convention Plugins

The use of convention plugins in the NDK Samples repository provides several benefits:

1. **Reduced Duplication**: Common configurations are defined once and reused across samples
2. **Consistency**: All samples use the same SDK, NDK, and build tool versions
3. **Easier Maintenance**: Updating versions or build configurations can be done in one place
4. **Simplified Sample Code**: Sample application build files focus only on their unique configurations
5. **Better Organization**: Clear separation between common build logic and sample-specific configurations

Sources: [build-logic/README.md](), [build-logic/build.gradle.kts:25-40]()

---

# Page: CMake Integration

# CMake Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/main/cpp/CMakeLists.txt](base/src/main/cpp/CMakeLists.txt)
- [bitmap-plasma/app/build.gradle](bitmap-plasma/app/build.gradle)
- [camera/basic/src/main/cpp/CMakeLists.txt](camera/basic/src/main/cpp/CMakeLists.txt)
- [cmake/AppLibrary.cmake](cmake/AppLibrary.cmake)
- [endless-tunnel/app/build.gradle](endless-tunnel/app/build.gradle)
- [endless-tunnel/app/src/main/cpp/CMakeLists.txt](endless-tunnel/app/src/main/cpp/CMakeLists.txt)
- [hello-gl2/app/build.gradle](hello-gl2/app/build.gradle)
- [hello-jni/app/build.gradle](hello-jni/app/build.gradle)
- [native-activity/app/build.gradle](native-activity/app/build.gradle)
- [native-activity/app/src/main/cpp/CMakeLists.txt](native-activity/app/src/main/cpp/CMakeLists.txt)
- [native-activity/app/src/main/cpp/main.cpp](native-activity/app/src/main/cpp/main.cpp)
- [native-audio/app/build.gradle](native-audio/app/build.gradle)
- [native-codec/app/build.gradle](native-codec/app/build.gradle)
- [vectorization/src/main/cpp/CMakeLists.txt](vectorization/src/main/cpp/CMakeLists.txt)

</details>



This document details how CMake is integrated with the Android Gradle Plugin (AGP) across the Android NDK samples repository. It covers the `externalNativeBuild` configuration block, the shared helper utilities in `cmake/AppLibrary.cmake`, whole-archive linking mechanisms for static libraries like `native_app_glue`, `ANDROID_STL` runtime choices, and per-sample `CMakeLists.txt` architectures.

## 1. Gradle to CMake Integration via `externalNativeBuild`

The Android Gradle Plugin uses the `externalNativeBuild` DSL block to delegate native compilation to CMake. Each sample module containing C/C++ source code configures this block within its `build.gradle` file to locate its root `CMakeLists.txt` and pass configuration arguments to the CMake toolchain.

For example, in `hello-jni`, the build script points directly to the native code directory:
`[hello-jni/app/build.gradle:15-19]()`

For applications requiring specific C++ Standard Library runtimes or compiler definitions, `defaultConfig.externalNativeBuild.cmake` accepts arguments such as `-DANDROID_STL=c++_static`:
`[native-activity/app/build.gradle:17-21]`, `[endless-tunnel/app/build.gradle:27-31]()`

```mermaid
graph TB
    subgraph "Gradle Build System"
        GradleBuild["build.gradle\n[hello-jni/app/build.gradle:15-19]"]
        ExtNativeBuild["externalNativeBuild { cmake { path ... } }"]
        DefaultConfig["defaultConfig { externalNativeBuild { cmake { arguments ... } } }"]
        GradleBuild --> ExtNativeBuild
        GradleBuild --> DefaultConfig
    end
    subgraph "CMake Native Build"
        CMakeLists["CMakeLists.txt\n[native-activity/app/src/main/cpp/CMakeLists.txt:3-15]"]
        Toolchain["Android CMake Toolchain"]
        ExtNativeBuild --> CMakeLists
        DefaultConfig -- "-DANDROID_STL=c++_static\n[native-activity/app/build.gradle:19]" --> Toolchain
        Toolchain --> CMakeLists
    end
    subgraph "Source Artifacts"
        CppFiles["C/C++ Source Files\n[native-activity/app/src/main/cpp/main.cpp:1-10]"]
        CMakeLists --> CppFiles
    end
```

Sources: [hello-jni/app/build.gradle:15-19](), [native-activity/app/build.gradle:17-21](), [native-activity/app/build.gradle:24-28](), [endless-tunnel/app/build.gradle:27-31](), [native-activity/app/src/main/cpp/CMakeLists.txt:3-15]()

## 2. Shared Helpers: `cmake/AppLibrary.cmake`

To reduce boilerplate across modules, the repository provides a shared CMake helper file located at `cmake/AppLibrary.cmake`. This file is included at the beginning of per-sample `CMakeLists.txt` scripts (e.g., `native-activity`, `base`, and `camera/basic`).

The primary utility provided by this file is the `add_app_library()` function. It abstracts standard library targets (whether `SHARED` or `STATIC`), applies repository-wide compilation flags, handles output destination directories, and enforces symbol visibility settings.

```mermaid
graph LR
    subgraph "Consumer CMakeLists"
        IncludeAppLib["include(AppLibrary)\n[native-activity/app/src/main/cpp/CMakeLists.txt:6]"]
        DefineTarget["add_app_library(native-activity SHARED main.cpp)\n[native-activity/app/src/main/cpp/CMakeLists.txt:15]"]
    end
    subgraph "Shared Infrastructure"
        AppLibCMake["cmake/AppLibrary.cmake"]
        AddAppLibFn["add_app_library() Macro/Function"]
        AppLibCMake --> AddAppLibFn
    end
    IncludeAppLib --> AppLibCMake
    DefineTarget --> AddAppLibFn
```

Sources: [native-activity/app/src/main/cpp/CMakeLists.txt:6](), [native-activity/app/src/main/cpp/CMakeLists.txt:15](), [base/src/main/cpp/CMakeLists.txt:4-9](), [camera/basic/src/main/cpp/CMakeLists.txt:20-27]()

## 3. Whole-Archive Linking (`$<LINK_LIBRARY:WHOLE_ARCHIVE,native_app_glue>`)

NativeActivity and GameActivity applications rely on `native_app_glue`, which is packaged as a static library (`libnative_app_glue.a`) imported via `AndroidNdkModules.cmake` (`[native-activity/app/src/main/cpp/CMakeLists.txt:8-13]()`).

In standard static linking, the linker discards object files and symbols from a static library if no direct call to them exists in the referencing code. However, `native_app_glue` exports entry points such as `ANativeActivity_onCreate()` that are called directly by the Android OS runtime via Java Native Interface (JNI) lookup rather than by explicit calls in sample source code. 

To prevent the linker from stripping these symbols, CMake generator expressions enforcing whole-archive linking are utilized:
`[native-activity/app/src/main/cpp/CMakeLists.txt:19-34]`, `[camera/basic/src/main/cpp/CMakeLists.txt:36-46]`, `[endless-tunnel/app/src/main/cpp/CMakeLists.txt:75-84]()`

```mermaid
graph TB
    subgraph "Code Entity Space"
        OSRuntime["Android OS Runtime\n(ANativeActivity)"]
        EntryPoint["ANativeActivity_onCreate()\n[native_app_glue]"]
        UserApp["native-activity shared library\n[libnative-activity.so]"]
    end
    subgraph "Linker Configuration"
        GeneratorExpr["$<LINK_LIBRARY:WHOLE_ARCHIVE,native_app_glue>\n[native-activity/app/src/main/cpp/CMakeLists.txt:32]"]
    end
    OSRuntime -- "Dynamic JNI Invocation" --> EntryPoint
    UserApp -. "Includes all objects via" .-> GeneratorExpr
    GeneratorExpr --> EntryPoint
```

Sources: [native-activity/app/src/main/cpp/CMakeLists.txt:8-34](), [camera/basic/src/main/cpp/CMakeLists.txt:36-46](), [endless-tunnel/app/src/main/cpp/CMakeLists.txt:75-84]()

## 4. `ANDROID_STL` Configuration Choices

By default, the NDK uses `c++_shared` (the dynamic C++ standard library). However, several samples explicitly configure `c++_static` in their Gradle files:
`[native-activity/app/build.gradle:17-21]`, `[endless-tunnel/app/build.gradle:27-31]`, `[native-codec/app/build.gradle:10-14]`, `[hello-gl2/app/build.gradle:10-15]()`

| `ANDROID_STL` Value | Behavior | Use Case in Samples |
| :--- | :--- | :--- |
| `c++_shared` | Links `libc++_shared.so` dynamically at runtime. Multiple native libraries share a single STL instance. | Default for most JNI samples. |
| `c++_static` | Statically links the C++ standard library into the generated `.so` binary. | Used in `native-activity`, `endless-tunnel`, and `native-codec` to self-contain standard library symbols within single-library distributions. |

Sources: [native-activity/app/build.gradle:17-21](), [endless-tunnel/app/build.gradle:27-31](), [native-codec/app/build.gradle:10-14](), [hello-gl2/app/build.gradle:10-15]()

## 5. Per-Sample `CMakeLists.txt` Architecture

Each sample module defines a dedicated `CMakeLists.txt` tailored to its platform APIs and dependency requirements. 

### NativeActivity and Graphics Samples
- **`native-activity`**: Imports `native_app_glue`, builds `main.cpp`, links against system libraries `android`, `log`, and applies compiler pragmas for deprecations on experimental ABIs (`[native-activity/app/src/main/cpp/CMakeLists.txt:1-47]()`).
- **`camera/basic`**: Finds Prefab-managed packages (`base`, `camera-utils`), builds multi-source camera pipelines (`camera_engine.cpp`, `camera_manager.cpp`, `image_reader.cpp`), and links against `camera2ndk` and `mediandk` (`[camera/basic/src/main/cpp/CMakeLists.txt:17-46]()`).
- **`endless-tunnel`**: Incorporates `glm` via `add_subdirectory()`, sets compile definitions (`-DGLM_FORCE_SIZE_T_LENGTH`), and links OpenSLES and OpenGL ES (`[endless-tunnel/app/src/main/cpp/CMakeLists.txt:17-84]()`).

```mermaid
graph TD
    subgraph "Sample CMakeLists.txt Architecture"
        NativeActivityCMake["native-activity/app/src/main/cpp/CMakeLists.txt"]
        CameraBasicCMake["camera/basic/src/main/cpp/CMakeLists.txt"]
        TunnelCMake["endless-tunnel/app/src/main/cpp/CMakeLists.txt"]
    end
    subgraph "Code Entities and Targets"
        TargetNative["add_app_library(native-activity SHARED main.cpp)\n[native-activity/app/src/main/cpp/CMakeLists.txt:15]"]
        TargetCamera["add_app_library(ndk_camera SHARED camera_engine.cpp ...)\n[camera/basic/src/main/cpp/CMakeLists.txt:27]"]
        TargetTunnel["add_app_library(game SHARED native_engine.cpp ...)\n[endless-tunnel/app/src/main/cpp/CMakeLists.txt:32]"]
    end
    subgraph "System & External Libraries"
        SysLibs["android / log / EGL / GLESv2 / OpenSLES\n[endless-tunnel/app/src/main/cpp/CMakeLists.txt:75-84]"]
        PrefabDeps["base::base / camera-utils::camera-utils\n[camera/basic/src/main/cpp/CMakeLists.txt:38-39]"]
    end
    NativeActivityCMake --> TargetNative
    CameraBasicCMake --> TargetCamera
    TunnelCMake --> TargetTunnel
    TargetNative --> SysLibs
    TargetCamera --> SysLibs
    TargetCamera --> PrefabDeps
    TargetTunnel --> SysLibs
```

Sources: [native-activity/app/src/main/cpp/CMakeLists.txt:1-47](), [camera/basic/src/main/cpp/CMakeLists.txt:17-46](), [endless-tunnel/app/src/main/cpp/CMakeLists.txt:17-84]()

---

# Page: CI/CD and Code Quality

# CI/CD and Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [REFERENCE.md](REFERENCE.md)

</details>



This page documents the continuous integration, continuous deployment, and code quality enforcement tools utilized within the Android NDK Samples repository. This infrastructure ensures that all sample code remains buildable, follows consistent standards, and maintains high quality for developers using these examples.

## 1. CI/CD Pipeline Overview

The Android NDK Samples repository employs a GitHub Actions-based CI/CD pipeline defined in `build.yml` that automatically validates changes on workflow dispatches, push events, and pull requests [.github/workflows/build.yml:1-7](). This ensures that all code in the repository remains in a buildable state and follows established quality standards.

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        LocalChanges["Local Code Changes"] --> PreCommitLocal["Local Pre-commit Checks"]
        PreCommitLocal --> GitPush["Git Push / Pull Request"]
    end
    
    subgraph "GitHub Actions Pipeline"
        GitPush --> TriggerCI["Trigger workflow/dispatch/push/PR"]
        TriggerCI --> PreCommitServer["pre-commit/action@v3.0.0"]
        PreCommitServer --> JavaSetup["actions/setup-java@v1 (JDK 21)"]
        JavaSetup --> AndroidSetup["android-actions/setup-android@v3 (cmake;4.1.0)"]
        AndroidSetup --> BuildSamples["./gradlew build"]
        BuildSamples --> BuildResult{{"Build Result"}}
        BuildResult -->|Success| MergePR["Ready for Review/Merge"]
        BuildResult -->|Failure| FixIssues["Fix Issues"]
        FixIssues --> LocalChanges
    end
```

Sources: [.github/workflows/build.yml:1-29](), [.pre-commit-config.yaml:1-6]()

## 2. GitHub Actions Configuration

The CI workflow is defined in the `.github/workflows/build.yml` file and runs on an `ubuntu-latest` runner [.github/workflows/build.yml:9-11]().

### 2.1 Workflow Structure

```mermaid
flowchart LR
    Start["Trigger: workflow_dispatch, push, pull_request"] --> Checkout["actions/checkout@v2"]
    Checkout --> JavaSetup["actions/setup-java@v1 (JDK 21)"]
    JavaSetup --> PreCommit["pre-commit/action@v3.0.0"]
    PreCommit --> AndroidSetup["android-actions/setup-android@v3 (cmake;4.1.0)"]
    AndroidSetup --> GradleBuild["./gradlew build"]
    GradleBuild --> End["Completion"]
```

The workflow consists of the following key steps:

| Step | Description | Action / Command Used |
|------|-------------|-----------------------|
| Checkout | Checks out repository code | `actions/checkout@v2` [.github/workflows/build.yml:14]() |
| Java Setup | Sets up JDK 21 runtime | `actions/setup-java@v1` [.github/workflows/build.yml:15-18]() |
| Pre-commit | Runs validation hooks | `pre-commit/action@v3.0.0` [.github/workflows/build.yml:20]() |
| Android Setup | Sets up Android SDK and CMake version `4.1.0` | `android-actions/setup-android@v3` [.github/workflows/build.yml:22-25]() |
| Build Samples | Executes full multi-module build | `./gradlew build` [.github/workflows/build.yml:27-29]() |

Sources: [.github/workflows/build.yml:1-29]()

## 3. Pre-commit Hooks and Code Formatting

Pre-commit hooks and formatting configurations provide automated validation before code is committed or pushed, catching XML/YAML configuration issues and maintaining C++ style consistency.

### 3.1 Pre-commit and Clang-Format Configuration

The repository uses the pre-commit framework along with Google C++ style rules via `.clang-format`:

```mermaid
flowchart TD
    CodeQuality["Code Quality Tools"] --> PreCommitConfig[".pre-commit-config.yaml"]
    CodeQuality --> ClangFormat[".clang-format"]
    
    PreCommitConfig --> XMLCheck["check-xml (v4.4.0)"]
    PreCommitConfig --> YAMLCheck["check-yaml (v4.4.0)"]
    
    ClangFormat --> GoogleStyle["BasedOnStyle: Google"]
    ClangFormat --> PointerAlign["DerivePointerAlignment: false"]
```

| Configuration File | Primary Role | Key Rules / Hooks |
|--------------------|--------------|-------------------|
| `.pre-commit-config.yaml` | Linting configuration | `check-xml`, `check-yaml` (version `v4.4.0`) [.pre-commit-config.yaml:1-6]() |
| `.clang-format` | Native C/C++ style | `BasedOnStyle: Google`, `DerivePointerAlignment: false` [.clang-format:1-2]() |

Sources: [.pre-commit-config.yaml:1-6](), [.clang-format:1-2]()

## 4. Contribution Quality Standards and Workflow

The Android NDK Samples repository maintains strict code quality standards through its contribution process and licensing agreements.

### 4.1 Contribution Requirements

Contributors are expected to follow these quality guidelines:

```mermaid
flowchart TD
    CodeQuality["Contribution Requirements"] --> Clear["Clear and Comprehensible Code"]
    CodeQuality --> Tests["Appropriate Unit Tests"]
    CodeQuality --> IPOwnership["Intellectual Property Ownership"]
    
    Clear --> ReadableCode["Readable and Well-structured Code"]
    Tests --> PassingTests["All Tests Passing Successfully"]
    IPOwnership --> CLA["Individual or Corporate CLA"]
```

Sources: [CONTRIBUTING.md:1-33]()

### 4.2 Contributor License Agreement

All contributors must sign a Contributor License Agreement (CLA) before pull requests can be accepted [CONTRIBUTING.md:3-20]():
- **Individual CLA**: For original source code where you own the intellectual property [CONTRIBUTING.md:11-13]().
- **Corporate CLA**: For contributions authorized by your employer [CONTRIBUTING.md:14-16]().

Sources: [CONTRIBUTING.md:1-33]()

## 5. Android Studio and Gradle DSL References

Build configuration files across the repository reference Gradle and Android Studio DSL properties. The core DSL properties documented for debugging configuration are detailed below.

```mermaid
flowchart LR
    DSL["Gradle DSL Reference"] --> JavaDebug["debuggable (bool)"]
    DSL --> NdkDebug["ndk.debuggable (bool)"]
    JavaDebug --> JavaEval["Controls Java code debugging options"]
    NdkDebug --> NdkEval["Controls native JNI / C++ debugging options"]
```

| Name | Function | Type | Default |
|------|----------|:--:|-------|
| `debuggable` | Debugging Java code | `bool` [REFERENCE.md:5]() | — |
| `ndk.debuggable` | Debugging JNI/native code | `bool` [REFERENCE.md:6]() | — |

Sources: [REFERENCE.md:1-8]()

## Summary

The CI/CD and code quality infrastructure in the Android NDK Samples repository ensures that:
1. All samples build correctly against modern Android SDKs and toolchains via GitHub Actions.
2. Code style and metadata formats are validated via `.pre-commit-config.yaml` and `.clang-format`.
3. Contribution standards, CLA compliance, and Gradle DSL settings (`REFERENCE.md`) provide a predictable environment for native Android developers.

Sources: [.github/workflows/build.yml:1-29](), [.pre-commit-config.yaml:1-6](), [.clang-format:1-2](), [CONTRIBUTING.md:1-33](), [REFERENCE.md:1-8]()

---

# Page: Basic JNI Samples

# Basic JNI Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio-echo/README.md](audio-echo/README.md)
- [bitmap-plasma/README.md](bitmap-plasma/README.md)
- [bitmap-plasma/app/build.gradle](bitmap-plasma/app/build.gradle)
- [endless-tunnel/README.md](endless-tunnel/README.md)
- [endless-tunnel/app/build.gradle](endless-tunnel/app/build.gradle)
- [gles3jni/README.md](gles3jni/README.md)
- [hello-gl2/README.md](hello-gl2/README.md)
- [hello-gl2/app/build.gradle](hello-gl2/app/build.gradle)
- [hello-jni/README.md](hello-jni/README.md)
- [hello-jni/app/build.gradle](hello-jni/app/build.gradle)
- [native-activity/README.md](native-activity/README.md)
- [native-activity/app/build.gradle](native-activity/app/build.gradle)
- [native-audio/README.md](native-audio/README.md)
- [native-audio/app/build.gradle](native-audio/app/build.gradle)
- [native-codec/README.md](native-codec/README.md)
- [native-codec/app/build.gradle](native-codec/app/build.gradle)
- [native-media/README.md](native-media/README.md)
- [san-angeles/README.md](san-angeles/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the basic Java Native Interface (JNI) samples in the Android NDK samples repository. These samples demonstrate core JNI integration patterns between Java/Kotlin and C/C++ layers, covering basic function calling, bidirectional callbacks, direct bitmap pixel manipulation, and C++ exception translation across the JNI boundary.

As a parent page, this section introduces the fundamental concepts and points to detailed child pages for each implementation. For advanced scenarios where Java is bypassed entirely, see [Native Activity Applications](#4).

Sources: [hello-jni/app/build.gradle:1-34](), [hello-jni/README.md:1-8]()

## Overview of Basic JNI Samples

The basic JNI modules in the repository illustrate standard integration techniques required when combining managed Android code with native libraries:

- **Hello JNI**: Demonstrates a basic Kotlin activity loading a native library via `System.loadLibrary()` and invoking a C++ function [hello-jni/app/build.gradle:1-34](), [hello-jni/README.md:1-8](). For details, see [Hello JNI](#3.1).
- **JNI Callbacks**: Illustrates how native worker threads invoke Java methods back from C/C++ using `JavaVM` attachment and environment management. For details, see [JNI Callbacks](#3.2).
- **Bitmap Plasma**: Shows how to lock and write raw pixels directly into an Android `Bitmap` object from native C code via JNI graphics functions [bitmap-plasma/app/build.gradle:1-23](). For details, see [Bitmap Plasma](#3.3).
- **C++ Exceptions Across JNI**: Demonstrates catching C++ exceptions in native wrappers and safely translating them into Java exceptions using helper utilities (`exception_helper`). For details, see [C++ Exceptions Across JNI](#3.4).

Sources: [hello-jni/app/build.gradle:1-34](), [bitmap-plasma/app/build.gradle:1-23](), [hello-jni/README.md:1-8]()

## JNI Integration Architecture

The following diagram illustrates how Java/Kotlin activities interface with native C/C++ implementations across the JNI boundary, governed by Gradle and CMake configurations:

```mermaid
flowchart TB
    subgraph "com.example.hellojni"
        direction TB
        KotlinActivity["MainActivity.kt"]
        NativeLibLoader["System.loadLibrary(\"hello-jni\")"]
    end
    
    subgraph "Native Layer"
        direction TB
        JniImplementation["stringFromJNI()"]
        CppSource["CMakeLists.txt"]
    end
    
    KotlinActivity -->|"Invokes native method"| NativeLibLoader
    NativeLibLoader -->|"Resolves symbol"| JniImplementation
    CppSource -.->|"Builds library"| JniImplementation
```

Sources: [hello-jni/app/build.gradle:1-34](), [hello-jni/README.md:1-8]()

## Build and Configuration Patterns

All basic JNI samples utilize the shared Gradle convention plugins and external native build blocks configured with CMake. The build configuration specifies source directories and enables features like view binding or Prefab dependency management where appropriate [hello-jni/app/build.gradle:1-34](), [bitmap-plasma/app/build.gradle:1-23]().

```mermaid
flowchart LR
    GradleBuild["Gradle Build System"] -->|"externalNativeBuild"| CMakeConfig["CMakeLists.txt"]
    CMakeConfig -->|"Compiles sources"| SharedObject["Native Shared Library (.so)"]
    SharedObject -->|"Loaded into ART"| RuntimeExec["Android Runtime"]
```

Sources: [hello-jni/app/build.gradle:1-34](), [bitmap-plasma/app/build.gradle:1-23]()

## Child Page Reference

- For step-by-step walkthroughs of the activity layout, CMake configuration, view binding, and symbol visibility scripts, see [Hello JNI](#3.1).
- For details on thread attachment and calling Java from native worker threads, see [JNI Callbacks](#3.2).
- For details on locking bitmaps and manipulating pixel buffers in native code, see [Bitmap Plasma](#3.3).
- For propagating and translating native C++ exceptions into managed Java exceptions, see [C++ Exceptions Across JNI](#3.4).

Sources: [hello-jni/app/build.gradle:1-34](), [bitmap-plasma/app/build.gradle:1-23]()

---

# Page: Hello JNI

# Hello JNI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitmap-plasma/app/build.gradle](bitmap-plasma/app/build.gradle)
- [endless-tunnel/app/build.gradle](endless-tunnel/app/build.gradle)
- [hello-gl2/app/build.gradle](hello-gl2/app/build.gradle)
- [hello-jni/app/build.gradle](hello-jni/app/build.gradle)
- [hello-jni/app/src/main/cpp/CMakeLists.txt](hello-jni/app/src/main/cpp/CMakeLists.txt)
- [hello-jni/app/src/main/cpp/hello-jni.cpp](hello-jni/app/src/main/cpp/hello-jni.cpp)
- [hello-jni/app/src/main/res/layout/activity_hello_jni.xml](hello-jni/app/src/main/res/layout/activity_hello_jni.xml)
- [hello-jni/screenshot.png](hello-jni/screenshot.png)
- [native-activity/app/build.gradle](native-activity/app/build.gradle)
- [native-audio/app/build.gradle](native-audio/app/build.gradle)
- [native-codec/app/build.gradle](native-codec/app/build.gradle)

</details>



## Introduction and Purpose

Hello JNI is a fundamental Android NDK sample demonstrating how to bridge Kotlin/Java and C/C++ code via the Java Native Interface (JNI). Unlike traditional JNI samples that rely on automatic name mangling (`Java_...`), `hello-jni` implements explicit dynamic registration using `JNI_OnLoad` and `RegisterNatives`, conforming to the repository-wide best practices.

This documentation covers:
- The Gradle build configuration and View Binding setup (`[hello-jni/app/build.gradle:1-34]()`)
- The CMake build script utilizing shared library helpers (`[hello-jni/app/src/main/cpp/CMakeLists.txt:1-16]()`)
- The explicit native method registration pattern in C++ (`[hello-jni/app/src/main/cpp/hello-jni.cpp:1-44]()`)
- The UI layout with ConstraintLayout and TextView bindings (`[hello-jni/app/src/main/res/layout/activity_hello_jni.xml:1-20]()`)

Sources: `[hello-jni/app/build.gradle:1-34]()`, `[hello-jni/app/src/main/cpp/CMakeLists.txt:1-16]()`, `[hello-jni/app/src/main/cpp/hello-jni.cpp:1-44]()`, `[hello-jni/app/src/main/res/layout/activity_hello_jni.xml:1-20]()`

---

## Architecture Overview

### Native Registration Flow

The following diagram bridges natural language concepts to actual code entities, illustrating how `JNI_OnLoad` registers native methods in `HelloJni` with implementation functions in `hello-jni.cpp`.

```mermaid
graph TD
    subgraph "Kotlin Layer"
        HelloJni["com.example.hellojni.HelloJni"]
    end

    subgraph "JNI Runtime Bridge"
        JNI_OnLoad["JNI_OnLoad(JavaVM* vm, void*)"]
        RegisterNatives["env->RegisterNatives()"]
    end

    subgraph "Native C++ Layer"
        StringFromJni["StringFromJni(JNIEnv* env, jobject)"]
        JNINativeMethod["JNINativeMethod methods[]"]
    end

    HelloJni -->|"System.loadLibrary('hello-jni')"| JNI_OnLoad
    JNI_OnLoad -->|"FindClass('com/example/hellojni/HelloJni')"| RegisterNatives
    JNINativeMethod -->|"Maps stringFromJNI to"| StringFromJni
    RegisterNatives --> JNINativeMethod
```

Sources: `[hello-jni/app/src/main/cpp/hello-jni.cpp:27-44]()`

### Execution Sequence

```mermaid
sequenceDiagram
    participant Activity as "HelloJni (Kotlin)"
    participant VM as "JavaVM / JNIEnv"
    participant Native as "hello-jni.cpp"

    Note over Activity: App Startup
    Activity->>Native: System.loadLibrary("hello-jni")
    Native->>VM: JNI_OnLoad(JavaVM* vm, void*)
    VM->>Native: FindClass("com/example/hellojni/HelloJni")
    Native->>VM: RegisterNatives("stringFromJNI", StringFromJni)
    
    Note over Activity: UI Interaction / Init
    Activity->>VM: stringFromJNI() [Invokes Native]
    VM->>Native: StringFromJni(JNIEnv* env, jobject)
    Native->>VM: NewStringUTF("Hello from JNI.")
    VM->>Activity: Returns jstring
    Activity->>Activity: Display on hello_textview
```

Sources: `[hello-jni/app/src/main/cpp/hello-jni.cpp:22-44]()`

---

## Gradle Build Configuration

The `hello-jni` module is configured as an Android application using convention plugins (`ndksamples.android.application` and `ndksamples.android.kotlin`), enables Prefab dependency resolution, and turns on View Binding.

```groovy
plugins {
    id "ndksamples.android.application"
    id "ndksamples.android.kotlin"
}

android {
    namespace 'com.example.hellojni'

    defaultConfig {
        applicationId 'com.example.hellojni'
        versionCode 1
        versionName "1.0"
    }

    externalNativeBuild {
        cmake {
            path "src/main/cpp/CMakeLists.txt"
        }
    }

    buildFeatures {
        viewBinding true
    }

    buildFeatures {
        prefab true
    }
}

dependencies {
    implementation project(":base")
    implementation libs.appcompat
    implementation libs.androidx.constraintlayout
}
```

Sources: `[hello-jni/app/build.gradle:1-34]()`

---

## CMake Integration

The native build is orchestrated via CMake `3.22.1`. It includes the shared `AppLibrary.cmake` helper and links against the local `:base` library as well as system Android logging (`log`) libraries.

```cmake
cmake_minimum_required(VERSION 3.22.1)
project("hello-jni" LANGUAGES CXX)

include(AppLibrary)
find_package(base CONFIG REQUIRED)

add_app_library(hello-jni SHARED
    hello-jni.cpp
)

target_link_libraries(hello-jni
    PRIVATE
    base::base
    android
    log
)
```

Sources: `[hello-jni/app/src/main/cpp/CMakeLists.txt:1-16]()`

---

## Native Implementation (`hello-jni.cpp`)

Instead of relying on automatic JNI symbol resolution via long exported function names, `hello-jni` uses `JNI_OnLoad` and `RegisterNatives` for explicit function binding.

```cpp
#include <base/macros.h>
#include <jni.h>

#include <string>

jstring StringFromJni(JNIEnv* env, jobject) {
  std::string hello = "Hello from JNI.";
  return env->NewStringUTF(hello.c_str());
}

extern "C" JNIEXPORT jint JNI_OnLoad(JavaVM* _Nonnull vm, void* _Nullable) {
  JNIEnv* env;
  if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) != JNI_OK) {
    return JNI_ERR;
  }

  jclass c = env->FindClass("com/example/hellojni/HelloJni");
  if (c == nullptr) return JNI_ERR;

  static const JNINativeMethod methods[] = {
      {"stringFromJNI", "()Ljava/lang/String;",
       reinterpret_cast<void*>(StringFromJni)},
  };
  int rc = env->RegisterNatives(c, methods, arraysize(methods));
  if (rc != JNI_OK) return rc;

  return JNI_VERSION_1_6;
}
```

Sources: `[hello-jni/app/src/main/cpp/hello-jni.cpp:1-44]()`

---

## User Interface and View Binding

The UI layout defines a single `ConstraintLayout` container enclosing a `TextView` assigned the ID `hello_textview`.

```xml
<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    xmlns:tools="http://schemas.android.com/tools"
    android:id="@+id/activity_hello_jni"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    tools:context="com.example.hellojni.HelloJni">

    <TextView
        android:id="@+id/hello_textview"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Hello World!"
        app:layout_constraintBottom_toBottomOf="@+id/activity_hello_jni"
        app:layout_constraintLeft_toLeftOf="@+id/activity_hello_jni"
        app:layout_constraintRight_toRightOf="@+id/activity_hello_jni"
        app:layout_constraintTop_toTopOf="@+id/activity_hello_jni" />

</androidx.constraintlayout.widget.ConstraintLayout>
```

Sources: `[hello-jni/app/src/main/res/layout/activity_hello_jni.xml:1-20]()`

---

# Page: JNI Callbacks

# JNI Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hello-jniCallback/app/build.gradle](hello-jniCallback/app/build.gradle)
- [hello-jniCallback/app/src/main/AndroidManifest.xml](hello-jniCallback/app/src/main/AndroidManifest.xml)
- [hello-jniCallback/app/src/main/cpp/CMakeLists.txt](hello-jniCallback/app/src/main/cpp/CMakeLists.txt)
- [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp](hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp)

</details>



## Purpose and Scope

The `hello-jniCallback` sample demonstrates advanced Java Native Interface (JNI) patterns focusing on reverse invocation—calling from native C++ code back into Java objects and methods. It illustrates how to manage native worker threads (`pthread`), cache and interact with the Java Virtual Machine (`JavaVM`), attach native threads to the JVM (`AttachCurrentThread`), invoke static and instance methods, and manage local versus global JNI references to prevent memory leaks and crashes.

Sources: `hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:1-45` [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:1-45]()

---

## Core Architecture and Data Flow

To enable communication from background native threads back to the Java layer, the sample defines a shared context structure (`TickContext`) that maintains pointers to the `JavaVM`, target classes, and object instances.

```mermaid
graph TD
    subgraph "Natural Language & Code Mapping"
    JavaLayer["Java Layer (MainActivity & JniHandler)"] -->|Calls Native Init| NativeInit["JNI_OnLoad / Native Methods"]
    NativeInit -->|Populates Context| TickContextStruct["TickContext g_ctx"]
    TickContextStruct -->|Spawns| PthreadWorker["pthread_create UpdateTicks"]
    PthreadWorker -->|Attaches via JavaVM| AttachThrd["JavaVM->AttachCurrentThread"]
    AttachThrd -->|Invokes Instance Method| JavaCallback["MainActivity::updateTimer()"]
    end
```
Sources: `hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:34-44` [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:34-44]()

### The `TickContext` Structure

The global state is wrapped in `TickContext`, holding references required across thread boundaries:

```cpp
typedef struct tick_context {
  JavaVM* javaVM;
  jclass jniHandlerClz;
  jobject jniHandlerObj;
  jclass mainActivityClz;
  jobject mainActivityObj;
  pthread_mutex_t lock;
  int done;
} TickContext;
TickContext g_ctx;
```
Sources: `hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:35-44` [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:35-44]()

---

## Native-to-Java Method Invocation

Native code interacts with Java by resolving method IDs via `JNIEnv` and invoking them using appropriate JNI call functions.

```mermaid
graph TD
    QueryInfo["queryRuntimeInfo()"] -->|GetStaticMethodID| GetVer["JniHandler::getBuildVersion()"]
    QueryInfo -->|GetMethodID| GetMem["JniHandler::getRuntimeMemorySize()"]
    SendMsg["sendJavaMsg()"] -->|NewStringUTF| JavaStr["jstring msg"]
    SendMsg -->|CallVoidMethod| UpdateStatus["JniHandler::updateStatus()"]
```
Sources: `hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:94-144` [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:94-144]()

### Querying Runtime Information
Static and instance Java methods are called from native helpers. `queryRuntimeInfo` demonstrates obtaining a static method ID (`getBuildVersion`) and an instance method ID (`getRuntimeMemorySize`):

```cpp
void queryRuntimeInfo(JNIEnv* env, jobject instance) {
  jmethodID versionFunc = env->GetStaticMethodID(
      g_ctx.jniHandlerClz, "getBuildVersion", "()Ljava/lang/String;");
  if (!versionFunc) {
    LOGE("Failed to retrieve getBuildVersion() methodID");
    return;
  }
  jstring buildVersion = static_cast<jstring>(
      env->CallStaticObjectMethod(g_ctx.jniHandlerClz, versionFunc));
  // ...
  env->DeleteLocalRef(buildVersion);

  jmethodID memFunc =
      env->GetMethodID(g_ctx.jniHandlerClz, "getRuntimeMemorySize", "()J");
  jlong result = env->CallLongMethod(instance, memFunc);
  LOGI("Runtime free memory size: %" PRId64, result);
}
```
Sources: `hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:94-132` [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:94-132]()

---

## Worker Threads and JavaVM Attachment

When a native thread is spawned via `pthread_create`, it does not automatically possess a valid `JNIEnv` pointer or thread attachment to the JVM. The `UpdateTicks` routine handles thread attachment and lifecycle management:

```cpp
void* UpdateTicks(void* context) {
  TickContext* pctx = (TickContext*)context;
  JavaVM* javaVM = pctx->javaVM;
  JNIEnv* env;
  jint res = javaVM->GetEnv((void**)&env, JNI_VERSION_1_6);
  if (res != JNI_OK) {
    res = javaVM->AttachCurrentThread(&env, NULL);
    if (JNI_OK != res) {
      LOGE("Failed to AttachCurrentThread, ErrorCode = %d", res);
      return NULL;
    }
  }

  jmethodID statusId = env->GetMethodID(pctx->jniHandlerClz, "updateStatus",
                                        "(Ljava/lang/String;)V");
  sendJavaMsg(env, pctx->jniHandlerObj, statusId,
              "TickerThread status: initializing...");
  // ...
}
```
Sources: `hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:151-168` [hello-jniCallback/app/src/main/cpp/hello-jnicallback.cpp:151-168]()

---

## Build Integration

### CMake Configuration
The native library `hello-jnicallback` is defined using the shared `AppLibrary` helper macro and links against `base::base`, `android`, and `log`:

```cmake
cmake_minimum_required(VERSION 3.22.1)
project(HelloJniCallback LANGUAGES CXX)

include(AppLibrary)
find_package(base CONFIG REQUIRED)

add_app_library(hello-jnicallback SHARED hello-jnicallback.cpp)

target_link_libraries(hello-jnicallback
    PRIVATE
    base::base
    android
    log
)
```
Sources: `hello-jniCallback/app/src/main/cpp/CMakeLists.txt:1-15` [hello-jniCallback/app/src/main/cpp/CMakeLists.txt:1-14]()

### Gradle Configuration
The module applies the standard application convention plugin and enables Prefab support:

```groovy
plugins {
    id "ndksamples.android.application"
}

android {
    namespace 'com.example.hellojnicallback'

    defaultConfig {
        applicationId 'com.example.hellojnicallback'
        versionCode 1
        versionName "1.0"
    }

    externalNativeBuild {
        cmake {
            path "src/main/cpp/CMakeLists.txt"
        }
    }

    buildFeatures {
        prefab true
    }
}

dependencies {
    implementation project(":base")
    implementation libs.appcompat
    implementation libs.androidx.constraintlayout
}
```
Sources: `hello-jniCallback/app/build.gradle:1-30` [hello-jniCallback/app/build.gradle:1-29]()

---

# Page: Bitmap Plasma

# Bitmap Plasma

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitmap-plasma/app/src/main/cpp/CMakeLists.txt](bitmap-plasma/app/src/main/cpp/CMakeLists.txt)
- [bitmap-plasma/app/src/main/cpp/jni.cpp](bitmap-plasma/app/src/main/cpp/jni.cpp)
- [bitmap-plasma/app/src/main/cpp/plasma.cpp](bitmap-plasma/app/src/main/cpp/plasma.cpp)
- [bitmap-plasma/app/src/main/cpp/plasma.h](bitmap-plasma/app/src/main/cpp/plasma.h)
- [bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java](bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java)

</details>



## Purpose and Scope

The `bitmap-plasma` sample demonstrates how to write pixel data directly into an Android `Bitmap` from native C++ code using the Android `jnigraphics` library (`<android/bitmap.h>`). It implements a real-time mathematical plasma effect entirely in native code, leveraging fixed-point arithmetic for performance and updating an `RGB_565` bitmap frame-by-frame within a custom Android `View` render loop.

Sources: 
- `bitmap-plasma/app/src/main/cpp/CMakeLists.txt` [bitmap-plasma/app/src/main/cpp/CMakeLists.txt:1-15]()
- `bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java` [bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java:1-77]()

---

## Architecture and Control Flow

The application initializes an Android `Activity` (`Plasma`), which instantiates a custom view (`PlasmaView`). Inside `PlasmaView`, an `RGB_565` format bitmap is created. During each draw pass (`onDraw`), the view invokes a native method `renderPlasma()` which passes the `Bitmap` object and elapsed time down to native C++ code. The native layer locks the bitmap's pixel buffer, computes the plasma color values using precalculated sine and palette lookup tables, writes directly to memory, and unlocks the bitmap before the Android Canvas draws it to the screen.

```mermaid
graph TD
    A["Plasma.onCreate"] --> B["PlasmaView.constructor"]
    B --> C["Bitmap.createBitmap (RGB_565)"]
    C --> D["PlasmaView.onDraw"]
    D --> E["renderPlasma(Bitmap, time_ms)"]
    E --> F["JNI_OnLoad (jni.cpp)"]
    F --> G["RegisterNatives -> RenderPlasma (plasma.cpp)"]
    G --> H["fill_plasma()"]
    H --> I["canvas.drawBitmap()"]
    I --> D
```
Sources: 
- `bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java` [bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java:29-77]()
- `bitmap-plasma/app/src/main/cpp/jni.cpp` [bitmap-plasma/app/src/main/cpp/jni.cpp:9-26]()
- `bitmap-plasma/app/src/main/cpp/plasma.cpp` [bitmap-plasma/app/src/main/cpp/plasma.cpp:168-222]()

---

## Kotlin/Java Activity and Render View

The UI layer consists of the `Plasma` activity and the `PlasmaView` custom view. `PlasmaView` manages the target bitmap configuration (`Bitmap.Config.RGB_565`) and handles screen resizing and continuous frame invalidation.

```java
class PlasmaView extends View {
    private Bitmap mBitmap;
    private long mStartTime;

    private static native void renderPlasma(Bitmap bitmap, long time_ms);
    
    // ...
}
```

Every time `onDraw()` is called, the current elapsed time is computed and passed alongside the bitmap reference into the native rendering pipeline, followed by a call to `invalidate()` to sustain the animation loop.

Sources:
- `bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java` [bitmap-plasma/app/src/main/java/com/example/plasma/Plasma.java:29-77]()

---

## JNI Registration and Native Entry Point

Instead of relying on dynamic JNI symbol lookup (which requires long mangled function names), `bitmap-plasma` uses explicit native method registration via `JNI_OnLoad` and `RegisterNatives`.

```mermaid
graph LR
    subs1["Java/Kotlin Space"] -->|Calls| subs2["renderPlasma()"]
    subs2 -->|Resolved by| subs3["JNI_OnLoad (jni.cpp)"]
    subs3 -->|Registers| subs4["RegisterNatives()"]
    subs4 -->|Maps to| subs5["RenderPlasma (plasma.cpp)"]
```

The file `jni.cpp` loads the `com/example/plasma/PlasmaView` class and registers `renderPlasma` to map to the native `RenderPlasma` C++ function.

Sources:
- `bitmap-plasma/app/src/main/cpp/jni.cpp` [bitmap-plasma/app/src/main/cpp/jni.cpp:1-26]()
- `bitmap-plasma/app/src/main/cpp/plasma.h` [bitmap-plasma/app/src/main/cpp/plasma.h:1-8]()

---

## Native Plasma Rendering Engine

The core computation happens in `plasma.cpp`. Because trigonometric and floating-point operations can be expensive on mobile architectures, the engine implements fixed-point arithmetic (`Fixed` type defined as `int32_t` with 16 fractional bits) and pre-calculated sine lookup tables (`angle_sin_tab`).

### Key Optimization Strategies
1. **Fixed-Point Arithmetic**: Avoids heavy floating-point math overhead for inner-loop pixel calculations.
2. **Precomputed Tables**: Sine values and a 256-entry `RGB_565` color palette (`palette`) are initialized once at startup (`init_tables()`).
3. **Optimized Memory Writes (`OPTIMIZE_WRITES`)**: Where possible, pixel writes are grouped into aligned 32-bit stores updating pairs of 16-bit `RGB_565` pixels simultaneously.

```cpp
static void fill_plasma(AndroidBitmapInfo* info, void* pixels, double t) {
  // Computes row/column wave offsets and writes directly to 'pixels' buffer
  // using optimized 32-bit wide memory operations.
}
```

Sources:
- `bitmap-plasma/app/src/main/cpp/plasma.cpp` [bitmap-plasma/app/src/main/cpp/plasma.cpp:32-222]()

---

## Build System and CMake Integration

The native library `plasma` is built using CMake. It declares a dependency on the shared `:base` library helper and links against essential Android NDK native libraries including `jnigraphics` (for `AndroidBitmap_*` functions), `android`, `m` (math library), and `log`.

```cmake
add_app_library(plasma SHARED jni.cpp plasma.cpp)

target_link_libraries(plasma
    base::base
    android
    jnigraphics
    log
    m
)
```

Sources:
- `bitmap-plasma/app/src/main/cpp/CMakeLists.txt` [bitmap-plasma/app/src/main/cpp/CMakeLists.txt:1-15]()

---

# Page: C++ Exceptions Across JNI

# C++ Exceptions Across JNI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exceptions/README.md](exceptions/README.md)
- [exceptions/app/build.gradle](exceptions/app/build.gradle)
- [exceptions/app/src/main/cpp/CMakeLists.txt](exceptions/app/src/main/cpp/CMakeLists.txt)
- [exceptions/app/src/main/cpp/exception_helper.cpp](exceptions/app/src/main/cpp/exception_helper.cpp)
- [exceptions/app/src/main/cpp/exception_helper.h](exceptions/app/src/main/cpp/exception_helper.h)
- [exceptions/app/src/main/cpp/native-lib.cpp](exceptions/app/src/main/cpp/native-lib.cpp)
- [exceptions/app/src/main/java/com/example/exceptions/MainActivity.kt](exceptions/app/src/main/java/com/example/exceptions/MainActivity.kt)
- [exceptions/screenshot.png](exceptions/screenshot.png)

</details>



## Purpose and Scope
This page documents the `exceptions` sample from the Android NDK samples repository (`exceptions/README.md:1-3`). In Android NDK development, C++ exceptions (`std::exception` and custom derivations) cannot naturally cross the JNI boundary into the Java Virtual Machine (JVM). If an unhandled C++ exception propagates out of a JNI function call, it terminates the application immediately. 

The `exceptions` sample demonstrates how to safely catch C++ exceptions at the JNI boundary, translate them into standard Java exceptions (such as `java/lang/RuntimeException`) using a port of Android's internal `libnativehelper` utilities (`exception_helper`), and propagate them back to Kotlin/Java code where they can be handled gracefully (`exceptions/README.md:5-24`, `exceptions/app/src/main/cpp/exception_helper.h:20-27`).

Sources: `exceptions/README.md:1-49`, `exceptions/app/src/main/cpp/exception_helper.h:20-27`

---

## Architecture and Exception Data Flow
When native code invokes a routine that throws a C++ exception, it must be intercepted before returning to the JVM. The following diagram illustrates the lifecycle and translation flow of an exception crossing from C++ land into Kotlin land.

```mermaid
graph TD
    subgraph "Kotlin Space"
        A["MainActivity.onCreate()"] -->|Calls external fun| B["throwsException()"]
        H["catch (e: RuntimeException)"] -->|Handles message| I["Display UI Message"]
    end

    subgraph "JNI Boundary"
        B -->|JNI Transition| C["ThrowsException()"]
    end

    subgraph "C++ Space"
        C -->|Invokes| D["might_throw()"]
        D -->|Throws| E["std::runtime_error"]
        E -->|Caught by try-catch| F["jniThrowRuntimeException()"]
        F -->|Delegates to| G["ThrowException()"]
    end

    subgraph "JVM / libnativehelper"
        G -->|FindClass & NewObjectV| J["New java/lang/RuntimeException"]
        J -->|env->Throw| K["Pending JVM Exception Set"]
    end

    K -->|Returns to JVM| H
```
*Figure 1: Exception propagation data flow from native C++ code to Kotlin via `exception_helper`.*

Sources: `exceptions/app/src/main/cpp/native-lib.cpp:8-20`, `exceptions/app/src/main/cpp/exception_helper.cpp:128-178`, `exceptions/app/src/main/java/com/example/exceptions/MainActivity.kt:18-24`

---

## The `exception_helper` Utility
The core mechanism for throwing Java exceptions from C++ is adapted directly from `libnativehelper` (`JNIHelp.h` and `JNIHelp.c`) used inside the Android platform source tree (`exceptions/app/src/main/cpp/exception_helper.h:21-27`).

### Header Definitions
`exception_helper.h` provides helper functions to instantiate and throw arbitrary Java exception classes with custom messages (`exceptions/app/src/main/cpp/exception_helper.h:31-49`):

* `int jniThrowException(JNIEnv* env, const char* className, const char* msg)`: Finds the target class by name (using slashes, e.g., `"java/lang/RuntimeException"`), resolves its constructor, instantiates the exception object with an optional message, and registers it as a pending exception using `env->Throw()` (`exceptions/app/src/main/cpp/exception_helper.h:32-45`, `exceptions/app/src/main/cpp/exception_helper.cpp:128-178`).
* `jniThrowRuntimeException(JNIEnv* env, const char* msg)`: Inline wrapper around `jniThrowException` targeting `"java/lang/RuntimeException"` (`exceptions/app/src/main/cpp/exception_helper.h:47-49`).

### Implementation Details (`exception_helper.cpp`)
The implementation handles edge cases such as existing pending exceptions, local reference cleanup, and logging (`exceptions/app/src/main/cpp/exception_helper.cpp:1-187`):
* **Pending Exception Clearing**: If an exception is already pending when `ThrowException` is called, `DiscardPendingException` extracts a summary of the existing exception via `GetExceptionSummary()`, logs a warning, and clears it before throwing the new one (`exceptions/app/src/main/cpp/exception_helper.cpp:114-126`).
* **Safe Local References**: All local JNI references (`jclass`, `jobject`, `jstring`) created during the lookup and instantiation steps are cleaned up within scoped blocks and label jumps (`end:`) to prevent local reference table exhaustion (`exceptions/app/src/main/cpp/exception_helper.cpp:135-176`).

Sources: `exceptions/app/src/main/cpp/exception_helper.h:1-49`, `exceptions/app/src/main/cpp/exception_helper.cpp:1-187`

---

## Native Implementation and Registration
The native library implementation in `native-lib.cpp` showcases a function that triggers a C++ exception, catches it, and translates it into a JVM exception (`exceptions/app/src/main/cpp/native-lib.cpp:1-39`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        NL["native-lib.cpp"] -->|Defines| MT["might_throw()"]
        NL -->|Defines| TE["ThrowsException()"]
        NL -->|Registers via JNI_OnLoad| RN["RegisterNatives()"]
        EH["exception_helper.cpp"] -->|Provides| JTR["jniThrowRuntimeException()"]
        TE -->|Calls| MT
        TE -->|Catches std::exception| JTR
        MA["MainActivity.kt"] -->|Loads library & calls| EXT["throwsException()"]
    end
```
*Figure 2: Component relationship mapping native methods, helper utilities, and managed code.*

### Key Functions in `native-lib.cpp`
* `might_throw()`: Throws a standard C++ `std::runtime_error("A C++ runtime_error")` (`exceptions/app/src/main/cpp/native-lib.cpp:8`).
* `ThrowsException()`: Wraps the call in a `try/catch` block, catching both `std::exception` and a catch-all `(...)` to ensure no C++ exceptions cross the JNI boundary unhandled (`exceptions/app/src/main/cpp/native-lib.cpp:10-20`).
* `JNI_OnLoad()`: Locates `com/example/exceptions/MainActivity` and dynamically registers native methods using `env->RegisterNatives()` (`exceptions/app/src/main/cpp/native-lib.cpp:22-38`).

Sources: `exceptions/app/src/main/cpp/native-lib.cpp:1-39`

---

## Kotlin UI and Exception Handling
On the managed side, `MainActivity.kt` loads the native library (`"exceptions"`), declares the `external fun throwsException()`, and wraps the native invocation in a Kotlin `try/catch` block to handle the translated `RuntimeException` (`exceptions/app/src/main/java/com/example/exceptions/MainActivity.kt:18-34`).

```kotlin
try {
    throwsException();
    binding.sampleText.text = "No exception thrown";
} catch (e: java.lang.RuntimeException) {
    binding.sampleText.text = "RuntimeException caught. Message: \"" + e.message + "\"";
}
```
If the native side successfully translates the `std::runtime_error`, the caught exception message is rendered onto the UI text view (`exceptions/app/src/main/java/com/example/exceptions/MainActivity.kt:21-22`, `exceptions/README.md:46-48`).

Sources: `exceptions/app/src/main/java/com/example/exceptions/MainActivity.kt:1-35`, `exceptions/README.md:46-49`

---

## Build Configuration
The sample integrates into the monolithic Gradle project via convention plugins and uses CMake for native compilation (`exceptions/app/build.gradle:1-31`, `exceptions/app/src/main/cpp/CMakeLists.txt:1-19`).

* **Gradle (`build.gradle`)**: Applies `ndksamples.android.application` and `ndksamples.android.kotlin` convention plugins, enables Prefab support, enables View Binding, and depends on the shared `:base` module (`exceptions/app/build.gradle:1-31`).
* **CMake (`CMakeLists.txt`)**: Requires CMake 3.22.1+, includes `AppLibrary.cmake`, finds the `base` package via Prefab, and builds the `exceptions` shared library linking against `base::base` and the Android `log` library (`exceptions/app/src/main/cpp/CMakeLists.txt:1-19`).

Sources: `exceptions/app/build.gradle:1-31`, `exceptions/app/src/main/cpp/CMakeLists.txt:1-19`

---

# Page: Native Activity Applications

# Native Activity Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitmap-plasma/app/src/main/AndroidManifest.xml](bitmap-plasma/app/src/main/AndroidManifest.xml)
- [camera/basic/src/main/cpp/CMakeLists.txt](camera/basic/src/main/cpp/CMakeLists.txt)
- [endless-tunnel/app/src/main/AndroidManifest.xml](endless-tunnel/app/src/main/AndroidManifest.xml)
- [endless-tunnel/app/src/main/cpp/CMakeLists.txt](endless-tunnel/app/src/main/cpp/CMakeLists.txt)
- [hello-gl2/app/src/main/AndroidManifest.xml](hello-gl2/app/src/main/AndroidManifest.xml)
- [hello-jni/app/src/main/AndroidManifest.xml](hello-jni/app/src/main/AndroidManifest.xml)
- [native-activity/app/src/main/AndroidManifest.xml](native-activity/app/src/main/AndroidManifest.xml)
- [native-activity/app/src/main/cpp/CMakeLists.txt](native-activity/app/src/main/cpp/CMakeLists.txt)
- [native-activity/app/src/main/cpp/libnative-activity.map.txt](native-activity/app/src/main/cpp/libnative-activity.map.txt)
- [native-activity/app/src/main/cpp/main.cpp](native-activity/app/src/main/cpp/main.cpp)
- [native-audio/app/src/main/AndroidManifest.xml](native-audio/app/src/main/AndroidManifest.xml)
- [native-codec/app/src/main/AndroidManifest.xml](native-codec/app/src/main/AndroidManifest.xml)

</details>



Native Activity applications provide a way to write Android applications entirely in native code (C/C++) without requiring any Java or Kotlin boilerplate. This section covers samples utilizing `NativeActivity`, `native_app_glue`, and related native UI, event loop, and game engines.

As a parent page, this section provides a high-level overview. For deep technical details, refer to the child pages:
- [Basic Native Activity](#4.1) — Detail `native-activity`: `android_main`, `ALooper` event loop, `Engine` lifecycle, `ANativeWindow` drawing, and `Choreographer` pacing.
- [Endless Tunnel Game](#4.2) — Document the `endless-tunnel` game sample: `NativeEngine`, `SceneManager`, scenes, shaders, input handling, and sound effects.
- [Sensors and Choreographer](#4.3) — Frame timing with `AChoreographer` and sensor input: the `sensor-graph`/accelerometer sample and `choreographer-30fps` frame pacing.

## Architecture Overview

Native Activity applications have a unique architecture that differs from traditional Android applications. Instead of an activity implemented in Java that calls native methods via JNI, the application lifecycle and window management are handled entirely in native code through the `native_app_glue` static library.

```mermaid
graph TD
    subgraph "Android Framework"
        AS["AndroidSystem"]
        NA["NativeActivity"]
    end

    subgraph "Native Application"
        NG["native_app_glue"]
        AM["android_main"]
        AL["EngineLifecycle"]
        RD["ANativeWindowDrawing"]
    end

    AS --> NA
    NA --> NG
    NG --> AM
    AM --> AL
    AL --> RD
```

**Native Activity Architecture**

Sources: [native-activity/app/src/main/cpp/main.cpp:72-105](), [native-activity/app/src/main/AndroidManifest.xml:26-42]()

The key components are:
- `NativeActivity`: A Java class provided by the Android framework (`android.app.NativeActivity`) that bridges system events to a native shared library [native-activity/app/src/main/AndroidManifest.xml:26-42]().
- `native_app_glue`: A helper static library that runs an event loop on an `ALooper` and dispatches lifecycle and input commands to `android_main` [native-activity/app/src/main/cpp/CMakeLists.txt:10-34]().
- `android_main()`: The C/C++ entry point for the native application logic.

---

## 4.1 Basic Native Activity

The basic `native-activity` sample demonstrates the minimum boilerplate required to run an application without Java code. It initializes a native window buffer geometry via `ANativeWindow_setBuffersGeometry()`, manages state machines through `native_app_glue`, and paces rendering using `AChoreographer`.

For deep technical details on the looper event loop, window state transitions, and frame callbacks, see [Basic Native Activity](#4.1).

Sources: [native-activity/app/src/main/cpp/main.cpp:72-174](), [native-activity/app/src/main/cpp/CMakeLists.txt:15-34]()

---

## 4.2 Endless Tunnel Game

The `endless-tunnel` sample is a complete OpenGL ES 2.0 arcade game implemented using `NativeActivity`. It features a robust engine structure (`NativeEngine`), a scene management system (`SceneManager`), custom shaders, geometry generation from ASCII layouts, and OpenSL ES audio playback.

For a complete breakdown of scene transitions, shader compilation, and sound management, see [Endless Tunnel Game](#4.2).

Sources: [endless-tunnel/app/src/main/cpp/CMakeLists.txt:32-57](), [endless-tunnel/app/src/main/AndroidManifest.xml:27-39]()

---

## 4.3 Sensors and Choreographer

Samples such as `sensor-graph` and `choreographer-30fps` demonstrate hardware sensor integration (`ASensorManager`, `ASensorEventQueue`) combined with precise frame pacing (`AChoreographer`). These samples showcase how to consume high-frequency accelerometer updates and synchronize rendering loops to display refresh rates without jank.

For detailed implementation patterns for sensor event queues and fixed-fps rendering, see [Sensors and Choreographer](#4.3).

Sources: [native-activity/app/src/main/cpp/main.cpp:4-10](), [native-activity/app/src/main/cpp/CMakeLists.txt:36-47]()

---

# Page: Basic Native Activity

# Basic Native Activity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitmap-plasma/app/src/main/AndroidManifest.xml](bitmap-plasma/app/src/main/AndroidManifest.xml)
- [camera/basic/src/main/cpp/CMakeLists.txt](camera/basic/src/main/cpp/CMakeLists.txt)
- [endless-tunnel/app/src/main/AndroidManifest.xml](endless-tunnel/app/src/main/AndroidManifest.xml)
- [endless-tunnel/app/src/main/cpp/CMakeLists.txt](endless-tunnel/app/src/main/cpp/CMakeLists.txt)
- [hello-gl2/app/src/main/AndroidManifest.xml](hello-gl2/app/src/main/AndroidManifest.xml)
- [hello-jni/app/src/main/AndroidManifest.xml](hello-jni/app/src/main/AndroidManifest.xml)
- [native-activity/app/src/main/AndroidManifest.xml](native-activity/app/src/main/AndroidManifest.xml)
- [native-activity/app/src/main/cpp/CMakeLists.txt](native-activity/app/src/main/cpp/CMakeLists.txt)
- [native-activity/app/src/main/cpp/libnative-activity.map.txt](native-activity/app/src/main/cpp/libnative-activity.map.txt)
- [native-activity/app/src/main/cpp/main.cpp](native-activity/app/src/main/cpp/main.cpp)
- [native-audio/app/src/main/AndroidManifest.xml](native-audio/app/src/main/AndroidManifest.xml)
- [native-codec/app/src/main/AndroidManifest.xml](native-codec/app/src/main/AndroidManifest.xml)

</details>



This document details the implementation of Android applications that run entirely in native C/C++ code using the `NativeActivity` component and the `native_app_glue` static library. We examine the `native-activity` sample from the repository (`native-activity/app/src/main/cpp/main.cpp`), covering `android_main`, the `ALooper` event loop, the `Engine` lifecycle, direct `ANativeWindow` drawing, and `AChoreographer` frame pacing.

Sources: [native-activity/app/src/main/cpp/main.cpp:1-183](), [native-activity/app/src/main/cpp/CMakeLists.txt:1-47]()

## Architecture and Manifest Configuration

Traditional Android apps require a Java or Kotlin class extending `Activity` or `AppCompatActivity`. A `NativeActivity` (`android.app.NativeActivity`) allows writing the entire application in native code. The Android system provides the Java wrapper, while native code implements the logic via a shared library specified in `AndroidManifest.xml` via `android.app.lib_name`.

```mermaid
graph TD
    System["android.app.NativeActivity"] --> AppGlue["native_app_glue"]
    AppGlue --> Entry["android_main()"]
    Entry --> EngineObj["Engine"]
    EngineObj --> Window["ANativeWindow"]
    EngineObj --> Looper["ALooper"]
    EngineObj --> Choreographer["AChoreographer"]
```

The `AndroidManifest.xml` must set `android:hasCode="false"` because there is no Java/Kotlin source code compiled into the APK, and point to the native library name `native-activity`.

```xml
<application
    android:allowBackup="false"
    android:fullBackupContent="false"
    android:icon="@mipmap/ic_launcher"
    android:label="@string/app_name"
    android:hasCode="false">
    <activity
        android:name="android.app.NativeActivity"
        android:configChanges="orientation|keyboardHidden"
        android:exported="true">
        <meta-data
            android:name="android.app.lib_name"
            android:value="native-activity" />
        <intent-filter>
            <action android:name="android.intent.action.MAIN" />
            <category android:name="android.intent.category.LAUNCHER" />
        </intent-filter>
    </activity>
</application>
```

Additionally, symbol visibility is restricted using a version script (`libnative-activity.map.txt`), exporting only `ANativeActivity_onCreate` as required by the NDK and system loader.

Sources: [native-activity/app/src/main/AndroidManifest.xml:13-42](), [native-activity/app/src/main/cpp/libnative-activity.map.txt:1-11]()

## Entry Point and ALooper Event Loop

The native entry point for applications utilizing `native_app_glue` is `android_main(struct android_app* state)`. The glue library handles the underlying JNI and lifecycle plumbing, exposing events and window state through the `android_app` structure.

```mermaid
sequenceDiagram
    participant OS as "Android System"
    participant Glue as "native_app_glue"
    participant Main as "android_main()"
    participant Looper as "ALooper"
    
    OS->>Glue: ANativeActivity_onCreate
    Glue->>Main: android_main(state)
    Note over Main: Initialize Engine
    Main->>Looper: ALooper_pollOnce()
    Loop Event Polling
    OS->>Glue: System / Input / Lifecycle Event
    Glue->>Looper: Wake up poll
    Looper->>Main: Process app commands & inputs
    end
```

The application drives its event processing loop by polling an `ALooper` instance attached to the `android_app`, dispatching lifecycle commands (`engine_handle_cmd`) and input events (`engine_handle_input`) without blocking rendering.

Sources: [native-activity/app/src/main/cpp/main.cpp:9-10](), [native-activity/app/src/main/cpp/CMakeLists.txt:12-13]()

## Engine Lifecycle Management

The sample encapsulates application logic inside an `Engine` class. The `Engine` instance tracks window attachment, activity resumption, pausing, and color state transitions.

```mermaid
classDiagram
    class Engine {
        -android_app* app_
        -bool window_initialized
        -bool running_
        -Color color_
        -time_point last_update_
        +Engine(android_app* app)
        +AttachWindow()
        +DetachWindow()
        +Resume()
        +Pause()
        -ScheduleNextTick()
        -Tick(long, void* data)
        -DoTick()
        -Update()
        -DrawFrame()
    }
```

- **`AttachWindow()`**: Invoked when an `ANativeWindow` is created or recreated (such as during screen rotation). It configures the window buffer geometry to `AHARDWAREBUFFER_FORMAT_R8G8B8X8_UNORM` using `ANativeWindow_setBuffersGeometry` [native-activity/app/src/main/cpp/main.cpp:84-89]().
- **`DetachWindow()`**: Called when the native window is destroyed, setting `window_initialized = false` to suspend rendering [native-activity/app/src/main/cpp/main.cpp:95-105]().
- **`Resume()` / `Pause()`**: Manages whether background ticking and rendering updates are active. `Resume()` starts the render loop by scheduling the first `AChoreographer` tick [native-activity/app/src/main/cpp/main.cpp:108-134]().

Sources: [native-activity/app/src/main/cpp/main.cpp:72-135]()

## ANativeWindow Drawing

Unlike traditional framework apps using Views or Canvas, `native-activity` draws directly onto the `ANativeWindow provided by the system.

```mermaid
flowchart TD
    Attach["Engine::AttachWindow"] --> SetBuffers["ANativeWindow_setBuffersGeometry"]
    Tick["Engine::DoTick"] --> Update["Engine::Update (Color Switch)"]
    Update --> Draw["Engine::DrawFrame"]
    Draw --> Lock["ANativeWindow_lock"]
    Lock --> RenderPixels["Write Pixels / Fill Buffer"]
    RenderPixels --> Unlock["ANativeWindow_unlockAndPost"]
```

When rendering frames, the engine locks the native window buffer, manipulates pixel data according to the current `Color` enum state (`kRed`, `kGreen`, `kBlue`), and posts the buffer back to the display surface.

Sources: [native-activity/app/src/main/cpp/main.cpp:53-57](), [native-activity/app/src/main/cpp/main.cpp:84-93]()

## Choreographer Pacing

To prevent rendering faster than the display pipeline can present frames—which increases input latency and wastes power—the application uses Android's `AChoreographer` API.

```mermaid
sequenceDiagram
    participant Engine as "Engine"
    participant Choreographer as "AChoreographer"
    
    Engine->>Choreographer: AChoreographer_postFrameCallback(Tick, this)
    Note over Choreographer: Wait for VSYNC
    Choreographer->>Engine: Tick(frameTimeNanos, data)
    Engine->>Engine: DoTick()
    Engine->>Engine: Update()
    Engine->>Engine: DrawFrame()
    Engine->>Choreographer: AChoreographer_postFrameCallback() (Re-register)
```

`AChoreographer_postFrameCallback()` registers a static `Tick` trampoline function that forwards execution to `Engine::DoTick()`. Because Choreographer callbacks are single-shot, `DoTick()` re-registers the callback on every frame invocation.

Sources: [native-activity/app/src/main/cpp/main.cpp:143-174]()

Sources: [native-activity/app/src/main/cpp/main.cpp:1-183](), [native-activity/app/src/main/cpp/CMakeLists.txt:1-47](), [native-activity/app/src/main/AndroidManifest.xml:1-44](), [native-activity/app/src/main/cpp/libnative-activity.map.txt:1-11]()

---

# Page: Endless Tunnel Game

# Endless Tunnel Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [camera/basic/src/main/cpp/android_main.cpp](camera/basic/src/main/cpp/android_main.cpp)
- [endless-tunnel/app/src/main/cpp/common.hpp](endless-tunnel/app/src/main/cpp/common.hpp)
- [endless-tunnel/app/src/main/cpp/data/our_shader.inl](endless-tunnel/app/src/main/cpp/data/our_shader.inl)
- [endless-tunnel/app/src/main/cpp/input_util.cpp](endless-tunnel/app/src/main/cpp/input_util.cpp)
- [endless-tunnel/app/src/main/cpp/jni_util.cpp](endless-tunnel/app/src/main/cpp/jni_util.cpp)
- [endless-tunnel/app/src/main/cpp/native_engine.cpp](endless-tunnel/app/src/main/cpp/native_engine.cpp)
- [endless-tunnel/app/src/main/cpp/native_engine.hpp](endless-tunnel/app/src/main/cpp/native_engine.hpp)
- [endless-tunnel/app/src/main/cpp/obstacle.hpp](endless-tunnel/app/src/main/cpp/obstacle.hpp)
- [endless-tunnel/app/src/main/cpp/our_shader.cpp](endless-tunnel/app/src/main/cpp/our_shader.cpp)
- [endless-tunnel/app/src/main/cpp/play_scene.cpp](endless-tunnel/app/src/main/cpp/play_scene.cpp)
- [endless-tunnel/app/src/main/cpp/scene.cpp](endless-tunnel/app/src/main/cpp/scene.cpp)
- [endless-tunnel/app/src/main/cpp/sfxman.cpp](endless-tunnel/app/src/main/cpp/sfxman.cpp)
- [endless-tunnel/app/src/main/cpp/shader.cpp](endless-tunnel/app/src/main/cpp/shader.cpp)
- [endless-tunnel/app/src/main/cpp/ui_scene.cpp](endless-tunnel/app/src/main/cpp/ui_scene.cpp)
- [endless-tunnel/app/src/main/cpp/ui_scene.hpp](endless-tunnel/app/src/main/cpp/ui_scene.hpp)
- [teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp](teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp)
- [teapots/image-decoder/src/main/cpp/TeapotNativeActivity.cpp](teapots/image-decoder/src/main/cpp/TeapotNativeActivity.cpp)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsNativeActivity.cpp](teapots/more-teapots/src/main/cpp/MoreTeapotsNativeActivity.cpp)
- [teapots/textured-teapot/src/main/cpp/TeapotNativeActivity.cpp](teapots/textured-teapot/src/main/cpp/TeapotNativeActivity.cpp)

</details>



## Purpose and Scope
The `endless-tunnel` sample is a complete, arcade-style 3D native Android game written entirely in C++ using the Android NDK NativeActivity framework (`android_native_app_glue`). This page details the architectural design of the game, covering the main engine loop (`NativeEngine`), scene management (`SceneManager`), OpenGL ES 2.0 graphics and shader compilation, multi-modal input processing, and OpenSL ES sound synthesis (`SfxMan`).

Sources: `endless-tunnel/app/src/main/cpp/native_engine.cpp`, `endless-tunnel/app/src/main/cpp/common.hpp`

---

## 1. Engine Architecture and Lifecycle (`NativeEngine`)

The core driver of the application is the `NativeEngine` class, implemented as a singleton managed alongside the `android_app` state structure. `NativeEngine` encapsulates the EGL display/context lifecycle, window surface creation, and the main game thread execution loop.

### Game Loop and Event Polling
The game execution begins in `NativeEngine::GameLoop()`, which registers proxy callbacks for application commands and input events, then enters a non-blocking polling loop using `ALooper_pollOnce()` [endless-tunnel/app/src/main/cpp/native_engine.cpp:100-120](). When the application has focus and is visible (`IsAnimating() == true`), the loop continuously renders frames via `DoFrame()`; otherwise, it sleeps indefinitely until an OS event arrives [endless-tunnel/app/src/main/cpp/native_engine.cpp:100-120]().

```mermaid
graph TD
    A["NativeEngine::GameLoop"] --> B{"IsAnimating()"}
    B -- "Yes (0 timeout)" --> C["ALooper_pollOnce"]
    B -- "No (-1 timeout)" --> C
    C --> D{"Event Received?"}
    D -- "Yes" --> E["source->process()"]
    D -- "No" --> F{"Animating?"}
    E --> F
    F -- "Yes" --> G["DoFrame()"]
    F -- "No" --> C
    G --> C
```
Sources: `endless-tunnel/app/src/main/cpp/native_engine.cpp`

### Command Handling and State Restoration
OS lifecycle events (such as pauses, resumes, and window initializations) are caught by `_handle_cmd_proxy` and forwarded to `NativeEngine::HandleCommand(int32_t cmd)` [endless-tunnel/app/src/main/cpp/native_engine.cpp:86-191](). 

```mermaid
classDiagram
    class android_app {
        +userData
        +onAppCmd
        +onInputEvent
        +savedState
    }
    class NativeEngine {
        -_singleton: NativeEngine*
        -mApp: android_app*
        -mHasFocus: bool
        -mIsVisible: bool
        -mHasWindow: bool
        +GetInstance() NativeEngine*
        +GameLoop() void
        +HandleCommand(int32_t cmd) void
        +HandleInput(AInputEvent* event) bool
        +IsAnimating() bool
    }
    android_app --> NativeEngine : "delegates via callbacks"
```
Sources: `endless-tunnel/app/src/main/cpp/native_engine.cpp`

---

## 2. Scene Management

Endless Tunnel uses a scene-graph abstraction to separate menu screens, loading screens, and active gameplay loops. 

- **`SceneManager`**: A singleton coordinator that holds the current active `Scene`, managing graphics resource re-allocation across context losses and routing input events.
- **`UiScene`**: Base class for all user-facing menus and HUDs. It manages UI widgets (`UiWidget`), handles pointer-down/move/up touch events, and coordinates transition animations [endless-tunnel/app/src/main/cpp/ui_scene.cpp:37-216]().
- **`PlayScene`**: Subclasses `Scene` to implement the core 3D tunnel runner mechanics. It manages obstacle generation (`Obstacle`), player steering inputs, speed progression, collision detection, and local/cloud progress persistence (`SaveProgress()` / `LoadProgress()`) [endless-tunnel/app/src/main/cpp/play_scene.cpp:50-216]().

Sources: `endless-tunnel/app/src/main/cpp/ui_scene.cpp`, `endless-tunnel/app/src/main/cpp/play_scene.cpp`

---

## 3. Graphics and Shaders

Rendering is performed via OpenGL ES 2.0. The sample defines a robust shader abstraction hierarchy centered around the `Shader` base class and specialized implementations like `TrivialShader`.

### Shader Compilation and Pipeline
The `Shader::Compile()` function loads vertex and fragment shader sources, compiles them, checks compilation status logs via `glGetShaderiv`, links the shader program, and resolves uniform and attribute locations (such as `u_MVP` and `a_Position`) [endless-tunnel/app/src/main/cpp/shader.cpp:60-127]().

```mermaid
graph TD
    A["Shader::Compile()"] --> B["glCreateShader(GL_VERTEX_SHADER)"]
    A --> C["glCreateShader(GL_FRAGMENT_SHADER)"]
    B --> D["glCompileShader()"]
    C --> E["glCompileShader()"]
    D --> F["glCreateProgram()"]
    E --> F
    F --> G["glLinkProgram()"]
    G --> H["glGetUniformLocation(u_MVP)"]
    G --> I["glGetAttribLocation(a_Position)"]
```
Sources: `endless-tunnel/app/src/main/cpp/shader.cpp`, `endless-tunnel/app/src/main/cpp/data/our_shader.inl`

The game's primary rendering utilizes custom shaders defined in `our_shader.inl`, supporting per-pixel point lighting, fog calculations, and texture mapping [endless-tunnel/app/src/main/cpp/data/our_shader.inl:19-63]().

Sources: `endless-tunnel/app/src/main/cpp/shader.cpp`, `endless-tunnel/app/src/main/cpp/data/our_shader.inl`

---

## 4. Input Handling

Input processing is handled by `input_util.cpp`, which normalizes multi-modal input sources—including touch screens, hardware keyboards, and gamepads—into unified "cooked events" (`CookedEvent`) [endless-tunnel/app/src/main/cpp/input_util.cpp:108-205]().

The helper dynamically loads `libandroid.so` at runtime via `dlopen()` and resolves `AMotionEvent_getAxisValue` to support analog joystick axes and hat switches across varying Android API levels [endless-tunnel/app/src/main/cpp/input_util.cpp:38-56](). Directional inputs and DPAD buttons are translated into application key codes (`OURKEY_LEFT`, `OURKEY_RIGHT`, `OURKEY_ENTER`, etc.) [endless-tunnel/app/src/main/cpp/input_util.cpp:58-79]().

Sources: `endless-tunnel/app/src/main/cpp/input_util.cpp`

---

## 5. Sound Effects and Audio (`SfxMan`)

Sound effects and background audio are managed by the `SfxMan` singleton, which initializes an OpenSL ES audio engine directly from native code without relying on Java audio APIs [endless-tunnel/app/src/main/cpp/sfxman.cpp:28-165]().

### OpenSL ES Pipeline Initialization
1. **Engine Creation**: Calls `slCreateEngine` and realizes the engine object [endless-tunnel/app/src/main/cpp/sfxman.cpp:63-68]().
2. **Output Mix**: Creates an `OutputMix` object with optional environmental reverb (`SL_IID_ENVIRONMENTALREVERB`) configured to `SL_I3DL2_ENVIRONMENT_PRESET_STONECORRIDOR` [endless-tunnel/app/src/main/cpp/sfxman.cpp:77-98]().
3. **Audio Player**: Configures an Android simple buffer queue data locator (`SLDataLocator_AndroidSimpleBufferQueue`) and PCM data format (8kHz, 16-bit mono) [endless-tunnel/app/src/main/cpp/sfxman.cpp:103-111]().
4. **Playback Queue**: Registers a buffer queue callback `_bqPlayerCallback` to manage active buffer states and sets the player state to `SL_PLAYSTATE_PLAYING` [endless-tunnel/app/src/main/cpp/sfxman.cpp:143-162]().

```mermaid
graph TD
    A["slCreateEngine"] --> B["Realize Engine Object"]
    B --> C["CreateOutputMix (with Reverb)"]
    C --> D["Configure Buffer Queue & PCM Format"]
    D --> E["CreateAudioPlayer"]
    E --> F["Register _bqPlayerCallback"]
    F --> G["SetPlayState(SL_PLAYSTATE_PLAYING)"]
```
Sources: `endless-tunnel/app/src/main/cpp/sfxman.cpp`

---

# Page: Sensors and Choreographer

# Sensors and Choreographer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sensor-graph/README.md](sensor-graph/README.md)
- [sensor-graph/accelerometer/build.gradle](sensor-graph/accelerometer/build.gradle)
- [sensor-graph/accelerometer/src/main/AndroidManifest.xml](sensor-graph/accelerometer/src/main/AndroidManifest.xml)
- [sensor-graph/accelerometer/src/main/assets/shader.glslf](sensor-graph/accelerometer/src/main/assets/shader.glslf)
- [sensor-graph/accelerometer/src/main/assets/shader.glslv](sensor-graph/accelerometer/src/main/assets/shader.glslv)
- [sensor-graph/accelerometer/src/main/cpp/CMakeLists.txt](sensor-graph/accelerometer/src/main/cpp/CMakeLists.txt)
- [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp](sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp)
- [sensor-graph/accelerometer/src/main/java/com/android/accelerometergraph/AccelerometerGraphActivity.java](sensor-graph/accelerometer/src/main/java/com/android/accelerometergraph/AccelerometerGraphActivity.java)
- [sensor-graph/accelerometer/src/main/java/com/android/accelerometergraph/AccelerometerGraphJNI.java](sensor-graph/accelerometer/src/main/java/com/android/accelerometergraph/AccelerometerGraphJNI.java)
- [sensor-graph/accelerometer/src/main/res/mipmap-hdpi/ic_launcher.png](sensor-graph/accelerometer/src/main/res/mipmap-hdpi/ic_launcher.png)
- [sensor-graph/accelerometer/src/main/res/mipmap-mdpi/ic_launcher.png](sensor-graph/accelerometer/src/main/res/mipmap-mdpi/ic_launcher.png)
- [sensor-graph/accelerometer/src/main/res/mipmap-xhdpi/ic_launcher.png](sensor-graph/accelerometer/src/main/res/mipmap-xhdpi/ic_launcher.png)
- [sensor-graph/accelerometer/src/main/res/mipmap-xxhdpi/ic_launcher.png](sensor-graph/accelerometer/src/main/res/mipmap-xxhdpi/ic_launcher.png)
- [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp](teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp)
- [teapots/choreographer-30fps/src/main/cpp/TeapotRenderer.cpp](teapots/choreographer-30fps/src/main/cpp/TeapotRenderer.cpp)
- [teapots/choreographer-30fps/src/main/cpp/TeapotRenderer.h](teapots/choreographer-30fps/src/main/cpp/TeapotRenderer.h)
- [teapots/choreographer-30fps/src/main/java/com/sample/choreographer/ChoreographerNativeActivity.java](teapots/choreographer-30fps/src/main/java/com/sample/choreographer/ChoreographerNativeActivity.java)

</details>



## Purpose and Scope

This page covers two key aspects of native Android development: receiving hardware sensor data via the NDK Sensor API (`sensor-graph/accelerometer`) and managing frame pacing and timing with `AChoreographer` (`teapots/choreographer-30fps`). These APIs enable high-performance native applications to react to physical device movements and synchronize rendering with the display's vertical synchronization (vsync) signal.

Sources: [sensor-graph/README.md:1-10](), [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:37-43]()

---

## Sensor Input: Accelerometer Graph (`sensor-graph/accelerometer`)

The `sensor-graph/accelerometer` sample demonstrates how to read real-time accelerometer values in C++ and render a scrolling history graph using OpenGL ES 2.0 [sensor-graph/README.md:3-4]().

### Sensor Manager Acquisition & Compatibility

Because `ASensorManager_getInstanceForPackage` was introduced in API level 26 (while `ASensorManager_getInstance` is available earlier), the sample uses a robust dynamic loading pattern via `dlopen` and `dlsym` to acquire the sensor manager instance across different Android releases without triggering deprecation warnings or linkage errors [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:40-63]().

```mermaid
flowchart TD
    Acquire["AcquireASensorManagerInstance()"] --> OpenLib["dlopen('libandroid.so')"]
    OpenLib --> CheckPkg{"API >= 26?"}
    CheckPkg -->|Yes| TryPackage["dlsym('ASensorManager_getInstanceForPackage')"]
    CheckPkg -->|No| TryDefault["dlsym('ASensorManager_getInstance')"]
    TryPackage --> ReturnMgr["Return ASensorManager*"]
    TryDefault --> ReturnMgr
```

Sources: [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:47-63]()

### Event Queue & Looper Integration

Once the `ASensorManager` is acquired, the application obtains the default accelerometer sensor, prepares an `ALooper`, and creates an `ASensorEventQueue` bound to a user-defined looper identifier (`LOOPER_ID_USER`) [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:112-121]().

```mermaid
flowchart LR
    subgraph "Sensor Initialization Flow"
        Mgr["ASensorManager"] -->|"ASensorManager_getDefaultSensor"| Accel["ASensor (Accelerometer)"]
        Accel -->|"ALooper_prepare"| Looper["ALooper"]
        Looper -->|"ASensorManager_createEventQueue"| Queue["ASensorEventQueue"]
        Queue -->|"ASensorEventQueue_enableSensor"| Enabled["Sensor Enabled"]
        Enabled -->|"ASensorEventQueue_setEventRate"| Polled["Rate Set (100Hz)"]
    end
```

The key functions involved in `sensorgraph::init` [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:91-131]() include:
- `ASensorManager_getDefaultSensor()`: Retrieves the `ASensor*` for `ASENSOR_TYPE_ACCELEROMETER` [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:114-115]().
- `ALooper_prepare()`: Prepares a poll loop for the calling thread with `ALOOPER_PREPARE_ALLOW_NON_CALLBACKS` [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:117]().
- `ASensorManager_createEventQueue()`: Attaches the event queue to the looper [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:119-120]().
- `ASensorEventQueue_setEventRate()`: Configures the refresh period (`SENSOR_REFRESH_PERIOD_US`, set to 100 Hz / 10ms) [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:34-36, 125-127]().

Sources: [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:32-37](), [sensor-graph/accelerometer/src/main/cpp/sensorgraph.cpp:112-128]()

---

## Choreographer and Frame Pacing (`choreographer-30fps`)

The `choreographer-30fps` sample showcases how to throttle frame rates to 30 FPS (instead of unthrottled 60 FPS) to conserve battery and maintain consistent presentation pacing.

### API Strategy & Fallbacks

Depending on the device's SDK version (`AConfiguration_getSdkVersion`), `Engine::CheckAPISupport()` selects one of three distinct presentation pacing implementations [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:155-194]():

```mermaid
flowchart TD
    Start["Engine::CheckAPISupport()"] --> ApiCheck{"SDK Version?"}
    ApiCheck -->|"≥ 24"| NativeChoreographer["Native AChoreographer API\n(dlopen libandroid.so)"]
    ApiCheck -->|"18 - 23"| EGLExtension["EGL Presentation Time\n(eglPresentationTimeANDROID)"]
    ApiCheck -->|"16 - 17"| JavaChoreographer["Java Choreographer Bridge\n(ChoreographerNativeActivity.java)"]
    ApiCheck -->|"< 16"| NoThrottle["No Throttling (kAPINone)"]
```

Sources: [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:154-194]()

### Native vs. Java Choreographer Implementation

1. **Native Choreographer (API 24+)**: Dynamically loads `AChoreographer_getInstance` and `AChoreographer_postFrameCallback` from `libandroid.so` [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:161-174](). The callback `choreographer_callback` reschedules itself and evaluates whether to render [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:99]().
2. **Java Choreographer Bridge (API 16–17)**: Uses `ChoreographerNativeActivity` extending `NativeActivity` and implementing `Choreographer.FrameCallback` [teapots/choreographer-30fps/src/main/java/com/sample/choreographer/ChoreographerNativeActivity.java:34-35](). `doFrame()` invokes the native JNI method `choregrapherCallback()` [teapots/choreographer-30fps/src/main/java/com/sample/choreographer/ChoreographerNativeActivity.java:47-49]().

```mermaid
sequenceDiagram
    participant Java as Choreographer.java
    participant JNI as ChoreographerNativeActivity.cpp
    participant Engine as Engine Class
    
    Java->>JNI: doFrame(frameTimeNanos) -> choregrapherCallback()
    JNI->>Engine: SynchInCallback(frameTimeNanos)
    Engine->>Engine: Notify condition variable (cv_)
    Engine->>Engine: DrawFrame() & DoSwap()
```

Sources: [teapots/choreographer-30fps/src/main/java/com/sample/choreographer/ChoreographerNativeActivity.java:44-50](), [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:133](), [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:298-310]()

### 30 FPS Throttling Logic

Throttling to 30 FPS from a 60 Hz vsync signal is accomplished by skipping every other frame using `kFPSThrottleInterval = 2` and the `COULD_RENDER` macro [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:45-49]():

```cpp
const int32_t kFPSThrottleInterval = 2;
const int64_t kFPSThrottlePresentationInterval =
    (kFPSThrottleInterval / 60.0f) * 1000000000;
#define COULD_RENDER(now, last) \
  (((now) - (last)) >= kFPSThrottlePresentationInterval)
```

Sources: [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:45-49]()

---

## Class Structure & Engine Integration

The `Engine` class coordinates input events, render state, and sensor/choreographer integration:

```mermaid
classDiagram
    class Engine {
        -android_app* app_
        -TeapotRenderer renderer_
        -ndk_helper::GLContext* gl_context_
        -APIMode api_mode_
        -int64_t prevFrameTimeNanos_
        +void CheckAPISupport()
        +void StartFPSThrottle()
        +void StartChoreographer()
        +void DrawFrame()
        +static void choreographer_callback(long, void*)
        +void SynchInCallback(jlong)
    }
    
    class TeapotRenderer {
        -GLuint vbo_
        -GLuint ibo_
        -SHADER_PARAMS shader_param_
        +void Init()
        +void Update(double time)
        +void Render(float r, float g, float b)
    }

    Engine --> TeapotRenderer : manages
```

Sources: [teapots/choreographer-30fps/src/main/cpp/ChoreographerNativeActivity.cpp:63-134](), [teapots/choreographer-30fps/src/main/cpp/TeapotRenderer.h:71-96]()

---

# Page: Graphics Samples

# Graphics Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gles3jni/app/build.gradle](gles3jni/app/build.gradle)
- [gles3jni/app/src/main/cpp/CMakeLists.txt](gles3jni/app/src/main/cpp/CMakeLists.txt)
- [gles3jni/app/src/main/cpp/gles3jni.cpp](gles3jni/app/src/main/cpp/gles3jni.cpp)
- [teapots/choreographer-30fps/build.gradle](teapots/choreographer-30fps/build.gradle)
- [teapots/classic-teapot/build.gradle](teapots/classic-teapot/build.gradle)
- [teapots/image-decoder/build.gradle](teapots/image-decoder/build.gradle)
- [teapots/more-teapots/build.gradle](teapots/more-teapots/build.gradle)
- [teapots/textured-teapot/build.gradle](teapots/textured-teapot/build.gradle)

</details>



This page provides an overview of the graphics samples in the Android NDK samples repository. These samples demonstrate how to use OpenGL ES, Vulkan, and bitmap manipulation techniques in native code, integrating graphics rendering with the Android platform lifecycle and window systems.

For details on audio samples, see [Audio, Media and MIDI Samples](#6). For Native Activity applications, see [Native Activity Applications](#4).

## Graphics Architecture Overview

The graphics samples are structured into modular directories leveraging Gradle and CMake build configurations, utilizing shared helper libraries and platform APIs.

Title: Graphics Samples Module and Code Mapping
```mermaid
flowchart TD
    subgraph "Graphics Modules"
        Gles3JniMod["gles3jni\n(gles3jni/app/build.gradle)"]
        TeapotMod["classic-teapot\n(teapots/classic-teapot/build.gradle)"]
        ChoreoMod["choreographer-30fps\n(teapots/choreographer-30fps/build.gradle)"]
    end

    subgraph "Native Entities"
        Gles3JniCpp["gles3jni.cpp\n(gles3jni/app/src/main/cpp/gles3jni.cpp)"]
        CMakeConfig["CMakeLists.txt\n(gles3jni/app/src/main/cpp/CMakeLists.txt)"]
    end

    Gles3JniMod --> CMakeConfig
    CMakeConfig --> Gles3JniCpp
    TeapotMod --> ChoreoMod
```

Sources: `gles3jni/app/build.gradle:1-31`, `gles3jni/app/src/main/cpp/CMakeLists.txt:1-22`, `gles3jni/app/src/main/cpp/gles3jni.cpp:1-221`, `teapots/classic-teapot/build.gradle:1-28`, `teapots/choreographer-30fps/build.gradle:1-33`

---

## 5.1 Teapot Samples

The teapot samples showcase classic 3D model rendering across various configurations, including lighting, texturing, instancing, and frame pacing. 

Title: Rendering Pipeline and Subsystems
```mermaid
flowchart TD
    subgraph "APIs"
        OESType["OpenGL ES 2.0 / 3.0"]
        VkType["Vulkan API"]
    end

    subgraph "Code Components"
        RendererClass["Renderer\n(gles3jni.cpp)"]
        AppLib["add_app_library\n(CMakeLists.txt)"]
    end

    OESType --> RendererClass
    RendererClass --> AppLib
```

Sources: `gles3jni/app/src/main/cpp/gles3jni.cpp:124-146`, `gles3jni/app/src/main/cpp/CMakeLists.txt:7-12`

The module family includes:
- `classic-teapot`: Basic lighting and transformation pipeline (`teapots/classic-teapot/build.gradle:1-28`).
- `textured-teapot`: Texture mapping using `stb_image` and asset loading (`teapots/textured-teapot/build.gradle:1-28`).
- `more-teapots`: Instanced rendering for performance (`teapots/more-teapots/build.gradle:1-27`).
- `image-decoder`: Modern texture decoding via `AImageDecoder` (`teapots/image-decoder/build.gradle:1-29`).
- `choreographer-30fps`: Frame timing control (`teapots/choreographer-30fps/build.gradle:1-33`).

For details, see [Teapot Samples](#5.1).

Sources: `teapots/classic-teapot/build.gradle:1-28`, `teapots/textured-teapot/build.gradle:1-28`, `teapots/more-teapots/build.gradle:1-27`, `teapots/image-decoder/build.gradle:1-29`, `teapots/choreographer-30fps/build.gradle:1-33`

---

## 5.2 OpenGL ES via JNI

The OpenGL ES samples demonstrate interfacing Java/Kotlin views with native C++ renderers. 
- `gles3jni`: Demonstrates OpenGL ES 2.0 and 3.0 renderer selection, shader compilation (`gles3jni/app/src/main/cpp/gles3jni.cpp:43-115`), and instanced rendering (`gles3jni/app/src/main/cpp/gles3jni.cpp:148-184`). It is configured with static C++ runtime libraries (`gles3jni/app/build.gradle:10-15`) and linked using `add_app_library` (`gles3jni/app/src/main/cpp/CMakeLists.txt:7-12`).
- `hello-gl2`: Basic OpenGL ES 2.0 rendering through `GLSurfaceView`.

For details, see [OpenGL ES via JNI](#5.2).

Sources: `gles3jni/app/build.gradle:1-31`, `gles3jni/app/src/main/cpp/CMakeLists.txt:1-22`, `gles3jni/app/src/main/cpp/gles3jni.cpp:1-221`

---

## 5.3 Vulkan Rendering

The `hello-vulkan` sample demonstrates modern high-performance graphics integration on Android. It highlights:
- `GameActivity` integration for native window handling.
- Compile-time shader compilation workflows in Gradle.
- Renderer state organization in `hellovk.h`.
- ABI constraints and device requirements.

For details, see [Vulkan Rendering](#5.3).

Sources: `gles3jni/app/build.gradle:1-31`

---

# Page: Teapot Samples

# Teapot Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [teapots/choreographer-30fps/build.gradle](teapots/choreographer-30fps/build.gradle)
- [teapots/choreographer-30fps/src/main/AndroidManifest.xml](teapots/choreographer-30fps/src/main/AndroidManifest.xml)
- [teapots/choreographer-30fps/src/main/cpp/CMakeLists.txt](teapots/choreographer-30fps/src/main/cpp/CMakeLists.txt)
- [teapots/classic-teapot/build.gradle](teapots/classic-teapot/build.gradle)
- [teapots/classic-teapot/src/main/AndroidManifest.xml](teapots/classic-teapot/src/main/AndroidManifest.xml)
- [teapots/classic-teapot/src/main/cpp/CMakeLists.txt](teapots/classic-teapot/src/main/cpp/CMakeLists.txt)
- [teapots/classic-teapot/src/main/cpp/TeapotRenderer.cpp](teapots/classic-teapot/src/main/cpp/TeapotRenderer.cpp)
- [teapots/classic-teapot/src/main/cpp/TeapotRenderer.h](teapots/classic-teapot/src/main/cpp/TeapotRenderer.h)
- [teapots/image-decoder/build.gradle](teapots/image-decoder/build.gradle)
- [teapots/image-decoder/src/main/AndroidManifest.xml](teapots/image-decoder/src/main/AndroidManifest.xml)
- [teapots/more-teapots/build.gradle](teapots/more-teapots/build.gradle)
- [teapots/more-teapots/src/main/AndroidManifest.xml](teapots/more-teapots/src/main/AndroidManifest.xml)
- [teapots/more-teapots/src/main/cpp/CMakeLists.txt](teapots/more-teapots/src/main/cpp/CMakeLists.txt)
- [teapots/textured-teapot/build.gradle](teapots/textured-teapot/build.gradle)
- [teapots/textured-teapot/src/main/cpp/CMakeLists.txt](teapots/textured-teapot/src/main/cpp/CMakeLists.txt)

</details>



## Purpose and Scope

This page provides a high-level overview of the Teapot module family within the Android NDK samples repository. The Teapot samples (`classic-teapot`, `more-teapots`, `textured-teapot`, `image-decoder`, and `choreographer-30fps`) demonstrate 3D graphics rendering using OpenGL ES, native activity lifecycles, performance batching, frame pacing, and texture loading via native APIs. 

As a parent page, this document outlines module build configurations and overall rendering architecture. For deep technical details, refer to the following child pages:
- **Teapot Rendering Pipeline:** [Teapot Rendering Pipeline](#5.1.1) covers `TeapotRenderer`, `SHADER_PARAMS`, VBO/IBO buffer management, `MoreTeapotsRenderer` instancing, and `GLContext`.
- **Textures and Image Decoding:** [Textures and Image Decoding](#5.1.2) covers texture loading (`stb_image`, cubemaps, TGA formats) and hardware image decoding via `AImageDecoder`.
- **ndk_helper Library:** [ndk_helper Library](#5.1.3) covers shared utilities in `teapots/common/ndk_helper/` including `JNIHelper`, `vecmath`, `TapCamera`, `gestureDetector`, `sensorManager`, and `gl3stub`.

Sources: `teapots/classic-teapot/build.gradle`, `teapots/more-teapots/build.gradle`, `teapots/textured-teapot/build.gradle`, `teapots/image-decoder/build.gradle`, `teapots/choreographer-30fps/build.gradle`

---

## Teapot Module Family and Build Configurations

The teapots module family consists of five individual Android application modules. Each module integrates with the shared `ndk_helper` library and uses native build configurations defined in `build.gradle` and `CMakeLists.txt`.

```mermaid
graph TD
    subgraph "TeapotModuleFamily"
        Classic["classic-teapot\nTeapotNativeActivity.cpp"]
        More["more-teapots\nMoreTeapotsNativeActivity.cpp"]
        Textured["textured-teapot\nTeapotNativeActivity.cpp"]
        Choreo["choreographer-30fps\nChoreographerNativeActivity.cpp"]
        Decoder["image-decoder\nCMakeLists.txt"]
    end
    subgraph "BuildConfigs"
        Gradle["build.gradle\nANDROID_STL=c++_static"]
        CMake["CMakeLists.txt\nadd_app_library()"]
        Helper["NdkHelper\nadd_subdirectory()"]
    end
    Classic --> Gradle
    More --> Gradle
    Textured --> Gradle
    Choreo --> Gradle
    Decoder --> Gradle
    Gradle --> CMake
    CMake --> Helper
```

Each build configuration specifies `ANDROID_STL=c++_static` in its external native build arguments and consumes the `ndk_helper` library via `add_subdirectory()` [teapots/classic-teapot/src/main/cpp/CMakeLists.txt:25-27](), [teapots/more-teapots/build.gradle:10-14](), [teapots/textured-teapot/build.gradle:10-14](), [teapots/choreographer-30fps/build.gradle:10-15](), [teapots/image-decoder/build.gradle:11-15]().

Sources: `teapots/classic-teapot/build.gradle`, `teapots/more-teapots/build.gradle`, `teapots/textured-teapot/build.gradle`, `teapots/image-decoder/build.gradle`, `teapots/choreographer-30fps/build.gradle`, `teapots/classic-teapot/src/main/cpp/CMakeLists.txt`

---

## Rendering Architecture Overview

All teapot samples use `NativeActivity` or `GameActivity` integration patterns, running their main execution loops entirely within native code. The architecture centres around the base `TeapotRenderer` class, which manages OpenGL state, shader compilation, and matrix transformations.

```mermaid
graph TD
    subgraph "Architecture Entities"
        NativeApp["NativeActivity / GameActivity\n(e.g., TeapotNativeActivity.cpp)"]
        Renderer["TeapotRenderer\nTeapotRenderer.h"]
        TexturedRender["TexturedTeapotRender\nTexturedTeapotRender.h"]
        TexObj["Texture\nTexture.h"]
        Helper["NdkHelper\nNDKHelper.h"]
    end
    NativeApp --> Renderer
    Renderer <|-- TexturedRender
    TexturedRender --> TexObj
    Renderer --> Helper
    TexturedRender --> Helper
```

The base renderer handles vertex buffer setup and uniform variable bindings, while specialized variants (such as `TexturedTeapotRender`) extend functionality to support texturing, environment cubemaps, or multi-object instancing [teapots/classic-teapot/src/main/cpp/TeapotRenderer.h:71-96]().

For detailed coverage of the rendering loop, buffer setup, and shader parameter structures, see [Teapot Rendering Pipeline](#5.1.1).

Sources: `teapots/classic-teapot/src/main/cpp/TeapotRenderer.h`, `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.h`

---

## Textures and Image Decoding

The `textured-teapot` and `image-decoder` samples demonstrate how to supply graphical assets to the OpenGL pipeline. `textured-teapot` uses the header-only `stb_image` library (cloned during CMake configuration if missing) to parse TGA textures and environment cubemaps from APK assets [teapots/textured-teapot/src/main/cpp/CMakeLists.txt:22-29](). 

Meanwhile, `image-decoder` showcases platform-native hardware decoding via `AImageDecoder` (introduced in API 30), bridging Android asset streams directly to OpenGL texture uploads [teapots/image-decoder/build.gradle:10-10]().

For complete implementation details on asset loading, cubemaps, and `AImageDecoder`, see [Textures and Image Decoding](#5.1.2).

Sources: `teapots/textured-teapot/src/main/cpp/CMakeLists.txt`, `teapots/image-decoder/build.gradle`

---

## The ndk_helper Library

All teapots modules depend heavily on the shared helper library located at `teapots/common/ndk_helper/`. This utility library provides foundational math (`vecmath`), camera manipulation (`TapCamera`), gesture recognition (`gestureDetector`), sensor integration (`sensorManager`), shader compilation helpers, and OpenGL ES 3 function stubbing (`gl3stub`).

For a thorough breakdown of these helper classes and their APIs, see [ndk_helper Library](#5.1.3).

Sources: `teapots/common/ndk_helper/CMakeLists.txt`, `teapots/classic-teapot/src/main/cpp/CMakeLists.txt`

---

# Page: Teapot Rendering Pipeline

# Teapot Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [camera/basic/src/main/cpp/android_main.cpp](camera/basic/src/main/cpp/android_main.cpp)
- [endless-tunnel/app/src/main/cpp/native_engine.cpp](endless-tunnel/app/src/main/cpp/native_engine.cpp)
- [endless-tunnel/app/src/main/cpp/native_engine.hpp](endless-tunnel/app/src/main/cpp/native_engine.hpp)
- [teapots/choreographer-30fps/src/main/assets/Shaders/ShaderPlain.fsh](teapots/choreographer-30fps/src/main/assets/Shaders/ShaderPlain.fsh)
- [teapots/choreographer-30fps/src/main/cpp/CMakeLists.txt](teapots/choreographer-30fps/src/main/cpp/CMakeLists.txt)
- [teapots/classic-teapot/src/main/assets/Shaders/ShaderPlain.fsh](teapots/classic-teapot/src/main/assets/Shaders/ShaderPlain.fsh)
- [teapots/classic-teapot/src/main/cpp/CMakeLists.txt](teapots/classic-teapot/src/main/cpp/CMakeLists.txt)
- [teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp](teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp)
- [teapots/classic-teapot/src/main/cpp/TeapotRenderer.cpp](teapots/classic-teapot/src/main/cpp/TeapotRenderer.cpp)
- [teapots/classic-teapot/src/main/cpp/TeapotRenderer.h](teapots/classic-teapot/src/main/cpp/TeapotRenderer.h)
- [teapots/common/ndk_helper/GLContext.cpp](teapots/common/ndk_helper/GLContext.cpp)
- [teapots/common/ndk_helper/GLContext.h](teapots/common/ndk_helper/GLContext.h)
- [teapots/image-decoder/src/main/cpp/TeapotNativeActivity.cpp](teapots/image-decoder/src/main/cpp/TeapotNativeActivity.cpp)
- [teapots/more-teapots/src/main/assets/Shaders/ShaderPlain.fsh](teapots/more-teapots/src/main/assets/Shaders/ShaderPlain.fsh)
- [teapots/more-teapots/src/main/assets/Shaders/ShaderPlainES3.fsh](teapots/more-teapots/src/main/assets/Shaders/ShaderPlainES3.fsh)
- [teapots/more-teapots/src/main/assets/Shaders/VS_ShaderPlain.vsh](teapots/more-teapots/src/main/assets/Shaders/VS_ShaderPlain.vsh)
- [teapots/more-teapots/src/main/cpp/CMakeLists.txt](teapots/more-teapots/src/main/cpp/CMakeLists.txt)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsNativeActivity.cpp](teapots/more-teapots/src/main/cpp/MoreTeapotsNativeActivity.cpp)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp](teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h](teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h)
- [teapots/textured-teapot/src/main/cpp/CMakeLists.txt](teapots/textured-teapot/src/main/cpp/CMakeLists.txt)
- [teapots/textured-teapot/src/main/cpp/TeapotNativeActivity.cpp](teapots/textured-teapot/src/main/cpp/TeapotNativeActivity.cpp)

</details>



## Purpose and Scope
This document provides a technical deep dive into the graphics rendering architecture used across the Android NDK teapot sample modules (`classic-teapot`, `more-teapots`, `textured-teapot`, `image-decoder`, and `choreographer-30fps`). It covers context management via `ndk_helper::GLContext`, shader parameter encapsulation through `SHADER_PARAMS`, Vertex Buffer Object (VBO) and Index Buffer Object (IBO) initialization, and hardware-accelerated instanced rendering via `MoreTeapotsRenderer`.

Sources: `teapots/classic-teapot/src/main/cpp/CMakeLists.txt:1-45` [teapots/classic-teapot/src/main/cpp/CMakeLists.txt](), `teapots/more-teapots/src/main/cpp/CMakeLists.txt:1-52` [teapots/more-teapots/src/main/cpp/CMakeLists.txt]()

---

## 1. OpenGL Context and EGL Lifecycle (`GLContext`)
The `ndk_helper::GLContext` singleton manages the underlying `EGLDisplay`, `EGLSurface`, `EGLContext`, and rendering surface size. It acts as the bridge between native activity window lifecycle events (`ANativeWindow`) and OpenGL ES initialization.

When the application window is created or resumed, `Engine::InitDisplay` invokes `GLContext::Init()` or `GLContext::Resume()` to set up the EGL configuration (preferring 24-bit depth buffers with a fallback to 16-bit) and initialize the OpenGL ES context.

### Diagram: GLContext Lifecycle and Initialization Flow

```mermaid
graph TD
    A["Engine::InitDisplay(android_app*)"] --> B["ndk_helper::GLContext::Init(ANativeWindow*)"]
    B --> C["GLContext::InitEGLSurface()"]
    B --> D["GLContext::InitEGLContext()"]
    B --> E["GLContext::InitGLES()"]
    C --> F["eglCreateWindowSurface()"]
    D --> G["eglCreateContext()"]
    E --> H{"OpenGL ES 3.0?"}
    H -- Yes --> I["gl3stubInit() & Set es3_supported_ = true"]
    H -- No --> J["Fallback to OpenGL ES 2.0"]
    I --> K["TeapotRenderer::Init()"]
    J --> K
```
Sources: `teapots/common/ndk_helper/GLContext.cpp:39-85` [teapots/common/ndk_helper/GLContext.cpp](), `teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp:121-162` [teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp]()

---

## 2. TeapotRenderer and SHADER_PARAMS
The `TeapotRenderer` class handles shader compilation, attribute bindings, matrix transformations, and the draw calls for the classic teapot sample. 

The shader configuration is bound to the `SHADER_PARAMS` structure, which caches OpenGL program IDs and uniform locations for lighting matrices, projection matrices, view matrices, and material attributes.

```cpp
struct SHADER_PARAMS {
  GLuint program_;
  GLuint light0_;
  GLuint material_diffuse_;
  GLuint material_ambient_;
  GLuint material_specular_;

  GLuint matrix_projection_;
  GLuint matrix_view_;
};
```

Attributes are bound to fixed locations defined by `SHADER_ATTRIBUTES`:
- `ATTRIB_VERTEX` (Position coordinates)
- `ATTRIB_NORMAL` (Normal vectors)
- `ATTRIB_UV` (Texture coordinates, where applicable)

Sources: `teapots/classic-teapot/src/main/cpp/TeapotRenderer.h:43-96` [teapots/classic-teapot/src/main/cpp/TeapotRenderer.h]()

---

## 3. VBO and IBO Setup
Geometry data originating from `teapot.inl` (containing `teapotPositions`, `teapotNormals`, and `teapotIndices`) is uploaded to GPU memory via Vertex Buffer Objects (`vbo_`) and Index Buffer Objects (`ibo_`).

In `MoreTeapotsRenderer::Init`, vertex arrays are interleaved into `TEAPOT_VERTEX` structs consisting of 3-component positions and 3-component normals:

```cpp
struct TEAPOT_VERTEX {
  float pos[3];
  float normal[3];
};
```

Buffer creation steps:
1. **IBO Creation**: `glGenBuffers` and `glBufferData` load `teapotIndices` using `GL_ELEMENT_ARRAY_BUFFER` and `GL_STATIC_DRAW`.
2. **VBO Creation**: Interleaved vertex data (`TEAPOT_VERTEX* p`) is allocated and uploaded via `GL_ARRAY_BUFFER`.

### Diagram: Buffer Object Pipeline Architecture

```mermaid
graph TD
    A["teapot.inl (teapotPositions, teapotNormals, teapotIndices)"] --> B["MoreTeapotsRenderer::Init()"]
    B --> C["Interleave Vertex Data into TEAPOT_VERTEX[]"]
    C --> D["glGenBuffers(1, &ibo_)"]
    C --> E["glGenBuffers(1, &vbo_)"]
    D --> F["glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ibo_)"]
    F --> G["glBufferData(..., teapotIndices, GL_STATIC_DRAW)"]
    E --> H["glBindBuffer(GL_ARRAY_BUFFER, vbo_)"]
    H --> I["glBufferData(..., p, GL_STATIC_DRAW)"]
```
Sources: `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp:66-93` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp](), `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h:72-114` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h]()

---

## 4. MoreTeapotsRenderer Instancing and Uniform Buffer Objects (UBO)
The `MoreTeapotsRenderer` class extends the rendering pipeline to draw a 3D grid of multiple teapots (e.g., $8 \times 8 \times 8$) efficiently. It checks for OpenGL ES 3.0 support or required extensions (`GL_NV_draw_instanced`, `GL_NV_uniform_buffer_object`).

### Instancing and Uniform Blocks
- **Model Matrices**: A vector `vec_mat_models_` holds transformation matrices for each teapot instance, calculated with dynamic offsets and randomized rotation increments (`vec_rotations_`, `vec_current_rotations_`).
- **Uniform Buffer Object (`ubo_`)**: Configuration parameters and transformation matrices are mapped to uniform blocks (`ParamBlock`) via `glUniformBlockBinding` to minimize uniform state changes across draw calls.

Sources: `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp:49-169` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp](), `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h:72-114` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h]()

---

# Page: Textures and Image Decoding

# Textures and Image Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [teapots/image-decoder/README.md](teapots/image-decoder/README.md)
- [teapots/image-decoder/screenshot.png](teapots/image-decoder/screenshot.png)
- [teapots/image-decoder/src/main/assets/Shaders/2DTexture.fsh](teapots/image-decoder/src/main/assets/Shaders/2DTexture.fsh)
- [teapots/image-decoder/src/main/assets/Shaders/2DTexture.vsh](teapots/image-decoder/src/main/assets/Shaders/2DTexture.vsh)
- [teapots/image-decoder/src/main/assets/Shaders/Cubemap.fsh](teapots/image-decoder/src/main/assets/Shaders/Cubemap.fsh)
- [teapots/image-decoder/src/main/assets/Shaders/Cubemap.vsh](teapots/image-decoder/src/main/assets/Shaders/Cubemap.vsh)
- [teapots/image-decoder/src/main/cpp/CMakeLists.txt](teapots/image-decoder/src/main/cpp/CMakeLists.txt)
- [teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp](teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp)
- [teapots/image-decoder/src/main/cpp/TeapotRenderer.cpp](teapots/image-decoder/src/main/cpp/TeapotRenderer.cpp)
- [teapots/image-decoder/src/main/cpp/TeapotRenderer.h](teapots/image-decoder/src/main/cpp/TeapotRenderer.h)
- [teapots/image-decoder/src/main/cpp/Texture.cpp](teapots/image-decoder/src/main/cpp/Texture.cpp)
- [teapots/textured-teapot/src/main/assets/Shaders/2DTexture.fsh](teapots/textured-teapot/src/main/assets/Shaders/2DTexture.fsh)
- [teapots/textured-teapot/src/main/assets/Shaders/2DTexture.vsh](teapots/textured-teapot/src/main/assets/Shaders/2DTexture.vsh)
- [teapots/textured-teapot/src/main/assets/Shaders/Cubemap.fsh](teapots/textured-teapot/src/main/assets/Shaders/Cubemap.fsh)
- [teapots/textured-teapot/src/main/assets/Shaders/Cubemap.vsh](teapots/textured-teapot/src/main/assets/Shaders/Cubemap.vsh)
- [teapots/textured-teapot/src/main/assets/Textures/back.tga](teapots/textured-teapot/src/main/assets/Textures/back.tga)
- [teapots/textured-teapot/src/main/assets/Textures/bottom.tga](teapots/textured-teapot/src/main/assets/Textures/bottom.tga)
- [teapots/textured-teapot/src/main/assets/Textures/front.tga](teapots/textured-teapot/src/main/assets/Textures/front.tga)
- [teapots/textured-teapot/src/main/cpp/AssetUtil.cpp](teapots/textured-teapot/src/main/cpp/AssetUtil.cpp)
- [teapots/textured-teapot/src/main/cpp/TeapotRenderer.cpp](teapots/textured-teapot/src/main/cpp/TeapotRenderer.cpp)
- [teapots/textured-teapot/src/main/cpp/TeapotRenderer.h](teapots/textured-teapot/src/main/cpp/TeapotRenderer.h)
- [teapots/textured-teapot/src/main/cpp/Texture.cpp](teapots/textured-teapot/src/main/cpp/Texture.cpp)
- [teapots/textured-teapot/src/main/cpp/Texture.h](teapots/textured-teapot/src/main/cpp/Texture.h)
- [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp](teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp)
- [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.h](teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.h)

</details>



## Purpose and Scope
This page details texture loading strategies and image decoding mechanisms implemented across two graphics sample modules in the NDK samples repository: `textured-teapot` and `image-decoder`. The `textured-teapot` sample demonstrates traditional third-party library integration (`stb_image`) for loading TGA cubemap textures from the APK asset bundle. In contrast, the `image-decoder` sample leverages Android's native NDK API (`AImageDecoder`) introduced in API level 30 to decode PNG images for both 2D textures and cubemaps without third-party dependencies.

Sources:
- `teapots/textured-teapot/src/main/cpp/Texture.cpp`
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`
- `teapots/image-decoder/src/main/cpp/Texture.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`

---

## 1. Textured Teapot Implementation (`stb_image` & TGA Cubemaps)

The `textured-teapot` sample renders a 3D teapot mapped with a cubemap texture (`GL_TEXTURE_CUBE_MAP`). Asset loading begins in `AssetReadFile`, which opens files from the APK assets directory using `AAssetManager_open` and reads raw bytes into a byte vector buffer [teapots/textured-teapot/src/main/cpp/AssetUtil.cpp:61-85]().

```mermaid
graph TD
    A["AssetReadFile"] -->|AAssetManager_open| B["AAsset* descriptor"]
    B -->|AAsset_read| C["std::vector<uint8_t> fileBits"]
    C -->|stbi_load_from_memory| D["stbi_set_flip_vertically_on_load"]
    D -->|glTexImage2D| E["GL_TEXTURE_CUBE_MAP"]
```
Sources:
- `teapots/textured-teapot/src/main/cpp/AssetUtil.cpp`

### Texture Class Initialization
The `Texture` constructor iterates over six asset paths representing the cubemap faces (`right`, `left`, `bottom`, `top`, `front`, `back`) [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp:58-65](). For each face, it reads the file bytes, applies vertical flipping using `stbi_set_flip_vertically_on_load(1)`, and decodes the image via `stbi_load_from_memory` forcing 4 channels (`RGBA`) [teapots/textured-teapot/src/main/cpp/Texture.cpp:32-68]().

The decoded raw pixel buffer is uploaded to OpenGL ES using `glTexImage2D` with targets ranging from `GL_TEXTURE_CUBE_MAP_POSITIVE_X` to `GL_TEXTURE_CUBE_MAP_NEGATIVE_Z` [teapots/textured-teapot/src/main/cpp/Texture.cpp:65-66](). Texture wrapping and filtering parameters (`GL_LINEAR`, `GL_REPEAT`) are configured globally for the cubemap target [teapots/textured-teapot/src/main/cpp/Texture.cpp:70-74]().

```cpp
// Example configuration snippet from Texture.cpp
glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_S, GL_REPEAT);
glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_T, GL_REPEAT);
glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_WRAP_R, GL_REPEAT);
```

Sources:
- `teapots/textured-teapot/src/main/cpp/Texture.cpp`
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`

---

## 2. Image Decoder Sample Implementation (`AImageDecoder`)

The `image-decoder` sample replaces `stb_image` with Android's NDK `AImageDecoder` API (`<android/imagedecoder.h>`). This API handles compressed image formats (PNG, JPEG, WebP) natively and integrates directly with `AAsset` descriptors.

### Decoding Flow via `Load2DTextureFromAsset`
When loading textures, `Load2DTextureFromAsset` executes the following native decoding sequence [teapots/image-decoder/src/main/cpp/Texture.cpp:31-97]():
1. **Asset Opening:** Opens the asset file using `AAssetManager_open` with `AASSET_MODE_BUFFER` [teapots/image-decoder/src/main/cpp/Texture.cpp:37-38]().
2. **Decoder Creation:** Creates an `AImageDecoder` instance via `AImageDecoder_createFromAAsset` [teapots/image-decoder/src/main/cpp/Texture.cpp:43-44]().
3. **Format Selection:** Requests an RGBA 8888 output format using `AImageDecoder_setAndroidBitmapFormat` [teapots/image-decoder/src/main/cpp/Texture.cpp:48-49]().
4. **Alpha Configuration:** Disables premultiplied alpha requirements via `AImageDecoder_setUnpremultipliedRequired` [teapots/image-decoder/src/main/cpp/Texture.cpp:53-55]().
5. **Color Space Handling:** Inspects header info with `AImageDecoder_getHeaderInfo` and data space via `AImageDecoderHeaderInfo_getDataSpace`, defaulting to sRGB if necessary [teapots/image-decoder/src/main/cpp/Texture.cpp:57-70]().
6. **Stride Verification & Decoding:** Checks row stride alignment against width (`stride == width * 4`) and decodes the image buffer into memory using `AImageDecoder_decodeImage` [teapots/image-decoder/src/main/cpp/Texture.cpp:74-88]().
7. **Cleanup:** Deletes the decoder and closes the asset descriptor [teapots/image-decoder/src/main/cpp/Texture.cpp:94-95]().

```mermaid
sequenceDiagram
    participant Renderer as "ImageDecoderRender.cpp"
    participant Factory as "Texture::Create"
    participant ImgDec as "AImageDecoder"
    participant GL as "OpenGL ES"
    Renderer->>Factory: "Texture::Create(type, texFiles, assetManager)"
    Factory->>ImgDec: "AImageDecoder_createFromAAsset"
    ImgDec-->>Factory: "Header Info & Dimensions"
    Factory->>ImgDec: "AImageDecoder_decodeImage"
    ImgDec-->>Factory: "Raw RGBA Pixel Buffer"
    Factory->>GL: "glTexImage2D"
```
Sources:
- `teapots/image-decoder/src/main/cpp/Texture.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`

### Polymorphic Texture Factory Pattern
The image-decoder implementation abstracts texture targets using a polymorphic hierarchy managed by `Texture::Create` [teapots/image-decoder/src/main/cpp/Texture.cpp:152-164]():
- `Texture2d`: Manages standard 2D textures (`GL_TEXTURE_2D`) [teapots/image-decoder/src/main/cpp/Texture.cpp:118-132]().
- `TextureCubemap`: Manages 6-faced cubemaps (`GL_TEXTURE_CUBE_MAP`) [teapots/image-decoder/src/main/cpp/Texture.cpp:102-116]().

Sources:
- `teapots/image-decoder/src/main/cpp/Texture.cpp`

---

## 3. Rendering Integration and Data Flow

Both texture renderers subclass `TeapotRenderer` [teapots/textured-teapot/src/main/cpp/TeapotRenderer.h:71](), overriding initialization routines to bind uniform samplers and upload texture coordinates.

### Code Entity Mapping
The following diagram illustrates how high-level rendering concepts map to specific source files and functions across the samples:

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Cubemap Texture Loading (TGA)"]
      B["Native Image Decoding (PNG)"]
      C["Shader Uniform Binding"]
    end

    subgraph "Code Entity Space"
      D["TexturedTeapotRender.cpp::Init"]
      E["Texture.cpp::Texture (textured-teapot)"]
      F["ImageDecoderRender.cpp::Init"]
      G["Texture.cpp::Load2DTextureFromAsset"]
      H["Texture.cpp::GetActiveSamplerInfo"]
    end

    A --> D
    A --> E
    B --> F
    B --> G
    C --> H
```
Sources:
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`
- `teapots/textured-teapot/src/main/cpp/Texture.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`
- `teapots/image-decoder/src/main/cpp/Texture.cpp`

### Uniform Sampler Configuration
After texture creation, active samplers are queried and bound to shader program uniform locations [teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp:70-77](), [teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp:127-134]():
```cpp
// Example from TexturedTeapotRender.cpp
std::vector<std::string> samplers;
std::vector<GLint> units;
texObj_->GetActiveSamplerInfo(samplers, units);
for (size_t idx = 0; idx < samplers.size(); idx++) {
  GLint sampler = glGetUniformLocation(shader_param_.program_, samplers[idx].c_str());
  glUniform1i(sampler, units[idx]);
}
```

Sources:
- `teapots/textured-teapot/src/main/cpp/TexturedTeapotRender.cpp`
- `teapots/image-decoder/src/main/cpp/ImageDecoderRender.cpp`

---

# Page: ndk_helper Library

# ndk_helper Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [teapots/common/ndk_helper/CMakeLists.txt](teapots/common/ndk_helper/CMakeLists.txt)
- [teapots/common/ndk_helper/JNIHelper.cpp](teapots/common/ndk_helper/JNIHelper.cpp)
- [teapots/common/ndk_helper/JNIHelper.h](teapots/common/ndk_helper/JNIHelper.h)
- [teapots/common/ndk_helper/NDKHelper.h](teapots/common/ndk_helper/NDKHelper.h)
- [teapots/common/ndk_helper/gestureDetector.cpp](teapots/common/ndk_helper/gestureDetector.cpp)
- [teapots/common/ndk_helper/gestureDetector.h](teapots/common/ndk_helper/gestureDetector.h)
- [teapots/common/ndk_helper/gl3stub.c](teapots/common/ndk_helper/gl3stub.c)
- [teapots/common/ndk_helper/gl3stub.cpp](teapots/common/ndk_helper/gl3stub.cpp)
- [teapots/common/ndk_helper/gl3stub.h](teapots/common/ndk_helper/gl3stub.h)
- [teapots/common/ndk_helper/perfMonitor.cpp](teapots/common/ndk_helper/perfMonitor.cpp)
- [teapots/common/ndk_helper/sensorManager.cpp](teapots/common/ndk_helper/sensorManager.cpp)
- [teapots/common/ndk_helper/sensorManager.h](teapots/common/ndk_helper/sensorManager.h)
- [teapots/common/ndk_helper/shader.cpp](teapots/common/ndk_helper/shader.cpp)
- [teapots/common/ndk_helper/tapCamera.cpp](teapots/common/ndk_helper/tapCamera.cpp)
- [teapots/common/ndk_helper/vecmath.cpp](teapots/common/ndk_helper/vecmath.cpp)
- [teapots/common/ndk_helper/vecmath.h](teapots/common/ndk_helper/vecmath.h)

</details>



The `ndk_helper` library located at `teapots/common/ndk_helper` provides a modular set of C++ helper utilities designed to eliminate boilerplate code across the NDK graphics samples (such as the teapot modules). It abstracts JNI interactions, linear algebra computations, touch/gesture handling, sensor management, shader compilation with dynamic parameter substitution, and OpenGL ES 3 stub loading.

---

## 1. Library Architecture and Build Integration

`ndk_helper` is packaged as a static native library (`NdkHelper`) and is included by various sample modules through CMake.

```mermaid
graph TD
    subgraph "ndk_helper Library"
        NdkHelperCMake["teapots/common/ndk_helper/CMakeLists.txt"] --> JNIHelperCPP["JNIHelper.cpp"]
        NdkHelperCMake --> TapCameraCPP["tapCamera.cpp"]
        NdkHelperCMake --> SensorMgrCPP["sensorManager.cpp"]
        NdkHelperCMake --> ShaderCPP["shader.cpp"]
        NdkHelperCMake --> Gl3StubCPP["gl3stub.cpp"]
    end

    subgraph "Sample Consumer Module"
        TeapotCMake["teapots/classic/app/src/main/cpp/CMakeLists.txt"] -->|target_link_libraries| NdkHelperTarget[NdkHelper]
    end

    classDef default stroke:#333,fill:#fff;
```
*Sources: [teapots/common/ndk_helper/CMakeLists.txt:1-48]()*

The build configuration defines the `NdkHelper` static library and pulls in required Android NDK dependencies like `native_app_glue`, `GLESv2`, `EGL`, `log`, `android`, and `atomic` [teapots/common/ndk_helper/CMakeLists.txt:8-48]().

---

## 2. JNI Interoperability (`JNIHelper`)

`JNIHelper` provides a thread-safe Singleton wrapper around JNI operations, facilitating Java-to-native interactions such as asset reading, bitmap/texture loading via `BitmapFactory`, and system property lookups [teapots/common/ndk_helper/JNIHelper.h:60-180]().

### Key Functions and Initialization
* `JNIHelper::GetInstance()`: Returns the singleton instance [teapots/common/ndk_helper/JNIHelper.cpp:37-40]().
* `JNIHelper::Init(ANativeActivity* activity, const char* helper_class_name)`: Initializes the helper with the main activity and the corresponding Java helper class (`NDKHelper.java`), caching global references and retrieving the application package name [teapots/common/ndk_helper/JNIHelper.cpp:64-106]().
* `JNIHelper::ReadFile(const char* fileName, std::vector<uint8_t>* buffer_ref)`: Attempts to read a file from external storage, falling back to `AAssetManager` to pull assets directly from the APK [teapots/common/ndk_helper/JNIHelper.cpp:132-194]().

```mermaid
sequenceDiagram
    participant Native as Native Code (C++)
    participant JH as JNIHelper
    participant AM as AAssetManager
    participant VM as JavaVM / JNIEnv

    Native->>JH: ReadFile("teapot.gltf", &buffer)
    JH->>JH: Check external files dir
    alt External File Exists
        JH->>Native: Return file buffer (external)
    else Fallback to Assets
        JH->>AM: AAssetManager_open(assetManager, fileName, ...)
        AM-->>JH: AAsset*
        JH->>VM: AAsset_getBuffer() & AAsset_getLength()
        VM-->>JH: Raw Data Pointer
        JH-->>Native: Populate std::vector<uint8_t>
    end
```
*Sources: [teapots/common/ndk_helper/JNIHelper.cpp:132-194](), [teapots/common/ndk_helper/JNIHelper.h:60-180]()*

---

## 3. Mathematical Vector Operations (`vecmath`)

The `vecmath` module implements a pure C++ linear algebra library designed with opaque structures to facilitate future vectorization optimization (such as NEON) [teapots/common/ndk_helper/vecmath.h:26-33]().

* `Vec2`, `Vec3`, `Vec4`: Multi-element vector classes providing operator overloading for arithmetic (`+`, `-`, `*`, `/`), dot products, and normalization [teapots/common/ndk_helper/vecmath.h:44-302]().
* `Mat4`: Column-major 4x4 matrix implementation supporting matrix multiplication, inversion, and helper creation functions like `Mat4::RotationX()` and `Mat4::Translation()` [teapots/common/ndk_helper/vecmath.cpp:47-201]().

*Sources: [teapots/common/ndk_helper/vecmath.cpp:47-201](), [teapots/common/ndk_helper/vecmath.h:26-302]()*

---

## 4. Camera Control and Gesture Detection (`tapCamera`, `gestureDetector`)

### TapCamera
`TapCamera` provides virtual trackball rotation and pinch-to-zoom/pan capabilities, translating raw screen inputs into transformation matrices (`mat_rotation_` and `mat_transform_`) [teapots/common/ndk_helper/tapCamera.cpp:39-124](). It includes momentum physics that smoothly decay drag velocity over successive frame updates [teapots/common/ndk_helper/tapCamera.cpp:88-116]().

### GestureDetector
The gesture detector subsystem parses low-level `AInputEvent` motion events into higher-level gesture state transitions (`GESTURE_STATE_START`, `GESTURE_STATE_ACTION`, `GESTURE_STATE_END`) [teapots/common/ndk_helper/gestureDetector.cpp:42-183]().
* `TapDetector`: Detects single taps based on time and touch slop thresholds [teapots/common/ndk_helper/gestureDetector.cpp:40-73]().
* `DoubletapDetector`: Wraps `TapDetector` to check for double-tap cadence [teapots/common/ndk_helper/gestureDetector.cpp:76-118]().
* `PinchDetector`: Tracks multi-touch pointer IDs and calculates pinch scale and rotation states [teapots/common/ndk_helper/gestureDetector.cpp:121-183]().

*Sources: [teapots/common/ndk_helper/tapCamera.cpp:39-242](), [teapots/common/ndk_helper/gestureDetector.cpp:31-183]()*

---

## 5. Sensor Management (`sensorManager`)

`SensorManager` handles accelerometer lifecycle integration and screen orientation updates [teapots/common/ndk_helper/sensorManager.h:40-56]().

```mermaid
graph TD
    SensorMgr[SensorManager::Init] --> AcquireInst[AcquireASensorManagerInstance]
    AcquireInst --> TryAPI["Try ASensorManager_getInstanceForPackage (API 26+)"]
    TryAPI -->|Fallback| TryOld["Try ASensorManager_getInstance (API < 26)"]
    SensorMgr --> CreateQ[ASensorManager_createEventQueue]
    
    AppResume["Resume()"] --> EnableSens[ASensorEventQueue_enableSensor]
    AppSuspend["Suspend()"] --> DisableSens[ASensorEventQueue_disableSensor]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [teapots/common/ndk_helper/sensorManager.cpp:40-103]()*

`AcquireASensorManagerInstance()` abstracts SDK version differences by dynamically loading `libandroid.so` and resolving `ASensorManager_getInstanceForPackage` or falling back to `ASensorManager_getInstance` [teapots/common/ndk_helper/sensorManager.cpp:67-103]().

---

## 6. Shader Utilities & OpenGL Extension Stubbing (`shader.cpp`, `gl3stub`)

### Shader Compilation and Parameter Substitution
The `shader` namespace handles loading shader source files via `JNIHelper`, performing runtime token replacement based on macro parameter maps, compiling shaders, and linking OpenGL programs [teapots/common/ndk_helper/shader.cpp:29-166]().

```cpp
bool shader::CompileShader(GLuint* shader, const GLenum type, const char* str_file_name,
    const std::map<std::string, std::string>& map_parameters);
```
*Sources: [teapots/common/ndk_helper/shader.cpp:29-71]()*

### OpenGL ES 3 Stubbing (`gl3stub`)
Because older Android deployment targets lacked direct link-time access to newer GLES3 symbols, `gl3stubInit()` dynamically resolves OpenGL ES 3 entry points using `eglGetProcAddress` [teapots/common/ndk_helper/gl3stub.cpp:21-167]().

*Sources: [teapots/common/ndk_helper/gl3stub.cpp:21-167]()*

---

# Page: OpenGL ES via JNI

# OpenGL ES via JNI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gles3jni/app/build.gradle](gles3jni/app/build.gradle)
- [gles3jni/app/src/main/cpp/CMakeLists.txt](gles3jni/app/src/main/cpp/CMakeLists.txt)
- [gles3jni/app/src/main/cpp/RendererES2.cpp](gles3jni/app/src/main/cpp/RendererES2.cpp)
- [gles3jni/app/src/main/cpp/RendererES3.cpp](gles3jni/app/src/main/cpp/RendererES3.cpp)
- [gles3jni/app/src/main/cpp/gles3jni.cpp](gles3jni/app/src/main/cpp/gles3jni.cpp)
- [gles3jni/app/src/main/cpp/gles3jni.h](gles3jni/app/src/main/cpp/gles3jni.h)
- [gles3jni/app/src/main/java/com/android/gles3jni/GLES3JNIView.java](gles3jni/app/src/main/java/com/android/gles3jni/GLES3JNIView.java)
- [hello-gl2/app/src/main/cpp/CMakeLists.txt](hello-gl2/app/src/main/cpp/CMakeLists.txt)
- [hello-gl2/app/src/main/cpp/gl_code.cpp](hello-gl2/app/src/main/cpp/gl_code.cpp)

</details>



This wiki page covers section 5.2 of the Android NDK samples documentation, focusing on how native C/C++ code interacts with OpenGL ES through Java's `GLSurfaceView` and the Java Native Interface (JNI). Specifically, it details two key sample modules: `hello-gl2`, which demonstrates basic OpenGL ES 2.0 rendering, and `gles3jni`, which showcases advanced concepts including runtime renderer selection between OpenGL ES 2.0 and 3.0, scene parameter calculation, and hardware-accelerated instanced rendering.

---

## 1. Hello-GL2: Basic OpenGL ES 2.0 Rendering via JNI

The `hello-gl2` sample provides a minimal introduction to rendering graphics using OpenGL ES 2.0 from native C++ code called via JNI. 

### Native Library Initialization and JNI Registration
Instead of relying on dynamic JNI symbol lookup (which can incur runtime overhead and requires strict mangled naming conventions), `hello-gl2` implements `JNI_OnLoad` to explicitly register native methods via `RegisterNatives` [hello-gl2/app/src/main/cpp/gl_code.cpp:173-190](). 

When the Java layer invokes native initialization and frame updates, the native library handles shader compilation, geometry specification, and draw calls [hello-gl2/app/src/main/cpp/gl_code.cpp:167-171]().

### Shader Compilation and Rendering Loop
The native code defines simple GLSL shader strings (`gVertexShader` and `gFragmentShader`) that pass vertex positions directly and color a basic triangle green [hello-gl2/app/src/main/cpp/gl_code.cpp:43-53](). 
- `loadShader()` creates, compiles, and verifies shader objects, logging compilation errors if they occur [hello-gl2/app/src/main/cpp/gl_code.cpp:55-78]().
- `createProgram()` links the vertex and fragment shaders into an active GL program [hello-gl2/app/src/main/cpp/gl_code.cpp:80-116]().
- `renderFrame()` updates a clearing background color shade, binds the shader program, configures vertex attribute pointers for `gTriangleVertices`, and executes `glDrawArrays()` [hello-gl2/app/src/main/cpp/gl_code.cpp:144-165]().

```mermaid
graph TD
    JavaGLSurfaceView["GLSurfaceView (Java)"] -->|"onSurfaceCreated / init()"| JNI_Init["Init() (gl_code.cpp)"]
    JNI_Init --> SetupGraphics["setupGraphics()"]
    SetupGraphics --> CreateProg["createProgram()"]
    CreateProg --> LoadVert["loadShader(GL_VERTEX_SHADER)"]
    CreateProg --> LoadFrag["loadShader(GL_FRAGMENT_SHADER)"]
    JavaGLSurfaceView -->|"onDrawFrame / step()"| JNI_Step["Step() (gl_code.cpp)"]
    JNI_Step --> RenderFrame["renderFrame()"]
    RenderFrame --> Draw["glDrawArrays(GL_TRIANGLES)"]

    sub-1["Code Entity Space: hello-gl2"]
    style sub-1 fill:none,stroke:none
```
*Sources: [hello-gl2/app/src/main/cpp/gl_code.cpp:43-190](), [hello-gl2/app/src/main/cpp/CMakeLists.txt:1-17]()*

---

## 2. Gles3jni: Multi-API ES 2.0 / ES 3.0 Renderer Selection and Instancing

The `gles3jni` sample demonstrates a more complex architecture: supporting both OpenGL ES 2.0 and OpenGL ES 3.0 paths from a single codebase while rendering multiple animated instances of a 2D quad.

### Build Configuration and Dependencies
The module is configured via Gradle (`gles3jni/app/build.gradle`) to use Prefab for native library dependencies and links against the static C++ standard library (`ANDROID_STL=c++_static`) [gles3jni/app/build.gradle:1-30](). 
The native build system (`gles3jni/app/src/main/cpp/CMakeLists.txt`) includes the shared `AppLibrary.cmake` helper, links the `:base` library, and targets `GLESv3`, `EGL`, `android`, and `m` [gles3jni/app/src/main/cpp/CMakeLists.txt:1-21]().

### Java View and Polymorphic Renderer Architecture
`GLES3JNIView` extends `GLSurfaceView`, requesting an OpenGL ES 3.0 context via `setEGLContextClientVersion(3)` while maintaining backwards compatibility [gles3jni/app/src/main/java/com/android/gles3jni/GLES3JNIView.java:33-44](). The Java renderer callbacks forward lifecycle events (`onSurfaceCreated`, `onSurfaceChanged`, `onDrawFrame`) to JNI wrappers [gles3jni/app/src/main/java/com/android/gles3jni/GLES3JNIView.java:46-58]().

```mermaid
graph TD
    GLES3JNIView["GLES3JNIView.java"] -->|"init() / resize() / step()"| GLES3JNILib["GLES3JNILib (JNI)"]
    GLES3JNILib --> RendererBase["Renderer (gles3jni.h)"]
    RendererBase --> RendererES2["RendererES2 (RendererES2.cpp)"]
    RendererBase --> RendererES3["RendererES3 (RendererES3.cpp)"]

    sub-2["Natural Language to Code Space: gles3jni Architecture"]
    style sub-2 fill:none,stroke:none
```
*Sources: [gles3jni/app/build.gradle:1-30](), [gles3jni/app/src/main/cpp/CMakeLists.txt:1-21](), [gles3jni/app/src/main/cpp/gles3jni.h:70-103](), [gles3jni/app/src/main/java/com/android/gles3jni/GLES3JNIView.java:33-59]()*

---

## 3. OpenGL ES 2.0 Fallback Implementation (`RendererES2`)

When running on hardware or contexts limited to OpenGL ES 2.0, `RendererES2` provides a compatibility path.

### Implementation Details
- **Shaders**: Uses GLSL ES 1.00 shaders (`#version 100`), passing scale/rotation matrices (`scaleRot`) and translation vectors (`offset`) as uniform variables [gles3jni/app/src/main/cpp/RendererES2.cpp:21-39]().
- **Buffers**: A single vertex buffer `mVB` is generated and populated with `QUAD` vertex data once during initialization (`GL_STATIC_DRAW`) [gles3jni/app/src/main/cpp/RendererES2.cpp:84-98]().
- **Draw Loop**: Because ES 2.0 lacks hardware instancing or advanced buffer mapping ranges out of the box, `RendererES2::draw()` loops through each instance, updating uniform values per-iteration and issuing separate `glDrawArrays(GL_TRIANGLE_STRIP, 0, 4)` calls [gles3jni/app/src/main/cpp/RendererES2.cpp:120-136]().
- **Memory Management**: Offset and transform buffers (`mOffsets`, `mScaleRot`) reside in client-side arrays (`mapOffsetBuf()` and `mapTransformBuf()` return direct pointers to member arrays) [gles3jni/app/src/main/cpp/RendererES2.cpp:48-51]().

*Sources: [gles3jni/app/src/main/cpp/RendererES2.cpp:21-136]*

---

## 4. OpenGL ES 3.0 Hardware Instancing Implementation (`RendererES3`)

`RendererES3` leverages OpenGL ES 3.0 features to render multiple instances efficiently in a single draw call.

### Vertex Array Objects and Attributes
- **Shaders**: Uses GLSL ES 3.00 shaders (`#version 300 es`) with explicit attribute locations (`layout(location = ...)`), combining per-vertex attributes (`pos`, `color`) with per-instance attributes (`scaleRot`, `offset`) [gles3jni/app/src/main/cpp/RendererES3.cpp:29-49]().
- **VAO & Buffers**: Sets up a Vertex Array Object (`mVBState`) and multiple VBOs (`mVB[VB_COUNT]`) for geometry, transform matrices, and offsets [gles3jni/app/src/main/cpp/RendererES3.cpp:86-102]().
- **Attribute Divisors**: Configures instance divisors via `glVertexAttribDivisor(SCALEROT_ATTRIB, 1)` and `glVertexAttribDivisor(OFFSET_ATTRIB, 1)`, instructing the GPU to advance the attribute data once per instance rather than per vertex [gles3jni/app/src/main/cpp/RendererES3.cpp:111-122]().

### Buffer Mapping and Instanced Drawing
- **Buffer Mapping**: Implements `mapOffsetBuf()` and `mapTransformBuf()` using `glMapBufferRange()` with `GL_MAP_WRITE_BIT` and `GL_MAP_INVALIDATE_BUFFER_BIT` flags for high-performance streaming updates without CPU-GPU synchronization stalls [gles3jni/app/src/main/cpp/RendererES3.cpp:140-156]().
- **Rendering**: The draw call reduces to binding the program and VAO, followed by a single instanced call: `glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, numInstances)` [gles3jni/app/src/main/cpp/RendererES3.cpp:158-162]().

*Sources: [gles3jni/app/src/main/cpp/RendererES3.cpp:29-162]*

---

# Page: Vulkan Rendering

# Vulkan Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [hello-vulkan/README.md](hello-vulkan/README.md)
- [hello-vulkan/app/build.gradle](hello-vulkan/app/build.gradle)
- [hello-vulkan/app/src/main/AndroidManifest.xml](hello-vulkan/app/src/main/AndroidManifest.xml)
- [hello-vulkan/app/src/main/cpp/CMakeLists.txt](hello-vulkan/app/src/main/cpp/CMakeLists.txt)
- [hello-vulkan/app/src/main/cpp/hellovk.h](hello-vulkan/app/src/main/cpp/hellovk.h)
- [hello-vulkan/app/src/main/cpp/vk_main.cpp](hello-vulkan/app/src/main/cpp/vk_main.cpp)
- [hello-vulkan/app/src/main/java/com/android/hellovk/VulkanActivity.kt](hello-vulkan/app/src/main/java/com/android/hellovk/VulkanActivity.kt)
- [hello-vulkan/app/src/main/res/mipmap-hdpi/ic_launcher.png](hello-vulkan/app/src/main/res/mipmap-hdpi/ic_launcher.png)
- [hello-vulkan/app/src/main/res/mipmap-mdpi/ic_launcher.png](hello-vulkan/app/src/main/res/mipmap-mdpi/ic_launcher.png)
- [hello-vulkan/app/src/main/res/mipmap-xhdpi/ic_launcher.png](hello-vulkan/app/src/main/res/mipmap-xhdpi/ic_launcher.png)
- [settings.gradle](settings.gradle)

</details>



## Purpose and Scope

This document explains the implementation of Vulkan graphics rendering in the Android NDK Samples repository, specifically focusing on the `hello-vulkan` sample (`hello-vulkan/app`). It illustrates how to set up a Vulkan graphics pipeline on Android, compile shaders using Gradle's shader compilation feature, manage the `hellovk.h` renderer structure, and adhere to architecture (ABI) constraints.

For information about OpenGL ES graphics samples, see [Graphics Samples](#5) and [Teapot Samples](#5.1).

Sources: [hello-vulkan/README.md:1-40](), [hello-vulkan/app/build.gradle:22-55]()

## Overview of the Hello Vulkan Sample

The `hello-vulkan` sample demonstrates a minimal implementation of Vulkan rendering on Android. It renders a simple triangle with a changing background color to illustrate Vulkan's core concepts. The sample showcases:

- Setting up a Vulkan instance, device, and swapchain
- Creating render passes, graphics pipelines, and framebuffers
- Managing descriptor sets and uniform buffers
- Handling device orientation changes and pre-rotation
- Integration with AndroidX `GameActivity`

```mermaid
graph TD
    subgraph "Android Application Layer"
        VActivity["VulkanActivity.kt"]
    end
    
    subgraph "Native Bridge"
        Main["android_main()"]
        GameActivity["GameActivity Native Glue"]
    end
    
    subgraph "Vulkan Implementation"
        HelloVK["HelloVK Class"]
        Instance["Vulkan Instance"]
        Device["Physical/Logical Device"]
        Pipeline["Graphics Pipeline"]
        SwapChain["Swapchain Management"]
        RenderLoop["Rendering Loop"]
    end
    
    VActivity --> GameActivity
    GameActivity --> Main
    Main --> HelloVK
    HelloVK --> Instance
    HelloVK --> Device
    HelloVK --> Pipeline
    HelloVK --> SwapChain
    HelloVK --> RenderLoop
```

Sources: [hello-vulkan/app/src/main/cpp/hellovk.h](), [hello-vulkan/app/src/main/cpp/vk_main.cpp](), [hello-vulkan/app/src/main/java/com/android/hellovk/VulkanActivity.kt]()

## Shader Compilation in Gradle

The build system in `hello-vulkan/app/build.gradle` uses Android Gradle Plugin's built-in shader compilation capabilities to compile GLSL shaders into SPIR-V format during the build step.

```groovy
android {
    defaultConfig {
        shaders {
            glslcArgs.addAll(['-c'])
        }
    }
    buildFeatures {
        shaders true
    }
}
```

By enabling `buildFeatures { shaders true }`, AGP automatically invokes the shader compiler (`glslc`) on shader files located in the project's assets or source directories, passing the `-c` argument specified in `glslcArgs`. The resulting SPIR-V binaries are packaged into the application assets, where `hellovk.h` loads them at runtime using `AAssetManager`.

Sources: [hello-vulkan/app/build.gradle:35-54](), [hello-vulkan/app/src/main/cpp/hellovk.h:78-91]()

## hellovk.h Renderer Structure

The core Vulkan engine architecture is encapsulated in the `vkt::HelloVK` class defined in `hellovk.h`, alongside supporting structures and macros.

```mermaid
graph TB
    subgraph "hellovk.h"
        HelloVK["HelloVK Class"]
        UBO["UniformBufferObject"]
        QFI["QueueFamilyIndices"]
        SCS["SwapChainSupportDetails"]
        Helper["LoadBinaryFileToVector()"]
    end
    
    subgraph "vk_main.cpp"
        Engine["VulkanEngine struct"]
        Cmd["HandleCmd()"]
        Input["HandleInputEvents()"]
        Main["android_main()"]
    end
    
    Main --> Engine
    Engine --> HelloVK
    Engine --> Cmd
    Engine --> Input
    HelloVK --> UBO
    HelloVK --> QFI
    HelloVK --> SCS
    HelloVK --> Helper
```

### Key Structures and Lifecycle Methods
- `UniformBufferObject`: Wraps the model-view-projection (`mvp`) transformation matrix array `std::array<float, 16> mvp` [hello-vulkan/app/src/main/cpp/hellovk.h:56-58]().
- `QueueFamilyIndices`: Tracks optional `graphicsFamily` and `presentFamily` queues [hello-vulkan/app/src/main/cpp/hellovk.h:60-66]().
- `HelloVK` Methods: Manages initialization (`initVulkan()`), frame rendering (`render()`), cleanup (`cleanup()`), swapchain teardown (`cleanupSwapChain()`), and window resetting (`reset()`) [hello-vulkan/app/src/main/cpp/hellovk.h:176-184]().

Sources: [hello-vulkan/app/src/main/cpp/hellovk.h:56-184](), [hello-vulkan/app/src/main/cpp/vk_main.cpp:42-154]()

## ABI Constraints and Configuration

The `hello-vulkan` sample has strict ABI configuration requirements defined in `hello-vulkan/app/build.gradle`:

```groovy
        ndk {
            // GameActivity doesn't currently (August 2025) include riscv64
            // libraries.
            abiFilters.remove("riscv64")
        }
```

Because AndroidX `GameActivity` and certain native static libraries do not provide `riscv64` prebuilt binaries in all NDK toolchains or versions, the build configuration explicitly removes `riscv64` from `abiFilters`. Additionally, the build enforces `minSdk 30` and configures CMake with `-DANDROID_STL=c++_shared` [hello-vulkan/app/build.gradle:25-34]().

Sources: [hello-vulkan/app/build.gradle:25-43]()

---

# Page: Audio, Media and MIDI Samples

# Audio, Media and MIDI Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio-echo/README.md](audio-echo/README.md)
- [bitmap-plasma/README.md](bitmap-plasma/README.md)
- [bitmap-plasma/screenshot.png](bitmap-plasma/screenshot.png)
- [endless-tunnel/README.md](endless-tunnel/README.md)
- [endless-tunnel/screenshot.png](endless-tunnel/screenshot.png)
- [gles3jni/README.md](gles3jni/README.md)
- [gles3jni/screenshot.png](gles3jni/screenshot.png)
- [hello-gl2/README.md](hello-gl2/README.md)
- [hello-gl2/screenshot.png](hello-gl2/screenshot.png)
- [hello-jni/README.md](hello-jni/README.md)
- [native-activity/README.md](native-activity/README.md)
- [native-audio/README.md](native-audio/README.md)
- [native-audio/screenshot.png](native-audio/screenshot.png)
- [native-codec/README.md](native-codec/README.md)
- [native-codec/screenshot.png](native-codec/screenshot.png)
- [native-media/README.md](native-media/README.md)
- [san-angeles/README.md](san-angeles/README.md)

</details>



This page provides an overview of the audio, video, and MIDI processing samples in the Android NDK samples repository. These samples demonstrate low-level media pipelines, including audio recording and playback via OpenSL ES, hardware-accelerated video decoding using `AMediaCodec`, and real-time musical instrument digital interface communication via `AMidi`. 

Note that legacy samples such as `hello-oboe` and `audio-echo` have been removed in favor of the standalone [Oboe](https://github.com/google/oboe) repository [audio-echo/README.md:3-6](), and `native-media` has been replaced by `native-codec` [native-media/README.md:1-5]().

```mermaid
flowchart TD
    subgraph "Audio, Media and MIDI Domain"
        Audio["Native Audio\n(OpenSL ES Engine)"]
        Codec["Native Codec\n(AMediaCodec / AMediaExtractor)"]
        Midi["Native MIDI\n(AMidi API / AppMidiManager)"]
    end
    
    subgraph "Child Pages"
        P61["Native Audio (#6.1)"]
        P62["Native Codec (#6.2)"]
        P63["Native MIDI (#6.3)"]
    end
    
    Audio --> P61
    Codec --> P62
    Midi --> P63
```
Sources: [native-audio/README.md:3-14](), [native-codec/README.md:1-4](), [audio-echo/README.md:3-6]()

---

## 6.1 Native Audio (OpenSL ES)

The `native-audio` sample demonstrates how to play and record audio streams from C/C++ using the OpenSL ES API coupled with a JNI bridge [native-audio/README.md:3-5](). It initializes standard audio engines, output mixes, buffer queues, and audio recorders without utilizing the fast audio path.

Developers should note that OpenSL ES is deprecated starting from Android 11 [native-audio/README.md:11-14](); new development should target the [Oboe](https://github.com/google/oboe) library [audio-echo/README.md:3-6](). For deep technical walkthroughs on the JNI surface, OpenSL ES lifecycle management, and migration guidance, see [Native Audio (OpenSL ES)](#6.1).

Sources: [native-audio/README.md:3-14](), [audio-echo/README.md:3-6]()

---

## 6.2 Native Codec

The `native-codec` sample illustrates how to decode compressed video streams (such as `testfile.mp4` stored in assets) directly to an `ANativeWindow` surface using native NDK media APIs [native-codec/README.md:1-12](). 

It uses `AMediaExtractor` to parse container formats and `AMediaCodec` to manage hardware-accelerated decoding loops entirely within native code, bridging container demuxing to graphic display surfaces. For full configuration details and implementation steps, see [Native Codec](#6.2).

Sources: [native-codec/README.md:1-12]()

---

## 6.3 Native MIDI

The `native-midi` sample demonstrates integration with the `AMidi` NDK library, allowing C/C++ applications to send and receive MIDI data with minimal overhead. 

The sample utilizes a companion Java manager (`AppMidiManager`) for device discovery and permissions, handing off raw MIDI streams to native callback handlers for playback or loopback echoing. For complete details on device enumeration, buffer transport, and callback setups, see [Native MIDI](#6.3).

Sources: [native-midi/README.md:1-5]()

---

# Page: Native Audio (OpenSL ES)

# Native Audio (OpenSL ES)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-audio/app/src/main/cpp/CMakeLists.txt](native-audio/app/src/main/cpp/CMakeLists.txt)
- [native-audio/app/src/main/cpp/native-audio-jni.cpp](native-audio/app/src/main/cpp/native-audio-jni.cpp)
- [native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java](native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java)
- [native-audio/app/src/main/res/layout/main.xml](native-audio/app/src/main/res/layout/main.xml)
- [native-audio/app/src/main/res/values/strings.xml](native-audio/app/src/main/res/values/strings.xml)

</details>



## Purpose and Scope

This document provides a comprehensive technical explanation of the `native-audio` sample within the Android NDK samples repository. The sample demonstrates how to implement low-latency audio playback and recording in native C++ code using the OpenSL ES API via a Java Native Interface (JNI) bridge. It covers audio clip playback, asset streaming, buffer queue management, URI playback, environmental reverb effects, and recording capabilities.

> **Note**: OpenSL ES is deprecated starting from Android 11. Developers are strongly encouraged to use the cross-platform [Oboe library](https://github.com/google/oboe) for high-performance low-latency audio on Android.

Sources: [native-audio/app/src/main/cpp/CMakeLists.txt:20-28](), [native-audio/app/src/main/cpp/native-audio-jni.cpp:18-22]()

## Architecture Overview

The `native-audio` sample employs a hybrid architecture splitting control logic between a Java/Kotlin Android activity and a native C++ engine communicating through JNI functions.

### System Architecture & Code Mapping

```mermaid
flowchart TD
    subgraph "Java Layer"
        NativeAudio["NativeAudio.java\n(Activity & UI Controller)"]
        AssetManager["AssetManager\n(getAssets)"]
        AudioManager["AudioManager\n(Fast Audio Properties)"]
    end

    subgraph "JNI / Native Layer"
        NativeJNICpp["native-audio-jni.cpp\n(JNI Entrypoints)"]
        Engine["OpenSL ES Engine\n(engineObject / SLEngineItf)"]
        subgraph "Audio Interfaces"
            BufferPlayer["bqPlayerBufferQueue\n(SLAndroidSimpleBufferQueueItf)"]
            AssetPlayer["fdPlayerObject / uriPlayerObject"]
            Recorder["recorderBufferQueue\n(SLRecordItf)"]
            Reverb["outputMixEnvironmentalReverb\n(SLEnvironmentalReverbItf)"]
        end
    end

    NativeAudio -->|"createEngine()\ncreateBufferQueueAudioPlayer()"| NativeJNICpp
    NativeAudio -->|"getAssets()"| AssetManager
    NativeAudio -->|"PROPERTY_OUTPUT_SAMPLE_RATE"| AudioManager
    NativeJNICpp --> Engine
    Engine --> BufferPlayer
    Engine --> AssetPlayer
    Engine --> Recorder
    Engine --> Reverb
```

The diagram above bridges the natural language conceptual architecture to specific code entities in `NativeAudio.java` and `native-audio-jni.cpp`.

Sources: [native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:68-88](), [native-audio/app/src/main/cpp/native-audio-jni.cpp:52-101]()

### Audio Signal Flow

```mermaid
flowchart LR
    subgraph "Sources"
        AssetFiles["Embedded Assets\n(background.mp3)"]
        RawClips["Pre-recorded Clips\n(hello[], android[])"]
        Generated["Sawtooth Buffer\n(sawtoothBuffer)"]
        Mic["Microphone Input\n(recorderBuffer)"]
    end

    subgraph "Native Processors"
        AssetPlayer["fdPlayerObject"]
        BufPlayer["bqPlayerBufferQueue"]
        Rec["recorderBufferQueue"]
    end

    subgraph "Effects & Output"
        Reverb["outputMixEnvironmentalReverb\n(Stone Corridor)"]
        Speaker["Device Audio Output\n(SLPlayItf)"]
    end

    AssetFiles --> AssetPlayer
    RawClips --> BufPlayer
    Generated --> BufPlayer
    Mic --> Rec
    Rec --> BufPlayer
    
    AssetPlayer --> Reverb
    BufPlayer --> Reverb
    Reverb --> Speaker
```

Sources: [native-audio/app/src/main/cpp/native-audio-jni.cpp:43-115](), [native-audio/app/src/main/cpp/native-audio-jni.cpp:198-216]()

## Key Components

### Java UI and Activity (`NativeAudio.java`)

The `NativeAudio` class extends `Activity` (`[native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:40-41]()`) and coordinates user interactions via `[native-audio/app/src/main/res/layout/main.xml]()`. It initializes native hooks on startup:
1. Calls `createEngine()` to initialize OpenSL ES (`[native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:71]()`).
2. Queries `AudioManager` for output sample rate and buffer frames for low-latency configuration (`[native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:81-87]()`).
3. Invokes `createBufferQueueAudioPlayer()` (`[native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:88]()`).

### Native Implementation (`native-audio-jni.cpp`)

The native library `native-audio-jni` is built via CMake (`[native-audio/app/src/main/cpp/CMakeLists.txt:7-9]`) and links against `OpenSLES`, `android`, and `log` (`[native-audio/app/src/main/cpp/CMakeLists.txt:12-18]()`). It maintains global state structures for OpenSL ES objects:
- `engineObject` and `engineEngine`: Root OpenSL ES engine interface (`[native-audio/app/src/main/cpp/native-audio-jni.cpp:53-54]()`).
- `outputMixObject` and `outputMixEnvironmentalReverb`: Output mix and environmental reverb effects (`[native-audio/app/src/main/cpp/native-audio-jni.cpp:57-58]()`).
- `bqPlayerObject`, `bqPlayerPlay`, `bqPlayerBufferQueue`: Buffer queue audio player interfaces (`[native-audio/app/src/main/cpp/native-audio-jni.cpp:61-64]()`).
- `recorderObject`, `recorderRecord`, `recorderBufferQueue`: Audio recorder interfaces (`[native-audio/app/src/main/cpp/native-audio-jni.cpp:98-100]()`).

Sources: [native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:61-89](), [native-audio/app/src/main/cpp/CMakeLists.txt:7-18](), [native-audio/app/src/main/cpp/native-audio-jni.cpp:52-100]()

## Implementation Details

### Fast Audio Path Detection

To achieve low-latency audio playback, `NativeAudio.java` queries the `AudioManager` for the optimal output sample rate and frames per buffer when running on API level 17 or higher (`[native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:81-87]()`).

```mermaid
flowchart TD
    Start["onCreate()"] --> CheckAPI{"Build.VERSION.SDK_INT\n>= JELLY_BEAN_MR1"}
    CheckAPI -->|Yes| QueryProps["Query AudioManager properties:\nPROPERTY_OUTPUT_SAMPLE_RATE\nPROPERTY_OUTPUT_FRAMES_PER_BUFFER"]
    CheckAPI -->|No| DefaultVals["Pass sampleRate = 0,\nbufSize = 0"]
    QueryProps --> NativeCall["createBufferQueueAudioPlayer(sampleRate, bufSize)"]
    DefaultVals --> NativeCall
    NativeCall --> End["Configure OpenSL ES Buffer Queue"]
```

Sources: [native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:81-88]()

### Buffer Queue Player Callback

Playback buffering is managed via `bqPlayerCallback` (`[native-audio/app/src/main/cpp/native-audio-jni.cpp:199-216]()`), which enqueues subsequent buffers when previous blocks complete:

```cpp
void bqPlayerCallback([[maybe_unused]] SLAndroidSimpleBufferQueueItf bq, void*) {
  assert(bq == bqPlayerBufferQueue);
  if (--nextCount > 0 && NULL != nextBuffer && 0 != nextSize) {
    SLresult result = (*bqPlayerBufferQueue)->Enqueue(bqPlayerBufferQueue, nextBuffer, nextSize);
    ...
  } else {
    releaseResampleBuf();
  }
}
```

Sources: [native-audio/app/src/main/cpp/native-audio-jni.cpp:199-216]()

## Deprecation Guidance and Known Issues

1. **OpenSL ES Deprecation**: OpenSL ES was deprecated in Android 11. For new development or migration of existing native audio codebases, developers should adopt [Oboe](https://github.com/google/oboe).
2. **RISC-V and Deprecation Warnings**: When building for architectures like `riscv64`, compilation flags suppress deprecated declaration warnings due to NDK API constraints on newer architectures (`[native-audio/app/src/main/cpp/CMakeLists.txt:20-28]()`).
3. **URI Player Bug**: The native URI player encountered issues on Android 21+ (`b/29321867`), leading to conditional handling in UI listeners (`[native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:154-156]()`).

Sources: [native-audio/app/src/main/cpp/CMakeLists.txt:20-28](), [native-audio/app/src/main/java/com/example/nativeaudio/NativeAudio.java:154-156]()

---

# Page: Native Codec

# Native Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-codec/app/src/main/assets/clips/testfile.mp4](native-codec/app/src/main/assets/clips/testfile.mp4)
- [native-codec/app/src/main/cpp/CMakeLists.txt](native-codec/app/src/main/cpp/CMakeLists.txt)
- [native-codec/app/src/main/cpp/native-codec-jni.cpp](native-codec/app/src/main/cpp/native-codec-jni.cpp)
- [native-codec/app/src/main/java/com/example/nativecodec/MyGLSurfaceView.java](native-codec/app/src/main/java/com/example/nativecodec/MyGLSurfaceView.java)
- [native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java](native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java)
- [native-codec/app/src/main/res/values/strings.xml](native-codec/app/src/main/res/values/strings.xml)

</details>



The purpose and scope of this section is to document `native-codec`, a sample demonstrating how to use the Android NDK media APIs (`AMediaCodec` and `AMediaExtractor`) to decode video streams from an asset file and render them directly to a target `Surface` or `SurfaceTexture` via JNI.

## Overview of Native Codec

The `native-codec` module illustrates how to bypass Java-side media playback wrappers for performance-critical or pipeline-integrated video decoding. It leverages the NDK Media APIs introduced in API level 21:
- `AMediaExtractor`: Extracts individual media stream tracks (such as video tracks) from an asset file descriptor or data source.
- `AMediaCodec`: Provides low-level access to hardware and software codecs for decoding compressed media buffers.
- `ANativeWindow` / `SurfaceTexture`: Serves as the rendering target (video sink) where decoded frames are drawn.

The sample provides a dual-sink architecture allowing decoded frames to be directed either into a standard `SurfaceView` (`SurfaceHolder`) or an OpenGL ES-backed `TextureView` / `GLSurfaceView` (`SurfaceTexture`).

## Architecture and Data Flow

The native implementation relies on a background event loop (`looper.cpp` / `mylooper`) to continuously pump codec input and output buffers without blocking the main thread or the UI thread.

```mermaid
title "Native Codec Architecture & Data Flow"
graph TD
    subgraph "Java Layer"
        A[NativeCodec.java] -->|assetMgr, filename| B[CreateStreamingMediaPlayer]
        C[MyGLSurfaceView.java] -->|SurfaceTexture| D[SurfaceTexture.OnFrameAvailableListener]
    end

    subgraph "JNI / Native Layer"
        B -->|AAssetManager_open| E[AMediaExtractor]
        B -->|AMediaCodec_createCodecByName| F[AMediaCodec]
        F -->|Render Target| G[ANativeWindow]
        
        H[mylooper] -->|kMsgCodecBuffer| I[doCodecWork]
        I -->|AMediaCodec_dequeueInputBuffer| E
        I -->|AMediaCodec_queueInputBuffer| F
        F -->|AMediaCodec_dequeueOutputBuffer| G
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `native-codec/app/src/main/cpp/native-codec-jni.cpp` [native-codec/app/src/main/cpp/native-codec-jni.cpp:1](), `native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java` [native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java:1]()*.

## Key Functions and Implementation Details

### Build Configuration and Dependencies

The native library is built using CMake via `add_app_library()` and links against necessary NDK system libraries including `mediandk`, `OpenMAXAL`, `android`, and `log`. It also consumes the shared `:base` library module.

```mermaid
title "CMake Dependency Graph for native-codec"
graph LR
    subgraph "CMake Target"
        A[native-codec-jni]
    end
    subgraph "Linked Libraries"
        A --> B[base::base]
        A --> C[android]
        A --> D[log]
        A --> E[mediandk]
        A --> F[OpenMAXAL]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `native-codec/app/src/main/cpp/CMakeLists.txt` [native-codec/app/src/main/cpp/CMakeLists.txt:1-19]()*.

### Core Worker Loop (`doCodecWork`)

The decoding loop runs asynchronously, coordinated by the `mylooper` class (`native-codec-jni.cpp`). For every iteration triggered by `kMsgCodecBuffer`:
1. **Input Handling**: Dequeues an available input buffer from `AMediaCodec_dequeueInputBuffer`, reads compressed sample data via `AMediaExtractor_readSampleData`, and queues it back into the codec using `AMediaCodec_queueInputBuffer` [native-codec/app/src/main/cpp/native-codec-jni.cpp:90-110]().
2. **Output Handling**: Dequeues decoded buffers with `AMediaCodec_dequeueOutputBuffer`. Frames are paced according to their presentation timestamp (`presentationTimeUs`), and released to the target surface using `AMediaCodec_releaseOutputBuffer` [native-codec/app/src/main/cpp/native-codec-jni.cpp:112-144]().

```mermaid
title "Codec Buffer Processing Loop"
graph TD
    Start([kMsgCodecBuffer]) --> CheckInput[Check sawInputEOS]
    CheckInput -->|False| DequeueIn[AMediaCodec_dequeueInputBuffer]
    DequeueIn --> ReadSample[AMediaExtractor_readSampleData]
    ReadSample --> QueueIn[AMediaCodec_queueInputBuffer]
    QueueIn --> Advance[AMediaExtractor_advance]
    
    Advance --> CheckOutput[Check sawOutputEOS]
    CheckInput -->|True| CheckOutput
    
    CheckOutput -->|False| DequeueOut[AMediaCodec_dequeueOutputBuffer]
    DequeueOut --> Pace[Calculate Presentation Delay & Sleep]
    Pace --> Release[AMediaCodec_releaseOutputBuffer]
    Release --> RePost{More Work?}
    
    RePost -->|Yes| PostMsg[mlooper->post kMsgCodecBuffer]
    RePost -->|No| End([Done])

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style DequeueIn fill:#fff,stroke:#333,stroke-width:2px
    style DequeueOut fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `native-codec/app/src/main/cpp/native-codec-jni.cpp` [native-codec/app/src/main/cpp/native-codec-jni.cpp:89-149]()*.

### JNI Asset Integration

To load media files without copying them to disk, the application accesses asset files via standard `AAssetManager` APIs retrieved from the Java `AssetManager` instance:

```cpp
off_t outStart, outLen;
int fd = AAsset_openFileDescriptor(
    AAssetManager_open(AAssetManager_fromJava(env, assetMgr), utf8, 0),
    &outStart, &outLen);
```
*Sources: `native-codec/app/src/main/cpp/native-codec-jni.cpp` [native-codec/app/src/main/cpp/native-codec-jni.cpp:209-212]()*.

The resulting file descriptor and offset are passed directly to `AMediaExtractor_setDataSourceFd`.

## Summary of Source Files

| File Path | Role / Description |
| :--- | :--- |
| `native-codec/app/src/main/cpp/CMakeLists.txt` | Defines the CMake build configuration, linking `mediandk` and other dependencies. |
| `native-codec/app/src/main/cpp/native-codec-jni.cpp` | Implements JNI bindings, `workerdata`, `mylooper`, and the `AMediaCodec`/`AMediaExtractor` pipeline. |
| `native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java` | Main Android Activity managing UI controls, spinners, and video sink selection. |
| `native-codec/app/src/main/java/com/example/nativecodec/MyGLSurfaceView.java` | OpenGL ES renderer handling `SurfaceTexture` updates for texture-backed video sinks. |

Sources: 
- `native-codec/app/src/main/cpp/CMakeLists.txt` [native-codec/app/src/main/cpp/CMakeLists.txt:1-19]()
- `native-codec/app/src/main/cpp/native-codec-jni.cpp` [native-codec/app/src/main/cpp/native-codec-jni.cpp:1-223]()
- `native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java` [native-codec/app/src/main/java/com/example/nativecodec/NativeCodec.java:1-182]()
- `native-codec/app/src/main/java/com/example/nativecodec/MyGLSurfaceView.java` [native-codec/app/src/main/java/com/example/nativecodec/MyGLSurfaceView.java:1-187]()

---

# Page: Native MIDI

# Native MIDI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native-midi/README.md](native-midi/README.md)
- [native-midi/app/.gitignore](native-midi/app/.gitignore)
- [native-midi/app/build.gradle](native-midi/app/build.gradle)
- [native-midi/app/proguard-rules.pro](native-midi/app/proguard-rules.pro)
- [native-midi/app/src/main/AndroidManifest.xml](native-midi/app/src/main/AndroidManifest.xml)
- [native-midi/app/src/main/cpp/AndroidDebug.h](native-midi/app/src/main/cpp/AndroidDebug.h)
- [native-midi/app/src/main/cpp/AppMidiManager.cpp](native-midi/app/src/main/cpp/AppMidiManager.cpp)
- [native-midi/app/src/main/cpp/CMakeLists.txt](native-midi/app/src/main/cpp/CMakeLists.txt)
- [native-midi/app/src/main/cpp/MainActivity.cpp](native-midi/app/src/main/cpp/MainActivity.cpp)
- [native-midi/app/src/main/cpp/MidiSpec.h](native-midi/app/src/main/cpp/MidiSpec.h)
- [native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java](native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java)

</details>



## Introduction and Purpose

The `native-midi` sample demonstrates how to use the Android Native MIDI API (`AMidi`), introduced in API level 29 (`native-midi/app/build.gradle:10-10`, `native-midi/README.md:5-8`). `AMidi` provides a low-overhead, native C/C++ data transport mechanism for sending and receiving raw MIDI byte streams without imposing high-level parsing or sequencer semantics (`native-midi/README.md:10-16`).

A critical design detail of both the Java MIDI API and `AMidi` is port directionality nomenclature, which is defined from the perspective of the connected MIDI peripheral rather than the host application (`native-midi/README.md:17-27`):
* An `AMidiOutputPort` is used by the application to receive MIDI data originating from a peripheral's output port (`native-midi/README.md:21-25`).
* An `AMidiInputPort` is used by the application to send MIDI data into a peripheral's input port (`native-midi/README.md:23-25`).

Sources: `native-midi/app/build.gradle:1-36`, `native-midi/README.md:1-38`

## Build Configuration and Native Dependencies

The module configures its build via `build.gradle`, enforcing a `minSdkVersion` of 29 and building native code with `c++_static` STL (`native-midi/app/build.gradle:8-17`). Prefab support is enabled to resolve native package dependencies (`native-midi/app/build.gradle:26-28`).

```groovy
android {
    defaultConfig {
        minSdkVersion 29
        externalNativeBuild {
            cmake {
                arguments "-DANDROID_STL=c++_static"
            }
        }
    }
    buildFeatures {
        prefab true
    }
}
```

The native build is driven by `CMakeLists.txt`, which integrates the shared `base` library package and links against the platform's `amidi`, `OpenSLES`, `android`, and `log` libraries (`native-midi/app/src/main/cpp/CMakeLists.txt:1-20`).

Sources: `native-midi/app/build.gradle:1-36`, `native-midi/app/src/main/cpp/CMakeLists.txt:1-20`

## Java-Side MIDI Device Discovery and Management

Device discovery and permission management are handled on the Java side within `AppMidiManager.java` (`native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java:30-111`). The `ScanMidiDevices()` routine queries the system `MidiManager` for connected devices and categorizes them based on input and output port availability (`native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java:53-74`).

```java
public void ScanMidiDevices(ArrayList<MidiDeviceInfo> sendDevices,
                             ArrayList<MidiDeviceInfo> receiveDevices) {
    sendDevices.clear();
    receiveDevices.clear();
    MidiDeviceInfo[] devInfos = mMidiManager.getDevices();
    for(MidiDeviceInfo devInfo : devInfos) {
        int numInPorts = devInfo.getInputPortCount();
        if (numInPorts > 0) {
            sendDevices.add(devInfo);
        }
        int numOutPorts = devInfo.getOutputPortCount();
        if (numOutPorts > 0) {
            receiveDevices.add(devInfo);
        }
    }
}
```

When a user selects a device, `openReceiveDevice()` or `openSendDevice()` invokes `MidiManager.openDevice()`, passing an asynchronous listener that triggers native initialization upon successful device opening (`native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java:79-111`).

Sources: `native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java:1-176`

## Native MIDI Data Flow and AMidi API Usage

The native implementation bridges Java MIDI objects to C structures and manages background polling threads for MIDI input.

### JNI Initialization and Method Registration

`MainActivity.cpp` initializes JNI references when the library loads using `JNI_OnLoad` and `RegisterNatives` (`native-midi/app/src/main/cpp/MainActivity.cpp:40-57`). The `InitNative` function caches the global `JavaVM` reference, the `MainActivity` instance, and the `onNativeMessageReceive` method ID (`native-midi/app/src/main/cpp/MainActivity.cpp:29-38`).

```mermaid
title "Code Entity Space: JNI Initialization and Registration Flow"
flowchart TD
    A["JNI_OnLoad"] --> B["env->FindClass(com/example/nativemidi/MainActivity)"]
    B --> C["env->RegisterNatives"]
    C --> D["InitNative"]
    D --> E["env->GetJavaVM(&theJvm)"]
    E --> F["env->NewGlobalRef(instance)"]
    F --> G["env->GetMethodID(onNativeMessageReceive)"]
```
Sources: `native-midi/app/src/main/cpp/MainActivity.cpp:1-58`

### Native Receive Pipeline and Threading

`AppMidiManager.cpp` manages native receive and send operations (`native-midi/app/src/main/cpp/AppMidiManager.cpp:1-236`). When `Java_com_example_nativemidi_AppMidiManager_startReadingMidi` is invoked, it unwraps the Java `MidiDevice` object into a native `AMidiDevice*` handle via `AMidiDevice_fromJava`, opens the target output port, and spawns `readThreadRoutine` (`native-midi/app/src/main/cpp/AppMidiManager.cpp:146-162`).

```mermaid
title "Natural Language Space to Code Entity Space: MIDI Receive Data Flow"
flowchart TD
    JavaDevice["MidiDevice (Java)"] -->|"AMidiDevice_fromJava()"| NativeDev["AMidiDevice* (Native)"]
    NativeDev -->|"AMidiOutputPort_open()"| OutPort["AMidiOutputPort*"]
    OutPort -->|"pthread_create()"| Thread["readThreadRoutine()"]
    Thread -->|"AMidiOutputPort_receive()"| Poll["Poll incomingMessage buffer"]
    Poll -->|"AMIDI_OPCODE_DATA"| Callback["SendTheReceivedData()"]
    Callback -->|"AttachCurrentThread()"| JVM["JavaVM"]
    JVM -->|"CallVoidMethod(onNativeMessageReceive)"| UI["MainActivity.onNativeMessageReceive()"]
```
Sources: `native-midi/app/src/main/cpp/AppMidiManager.cpp:47-177`, `native-midi/app/src/main/java/com/example/nativemidi/AppMidiManager.java:165-175`

Inside `readThreadRoutine`, `AMidiOutputPort_receive` is polled periodically to retrieve MIDI packets without burning excessive CPU cycles (`native-midi/app/src/main/cpp/AppMidiManager.cpp:91-131`):

```cpp
static void* readThreadRoutine(void* context) {
  (void)context;
  sReading = true;
  AMidiOutputPort* outputPort = sMidiOutputPort;

  const size_t MAX_BYTES_TO_RECEIVE = 128;
  uint8_t incomingMessage[MAX_BYTES_TO_RECEIVE];

  while (sReading) {
    usleep(2000);
    int32_t opcode;
    size_t numBytesReceived;
    int64_t timestamp;
    ssize_t numMessagesReceived = AMidiOutputPort_receive(
        outputPort, &opcode, incomingMessage, MAX_BYTES_TO_RECEIVE,
        &numBytesReceived, &timestamp);

    if (numMessagesReceived > 0 && numBytesReceived >= 0) {
      if (opcode == AMIDI_OPCODE_DATA &&
          (incomingMessage[0] & kMIDISysCmdChan) != kMIDISysCmdChan) {
        SendTheReceivedData(incomingMessage, numBytesReceived);
      }
    }
  }
  return NULL;
}
```

When data arrives, `SendTheReceivedData` attaches the current thread to the JVM and dispatches a byte array back to the Java layer via `midDataCallback` (`native-midi/app/src/main/cpp/AppMidiManager.cpp:47-60`).

Sources: `native-midi/app/src/main/cpp/AppMidiManager.cpp:1-236`, `native-midi/app/src/main/cpp/MainActivity.cpp:1-58`

---

# Page: Camera Samples

# Camera Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camera/basic/build.gradle](camera/basic/build.gradle)
- [camera/basic/src/main/AndroidManifest.xml](camera/basic/src/main/AndroidManifest.xml)
- [camera/basic/src/main/cpp/camera_manager.h](camera/basic/src/main/cpp/camera_manager.h)
- [camera/basic/src/main/cpp/camera_ui.cpp](camera/basic/src/main/cpp/camera_ui.cpp)
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java](camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java)
- [camera/camera-utils/build.gradle.kts](camera/camera-utils/build.gradle.kts)
- [camera/camera-utils/src/main/cpp/CMakeLists.txt](camera/camera-utils/src/main/cpp/CMakeLists.txt)
- [camera/camera-utils/src/main/cpp/camera_utils.cpp](camera/camera-utils/src/main/cpp/camera_utils.cpp)
- [camera/texture-view/build.gradle](camera/texture-view/build.gradle)
- [camera/texture-view/src/main/AndroidManifest.xml](camera/texture-view/src/main/AndroidManifest.xml)
- [camera/texture-view/src/main/java/com/sample/textureview/ViewActivity.java](camera/texture-view/src/main/java/com/sample/textureview/ViewActivity.java)

</details>



The Camera Samples demonstrate how to integrate camera functionality in Android applications using the NDK (Native Development Kit) and the Camera2 API. These samples showcase how to implement camera preview, capture images, and control camera parameters using native C++ code rather than Java. Additionally, the camera module family relies on a shared native utility library, `camera-utils`, which provides metadata tag translations and error code mappings [camera/camera-utils/src/main/cpp/CMakeLists.txt:1-12]().

```mermaid
graph TD
    subgraph "NDKCameraSamples"
        Basic["Basic Camera Sample"] --> BasicDetail["For details, see Basic Camera #7.1"]
        TextureView["TextureView Camera Sample"] --> TVDetail["For details, see TextureView Camera #7.2"]
        Utils["camera-utils Library"] --> UtilsDetail["Shared metadata and error translation"]
        Basic -.-> Utils
        TextureView -.-> Utils
    end
```
Sources: [camera/basic/build.gradle:1-31](), [camera/texture-view/build.gradle:1-32](), [camera/camera-utils/src/main/cpp/CMakeLists.txt:1-12]()

## Camera2 API Model

The samples are built upon the Android Camera2 API (`<camera/NdkCameraManager.h>`, `<camera/NdkCameraDevice.h>`), exposed through the NDK. Understanding the relationship between key Camera2 components is essential for working with these samples:

```mermaid
graph TD
    subgraph "Camera2APIComponents"
        CM["ACameraManager"] --> CD["ACameraDevice"]
        CD --> CS["ACameraCaptureSession"]
        CS --> CR["ACaptureRequest"]
        CR --> Target["ACameraOutputTarget"]
        CR --> Settings["Camera Settings (Exposure, Sensitivity)"]
        Target --> Window["ANativeWindow (Preview/Capture Surface)"]
    end
```

The Camera2 programming model follows this workflow:
1. Use `ACameraManager` to enumerate camera devices [camera/basic/src/main/cpp/camera_manager.h:71-100]().
2. Open an `ACameraDevice` for the selected camera [camera/basic/src/main/cpp/camera_manager.h:121-124]().
3. Create an `ACameraCaptureSession` with one or more output targets [camera/basic/src/main/cpp/camera_manager.h:101-102]().
4. Create and submit `ACaptureRequest` instances to control the camera and capture images [camera/basic/src/main/cpp/camera_manager.h:59-66]().

Sources: [camera/basic/src/main/cpp/camera_manager.h:16-139](), [camera/texture-view/src/main/cpp/camera_manager.h:16-154]()

## Basic Camera

The Basic Camera sample implements a complete camera application featuring camera preview with YUV-to-RGB conversion, JPEG photo capture, and manual camera parameter adjustments (exposure time and sensitivity sliders) [camera/basic/src/main/cpp/camera_engine.h:18-81](), [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:100-350](). It uses `NativeActivity` and a native engine to manage capture sessions and image readers.

For deep technical details on `CameraActivity` permissions flow, the native `camera_manager` and `camera_engine`, listeners, `ImageReader` JPEG capture, and UI interactions, see [Basic Camera](#7.1).

Sources: [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:16-379](), [camera/basic/src/main/cpp/camera_engine.h:18-81]()

## TextureView Camera

The TextureView Camera sample demonstrates how to render camera preview frames directly into an Android `TextureView` surface [camera/texture-view/src/main/java/com/sample/textureview/ViewActivity.java:42-115](). It utilizes a lightweight native camera engine to configure the preview stream and handle lifecycle events through surface texture listeners.

For full implementation details on previewing camera frames in a `TextureView` with a native camera engine and lifecycle integration, see [TextureView Camera](#7.2).

Sources: [camera/texture-view/src/main/java/com/sample/textureview/ViewActivity.java:16-263](), [camera/texture-view/build.gradle:1-32]()

## Shared Camera Utilities (`camera-utils`)

The `:camera:camera-utils` library provides shared C++ helper functions used across camera samples, specifically translating camera status codes (`camera_status_t`) and metadata tags (`acamera_metadata_tag_t`) into human-readable strings for logging and debugging [camera/camera-utils/src/main/cpp/camera_utils.cpp:44-166](). Built as a static library via CMake [camera/camera-utils/src/main/cpp/CMakeLists.txt:1-12](), it exposes its headers through Prefab publishing [camera/camera-utils/build.gradle.kts:1-27]() so that dependent application modules can link against it seamlessly [camera/basic/build.gradle:27-31]().

Sources: [camera/camera-utils/src/main/cpp/camera_utils.cpp:1-457](), [camera/camera-utils/src/main/cpp/CMakeLists.txt:1-12](), [camera/camera-utils/build.gradle.kts:1-27](), [camera/basic/build.gradle:27-31]()

---

# Page: Basic Camera

# Basic Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camera/basic/build.gradle](camera/basic/build.gradle)
- [camera/basic/src/main/AndroidManifest.xml](camera/basic/src/main/AndroidManifest.xml)
- [camera/basic/src/main/cpp/camera_engine.cpp](camera/basic/src/main/cpp/camera_engine.cpp)
- [camera/basic/src/main/cpp/camera_engine.h](camera/basic/src/main/cpp/camera_engine.h)
- [camera/basic/src/main/cpp/camera_listeners.cpp](camera/basic/src/main/cpp/camera_listeners.cpp)
- [camera/basic/src/main/cpp/camera_manager.cpp](camera/basic/src/main/cpp/camera_manager.cpp)
- [camera/basic/src/main/cpp/camera_manager.h](camera/basic/src/main/cpp/camera_manager.h)
- [camera/basic/src/main/cpp/camera_ui.cpp](camera/basic/src/main/cpp/camera_ui.cpp)
- [camera/basic/src/main/cpp/image_reader.cpp](camera/basic/src/main/cpp/image_reader.cpp)
- [camera/basic/src/main/cpp/image_reader.h](camera/basic/src/main/cpp/image_reader.h)
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java](camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java)
- [camera/basic/src/main/res/layout/widgets.xml](camera/basic/src/main/res/layout/widgets.xml)
- [camera/texture-view/build.gradle](camera/texture-view/build.gradle)
- [camera/texture-view/src/main/AndroidManifest.xml](camera/texture-view/src/main/AndroidManifest.xml)
- [camera/texture-view/src/main/cpp/camera_listeners.cpp](camera/texture-view/src/main/cpp/camera_listeners.cpp)
- [camera/texture-view/src/main/java/com/sample/textureview/ViewActivity.java](camera/texture-view/src/main/java/com/sample/textureview/ViewActivity.java)

</details>



This document describes the "Basic Camera" sample in the Android NDK Samples repository (`camera/basic`), which demonstrates how to use the NDK Camera API (`<camera/NdkCameraManager.h>`, `<camera/NdkCameraDevice.h>`, `<media/NdkImageReader.h>`) to preview camera frames and capture photos with manual camera controls (exposure and sensitivity). For a texture-based camera implementation, see the companion `texture-view` sample.

## Overview

The Basic Camera sample provides a native implementation of camera functionality using the NDK Camera API. It demonstrates:

- Runtime camera and storage permissions handling via `CameraActivity` [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:185-236]()
- Preview frame display with direct rendering via `ANativeWindow` [camera/basic/src/main/cpp/camera_engine.cpp:155-172]()
- Manual camera controls for exposure time and sensitivity (ISO) [camera/basic/src/main/cpp/camera_ui.cpp:141-150]()
- Photo capture with JPEG saving to external storage via `ImageReader` [camera/basic/src/main/cpp/image_reader.cpp:52-99]()

The sample combines a Java UI and permission wrapper (`CameraActivity`) with a native C++ engine (`CameraEngine`, `NDKCamera`, and `ImageReader`) communicating across JNI via `RegisterNatives` [camera/basic/src/main/cpp/camera_ui.cpp:151-172]().

```mermaid
graph TD
    subgraph "Java Layer"
        CA["CameraActivity"]
        UI["SeekBar / UI Controls"]
    end
    
    subgraph "Native Layer"
        CE["CameraEngine"]
        NDK["NDKCamera"]
        YIR["ImageReader (YUV_420_888)"]
        JIR["ImageReader (JPEG)"]
    end
    
    subgraph "Android Framework"
        NWIN["ANativeWindow"]
        CAPI["Camera2 NDK API"]
    end
    
    CA --> UI
    CA <--> |"JNI / RegisterNatives"| CE
    CE --> NDK
    CE --> YIR
    CE --> JIR
    YIR --> NWIN
    JIR --> |"WriteFile()"| FS["File System /sdcard/DCIM/Camera/"]
    NDK --> CAPI
```

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:100-269]()
- [camera/basic/src/main/cpp/camera_engine.cpp:32-172]()
- [camera/basic/src/main/cpp/image_reader.cpp:60-96]()
- [camera/basic/src/main/cpp/camera_ui.cpp:151-172]()

## Architecture and Components

The sample is structured around several key classes that bridge Java and native code domains.

### Component Class Diagram

```mermaid
classDiagram
    class CameraActivity {
        -PopupWindow _popupWindow
        -CameraSeekBar _exposure
        -CameraSeekBar _sensitivity
        +onCreate(Bundle)
        +RequestCamera()
        +EnableUI(long[] initData)
        +OnPhotoTaken(String fileName)
        +notifyCameraPermission(boolean)
        +TakePhoto()
    }
    
    class CameraEngine {
        -android_app* app_
        -NDKCamera* camera_
        -ImageReader* yuvReader_
        -ImageReader* jpgReader_
        +CreateCamera()
        +DeleteCamera()
        +DrawFrame()
        +OnTakePhoto()
        +OnCameraPermission(jboolean)
        +OnCameraParameterChanged(int32_t, int64_t)
    }
    
    class NDKCamera {
        -ACameraManager* cameraMgr_
        -std::string activeCameraId_
        -ACameraDevice* device_
        -ACameraCaptureSession* captureSession_
        +EnumerateCamera()
        +CreateSession(ANativeWindow*, ANativeWindow*, int32_t)
        +TakePhoto()
        +UpdateCameraRequestParameter(int32_t, int64_t)
    }
    
    class ImageReader {
        -AImageReader* reader_
        +GetNativeWindow() ANativeWindow*
        +GetNextImage() AImage*
        +DisplayImage(ANativeWindow_Buffer*, AImage*) bool
        +ImageCallback(AImageReader*)
        +RegisterCallback(void*, std::function)
    }
    
    CameraActivity --> CameraEngine : JNI native calls
    CameraEngine --> NDKCamera : manages
    CameraEngine --> ImageReader : YUV preview reader
    CameraEngine --> "ImageReader" : JPEG capture reader
```

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:100-185]()
- [camera/basic/src/main/cpp/camera_engine.h]()
- [camera/basic/src/main/cpp/camera_manager.h]()
- [camera/basic/src/main/cpp/image_reader.h:34-115]()

### Java Component

`CameraActivity` extends `NativeActivity` and is responsible for:
1. Verifying that the device supports Camera2 hardware level (non-legacy) via `isCamera2Device()` [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:127-148]().
2. Requesting runtime camera permissions via `ActivityCompat.requestPermissions()` [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:186-215]().
3. Managing full-screen immersive sticky UI state [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:161-169]().
4. Initializing and updating exposure and sensitivity `CameraSeekBar` components [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:46-98]().

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:100-377]()

### Native Components

The native layer consists of several C++ modules compiled into `libndk_camera.so` [camera/basic/src/main/AndroidManifest.xml:19]():

1. **CameraEngine** (`camera_engine.cpp`): Main coordinator linking `native_app_glue` lifecycle events with `NDKCamera` and `ImageReader` instances. Handles preview rendering via `DrawFrame()` [camera/basic/src/main/cpp/camera_engine.cpp:155-172]().
2. **NDKCamera** (`camera_manager.cpp`): Encapsulates `ACameraManager`, `ACameraDevice`, and `ACameraCaptureSession`. Enumerates camera sensors, opens devices, and constructs capture requests.
3. **ImageReader** (`image_reader.cpp`): Wraps `AImageReader` for both YUV preview streams and JPEG photo capture, implementing YUV-to-RGB conversion and background file writing [camera/basic/src/main/cpp/image_reader.cpp:52-99]().

Sources:
- [camera/basic/src/main/cpp/camera_engine.cpp:32-172]()
- [camera/basic/src/main/cpp/camera_manager.cpp:36-98]()
- [camera/basic/src/main/cpp/image_reader.cpp:52-144]()

## Camera Initialization and Permission Flow

The application initializes by requesting runtime permissions from Java, passing the result down to native code via JNI `RegisterNatives` callbacks.

```mermaid
sequenceDiagram
    participant User
    participant CA as CameraActivity
    participant JNI as native_ui / JNI
    participant CE as CameraEngine
    participant NDK as NDKCamera
    
    CA->>CA: onCreate()
    CA->>CA: RequestCamera()
    CA->>User: Prompt camera permission
    User->>CA: Grant permission
    CA->>JNI: notifyCameraPermission(true)
    JNI->>CE: OnCameraPermission(true)
    CE->>CE: OnAppInitWindow()
    CE->>NDK: new NDKCamera()
    NDK->>NDK: ACameraManager_create() & EnumerateCamera()
    NDK->>NDK: openCamera()
    CE->>CE: Create YUV and JPEG ImageReaders
    CE->>NDK: CreateSession(yuvWindow, jpgWindow)
    NDK->>NDK: ACameraDevice_createCaptureSession()
    CE->>CA: EnableUI(initData) (exposure/sensitivity ranges)
```

Key permission handling:
- `CameraActivity.RequestCamera()` checks for legacy devices and queries `Manifest.permission.CAMERA` [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:186-215]().
- `notifyCameraPermission()` is a JNI method registered in `camera_ui.cpp` that invokes `CameraEngine::OnCameraPermission()` on a background worker thread [camera/basic/src/main/cpp/camera_ui.cpp:116-134]().

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:185-236]()
- [camera/basic/src/main/cpp/camera_ui.cpp:116-134]()
- [camera/basic/src/main/cpp/camera_engine.cpp:53-102]()

## Camera Preview Processing

Preview frames are captured continuously and rendered directly onto the native window buffer.

### Preview Data Flow

```mermaid
flowchart TD
    A["NDKCamera StartPreview()"] --> B["ACameraCaptureSession_setRepeatingRequest()"]
    B --> C["Camera hardware captures frame"]
    C --> D["YUV ImageReader OnImageCallback()"]
    D --> E["CameraEngine::DrawFrame()"]
    E --> F["ImageReader::GetNextImage()"]
    F --> G["AImageReader_acquireNextImage()"]
    G --> H["ImageReader::DisplayImage()"]
    H --> I["YUV2RGB() conversion with rotation"]
    I --> J["ANativeWindow_unlockAndPost()"]
    J --> K["Rendered to ANativeWindow Surface"]
```

The preview processing loop:
1. `NDKCamera` sets up a repeating capture request targeting the `YUV_420_888` `ImageReader` surface.
2. When frames arrive, `CameraEngine::DrawFrame()` acquires the next image [camera/basic/src/main/cpp/camera_engine.cpp:157]().
3. `ANativeWindow_lock()` and `ANativeWindow_unlockAndPost()` manage the window buffer lifecycle [camera/basic/src/main/cpp/camera_engine.cpp:162-171]().
4. `ImageReader::DisplayImage()` converts the YUV planes to RGBA/RGBX 8888 while applying orientation rotations (0°, 90°, 180°, 270°) [camera/basic/src/main/cpp/image_reader.cpp:209-242]().

Sources:
- [camera/basic/src/main/cpp/camera_engine.cpp:155-172]()
- [camera/basic/src/main/cpp/image_reader.cpp:52-99]()
- [camera/basic/src/main/cpp/image_reader.h:34-115]()

## Photo Capture

Taking a photo initiates a one-shot JPEG capture request via the JPEG `ImageReader`.

```mermaid
sequenceDiagram
    participant UI as UI Button
    participant CA as CameraActivity
    participant JNI as TakePhoto() JNI
    participant CE as CameraEngine
    participant NDK as NDKCamera
    participant JIR as JPEG ImageReader
    participant FS as File System (/sdcard/DCIM/Camera/)
    
    UI->>CA: Click _takePhoto button
    CA->>JNI: TakePhoto()
    JNI->>CE: OnTakePhoto()
    CE->>NDK: TakePhoto()
    NDK->>NDK: ACameraCaptureSession_capture() (JPEG target)
    JIR->>JIR: OnImageCallback() -> acquire JPEG image
    JIR->>JIR: WriteFile(image) on worker thread
    JIR->>FS: Save captureX.jpg
    JIR->>CA: OnPhotoTaken(fileName) callback
    CA->>UI: Toast "Photo saved"
```

Key photo capture behaviors:
- Photos are saved under `/sdcard/DCIM/Camera/` with incremental filenames (`capture0.jpg`, `capture1.jpg`, etc.) [camera/basic/src/main/cpp/image_reader.cpp:33-34]().
- File writing occurs asynchronously on a spawned C++ `std::thread` via `ImageReader::WriteFile()` [camera/basic/src/main/cpp/image_reader.cpp:95-98]().
- Completion notifies the Java activity via `CameraEngine::OnPhotoTaken()` to display a toast confirmation [camera/basic/src/main/cpp/camera_ui.cpp:95-107]().

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:358-368]()
- [camera/basic/src/main/cpp/camera_ui.cpp:89-107]()
- [camera/basic/src/main/cpp/image_reader.cpp:52-99]()

## Camera Controls

The sample exposes manual adjustments for exposure time and sensitivity using UI sliders wrapped by `CameraSeekBar` [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:46-98]().

### Parameter Update Flow

```mermaid
flowchart TD
    A["User moves SeekBar slider"] --> B["CameraSeekBar.updateProgress()"]
    B --> C["OnExposureChanged() / OnSensitivityChanged()"]
    C --> D["JNI native call"]
    D --> E["CameraEngine::OnCameraParameterChanged()"]
    E --> F["NDKCamera::UpdateCameraRequestParameter()"]
    F --> G["ACaptureRequest_setEntry_i64() / i32()"]
    G --> H["ACameraCaptureSession_setRepeatingRequest()"]
    H --> I["Sensor applies updated parameters"]
```

Implementation details:
- Exposure and sensitivity ranges are queried from camera metadata (`ACAMERA_SENSOR_INFO_EXPOSURE_TIME_RANGE` and `ACAMERA_SENSOR_INFO_SENSITIVITY_RANGE`) during `NDKCamera` construction [camera/basic/src/main/cpp/camera_manager.cpp:63-96]().
- Exposure time is clamped to a visible preview range (`1ms` to `250ms`) to prevent underexposed or black preview frames [camera/basic/src/main/cpp/camera_manager.cpp:33-34]().
- Parameter changes update the active `ACaptureRequest` and re-apply it via repeating capture requests.

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:46-98]()
- [camera/basic/src/main/cpp/camera_ui.cpp:141-149]()
- [camera/basic/src/main/cpp/camera_manager.cpp:33-96]()

Sources:
- [camera/basic/src/main/java/com/sample/camera/basic/CameraActivity.java:100-379]()
- [camera/basic/src/main/cpp/camera_engine.cpp:32-172]()
- [camera/basic/src/main/cpp/image_reader.cpp:52-144]()
- [camera/basic/src/main/cpp/camera_manager.cpp:36-98]()
- [camera/basic/src/main/cpp/camera_ui.cpp:28-172]()

---

# Page: TextureView Camera

# TextureView Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camera/texture-view/src/main/cpp/CMakeLists.txt](camera/texture-view/src/main/cpp/CMakeLists.txt)
- [camera/texture-view/src/main/cpp/android_main.cpp](camera/texture-view/src/main/cpp/android_main.cpp)
- [camera/texture-view/src/main/cpp/camera_engine.cpp](camera/texture-view/src/main/cpp/camera_engine.cpp)
- [camera/texture-view/src/main/cpp/camera_engine.h](camera/texture-view/src/main/cpp/camera_engine.h)
- [camera/texture-view/src/main/cpp/camera_manager.cpp](camera/texture-view/src/main/cpp/camera_manager.cpp)
- [camera/texture-view/src/main/cpp/camera_manager.h](camera/texture-view/src/main/cpp/camera_manager.h)
- [camera/texture-view/src/main/res/layout/activity_main.xml](camera/texture-view/src/main/res/layout/activity_main.xml)

</details>



## Purpose and Scope

The `camera/texture-view` sample module demonstrates how to stream camera preview frames directly into an Android `TextureView` UI component using the native Camera2 NDK APIs (`<camera/NdkCameraManager.h>`). Unlike samples that use an `ImageReader` for CPU-side image manipulation, this module binds the native camera capture session directly to an `ANativeWindow` backed by a Java `Surface` obtained from a `TextureView` [`camera/texture-view/src/main/cpp/camera_engine.cpp:57-60`](). 

This page details the C++ architecture, JNI registration using `RegisterNatives`, the lifecycle management of the native camera engine, and the CMake build configuration.

---

## Architecture and Component Overview

The sample bridges the Kotlin UI layer (`ViewActivity` and `activity_main.xml`) with native C++ logic through JNI. The native architecture is split into three core layers:

1. **JNI Bridge (`android_main.cpp`)**: Registers native methods via `JNI_OnLoad` and exposes lifecycle hooks for the `TextureView` surface and camera initialization.
2. **Application Engine (`CameraAppEngine`)**: Manages high-level application state, dimensions, global references to Java surfaces, and the lifetime of the `NDKCamera` object.
3. **Native Camera Manager (`NDKCamera`)**: Encapsulates C-based Camera2 NDK calls (`ACameraManager`, `ACameraDevice`, `ACaptureSession`, capture requests, metadata parsing, and sensor ranges).

```mermaid
graph TD
    subgraph Java_Layer ["Java / Kotlin Layer"]
        ViewActivity["ViewActivity.kt"]
        TextureView["TextureView (activity_main.xml)"]
    end

    subgraph JNI_Bridge ["JNI Bridge Space"]
        AndroidMain["android_main.cpp"]
    end

    subgraph Native_Engine ["Native Engine Space"]
        CameraAppEngine["CameraAppEngine (camera_engine.cpp)"]
        NDKCamera["NDKCamera (camera_manager.cpp)"]
    end

    ViewActivity -->|Calls Native Methods| AndroidMain
    TextureView -->|Provides Surface| AndroidMain
    AndroidMain -->|Instantiates| CameraAppEngine
    CameraAppEngine -->|Manages| NDKCamera
    NDKCamera -->|Uses NDK API| Camera2NDK["camera2ndk library"]
```
*Sources: [`camera/texture-view/src/main/cpp/android_main.cpp:34-171`](), [`camera/texture-view/src/main/cpp/camera_engine.cpp:28-92`](), [`camera/texture-view/src/main/cpp/camera_manager.cpp:38-100`](), [`camera/texture-view/src/main/res/layout/activity_main.xml:7-11`]*

---

## JNI Integration and Method Registration

Following the repository's cross-cutting conventions, `android_main.cpp` avoids dynamic JNI signature lookups by implementing `JNI_OnLoad` and explicitly registering native functions with `Env->RegisterNatives` [`camera/texture-view/src/main/cpp/android_main.cpp:147-171`]().

### Registered Native Methods

The following table summarizes the native functions bound to `com/sample/textureview/ViewActivity`:

| Native Function Name | Signature | C++ Function Pointer | Description |
| :--- | :--- | :--- | :--- |
| `createCamera` | `(II)J` | `CreateCamera` | Instantiates `CameraAppEngine` and returns a long pointer handle [`camera/texture-view/src/main/cpp/android_main.cpp:53-56`](). |
| `deleteCamera` | `(JLandroid/view/Surface;)V` | `DeleteCamera` | Releases the `CameraAppEngine` and underlying camera resources [`camera/texture-view/src/main/cpp/android_main.cpp:63-74`](). |
| `getMinimumCompatiblePreviewSize` | `(J)Landroid/util/Size;` | `GetMinimumCompatiblePreviewSize` | Returns an `android.util.Size` matching the optimal aspect-ratio preview resolution [`camera/texture-view/src/main/cpp/android_main.cpp:87-99`](). |
| `onPreviewSurfaceCreated` | `(JLandroid/view/Surface;)V` | `OnPreviewSurfaceCreated` | Notifies native code that the `TextureView` surface is ready; creates session and starts preview [`camera/texture-view/src/main/cpp/android_main.cpp:107-114`](). |
| `onPreviewSurfaceDestroyed` | `(JLandroid/view/Surface;)V` | `OnPreviewSurfaceDestroyed` | Notifies native code of surface destruction; stops camera preview [`camera/texture-view/src/main/cpp/android_main.cpp:118-145`](). |

*Sources: [`camera/texture-view/src/main/cpp/android_main.cpp:147-171`]*

---

## Native Camera Engine Implementation

### `CameraAppEngine`

`CameraAppEngine` acts as the primary controller for native operations. During construction, it initializes an `NDKCamera` instance and computes a compatible capture resolution based on the requested display dimensions [`camera/texture-view/src/main/cpp/camera_engine.cpp:28-40`]().

When the Java `TextureView` surface becomes available, `CameraAppEngine::CreateCameraSession` converts the Java `Surface` into an `ANativeWindow` and initializes the capture session [`camera/texture-view/src/main/cpp/camera_engine.cpp:57-60`]():

```cpp
void CameraAppEngine::CreateCameraSession(jobject surface) {
  surface_ = env_->NewGlobalRef(surface);
  camera_->CreateSession(ANativeWindow_fromSurface(env_, surface));
}
```
*Sources: [`camera/texture-view/src/main/cpp/camera_engine.cpp:57-60`]*

### `NDKCamera` Initialization and Metadata

The `NDKCamera` class (`camera_manager.cpp`) handles low-level Camera2 operations:
- **Manager Creation**: Initializes via `ACameraManager_create()` [`camera/texture-view/src/main/cpp/camera_manager.cpp:50-51`]().
- **Camera Enumeration**: Scards and selects an active rear-facing camera [`camera/texture-view/src/main/cpp/camera_manager.cpp:53-56`]().
- **Device Opening**: Opens the camera device using `ACameraManager_openCamera()` [`camera/texture-view/src/main/cpp/camera_manager.cpp:58-59`]().
- **Metadata Configuration**: Queries sensor characteristics like `ACAMERA_SENSOR_INFO_EXPOSURE_TIME_RANGE` and `ACAMERA_SENSOR_INFO_SENSITIVITY_RANGE` to set up exposure control bounds [`camera/texture-view/src/main/cpp/camera_manager.cpp:65-98`]().

*Sources: [`camera/texture-view/src/main/cpp/camera_manager.cpp:38-100`]*

---

## Data Flow: Surface Lifecycle and Preview Start

The sequence below illustrates how UI lifecycle events propagate from the Java `TextureView` to the native camera capture session.

```mermaid
sequenceDiagram
    participant TV as TextureView (Java)
    participant VA as ViewActivity (Kotlin)
    participant JNI as android_main.cpp
    participant CAE as CameraAppEngine
    participant NDC as NDKCamera

    TV->>VA: SurfaceTexture available
    VA->>JNI: onPreviewSurfaceCreated(nativeObj, surface)
    JNI->>CAE: CreateCameraSession(surface)
    CAE->>CAE: ANativeWindow_fromSurface(env, surface)
    CAE->>NDC: CreateSession(previewWindow)
    NDC->>NDC: Configure ACaptureSession & Target
    JNI->>CAE: StartPreview(true)
    CAE->>NDC: StartPreview(true)
    NDC->>NDC: Issue ACaptureRequest (Preview)
```
*Sources: [`camera/texture-view/src/main/cpp/android_main.cpp:107-114`](), [`camera/texture-view/src/main/cpp/camera_engine.cpp:57-60`](), [`camera/texture-view/src/main/cpp/camera_engine.cpp:92`]()*

---

## CMake Build Configuration

The native library `camera_textureview` is built using CMake 3.22.1+ and leverages the shared `AppLibrary` convention helper along with the `base` and `camera-utils` packages [`camera/texture-view/src/main/cpp/CMakeLists.txt:17-40`]().

```cmake
cmake_minimum_required(VERSION 3.22.1)
project(CameraTextureView LANGUAGES CXX)

include(AppLibrary)
find_package(base REQUIRED CONFIG)
find_package(camera-utils REQUIRED CONFIG)

add_app_library(camera_textureview SHARED
    android_main.cpp
    camera_manager.cpp
    camera_engine.cpp
    camera_listeners.cpp
)

target_link_libraries(camera_textureview
    PRIVATE
    base::base
    camera-utils::camera-utils
    dl
    android
    log
    m
    camera2ndk
)
```
*Sources: [`camera/texture-view/src/main/cpp/CMakeLists.txt:1-40`]*

---

# Page: Tooling, Performance and Testing Samples

# Tooling, Performance and Testing Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sanitizers/README.md](sanitizers/README.md)
- [unit-test/README.md](unit-test/README.md)
- [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt](unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt)
- [unit-test/app/src/main/cpp/adder.cpp](unit-test/app/src/main/cpp/adder.cpp)
- [unit-test/app/src/main/cpp/adder.h](unit-test/app/src/main/cpp/adder.h)
- [unit-test/app/src/main/cpp/adder_test.cpp](unit-test/app/src/main/cpp/adder_test.cpp)
- [unit-test/app/src/main/java/com/example/unittest/MainActivity.kt](unit-test/app/src/main/java/com/example/unittest/MainActivity.kt)
- [unit-test/screenshot.png](unit-test/screenshot.png)
- [vectorization/.gitignore](vectorization/.gitignore)
- [vectorization/README.md](vectorization/README.md)
- [vectorization/build.gradle.kts](vectorization/build.gradle.kts)
- [vectorization/src/main/AndroidManifest.xml](vectorization/src/main/AndroidManifest.xml)
- [vectorization/src/main/cpp/auto_vectorization.h](vectorization/src/main/cpp/auto_vectorization.h)
- [vectorization/src/main/cpp/benchmark.cpp](vectorization/src/main/cpp/benchmark.cpp)
- [vectorization/src/main/cpp/benchmark.h](vectorization/src/main/cpp/benchmark.h)
- [vectorization/src/main/cpp/clang_vector.h](vectorization/src/main/cpp/clang_vector.h)
- [vectorization/src/main/cpp/matrix.h](vectorization/src/main/cpp/matrix.h)

</details>



The NDK samples repository includes a specialized suite of modules designed to demonstrate native tooling, code quality diagnostics, performance optimization, and testing workflows rather than core platform APIs. These samples cover memory error detection, GoogleTest integration, compiler vectorization techniques, and startup performance tuning.

As a parent overview page, this document outlines the high-level scope of these tooling samples and links to detailed child pages for deep technical dives.

```mermaid
graph TD
    ToolingRoot["Tooling, Performance and Testing Samples"] --> Sanitizers["Memory Sanitizers (#8.1)"]
    ToolingRoot --> UnitTesting["Native Unit Testing (#8.2)"]
    ToolingRoot --> OrderFiles["Order Files & Startup (#8.3)"]
    ToolingRoot --> Vectorization["Vectorization & SIMD (#8.4)"]
    ToolingRoot --> Deprecated["Removed & Deprecated (#8.5)"]
```
Sources: [sanitizers/README.md](), [unit-test/README.md](), [vectorization/src/main/cpp/benchmark.cpp]()

## 8.1 Memory Sanitizers

For details, see [Memory Sanitizers](#8.1).

The `sanitizers` sample demonstrates how to integrate LLVM-based sanitizers into an Android NDK application to catch memory corruption, use-after-free bugs, and undefined behavior during native execution. It uses custom Gradle build variants to configure compiler flags and runtime packaging (`wrap.sh` for ASan/HWASan).

```mermaid
graph LR
    SanitizersModule["sanitizers"] --> HWASan["HWASan Variant\narm64-v8a"]
    SanitizersModule --> ASan["ASan Variant\nAll ABIs"]
    SanitizersModule --> UBSan["UBSan Variant\nAll ABIs"]
    HWASan --> NativeLibCPP["native-lib.cpp:UseAfterFree"]
    ASan --> NativeLibCPP
    UBSan --> NativeLibCPP2["native-lib.cpp:SignedIntegerOverflow"]
```
Sources: [sanitizers/README.md]()

## 8.2 Native Unit Testing

For details, see [Native Unit Testing](#8.2).

The `unit-test` sample shows how to write and execute native unit tests using [googletest](https://github.com/google/googletest) packaged via Prefab. Native test binaries (e.g., `app_tests`) are executed on-device via Android instrumentation tests using `GtestRunner`.

```mermaid
graph TD
    UnitTest["unit-test Module"] --> AdderCPP["adder.cpp:add"]
    UnitTest --> AdderTestCPP["adder_test.cpp:TEST"]
    UnitTest --> NativeTestsKT["NativeTests.kt:GtestRunner"]
    AdderTestCPP --> AdderCPP
    NativeTestsKT --> AppTests["app_tests Shared Library"]
```
Sources: [unit-test/README.md](), [unit-test/app/src/main/cpp/adder.cpp](), [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt]()

## 8.3 Order Files and Startup Optimization

For details, see [Order Files and Startup Optimization](#8.3).

The `orderfile` sample demonstrates how to profile startup behavior and generate linker order files (`.order`) to reorder functions in the binary. This reduces page faults and improves native application cold startup performance on Android.

Sources: [vectorization/src/main/cpp/benchmark.cpp]()

## 8.4 Vectorization and SIMD

For details, see [Vectorization and SIMD](#8.4).

The `vectorization` sample evaluates multiple vectorization and SIMD implementation strategies for matrix and vector math: auto-vectorization, Clang vector extensions, Clang built-in matrices (`matrix.h`), and OpenMP SIMD. The runtime benchmarking harness is driven by `BenchmarkMatrixMultiplication` in `benchmark.cpp`.

```mermaid
graph TD
    BenchmarkCPP["benchmark.cpp:BenchmarkMatrixMultiplication"] --> AutoVec["auto_vectorization.h"]
    BenchmarkCPP --> ClangVec["clang_vector.h"]
    BenchmarkCPP --> ClangMat["matrix.h:Matrix"]
    BenchmarkCPP --> OpenMP["omp_simd.h"]
```
Sources: [vectorization/src/main/cpp/benchmark.cpp](), [vectorization/src/main/cpp/matrix.h](), [vectorization/src/main/cpp/benchmark.h]()

## 8.5 Removed and Deprecated Samples

For details, see [Removed and Deprecated Samples](#8.5).

Several older samples, such as `hello-oboe`, `nn-samples`, `native-media`, `audio-echo`, `san-angeles`, `prefab`, and `hello-libs`, have been deprecated or stubbed out in recent repository revisions. This section documents where to find modern replacements or alternative repositories (such as the standalone Oboe library repository).

Sources: [sanitizers/README.md]()

---

# Page: Memory Sanitizers

# Memory Sanitizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sanitizers/.gitignore](sanitizers/.gitignore)
- [sanitizers/README.md](sanitizers/README.md)
- [sanitizers/app/.gitignore](sanitizers/app/.gitignore)
- [sanitizers/app/build.gradle](sanitizers/app/build.gradle)
- [sanitizers/app/proguard-rules.pro](sanitizers/app/proguard-rules.pro)
- [sanitizers/app/src/asan/resources/.gitignore](sanitizers/app/src/asan/resources/.gitignore)
- [sanitizers/app/src/hwasan/resources/lib/arm64-v8a/wrap.sh](sanitizers/app/src/hwasan/resources/lib/arm64-v8a/wrap.sh)
- [sanitizers/app/src/main/AndroidManifest.xml](sanitizers/app/src/main/AndroidManifest.xml)
- [sanitizers/app/src/main/cpp/CMakeLists.txt](sanitizers/app/src/main/cpp/CMakeLists.txt)
- [sanitizers/app/src/main/cpp/native-lib.cpp](sanitizers/app/src/main/cpp/native-lib.cpp)

</details>



## Purpose and Scope

The `sanitizers` sample module demonstrates how to configure and use compiler-based memory sanitizers to detect memory errors, corruption, and undefined behavior in native C++ code running on Android. Memory sanitizers are crucial diagnostics tooling provided by the Clang toolchain and Android NDK to catch bugs during development that would otherwise manifest as unpredictable crashes or security vulnerabilities in production.

Sources: [sanitizers/README.md:1-5]()

## Types of Sanitizers

The sample module splits configuration into three dedicated build variants corresponding to three sanitizer types:

| Sanitizer | Build Type | Target Architecture | Description & Error Type |
|-----------|------------|---------------------|--------------------------|
| **Hardware-assisted Address Sanitizer (HWASan)** | `hwasan` | `arm64-v8a` (API 34+) | Detects memory access errors (use-after-free, buffer overflows) using ARMv8.5 memory tagging. |
| **Address Sanitizer (ASan)** | `asan` | All ABIs | Traditional shadow-memory-based detector for memory errors across any platform architecture. |
| **Undefined Behavior Sanitizer (UBSan)** | `ubsan` | All ABIs | Detects undefined language behaviors such as signed integer overflow, null-pointer dereferences, etc. |

Sources: [sanitizers/README.md:23-84](), [sanitizers/app/build.gradle:76-134]()

### Hardware-assisted Address Sanitizer (HWASan)
HWASan is the recommended memory error detector for modern 64-bit ARM devices. It achieves lower CPU and memory overhead than traditional ASan by utilizing hardware memory tagging extensions (MTE). 
- Requires Android 14 (API 34) or higher for native system support.
- Limited to the `arm64-v8a` ABI in this sample configuration [sanitizers/app/build.gradle:97-98]().

Sources: [sanitizers/README.md:23-34](), [sanitizers/app/build.gradle:76-100]()

### Address Sanitizer (ASan)
ASan is used for 32-bit architectures or devices running older platform versions where HWASan is unavailable. It intercepts memory allocations and instruments memory loads/stores by utilizing shadow memory regions.
- Requires legacy packaging (`useLegacyPackaging = true`) to extract bundled native shared libraries correctly [sanitizers/app/build.gradle:104-118]().

Sources: [sanitizers/README.md:52-58](), [sanitizers/app/build.gradle:101-125]()

### Undefined Behavior Sanitizer (UBSan)
UBSan inserts runtime checks around language constructs that exhibit undefined behavior under the C++ standard, such as arithmetic overflows.
- Enabled via `-DSANITIZE=ubsan` passed to CMake [sanitizers/app/build.gradle:126-133]().

Sources: [sanitizers/README.md:65-72](), [sanitizers/app/build.gradle:126-134]()

## Sanitizer Build and Configuration Architecture

The following diagram bridges the high-level build variant configuration space to the concrete Gradle, CMake, and source code files implementing sanitizers.

```mermaid
graph TD
    subgraph "Build Configuration Space"
        BuildGradle["sanitizers/app/build.gradle"] -->|BuildType hwasan| HwasanConfig["-DSANITIZE=hwasan, minSdk 34"]
        BuildGradle -->|BuildType asan| AsanConfig["-DSANITIZE=asan, useLegacyPackaging"]
        BuildGradle -->|BuildType ubsan| UbsanConfig["-DSANITIZE=ubsan"]
    end

    subgraph "Native Build Space"
        HwasanConfig --> CmakeFile["sanitizers/app/src/main/cpp/CMakeLists.txt"]
        AsanConfig --> CmakeFile
        UbsanConfig --> CmakeFile
        
        CmakeFile -->|"-fsanitize=hwaddress"| CompileHwasan["Target Compile Options"]
        CmakeFile -->|"-fsanitize=address"| CopyAsan["Copy libclang_rt.asan and wrap.sh"]
        CmakeFile -->|"-fsanitize=undefined"| CopyUbsan["Copy libclang_rt.ubsan_standalone"]
    end

    subgraph "Source Code Space"
        CompileHwasan --> NativeLib["sanitizers/app/src/main/cpp/native-lib.cpp"]
        CopyAsan --> NativeLib
        CopyUbsan --> NativeLib
    end
```

Sources: [sanitizers/app/build.gradle:76-134](), [sanitizers/app/src/main/cpp/CMakeLists.txt:10-67]()

## Build System Integration

### Gradle Build Types
Because different sanitizers require mutually exclusive compiler flags and architecture restrictions, `sanitizers/app/build.gradle` overrides the default convention plugin settings. It clears the global `defaultConfig.ndk.abiFilters` and configures them specifically inside individual `buildTypes` (`debug`, `release`, `hwasan`, `asan`, `ubsan`) [sanitizers/app/build.gradle:39-42]().

- **`hwasan` Build Type**: Inherits from `debug`, enforces `minSdk 34` via `androidComponents` component selectors, forces `useLegacyPackaging = true`, and restricts `abiFilters` exclusively to `arm64-v8a` [sanitizers/app/build.gradle:78-100](), [sanitizers/app/build.gradle:147-151]().
- **`asan` Build Type**: Inherits from `debug`, enables legacy packaging to allow ASan dynamic libraries to load properly from disk, and passes `-DSANITIZE=asan` to CMake [sanitizers/app/build.gradle:101-125]().
- **`ubsan` Build Type**: Inherits from `debug` and passes `-DSANITIZE=ubsan` to CMake [sanitizers/app/build.gradle:126-134]().

Sources: [sanitizers/app/build.gradle:39-151]()

### CMake Integration
The native build configuration in `sanitizers/app/src/main/cpp/CMakeLists.txt` inspects the `SANITIZE` cache variable and applies the appropriate compiler/linker options [sanitizers/app/src/main/cpp/CMakeLists.txt:10-67]().

- For `hwasan` and `asan`, it adds `-fno-omit-frame-pointer` alongside `-fsanitize=hwaddress` or `-fsanitize=address` to ensure readable stack traces [sanitizers/app/src/main/cpp/CMakeLists.txt:27-31]().
- For `asan` and `ubsan`, CMake uses custom commands (`add_custom_command`) to automatically locate and copy the necessary runtime shared libraries (`libclang_rt.asan-*` or `libclang_rt.ubsan_standalone-*`) from the NDK compiler toolchain directory into the module's `jniLibs` directory [sanitizers/app/src/main/cpp/CMakeLists.txt:33-65]().
- For `asan`, it also copies the required `asan.sh` wrapper script from the NDK into the app resource directory [sanitizers/app/src/main/cpp/CMakeLists.txt:44-51]().

Sources: [sanitizers/app/src/main/cpp/CMakeLists.txt:1-67]()

## Runtime Execution and Error Detection

The following sequence diagram illustrates how runtime execution flows through wrapper scripts, native library entry points, and sanitizer error triggers.

```mermaid
sequenceDiagram
    participant App as Android Runtime / APK
    participant Wrap as "sanitizers/app/src/hwasan/resources/.../wrap.sh"
    participant JniOnLoad as "JNI_OnLoad()"
    participant StringFn as "StringFromJni()"

    App->>Wrap: Launch process with LD_HWASAN=1
    Wrap->>App: Exec binary under sanitizer instrumentation
    App->>JniOnLoad: Load library & register native methods
    Note over JniOnLoad: Registers native-lib.cpp methods via RegisterNatives
    App->>StringFn: Invoke stringFromJNI() Java native call
    Note over StringFn: Executes use-after-free or int overflow
    StringFn-->>App: Triggers sanitizer fault / crash & prints Logcat report
```

Sources: [sanitizers/app/src/hwasan/resources/lib/arm64-v8a/wrap.sh:1-2](), [sanitizers/app/src/main/cpp/native-lib.cpp:6-39]()

## Example Use Cases in Native Code

The sample source file `sanitizers/app/src/main/cpp/native-lib.cpp` explicitly includes intentional memory and behavior errors to verify that the sanitizers are functioning correctly.

### Use-After-Free (HWASan and ASan)
```cpp
int* foo = new int;
*foo = 3;
delete foo;
*foo = 4;  // Triggers use-after-free detection
```
When running under `hwasan` or `asan`, writing to `*foo` after it has been deleted immediately traps execution and dumps a detailed memory access history to `logcat`.

Sources: [sanitizers/app/src/main/cpp/native-lib.cpp:7-11](), [sanitizers/README.md:23-64]()

### Signed Integer Overflow (UBSan)
```cpp
[[maybe_unused]] int k = 0x7fffffff;
k += 1;  // Triggers signed integer overflow undefined behavior
```
When running under `ubsan`, executing this overflow triggers a runtime diagnostic crash reporting the signed integer overflow violation.

Sources: [sanitizers/app/src/main/cpp/native-lib.cpp:13-15](), [sanitizers/README.md:65-84]()

### Native Registration
The native library initializes via `JNI_OnLoad`, locating `com/example/sanitizers/MainActivity` and registering `StringFromJni` using `RegisterNatives`.

```cpp
extern "C" JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM* _Nonnull vm, void* _Nullable) {
  JNIEnv* env;
  if (vm->GetEnv(reinterpret_cast<void**>(&env), JNI_VERSION_1_6) != JNI_OK) {
    return JNI_ERR;
  }

  jclass c = env->FindClass("com/example/sanitizers/MainActivity");
  if (c == nullptr) return JNI_ERR;

  static const JNINativeMethod methods[] = {
      {"stringFromJNI", "()Ljava/lang/String;",
       reinterpret_cast<void*>(StringFromJni)},
  };
  int rc = env->RegisterNatives(c, methods, arraysize(methods));
  if (rc != JNI_OK) return rc;

  return JNI_VERSION_1_6;
}
```

Sources: [sanitizers/app/src/main/cpp/native-lib.cpp:21-39]()

## Considerations and Limitations

- **Performance and Binary Size**: Instrumented builds carry execution overhead and larger binary footprints due to shadow memory tracking and bundled runtime libraries.
- **Packaging Constraints**: ASan and HWASan require legacy uncompressed native library packaging (`useLegacyPackaging = true`) to enable the dynamic linker or wrapper scripts to find runtime components correctly.

Sources: [sanitizers/README.md:23-33](), [sanitizers/app/build.gradle:81-86](), [sanitizers/app/build.gradle:104-118]()

---

# Page: Native Unit Testing

# Native Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unit-test/README.md](unit-test/README.md)
- [unit-test/app/build.gradle](unit-test/app/build.gradle)
- [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt](unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt)
- [unit-test/app/src/main/cpp/CMakeLists.txt](unit-test/app/src/main/cpp/CMakeLists.txt)
- [unit-test/app/src/main/cpp/adder.cpp](unit-test/app/src/main/cpp/adder.cpp)
- [unit-test/app/src/main/cpp/adder.h](unit-test/app/src/main/cpp/adder.h)
- [unit-test/app/src/main/cpp/adder_test.cpp](unit-test/app/src/main/cpp/adder_test.cpp)
- [unit-test/app/src/main/cpp/libunittest.map.txt](unit-test/app/src/main/cpp/libunittest.map.txt)
- [unit-test/app/src/main/cpp/native-lib.cpp](unit-test/app/src/main/cpp/native-lib.cpp)
- [unit-test/app/src/main/java/com/example/unittest/MainActivity.kt](unit-test/app/src/main/java/com/example/unittest/MainActivity.kt)
- [unit-test/screenshot.png](unit-test/screenshot.png)

</details>



## Purpose and Scope
The `unit-test` sample demonstrates how to write native C++ unit tests using [googletest](https://github.com/google/googletest) and execute them on-device via Android instrumentation tests (`androidx.test.ext.junitgtest`) [unit-test/README.md:1-4](). This page documents how Prefab delivers native dependencies, how CMake builds both the main application library and the test-specific shared libraries (`app_tests`), and how the Android instrumentation test runner invokes these tests.

Sources: [unit-test/README.md:1-4]()

---

## Architecture and Component Overview
The sample separates standard application logic (`unittest`) from unit-test logic (`app_tests`) by compiling shared native core components (such as `adder`) into object libraries (`$<TARGET_OBJECTS:adder>`) that are linked into both the production JNI library and the test runner library.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    AppModule["ApplicationModule"] -->|Builds| MainLib[libunittest.so]
    AppModule -->|Builds| TestLib[libapp_tests.so]
    
    sub6 --> MainLib
    sub6 --> TestLib
    
    MainLib -->|ConsistsOf| NativeLibCpp[native-lib.cpp]
    MainLib -->|Links| AdderObj[adder.o]
    
    TestLib -->|ConsistsOf| AdderTestCpp[adder_test.cpp]
    TestLib -->|Links| AdderObj
    TestLib -->|Links| GTest[googletest::gtest]
    TestLib -->|Links| JUnitGTest[junit-gtest::junit-gtest]
    
    NativeTests[NativeTests.kt] -->|RunsVia| GtestRunner[GtestRunner]
    GtestRunner -->|Loads| TestLib
```
*Figure 1: Architectural mapping of natural concepts to code entities in the `unit-test` module.*

Sources: [unit-test/app/build.gradle:1-47](), [unit-test/app/src/main/cpp/CMakeLists.txt:1-37]()

---

## Native Logic and Test Implementation
The core business logic is encapsulated in a simple math function defined in `unit-test/app/src/main/cpp/adder.h` and implemented in `unit-test/app/src/main/cpp/adder.cpp`. 

The unit test for this logic is written using the GoogleTest framework in `unit-test/app/src/main/cpp/adder_test.cpp`, utilizing `TEST(adder, adder)` to verify that `add(1, 2)` equals `3`.

```mermaid
graph LR
    AdderH["adder.h"] -->|Declares| AddFunc["add(int,int)"]
    AdderCpp["adder.cpp"] -->|Implements| AddFunc
    AdderTestCpp["adder_test.cpp"] -->|Calls| AddFunc
    AdderTestCpp -->|Uses| GTestMacro["TEST(adder, adder)"]
```
*Figure 2: Relationship between header declarations, implementation, and test cases.*

Sources: [unit-test/app/src/main/cpp/adder.h:1-3](), [unit-test/app/src/main/cpp/adder.cpp:1-3](), [unit-test/app/src/main/cpp/adder_test.cpp:1-5]()

---

## Build System and Prefab Integration
The `unit-test` module relies on Prefab package management configured in `unit-test/app/build.gradle` to consume `googletest` and `junit-gtest` directly from AAR dependencies.

Key build configurations include:
* **Prefab Feature**: Enabled via `buildFeatures { prefab true }` in `unit-test/app/build.gradle:29-32`.
* **ABI Constraints**: Excludes `riscv64` because `junit-gtest` and `googletest` lack prebuilt libraries for that architecture [unit-test/app/build.gradle:16-21]().
* **Packaging Options**: The build system requires explicit declaration of test libraries under `packagingOptions.jniLibs.testOnly` so that `libapp_tests.so` is packaged exclusively for instrumentation tests rather than production binaries [unit-test/app/build.gradle:34-46]().

In `unit-test/app/src/main/cpp/CMakeLists.txt`, CMake packages the core logic as an object library (`add_app_library(adder OBJECT adder.cpp)`) and provisions two distinct targets:
1. `unittest` (SHARED) which bundles `native-lib.cpp` and links `base::base`.
2. `app_tests` (SHARED) which bundles `adder_test.cpp`, links `$<TARGET_OBJECTS:adder>`, and links against `googletest::gtest` and `junit-gtest::junit-gtest`.

Sources: [unit-test/app/build.gradle:1-47](), [unit-test/app/src/main/cpp/CMakeLists.txt:1-37]()

---

## Instrumentation Test Runner
To execute the native GoogleTest binary on an Android device or emulator, the project defines an instrumentation test class using the `androidx.test.ext.junitgtest` runner.

* **Runner Specification**: Annotated with `@RunWith(GtestRunner::class)` [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt:7-8]().
* **Target Library**: Annotated with `@TargetLibrary(libraryName = "app_tests")` to instruct the test runner to load `libapp_tests.so` [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt:8-8]().

Sources: [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt:1-9]()

---

## Execution Data Flow
When executing instrumentation tests through Gradle or Android Studio, the testing framework deploys both the application APK and the test APK to the device. 

```mermaid
sequenceDiagram
    participant Gradle as "GradleBuildSystem"
    participant Runner as "AndroidJUnitRunner"
    participant GtestRunner as "GtestRunner"
    participant TestLib as "libapp_tests.so"
    participant GTest as "googletest::gtest"

    Gradle->>Runner: "Execute connectedAndroidTest"
    Runner->>GtestRunner: "Initialize @RunWith(GtestRunner::class)"
    GtestRunner->>TestLib: "System.loadLibrary(app_tests)"
    TestLib->>GTest: "Invoke GoogleTest main/listeners"
    GTest->>GtestRunner: "Report test outcomes (PASS/FAIL)"
    GtestRunner->>Runner: "Return instrumentation result"
```
*Figure 3: Sequence of execution for native unit tests on an Android device.*

Sources: [unit-test/app/build.gradle:14](), [unit-test/app/src/androidTest/java/com/example/unittest/NativeTests.kt:7-9](), [unit-test/app/src/main/cpp/CMakeLists.txt:31-37]()

---

# Page: Order Files and Startup Optimization

# Order Files and Startup Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [orderfile/README.md](orderfile/README.md)
- [orderfile/app/.gitignore](orderfile/app/.gitignore)
- [orderfile/app/build.gradle](orderfile/app/build.gradle)
- [orderfile/app/proguard-rules.pro](orderfile/app/proguard-rules.pro)
- [orderfile/app/src/main/AndroidManifest.xml](orderfile/app/src/main/AndroidManifest.xml)
- [orderfile/app/src/main/cpp/CMakeLists.txt](orderfile/app/src/main/cpp/CMakeLists.txt)
- [orderfile/app/src/main/cpp/demo.orderfile](orderfile/app/src/main/cpp/demo.orderfile)
- [orderfile/app/src/main/cpp/orderfile.cpp](orderfile/app/src/main/cpp/orderfile.cpp)
- [orderfile/app/src/main/java/com/example/orderfiledemo/MainActivity.kt](orderfile/app/src/main/java/com/example/orderfiledemo/MainActivity.kt)
- [orderfile/app/src/main/res/drawable-v24/ic_launcher_foreground.xml](orderfile/app/src/main/res/drawable-v24/ic_launcher_foreground.xml)
- [orderfile/app/src/main/res/drawable/ic_launcher_background.xml](orderfile/app/src/main/res/drawable/ic_launcher_background.xml)

</details>



This page documents the `orderfile` sample, demonstrating how to generate and apply a linker order file (`--symbol-ordering-file`) in an Android NDK project to optimize cold-start performance by reducing page faults during symbol loading [orderfile/README.md:1-8]().

---

## 1. Gradle Build Configuration

The `orderfile` sample is packaged as an Android application module configured through Gradle [orderfile/app/build.gradle:1-32](). It uses the custom convention plugins `ndksamples.android.application` and `ndksamples.android.kotlin` [orderfile/app/build.gradle:1-4]().

Key configuration properties in `build.gradle`:
- **Prefab**: Enabled via `buildFeatures { prefab true }` to consume native dependencies like the shared `:base` library [orderfile/app/build.gradle:28-29, 35]().
- **View Binding**: Enabled for UI layout handling in `MainActivity` [orderfile/app/build.gradle:30]().
- **External Native Build**: Points to `src/main/cpp/CMakeLists.txt` for native compilation [orderfile/app/build.gradle:22-26]().

```groovy
plugins {
    id "ndksamples.android.application"
    id 'ndksamples.android.kotlin'
}

android {
    namespace 'com.example.orderfiledemo'
    // ...
    buildFeatures {
        prefab true
        viewBinding true
    }
}

dependencies {
    implementation project(":base")
    implementation libs.appcompat
    implementation libs.material
    implementation libs.androidx.constraintlayout
}
```

Sources: `orderfile/app/build.gradle:1-40` [orderfile/app/build.gradle:1-39]()

---

## 2. CMake Configuration and Build Modes

The native build is controlled by `CMakeLists.txt`, which supports two distinct operational modes: **Profile Generation Mode** (`GENERATE_PROFILES`) and **Profile Application Mode** (`USE_PROFILE`) [orderfile/app/src/main/cpp/CMakeLists.txt:7-27]().

```cmake
set(GENERATE_PROFILES ON)
#set(USE_PROFILE "${CMAKE_SOURCE_DIR}/demo.orderfile")

add_app_library(orderfiledemo SHARED orderfile.cpp)
target_link_libraries(orderfiledemo PRIVATE base::base log)

if(GENERATE_PROFILES)
    target_compile_options(orderfiledemo PRIVATE -fprofile-generate -ftemporal-profile -O1)
    target_link_options(orderfiledemo PRIVATE -fprofile-generate -ftemporal-profile)
    target_compile_definitions(orderfiledemo PRIVATE GENERATE_PROFILES)
elseif(USE_PROFILE)
    target_compile_options(orderfiledemo PRIVATE)
    target_link_options(orderfiledemo PRIVATE -Wl,--symbol-ordering-file=${USE_PROFILE} -Wl,--no-warn-symbol-ordering)
endif()
```

- **Profile Generation (`GENERATE_PROFILES`)**: Injects LLVM instrumentation flags (`-fprofile-generate`, `-ftemporal-profile`, and an optimization flag like `-O1`) to track function execution order during startup [orderfile/app/src/main/cpp/CMakeLists.txt:19-23]().
- **Symbol Ordering (`USE_PROFILE`)**: Passes `-Wl,--symbol-ordering-file=` to `lld` to lay out functions in the exact sequence specified by the order file [orderfile/app/src/main/cpp/CMakeLists.txt:24-26]().

Sources: `orderfile/app/src/main/cpp/CMakeLists.txt:1-28` [orderfile/app/src/main/cpp/CMakeLists.txt:1-27]()

---

## 3. Native Implementation and Profile Instrumentation

The native module `orderfile.cpp` implements JNI bindings via `RegisterNatives` and hooks into LLVM profiling routines when `GENERATE_PROFILES` is defined [orderfile/app/src/main/cpp/orderfile.cpp:11-73]().

### Key Functions

- `DumpProfileDataIfNeeded(const char* temp_dir)`: Interfacing with compiler-rt profiling hooks (`__llvm_profile_set_filename`, `__llvm_profile_initialize_file`, and `__llvm_profile_dump`), this function flushes execution counters to a `.profraw` file in the application's cache directory [orderfile/app/src/main/cpp/orderfile.cpp:17-49]().
- `RunWorkload()`: Exported to Kotlin via `RegisterNatives` in `JNI_OnLoad`, triggering profile dumping immediately upon app launch [orderfile/app/src/main/cpp/orderfile.cpp:51-73]().

```cpp
void DumpProfileDataIfNeeded(const char* temp_dir) {
#ifdef GENERATE_PROFILES
  char profile_location[PATH_MAX] = {};
  snprintf(profile_location, sizeof(profile_location), "%s/demo.profraw",
           temp_dir);
  __llvm_profile_set_filename(profile_location);
  __llvm_profile_initialize_file();
  __llvm_profile_dump();
#endif
}
```

On the Kotlin side, `MainActivity` loads the `orderfiledemo` shared library and passes its internal cache directory to `runWorkload()` [orderfile/app/src/main/java/com/example/orderfiledemo/MainActivity.kt:16, 28-30]().

```kotlin
class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        runWorkload(applicationContext.cacheDir.toString())
        binding.sampleText.text = "Hello, world!"
    }
    external fun runWorkload(tempDir: String)
    companion object {
        init {
            System.loadLibrary("orderfiledemo")
        }
    }
}
```

Sources: `orderfile/app/src/main/cpp/orderfile.cpp:1-74` [orderfile/app/src/main/cpp/orderfile.cpp:1-73](), `orderfile/app/src/main/java/com/example/orderfiledemo/MainActivity.kt:1-32` [orderfile/app/src/main/java/com/example/orderfiledemo/MainActivity.kt:1-32]()

---

## 4. Profile Generation and Workflow Data Flow

To optimize startup performance, developers follow a multi-step profile-guided optimization (PGO) workflow using LLVM tooling [orderfile/README.md:17-34]().

Title: Profile Generation Data Flow
```mermaid
graph TD
    sub:Kotlin["MainActivity.kt"] -->|Calls| nativeMethod["runWorkload"]
    nativeMethod -->|Invokes| jniLoad["JNI_OnLoad"]
    jniLoad -->|Executes| orderCpp["orderfile.cpp"]
    orderCpp -->|Dumps via compiler-rt| profRaw["demo.profraw"]
    profRaw -->|Extracted via adb pull| hostMachine["llvm-profdata"]
    hostMachine -->|Merges profiles| profData["demo.profdata"]
    profData -->|Generates order layout| orderFile["demo.orderfile"]
```
Sources: `orderfile/README.md:17-34` [orderfile/README.md:17-34](), `orderfile/app/src/main/cpp/orderfile.cpp:17-53` [orderfile/app/src/main/cpp/orderfile.cpp:17-53]()

### Workflow Commands

1. **Build with Profiling Enabled**: Ensure `set(GENERATE_PROFILES ON)` is active in `CMakeLists.txt` [orderfile/README.md:19-22]().
2. **Extract Raw Profile Data**:
   ```bash
   adb shell "run-as com.example.orderfiledemo sh -c 'cat /data/user/0/com.example.orderfiledemo/cache/demo.profraw' | cat > /data/local/tmp/demo.profraw"
   adb pull /data/local/tmp/demo.profraw .
   ```
   [orderfile/README.md:30-31]()
3. **Merge and Convert Profile Data**:
   ```bash
   llvm-profdata merge demo.profraw -o demo.profdata
   llvm-profdata order demo.profdata -o demo.orderfile
   ```
   [orderfile/README.md:32-33]()

---

## 5. Applying the Order File

Once `demo.orderfile` is generated, it lists symbols in the precise chronological execution order required during startup [orderfile/app/src/main/cpp/demo.orderfile:1-5]().

Example symbol contents (`demo.orderfile`):
```text
JNI_OnLoad
_Z11RunWorkloadP7_JNIEnvP8_jobjectP8_jstring
_Z23DumpProfileDataIfNeededPKc
_ZL8snprintfPcU17pass_object_size1mPKcz
```
[orderfile/app/src/main/cpp/demo.orderfile:1-5]()

Title: Symbol Reordering Linker Pipeline
```mermaid
graph TD
    orderFileSrc["demo.orderfile"] -->|Passed via -Wl,--symbol-ordering-file| cmakeConfig["CMakeLists.txt"]
    cmakeConfig -->|Configures lld linker| linker["LLD Linker"]
    linker -->|Layouts symbols sequentially| sharedLib["liborderfiledemo.so"]
    sharedLib -->|Verified via| nmTool["nm -n liborderfiledemo.so"]
```
Sources: `orderfile/README.md:36-48` [orderfile/README.md:36-48](), `orderfile/app/src/main/cpp/CMakeLists.txt:24-27` [orderfile/app/src/main/cpp/CMakeLists.txt:24-27](), `orderfile/app/src/main/cpp/demo.orderfile:1-5` [orderfile/app/src/main/cpp/demo.orderfile:1-5]()

---

# Page: Vectorization and SIMD

# Vectorization and SIMD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/main/cpp/CMakeLists.txt](base/src/main/cpp/CMakeLists.txt)
- [cmake/AppLibrary.cmake](cmake/AppLibrary.cmake)
- [vectorization/.gitignore](vectorization/.gitignore)
- [vectorization/README.md](vectorization/README.md)
- [vectorization/build.gradle.kts](vectorization/build.gradle.kts)
- [vectorization/src/main/AndroidManifest.xml](vectorization/src/main/AndroidManifest.xml)
- [vectorization/src/main/cpp/CMakeLists.txt](vectorization/src/main/cpp/CMakeLists.txt)
- [vectorization/src/main/cpp/auto_vectorization.h](vectorization/src/main/cpp/auto_vectorization.h)
- [vectorization/src/main/cpp/benchmark.cpp](vectorization/src/main/cpp/benchmark.cpp)
- [vectorization/src/main/cpp/benchmark.h](vectorization/src/main/cpp/benchmark.h)
- [vectorization/src/main/cpp/clang_vector.h](vectorization/src/main/cpp/clang_vector.h)
- [vectorization/src/main/cpp/matrix.h](vectorization/src/main/cpp/matrix.h)

</details>



## Purpose and Scope

This document details the vectorization and SIMD implementation sample located in the `vectorization` module of the Android NDK samples repository. It covers auto-vectorization, Clang vector extensions, Clang built-in matrix types, OpenMP SIMD directives, benchmarking methodology, and architectural guidance regarding ARM NEON and compiler intrinsics.

Sources: [vectorization/README.md:1-25](), [vectorization/build.gradle.kts:1-31]()

## Overview of Vectorization Backends

The sample implements a 4x4 matrix and 4-element vector multiplication (`Mat4` and `Vec4`) using five distinct vectorization backends, exposed via the `samples::vectorization::Backend` enumeration.

```mermaid
graph TD
    UserSelection["Backend Selection"] --> BackendEnum["samples::vectorization::Backend"]
    BackendEnum --> AutoVec["Backend::kAutoVectorization"]
    BackendEnum --> CxxSimd["Backend::kCxxSimd"]
    BackendEnum --> ClangVec["Backend::kClangVector"]
    BackendEnum --> ClangMat["Backend::kClangMatrix"]
    BackendEnum --> OpenMp["Backend::kOpenMp"]

    AutoVec --> AutoImpl["MultiplyWithAutoVectorization()"]
    CxxSimd --> CxxImpl["std::simd (Unsupported in NDK r31)"]
    ClangVec --> ClangVecImpl["MultiplyWithClangVectors()"]
    ClangMat --> ClangMatImpl["Matrix::operator* (Clang Matrix Builtins)"]
    OpenMp --> OpenMpImpl["MultiplyWithOpenMP()"]
```

Sources: [vectorization/src/main/cpp/benchmark.h:28-43](), [vectorization/src/main/cpp/benchmark.cpp:72-116]()

## Implementation Details and Code Architecture

The sample provides four functional backends (with `std::simd` reserved for future standard library maturity). Each strategy trades off portability, code complexity, and compiler optimization potential.

```mermaid
graph TD
    DataInput["Matrix Matrix Multiplication Entry"] --> BenchmarkFn["Benchmark()"]
    BenchmarkFn --> Dispatcher["BenchmarkMatrixMultiplication(Backend backend)"]

    Dispatcher -->|"kAutoVectorization"| AutoFunc["MultiplyWithAutoVectorization() in auto_vectorization.h"]
    Dispatcher -->|"kClangVector"| VecFunc["MultiplyWithClangVectors() in clang_vector.h"]
    Dispatcher -->|"kClangMatrix"| MatOp["Matrix::operator* in matrix.h"]
    Dispatcher -->|"kOpenMp"| OmpFunc["MultiplyWithOpenMP() in omp_simd.h"]

    AutoFunc --> StandardLoops["Nested Loops with scalar accumulators"]
    VecFunc --> VectorSizeAttr["__attribute__((__vector_size__)) vector_size vector operations"]
    MatOp --> MatrixBuiltins["__builtin_matrix_column_major_load and __builtin_matrix_column_major_store"]
    OmpFunc --> OmpPragma["#pragma omp simd directives"]
```

### Auto-Vectorization
Implemented in `samples::vectorization::MultiplyWithAutoVectorization`, this approach uses standard nested C++ loops without explicit vector intrinsics or language extensions [vectorization/src/main/cpp/auto_vectorization.h:37-66](). It relies entirely on Clang's auto-vectorization optimization passes.

### Clang Vectors
Implemented in `samples::vectorization::MultiplyWithClangVectors`, this approach uses Clang's architecture-generic vector extensions via `__attribute__((__vector_size__(M * sizeof(T))))` [vectorization/src/main/cpp/clang_vector.h:52-52](). It computes partial vector results per column to avoid scalar reduction bottlenecks [vectorization/src/main/cpp/clang_vector.h:41-44]().

### Clang Matrices
Implemented within `samples::vectorization::Matrix::operator*`, this approach uses Clang's experimental matrix types and built-in intrinsics [vectorization/src/main/cpp/matrix.h:119-132](). It loads matrix memory into Clang matrix registers using `__builtin_matrix_column_major_load` and stores the result via `__builtin_matrix_column_major_store` [vectorization/src/main/cpp/matrix.h:123-130]().

### OpenMP SIMD
Implemented in `samples::vectorization::MultiplyWithOpenMP`, this approach uses OpenMP SIMD compiler directives to hint loop vectorization [vectorization/README.md:87-96]().

Sources: [vectorization/src/main/cpp/auto_vectorization.h:37-66](), [vectorization/src/main/cpp/clang_vector.h:37-66](), [vectorization/src/main/cpp/matrix.h:119-132](), [vectorization/README.md:32-96]()

## Benchmarking Methodology

To evaluate performance, `samples::vectorization::Benchmark` executes each multiplication operation `1,000,000` times (`kNumRuns`) inside a loop configured with `#pragma clang loop unroll(disable)` to prevent the compiler from unrolling or optimizing the benchmarking harness inconsistently [vectorization/src/main/cpp/benchmark.cpp:30-70]().

```mermaid
graph LR
    Start["BenchmarkMatrixMultiplication(backend)"] --> Setup["Initialize Vec4 position and Mat4 translation"]
    Setup --> CheckBackend["Switch on Backend enum"]
    CheckBackend --> RunLoop["Benchmark() loop kNumRuns (1,000,000)"]
    RunLoop --> NoUnroll["#pragma clang loop unroll(disable)"]
    NoUnroll --> MeasureTime["std::chrono::steady_clock::now() duration calculation"]
    MeasureTime --> ReturnDuration["Return std::expected<nanoseconds, BenchmarkError>"]
```

Sources: [vectorization/src/main/cpp/benchmark.cpp:30-116]()

## Build Configuration and Compiler Flags

The native build system relies on CMake and integrates compilation flags required for matrix builtins and OpenMP support [vectorization/src/main/cpp/CMakeLists.txt:1-20]().

```mermaid
graph TD
    GradleFile["vectorization/build.gradle.kts"] --> ExternalNativeBuild["externalNativeBuild.cmake"]
    ExternalNativeBuild --> CMakeLists["vectorization/src/main/cpp/CMakeLists.txt"]
    
    CMakeLists --> TargetApp["add_app_library(app SHARED ...)"]
    TargetApp --> CompileOpts["target_compile_options(app PUBLIC -fenable-matrix -fopenmp)"]
    TargetApp --> LinkBase["target_link_libraries(app PRIVATE base::base log)"]
```

The key compiler flags specified in `vectorization/src/main/cpp/CMakeLists.txt` are:
- `-fenable-matrix`: Enables Clang's experimental matrix type support used in `samples::vectorization::Matrix` [vectorization/src/main/cpp/CMakeLists.txt:14-14](), [vectorization/src/main/cpp/matrix.h:119-132]().
- `-fopenmp`: Enables OpenMP support for `omp_simd.h` [vectorization/src/main/cpp/CMakeLists.txt:14-14]().

Sources: [vectorization/src/main/cpp/CMakeLists.txt:1-20](), [vectorization/build.gradle.kts:1-31]()

## NEON Guidance and Alternatives

Older NDK codebases frequently utilized explicit ARM NEON intrinsics from `<arm_neon.h>`. However, modern Clang optimization strategies recommend higher-level abstractions:

1. **Clang Generic Vectors vs. NEON Intrinsics**: Rewriting code with architecture-generic vector extensions (`__vector_size__`) generates machine code identical to explicit NEON intrinsics (such as `float32x4_t`) on ARM little-endian targets, while preserving portability across architectures [vectorization/README.md:102-116]().
2. **Scalable Vector Extension (SVE)**: While SVE scales SIMD to arbitrary vector lengths, mobile hardware support remains largely constrained to 128-bit vector lengths, making SVE overkill for small matrix workloads [vectorization/README.md:117-129]().
3. **GPU Acceleration**: Recommended for large-scale parallel compute tasks, but inefficient for small 4x4 matrix multiplications due to initialization and data-streaming overhead [vectorization/README.md:132-140]().

Sources: [vectorization/README.md:102-141]()

---

# Page: Removed and Deprecated Samples

# Removed and Deprecated Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [audio-echo/README.md](audio-echo/README.md)
- [bitmap-plasma/README.md](bitmap-plasma/README.md)
- [camera/Camera2ProgrammingModel.png](camera/Camera2ProgrammingModel.png)
- [camera/README.md](camera/README.md)
- [docs/run-sample.png](docs/run-sample.png)
- [endless-tunnel/README.md](endless-tunnel/README.md)
- [gles3jni/README.md](gles3jni/README.md)
- [hello-gl2/README.md](hello-gl2/README.md)
- [hello-jni/README.md](hello-jni/README.md)
- [hello-jniCallback/README.md](hello-jniCallback/README.md)
- [hello-oboe/README.md](hello-oboe/README.md)
- [native-activity/README.md](native-activity/README.md)
- [native-audio/README.md](native-audio/README.md)
- [native-codec/README.md](native-codec/README.md)
- [native-media/README.md](native-media/README.md)
- [nn-samples/README.md](nn-samples/README.md)
- [san-angeles/README.md](san-angeles/README.md)
- [teapots/README.md](teapots/README.md)

</details>



## Purpose and Scope
This section records sample modules that have been removed or reduced to stubs within the `ndk-samples` repository (`hello-oboe`, `nn-samples`, `native-media`, `audio-echo`, `san-angeles`, `prefab`, and `hello-libs`). These modules demonstrate APIs or build patterns that are either deprecated, superseded by modern tooling, or maintained in dedicated external repositories. This page documents the rationale for their removal and provides migration paths and alternative code references.

Sources: `README.md:1-143()`, `audio-echo/README.md:1-6()`, `hello-oboe/README.md:1-6()`, `native-media/README.md:1-6()`

---

## 1. Audio and Media Deprecations: `hello-oboe` and `audio-echo`

Both `hello-oboe` and `audio-echo` have been removed from the active sample set due to the lifecycle evolution of low-latency audio APIs on Android. `audio-echo` relied on the legacy OpenSL ES API, which was officially deprecated starting in Android 11. `hello-oboe` was removed because the upstream [Oboe](https://github.com/google/oboe) repository hosts its own comprehensive suite of production-grade audio samples.

*   `audio-echo/README.md`: Explains that OpenSL ES is deprecated and directs developers to Oboe [audio-echo/README.md:1-6()].
*   `hello-oboe/README.md`: Directs users to the upstream Oboe sample suite [hello-oboe/README.md:1-6()].
*   `native-audio/README.md`: Notes OpenSL ES deprecation highlights and references migration guidance [native-audio/README.md:11-14()].

```mermaid
graph TD
    subgraph "Legacy Code Entities"
      AudioEcho["audio-echo module"]
      HelloOboe["hello-oboe module"]
      OpenSLES["OpenSL ES API"]
    end

    subgraph "Modern Alternatives"
      OboeRepo["Google Oboe GitHub Repo"]
      NativeAudio["native-audio module / native-codec"]
    end

    AudioEcho -->|"Deprecated (Android 11)"| OpenSLES
    HelloOboe -->|"Redundant"| OboeRepo
    OpenSLES -->|"Migrate to"| OboeRepo
```
Sources: `audio-echo/README.md:1-6()`, `hello-oboe/README.md:1-6()`, `native-audio/README.md:11-14()`

---

## 2. Media Codec Deprecations: `native-media`

The `native-media` sample was removed because it demonstrated OpenMAX AL, an API that is deprecated and unsupported in modern Android platform releases. 

*   `native-media/README.md`: States that OpenMAX AL is no longer recommended and points developers to `native-codec` for NDK-based media playback [native-media/README.md:1-6()].
*   `native-codec/README.md`: Provides the modern implementation using `AMediaCodec` and `AMediaExtractor` [native-codec/README.md:1-5()].

```mermaid
graph TD
    subgraph "Removed Entity"
      NativeMedia["native-media module"]
      OpenMAXAL["OpenMAX AL API"]
    end

    subgraph "Current Entity Space"
      NativeCodec["native-codec module"]
      AMediaCodec["AMediaCodec API"]
      AMediaExtractor["AMediaExtractor API"]
    end

    NativeMedia -->|"Uses Deprecated"| OpenMAXAL
    NativeMedia -->|"Replaced by"| NativeCodec
    NativeCodec -->|"Utilizes"| AMediaCodec
    NativeCodec -->|"Utilizes"| AMediaExtractor
```
Sources: `native-media/README.md:1-6()`, `native-codec/README.md:1-5()`

---

## 3. Legacy Graphics and Compute Stubs: `san-angeles` and `nn-samples`

*   `san-angeles`: A legacy graphics sample demonstrating fixed-function OpenGL rendering and early Android NDK integration patterns. It has been removed as the platform transitioned entirely to programmable shaders via OpenGL ES 3.0 (`gles3jni`) and Vulkan (`hello-vulkan`).
*   `nn-samples`: Samples demonstrating early Neural Networks API (NNAPI) usage. NNAPI has been superseded by higher-level machine learning runtimes and hardware acceleration delegate frameworks (such as TensorFlow Lite GPU/NN delegates and ML Kit), rendering low-level raw NNAPI ndk samples obsolete.

Sources: `README.md:1-143()`, `gles3jni/README.md:1-15()`

---

## 4. Build System and Packaging Stubs: `prefab` and `hello-libs`

*   `prefab`: Originally demonstrated how to consume Prefab packages manually. Prefab support is now natively integrated directly into the Android Gradle Plugin (AGP), making a standalone sample unnecessary.
*   `hello-libs`: Demonstrated manual linking of pre-built static and shared third-party native libraries into an NDK project. This pattern is now standard practice documented across core build system guides and handled automatically via Prefab dependency management or standard CMake `add_library(... IMPORTED)` configurations.

Sources: `README.md:46-83()`

---

## 5. Summary of Migration Paths

| Removed / Stub Sample | Deprecated Technology / Rationale | Modern Replacement / Where to Look |
| :--- | :--- | :--- |
| `hello-oboe` | Redundant with upstream repository | [Google Oboe Repository](https://github.com/google/oboe) [hello-oboe/README.md:1-6()] |
| `audio-echo` | OpenSL ES deprecated (Android 11) | [Google Oboe Repository](https://github.com/google/oboe) [audio-echo/README.md:1-6()] |
| `native-media` | OpenMAX AL deprecated | `native-codec` (`AMediaCodec`) [native-media/README.md:1-6()] |
| `nn-samples` | NNAPI superseded by higher-level frameworks | TensorFlow Lite & ML Kit delegation guides |
| `san-angeles` | Fixed-function graphics pipeline | `gles3jni` and `hello-vulkan` |
| `prefab` | Standalone packaging demo | Built-in AGP Prefab integration |
| `hello-libs` | Manual prebuilt library linking | CMake `IMPORTED` targets / Prefab |

Sources: `audio-echo/README.md:1-6()`, `hello-oboe/README.md:1-6()`, `native-media/README.md:1-6()`, `gles3jni/README.md:1-15()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [base/.gitignore](base/.gitignore)
- [base/build.gradle.kts](base/build.gradle.kts)
- [base/src/main/cpp/include/base/errno_restorer.h](base/src/main/cpp/include/base/errno_restorer.h)
- [base/src/main/cpp/include/base/logging.h](base/src/main/cpp/include/base/logging.h)
- [base/src/main/cpp/include/base/macros.h](base/src/main/cpp/include/base/macros.h)
- [base/src/main/cpp/logging.cpp](base/src/main/cpp/logging.cpp)
- [base/src/main/cpp/logging_splitters.h](base/src/main/cpp/logging_splitters.h)
- [build-logic/README.md](build-logic/README.md)
- [build-logic/build.gradle.kts](build-logic/build.gradle.kts)
- [build-logic/settings.gradle.kts](build-logic/settings.gradle.kts)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidLibraryConventionPlugin.kt)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/KotlinConventionPlugin.kt)
- [build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt](build-logic/src/main/java/com/android/ndk/samples/buildlogic/Versions.kt)
- [camera/Camera2ProgrammingModel.png](camera/Camera2ProgrammingModel.png)
- [camera/README.md](camera/README.md)
- [camera/basic/src/main/cpp/CMakeLists.txt](camera/basic/src/main/cpp/CMakeLists.txt)
- [docs/run-sample.png](docs/run-sample.png)
- [endless-tunnel/app/src/main/cpp/CMakeLists.txt](endless-tunnel/app/src/main/cpp/CMakeLists.txt)
- [hello-jniCallback/README.md](hello-jniCallback/README.md)
- [hello-oboe/README.md](hello-oboe/README.md)
- [native-activity/app/src/main/cpp/CMakeLists.txt](native-activity/app/src/main/cpp/CMakeLists.txt)
- [native-activity/app/src/main/cpp/main.cpp](native-activity/app/src/main/cpp/main.cpp)
- [teapots/README.md](teapots/README.md)

</details>



This wiki page defines codebase-specific and NDK domain terms used across the `android/ndk-samples` repository, providing technical descriptions, architectural context, and precise code pointers for each term.

---

## 1. Core JNI and Entry Points

### JNI (Java Native Interface)
The standard programming interface that allows Java/Kotlin code running inside the Android Runtime (ART) to interact with native C and C++ libraries, and vice-versa. Used throughout the repository for bridging UI activities with native renderers or controllers.
- Sources: `[README.md:1-142]()`

### JNI_OnLoad and RegisterNatives
The entry point function invoked by the VM when a native library is loaded (`System.loadLibrary`). In this repository, `RegisterNatives()` is preferred over name-based function matching (e.g., `Java_com_example_ClassName_methodName`) because it avoids runtime symbol lookup overhead, enhances security by allowing symbol stripping, and catches linkage errors immediately upon library load.
- Sources: `[README.md:52-62]()`

### android_main
The standard entry point function for applications using `native_app_glue`. Instead of implementing a Java or Kotlin `Activity`, native-activity and game samples implement `android_main(struct android_app* state)` as the primary execution thread.
- Sources: `[native-activity/app/src/main/cpp/main.cpp:1-331]()`

### native_app_glue
A static library helper provided by the NDK (`android_native_app_glue.h`) that wraps `NativeActivity` lifecycle callbacks and input events into a simplified event loop running on a background thread. It dispatches commands via an `ALooper`.
- Sources: `[native-activity/app/src/main/cpp/main.cpp:9-10](), [native-activity/app/src/main/cpp/CMakeLists.txt:12-13]()`

### NativeActivity
An Android framework class (`android.app.NativeActivity`) that allows applications to write their entire lifecycle and rendering logic directly in C/C++ without writing Java code.
- Sources: `[teapots/README.md:1-19]()`

### GameActivity
An Android Jetpack library component (`androidx.games.GameActivity`) that succeeds `NativeActivity`. It provides a more flexible bridge by allowing Java/Kotlin UI components, software keyboards, and touch gestures to coexist with a native C++ rendering loop.
- Sources: `[README.md:39-44]()`

```mermaid
graph TD
    A["NativeActivity"] -->|"Dispatches to"| B["native_app_glue"]
    B -->|"Invokes"| C["android_main"]
    C -->|"Instantiates"| D["Engine"]
    D -->|"Drives Loop via"| E["ALooper & AChoreographer"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    sub5 -.-> F["[native-activity/app/src/main/cpp/main.cpp:1-331]()"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Native Activity and `native_app_glue` architecture.*

- Sources: `[native-activity/app/src/main/cpp/main.cpp:1-331](), [teapots/README.md:1-19]()`

---

## 2. Platform System APIs

### ALooper
A poll-based event loop multiplexer (`<android/looper.h>`) used in native applications to monitor file descriptors, input events, and `native_app_glue` lifecycle commands without blocking the main rendering thread.
- Sources: `[native-activity/app/src/main/cpp/main.cpp:60-66]()`

### AChoreographer
An NDK API (`<android/choreographer.h>`) that synchronizes the application's render loop with the display refresh rate (VSYNC). It prevents rendering faster than the display pipeline can present frames, reducing latency.
- Sources: `[native-activity/app/src/main/cpp/main.cpp:108-123]()`

### ANativeWindow
The native counterpart to Java's `Surface` (`<android/native_window.h>`). It represents the raw drawing surface backing a window, allowing native code to lock buffers, draw pixels, or bind graphics contexts (EGL/Vulkan).
- Sources: `[native-activity/app/src/main/cpp/main.cpp:76-93]()`

- Sources: `[native-activity/app/src/main/cpp/main.cpp:1-331]()`

---

## 3. Build System and Packaging

### Prefab
A packaging format for native C/C++ libraries distributed via Maven. Prefab enables Android library dependencies to expose native headers and prebuilt binaries so that consumer Gradle projects can link against them via CMake `find_package`.
- Sources: `[camera/basic/src/main/cpp/CMakeLists.txt:22-23]()`

### externalNativeBuild
A block in Gradle build files (`build.gradle.kts`) that configures external native build systems (such as CMake or ndk-build), specifying source paths, CMake versions, and build arguments.
- Sources: `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:20-24]()`

### ANDROID_STL
A CMake variable that selects which C++ Standard Library implementation to link against (e.g., `c++_shared` or `c++_static`).
- Sources: `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:30-35]()`

### ABI Filters
A Gradle configuration option (`ndk.abiFilters`) that restricts native library compilation and packaging to specific Application Binary Interfaces (ABIs), such as `arm64-v8a`, `armeabi-v7a`, `x86`, and `x86_64`.
- Sources: `[build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:37-51]()`

### Version Script (`lib<name>.map.txt`)
A linker script used during shared library generation to explicitly export only specified public entry points (like `JNI_OnLoad`) while hiding all other internal symbols, reducing binary size and improving load times.
- Sources: `[README.md:64-80]()`

### add_app_library
A custom CMake helper function defined in `cmake/AppLibrary.cmake` that standardizes shared library targets across all samples, automatically applying version scripts, compiler warnings, and output configurations.
- Sources: `[README.md:77-80](), [camera/basic/src/main/cpp/CMakeLists.txt:27-34]()`

### Convention Plugin
A precompiled Gradle plugin located in `build-logic/` that encapsulates shared configuration (such as SDK versions, NDK version, lint options, and compiler arguments) across all sample modules.
- Sources: `[build-logic/build.gradle.kts:25-40]()`

### Version Catalog
A centralized dependency declaration file (`gradle/libs.versions.toml`) that defines plugin versions, library coordinates, and dependency versions used repository-wide.
- Sources: `[build-logic/build.gradle.kts:6-23]()`

### :base Module
A shared internal Gradle library module providing common logging utilities, macros, and helper functions used across multiple NDK sample directories.
- Sources: `[camera/basic/src/main/cpp/CMakeLists.txt:22]()`

```mermaid
graph TD
    A["libs.versions.toml"] -->|"Supplies Dependencies to"| B["build.gradle.kts"]
    C["AndroidApplicationConventionPlugin.kt"] -->|"Configures SDK and NDK"| D["externalNativeBuild"]
    D -->|"Passes CMAKE_MODULE_PATH"| E["AppLibrary.cmake"]
    E -->|"Defines add_app_library"| F["CMakeLists.txt"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    sub5 -.-> G["[build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:16-35]()"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for build system convention plugins and CMake integration.*

- Sources: `[README.md:64-80](), [build-logic/src/main/java/com/android/ndk/samples/buildlogic/AndroidApplicationConventionPlugin.kt:16-35](), [camera/basic/src/main/cpp/CMakeLists.txt:20-23]()`

---

## 4. Graphics and Utilities

### ndk_helper
A shared C++ utility library included in teapot samples providing helper wrappers for JNI interaction, vector mathematics, camera projection, gesture detection, and sensor management.
- Sources: `[teapots/README.md:1-19]()`

### TapCamera
An `ndk_helper` class that implements touch-driven camera rotation and translation handling, allowing users to orbit around rendered 3D objects using swipe gestures.
- Sources: `[teapots/README.md:1-19]()`

### SHADER_PARAMS
A structure or uniform block configuration used in OpenGL ES and Vulkan renderers to pass transformation matrices, lighting properties, and material data to vertex and fragment shaders.
- Sources: `[teapots/README.md:1-19]()`

### VBO/IBO (Vertex Buffer Object / Index Buffer Object)
OpenGL buffer objects allocated in GPU memory to store vertex attribute data (positions, normals, texture coordinates) and index data for efficient geometry rendering.
- Sources: `[teapots/README.md:1-19]()`

- Sources: `[teapots/README.md:1-19]()`

---

## 5. Audio, Media, and MIDI

### OpenSL ES
A C-language cross-platform audio API (`<SLES/OpenSLES.h>`) used in legacy samples for low-latency audio playback and recording. Note that OpenSL ES is deprecated in favor of Oboe.
- Sources: `[endless-tunnel/app/src/main/cpp/CMakeLists.txt:59-67](), [endless-tunnel/app/src/main/cpp/CMakeLists.txt:83]()`

### Oboe
A C++ audio library built by Google that makes it easy to build high-performance, low-latency audio apps on Android across various API levels by automatically selecting the best underlying backend (AAudio or OpenSL ES).
- Sources: `[hello-oboe/README.md:1-6]()`

### AMediaCodec
An NDK media component (`<media/NdkMediaCodec.h>`) that provides low-level access to hardware video and audio codecs for decoding and encoding streams directly to native surfaces.
- Sources: `[camera/basic/src/main/cpp/CMakeLists.txt:45]()`

### AMidi
An NDK API (`<amidi/AMidi.h>`) allowing native C/C++ applications to send and receive MIDI messages directly from USB and Bluetooth MIDI devices without crossing into Java.
- Sources: `[camera/basic/src/main/cpp/CMakeLists.txt:45]()`

### AImageDecoder
An NDK API (`<android/image_decoder.h>`) introduced in Android 11 that decodes compressed image formats (PNG, JPEG, WebP) directly into memory buffers or hardware bitmaps from native code.
- Sources: `[teapots/README.md:14-16]()`

- Sources: `[hello-oboe/README.md:1-6](), [endless-tunnel/app/src/main/cpp/CMakeLists.txt:59-83](), [camera/basic/src/main/cpp/CMakeLists.txt:45](), [teapots/README.md:14-16]()`

---

## 6. Tooling, Performance, and Testing

### ASan / HWASan (AddressSanitizer / Hardware-assisted AddressSanitizer)
Compiler-based instrumentation tools used to detect memory error bugs (such as out-of-bounds accesses and use-after-free conditions) in native C/C++ code.
- Sources: `[README.md:84-88]()`

### Order File
A text file specifying the exact link order of functions within an ELF binary. When supplied to the linker, it optimizes code layout in memory to reduce page faults and accelerate application startup performance.
- Sources: `[README.md:84-88]()`

### SIMD / NEON / SVE (Single Instruction Multiple Data)
Hardware vectorization extensions (such as ARM NEON or scalable vector extensions) that execute the same operation across multiple data lanes simultaneously, accelerating math-heavy routines like graphics transformations and signal processing.
- Sources: `[README.md:84-88]()`

- Sources: `[README.md:84-88]()`