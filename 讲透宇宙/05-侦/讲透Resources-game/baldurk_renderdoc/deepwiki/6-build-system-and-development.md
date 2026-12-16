<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 6 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/install-vs-components.py](.github/workflows/install-vs-components.py)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/CONTRIBUTING/Preparing-Commits.md](docs/CONTRIBUTING/Preparing-Commits.md)
- [qrenderdoc/CMakeLists.txt](qrenderdoc/CMakeLists.txt)
- [qrenderdoc/Code/pyrenderdoc/CMakeLists.txt](qrenderdoc/Code/pyrenderdoc/CMakeLists.txt)
- [renderdoc/CMakeLists.txt](renderdoc/CMakeLists.txt)
- [renderdoc/api/replay/apidefs.h](renderdoc/api/replay/apidefs.h)
- [renderdoc/common/globalconfig.h](renderdoc/common/globalconfig.h)
- [renderdoc/data/embedded_files.h](renderdoc/data/embedded_files.h)
- [renderdoc/data/glsl/pixelhistory_mscopy.comp](renderdoc/data/glsl/pixelhistory_mscopy.comp)
- [renderdoc/data/glsl/pixelhistory_mscopy_depth.comp](renderdoc/data/glsl/pixelhistory_mscopy_depth.comp)
- [renderdoc/data/glsl/pixelhistory_primid.frag](renderdoc/data/glsl/pixelhistory_primid.frag)
- [renderdoc/data/renderdoc.rc](renderdoc/data/renderdoc.rc)
- [renderdoc/data/resource.h](renderdoc/data/resource.h)
- [renderdoc/driver/gl/gl_pixelhistory.cpp](renderdoc/driver/gl/gl_pixelhistory.cpp)
- [renderdoc/driver/ihv/nv/official/PerfSDK/redist/include/linux-desktop-x64/nvperf_host_impl.h](renderdoc/driver/ihv/nv/official/PerfSDK/redist/include/linux-desktop-x64/nvperf_host_impl.h)
- [renderdoc/driver/shaders/spirv/CMakeLists.txt](renderdoc/driver/shaders/spirv/CMakeLists.txt)
- [renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj](renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj)
- [renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj.filters](renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj.filters)
- [renderdoc/driver/vulkan/vk_shader_cache.cpp](renderdoc/driver/vulkan/vk_shader_cache.cpp)
- [renderdoc/driver/vulkan/vk_shader_cache.h](renderdoc/driver/vulkan/vk_shader_cache.h)
- [renderdoc/renderdoc.vcxproj](renderdoc/renderdoc.vcxproj)
- [renderdoc/renderdoc.vcxproj.filters](renderdoc/renderdoc.vcxproj.filters)
- [renderdoccmd/CMakeLists.txt](renderdoccmd/CMakeLists.txt)
- [util/LINUX_DIST_README](util/LINUX_DIST_README)
- [util/buildscripts/build.sh](util/buildscripts/build.sh)
- [util/buildscripts/scripts/compile.sh](util/buildscripts/scripts/compile.sh)
- [util/buildscripts/scripts/compile_docker.sh](util/buildscripts/scripts/compile_docker.sh)
- [util/buildscripts/scripts/compile_linux.sh](util/buildscripts/scripts/compile_linux.sh)
- [util/buildscripts/scripts/compile_win32.sh](util/buildscripts/scripts/compile_win32.sh)
- [util/buildscripts/scripts/docker/prepare.sh](util/buildscripts/scripts/docker/prepare.sh)
- [util/buildscripts/scripts/make_package.sh](util/buildscripts/scripts/make_package.sh)
- [util/buildscripts/scripts/make_package_linux.sh](util/buildscripts/scripts/make_package_linux.sh)
- [util/buildscripts/scripts/make_package_win32.sh](util/buildscripts/scripts/make_package_win32.sh)
- [util/buildscripts/scripts/prepare_symbols.sh](util/buildscripts/scripts/prepare_symbols.sh)
- [util/buildscripts/scripts/sign.sh](util/buildscripts/scripts/sign.sh)
- [util/buildscripts/scripts/sign_files.sh](util/buildscripts/scripts/sign_files.sh)
- [util/clang_format_all.sh](util/clang_format_all.sh)
- [util/clangformat/README.md](util/clangformat/README.md)
- [util/clangformat/build.sh](util/clangformat/build.sh)
- [util/clangformat/clang-format-15.0](util/clangformat/clang-format-15.0)
- [util/clangformat/clang-format-15.0.exe](util/clangformat/clang-format-15.0.exe)

