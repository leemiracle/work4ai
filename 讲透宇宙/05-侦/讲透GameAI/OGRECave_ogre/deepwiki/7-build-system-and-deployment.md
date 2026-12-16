<!-- source: DeepWiki mcp.deepwiki.com · repo OGRECave/ogre · page 7 Build System and Deployment · fetched 2026-11-12 -->

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci-build.yml
- .github/workflows/pip-build.yml
- CMake/ConfigureBuild.cmake
- CMake/Dependencies.cmake
- CMake/InstallResources.cmake
- CMake/Templates/OgreBuildSettings.h.in
- CMake/Templates/OgreComponents.h.in
- CMake/Templates/plugins.cfg.in
- CMake/Templates/samples.cfg.in
- CMake/Utils/OgreConfigTargets.cmake
- CMakeLists.txt
- Components/Bites/CMakeLists.txt
- Components/Bites/src/OgreStaticPluginLoader.cpp
- OgreMain/CMakeLists.txt
- OgreMain/include/OgreConfig.h
- PlugIns/CMakeLists.txt
- PlugIns/RsImageCodec/CMakeLists.txt
- PlugIns/RsImageCodec/src/Cargo.lock
- PlugIns/RsImageCodec/src/Cargo.toml
- SDK/Dockerfile
- Samples/Browser/CMakeLists.txt
- Samples/CMakeLists.txt
- ci-build.cmake
- pyproject.toml
- setup.py

</details>



This document provides a comprehensive overview of OGRE's build system and deployment mechanisms. It covers how to build, configure, and deploy OGRE across different platforms. For details on development tools, refer to [Development Tools](#6).

## Build System Overview

OGRE uses CMake as its primary build system, allowing for cross-platform build configuration and generation of native project files for various development environments. The system is designed to be flexible, supporting multiple platforms, rendering systems, and optional components.

```mermaid
graph TD
    CMake["CMake Configuration"]
    BuildFiles["Generated Build Files"]
    Build["Build Process"]
    Install["Installation & Deployment"]
    
    CMake --> |"generates"| BuildFiles
    BuildFiles --> |"executes"| Build
    Build --> |"produces"| Install
    
    subgraph "Configuration Options"
        Renderers["Render Systems"]
        Plugins["Plugins"]
        Components["Components"]
        Options["Build Options"]
        Platform["Target Platform"]
    end
    
    subgraph "Build Artifacts"
        Libs["Libraries"]
        Headers["Header Files"]
        Tools["Tools"]
        Samples["Samples"]
        Resources["Resource Files"]
    end
    
    Renderers --> CMake
    Plugins --> CMake
    Components --> CMake
    Options --> CMake
    Platform --> CMake
    
    Build --> Libs
    Build --> Headers
    Build --> Tools
    Build --> Samples
    Build --> Resources
```

Sources: [CMakeLists.txt:11-15](), [CMakeLists.txt:84-89](), [CMakeLists.txt:436-474]()

### Directory Structure

The build system is organized with the following key directories:

- `/CMake`: Contains CMake modules and utility scripts [CMakeLists.txt:78-82]()
- `/OgreMain`: The core OGRE library [OgreMain/CMakeLists.txt:11-12]()
- `/RenderSystems`: Rendering API implementations
- `/Components`: Additional functionality components
- `/PlugIns`: Various plugins for scene management, file formats, etc. [PlugIns/CMakeLists.txt:12-59]()
- `/Samples`: Demonstration applications [Samples/CMakeLists.txt:1-8]()
- `/Tools`: Utility applications

## CMake Configuration Options

