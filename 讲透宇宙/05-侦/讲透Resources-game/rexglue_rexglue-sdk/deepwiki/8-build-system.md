<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 8 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



This page documents the ReXGlue SDK build system, including CMake configuration, compiler requirements, build options, and platform-specific settings. For information about installing the SDK and integrating it into consumer projects, see [CMake Package Export & Installation](#8.2). For details about third-party dependencies, see [Third-Party Dependencies](#8.3).

---

## Build Requirements

The ReXGlue SDK enforces strict build requirements to ensure consistent behavior and leverage modern C++ features:

| Requirement | Value | Rationale |
|------------|-------|-----------|
| **Compiler** | Clang 18+ / AppleClang 16+ | Required for C++23 support and consistent codegen behavior |
| **C++ Standard** | C++23 | Uses `std::expected`, deducing `this`, and enhanced template features |
| **Architecture** | 64-bit only | Supports x86_64 and ARM64; guest code execution assumes 64-bit host |
| **Platforms** | Windows, Linux, macOS | Graphics backends tied to platform (D3D12/Vulkan) |
| **CMake** | 3.25+ | Modern target export and package config generation |

The compiler restriction is enforced at configure time [CMakeLists.txt:82-95]():

```cmake
if(NOT CMAKE_CXX_COMPILER_ID MATCHES "^(Apple)?Clang$")
    message(FATAL_ERROR "ReXGlue requires the Clang compiler (LLVM Clang or AppleClang). Please set CMAKE_CXX_COMPILER to clang++")
endif()

if(CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
    if(CMAKE_CXX_COMPILER_VERSION VERSION_LESS "18.0")
        message(FATAL_ERROR "ReXGlue requires Clang 18 or newer (found ${CMAKE_CXX_COMPILER_VERSION})")
    endif()
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "AppleClang")
    if(CMAKE_CXX_COMPILER_VERSION VERSION_LESS "16.0")
        message(FATAL_ERROR "ReXGlue requires AppleClang 16 or newer / Xcode 16+ for C++23 support (found ${CMAKE_CXX_COMPILER_VERSION})")
    endif()
endif()
```

**Sources:** [CMakeLists.txt:82-95](), [CMakeLists.txt:98-105]()

---

## CMake Project Structure

The root `CMakeLists.txt` orchestrates the entire build through a hierarchical structure:

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(project root)"]
    Thirdparty["thirdparty/CMakeLists.txt"]
    Core["src/core/CMakeLists.txt"]
    
    Install["cmake/rexglue_install.cmake"]
    Helpers["cmake/rexglue_helpers.cmake"]
    VulkanStack["cmake/rexglue_vulkan_stack.cmake"]
    
    Root --> Thirdparty
    Root --> Core
    Root --> Install
    Root --> Helpers
    Thirdparty --> VulkanStack
    
    Thirdparty -.->|"provides"| Core
    Core -.->|"defines"| rexcore["rex::core"]
```

**Configuration Order:**
1. **Build options** - Feature flags and backend selection [CMakeLists.txt:21-53]()
2. **Platform detection** - Set `REX_PLATFORM` (e.g., `win-amd64`, `linux-arm64`, `mac-arm64`) [CMakeLists.txt:143-178]()
3. **Compiler settings** - C++23 standard and global optimization flags [CMakeLists.txt:102-140]()
4. **Third-party libraries** - All vendored dependencies and submodule verification [thirdparty/CMakeLists.txt:33-74]()
5. **SDK libraries** - Core utilities (`rexcore`) and subsystem components [src/core/CMakeLists.txt:4-24]()
6. **Install/export rules** - SDK packaging and CMake package registry integration [cmake/rexglue_install.cmake:182-206]()

**Sources:** [CMakeLists.txt:1-179](), [thirdparty/CMakeLists.txt:1-182](), [src/core/CMakeLists.txt:1-137]()

---

## Build Options

The build system exposes several CMake cache variables to control optional features:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `REXGLUE_BUILD_TESTS` | BOOL | OFF | Build PPC instruction and unit tests |
| `REXGLUE_ENABLE_SANITIZERS` | BOOL | OFF | Enable UndefinedBehaviorSanitizer |
| `REXGLUE_ENABLE_FIDELITYFX` | BOOL | OFF | Enable AMD FidelityFX integration (experimental) |
| `REXGLUE_ENABLE_TRACY` | BOOL | ON | Enable Tracy profiler integration |
| `REXGLUE_ENABLE_PERF_COUNTERS`| BOOL | ON | Enable lightweight perf counter registry |
| `REXGLUE_USE_D3D12` | BOOL | ON (Win), OFF (Other) | Enable D3D12 graphics backend |
| `REXGLUE_USE_VULKAN` | BOOL | ON (Linux/macOS) | Enable Vulkan graphics backend |

**Profiling Defines:** If `REXGLUE_ENABLE_TRACY` or `REXGLUE_ENABLE_PERF_COUNTERS` are enabled, the corresponding `REXGLUE_ENABLE_PROFILING` and `REXGLUE_ENABLE_PERF_COUNTERS` defines are propagated to all non-Release builds [CMakeLists.txt:27-32]().

**Sources:** [CMakeLists.txt:21-53]()

---

## Platform-Specific Configuration

### Windows (D3D12/Vulkan)

**Windows-specific settings:**
- Platform macro: `REX_PLATFORM_WINDOWS=1` [CMakeLists.txt:160]()
- Graphics backend: D3D12 by default [CMakeLists.txt:38]()
- Core implementations: `atomic_win.cpp`, `memory_win.cpp`, `threading_win.cpp`, `fiber_win32.cpp` [src/core/CMakeLists.txt:36-54]()
- DLL Staging: The `rexglue_configure_target` helper handles `POST_BUILD` copying of `TARGET_RUNTIME_DLLS` to the output directory [cmake/rexglue_helpers.cmake:107-111]().

### Linux (Vulkan)

**Linux-specific settings:**
- Platform macro: `REX_PLATFORM_LINUX=1` [CMakeLists.txt:169]()
- Graphics backend: Vulkan by default [CMakeLists.txt:42]()
- Core implementations: `atomic_posix.cpp`, `memory_posix.cpp`, `threading_posix.cpp`, `fiber_posix.cpp` [src/core/CMakeLists.txt:59-76]()
- Large code model: `-mcmodel=large` for linking with large recompiled executables (35MB+) on x86_64 [CMakeLists.txt:123]().
- RPATH configuration: Self-contained binaries resolving shared libs via `$ORIGIN` [CMakeLists.txt:66-71]().

### macOS (Vulkan/MoltenVK)

**macOS-specific settings:**
- Platform macro: `REX_PLATFORM_MAC=1` [CMakeLists.txt:178]()
- Core requirements: AppleClang 16+ for C++23 [CMakeLists.txt:91-95]().
- Vulkan Support: Relies on MoltenVK. The build system includes a helper `_rexglue_stage_macos_vulkan_runtime` to stage `libvulkan.1.dylib` and `libMoltenVK.dylib` alongside the host application [cmake/rexglue_helpers.cmake:11-39]().
- RPATH configuration: Uses `@loader_path` and `@executable_path` for self-contained distribution [CMakeLists.txt:75-80](), [cmake/rexglue_helpers.cmake:96-100]().

**Sources:** [CMakeLists.txt:57-179](), [src/core/CMakeLists.txt:27-77](), [cmake/rexglue_helpers.cmake:11-128]()

---

## Compiler Flags and Standards

### Global Compile Options

**Compiler flags applied globally** [CMakeLists.txt:131-140]():

| Flag | Purpose |
|------|---------|
| `-fno-strict-aliasing` | Prevent aliasing optimizations that break type punning |
| `-ffp-model=strict` | Strict IEEE 754 floating point (matches Xbox 360 behavior) |
| `-fno-char8_t` | Disable C++20 `char8_t` type for compatibility |
| `-g -O0` | Debug symbols and no optimization (Debug configuration) |
| `-O3 -DNDEBUG` | Maximum optimization and disable assertions (Release configuration) |

**Architecture Flags:** The system applies specific SIMD and code model flags based on the target architecture, such as `-msse4.1` for x86_64 and `-march=armv8-a` for ARM64 [cmake/rexglue_helpers.cmake:51-62]().

**Sources:** [CMakeLists.txt:102-140](), [cmake/rexglue_helpers.cmake:47-63]()

---

## SDK Target Structure

The SDK builds into multiple static/object libraries with clear dependency relationships:

```mermaid
graph TB
    subgraph "SDK Libraries (rex:: namespace)"
        rexcore["rexcore<br/>(rex::core)"]
        rexruntime["rexruntime<br/>(rex::runtime)"]
        rexcodegen["rexcodegen<br/>(rex::codegen)"]
    end
    
    subgraph "Third-Party (vendored)"
        fmt["fmt::fmt"]
        spdlog["spdlog::spdlog"]
        simde["simde"]
        tomlpp["tomlplusplus"]
        o1heap["o1heap"]
    end
    
    rexruntime --> rexcore
    rexcore --> fmt
    rexcore --> spdlog
    rexcore --> simde
    rexcore --> tomlpp
    rexruntime --> o1heap
```

### Library Export Names

Each SDK library is installed with an export name under the `rex::` namespace [cmake/rexglue_install.cmake:4-10]():

| Target | Export Name | Purpose |
|--------|-------------|---------|
| `rexcore` | `rex::core` | Foundation types, logging, threading [src/core/CMakeLists.txt:4-24]() |
| `rexruntime` | `rex::runtime` | Core emulation, Kernel, and VFS management [cmake/rexglue_install.cmake:9]() |
| `rexcodegen` | `rex::codegen` | Static recompilation pipeline [cmake/rexglue_install.cmake:10]() |

**Sources:** [cmake/rexglue_install.cmake:4-10](), [src/core/CMakeLists.txt:4-25]()

---

## CMake Presets

The SDK provides `CMakePresets.json` to standardize build configurations across different developer environments.

| Preset Name | Platform | Architecture | Generator |
|-------------|----------|--------------|-----------|
| `win-amd64` | Windows | x86_64 | Ninja Multi-Config |
| `win-arm64` | Windows | ARM64 | Ninja Multi-Config |
| `linux-amd64`| Linux | x86_64 | Ninja Multi-Config |
| `linux-arm64`| Linux | ARM64 | Ninja Multi-Config |
| `mac-amd64`  | macOS | x86_64 | Ninja Multi-Config |
| `mac-arm64`  | macOS | ARM64 | Ninja Multi-Config |

These presets define standard binary and install directories, such as `${sourceDir}/out/build/${presetName}` [CMakePresets.json:13]().

**Sources:** [CMakePresets.json:8-142]()

---

