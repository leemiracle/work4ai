<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 9 Glossary · fetched 2026-11-22 -->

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