<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · page 7 Camera Samples · fetched 2026-11-22 -->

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

