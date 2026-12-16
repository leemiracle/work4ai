<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 3 Basic JNI Samples · fetched 2026-11-22 -->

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

