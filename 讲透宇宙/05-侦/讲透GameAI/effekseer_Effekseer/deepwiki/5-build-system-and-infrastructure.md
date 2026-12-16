<!-- source: DeepWiki mcp.deepwiki.com · repo effekseer/Effekseer · page 5 Build System and Infrastructure · fetched 2026-11-12 -->

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- CMakeLists.txt
- Dev/CMakeLists.txt
- Dev/Cpp/3rdParty/flatbuffers/include/flatbuffers/stl_emulation.h
- Dev/Cpp/CMakeLists.txt
- Dev/Cpp/EditorCommon/GUI/MainWindow.cpp
- Dev/Cpp/Effekseer/CMakeLists.txt
- Dev/Cpp/EffekseerMaterialEditor/CMakeLists.txt
- Dev/Cpp/Test/CMakeLists.txt
- Dev/Cpp/Test/Runtime/RuntimeTest.cpp
- Dev/Cpp/Test/main.cpp
- Dev/Cpp/Viewer/CMakeLists.txt
- Dev/Cpp/Viewer/DynamicLinkLibrary.h
- Dev/Editor/EffekseerCore/Core.cs
- Dev/Editor/EffekseerCore/packages.config
- Dev/build.Linux.sh
- Dev/clean.sh
- Docker/Ubuntu/Dockerfile
- Examples/CustomAsyncLoader/CMakeLists.txt
- Examples/CustomLoader/CMakeLists.txt
- Examples/Distortion/CMakeLists.txt
- Examples/NetworkClient/CMakeLists.txt
- Examples/NetworkServer/CMakeLists.txt
- Examples/OpenGL/CMakeLists.txt
- Examples/SortHandle/CMakeLists.txt
- Examples/Trigger/CMakeLists.txt
- LICENSE_TOOL
- README.md
- Tool/EffekseerLauncher/build_windows.bat
- build.py
- docs/Development/HowToBuild.md
- release_tool.py

</details>



This document describes the CMake-based build system, CI/CD pipeline, and testing infrastructure for Effekseer. The system orchestrates compilation of C++ runtime components, C# editor applications, and platform-specific renderer backends while managing external dependencies and automated testing.

