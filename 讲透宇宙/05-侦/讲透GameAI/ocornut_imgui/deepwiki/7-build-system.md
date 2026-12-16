<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 7 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/scheduled.yml
- .github/workflows/static-analysis.yml
- examples/example_glfw_metal/Makefile
- examples/example_glfw_opengl2/Makefile
- examples/example_glfw_opengl3/Makefile
- examples/example_glut_opengl2/Makefile
- examples/example_null/Makefile

</details>



## Purpose and Scope

This document provides an overview of Dear ImGui's build system infrastructure, including compilation approaches, continuous integration, and automated testing. It covers how the core library and examples are built across multiple platforms and compilers, as well as the validation mechanisms that ensure compatibility.

For detailed information about compiler flags, dependency management, and integrating Dear ImGui into specific build systems, see [Build Configuration](#7.1). For information about the CI/CD pipeline, automated testing workflows, and static analysis, see [CI/CD Pipeline](#7.2).

## Build Philosophy

Dear ImGui follows a minimal build system philosophy designed for maximum portability and ease of integration:

**No Required Build System**: The core library does not mandate a specific build system. Users can integrate Dear ImGui by simply adding the necessary `.cpp` files to their existing project structure.

**Self-Contained Core**: The essential library consists of a small set of C++ files that compile independently without external dependencies (except for the C++ standard library):
- `imgui.cpp` - Core context and API
- `imgui_widgets.cpp` - Standard widgets
- `imgui_tables.cpp` - Table system
- `imgui_draw.cpp` - Drawing primitives and font rendering
- `imgui_demo.cpp` (optional) - Demo window for learning

**Backend Integration**: Platform and renderer backends in `backends/` are similarly self-contained, requiring only the relevant platform/graphics API headers.

**Example-Driven Validation**: Rather than providing a unified build system, Dear ImGui includes complete example applications that demonstrate proper integration with various build systems and platforms. These examples serve both as integration templates and as CI validation targets.

Sources: [.github/workflows/build.yml:1-147]()

## Build Approaches

Dear ImGui supports multiple build approaches to accommodate different project structures and developer preferences:

### Direct Compilation

The simplest approach: add source files directly to your project's existing build system.

```
# Minimal set for basic integration:
imgui.cpp
imgui_widgets.cpp
imgui_tables.cpp
imgui_draw.cpp
backends/imgui_impl_<platform>.cpp
backends/imgui_impl_<renderer>.cpp
```

### Makefile-Based Builds

All Linux and macOS examples include Makefiles that demonstrate compilation with GCC and Clang. Example structure at [examples/example_glfw_opengl3/Makefile]().

Key features:
- Support for extra warning flags via `WITH_EXTRA_WARNINGS=1` [examples/example_null/Makefile:10]()
- FreeType integration via `WITH_FREETYPE=1` [examples/example_null/Makefile:11]()
- Cross-compilation support (32-bit and 64-bit)

Sources: [examples/example_null/Makefile:1-92](), [examples/example_glfw_opengl3/Makefile:1-89](), [examples/example_glfw_opengl2/Makefile:1-82](), [examples/example_glfw_metal/Makefile:1-46](), [examples/example_glut_opengl2/Makefile:1-75]()

### Visual Studio Projects

Windows examples include `.vcxproj` files for Visual Studio integration. The CI automatically updates these to use the latest available toolset.

```mermaid
graph TB
    subgraph "Visual Studio Build Process"
        VCXProj["*.vcxproj files"]
        MSBuild["MSBuild.exe"]
        PlatformToolset["Platform Toolset<br/>(v143)"]
        WindowsSDK["Windows SDK<br/>(Latest)"]
        
        VCXProj --> MSBuild
        PlatformToolset --> MSBuild
        WindowsSDK --> MSBuild
        MSBuild --> Output["example_*.exe"]
    end
    
    subgraph "CI Toolset Fixing"
        FixScript["PowerShell Script"]
        OldToolset["Old: v\\d{3}"]
        NewToolset["New: v143"]
        
        FixScript -->|"Replaces"| OldToolset
        OldToolset -->|"With"| NewToolset
        NewToolset --> VCXProj
    end
```

Sources: [.github/workflows/build.yml:52-59](), [.github/workflows/build.yml:121-147]()

### CMake

Select examples provide `CMakeLists.txt` for CMake-based builds, particularly for cross-platform web deployment:

- Emscripten examples use `emcmake cmake` for WebAssembly compilation
- Example at [examples/example_glfw_wgpu/CMakeLists.txt]()

### Platform-Specific Build Systems

**Xcode Projects**: iOS and macOS examples use `.xcodeproj` files
- [examples/example_apple_metal/example_apple_metal.xcodeproj]()
- [examples/example_apple_opengl2/example_apple_opengl2.xcodeproj]()

**Gradle**: Android example uses Gradle for APK assembly
- [examples/example_android_opengl3/android/build.gradle]()

**Emscripten Makefiles**: Web examples provide specialized `Makefile.emscripten`
- [examples/example_sdl2_opengl3/Makefile.emscripten]()
- [examples/example_glfw_wgpu/Makefile.emscripten]()

## Build Matrix and Platform Coverage

The CI infrastructure validates Dear ImGui across a comprehensive build matrix:

```mermaid
graph LR
    subgraph "Build Matrix"
        direction TB
        
        subgraph "Windows Builds"
            Win_MSVC["MSVC 64-bit"]
            Win_MinGW["MinGW 64-bit"]
            Win_32["Win32 (workflow_run)"]
            Win_DLL["DLL Build"]
        end
        
        subgraph "Linux Builds"
            Linux_GCC32["GCC 32-bit"]
            Linux_GCC64["GCC 64-bit"]
            Linux_Clang32["Clang 32-bit"]
            Linux_Clang64["Clang 64-bit"]
        end
        
        subgraph "macOS Builds"
            Mac_Clang["Clang 64-bit"]
            Mac_Xcode["Xcode Projects"]
        end
        
        subgraph "Mobile Builds"
            iOS_Build["iOS (Xcode)"]
            Android_Build["Android (Gradle)"]
        end
        
        subgraph "Web Builds"
            Em_Make["Emscripten Makefile"]
            Em_CMake["Emscripten CMake"]
        end
    end
    
    BuildWorkflow["build.yml<br/>GitHub Actions"] --> Win_MSVC
    BuildWorkflow --> Win_MinGW
    BuildWorkflow --> Linux_GCC64
    BuildWorkflow --> Mac_Clang
    BuildWorkflow --> iOS_Build
    BuildWorkflow --> Android_Build
    BuildWorkflow --> Em_Make
```

| Platform | Compilers | Architectures | Build Systems |
|----------|-----------|---------------|---------------|
| **Windows** | MSVC, MinGW | Win32, x64 | MSBuild, Make, manual |
| **Linux** | GCC, Clang | 32-bit, 64-bit | Make, manual |
| **macOS** | Clang | 64-bit (x86_64, arm64) | Make, Xcode |
| **iOS** | Clang | arm64 | Xcode |
| **Android** | Clang (NDK) | armeabi-v7a, arm64-v8a, x86, x86_64 | Gradle + CMake |
| **Emscripten** | emcc | WebAssembly | Makefile, CMake |

Sources: [.github/workflows/build.yml:19-147]()

## Configuration Validation System

Dear ImGui uses `example_null` as a configuration test bed to validate compile-time options and edge cases. This example compiles the library without any actual rendering, making it ideal for fast validation.

```mermaid
graph TB
    subgraph "Configuration Testing via example_null"
        ExNull["examples/example_null/main.cpp"]
        
        subgraph "Compiler Configurations"
            ExtraWarn["Extra Warnings<br/>WITH_EXTRA_WARNINGS=1"]
            MultiArch["Multiple Architectures<br/>32-bit, 64-bit"]
            MultiCompiler["Multiple Compilers<br/>GCC, Clang, MSVC, MinGW"]
        end
        
        subgraph "Feature Flags"
            DisableObsolete["IMGUI_DISABLE_OBSOLETE_FUNCTIONS"]
            DisableObsoleteKeyIO["IMGUI_DISABLE_OBSOLETE_KEYIO"]
            DisableDemo["IMGUI_DISABLE_DEMO_WINDOWS"]
            DisableDebug["IMGUI_DISABLE_DEBUG_TOOLS"]
            DisableFile["IMGUI_DISABLE_FILE_FUNCTIONS"]
            DisableWin32["IMGUI_DISABLE_WIN32_FUNCTIONS"]
        end
        
        subgraph "Type Customization"
            WChar32["IMGUI_USE_WCHAR32"]
            LargeIdx["ImDrawIdx = unsigned int"]
            CustomTexID["Custom ImTextureID types"]
            BGRAPacked["IMGUI_USE_BGRA_PACKED_COLOR"]
            VecExtra["IM_VEC2_CLASS_EXTRA<br/>IM_VEC4_CLASS_EXTRA"]
        end
        
        subgraph "C++ Standards"
            CPP11["C++11"]
            CPP20["C++20"]
            CPP26["C++26"]
            NoRTTI["No C++ Runtime<br/>-nodefaultlibs"]
        end
        
        subgraph "Build Modes"
            SingleFile["Single File Build<br/>misc/single_file/imgui_single_file.h"]
            DLL_Build["DLL Build<br/>IMGUI_API = __declspec"]
            FreeType["FreeType Integration"]
            EmptyAssert["Empty IM_ASSERT"]
        end
        
        ExNull --> ExtraWarn
        ExNull --> DisableObsolete
        ExNull --> WChar32
        ExNull --> CPP11
        ExNull --> SingleFile
        
        ExtraWarn --> ValidationPass["Configuration Valid"]
        DisableObsolete --> ValidationPass
        WChar32 --> ValidationPass
        CPP11 --> ValidationPass
        SingleFile --> ValidationPass
    end
```

### Validated Configurations

The CI tests the following configuration combinations through `example_null`:

**Disable Flags** (tested via single-file builds):
- `IMGUI_DISABLE_OBSOLETE_FUNCTIONS` - Removes deprecated API functions
- `IMGUI_DISABLE_OBSOLETE_KEYIO` - Removes legacy key I/O
- `IMGUI_DISABLE_DEMO_WINDOWS` - Excludes demo code
- `IMGUI_DISABLE_DEBUG_TOOLS` - Excludes debug utilities
- `IMGUI_DISABLE_FILE_FUNCTIONS` - Removes file I/O dependencies
- `IMGUI_DISABLE_WIN32_FUNCTIONS` - Removes Win32-specific functions [examples/example_null/Makefile:92]()

**Type Customizations**:
- `IMGUI_USE_WCHAR32` - 32-bit Unicode character support
- `ImDrawIdx = unsigned int` - Large index buffers (>65k vertices)
- Custom `ImTextureID` types (pointer, struct)
- `IMGUI_USE_BGRA_PACKED_COLOR` - Alternative color packing

**C++ Standards**:
- C++11 (baseline requirement) [examples/example_null/Makefile:20]()
- C++20 (modern compatibility)
- C++26 (future-proofing)
- No C++ runtime (`-nodefaultlibs -fno-rtti -fno-exceptions`)

**Build Modes**:
- Single-file builds via `misc/single_file/imgui_single_file.h` [examples/example_null/Makefile:88]()
- DLL builds with `IMGUI_API = __declspec(dllexport/dllimport)` [examples/example_null/Makefile:68]()
- Static linking with FreeType [examples/example_null/Makefile:31]()

Sources: [.github/workflows/build.yml:62-105]()

## Test Infrastructure Integration

The build system integrates with the Dear ImGui Test Engine for automated functional testing:

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant BuildJob as "Build Job"
    participant TestJob as "Test Job"
    participant ImGuiRepo as "imgui Repository"
    participant TestEngine as "imgui_test_engine Repository"
    participant TestSuite as "imgui_test_suite"
    
    rect rgb(250, 250, 250)
        Note over GHA,TestSuite: Test Execution Flow
        
        GHA->>BuildJob: Trigger on push/PR
        BuildJob->>ImGuiRepo: Checkout imgui
        BuildJob->>ImGuiRepo: Build examples
        
        GHA->>TestJob: Run after builds
        TestJob->>ImGuiRepo: Checkout imgui
        TestJob->>TestEngine: Checkout test engine
        
        TestJob->>TestEngine: Fix project files<br/>(Update toolset/SDK)
        TestJob->>TestSuite: Build imgui_test_suite.vcxproj (Win)<br/>OR make (Linux)
        
        TestSuite->>TestSuite: Run core tests<br/>(-nogui -nopause -v2 -ve4 tests)
        
        TestJob->>ImGuiRepo: Check for IMGUI_HAS_DOCK
        
        alt Docking Branch
            TestSuite->>TestSuite: Run viewport tests<br/>(-viewport-mock viewport)
        end
    end
```

**Test Platforms**:
- Windows (MSVC, MSBuild)
- Linux (GCC, Make)
- macOS (commented out in current workflow)

**Test Execution**:
- Core tests run on all platforms
- Viewport tests run only on the docking branch (detected via `IMGUI_HAS_DOCK` define)
- Tests run in headless mode (`-nogui -nopause`)
- Verbose output for debugging (`-v2 -ve4`)

Sources: [.github/workflows/build.yml:661-755]()

## Static Analysis

The build system includes automated static analysis through PVS-Studio:

**Workflow Trigger**: The `static-analysis.yml` workflow triggers after the `build.yml` workflow completes successfully. [.github/workflows/static-analysis.yml:4-9]()

**Analysis Process**:
1. Analyzes `example_null` with extra warnings enabled [.github/workflows/static-analysis.yml:43]()
2. Excludes third-party code (`imstb_*.h` headers) [.github/workflows/static-analysis.yml:44]()
3. Uses PVS-Studio with specific analysis levels:
   - General Analysis (GA): levels 1-2 [.github/workflows/static-analysis.yml:45]()
   - Optimization (OP): level 1 [.github/workflows/static-analysis.yml:45]()
4. Suppresses specific warnings (e.g., V1071) [.github/workflows/static-analysis.yml:45]()

**License Management**: The workflow supports both licensed and free PVS-Studio analysis. If no license is configured, the analysis is skipped without failing the build. [.github/workflows/static-analysis.yml:20-41]()

Sources: [.github/workflows/static-analysis.yml:1-46]()

## Dependency Management

Dear ImGui's build system handles external dependencies through platform-specific package managers and direct downloads:

### Windows Dependencies

Downloaded at CI runtime:
- **SDL2**: `SDL2-devel-2.32.8-VC.zip` from libsdl.org [.github/workflows/build.yml:40]()
- **SDL3**: `SDL3-devel-3.2.18-VC.zip` from libsdl.org [.github/workflows/build.yml:44]()
- **Vulkan SDK**: Pre-built libraries from GitHub attachments (manually generated via helper script) [.github/workflows/build.yml:48]()

The Vulkan libraries are manually generated using `build_windows_vulkan_libs.ps1` and uploaded to avoid building them on every CI run. [.github/workflows/build.yml:35-36]()

### Linux Dependencies

Installed via `apt-get`:
- `libglfw3-dev` - GLFW windowing
- `libsdl2-dev` - SDL2 library
- `gcc-multilib`, `g++-multilib` - Multi-architecture support
- `libfreetype6-dev` - FreeType font rendering
- `libvulkan-dev` - Vulkan development files

### macOS Dependencies

Installed via Homebrew:
- `glfw3` - GLFW windowing
- `sdl2` - SDL2 library
- `sdl3` - SDL3 library

### Android Dependencies

Managed by Gradle with Android SDK/NDK:
- SDL2 via Gradle dependencies
- OpenGL ES via Android NDK

Sources: [.github/workflows/build.yml:37-50]()

## Single-File Builds

Dear ImGui supports single-file compilation through `misc/single_file/imgui_single_file.h`, which includes all core implementation files. This is extensively tested in CI:

```cpp
// Example single-file build with custom configuration
#define IMGUI_DISABLE_OBSOLETE_FUNCTIONS
#define IMGUI_IMPLEMENTATION
#include "misc/single_file/imgui_single_file.h"
#include "examples/example_null/main.cpp"
```

The CI validates single-file builds with various configurations to ensure all preprocessor combinations work correctly. [.github/workflows/build.yml:82-105]()

**Advantages**:
- Simplified build integration (one compilation unit)
- Unity build support
- Easy configuration testing

**Limitations**:
- Longer compilation times
- Reduced incremental build efficiency

Sources: [.github/workflows/build.yml:82-105]()

## Conditional Build Execution

The build workflow uses GitHub Actions' `workflow_run` trigger to optimize CI resource usage:

**Always Built** (on every push/PR):
- `example_null` configurations
- A subset of representative examples (e.g., `example_glfw_opengl3`, `example_sdl2_directx11`)

**Conditionally Built** (only on workflow_run events):
- Win32 example variants [.github/workflows/build.yml:121-147]()
- Additional example configurations for less common backends

This strategy balances validation coverage with CI execution time. Pull requests receive quick feedback on core configurations, while scheduled builds provide comprehensive validation.

```yaml
# Example from build.yml
- name: Build Win32 example_glfw_opengl2
  if: github.event_name == 'workflow_run'
```

The `workflow_run` trigger is activated by the dummy `scheduled.yml` workflow that runs daily at 9:00 UTC. [.github/workflows/scheduled.yml:1-15]()

Sources: [.github/workflows/build.yml:6-16](), [.github/workflows/build.yml:121-147](), [.github/workflows/scheduled.yml:1-15]()

---

