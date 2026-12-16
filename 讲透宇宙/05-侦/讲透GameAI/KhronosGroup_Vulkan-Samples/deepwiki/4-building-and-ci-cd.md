<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 4 Building and CI/CD · fetched 2026-11-12 -->

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-Antora-doc.yml
- .github/workflows/build.yml
- .github/workflows/check.yml
- .gitmodules
- CMakeLists.txt
- app/CMakeLists.txt
- bldsys/cmake/component_helper.cmake
- bldsys/cmake/global_options.cmake
- bldsys/cmake/sample_helper.cmake
- components/core/CMakeLists.txt
- docs/build.adoc
- framework/geometry/frustum.cpp
- samples/extensions/open_gl_interop/CMakeLists.txt
- samples/extensions/open_gl_interop/open_gl_interop.cpp
- samples/extensions/open_gl_interop/open_gl_interop.h
- third_party/CMakeLists.txt

</details>



This page documents the build system and continuous integration/continuous deployment (CI/CD) pipeline used in the Vulkan Samples project. It covers how to build the project across multiple platforms, available CMake configuration options, and the automated testing and deployment processes.

For more detailed information about specific build systems, see [CMake Configuration](#4.1), [Android Build System](#4.2), and [CI/CD Pipeline](#4.3).

## Build System Overview

The Vulkan Samples project uses CMake as its primary build system, supporting Windows, Linux, macOS, iOS, and Android platforms. The build system is designed to handle platform-specific configurations while maintaining a unified approach to building samples through a modular component architecture.

```mermaid
graph TD
    subgraph "Build System Entry Points"
        Root["CMakeLists.txt (Root)"] --> TP["third_party/CMakeLists.txt"]
        Root --> COMP["components/CMakeLists.txt"]
        Root --> FRM["framework/CMakeLists.txt"]
        Root --> SMP["samples/CMakeLists.txt"]
        Root --> APP["app/CMakeLists.txt"]
    end

    subgraph "Core Logic & Helpers"
        Root --> GOPT["global_options.cmake"]
        Root --> SHELP["sample_helper.cmake"]
        Root --> CHELP["component_helper.cmake"]
    end

    subgraph "Code Entity Space"
        CHELP -- "registers" --> VKB_REG["vkb__register_component"]
        SHELP -- "defines" --> ADD_SMP["add_sample"]
        GOPT -- "sets" --> VKB_OPTS["VKB_VALIDATION_LAYERS, VKB_BUILD_SAMPLES, etc."]
    end

    subgraph "Platform Targets"
        APP --> WIN["Windows (MSVC/Ninja)"]
        APP --> LNX["Linux (Unix Makefiles)"]
        APP --> MAC["macOS/iOS (Xcode)"]
        APP --> AND["Android (Gradle/NDK)"]
    end
```

Sources: [CMakeLists.txt:20-155](), [bldsys/cmake/global_options.cmake:116-128](), [bldsys/cmake/component_helper.cmake:25-83](), [bldsys/cmake/sample_helper.cmake:24-52]()

### Key CMake Options

The build system provides numerous configuration options to customize the build, defined primarily in `global_options.cmake`:

| Option | Description | Default |
|--------|-------------|---------|
| `VKB_BUILD_SAMPLES` | Enable building all samples | `ON` |
| `VKB_BUILD_TESTS` | Enable building tests | `OFF` |
| `VKB_VALIDATION_LAYERS` | Enable Vulkan validation layers | `OFF` |
| `VKB_VULKAN_DEBUG` | Enable Vulkan debugging (markers/labels) | `ON` |
| `VKB_WARNINGS_AS_ERRORS` | Treat compiler warnings as errors | `ON` |
| `VKB_PROFILING` | Enable Tracy profiler integration | `OFF` |
| `VKB_WSI_SELECTION` | Select window system (XCB, XLIB, WAYLAND, D2D) | `"XCB"` |
| `VKB_SKIP_SLANG_SHADER_COMPILATION` | Disable Slang shader compilation | `OFF` |

For a deep dive into all available options and shader pipeline configuration, see [CMake Configuration](#4.1).

Sources: [docs/build.adoc:39-115](), [bldsys/cmake/global_options.cmake:116-128]()

## Build Acceleration

The build system automatically detects and integrates with `ccache` or `sccache` to accelerate compilation by caching artifacts. On Windows, it specifically modifies MSVC flags to `/Z7` to ensure compatibility with these caching tools.

```mermaid
graph LR
    subgraph "Acceleration Logic"
        Detect["CMake Tool Detection"] --> SccacheCheck{"SCCACHE_FOUND?"}
        SccacheCheck -- "Yes" --> SetSccache["Set CMAKE_CXX_COMPILER_LAUNCHER"]
        SccacheCheck -- "No" --> CcacheCheck{"CCACHE_FOUND?"}
        CcacheCheck -- "Yes" --> SetCcache["Set CMAKE_CXX_COMPILER_LAUNCHER"]
    end

    subgraph "Compiler Flags"
        MSVC{"Is MSVC?"} -- "Yes" --> Z7["Replace /Zi with /Z7"]
    end

    SetSccache --> MSVC
    SetCcache --> MSVC
```

Sources: [CMakeLists.txt:22-34](), [CMakeLists.txt:116-123](), [.github/workflows/build.yml:35-46]()

## CI/CD Pipeline

The project utilizes GitHub Actions for robust continuous integration. The pipeline is split into build verification and quality assurance checks.

### Build Matrix and Workflows
The `build.yml` workflow executes a comprehensive matrix across Windows, Ubuntu, macOS, iOS, and Android. It includes specialized builds like "Direct To Display" (D2D) for Linux environments without a window manager.

*   **Standard Builds**: Windows (MSVC/Ninja), Ubuntu (GCC/Clang), macOS (Clang).
*   **Mobile Builds**: Android (Gradle/NDK), iOS (Xcode/MoltenVK).
*   **Documentation**: Antora-based documentation generation.

Sources: [.github/workflows/build.yml:14-130](), [.github/workflows/build.yml:131-199](), [.github/workflows/build-Antora-doc.yml:1-117]()

### Quality Assurance
The `check.yml` workflow enforces project standards before code is merged:

*   **Clang Format/Tidy**: Enforces consistent style and performs static analysis.
*   **Snake Case Check**: Verifies that naming conventions adhere to the project's `snake_case` requirement.
*   **Copyright Headers**: Ensures the Apache-2.0 license header is present.
*   **Doxygen**: Validates that documentation syntax is correct.

For details on the CI configuration and quality tools, see [CI/CD Pipeline](#4.3).

Sources: [.github/workflows/check.yml:34-105](), [docs/build.adoc:116-128]()

## Platform-Specific Build Systems

### Desktop (Windows, Linux, macOS)
Desktop builds rely on standard CMake workflows. Windows users typically generate Visual Studio solutions, while Linux and macOS users use Ninja or Unix Makefiles. The build system handles finding the Vulkan SDK and shader compilers (`glslc`, `dxc`, `slangc`) automatically.

Sources: [CMakeLists.txt:44-103](), [docs/build.adoc:159-296]()

### Android Build System
Android integration is complex, involving a Python generation script (`scripts/generate.py`) that triggers CMake to create a Gradle-compatible project structure. It handles asset syncing via `adb` and integrates the Vulkan Validation Layers (VVL) into the APK.

For detailed Android instructions, see [Android Build System](#4.2).

Sources: [docs/build.adoc:348-459](), [.github/workflows/build.yml:154-159](), [app/CMakeLists.txt:63-84]()

### iOS and MoltenVK
On Apple platforms, the build system can be configured to use MoltenVK standalone or through the Vulkan SDK. It manages Xcode schemes and environment variables like `DYLD_LIBRARY_PATH` to ensure proper library loading.

Sources: [bldsys/cmake/global_options.cmake:34-111](), [app/CMakeLists.txt:104-165]()

## Adding New Samples

The framework provides a `sample_helper.cmake` module that simplifies adding new samples. The `add_sample` and `add_sample_with_tags` functions automate target creation, shader compilation, and registration with the main application.

```mermaid
graph TD
    User["Developer"] -- "calls" --> AS["add_sample()"]
    AS -- "calls" --> ASWT["add_sample_with_tags()"]
    ASWT -- "calls" --> AP["add_project()"]
    AP -- "creates" --> LIB["add_library(... OBJECT ...)"]
    AP -- "links" --> FR["target_link_libraries(... framework ...)"]
```

Sources: [bldsys/cmake/sample_helper.cmake:24-52](), [bldsys/cmake/sample_helper.cmake:54-116](), [bldsys/cmake/sample_helper.cmake:118-161]()

---