For runtime engine build targets, see [Runtime Engine](#2). For editor application architecture, see [Editor Applications](#3).

## Overview

Effekseer's build infrastructure consists of CMake for C++ compilation, .NET SDK for C# projects, Python scripts for orchestration, and GitHub Actions for CI/CD. The system produces executables for Windows, macOS, and Linux with support for six graphics APIs.

```mermaid
graph TB
    subgraph BuildOrchestration["Build Orchestration Layer"]
        BuildPy["build.py"]
        ReleasePy["release_tool.py"]
    end
    
    subgraph CMakeLayer["CMake Build System"]
        RootCMake["CMakeLists.txt"]
        DevCppCMake["Dev/Cpp/CMakeLists.txt"]
        EffekseerCMake["Dev/Cpp/Effekseer/CMakeLists.txt"]
        ViewerCMake["Dev/Cpp/Viewer/CMakeLists.txt"]
        TestCMake["Dev/Cpp/Test/CMakeLists.txt"]
    end
    
    subgraph DotNetLayer[".NET Build System"]
        EffekseerCsproj["Dev/Editor/Effekseer/Effekseer.csproj"]
        CoreCsproj["Dev/Editor/EffekseerCore/EffekseerCore.csproj"]
    end
    
    subgraph CILayer["CI/CD Pipeline"]
        GHWorkflow[".github/workflows/build.yml"]
        ScreenshotTest["Script/test_screenshot.py"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        ExternalProjects["ExternalProject_zlib<br/>ExternalProject_libpng<br/>ExternalProject_glfw<br/>ExternalProject_OpenSoundMixer"]
        Submodules["git submodules:<br/>LLGI<br/>glslang<br/>flatbuffers"]
    end
    
    BuildPy --> RootCMake
    BuildPy --> EffekseerCsproj
    RootCMake --> DevCppCMake
    DevCppCMake --> EffekseerCMake
    DevCppCMake --> ViewerCMake
    DevCppCMake --> TestCMake
    GHWorkflow --> BuildPy
    GHWorkflow --> ScreenshotTest
    RootCMake --> ExternalProjects
    RootCMake --> Submodules
```

**Build System Architecture**

The build process executes in phases: (1) Python scripts initialize environment and invoke CMake/dotnet commands, (2) CMake configures C++ projects and external dependencies, (3) .NET SDK compiles C# editor applications, (4) CI pipeline validates through automated tests.

Sources: [CMakeLists.txt:1-12](), [build.py:114-178](), [.github/workflows/build.yml:1-21](), [Dev/CMakeLists.txt:1-6]()

## CMake Build Configuration

The root `CMakeLists.txt` defines project-wide options and delegates to modular configurations in `Dev/Cpp/`, `Tool/`, and `Examples/` directories. Each module has its own `CMakeLists.txt` that specifies targets, dependencies, and compilation flags.

### Module Organization

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(project: Effekseer)"]
    
    subgraph DevModule["Dev/ Module"]
        DevCMake["Dev/CMakeLists.txt"]
        DevCppCMake["Dev/Cpp/CMakeLists.txt<br/>(project: Effekseer)"]
        
        subgraph CoreLibs["Core Libraries"]
            EffekseerLib["Effekseer/CMakeLists.txt<br/>STATIC library<br/>effekseer_src"]
            RendererCommon["EffekseerRendererCommon/CMakeLists.txt"]
        end
        
        subgraph Renderers["Renderer Backends"]
            RendererGL["EffekseerRendererGL/CMakeLists.txt"]
            RendererDX9["EffekseerRendererDX9/CMakeLists.txt"]
            RendererDX11["EffekseerRendererDX11/CMakeLists.txt"]
            RendererLLGI["EffekseerRendererLLGI/CMakeLists.txt"]
        end
        
        subgraph Applications["Applications"]
            ViewerLib["Viewer/CMakeLists.txt<br/>SHARED library<br/>Viewer"]
            MaterialEditorExe["EffekseerMaterialEditor/CMakeLists.txt<br/>EXECUTABLE"]
            TestExe["Test/CMakeLists.txt<br/>EXECUTABLE TestCpp"]
        end
    end
    
    subgraph ToolModule["Tool/ Module"]
        ToolCMake["Tool/CMakeLists.txt"]
    end
    
    subgraph ExamplesModule["Examples/ Module"]
        ExamplesCMake["Examples/CMakeLists.txt"]
    end
    
    Root --> DevCMake
    Root --> ToolCMake
    Root --> ExamplesModule
    DevCMake --> DevCppCMake
    DevCppCMake --> EffekseerLib
    DevCppCMake --> RendererCommon
    DevCppCMake --> RendererGL
    DevCppCMake --> RendererDX9
    DevCppCMake --> RendererDX11
    DevCppCMake --> RendererLLGI
    DevCppCMake --> ViewerLib
    DevCppCMake --> MaterialEditorExe
    DevCppCMake --> TestExe
```

**CMake Module Hierarchy**

The core library `Effekseer` is defined in [Dev/Cpp/Effekseer/CMakeLists.txt:1-226]() as a static library with 169 source files. Renderer modules depend on `Effekseer` and `EffekseerRendererCommon`. Applications link against both core and renderer libraries based on build flags.

Sources: [CMakeLists.txt:469](), [Dev/CMakeLists.txt:1-6](), [Dev/Cpp/CMakeLists.txt:1-198](), [Dev/Cpp/Effekseer/CMakeLists.txt:1-13]()

### Build Options and Platform Detection

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_VIEWER` | OFF | Builds `Viewer` shared library (requires `USE_LIBPNG_LOADER=ON`) |
| `BUILD_EDITOR` | OFF | Builds C# editor via `Dev/Editor/CMakeLists.txt` |
| `BUILD_TEST` | OFF | Builds `TestCpp` executable and test framework |
| `BUILD_EXAMPLES` | ON | Builds example applications in `Examples/` |
| `BUILD_GL` | ON | Builds `EffekseerRendererGL` |
| `BUILD_DX9` | WIN32 | Builds `EffekseerRendererDX9` |
| `BUILD_DX11` | WIN32 | Builds `EffekseerRendererDX11` |
| `BUILD_DX12` | WIN32 | Builds `EffekseerRendererDX12` via LLGI |
| `BUILD_VULKAN` | OFF | Builds `EffekseerRendererVulkan` via LLGI, requires `glslang` |
| `BUILD_METAL` | APPLE | Builds `EffekseerRendererMetal` via LLGI |
| `USE_MSVC_RUNTIME_LIBRARY_DLL` | OFF | Controls MSVC runtime linkage (`/MD` vs `/MT`) |
| `NETWORK_ENABLED` | ON | Enables `__EFFEKSEER_NETWORK_ENABLED__` for IPC features |
| `SANITIZE_ENABLED` | OFF | Enables address/undefined sanitizers |

Platform-specific configuration:
- **Windows**: Sets `CMAKE_MSVC_RUNTIME_LIBRARY` based on `USE_MSVC_RUNTIME_LIBRARY_DLL` [CMakeLists.txt:118-140]()
- **macOS**: Sets `CMAKE_OSX_DEPLOYMENT_TARGET=10.15` and `CMAKE_OSX_ARCHITECTURES=arm64;x86_64` for universal binaries [CMakeLists.txt:3-7]()
- **Linux**: Enables `CMAKE_POSITION_INDEPENDENT_CODE` and sets `OpenGL_GL_PREFERENCE=GLVND` [CMakeLists.txt:105-108]()

Sources: [CMakeLists.txt:19-52](), [CMakeLists.txt:94-140](), [Dev/Cpp/CMakeLists.txt:20-56]()

### External Dependencies via ExternalProject

The root CMakeLists uses `ExternalProject_Add` to build third-party libraries with consistent flags:

```mermaid
graph LR
    subgraph ExternalTargets["ExternalProject Targets"]
        Zlib["ExternalProject_zlib<br/>SOURCE: Dev/Cpp/3rdParty/zlib<br/>INSTALL: build/ThirdParty/Install/zlib"]
        Libpng["ExternalProject_libpng<br/>DEPENDS: zlib<br/>INSTALL: build/ThirdParty/Install/libpng"]
        Libgd["ExternalProject_libgd<br/>DEPENDS: zlib<br/>INSTALL: build/ThirdParty/Install/libgd"]
        GLFW["ExternalProject_glfw<br/>SOURCE: Downloads/glfw<br/>INSTALL: build/ThirdParty/Install/glfw"]
        OSM["ExternalProject_OpenSoundMixer<br/>SOURCE: Downloads/OpenSoundMixer<br/>INSTALL: build/ThirdParty/Install/OpenSoundMixer"]
    end
    
    subgraph Variables["CMake Variables"]
        InclVars["EFK_THIRDPARTY_INCLUDES<br/>EFK_THIRDPARTY_LIBRARY_DIRECTORIES"]
        LibVars["ZLIB_LIB_DEBUG/RELEASE<br/>LIBPNG_LIB_DEBUG/RELEASE<br/>GD_LIB_DEBUG/RELEASE<br/>GLFW3_LIB_DEBUG/RELEASE<br/>OSM_LIB_DEBUG/RELEASE"]
    end
    
    Zlib --> Libpng
    Zlib --> Libgd
    Libpng --> InclVars
    GLFW --> InclVars
    OSM --> InclVars
    InclVars --> LibVars
```

**External Dependency Build Graph**

Key external projects configured if `BUILD_VIEWER=ON`:
- `ExternalProject_zlib`: Builds zlib with `ZLIB_BUILD_EXAMPLES=OFF`, outputs `zlibstatic.lib` (MSVC) or `libz.a` (Unix) [CMakeLists.txt:218-256]()
- `ExternalProject_libpng`: Depends on zlib, builds with `PNG_SHARED=OFF`, outputs `libpng16_static.lib` or `libpng16.a` [CMakeLists.txt:265-334]()
- `ExternalProject_libgd`: Image processing library, depends on zlib, outputs `libgd_static.lib` or `libgd.a` [CMakeLists.txt:337-379]()
- `ExternalProject_glfw`: Window management, outputs `glfw3.lib` or `libglfw3.a` [CMakeLists.txt:414-449]()
- `ExternalProject_OpenSoundMixer`: Audio library, outputs `OpenSoundMixer.lib` or `libOpenSoundMixer.a` [CMakeLists.txt:382-407]()

For Vulkan builds (`BUILD_VULKAN=ON`), the system either uses external glslang via `USE_EXTERNAL_GLSLANG` or builds from `Dev/Cpp/3rdParty/glslang/` with `ENABLE_HLSL=OFF`, `ENABLE_CTEST=OFF` [CMakeLists.txt:174-206]().

Applications link dependencies via `target_link_libraries()` with debug/release library names. For example, `Viewer` links: `"${GD_LIB_DEBUG}"`, `"${LIBPNG_LIB_RELEASE}"`, `"${ZLIB_LIB_DEBUG}"`, `"${OSM_LIB_RELEASE}"` [Dev/Cpp/Viewer/CMakeLists.txt:118-141]().

Sources: [CMakeLists.txt:209-408](), [Dev/Cpp/Viewer/CMakeLists.txt:113-146](), [Dev/Cpp/Test/CMakeLists.txt:28-33]()

## Project Organization and Solution Structure

The Effekseer repository separates C++ runtime components (`Dev/Cpp/`) from C# editor applications (`Dev/Editor/`). The editor targets .NET 9.0 and consists of core data model libraries and executable applications.

### C# Project Structure

```mermaid
graph TB
    subgraph EditorProjects["C# Editor Projects (.NET 9.0)"]
        EffekseerExe["Effekseer.csproj<br/>OutputType: Exe<br/>TargetFramework: net9.0<br/>SelfContained: true"]
        
        CoreDll["EffekseerCore.csproj<br/>OutputType: Library<br/>Core.cs: Version 1.80β2"]
        
        CoreGUIDll["EffekseerCoreGUI.csproj<br/>OutputType: Library<br/>SWIG bindings"]
    end
    
    subgraph NativeLibs["Native Dependencies (P/Invoke)"]
        ViewerDll["Viewer.dll/so<br/>C++ SHARED library<br/>efk::GUIManager"]
        
        SwigBindings["SWIG Generated:<br/>Native.cs<br/>EffekseerNativePINVOKE.cs<br/>GUIManager.cs"]
    end
    
    subgraph ExternalPackages["NuGet Packages"]
        IronPython["IronPython 2.7.9"]
        DLR["DynamicLanguageRuntime 1.2.2"]
        NewtonsoftJson["Newtonsoft.Json 13.0.1"]
    end
    
    EffekseerExe --> CoreDll
    EffekseerExe --> CoreGUIDll
    CoreGUIDll --> ViewerDll
    CoreGUIDll --> SwigBindings
    CoreDll --> IronPython
    CoreDll --> DLR
    CoreDll --> NewtonsoftJson
```

**Editor Project Dependencies**

The `Effekseer.csproj` project references:
- `EffekseerCore.csproj`: Contains `Core.cs` (version `1.80β2`) with data model classes like `NodeRoot`, `EffectBehaviorValues`, `RecordingValues` [Dev/Editor/EffekseerCore/Core.cs:14]()
- `EffekseerCoreGUI.csproj`: Provides UI components and SWIG bindings to native viewer

The build process uses `dotnet publish` with runtime identifiers:
- **Windows**: `win-x64` self-contained publish to `Dev/release/win-x64/publish` [build.py:163-166]()
- **macOS**: `osx-x64` self-contained publish to `Dev/release/osx-x64/publish` [build.py:156-160]()
- **Linux**: `linux-x64` self-contained publish to `Dev/release/linux-x64/publish` [build.py:168-177]()

NuGet packages are referenced in `packages.config`:
- `IronPython` (2.7.9): Enables C# scripting in editor
- `DynamicLanguageRuntime` (1.2.2): Required by IronPython
- `Newtonsoft.Json` (13.0.1): JSON serialization

Sources: [Dev/Editor/EffekseerCore/Core.cs:1-14](), [Dev/Editor/EffekseerCore/packages.config:1-6](), [build.py:156-177]()

### Build Script Orchestration

The `build.py` script coordinates C++ and C# builds:

**Key Functions**:
- `is_windows()`, `is_mac()`, `is_linux()`: Platform detection [build.py:34-42]()
- `run_command(cmd, env=None)`: Executes shell commands with error handling [build.py:11-17]()
- `main()`: Main entry point, configures CMake and invokes dotnet [build.py:114-213]()

**Build Sequence**:
1. **CMake Configuration**: Creates `build/` directory and runs `cmake .. -A x64 -DBUILD_VIEWER=ON -D BUILD_TEST=ON` (Windows) or `cmake .. -G Xcode` (macOS) [build.py:139-153]()
2. **CMake Build**: Executes `cmake --build . --config Release` [build.py:153]()
3. **.NET Build**: Runs `dotnet build Dev/Editor/Effekseer/Effekseer.csproj` [build.py:156-177]()
4. **.NET Publish**: Runs `dotnet publish` with `--self-contained -r <runtime-id>` [build.py:158-169]()

For macOS packaging (`PACKAGEING_FOR_MAC=1`), creates `Dev/Mac/Effekseer.app` bundle with `EffekseerLauncher` executable and generates `.dmg` via `hdiutil create` [build.py:179-203]().

Sources: [build.py:11-213]()

## Testing Framework and CI/CD

The testing infrastructure validates runtime behavior across multiple graphics APIs through platform abstraction and automated screenshot comparison.

### RuntimeTest Platform Abstraction

```mermaid
graph TB
    subgraph TestEntry["Test Entry Point"]
        MainCpp["main.cpp<br/>int main(int argc, char* argv[])"]
        TestHelper["TestHelper::ParseArg()<br/>TestHelper::Run()"]
    end
    
    subgraph PlatformClasses["Platform Test Classes"]
        EffectPlatform["EffectPlatform<br/>virtual Initialize()<br/>virtual Update()<br/>virtual TakeScreenshot()"]
        
        PlatformGL["EffectPlatformGL<br/>OpenGL/GLFW"]
        PlatformDX9["EffectPlatformDX9<br/>DirectX 9"]
        PlatformDX11["EffectPlatformDX11<br/>DirectX 11"]
        PlatformDX12["EffectPlatformDX12<br/>DirectX 12/LLGI"]
        PlatformVulkan["EffectPlatformVulkan<br/>Vulkan/LLGI"]
        PlatformMetal["EffectPlatformMetal<br/>Metal/LLGI"]
    end
    
    subgraph TestSuites["Test Suites"]
        RuntimeTest["RuntimeTest.cpp<br/>BasicRuntimeDeviceLostTest()<br/>StartingFrameTest()<br/>UpdateHandleTest()<br/>ReloadTest()"]
        BasicRendering["BasicRendering.cpp<br/>Rendering validation"]
        Performance["Performance.cpp<br/>Benchmark tests"]
        TextureFormats["TextureFormats.cpp<br/>Format support"]
    end
    
    MainCpp --> TestHelper
    TestHelper --> RuntimeTest
    
    RuntimeTest --> EffectPlatform
    EffectPlatform --> PlatformGL
    EffectPlatform --> PlatformDX9
    EffectPlatform --> PlatformDX11
    EffectPlatform --> PlatformDX12
    EffectPlatform --> PlatformVulkan
    EffectPlatform --> PlatformMetal
    
    RuntimeTest --> BasicRendering
    RuntimeTest --> Performance
    RuntimeTest --> TextureFormats
```

**Test Platform Architecture**

The `RuntimeTest.cpp` file defines platform-agnostic test functions that instantiate specific platform implementations:

**Example Test Function**:
```cpp
void StartingFrameTest() {
    srand(0);
#ifdef _WIN32
    auto platform = std::make_shared<EffectPlatformDX11>();
#else
    auto platform = std::make_shared<EffectPlatformGL>();
#endif
    EffectPlatformInitializingParameter param;
    platform->Initialize(param);
    platform->Play(/* effect path */, Effekseer::Vector3D(), 30);
    for (size_t i = 0; i < 20; i++) {
        platform->Update();
    }
    platform->TakeScreenshot("StartingFrame_0.png");
    platform->Terminate();
}
```

Platform classes implement:
- `Initialize(EffectPlatformInitializingParameter)`: Sets up graphics context, creates Manager [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:76-78]()
- `Play(const char16_t* path, ...)`: Loads effect and calls `Manager::Play()` [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:80]()
- `Update()`: Calls `Manager::Update()` and renders frame [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:82-85]()
- `TakeScreenshot(const char* name)`: Captures framebuffer to PNG [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:86]()

Tests validate scenarios like:
- **Device Lost Handling**: `BasicRuntimeDeviceLostTest()` toggles fullscreen on DX9 [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:25-64]()
- **Handle-Based Updates**: `UpdateHandleTest()` verifies `IsUpdatedByHandle` mode [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:91-198]()
- **Playback Control**: `PlaybackSpeedTest()`, `PlaybackRandomSeedTest()` [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:200-298]()
- **Effect Reload**: `ReloadTest()` validates `Effect::Reload()` preserves instance state [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:370-411]()
- **LOD System**: `LODsTest()` verifies level-of-detail transitions based on distance [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:850-900]()

Sources: [Dev/Cpp/Test/main.cpp:16-43](), [Dev/Cpp/Test/Runtime/RuntimeTest.cpp:25-930](), [Dev/Cpp/Test/CMakeLists.txt:5-26]()

### Screenshot Validation System

The `Script/test_screenshot.py` Python script performs pixel-perfect validation of rendered output:

**Validation Process**:
1. Runs `TestCpp.exe` to generate screenshot PNGs in test directories
2. Compares generated images against reference images in `TestData/`
3. Reports differences using image comparison libraries (e.g., Pillow)

The CI pipeline executes screenshot tests after building:
```yaml
- name: Test
  run: |
    cd build/Dev/Cpp/Test/Release/
    TestCpp.exe
  shell: cmd

- name: Test
  run: python Script/test_screenshot.py
  shell: cmd
```

Sources: [.github/workflows/build.yml:78-92]()

### GitHub Actions CI/CD Pipeline

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        Push["push:<br/>master, 15x, 16x, 17x"]
        PullRequest["pull_request:<br/>master, 15x, 16x, 17x"]
        Release["release:<br/>types: published"]
    end
    
    subgraph Jobs["CI Jobs"]
        WinX86["win_x86_build<br/>windows-2022<br/>Win32 build"]
        
        Tests["tests<br/>windows-2022<br/>x64 build + tests"]
        
        BuildMatrix["Build Matrix<br/>windows-2022 (x64)<br/>ubuntu-22.04<br/>macos-14"]
    end
    
    subgraph TestPhases["Test Execution"]
        BuildTest["cmake --build<br/>--config Release"]
        RunTestCpp["TestCpp.exe"]
        RunScreenshot["test_screenshot.py"]
    end
    
    subgraph Artifacts["Artifact Generation"]
        ReleaseCpp["release_cpp.py<br/>EffekseerForCpp"]
        ReleaseTool["release_tool.py<br/>Effekseer Tool"]
        UploadArtifacts["actions/upload-artifact@v4"]
    end
    
    subgraph Deployment["Deployment"]
        Deploy["Deploy Job<br/>Collect artifacts"]
        GHRelease["GitHub Release<br/>Upload on tag"]
    end
    
    Push --> WinX86
    Push --> Tests
    Push --> BuildMatrix
    PullRequest --> Tests
    Release --> GHRelease
    
    Tests --> BuildTest
    BuildTest --> RunTestCpp
    RunTestCpp --> RunScreenshot
    
    BuildMatrix --> ReleaseCpp
    BuildMatrix --> ReleaseTool
    ReleaseCpp --> UploadArtifacts
    ReleaseTool --> UploadArtifacts
    
    UploadArtifacts --> Deploy
    Deploy --> GHRelease
```

**GitHub Actions Workflow Structure**

The `.github/workflows/build.yml` defines multiple jobs:

**Job: `tests`** (windows-2022):
- **Setup**: Installs Python 3.12, .NET 9.0, initializes git submodules with LFS [.github/workflows/build.yml:52-72]()
- **Build**: Runs `python build.py from_ci` [.github/workflows/build.yml:75-76]()
- **Test Execution**: Runs `TestCpp.exe` in `build/Dev/Cpp/Test/Release/` [.github/workflows/build.yml:78-82]()
- **Screenshot Validation**: Runs `python Script/test_screenshot.py` [.github/workflows/build.yml:90-92]()

**Job: `Build` (matrix strategy)**:
- **Matrix**: `[linux, windows_x64, mac]` with specific OS versions [.github/workflows/build.yml:95-108]()
- **Dependencies**: Linux installs `libpulse-dev libglvnd-dev libx11-dev libopenal-dev libvulkan-dev libgtk-3-dev dotnet-sdk-3.1` [.github/workflows/build.yml:133-143]()
- **Build**: Executes `python3 build.py` or `python build.py` [.github/workflows/build.yml:149-157]()
- **Packaging**: Windows runs `release_cpp.py` and `release_tool.py` [.github/workflows/build.yml:159-169]()

**Job: `Deploy`**:
- **Dependencies**: `needs: [tests, Build]` [.github/workflows/build.yml:190]()
- **Artifact Download**: Downloads all platform artifacts via `actions/download-artifact@v4` [.github/workflows/build.yml:194-212]()
- **Packaging**: Creates `.zip` archives from artifact directories [.github/workflows/build.yml:214-227]()
- **Release Upload**: On release events, uploads artifacts to GitHub release using `GITHUB_TOKEN` [.github/workflows/build.yml:235-250]()

Environment variables:
- `EFFEKSEER_VERSION`: Set to `180Beta2` [.github/workflows/build.yml:21]()

Sources: [.github/workflows/build.yml:1-252](), [build.py:114-176](), [release_tool.py:20-116]()

## Build Scripts and Automation

### Main Build Script

The `build.py` script serves as the primary build orchestrator, handling platform detection, dependency setup, and build execution:

Key functions include:
- **Platform Detection**: `is_windows()`, `is_mac()`, `is_linux()` determine build paths
- **Dependency Management**: Downloads nuget, sets up environment variables
- **CMake Integration**: Configures and builds projects with appropriate flags
- **Editor Building**: Compiles and publishes .NET applications with platform-specific runtimes

The script supports both development builds and CI builds via the `from_ci` command line argument.

Sources: [build.py:34-176]()

### Release Packaging

The `release_tool.py` script creates distributable packages by:

1. **Directory Structure**: Creates `EffekseerTool/Tool/bin` hierarchy
2. **Binary Collection**: Copies compiled executables and libraries  
3. **Resource Packaging**: Includes samples, documentation, and assets
4. **Platform Adaptation**: Handles executable permissions and platform-specific files

Sources: [release_tool.py:20-116]()

## Platform-Specific Considerations

### Windows Configuration

Windows builds support multiple Visual Studio versions and DirectX SDKs:
- **Runtime Libraries**: Configurable via `USE_MSVC_RUNTIME_LIBRARY_DLL`
- **Graphics APIs**: Full DirectX 9/11/12 support plus OpenGL and Vulkan
- **Dependencies**: Uses vcpkg-style external project management

### macOS Configuration  

macOS builds create universal binaries supporting both Intel and Apple Silicon:
- **Deployment Target**: Set to macOS 10.14 minimum via `CMAKE_OSX_DEPLOYMENT_TARGET`
- **Universal Binaries**: `CMAKE_OSX_ARCHITECTURES` set to `arm64;x86_64`
- **Code Signing**: Enables hardened runtime for notarization compatibility

### Linux Configuration

Linux builds focus on broad distribution compatibility:
- **Position Independent Code**: Required for shared library compatibility
- **OpenGL Context**: Uses GLVND for modern OpenGL loading
- **Package Dependencies**: Comprehensive system library requirements in CI

Sources: [CMakeLists.txt:3-5](), [CMakeLists.txt:94-109](), [.github/workflows/build.yml:128-139]()

The build infrastructure successfully manages the complexity of a multi-platform, multi-API graphics engine while maintaining developer productivity and release quality through comprehensive automation.

---

