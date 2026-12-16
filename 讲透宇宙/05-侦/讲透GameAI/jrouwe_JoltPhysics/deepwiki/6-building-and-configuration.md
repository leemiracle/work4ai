<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 6 Building and Configuration · fetched 2026-11-12 -->

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/determinism_check.yml
- .github/workflows/doxygen.yml
- .github/workflows/sonar-cloud.yml
- Build/CMakeLists.txt
- Docs/APIChanges.md
- Docs/ReleaseNotes.md
- Jolt/Core/Core.h
- Jolt/Jolt.cmake
- UnitTests/UnitTests.cmake
- sonar-project.properties

</details>



This document covers the build system, configuration options, and platform support for Jolt Physics. It explains how to configure the CMake build, select feature flags, target specific platforms and instruction sets, and understand the CI/CD validation infrastructure.

For practical build instructions on specific platforms, see the detailed guide at [Build/README.md:1-247](). For information about integrating Jolt into your application, see [Setup and Initialization](#4.1).

---

## Build System Overview

Jolt Physics uses CMake as its build system, with the main configuration file located at [Build/CMakeLists.txt:1-476](). The build system supports multiple platforms, compilers, and architectures, with extensive configuration options to tailor the library to specific use cases.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Build_Configuration_Entry"
        CMakeLists["CMakeLists.txt<br/>Build/CMakeLists.txt"]
        JoltCMake["Jolt.cmake<br/>Jolt/Jolt.cmake"]
        Options["CMake Options<br/>-DDOUBLE_PRECISION, etc."]
    end
    
    subgraph "Preprocessor_Configuration"
        CoreH["Core.h<br/>Version & Feature Detection"]
        VersionID["JPH_VERSION_ID<br/>Major.Minor.Patch + 11 bits"]
        Defines["Preprocessor Defines<br/>JPH_DOUBLE_PRECISION<br/>JPH_USE_SSE4_1, etc."]
    end
    
    subgraph "Compilation_Units"
        PhysicsSrc["Physics Source Files<br/>~500 .cpp files"]
        TestSrc["Test Applications<br/>UnitTests, Samples, etc."]
    end
    
    subgraph "Library_Output"
        StaticLib["Static Library<br/>libJolt.a / Jolt.lib"]
        SharedLib["Shared Library<br/>libJolt.so / Jolt.dll"]
    end
    
    subgraph "Optional_Compute_Shaders"
        HLSL["HLSL Shaders<br/>Jolt/Compute/*.hlsl"]
        DX12Bin["DirectX 12<br/>dxc / fxc"]
        VulkanBin["Vulkan SPIR-V<br/>dxc + spirv-cross"]
        MetalBin["Metal<br/>spirv-cross + xcrun"]
    end
    
    CMakeLists --> JoltCMake
    Options --> CMakeLists
    CMakeLists --> CoreH
    CoreH --> VersionID
    CoreH --> Defines
    JoltCMake --> PhysicsSrc
    CMakeLists --> TestSrc
    
    PhysicsSrc --> StaticLib
    PhysicsSrc --> SharedLib
    
    CMakeLists --> HLSL
    HLSL --> DX12Bin
    HLSL --> VulkanBin
    HLSL --> MetalBin
    
    DX12Bin -.embedded.-> StaticLib
    VulkanBin -.embedded.-> StaticLib
    MetalBin -.embedded.-> StaticLib
```

Sources: [Build/CMakeLists.txt:1-476](), [Jolt/Jolt.cmake:1-633](), [Jolt/Core/Core.h:1-71]()

---

## Feature Flags and Configuration Options

The build system exposes numerous CMake options to control library features, optimizations, and behavior. These options are defined in [Build/CMakeLists.txt:5-131]() and control preprocessor definitions in [Jolt/Core/Core.h:13-68]().

### Core Configuration Options

| CMake Option | Default | Description | Define |
|--------------|---------|-------------|--------|
| `USE_ASSERTS` | `OFF` | Enable runtime assertions (on by default in Debug) | `JPH_ENABLE_ASSERTS` |
| `DOUBLE_PRECISION` | `OFF` | Use doubles for positions instead of floats | `JPH_DOUBLE_PRECISION` |
| `CROSS_PLATFORM_DETERMINISTIC` | `OFF` | Enable cross-platform deterministic behavior | `JPH_CROSS_PLATFORM_DETERMINISTIC` |
| `FLOATING_POINT_EXCEPTIONS_ENABLED` | `ON` | Enable FP exceptions for debugging (MSVC only) | `JPH_FLOATING_POINT_EXCEPTIONS_ENABLED` |
| `JPH_BUILD_SHARED_LIBS` | `OFF` | Build as shared library instead of static | `JPH_BUILD_SHARED_LIBS` |
| `INTERPROCEDURAL_OPTIMIZATION` | `ON` | Enable link-time optimizations | - |

Sources: [Build/CMakeLists.txt:5-40](), [Docs/ReleaseNotes.md:22]()

### Debug and Profiling Options

| CMake Option | Default | Description | Define |
|--------------|---------|-------------|--------|
| `GENERATE_DEBUG_SYMBOLS` | `ON` | Generate debug symbols | - |
| `JPH_DEBUG_SYMBOL_FORMAT` | `""` | Symbol format (e.g., `source-map` for WASM) | - |
| `DEBUG_RENDERER_IN_DEBUG_AND_RELEASE` | `ON` | Enable debug renderer in non-Distribution builds | `JPH_DEBUG_RENDERER` |
| `DEBUG_RENDERER_IN_DISTRIBUTION` | `OFF` | Enable debug renderer in all builds | `JPH_DEBUG_RENDERER` |
| `PROFILER_IN_DEBUG_AND_RELEASE` | `ON` | Enable profiler in non-Distribution builds | `JPH_PROFILE_ENABLED` |
| `PROFILER_IN_DISTRIBUTION` | `OFF` | Enable profiler in all builds | `JPH_PROFILE_ENABLED` |
| `JPH_USE_EXTERNAL_PROFILE` | `OFF` | Forward profiling to external system | `JPH_EXTERNAL_PROFILE` |

Sources: [Build/CMakeLists.txt:11-101]()

### Memory and Data Structure Options

| CMake Option | Default | Description | Define |
|--------------|---------|-------------|--------|
| `DISABLE_CUSTOM_ALLOCATOR` | `OFF` | Force use of malloc/free | `JPH_DISABLE_CUSTOM_ALLOCATOR` |
| `USE_STD_VECTOR` | `OFF` | Use std::vector instead of Array class | `JPH_USE_STD_VECTOR` |
| `ENABLE_OBJECT_STREAM` | `ON` | Compile ObjectStream serialization | `JPH_OBJECT_STREAM` |
| `OBJECT_LAYER_BITS` | `16` | Number of bits in ObjectLayer (16 or 32) | `JPH_OBJECT_LAYER_BITS` |

Sources: [Build/CMakeLists.txt:50-110]()

### Compute Shader Options

The v5.6.0 release introduced cross-platform GPU compute shader support. These can be toggled via CMake flags at [Build/CMakeLists.txt:121-131]().

| CMake Option | Default | Description |
|--------------|---------|-------------|
| `JPH_USE_DX12` | `ON` | Build DirectX 12 compute support |
| `JPH_USE_VK` | `ON` | Build Vulkan compute support |
| `JPH_USE_MTL` | `ON` | Build Metal compute support |
| `JPH_USE_CPU_COMPUTE`| `ON` | Build CPU fallback for compute shaders |

Sources: [Docs/ReleaseNotes.md:9](), [Build/CMakeLists.txt:121-131]()

---

## Version and Feature Encoding

Jolt encodes its version and compilation features into a single 64-bit identifier `JPH_VERSION_ID` defined at [Jolt/Core/Core.h:71](). This identifier is used to detect mismatches between the compiled library and client code.

**Version ID Structure**

```mermaid
graph LR
    subgraph "JPH_VERSION_ID_Bit_Layout"
        Bits63_24["Bits 63-24<br/>11 Feature Bits"]
        Bits23_16["Bits 23-16<br/>Major Version"]
        Bits15_8["Bits 15-8<br/>Minor Version"]
        Bits7_0["Bits 7-0<br/>Patch Version"]
    end
    
    Bits63_24 --> Features
    Bits23_16 --> Version
    Bits15_8 --> Version
    Bits7_0 --> Version
    
    subgraph Features["Feature_Flags_(11_bits)"]
        F1["Bit 1: DOUBLE_PRECISION"]
        F2["Bit 2: CROSS_PLATFORM_DETERMINISTIC"]
        F3["Bit 3: FLOATING_POINT_EXCEPTIONS"]
        F4["Bit 4: PROFILE_ENABLED"]
        F5["Bit 5: EXTERNAL_PROFILE"]
        F6["Bit 6: DEBUG_RENDERER"]
        F7["Bit 7: DISABLE_TEMP_ALLOCATOR"]
        F8["Bit 8: DISABLE_CUSTOM_ALLOCATOR"]
        F9["Bit 9: OBJECT_LAYER_BITS=32"]
        F10["Bit 10: ENABLE_ASSERTS"]
        F11["Bit 11: OBJECT_STREAM"]
    end
    
    subgraph Version["Version_Numbers"]
        Major["JPH_VERSION_MAJOR<br/>Currently: 5"]
        Minor["JPH_VERSION_MINOR<br/>Currently: 6"]
        Patch["JPH_VERSION_PATCH<br/>Currently: 1"]
    end
```

Sources: [Jolt/Core/Core.h:7-71]()

---

## Platform and Compiler Support

Jolt Physics supports a wide range of platforms, compilers, and CPU architectures. Platform detection occurs at [Jolt/Core/Core.h:73-118]().

**Supported Platform Matrix**

```mermaid
graph TB
    subgraph Platforms["Platforms"]
        Windows["Windows 10+<br/>JPH_PLATFORM_WINDOWS"]
        Linux["Linux<br/>JPH_PLATFORM_LINUX"]
        macOS["macOS<br/>JPH_PLATFORM_MACOS"]
        iOS["iOS<br/>JPH_PLATFORM_IOS"]
        Android["Android<br/>JPH_PLATFORM_ANDROID"]
        BSD["BSD Variants<br/>JPH_PLATFORM_BSD"]
        WASM["WebAssembly<br/>JPH_PLATFORM_WASM"]
    end
    
    subgraph Compilers["Compilers"]
        MSVC["MSVC<br/>JPH_COMPILER_MSVC"]
        Clang["Clang<br/>JPH_COMPILER_CLANG"]
        GCC["GCC<br/>JPH_COMPILER_GCC"]
        MinGW["MinGW<br/>JPH_COMPILER_MINGW"]
    end
    
    subgraph Architectures["CPU_Architectures"]
        X86["x86/x64<br/>JPH_CPU_X86"]
        ARM["ARM 32/64<br/>JPH_CPU_ARM"]
        RISCV["RISC-V<br/>JPH_CPU_RISCV"]
        PPC["PowerPC<br/>JPH_CPU_PPC"]
        LA["LoongArch<br/>JPH_CPU_LOONGARCH"]
        WASM_ARCH["WebAssembly<br/>JPH_CPU_WASM"]
    end
    
    Windows --> MSVC
    Linux --> Clang
    macOS --> Clang
    Android --> Clang
    WASM --> Clang
    
    MSVC --> X86
    Clang --> X86
    Clang --> ARM
    Clang --> RISCV
    GCC --> LA
    GCC --> PPC
```

### CPU Architecture and SIMD

Jolt detects enabled instruction sets at [Jolt/Core/Core.h:119-246]():

- **x86/x64**: Supports SSE2 through AVX-512.
- **ARM**: Supports NEON on 32-bit and 64-bit.
- **RISC-V**: Supports RVV (RISC-V Vector) extension [Jolt/Core/Core.h:201]().
- **WASM**: Supports WASM SIMD (emulated via SSE defines) [Jolt/Core/Core.h:213-217]().

Sources: [Jolt/Core/Core.h:73-246](), [Docs/ReleaseNotes.md:21]()

---

## CI/CD and Validation Infrastructure

Jolt uses GitHub Actions for continuous integration across multiple platforms and configurations.

### Key Workflows

- **build.yml**: Executes matrix builds for Linux, Windows, macOS, Android, iOS, and WASM [.github/workflows/build.yml:1-21]().
- **determinism_check.yml**: Ensures cross-platform hash validation. It compares simulation hashes across architectures like x64, ARM64, RISC-V, and WASM [.github/workflows/determinism_check.yml:1-22]().
- **sonar-cloud.yml**: Performs static analysis and code coverage reporting using SonarCloud [.github/workflows/sonar-cloud.yml:1-15]().
- **doxygen.yml**: Automatically builds and deploys API documentation [.github/workflows/doxygen.yml:1-7]().

### Determinism Validation

The `determinism_check.yml` workflow validates simulation hashes for scenarios like `ConvexVsMesh`, `Pyramid`, and `Ragdoll` against hardcoded values to ensure identical behavior across different compilers and CPUs [.github/workflows/determinism_check.yml:4-13]().

---

## Detailed Build Configuration

For deep technical details on specific configuration areas, refer to the child pages:

- **[Build System and Feature Flags](#6.1)**: Details on CMake structure, all feature flags, and `Core.h` preprocessor macros.
- **[Platform Support and CI/CD](#6.2)**: Comprehensive list of supported compilers, platform detection logic, and GitHub Actions workflow details.

---

