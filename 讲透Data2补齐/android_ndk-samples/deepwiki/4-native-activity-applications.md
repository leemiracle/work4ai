<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 4 Native Activity Applications · fetched 2026-11-22 -->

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

