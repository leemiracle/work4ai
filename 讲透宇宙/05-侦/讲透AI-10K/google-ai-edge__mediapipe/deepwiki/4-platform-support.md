<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 4 Platform Support · fetched 2026-11-19 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mediapipe/tasks/ios/BUILD](mediapipe/tasks/ios/BUILD)
- [mediapipe/tasks/ios/audio/core/BUILD](mediapipe/tasks/ios/audio/core/BUILD)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioData.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioDataFormat.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioPacketCreator.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m](mediapipe/tasks/ios/audio/core/sources/MPPAudioRecord.m)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioRunningMode.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm](mediapipe/tasks/ios/audio/core/sources/MPPAudioTaskRunner.mm)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.h)
- [mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m](mediapipe/tasks/ios/audio/core/sources/MPPFloatRingBuffer.m)
- [mediapipe/tasks/ios/build_ios_framework.sh](mediapipe/tasks/ios/build_ios_framework.sh)
- [mediapipe/tasks/ios/common/BUILD](mediapipe/tasks/ios/common/BUILD)
- [mediapipe/tasks/ios/common/sources/MPPCommon.h](mediapipe/tasks/ios/common/sources/MPPCommon.h)
- [mediapipe/tasks/ios/ios_build_rules.bzl](mediapipe/tasks/ios/ios_build_rules.bzl)
- [mediapipe/tasks/ios/test/audio/core/BUILD](mediapipe/tasks/ios/test/audio/core/BUILD)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioDataTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm](mediapipe/tasks/ios/test/audio/core/MPPAudioRecordTests.mm)
- [mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m](mediapipe/tasks/ios/test/audio/core/MPPFloatRingBufferTests.m)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.h)
- [mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m](mediapipe/tasks/ios/test/audio/core/utils/sources/AVAudioPCMBuffer+TestUtils.m)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl](mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/AndroidManifest.xml](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/AndroidManifest.xml)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarker.java)
- [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/BUILD](mediapipe/tasks/java/com/google/mediapipe/tasks/vision/imagegenerator/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/BUILD](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/BUILD)
- [mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarkerTest.java](mediapipe/tasks/javatests/com/google/mediapipe/tasks/vision/holisticlandmarker/HolisticLandmarkerTest.java)
- [third_party/BUILD](third_party/BUILD)

</details>



This document provides an overview of how MediaPipe achieves cross-platform compatibility, allowing the same underlying machine learning capabilities to run efficiently on multiple platforms including Android, iOS, web browsers, and Python environments. This page focuses on the architectural patterns and integration approaches that enable MediaPipe to deliver consistent experiences across platforms.

