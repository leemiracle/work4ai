<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 8 Platform Integration · fetched 2026-11-12 -->

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/build.gradle
- android/filament-android/build.gradle
- android/filament-utils-android/build.gradle
- android/gltfio-android/build.gradle
- ios/samples/HelloCocoaPods/HelloCocoaPods.xcodeproj/project.pbxproj
- ios/samples/HelloCocoaPods/HelloCocoaPods.xcodeproj/xcshareddata/xcschemes/HelloCocoaPods.xcscheme
- ios/samples/README.md
- ios/samples/app-template.yml
- ios/samples/backend-test/backend-test.xcodeproj/project.pbxproj
- ios/samples/gltf-viewer/build-resources.sh
- ios/samples/gltf-viewer/gltf-viewer.xcodeproj/project.pbxproj
- ios/samples/gltf-viewer/project.yml
- ios/samples/hello-ar/build-resources.sh
- ios/samples/hello-ar/hello-ar.xcodeproj/project.pbxproj
- ios/samples/hello-ar/project.yml
- ios/samples/hello-gltf/build-resources.sh
- ios/samples/hello-gltf/hello-gltf.xcodeproj/project.pbxproj
- ios/samples/hello-gltf/project.yml
- ios/samples/hello-pbr/build-resources.sh
- ios/samples/hello-pbr/hello-pbr.xcodeproj/project.pbxproj
- ios/samples/hello-pbr/project.yml
- ios/samples/hello-triangle/build-materials.sh
- ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj
- ios/samples/transparent-rendering/build-materials.sh
- ios/samples/transparent-rendering/transparent-rendering.xcodeproj/project.pbxproj
- web/filament-js/extensions.js
- web/filament-js/filament.d.ts
- web/filament-js/jsbindings.cpp
- web/filament-js/jsenums.cpp
- web/filament-js/utilities.js
- web/filament-js/wasmloader.js

</details>



## Purpose and Scope

This document provides an overview of how Filament integrates with different target platforms and how the build system supports cross-platform development. It covers the architectural patterns used to expose the core C++ engine across platforms, the build system configuration, and distribution mechanisms.

