<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-vad · extra page Building for Android · fetched 2026-11-25 -->

# Building for Android

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/build-and-deploy-android.sh](examples/build-and-deploy-android.sh)
- [lib/Android/arm64-v8a/libten_vad.so](lib/Android/arm64-v8a/libten_vad.so)
- [lib/Android/armeabi-v7a/libten_vad.so](lib/Android/armeabi-v7a/libten_vad.so)

</details>



This document describes how to build and deploy the TEN VAD example application (`ten_vad_demo`) for Android devices using the Android NDK toolchain and CMake. It covers NDK setup, 16KB page alignment requirements, ABI variant selection, and the build/deployment process.

For building on other mobile platforms, see [Building for iOS](#7.2.5). For desktop platform builds, see [Building for Linux](#7.2.1), [Building for macOS](#7.2.2), and [Building for Windows](#7.2.3).

## Build Prerequisites

The Android build process requires the following tools and environment configuration:

| Tool | Verified Version | Purpose |
|------|------------------|---------|
| Android NDK | r25b | Native toolchain for cross-compilation |
| CMake | 3.19.2 | Build system generator |
| adb (Android Debug Bridge) | 1.0.41 | Device deployment and execution |

**Environment Setup:**

Set the `ANDROID_NDK` environment variable to point to your NDK installation:

```bash
export ANDROID_NDK=/path/to/android-ndk
```

Sources: [examples/build-and-deploy-android.sh:10-15]()

## Android-Specific Build Considerations

### 16KB Page Alignment

Android requires 16KB page alignment for executable and shared libraries to ensure compatibility across different Android versions and devices. This is enforced through linker flags in the CMake configuration:

```cmake
if(ANDROID)
  set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
  set(CMAKE_SHARED_LINKER_FLAGS "${CMAKE_SHARED_LINKER_FLAGS} -Wl,-z,max-page-size=16384")
endif()
```

The `-Wl,-z,max-page-size=16384` flag sets the maximum page size to 16384 bytes (16KB), ensuring proper memory alignment for the Android runtime environment.

Sources: [examples/CMakeLists.txt:13-16]()

### ABI Variants

TEN VAD supports two Android Application Binary Interfaces (ABIs):

| ABI | Architecture | Library Size | Target Devices |
|-----|--------------|--------------|----------------|
| `arm64-v8a` | 64-bit ARMv8-A | 532KB | Modern Android devices (64-bit) |
| `armeabi-v7a` | 32-bit ARMv7-A | 373KB | Older Android devices (32-bit) |

The build script defaults to `arm64-v8a` for broader device compatibility with modern Android versions.

Sources: [examples/CMakeLists.txt:26-31](), [examples/build-and-deploy-android.sh:11-15]()

## Build Flow Architecture

```mermaid
graph TD
    subgraph "Build Configuration"
        NDK["ANDROID_NDK<br/>environment variable"]
        Script["build-and-deploy-android.sh"]
        Arch["Architecture Selection<br/>arm64-v8a or armeabi-v7a"]
    end
    
    subgraph "CMake Generation"
        CMake["cmake command"]
        Toolchain["Android NDK Toolchain<br/>aarch64-linux-android-clang"]
        CMakeLists["examples/CMakeLists.txt"]
    end
    
    subgraph "Build Configuration Details"
        PageAlign["16KB Page Alignment<br/>max-page-size=16384"]
        LibSelect["Library Selection<br/>CMAKE_SYSTEM_PROCESSOR"]
    end
    
    subgraph "Compilation"
        MainC["main.c compilation"]
        Linking["Link with libten_vad.so"]
    end
    
    subgraph "Output"
        Demo["ten_vad_demo executable"]
        LibPath["lib/Android/arm64-v8a/libten_vad.so<br/>or<br/>lib/Android/armeabi-v7a/libten_vad.so"]
    end
    
    subgraph "Deployment"
        Push["adb push to device"]
        Exec["adb shell execution"]
        Results["out.txt results"]
    end
    
    NDK --> Script
    Arch --> Script
    Script --> CMake
    CMake --> Toolchain
    CMake --> CMakeLists
    
    CMakeLists --> PageAlign
    CMakeLists --> LibSelect
    PageAlign --> Linking
    LibSelect --> Linking
    
    Toolchain --> MainC
    MainC --> Linking
    Linking --> Demo
    LibPath --> Linking
    
    Demo --> Push
    Push --> Exec
    Exec --> Results
```

**Diagram: Android Build and Deployment Pipeline**

This diagram shows the complete flow from environment setup through compilation to device deployment, highlighting the key configuration points for Android-specific builds.

Sources: [examples/build-and-deploy-android.sh:17-28](), [examples/CMakeLists.txt:13-31]()

## Build Process

### Using the Build Script

The repository provides `build-and-deploy-android.sh` in the `examples/` directory that automates the Android build process:

```bash
cd ./examples
export ANDROID_NDK=/path/to/android-ndk
./build-and-deploy-android.sh
```

**Build Script Configuration:**

The script supports configuration options for:
- **Architecture**: `arm64-v8a` (default) or `armeabi-v7a`
- **Toolchain**: `aarch64-linux-android-clang` (default) or custom NDK toolchain

Sources: [examples/build-and-deploy-android.sh:1-41]()

### CMake Configuration Details

The CMake build system handles Android-specific configuration through conditional logic:

```mermaid
graph TD
    subgraph "Platform Detection"
        Android["ANDROID CMake variable"]
    end
    
    subgraph "Linker Configuration"
        ExeFlags["CMAKE_EXE_LINKER_FLAGS<br/>-Wl,-z,max-page-size=16384"]
        SharedFlags["CMAKE_SHARED_LINKER_FLAGS<br/>-Wl,-z,max-page-size=16384"]
    end
    
    subgraph "Processor Detection"
        ProcCheck["CMAKE_SYSTEM_PROCESSOR"]
        Aarch64["aarch64"]
        OtherArch["other"]
    end
    
    subgraph "Library Linking"
        Arm64Lib["lib/Android/arm64-v8a/libten_vad.so"]
        ArmV7Lib["lib/Android/armeabi-v7a/libten_vad.so"]
    end
    
    subgraph "Target Configuration"
        Demo["ten_vad_demo target"]
        Include["include/ directory"]
        MainC["examples/main.c"]
    end
    
    Android --> ExeFlags
    Android --> SharedFlags
    Android --> ProcCheck
    
    ProcCheck -->|"STREQUAL aarch64"| Aarch64
    ProcCheck -->|"else"| OtherArch
    
    Aarch64 --> Arm64Lib
    OtherArch --> ArmV7Lib
    
    Arm64Lib --> Demo
    ArmV7Lib --> Demo
    Include --> Demo
    MainC --> Demo
```

**Diagram: CMake Android Configuration Logic**

This diagram illustrates the conditional compilation logic in `examples/CMakeLists.txt` that selects the appropriate library based on the target processor architecture.

Sources: [examples/CMakeLists.txt:13-31]()

### Build System Code Entities

The CMake configuration uses the following key entities:

| CMake Variable | Purpose | Value |
|----------------|---------|-------|
| `ANDROID` | Platform detection flag | Set by Android toolchain |
| `CMAKE_EXE_LINKER_FLAGS` | Executable linker flags | Appends `-Wl,-z,max-page-size=16384` |
| `CMAKE_SHARED_LINKER_FLAGS` | Shared library linker flags | Appends `-Wl,-z,max-page-size=16384` |
| `CMAKE_SYSTEM_PROCESSOR` | Target CPU architecture | `aarch64` or other |

**Target Definition:**

```cmake
add_executable(ten_vad_demo ${ROOT}/examples/main.c)
target_include_directories(ten_vad_demo PRIVATE "${ROOT}/include")
```

**Library Linking Logic:**

```cmake
if(CMAKE_SYSTEM_PROCESSOR STREQUAL "aarch64")
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Android/arm64-v8a/libten_vad.so")
else()
  target_link_libraries(ten_vad_demo "${ROOT}/lib/Android/armeabi-v7a/libten_vad.so")
endif()
```

Sources: [examples/CMakeLists.txt:13-31]()

## Library Path Structure

The prebuilt Android libraries are organized by ABI:

```
lib/Android/
├── arm64-v8a/
│   └── libten_vad.so    (532KB)
└── armeabi-v7a/
    └── libten_vad.so    (373KB)
```

The build system automatically selects the appropriate library based on the target architecture specified in the CMake toolchain configuration.

Sources: [examples/CMakeLists.txt:26-31]()

## Deployment and Execution

After successful compilation, the build script deploys the example to a connected Android device via `adb`:

**Deployment Steps:**

1. **Push Executable**: The `ten_vad_demo` binary is pushed to the device
2. **Push Library**: The appropriate `libten_vad.so` is pushed to the device
3. **Push Test Data**: The sample audio file `s0724-s0730.wav` is pushed
4. **Set Permissions**: Execute permissions are granted to the binary
5. **Execute**: The demo runs on the device via `adb shell`
6. **Retrieve Results**: The `out.txt` output file is pulled from the device

**Runtime Library Path:**

On Android, the `LD_LIBRARY_PATH` environment variable must be configured to include the directory containing `libten_vad.so`, or the library must be placed in a system-standard location.

Sources: [examples/build-and-deploy-android.sh:31-40]()

## Troubleshooting

**Library Not Found:**
If the application fails with "library not found" errors, ensure `LD_LIBRARY_PATH` includes the directory containing `libten_vad.so`:

```bash
LD_LIBRARY_PATH=/data/local/tmp ./ten_vad_demo
```

**16KB Page Alignment Errors:**
If you encounter memory alignment errors on newer Android versions, verify that the linker flags in [examples/CMakeLists.txt:13-16]() are correctly applied.

**ABI Mismatch:**
Ensure the target architecture in the build script matches your device's CPU architecture. Use `adb shell getprop ro.product.cpu.abi` to check the device ABI.

Sources: [examples/build-and-deploy-android.sh:32-37]()

## Integration with Java Applications

For Java-based Android applications, TEN VAD provides JNA bindings that work seamlessly with the native libraries. The Java interface (`TenVad.java`) automatically detects the Android platform and loads the appropriate `libten_vad.so` from the application's native library directory.

Example Java usage in Android applications is demonstrated in [examples/TestTenVad.java:1-184]().

For complete Java API documentation, see [Java API Reference](#4.3). For Java usage examples, see [Java Examples](#5.2).

Sources: [include/TenVad.java:75-102](), [examples/TestTenVad.java:1-184](), [README.md:422-500]()

---