</details>



This page documents RenderDoc's build system, project organization, and development/testing infrastructure. It covers how the build system is structured, how different components map to code entities, and how to build and test RenderDoc across supported platforms.

## Build System Overview

RenderDoc uses a cross-platform build system with the following features:

- CMake-based build system for all major platforms (Windows, Linux, macOS, Android).
- Visual Studio project files for native Windows development [renderdoc/renderdoc.vcxproj:1-27]().
- Platform-specific configuration and source selection.
- Modular build targets for core, UI, CLI, and test/demo applications.

### Diagram: Build System to Code Entities Mapping

```mermaid
flowchart TD
    subgraph "BuildSystems"
        CMAKE["CMakeLists.txt"]
        VS["renderdoc.sln / .vcxproj"]
    end

    subgraph "CodeEntities"
        RENDERDOC_LIB["renderdoc.dll / .so (Core library)"]
        QRENDERDOC_EXE["qrenderdoc (Qt UI executable)"]
        RENDERDOCCMD_EXE["renderdoccmd (CLI tool)"]
    end

    CMAKE -- "add_library(renderdoc ...)" --> RENDERDOC_LIB
    CMAKE -- "add_executable(renderdoccmd ...)" --> RENDERDOCCMD_EXE
    
    VS -- "Project: renderdoc" --> RENDERDOC_LIB
    VS -- "Project: qrenderdoc" --> QRENDERDOC_EXE
    VS -- "Project: renderdoccmd" --> RENDERDOCCMD_EXE
```

Sources: [CMakeLists.txt:1-112](), [renderdoc/CMakeLists.txt:1-100](), [renderdoc/renderdoc.vcxproj:21-34](), [renderdoccmd/CMakeLists.txt:73-87]()

## Main Components and Code Structure

RenderDoc is organized into several main components, each with a corresponding build target and code location.

| Component         | Build Target      | Code Location(s)                | Description                                 |
|-------------------|------------------|---------------------------------|---------------------------------------------|
| Core Library      | `renderdoc`      | `renderdoc/`                    | Capture and replay core functionality [renderdoc/CMakeLists.txt:101-248]() |
| Qt GUI            | `qrenderdoc`     | `qrenderdoc/`                   | Qt-based graphical user interface [qrenderdoc/CMakeLists.txt:17-35]() |
| Command-line Tool | `renderdoccmd`   | `renderdoccmd/`                 | CLI tool for capture, replay, and server [renderdoccmd/CMakeLists.txt:1-5]() |
| SPIR-V Processor  | `rdoc_spirv`     | `renderdoc/driver/shaders/spirv/` | SPIR-V parsing and editing library [renderdoc/driver/shaders/spirv/CMakeLists.txt:155-157]() |

Sources: [renderdoc/CMakeLists.txt:101-248](), [qrenderdoc/CMakeLists.txt:1-35](), [renderdoccmd/CMakeLists.txt:1-5](), [renderdoc/driver/shaders/spirv/CMakeLists.txt:155-157]()

## CMake Build System

CMake is the primary build system, supporting Windows, Linux, macOS, and Android. It handles versioning via git hashes [CMakeLists.txt:159-164]() and manages complex platform-specific dependencies.

### Build Configuration Options

CMake options control which APIs, components, and features are enabled.

#### Diagram: CMake Options and Code Entities