For detailed information about specific platforms:
- **Web and JavaScript Integration**: Documenting WebAssembly bindings, JavaScript API, and WebGL/WebGPU considerations. See [Web and JavaScript Integration](#8.1).
- **Android Integration**: Documenting Android AAR distribution, JNI bindings, and Gradle integration. See [Android Integration](#8.2).
- **iOS Integration**: Documenting CocoaPods distribution and Metal backend integration on Apple platforms. See [iOS Integration](#8.3).

## Supported Platforms

Filament supports the following platforms with different backend configurations:

| Platform | Primary Backend | Alternative Backends | Build System |
|----------|----------------|---------------------|--------------|
| Desktop (macOS) | Metal | OpenGL, Vulkan | CMake + Ninja/Make |
| Desktop (Linux) | OpenGL | Vulkan, EGL | CMake + Ninja/Make |
| Desktop (Windows) | OpenGL | Vulkan | CMake + Visual Studio |
| Android | Vulkan | OpenGL ES | CMake + Gradle + NDK |
| iOS | Metal | OpenGL ES | CMake + Xcode |
| Web | WebGL 2.0 | WebGPU | CMake + Emscripten |

Sources: [web/filament-js/filament.d.ts:36-43](), [ios/samples/README.md:8-19]()

## Cross-Platform Architecture

### Core Engine Abstraction

Filament's core engine is written in C++ and compiled for all platforms. Platform-specific code is isolated in backend drivers and language-specific bindings. For example, the JavaScript bindings use Emscripten's `embind` to expose core classes like `Engine`, `Renderer`, and `Scene` [web/filament-js/jsbindings.cpp:21-24]().

### Platform Integration Logic

The following diagram maps the high-level platform integration concepts to specific code entities across the web and mobile stacks.

**Platform Bridge: Logic to Code Entities**

```mermaid
graph TD
    subgraph "Web Integration (WASM/JS)"
        JS_API["Filament.init()"] -- "Calls" --> WASM_LOADER["wasmloader.js"]
        WASM_LOADER -- "Instantiates" --> EMBIND["jsbindings.cpp"]
        EMBIND -- "Wraps" --> CPP_ENGINE["filament::Engine"]
    end

    subgraph "Android Integration (JNI)"
        JAVA_API["com.google.android.filament.Engine"] -- "JNI" --> JNI_CORE["libfilament-jni.so"]
        JNI_CORE -- "Calls" --> CPP_ENGINE
    end

    subgraph "iOS Integration (Native)"
        IOS_SAMPLE["hello-triangle"] -- "Links" --> XCFRAMEWORK["libfilament.xcframework"]
        XCFRAMEWORK -- "Contains" --> CPP_ENGINE
    end

    subgraph "Backend Selection"
        CPP_ENGINE -- "Uses" --> BACKEND_ENUM["backend::Backend"]
    end
```

Sources: [web/filament-js/wasmloader.js:34-88](), [web/filament-js/jsbindings.cpp:121-149](), [android/filament-android/build.gradle:2-10](), [ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj:48-59]()

## Web and JavaScript Integration

Filament provides a first-class JavaScript interface via WebAssembly. The integration relies on `embind` for C++ to JS communication [web/filament-js/jsbindings.cpp:24-28]().

- **Initialization**: Clients must call `Filament.init()` to download assets and load the WASM module [web/filament-js/wasmloader.js:21-34]().
- **WebGPU**: Asynchronous initialization is required for the WebGPU backend via `Filament.initWebGPU()` [web/filament-js/utilities.js:27-76]().
- **Buffer Management**: JavaScript typed arrays are copied into the WASM heap using `Filament.Buffer` and `Filament.PixelBuffer` helpers [web/filament-js/utilities.js:88-123]().

For details, see [Web and JavaScript Integration](#8.1).

## Android Integration

Android integration is provided through a set of AAR (Android Archive) modules distributed via Maven.

- **Modules**: The integration is split into `filament-android`, `gltfio-android`, `filamat-android`, and `filament-utils-android` [android/filament-utils-android/build.gradle:40-41]().
- **Native Libraries**: Native components are packaged as `.so` files (e.g., `libfilament-jni.so`) within the AARs [android/filament-utils-android/build.gradle:20-22]().
- **JNI**: Java/Kotlin classes in the `com.google.android.filament` namespace provide the public API surface [android/filament-android/build.gradle:2-3]().

For details, see [Android Integration](#8.2).

## iOS Integration

iOS integration focuses on Metal backend support and distribution via universal frameworks.

- **Frameworks**: Filament is distributed as `.xcframework` bundles, such as `libfilament.xcframework` and `libbackend.xcframework`, which support both ARM64 devices and simulators [ios/samples/hello-triangle/hello-triangle.xcodeproj/project.pbxproj:48-59]().
- **Backends**: Metal is the recommended backend for iOS, though OpenGL ES is supported for legacy purposes [ios/samples/README.md:8-16]().
- **Sample Projects**: The codebase includes multiple Xcode projects (e.g., `hello-triangle`, `hello-gltf`, `hello-pbr`) demonstrating integration patterns [ios/samples/README.md:63-70]().

For details, see [iOS Integration](#8.3).

## Platform Build Pipeline

The following diagram illustrates the relationship between the host build tools and the target platform artifacts.

**Build Pipeline: Tools to Artifacts**

```mermaid
graph LR
    subgraph "Host Tools"
        MATC["matc (Material Compiler)"]
        RESGEN["resgen (Resource Generator)"]
    end

    subgraph "Target Artifacts"
        WASM_OUT["filament.wasm / filament.js"]
        AAR_OUT["filament-android.aar"]
        XCF_OUT["libfilament.xcframework"]
    end

    MATC -- "Generates .filamat" --> WASM_OUT
    MATC -- "Generates .filamat" --> AAR_OUT
    RESGEN -- "Embeds Resources" --> XCF_OUT
```

Sources: [ios/samples/README.md:26-32](), [web/filament-js/wasmloader.js:74-88](), [android/filament-android/build.gradle:4-10]()

---