OGRE provides extensive configuration options through CMake, letting you customize exactly which components and features to include in your build. For details on CMake configuration, see [CMake Build Configuration](#7.1).

### Key Build Options

| Option | Description | File |
|--------|-------------|------|
| `OGRE_STATIC` | Build as static libraries | [CMake/ConfigureBuild.cmake:28-32]() |
| `OGRE_BUILD_COMPONENT_BITES` | Build OgreBites component | [Components/Bites/CMakeLists.txt:155-157]() |
| `OGRE_BUILD_COMPONENT_PYTHON` | Build Python bindings | [CMakeLists.txt:322]() |
| `OGRE_BUILD_SAMPLES` | Build sample applications | [Samples/CMakeLists.txt:8-10]() |
| `OGRE_BUILD_TESTS` | Build unit and visual tests | [CMakeLists.txt:456-461]() |
| `OGRE_CONFIG_THREADS` | Enable multithreading support | [CMake/ConfigureBuild.cmake:36-61]() |

### Render System Options

| Option | Description | Status |
|--------|-------------|--------|
| `OGRE_BUILD_RENDERSYSTEM_D3D9` | Direct3D 9 support | [CMake/InstallResources.cmake:86-88]() |
| `OGRE_BUILD_RENDERSYSTEM_D3D11` | Direct3D 11 support | [CMake/InstallResources.cmake:89-94]() |
| `OGRE_BUILD_RENDERSYSTEM_GL` | OpenGL support | [CMake/InstallResources.cmake:95-97]() |
| `OGRE_BUILD_RENDERSYSTEM_GL3PLUS` | OpenGL 3+ support | [CMake/InstallResources.cmake:98-100]() |
| `OGRE_BUILD_RENDERSYSTEM_GLES2` | OpenGL ES 2.0 support | [CMake/InstallResources.cmake:101-103]() |
| `OGRE_BUILD_RENDERSYSTEM_VULKAN` | Vulkan support | [ci-build.cmake:11]() |
| `OGRE_BUILD_RENDERSYSTEM_METAL` | Metal support (Apple) | [ci-build.cmake:20]() |
| `OGRE_BUILD_RENDERSYSTEM_TINY` | Software rendering | [ci-build.cmake:15]() |

Sources: [CMake/InstallResources.cmake:85-112](), [ci-build.cmake:8-15]()

## Dependencies Management

OGRE can either build its required dependencies automatically or use system-installed dependencies.

```mermaid
flowchart TD
    Start["Configure Build"]
    CheckOption["Check OGRE_BUILD_DEPENDENCIES"]
    BuildDeps["Download & Build Dependencies"]
    SystemDeps["Use System Dependencies"]
    ConfigureBuild["Configure OGRE Build"]
    
    Start --> CheckOption
    CheckOption -->|"Enabled (default)"| BuildDeps
    CheckOption -->|"Disabled"| SystemDeps
    BuildDeps --> ConfigureBuild
    SystemDeps --> ConfigureBuild
    
    subgraph "External Dependencies"
        PugiXML["pugixml"]
        FreeType["freetype"]
        SDL2["SDL2"]
        ZLIB["zlib"]
        Assimp["Assimp"]
    end
    
    BuildDeps --> PugiXML
    BuildDeps --> FreeType
    BuildDeps --> SDL2
    BuildDeps --> ZLIB
    BuildDeps --> Assimp
```

Sources: [CMake/Dependencies.cmake:17-18](), [CMake/Dependencies.cmake:87-205]()

### Automatic Dependency Building

By default, OGRE will download and build needed dependencies. This is controlled by the `OGRE_BUILD_DEPENDENCIES` option [CMake/Dependencies.cmake:17](). The system can automatically fetch and compile:
- **pugixml**: [CMake/Dependencies.cmake:88-99]()
- **freetype**: [CMake/Dependencies.cmake:103-127]()
- **SDL2**: [CMake/Dependencies.cmake:130-145]()
- **zlib**: [CMake/Dependencies.cmake:148-160]()
- **Assimp**: [CMake/Dependencies.cmake:162-178]()

## Platform-Specific Build Configurations

OGRE adapts its build process based on the target platform:

- **Windows**: Supports Visual Studio and MinGW. Configures debug postfixes (`_d`) and handles large object files (`/bigobj`) [CMakeLists.txt:115-118](), [CMakeLists.txt:155-160]().
- **Android**: Utilizes the Android NDK, requiring specific toolchains and ABI configurations (e.g., `arm64-v8a`) [ci-build.cmake:65-72](). It uses `AndroidMacros` to handle JNI and native app glue [Samples/Browser/CMakeLists.txt:104-109]().
- **iOS/macOS**: Configures Apple-specific frameworks and architectures. iOS builds are typically static [CMakeLists.txt:46-64](), [CMake/ConfigureBuild.cmake:21-25]().
- **Emscripten**: Targets WebAssembly, forcing certain platform-specific source files like `OgreFileSystemLayerNoOp.cpp` [OgreMain/CMakeLists.txt:43-44]().

## Installation and Deployment

### Configuration File Generation

The build system generates runtime configuration files based on the enabled features:
- **plugins.cfg**: Generated from `plugins.cfg.in`, it specifies which `RenderSystem` and `Plugin` modules to load [CMake/InstallResources.cmake:169]().
- **resources.cfg**: Generated from `resources.cfg.in`, it defines the search paths for OGRE's resource manager [CMake/InstallResources.cmake:168]().
- **OgreBuildSettings.h**: A C++ header that communicates CMake configuration (like `OGRE_THREAD_SUPPORT`) to the source code [CMake/ConfigureBuild.cmake:134](), [CMake/Templates/OgreBuildSettings.h.in:1-108]().

### Target Management

The system uses specialized macros to manage different library types:
- `ogre_config_lib`: Configures core libraries like `OgreMain` [CMake/Utils/OgreConfigTargets.cmake:159]().
- `ogre_config_component`: Configures optional components [CMake/Utils/OgreConfigTargets.cmake:179]().
- `ogre_install_target`: Handles cross-platform installation logic for Release, Debug, and RelWithDebInfo configurations [CMake/Utils/OgreConfigTargets.cmake:70-116]().

## Continuous Integration

OGRE uses a robust CI pipeline via GitHub Actions to validate builds across Linux, Windows, macOS, Android, and iOS. For details, see [Continuous Integration](#7.2).

The CI pipeline performs:
- **Automated Testing**: Runs `Test_Ogre` unit tests and `TestContext` visual tests [.github/workflows/ci-build.yml:35-39]().
- **Validation**: Validates `OgreXMLConverter` output and `DotScene` schemas [.github/workflows/ci-build.yml:43-51]().
- **Deployment**: Packages Android SDKs and Windows binaries, uploading them to Cloudsmith [.github/workflows/ci-build.yml:70-82](), [.github/workflows/ci-build.yml:163-176]().

Sources: [.github/workflows/ci-build.yml:1-176](), [ci-build.cmake:1-110]()

---

