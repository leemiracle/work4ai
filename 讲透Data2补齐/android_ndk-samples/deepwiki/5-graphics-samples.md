<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 5 Graphics Samples · fetched 2026-11-22 -->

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