For detailed information about specific platform integration details, see the dedicated child pages:  
- [Android Integration](#4.1) — Document the Android-specific components and build system for MediaPipe, including the AAR packaging pipeline, JNI bridge, Java task APIs, and the legacy framework Java layer.  
- [iOS Integration](#4.2) — Explain the iOS framework structure and build system for MediaPipe, including the `MPPTaskRunner` base, vision/audio/text task runners, `MPPImage` handling, and CocoaPods packaging.  
- [Web Integration](#4.3) — Detail how MediaPipe works in web environments using WebAssembly and WebGPU, including the GraphRunner, FilesetResolver, SIMD detection, and NPM packaging pipeline.  
- [Python Integration](#4.4) — Document the Python API for MediaPipe tasks, including the pybind11 bindings, C-Python bridge architecture, base options, and the mediapipe Python package structure.  

## Cross-Platform Architecture

MediaPipe is designed with a platform-agnostic C++ core wrapped with platform-specific bindings, which enables the same underlying calculator graphs and ML models to be used across different platforms. This approach follows a "write once, run anywhere" philosophy for the core logic while optimizing the platform integration layer for native performance.

Diagram: MediaPipe Platform Architecture
```mermaid
graph TD
    subgraph "C++ Core Framework [mediapipe/framework]"
        Framework["CalculatorGraph"]
        Calculators["Calculator Ecosystem"]
        GraphExecution["Scheduler/Executor"]
        GPUBackend["GpuResources<br>OpenGL/Metal/WebGPU"]
    end
    
    subgraph "Platform Integration Layer"
        Android["Android<br>mediapipe_jni_binary"]
        iOS["iOS<br>objc_library/MPPTaskRunner"]
        Web["Web<br>WasmModule/GraphRunner"]
        Python["Python<br>pybind11 Bindings"]
    end
    
    subgraph "Native SDKs & Packages"
        JavaAPI["Java/Kotlin Tasks API<br>(.aar)"]
        SwiftAPI["Swift/Obj-C Tasks API<br>(.xcframework)"]
        TypeScriptAPI["TS/JS Tasks API<br>(@mediapipe/tasks-*)"]
        PythonModules["Python mediapipe.tasks<br>(pip)"]
    end
    
    Framework --> Android
    Framework --> iOS
    Framework --> Web
    Framework --> Python
    
    Calculators --> Framework
    GraphExecution --> Framework
    GPUBackend --> Framework
    
    Android --> JavaAPI
    iOS --> SwiftAPI
    Web --> TypeScriptAPI
    Python --> PythonModules
```
Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:102-120](), [mediapipe/tasks/ios/BUILD:135-178](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/jni/BUILD:21-50]()

### Platform Integration Strategy

MediaPipe uses a consistent approach across platforms to ensure API compatibility and performance:

1. **Core C++ Implementation**: All ML functionality is implemented in C++ for performance and portability.
2. **Platform Bridges**: JNI for Android, Objective-C++ for iOS, WebAssembly (WASM) for web, and pybind11 for Python.
3. **API Harmonization**: Consistent API patterns across platforms promoting similar configuration and usage (e.g., `BaseOptions`, `TaskRunner`, `LlmInference`).
4. **Native Acceleration**: Hardware-specific GPU acceleration with OpenGL ES (Android), Metal (iOS), and WebGPU (Web).
5. **Package Management Integration**: Packaging via AAR archives for Android, XCFrameworks/CocoaPods for iOS, npm packages for web, and PyPI packages for Python.

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:1-100](), [mediapipe/tasks/ios/build_ios_framework.sh:80-147]()

---

## Android Integration

Android integration in MediaPipe is built around JNI (Java Native Interface) to connect Java/Kotlin code with the native C++ implementation. This approach provides native performance while maintaining a familiar Java API for Android developers.

Diagram: Android Build and Package System
```mermaid
flowchart TD
    subgraph "Source Space"
        CC["C++ Graphs/Calculators"]
        Java["Java Task APIs"]
        Proto["*_java_proto_lite"]
    end
    
    subgraph "Build Entity Space"
        JNI_Bin["mediapipe_jni_binary"]
        AAR_Rule["mediapipe_build_aar"]
        Java_Lib["android_library"]
    end
    
    subgraph "Distribution Space"
        AAR["MediaPipe Tasks AAR"]
        SO["libmediapipe_tasks_jni.so"]
        JAR["classes.jar"]
    end
    
    CC --> JNI_Bin
    Java --> Java_Lib
    Proto --> Java_Lib
    
    JNI_Bin --> SO
    Java_Lib --> JAR
    
    SO --> AAR_Rule
    JAR --> AAR_Rule
    AAR_Rule --> AAR
```
Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:21-120](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD:32-59]()

- MediaPipe native C++ code (graphs, calculators) compiles into JNI binaries (`mediapipe_jni_binary`) which produce shared libraries (`.so`).  
- Java task APIs and generated protobuf Java classes combine into `android_library` binaries [mediapipe/tasks/java/com/google/mediapipe/tasks/vision/BUILD:21-41]().  
- The build system packages native `.so` files and Java classes into AAR archives for distribution via `mediapipe_build_aar` [mediapipe/tasks/java/com/google/mediapipe/tasks/audio/BUILD:115-118]().  

For details, see [Android Integration](#4.1).

Sources: [mediapipe/tasks/java/com/google/mediapipe/tasks/mediapipe_tasks_aar.bzl:1-155](), [mediapipe/tasks/java/com/google/mediapipe/tasks/core/BUILD:30-50]()

---

## iOS Integration

MediaPipe's iOS integration leverages Objective-C++ bridging and XCFramework packaging for seamless use in native iOS apps. The core MediaPipe tasks are wrapped in Objective-C++ classes like `MPPTaskRunner`, with support for vision, audio, text, and GenAI tasks.

Diagram: iOS Framework Architecture and Build
```mermaid
graph TD
    subgraph "Objective-C++ Layer [mediapipe/tasks/ios]"
        MPPTaskRunner["MPPTaskRunner"]
        MPPImage["MPPImage"]
        MPPBaseOptions["MPPBaseOptions"]
    end
    
    subgraph "C++ Core"
        TaskRunner["mediapipe::tasks::core::TaskRunner"]
    end
    
    subgraph "Build System"
        XCFRule["mediapipe_static_xcframework"]
        BuildScript["build_ios_framework.sh"]
    end
    
    MPPTaskRunner --> TaskRunner
    XCFRule --> BuildScript
```
Sources: [mediapipe/tasks/ios/BUILD:135-178](), [mediapipe/tasks/ios/build_ios_framework.sh:98-147](), [mediapipe/tasks/ios/ios_build_rules.bzl:133-187]()

- Objective-C++ wrappers provide native APIs for iOS and wrap core C++ task runners [mediapipe/tasks/ios/audio/core/BUILD:128-151]().  
- The build system uses Bazel rules (`mediapipe_static_xcframework`) and a shell script (`build_ios_framework.sh`) for multi-architecture builds [mediapipe/tasks/ios/ios_build_rules.bzl:133-187](), [mediapipe/tasks/ios/build_ios_framework.sh:98-147]().  
- Outputs are XCFrameworks distributed via CocoaPods or manual integration.  

For details, see [iOS Integration](#4.2).

Sources: [mediapipe/tasks/ios/BUILD:135-153](), [mediapipe/tasks/ios/build_ios_framework.sh:98-145](), [mediapipe/tasks/ios/ios_build_rules.bzl:20-187]()

---

## Web Integration

To support browsers, MediaPipe uses WebAssembly (WASM) for the core C++ code and offers high-level TypeScript APIs to interact with these WebAssembly modules. WebGPU support enables accelerated ML computation in modern browsers.

- WASM modules have feature variants for compatibility with differing browser capabilities and hardware configurations.  
- Web integration builds optimized bundles with CommonJS, ES Modules, and IIFE formats for diverse usage.  
- High-level task APIs (such as Vision, Text, and Audio tasks) are exposed via clean TypeScript interfaces.  

For details, see [Web Integration](#4.3).

Sources: [third_party/BUILD:1-70]()

---

## Python Integration

MediaPipe provides Python bindings via `pybind11` to expose C++ calculators, graphs, and tasks into Python idioms. This enables seamless integration in Python environments, including Jupyter notebooks and servers.

- The Python package mirrors the task-based architecture with common configuration options.  
- Task-specific Python classes wrap underlying C++ implementations exposed through `pybind11` bridges.  
- The Python build includes C-Python extension modules that expose calculator graphs and task runners.  

For details, see [Python Integration](#4.4).

Sources: [third_party/BUILD:25-35]()

---

# Summary

MediaPipe delivers cross-platform ML solutions by implementing a robust, portable C++ core combined with specialized platform integration layers. Each platform—Android, iOS, Web, Python—has custom build rules, bindings, and packaging strategies that provide native performance and idiomatic APIs.

Explore the child pages for detailed platform-specific architecture, build instructions, and API overviews:
- [Android Integration](#4.1)  
- [iOS Integration](#4.2)  
- [Web Integration](#4.3)  
- [Python Integration](#4.4)

---

