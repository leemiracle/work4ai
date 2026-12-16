<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · extra page ndk_helper Library · fetched 2026-11-22 -->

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

