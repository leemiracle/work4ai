<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/TNN · page 6 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [platforms/android/CMakeLists.txt](platforms/android/CMakeLists.txt)
- [scripts/build_aarch64_linux.sh](scripts/build_aarch64_linux.sh)
- [scripts/build_android.sh](scripts/build_android.sh)
- [scripts/build_armhf_linux.sh](scripts/build_armhf_linux.sh)
- [scripts/build_macos.sh](scripts/build_macos.sh)
- [scripts/build_test.sh](scripts/build_test.sh)
- [test/unit_test/CMakeLists.txt](test/unit_test/CMakeLists.txt)

</details>



This document explains how to build TNN for different platforms and with various configurations. The TNN framework uses CMake as its primary build system and provides platform-specific build scripts for common targets. For information about deployment after building, see [Deployment](#5).

## 1. Overview of TNN Build System

TNN's build system is designed to be flexible and support multiple platforms, hardware acceleration backends, and build configurations. It consists of a centralized CMake configuration with platform-specific scripts that streamline the build process.

```mermaid
graph TD
    subgraph "Build System Components"
        CMakeMain["CMakeLists.txt (Main Configuration)"]
        PlatformScripts["Platform-Specific Scripts (.sh/.bat)"]
        DeviceCMake["Device-Specific CMake Configs"]
        PlatformCMake["Platform-Specific CMake Configs"]
        CI["CI Configuration (.travis.yml)"]
    end

    CMakeMain --> DeviceCMake
    CMakeMain --> PlatformCMake
    PlatformScripts --> CMakeMain
    CI --> PlatformScripts
```

Sources: [CMakeLists.txt:1-507](), [.travis.yml:1-73]()

## 2. Prerequisites

Before building TNN, ensure you have the following prerequisites installed:

| Platform | Required Tools and Dependencies |
|----------|--------------------------------|
| All platforms | CMake 3.11 or higher |
| Android | Android NDK, C++ compiler |
| iOS/macOS | Xcode, Objective-C++ compiler |
| Linux | GCC/Clang compiler |
| Windows | Visual Studio, MSVC compiler |

For hardware acceleration support, additional requirements apply:
- CUDA/TensorRT: NVIDIA CUDA Toolkit, TensorRT
- OpenCL: OpenCL headers and libraries
- OpenVINO: Intel OpenVINO toolkit
- Huawei NPU: Huawei HiAI DDK
- Rockchip NPU: RKNPU DDK

Sources: [scripts/build_macos.sh:19-35]()

## 3. Build Configuration Options

TNN provides numerous build options to customize the build according to your needs. These options are defined in the root CMakeLists.txt file.

### 3.1 Core Options

```mermaid
graph TD
    subgraph "Core Build Options"
        A["TNN_BUILD_SHARED (ON/OFF)"] --> |Controls| B["Build as shared or static library"]
        C["DEBUG (ON/OFF)"] --> |Controls| D["Debug or Release build"]
        E["TNN_SYMBOL_HIDE (ON/OFF)"] --> |Controls| F["Symbol visibility"]
        G["TNN_OPENMP_ENABLE (ON/OFF)"] --> |Controls| H["OpenMP support for multithreading"]
    end
```

Sources: [CMakeLists.txt:22-49]()

### 3.2 Hardware Acceleration Options

TNN supports multiple hardware acceleration backends that can be enabled or disabled during the build:

| Option | Description | Default |
|--------|-------------|---------|
| TNN_CPU_ENABLE | Enable CPU backend | ON |
| TNN_X86_ENABLE | Enable X86 optimizations | OFF |
| TNN_ARM_ENABLE | Enable ARM NEON optimizations | OFF |
| TNN_ARM82_ENABLE | Enable ARMv8.2 optimizations | OFF |
| TNN_METAL_ENABLE | Enable Metal for Apple GPU | OFF |
| TNN_OPENCL_ENABLE | Enable OpenCL for cross-platform GPU | OFF |
| TNN_CUDA_ENABLE | Enable CUDA for NVIDIA GPU | OFF |
| TNN_TENSORRT_ENABLE | Enable TensorRT for NVIDIA GPU | OFF |
| TNN_HUAWEI_NPU_ENABLE | Enable Huawei NPU | OFF |
| TNN_RK_NPU_ENABLE | Enable Rockchip NPU | OFF |
| TNN_APPLE_NPU_ENABLE | Enable Apple Neural Engine | OFF |

Sources: [CMakeLists.txt:22-37]()

### 3.3 Development and Testing Options

```mermaid
graph TD
    subgraph "Development Options"
        Test["TNN_TEST_ENABLE"] --> |Enables| UnitTest["TNN_UNIT_TEST_ENABLE"]
        Profiler["TNN_PROFILER_ENABLE"] --> |Disables| SymbolHide["TNN_SYMBOL_HIDE"]
        ModelCheck["TNN_MODEL_CHECK_ENABLE"] --> |Enables| ModelFloat["TNN_METAL_FLOAT32"]
        Converter["TNN_CONVERTER_ENABLE"] --> |Enables| ONNX2TNN["TNN_ONNX2TNN_ENABLE"]
    end
```

Sources: [CMakeLists.txt:38-57](), [CMakeLists.txt:120-141]()

## 4. Building for Different Platforms

### 4.1 Building for Android

TNN provides a build script for Android that supports both ARM32 and ARM64 architectures. The script handles the entire build process, including version management and packaging.

```mermaid
flowchart TD
    subgraph "Android Build Process"
        Start["Start build_android.sh"]
        SetEnv["Set environment variables and build options"]
        UpdateVersion["Update version information"]
        BuildARM32["Build for ARM32 (armeabi-v7a)"]
        BuildARM64["Build for ARM64 (arm64-v8a)"]
        AddVersionAttr["Add version attributes"]
        Package["Package libraries and headers"]
    end

    Start --> SetEnv
    SetEnv --> UpdateVersion
    UpdateVersion --> BuildARM32
    BuildARM32 --> BuildARM64
    BuildARM64 --> AddVersionAttr
    AddVersionAttr --> Package
```

To build for Android:

1. Set the `ANDROID_NDK` environment variable to your NDK path
2. Run the build script:
   ```bash
   ./scripts/build_android.sh
   ```

Key build options for Android:
- ARM NEON optimization is enabled by default
- OpenCL is enabled by default
- Options for Huawei NPU support

Sources: [scripts/build_android.sh:1-193](), [platforms/android/CMakeLists.txt:1-41]()

### 4.2 Building for Linux (ARM)

TNN supports building for both 32-bit and 64-bit ARM Linux systems through dedicated build scripts.

For ARM64 (aarch64):
```bash
./scripts/build_aarch64_linux.sh
```

For ARM32 (armhf):
```bash
./scripts/build_armhf_linux.sh
```

These scripts configure CMake with appropriate cross-compilation settings and build TNN with ARM optimizations enabled.

Sources: [scripts/build_aarch64_linux.sh:1-36](), [scripts/build_armhf_linux.sh:1-36]()

### 4.3 Building for macOS

The macOS build script focuses on x86 builds with OpenVINO support:

```bash
./scripts/build_macos.sh
```

This script performs the following steps:
1. Checks for CMake version compatibility
2. Clones and builds OpenVINO (if enabled)
3. Configures and builds TNN with x86 optimizations
4. Packages the library and headers

Sources: [scripts/build_macos.sh:1-196]()

### 4.4 Building for Windows

TNN can be built on Windows using:
1. Visual Studio with the provided solution files
2. CMake command-line build
3. The `build_msvc_native.bat` script (used in CI)

Sources: [.travis.yml:43-73]()

## 5. Advanced Build Configurations

### 5.1 Cross-Compilation

TNN supports cross-compilation for various platforms. The key steps are:
1. Set appropriate compiler and toolchain
2. Use CMake's system configuration options
3. Set target architecture and optimization flags

Example for ARM Linux:
```cmake
cmake ${TNN_ROOT_PATH}
    -DCMAKE_SYSTEM_NAME=Linux
    -DCMAKE_C_COMPILER=aarch64-linux-gnu-gcc
    -DCMAKE_CXX_COMPILER=aarch64-linux-gnu-g++
    -DCMAKE_SYSTEM_PROCESSOR=aarch64
    -DTNN_ARM_ENABLE=ON
```

Sources: [scripts/build_aarch64_linux.sh:20-32]()

### 5.2 Building with Custom Hardware Backends

To build TNN with custom hardware acceleration backends:
1. Enable the desired backend option (e.g., `-DTNN_OPENCL_ENABLE=ON`)
2. Ensure backend-specific dependencies are available
3. For NPU backends, ensure the corresponding SDK is properly installed

Example for building with OpenCL:
```cmake
cmake -DTNN_OPENCL_ENABLE=ON
```

Sources: [CMakeLists.txt:349-366]()

### 5.3 Building for Testing and Development

For development builds with testing enabled:
```cmake
cmake -DTNN_TEST_ENABLE=ON -DTNN_UNIT_TEST_ENABLE=ON
```

This will:
1. Enable building of test binaries
2. Enable CPU backend (required for tests)
3. Disable symbol hiding for debugging
4. Configure Google Test integration

Sources: [CMakeLists.txt:121-132](), [test/unit_test/CMakeLists.txt:1-29]()

## 6. Build Artifacts and Deployment

### 6.1 Output Directory Structure

After building, TNN produces the following artifacts:

| Platform | Output Location | Content |
|----------|----------------|---------|
| Android | `release/arm64-v8a/` <br> `release/armeabi-v7a/` | libTNN.so or libTNN.a |
| macOS | `scripts/macos_release/lib/` | libTNN.dylib and dependencies |
| Linux | `build_aarch64_linux/` | libTNN.so or libTNN.a |

All builds include the header files from the `include` directory.

Sources: [scripts/build_android.sh:170-188](), [scripts/build_macos.sh:147-157]()

### 6.2 Linking Considerations

When linking against the TNN library:
- For shared libraries, simply link against libTNN
- For static libraries, use link flags: `-Wl,--whole-archive libTNN.a -Wl,--no-whole-archive`
- Include dependency libraries for hardware backends (OpenCL, CUDA, etc.)

Sources: [platforms/android/CMakeLists.txt:23-28](), [scripts/build_android.sh:191-193]()

## 7. Continuous Integration

TNN uses Travis CI for automated builds across multiple platforms:
- Linux ARM64 and ARM32 builds
- Windows x64 and x86 builds
- Test builds with coverage

The CI configuration ensures that TNN builds correctly across all supported platforms and architectures.

Sources: [.travis.yml:1-73]()

---