```mermaid
graph TD
    "ENABLE_VULKAN"["ENABLE_VULKAN"] --> "renderdoc/driver/vulkan/"
    "ENABLE_GL"["ENABLE_GL"] --> "renderdoc/driver/gl/"
    "ENABLE_METAL"["ENABLE_METAL"] --> "renderdoc/driver/metal/"
    "ENABLE_QRENDERDOC"["ENABLE_QRENDERDOC"] --> "qrenderdoc/"
    "BUILD_ANDROID"["BUILD_ANDROID"] --> "renderdoc/android/"
    "INTERNAL_SELF_CAPTURE"["INTERNAL_SELF_CAPTURE"] --> "RDOC_SELFCAPTURE_LIMITEDAPI"
```

Sources: [CMakeLists.txt:21-89](), [CMakeLists.txt:110-116](), [renderdoc/CMakeLists.txt:36-44](), [qrenderdoc/CMakeLists.txt:76-90]()

For details, see [CMake Build Configuration](#6.1).

## Windows Development with Visual Studio

On Windows, RenderDoc provides a `renderdoc.sln` solution [renderdoccmd/CMakeLists.txt:207](). The core library is defined in `renderdoc.vcxproj` [renderdoc/renderdoc.vcxproj:23](), which includes configurations for `Development` and `Release` [renderdoc/renderdoc.vcxproj:4-20]().

### Visual Studio Configuration
- **Configurations**: `Development` (Debug) and `Release` [renderdoc/renderdoc.vcxproj:4-20]().
- **Platforms**: `Win32` (x86) and `x64` [renderdoc/renderdoc.vcxproj:50-54]().
- **Resources**: Windows `.rc` files handle versioning and embedded shader resources [renderdoc/data/renderdoc.rc:69-94]().

Sources: [renderdoc/renderdoc.vcxproj:1-105](), [renderdoc/data/renderdoc.rc:1-122]()

## CI/CD and Automation

RenderDoc uses GitHub Actions for continuous integration, covering multiple operating systems and compilers.

| Job Name | Platforms / Compilers | Purpose |
|----------|-----------------------|---------|
| `commit-msg` | Ubuntu | Validates commit message length and format [.github/workflows/ci.yml:17-44]() |
| `clang-format` | Ubuntu | Ensures code style compliance via `clang_format_all.sh` [.github/workflows/ci.yml:64-85]() |
| `windows` | VS2015, VS2022 | Builds x86/x64 and runs core unit tests [.github/workflows/ci.yml:131-215]() |
| `linux` | GCC, Clang | Builds with Qt5/Qt6 and runs unit tests [.github/workflows/ci.yml:230-245]() |

Sources: [.github/workflows/ci.yml:1-245](), [util/clang_format_all.sh:1-20]()

## Testing and Python API

RenderDoc includes several layers of testing:
1.  **Unit Tests**: Integrated into the core library and executed via `renderdoccmd test unit` [.github/workflows/ci.yml:212-214]().
2.  **Graphics API Tests**: A dedicated framework for verifying driver behavior across Vulkan, D3D, and GL.
3.  **Python API**: RenderDoc exposes a comprehensive Python API for automation and scripting, which is used by the `rdtest` harness.

For details, see [Testing Framework](#6.2).

## Build Dependencies

- **Embedded Resources**: Shaders (GLSL/HLSL) and other data files are embedded into the binary using a custom system [renderdoc/data/renderdoc.rc:105-122]().
- **3rd Party**: Libraries like `lz4`, `zstd`, `pugixml`, and `glslang` are bundled in the `3rdparty/` directory [renderdoc/CMakeLists.txt:224-248]().
- **Qt**: The UI requires Qt (>= 5.6) [qrenderdoc/CMakeLists.txt:29-33]().

Sources: [renderdoc/data/renderdoc.rc:105-181](), [renderdoc/CMakeLists.txt:224-248](), [qrenderdoc/CMakeLists.txt:29-33]()

---

