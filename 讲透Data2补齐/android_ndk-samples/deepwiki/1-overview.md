<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 1 Overview · fetched 2026-11-22 -->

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

