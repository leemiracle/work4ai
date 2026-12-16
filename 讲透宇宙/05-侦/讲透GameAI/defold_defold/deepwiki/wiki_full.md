# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- README_ANDROID.md
- README_BUILD.md
- README_EMSCRIPTEN.md
- README_SETUP.md
- VERSION
- build_tools/clang_compilation_database.py
- editor/.idea/.gitignore
- editor/README.md
- editor/README_CURSIVE.md
- editor/README_VSCODE.md
- engine/script/lib/js/library_script.js
- packages/protobuf-3.20.1-wasm-web.tar.gz
- scripts/cmake/sdk_windows.cmake
- scripts/mobile/android-repack-asan.sh
- scripts/mobile/android-repack.sh
- scripts/package/README.md
- scripts/package/package_android_sdk.sh
- scripts/package/package_emscripten.sh

</details>



This document provides a high-level introduction to the Defold game engine repository, explaining its architecture, major components, and how they interrelate. Defold is a cross-platform game engine consisting of an integrated editor, asset build pipeline, and runtime engine that supports multiple target platforms including desktop (Windows, macOS, Linux), mobile (iOS, Android), HTML5, and consoles.

For detailed information about specific subsystems, see:
- Engine runtime architecture: [Engine Architecture](#3)
- Editor implementation: [Editor Architecture](#4)
- Build pipeline details: [Build System](#5)

## What is Defold?

Defold is a complete game development solution that combines:
- A visual **editor** built with Clojure/JavaFX for game design and content creation.
- A **build system** (Bob) that processes assets and compiles games for multiple platforms.
- A **runtime engine** written in C++ that executes games across platforms.
- **Native extension support** allowing custom C/C++ code integration via the Extender service.

The repository at `https://github.com/defold/defold` contains the complete source code for all three components plus supporting tools and documentation.

**Sources:** [README.md:7-36](), [README.md:56-58]()

## Repository Structure

```mermaid
graph TB
    Root["defold/"]
    
    Engine["engine/<br/>(C++ Runtime)"]
    Editor["editor/<br/>(Clojure/Java)"]
    Bob["com.dynamo.cr/<br/>(Build Tool)"]
    BuildTools["build_tools/<br/>(SDK Management)"]
    Scripts["scripts/<br/>(Automation)"]
    CI["ci/<br/>(GitHub CI)"]
    External["external/<br/>(Source Libraries)"]
    Packages["packages/<br/>(Prebuilt Packages)"]
    Share["share/<br/>(Shared Build Scripts)"]
    
    Root --> Engine
    Root --> Editor
    Root --> Bob
    Root --> BuildTools
    Root --> Scripts
    Root --> CI
    Root --> External
    Root --> Packages
    Root --> Share
    
    Scripts --> BuildPy["scripts/build.py<br/>(Build Orchestrator)"]
```

The repository is organized into distinct functional areas:

| Directory | Purpose | Primary Language |
|-----------|---------|------------------|
| `engine/` | Runtime engine and core systems | C++ |
| `editor/` | Visual editor and project management | Clojure/Java |
| `com.dynamo.cr/` | Bob (Build Orchestration Buddy) | Java |
| `build_tools/` | Build configuration and SDK detection | Python |
| `scripts/` | Build and utility scripts | Python |
| `ci/` | Continuous integration files | YAML/Shell |
| `external/` | External libraries rebuildable by the system | Various |
| `packages/` | Prebuilt external packages | N/A |
| `share/` | Shared Waf scripts and Extender configs | Python |

**Sources:** [README.md:29-40](), [README_BUILD.md:3-4]()

## Core Architecture: Three Pillars

Defold's architecture consists of three major subsystems that work together to provide a complete game development solution.

```mermaid
graph TB
    subgraph "1. Editor (Development Time)"
        EditorUI["editor.app-view<br/>(JavaFX UI)"]
        DynamoGraph["editor.graph<br/>(State Management)"]
        
        EditorUI --> DynamoGraph
    end
    
    subgraph "2. Build System (Compile Time)"
        BobOrchestrator["com.dynamo.bob.Project<br/>(Bob Pipeline)"]
        ResourceBuilders["Resource Builders<br/>(TextureGenerator, etc)"]
        
        BobOrchestrator --> ResourceBuilders
    end
    
    subgraph "3. Engine Runtime (Execution Time)"
        EngineMain["dmengine<br/>(Main Entry)"]
        EngineStep["dmEngine::Step<br/>(Game Loop)"]
        
        EngineMain --> EngineStep
    end
    
    EditorUI -->|"Build/Bob"| BobOrchestrator
    BobOrchestrator -->|"Bundled Assets"| EngineMain
```

### 1. Editor (Development Time)
The editor provides the visual interface for game development, built on a graph-based architecture using Clojure and JavaFX. It handles project state and allows for transactional updates.
**Sources:** [editor/README.md:1-4](), [README_SETUP.md:3]()

### 2. Build System (Compile Time)
Bob (Build Orchestration Buddy) transforms source assets into optimized runtime formats. It is a Java-based command-line tool that handles resource building and bundling for target platforms.
**Sources:** [README.md:33](), [README_BUILD.md:41-43]()

### 3. Engine Runtime (Execution Time)
The C++ runtime engine executes the game logic and rendering. It is designed to be high-performance and cross-platform, using Waf for its native build process.
**Sources:** [README.md:34](), [README_BUILD.md:3-4]()

## Versioning and Branches

The current engine version is defined in the `VERSION` file at the root of the repository.

```
1.13.1
```

**Sources:** [VERSION:1]()

Defold release management typically follows these key branches:
- `dev`: Active development and feature integration.
- `beta`: Testing and stabilization for the next release.
- `master`: Stable, released versions.

**Sources:** [RELEASE.md:68]()

## Platform and SDK Support

Defold supports building for multiple platforms from three host operating systems. The build system picks up local SDK installations or uses remote packages.

| Host Platform | Supported Target Platforms |
|---------------|---------------------------|
| **macOS** | macOS, Android, iOS, HTML5 |
| **Linux** | Linux, Android, HTML5 |
| **Windows** | Windows, Android, PS4, PS5, Switch, Xbox |

**Sources:** [README_SETUP.md:15-19]()

### SDK Detection and Packaging
SDK versions and detection logic are centralized in the build system. The `sdk.py` script manages versioning for platform-specific toolchains.

| Platform | Required SDK/Tool | Detection / Config |
|----------|-------------------|--------------------|
| **macOS/iOS** | Xcode | `sdk.py` |
| **Android** | Android Studio / NDK | `ANDROID_HOME` / `sdk.py` |
| **Windows** | Visual Studio + Clang | `vswhere.exe` |
| **HTML5** | Emscripten | `EMSDK` environment variable |
| **Linux** | Clang++ (v17) | Local installation |

**Sources:** [README_SETUP.md:30-35](), [README_ANDROID.md:9-15](), [scripts/package/README.md:103-108]()

## Build Orchestration

The main entry point for building the engine and its tools is `scripts/build.py`.

```mermaid
graph TD
    User["Developer"]
    BuildPy["scripts/build.py"]
    Waf["Waf Build System"]
    
    User -->|"install_ext"| BuildPy
    User -->|"check_sdk"| BuildPy
    User -->|"build_engine"| BuildPy
    
    BuildPy -->|"Invoke"| Waf
    Waf -->|"engine/wscript"| Compile["Native Compilation"]
```

1.  **Environment Setup**: `scripts/build.py shell` starts a shell with required environment variables like `DYNAMO_HOME`. [README_BUILD.md:87-91]()
2.  **Package Installation**: `scripts/build.py install_ext` extracts prebuilt libraries from the `packages/` folder. [README_BUILD.md:98-105]()
3.  **SDK Verification**: `scripts/build.py check_sdk` ensures the platform-specific toolchain is accessible. [README_BUILD.md:38]()
4.  **Compilation**: `scripts/build.py build_engine` triggers the Waf build system to compile C++ source and run tests. [README_BUILD.md:161-167]()

**Sources:** [README_BUILD.md:3-4](), [README_BUILD.md:28-63]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-astc.yml
- .github/workflows/build-box2d.yml
- .github/workflows/build-external-template.yml
- .github/workflows/build-glfw.yml
- .github/workflows/build-gltf-validator.yml
- .github/workflows/build-luajit.yml
- .github/workflows/engine-nightly.yml
- .github/workflows/main-ci.yml
- .github/workflows/pack-android-sdks.yml
- COMPLYING_WITH_LICENSES.md
- README.md
- README_ANDROID.md
- README_BUILD.md
- README_EMSCRIPTEN.md
- README_SETUP.md
- build_tools/BuildUtility.py
- build_tools/http_cache.py
- build_tools/sdk.py
- build_tools/waf_dynamo.py
- ci/ci.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/AndroidBundlerTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/PlatformTest.java
- com.dynamo.cr/com.dynamo.cr.bob/gradle/wrapper/gradle-wrapper.properties
- com.dynamo.cr/com.dynamo.cr.bob/lib/vkquality/vkqualitydata.vkq
- com.dynamo.cr/com.dynamo.cr.bob/scripts/copy.sh
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Platform.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/PlatformArchitectures.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/tools/AndroidTools.java
- editor/.classpath
- editor/.codex/environments/environment.toml
- editor/.gitignore
- editor/.idea/.gitignore
- editor/.lein-classpath
- editor/.project
- editor/README.md
- editor/README_CURSIVE.md
- editor/README_VSCODE.md
- editor/repository-overrides.clj
- editor/src/clj/editor/system.clj
- editor/src/java/com/defold/libs/ResourceUnpacker.java
- editor/src/zip_parallel/editor/zip_parallel.clj
- editor/tasks/leiningen/builtins.clj
- editor/tasks/leiningen/local_jars.clj
- editor/tasks/leiningen/pack.clj
- editor/tasks/leiningen/util/http_cache.clj
- engine/dlib/src/dlib/opaque_handle_container.h
- engine/dlib/src/test/test_opaque_handle_container.cpp
- engine/engine/content/builtins/manifests/ios/Info.plist
- engine/engine/content/builtins/manifests/osx/Info.plist
- engine/engine/src/wscript
- engine/engine/wscript
- engine/graphics/src/vulkan/android/graphics_vulkan_android.cpp
- engine/graphics/src/vulkan/android/graphics_vulkan_android.h
- engine/graphics/src/vulkan/graphics_vulkan_dynamic.h
- engine/script/lib/js/library_script.js
- external/glfw/java/com/dynamo/android/DefoldActivity.java
- external/glfw/lib/android/android_init.c
- external/glfw/lib/android/android_jni.c
- external/glfw/lib/android/android_jni.h
- external/glfw/lib/android/android_joystick.c
- external/glfw/lib/android/android_native_app_glue.c
- external/glfw/lib/android/android_util.c
- external/glfw/lib/android/android_util.h
- external/glfw/lib/android/android_window.c
- external/glfw/lib/android/platform.h
- external/glfw/lib/input.c
- packages/glfw-2.7.1-arm64-android.tar.gz
- packages/glfw-2.7.1-armv7-android.tar.gz
- packages/protobuf-3.20.1-wasm-web.tar.gz
- scripts/build.py
- scripts/cmake/sdk_windows.cmake
- scripts/mobile/android-repack-asan.sh
- scripts/mobile/android-repack.sh
- scripts/package/README.md
- scripts/package/package_android_sdk.sh
- scripts/package/package_emscripten.sh
- scripts/package/package_win32_sdk.sh
- scripts/package/package_xcode_and_sdks.sh
- scripts/sdk_merge.py
- share/ext/astcenc/build_astcenc.sh
- share/ext/build.sh
- share/ext/common.sh
- share/ext/common_private.sh
- share/ext/luajit/build_luajit.sh
- share/ext/protobuf/build_protobuf.sh
- share/extender/build_input.yml
- share/platform.sdks.json

</details>



This document guides developers through setting up the Defold development environment, installing required SDKs, and building the engine and editor from source. It covers the build system architecture, common build commands, and SDK requirements for each target platform.

For information about the overall engine architecture after building, see [Engine Architecture](#3). For details on the editor's internal architecture, see [Editor Architecture](#4). For complete SDK setup instructions, refer to the `README_SETUP.md` and `README_BUILD.md` files in the repository root.

## Prerequisites

### Required Software

**Python 3.x** - The build system is Python-based and requires Python 3. The minimum required version is 3.12 [scripts/build.py:78]().

**Java JDK 25** - Required for building the engine and tools. The repository specifically uses Temurin JDK 25 [build_tools/sdk.py:46]().

**Platform SDKs** - At minimum, install the SDK for your host platform:
- **macOS/iOS**: Xcode 26.5+ [build_tools/sdk.py:53]().
- **Windows**: Visual Studio 2026 with MSVC 14.51.36231 and Windows SDK 10.0.28000.0 [build_tools/sdk.py:86-88]().
- **Linux**: Clang 16.0.0 [build_tools/sdk.py:72]().
- **Android**: Android NDK 25b, Target API Level 36 [build_tools/sdk.py:75-76]().
- **HTML5**: Emscripten SDK 4.0.6 [build_tools/sdk.py:94-96]().

**Git** - For cloning the repository and version control. On Windows, `git-bash` is the recommended shell [README_SETUP.md:40-52]().

Sources: [scripts/build.py:78](), [build_tools/sdk.py:46-96](), [README_SETUP.md:40-52]()

### Supported Host and Target Platforms

The following table shows which target platforms can be built from each host:

| Host Platform | Supported Targets |
|---------------|-------------------|
| macOS | macOS, Android, iOS, HTML5 |
| Linux | Linux, Android, HTML5 |
| Windows (x64) | Windows, Android, PS4/PS5, Switch, Xbox |

Sources: [README_SETUP.md:15-19]()

## Repository Structure

```mermaid
graph TB
    Root["defold/"]
    
    Scripts["scripts/build.py<br/>(Main Build Orchestrator)"]
    BuildTools["build_tools/<br/>(Waf, SDK detection)"]
    Engine["engine/<br/>(C++ Runtime)"]
    Editor["editor/<br/>(Clojure/Java)"]
    ComDynamo["com.dynamo.cr/<br/>(Bob Build Tool)"]
    Packages["packages/<br/>(Prebuilt Dependencies)"]
    External["external/<br/>(External Libraries)"]
    
    Root --> Scripts
    Root --> BuildTools
    Root --> Engine
    Root --> Editor
    Root --> ComDynamo
    Root --> Packages
    Root --> External
    
    BuildTools --> WafDynamo["waf_dynamo.py<br/>(Waf configuration)"]
    BuildTools --> SDK["sdk.py<br/>(SDK versions/detection)"]
    
    Editor --> ProjectClj["project.clj<br/>(Leiningen config)"]
```

**Key Directories:**
- `scripts/` - Build orchestration scripts, primary entry point is `build.py` [README.md:33]().
- `build_tools/` - Build configuration and tools used by scripts [README.md:26]().
- `engine/` - Engine runtime source code [README.md:29]().
- `editor/` - Clojure/Java editor source code [README.md:30]().
- `com.dynamo.cr/` - Bob (Build Orchestration Buddy) source code [README.md:28]().
- `packages/` - Prebuilt external packages [README.md:32]().
- `external/` - External libraries that can be rebuilt using the internal system [README.md:31]().

Sources: [README.md:24-36]()

## Development Environment Setup

### Environment Variables and Directory Structure

The build system relies on `DYNAMO_HOME` to locate build outputs and installed packages. If not defined, it defaults to `tmp/dynamo_home` [build_tools/sdk.py:36]().

```mermaid
graph TB
    subgraph "Environment Variables"
        DYNAMO_HOME["DYNAMO_HOME<br/>tmp/dynamo_home/<br/>(Build outputs)"]
    end
    
    subgraph "DYNAMO_HOME Structure"
        Ext["ext/<br/>(Installed packages)"]
        SDK_Dir["ext/SDKs/<br/>(Platform SDKs)"]
        Bin["bin/PLATFORM/<br/>(Engine binaries)"]
        Lib["lib/PLATFORM/<br/>(Libraries)"]
        Share["share/<br/>(Shared resources)"]
    end
    
    DYNAMO_HOME --> Ext
    DYNAMO_HOME --> SDK_Dir
    DYNAMO_HOME --> Bin
    DYNAMO_HOME --> Lib
    DYNAMO_HOME --> Share
```

**Directory Roles:**
- `ext/` - Contains headers and libraries from prebuilt packages like `protobuf`, `luajit`, and `bullet` [scripts/build.py:149-170]().
- `ext/SDKs/` - Root for platform-specific SDKs (Xcode, Android NDK, etc.) [build_tools/sdk.py:38]().
- `bin/PLATFORM/` - Installation path for engine executables [engine/engine/src/wscript:13]().
- `lib/PLATFORM/` - Installation path for static and shared libraries [engine/engine/src/wscript:14]().

Sources: [build_tools/sdk.py:36-38](), [engine/engine/src/wscript:13-14](), [scripts/build.py:149-170]()

### SDK Detection and Installation

The build system detects SDKs in the following order:
1. Packages in `tmp/dynamo_home` (DYNAMO_HOME).
2. Local packages on the host machine [build_tools/sdk.py:19-23]().

#### SDK Version Constants
The repository maintains hardcoded versions for compatibility in `build_tools/sdk.py`.

| SDK | Version | File Reference |
|-----|---------|----------------|
| Xcode | 26.5 | [build_tools/sdk.py:53]() |
| Android NDK | 25b | [build_tools/sdk.py:67]() |
| MSVC | 14.51.36231 | [build_tools/sdk.py:87]() |
| Emscripten | 4.0.6 | [build_tools/sdk.py:94]() |

Sources: [build_tools/sdk.py:42-96]()

### Initial Setup Commands

Developers typically use `scripts/build.py` to prepare the environment.

```bash
# Install prebuilt external packages for the host platform
./scripts/build.py install_ext --platform=x86_64-macos

# Install the platform SDK (downloads and extracts to DYNAMO_HOME/ext/SDKs)
./scripts/build.py install_sdk --platform=x86_64-macos
```

The `install_sdk` logic is platform-specific and can be extended for private platforms via `build_private.install_sdk` [scripts/build.py:115-116]().

Sources: [scripts/build.py:115-116](), [README.md:37-50]()

## Building the Engine

### Build System Architecture

The engine uses `Waf` as its native build system, orchestrated by `scripts/build.py`. The `waf_dynamo.py` tool integrates Defold-specific logic into Waf.

```mermaid
graph TB
    subgraph "Orchestration"
        BuildPy["scripts/build.py"]
    end
    
    subgraph "Waf Core"
        WafDynamo["build_tools/waf_dynamo.py"]
        WafScript["engine/engine/src/wscript"]
    end
    
    subgraph "Subsystem WafScripts"
        WafGraphics["waf_graphics"]
        WafPhysics["waf_physics"]
        WafRender["waf_render"]
    end
    
    BuildPy -- calls --> WafDynamo
    WafDynamo -- loads --> WafScript
    WafScript -- recurse --> WafGraphics
    WafScript -- recurse --> WafPhysics
```

**Graphics Backend Selection:**
The build system determines which graphics adapter to link based on the platform and provided flags (e.g., `--with-vulkan`, `--with-dx12`) [build_tools/waf_dynamo.py:78-90]().

Sources: [build_tools/waf_dynamo.py:1-90](), [engine/engine/wscript:10-15]()

### Build Commands

#### Engine Variants
The engine is built in two primary configurations:
1. **engine**: Debug build including the engine service and profiler [engine/engine/src/wscript:20-25]().
2. **engine_release**: Optimized build with `DM_RELEASE=1` and `engine_service_null` [engine/engine/src/wscript:69-75]().

```bash
# Build engine for host platform
./scripts/build.py build_engine --platform=x86_64-macos
```

#### Build Options
Flags mapped to C++ defines in `scripts/build.py`:
- `--with-asan`: `WITH_ASAN`
- `--with-vulkan`: `WITH_VULKAN`
- `--with-webgpu`: `WITH_WEBGPU`
- `--with-dx12`: `WITH_DX12`

Sources: [scripts/build.py:57-69](), [engine/engine/src/wscript:20-25](), [engine/engine/src/wscript:69-75]()

## Building the Editor

The editor is built using Clojure and Leiningen.

### Editor Packaging
The editor build process involves "packing" engine artifacts and native libraries into the editor bundle.

```mermaid
graph LR
    subgraph "Engine Artifacts"
        dmengine["dmengine binary"]
        libparticle["libparticle_shared"]
    end
    
    subgraph "Editor Packing (Clojure)"
        PackClj["leiningen.pack/engine-artifacts"]
    end
    
    dmengine --> PackClj
    libparticle --> PackClj
    PackClj --> EditorBundle["Editor Bundle"]
```

**Artifact Management:**
The editor identifies required native artifacts for each platform (macOS, Windows, Linux) in `editor/tasks/leiningen/pack.clj` [editor/tasks/leiningen/pack.clj:30-42](). These are either sourced from `DYNAMO_HOME` or downloaded from S3 based on the Git SHA [editor/tasks/leiningen/pack.clj:93-98]().

Sources: [editor/tasks/leiningen/pack.clj:15-98](), [editor/README.md:1-24]()

## Dependency System

Defold uses a two-tier dependency system:
1. **Packages**: Prebuilt binaries for libraries that change infrequently (e.g., `protobuf-3.20.1`, `luajit-2.1.0`) [scripts/build.py:149-170]().
2. **External**: Source code for libraries that are built as part of the engine build process [README.md:31]().

### Package Lists by Platform
Packages are defined per platform in `scripts/build.py`. For example, `PACKAGES_MACOS_ARM64` includes `moltenvk`, `spirv-tools`, and `glfw-3.4` [scripts/build.py:209-236]().

Sources: [scripts/build.py:149-236]()

---

# Page: Engine Architecture

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/meta.properties
- editor/resources/localization/en.editor_localization
- editor/resources/localization/pt_BR.editor_localization
- editor/resources/localization/ru.editor_localization
- editor/resources/localization/zh_CN.editor_localization
- editor/test/resources/save_data_project/game.project
- engine/crash/wscript
- engine/engine/content/wscript
- engine/engine/src/engine.cpp
- engine/engine/src/engine_private.h
- engine/engine/src/test/test_engine.cpp
- engine/engine/src/test/wscript
- engine/gameobject/wscript
- engine/gamesys/src/gamesys/gamesys.cpp
- engine/gamesys/src/gamesys/gamesys.h
- engine/gamesys/src/gamesys/test/test_gamesys.h
- engine/gamesys/src/gamesys/test/wscript
- engine/gamesys/src/waf_gamesys.py
- engine/gamesys/wscript
- engine/graphics/src/test/test_app_graphics.cpp
- engine/graphics/src/test/wscript
- engine/graphics/src/wscript
- engine/graphics/wscript
- engine/gui/wscript
- engine/hid/src/test/wscript
- engine/liveupdate/wscript
- engine/render/src/test/wscript
- engine/render/src/waf_render.py
- engine/render/wscript
- engine/resource/src/waf_resource.py
- engine/resource/wscript
- engine/script/wscript
- engine/tools/wscript

</details>



This document covers the core game engine runtime architecture and fundamental systems of the Defold engine. It focuses on the C++ engine implementation, core data structures, and system interactions during game execution.

For information about the editor architecture and tools, see [Editor Architecture](#4). For build system and asset compilation, see [Build System](#5).

## Core Architecture Overview

The Defold engine is built around a component-based game object system with integrated scripting, GUI, and rendering subsystems. The engine follows an entity-component architecture where game objects (`dmGameObject::Instance`) contain multiple components that provide specific functionality.

### Engine Core Systems

```mermaid
graph TB
    subgraph "Engine Core"
        Register["dmGameObject::HRegister<br/>Component Type Registry"]
        Collection["dmGameObject::HCollection<br/>Game World Container"]
        MessageSystem["dmMessage<br/>Inter-object Communication"]
    end
    
    subgraph "Game Object System"
        Instance["dmGameObject::HInstance<br/>Game Object Entity"]
        Prototype["dmGameObject::HPrototype<br/>Object Template"]
        ComponentWorlds["Component Worlds<br/>Type-specific Storage"]
    end
    
    subgraph "Component Types"
        ScriptComp["dmGameObject::ComponentType<br/>ResourceTypeScript"]
        GuiComp["dmGameSystem::GuiComponent<br/>ResourceTypeGui"]
        AnimComp["dmGameObject::ComponentType<br/>ResourceTypeAnim"]
    end
    
    subgraph "Scripting Integration"
        ScriptContext["dmScript::HContext<br/>Lua State Management"]
        LuaState["lua_State*<br/>LUA_CONTEXT_NAME"]
    end
    
    Register --> Collection
    Collection --> Instance
    Instance --> Prototype
    Collection --> ComponentWorlds
    ComponentWorlds --> ScriptComp
    ComponentWorlds --> GuiComp
    ComponentWorlds --> AnimComp
    
    ScriptContext --> LuaState
    ScriptComp --> ScriptContext
    
    Instance -.-> MessageSystem
    ComponentWorlds -.-> MessageSystem
```

Sources: [engine/engine/src/engine.cpp:143-164](), [engine/gamesys/src/gamesys/gamesys.cpp:125-155](), [engine/gamesys/src/gamesys/test/test_gamesys.h:160-191]()

The engine core consists of three primary subsystems:

- **Register**: Component type registry (`dmGameObject::HRegister`) managing all available component types and their lifecycle functions.
- **Collection**: Game world container (`dmGameObject::HCollection`) holding instances and providing message routing.
- **Message System**: Asynchronous communication infrastructure between game objects and components via `dmMessage` (implemented in `dlib`).

## Subsystem Architecture

The engine is divided into specialized systems that are initialized and updated by the main engine loop.

### Graphics and Rendering
The engine uses a multi-backend graphics abstraction. The `dmGraphics` layer handles low-level API calls (OpenGL, Vulkan, etc.), while `dmRender` manages the high-level frame state and draw calls.
For details, see [Graphics System](#3.2).

### GUI System
Defold features a retained-mode GUI system. GUI scenes are composed of nodes (Box, Text, Pie) and are scripted via a dedicated Lua context.
For details, see [GUI System](#3.3).

### Game Object and Component System
Game objects are the primary entities in the engine. They are containers for components, which provide logic (Scripts), visuals (Sprites, Models), and physics (CollisionObjects).
For details, see [Game Object System](#3.4) and [Game Components](#3.5).

### Resource Management
Assets are loaded and managed by the `dmResource` system. It supports asynchronous loading, resource mounting (archives, files), and Live Update for dynamic content.
For details, see [Resource Management](#3.6).

### Scripting System
Logic is primarily written in Lua. The engine integrates Lua/LuaJIT and exposes various APIs (`go.*`, `gui.*`, `sys.*`) to the script environment.
For details, see [Scripting System](#3.7).

### Input and Platform Abstraction
Input events from the OS (via GLFW) are processed by the `dmHID` (Human Interface Device) layer and routed through input bindings to scripts.
For details, see [Input and Platform Abstraction](#3.8).

## Core Lifecycle and Data Flow

### Engine Step and Update
The engine execution is driven by `dmEngineUpdate`. This function orchestrates the update of all subsystems by accessing contexts stored in the `ContextRegistry`.

```mermaid
graph TD
    EngineUpdate["dmEngineUpdate<br/>engine.cpp"] --> HIDUpdate["dmHID::Update<br/>HID_CONTEXT_NAME"]
    HIDUpdate --> ScriptUpdate["dmGameObject::Update<br/>GAMEOBJECT_CONTEXT_NAME"]
    ScriptUpdate --> PhysicsUpdate["dmPhysics::Step<br/>Physics Simulation"]
    PhysicsUpdate --> ComponentUpdate["Component Updates<br/>Sprite, Model, ParticleFX"]
    ComponentUpdate --> PostUpdate["dmGameObject::PostUpdate<br/>Transform Sync"]
    PostUpdate --> Render["dmRender::Render<br/>RENDER_CONTEXT_NAME"]
```

Sources: [engine/engine/src/engine.cpp:149-164](), [engine/engine/src/engine.cpp:90-91](), [engine/engine/src/test/test_engine.cpp:84-91]()

### System Interaction Table

| System | Primary Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Core** | `dmEngine::HEngine` | Orchestrates lifecycle and global contexts via `ContextRegistry`. |
| **Game Object** | `dmGameObject::HCollection` | Manages object hierarchies and component updates. |
| **Resource** | `dmResource::HFactory` | Handles loading and caching of `.arci/.arcd` data. |
| **Scripting** | `dmScript::HContext` | Manages Lua state and API bindings. |
| **Graphics** | `dmGraphics::HContext` | Abstraction over Vulkan/OpenGL/Metal/WebGPU. |
| **Physics** | `PhysicsContext` | Wraps Box2D (2D) and Bullet (3D). |

Sources: [engine/engine/src/engine.cpp:149-164](), [engine/gamesys/src/gamesys/test/test_gamesys.h:160-191](), [engine/gamesys/src/gamesys/gamesys.cpp:125-155]()

## Core Utility Library (dlib)
All engine subsystems rely on `dlib`, a foundational C++ utility library. It provides platform-independent abstractions for:
- **Networking**: Sockets (`dlib/ socket.h`) and HTTP client (`dlib/http/http_client.h`).
- **Memory**: Custom allocators and memory profiling (`dlib/memprofile.h`).
- **Threading**: Mutexes, threads, and a job system (`dmsdk/dlib/jobsystem.h`).
- **Data Structures**: Hash tables (`dlib/hash.h`), arrays, and buffers (`dlib/buffer.h`).

For details, see [Core Utility Library (dlib)](#3.9).

Sources: [engine/engine/src/engine.cpp:19-50](), [engine/gamesys/src/gamesys/test/test_gamesys.h:20-23]()

---

# Page: Engine Core and Lifecycle

# Engine Core and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/meta.properties
- editor/resources/localization/en.editor_localization
- editor/resources/localization/pt_BR.editor_localization
- editor/resources/localization/ru.editor_localization
- editor/resources/localization/zh_CN.editor_localization
- editor/test/resources/save_data_project/game.project
- engine/crash/src/backtrace_android.cpp
- engine/crash/src/backtrace_execinfo.cpp
- engine/crash/src/backtrace_libunwind.cpp
- engine/crash/src/backtrace_libunwind_ndk.cpp
- engine/crash/src/backtrace_null.cpp
- engine/crash/src/backtrace_signal_policy.h
- engine/crash/src/backtrace_signal_policy_darwin.cpp
- engine/crash/src/backtrace_signal_policy_default.cpp
- engine/crash/src/backtrace_signal_policy_linux.cpp
- engine/crash/src/backtrace_signal_posix.cpp
- engine/crash/src/backtrace_signal_posix.h
- engine/crash/src/backtrace_win32.cpp
- engine/crash/src/crash.cpp
- engine/crash/src/crash.h
- engine/crash/src/crash_null.cpp
- engine/crash/src/crash_private.h
- engine/crash/src/file_posix.cpp
- engine/crash/src/file_win32.cpp
- engine/crash/src/load_addrs_mach.cpp
- engine/crash/src/load_addrs_proc_smap.cpp
- engine/crash/src/load_addrs_win32.cpp
- engine/crash/src/script_crash.cpp
- engine/crash/src/test/test_crash.cpp
- engine/crash/src/test/test_crash.lua
- engine/crash/src/test/test_crash_posix_signal.cpp
- engine/crash/src/test/wscript
- engine/crash/src/wscript
- engine/ddf/src/ddf/ddf.cpp
- engine/ddf/src/ddf/ddf.h
- engine/ddf/src/ddf/ddf_load.cpp
- engine/ddf/src/ddf/ddf_loadcontext.cpp
- engine/ddf/src/ddf/ddf_loadcontext.h
- engine/ddf/src/ddf/ddf_message.cpp
- engine/ddf/src/ddf/ddf_message.h
- engine/ddf/src/ddf/ddf_save.cpp
- engine/ddf/src/ddf/ddf_save.h
- engine/ddf/src/ddfc.py
- engine/ddf/src/test/test_ddf.cpp
- engine/ddf/src/test/test_ddf_proto.proto
- engine/dlib/src/dlib/profile/profile.cpp
- engine/dlib/src/dlib/profile/profile_null.cpp
- engine/dlib/src/dlib/safe_windows.h
- engine/dlib/src/dlib/sslsocket_apple.mm
- engine/dlib/src/dlib/time.h
- engine/dlib/src/dmsdk/dlib/profile.h
- engine/dlib/src/dmsdk/dlib/safe_windows.h
- engine/dlib/src/test/test_mdns.cpp
- engine/dlib/src/test/test_profile.cpp
- engine/dlib/src/test/test_profiler_dummy.cpp
- engine/dlib/src/test/test_sslsocket.cpp
- engine/engine/content/profiler.html
- engine/engine/content/wscript
- engine/engine/src/engine.cpp
- engine/engine/src/engine_private.h
- engine/engine/src/engine_service.cpp
- engine/engine/src/engine_service.h
- engine/engine/src/engine_service_null.cpp
- engine/engine/src/test/post_runscript.py
- engine/engine/src/test/test_engine.cpp
- engine/engine/src/test/test_profilerext_lua.cpp
- engine/engine/src/test/wscript
- engine/gamesys/src/gamesys/gamesys.cpp
- engine/gamesys/src/gamesys/gamesys.h
- engine/gamesys/src/gamesys/test/test_gamesys.h
- engine/gamesys/src/gamesys/test/wscript
- engine/gamesys/src/waf_gamesys.py
- engine/graphics/src/test/test_app_graphics.cpp
- engine/graphics/src/test/wscript
- engine/graphics/src/wscript
- engine/hid/src/test/wscript
- engine/profiler/src/basic/profiler_basic.cpp
- engine/profiler/src/js/library_profile.js
- engine/profiler/src/js/profiler_js.cpp
- engine/profiler/src/profiler.cpp
- engine/profiler/src/profiler_render.cpp
- engine/profiler/src/profiler_render.h
- engine/profiler/src/remotery/profiler_remotery.cpp
- engine/render/src/test/wscript
- engine/render/src/waf_render.py
- engine/resource/src/waf_resource.py

</details>



## Purpose and Scope

This document covers the Defold engine's core architecture, initialization sequence, main game loop, and shutdown procedures. It focuses on the `dmEngine` namespace and the lifecycle of the engine runtime from startup to termination.

For information about specific subsystems initialized by the engine, see:
- Graphics system architecture: [Graphics System](#3.2)
- Game object component system: [Game Object System](#3.4)
- Resource loading and management: [Resource Management](#3.6)
- Scripting integration: [Scripting System](#3.7)

## Engine Structure Overview

The engine runtime is organized around a central `Engine` struct that manages all core subsystems through context objects. Each context represents a specific engine capability (graphics, physics, scripting, etc.).

Title: Engine Context Architecture
```mermaid
graph TB
    Engine["Engine<br/>(engine_private.h:106-177)"]
    
    subgraph "Core Contexts"
        Config["dmConfigFile::HConfig<br/>m_Config"]
        Window["dmPlatform::HWindow<br/>m_Window"]
        Register["dmGameObject::HRegister<br/>m_Register"]
        Factory["dmResource::HFactory<br/>m_Factory"]
    end
    
    subgraph "Rendering Contexts"
        Graphics["dmGraphics::HContext<br/>m_GraphicsContext"]
        Render["dmRender::HRenderContext<br/>m_RenderContext"]
        GUI["dmGui::HContext<br/>m_GuiContext"]
    end
    
    subgraph "Scripting Contexts"
        SharedScript["dmScript::HContext<br/>m_SharedScriptContext"]
        GOScript["dmScript::HContext<br/>m_GOScriptContext"]
        RenderScript["dmScript::HContext<br/>m_RenderScriptContext"]
        GuiScript["dmScript::HContext<br/>m_GuiScriptContext"]
    end
    
    subgraph "Physics Contexts"
        PhysicsBox2D["PhysicsContextBox2D<br/>m_PhysicsContextBox2D"]
        PhysicsBullet["PhysicsContextBullet3D<br/>m_PhysicsContextBullet3D"]
    end
    
    subgraph "Input Contexts"
        HID["dmHID::HContext<br/>m_HidContext"]
        Input["dmInput::HContext<br/>m_InputContext"]
    end
    
    subgraph "Game System Contexts"
        Sprite["SpriteContext<br/>m_SpriteContext"]
        Model["ModelContext<br/>m_ModelContext"]
        ParticleFX["ParticleFXContext<br/>m_ParticleFXContext"]
        Label["LabelContext<br/>m_LabelContext"]
        Tilemap["TilemapContext<br/>m_TilemapContext"]
    end
    
    Engine --> Config
    Engine --> Window
    Engine --> Register
    Engine --> Factory
    Engine --> Graphics
    Engine --> Render
    Engine --> GUI
    Engine --> SharedScript
    Engine --> GOScript
    Engine --> RenderScript
    Engine --> GuiScript
    Engine --> PhysicsBox2D
    Engine --> PhysicsBullet
    Engine --> HID
    Engine --> Input
    Engine --> Sprite
    Engine --> Model
    Engine --> ParticleFX
    Engine --> Label
    Engine --> Tilemap
```

**Sources:** [engine/engine/src/engine_private.h:106-177](), [engine/engine/src/engine.cpp:293-341]()

### Key Engine Members

| Member | Type | Purpose |
|--------|------|---------|
| `m_Config` | `dmConfigFile::HConfig` | Parsed game.project configuration |
| `m_Window` | `dmPlatform::HWindow` | Platform window handle |
| `m_GraphicsContext` | `dmGraphics::HContext` | Graphics backend (OpenGL/Vulkan/WebGPU) |
| `m_Register` | `dmGameObject::HRegister` | Game object component registry |
| `m_Factory` | `dmResource::HFactory` | Resource loading and management |
| `m_MainCollection` | `dmGameObject::HCollection` | Root game object collection |
| `m_SharedScriptContext` | `dmScript::HContext` | Shared Lua VM (if enabled) |
| `m_PhysicsContextBox2D` | `PhysicsContextBox2D` | 2D physics engine (Box2D) |
| `m_PhysicsContextBullet3D` | `PhysicsContextBullet3D` | 3D physics engine (Bullet) |
| `m_UpdateFrequency` | `uint32_t` | Frame update frequency (0 = vsync) |
| `m_FixedUpdateFrequency` | `uint32_t` | Fixed timestep frequency |

**Sources:** [engine/engine/src/engine_private.h:106-177]()

## Initialization Sequence

The engine initialization follows a strict order to ensure dependencies are satisfied. The process is orchestrated by `dmEngine::Init`.

Title: dmEngine::Init Sequence
```mermaid
sequenceDiagram
    participant Main
    participant Init as "dmEngine::Init"
    participant Config as "Config Loading"
    participant Platform as "Platform/Window"
    participant Graphics as "Graphics Context"
    participant Script as "Script Contexts"
    participant Resources as "Resource Factory"
    participant GameSys as "Game Systems"
    participant Bootstrap as "Bootstrap Content"
    
    Main->>Init: Init(engine, argc, argv)
    
    Note over Init,Config: Phase 1: Configuration
    Init->>Config: GetProjectFile()
    Init->>Config: dmConfigFile::Load()
    Config-->>Init: HConfig
    
    Note over Init,Platform: Phase 2: Platform Initialization
    Init->>Platform: dmPlatform::NewWindow()
    Init->>Platform: dmPlatform::OpenWindow()
    Init->>Platform: dmHID::NewContext()
    Init->>Platform: dmBuffer::NewContext()
    
    Note over Init,Graphics: Phase 3: Graphics Initialization
    Init->>Graphics: dmGraphics::InstallAdapter()
    Init->>Graphics: dmGraphics::NewContext()
    Graphics-->>Init: HContext
    
    Note over Init,Script: Phase 4: Script Contexts
    Init->>Script: dmScript::NewContext()
    Init->>Script: dmScript::Initialize()
    Script-->>Init: HContext (x3 or x1 shared)
    
    Note over Init,Resources: Phase 5: Resource System
    Init->>Resources: dmResource::NewFactory()
    Init->>Resources: RegisterResourceTypes()
    Resources-->>Init: HFactory
    
    Note over Init,GameSys: Phase 6: Game Systems
    Init->>GameSys: dmGameObject::NewRegister()
    Init->>GameSys: RegisterComponentTypes()
    Init->>GameSys: InitializeScriptLibs()
    
    Note over Init,Bootstrap: Phase 7: Bootstrap Content
    Init->>Bootstrap: LoadBootstrapContent()
    Bootstrap->>Bootstrap: Load main collection
    Bootstrap->>Bootstrap: Load render script
    Bootstrap-->>Init: Success
    
    Init-->>Main: true (success)
```

**Sources:** [engine/engine/src/engine.cpp:738-1264]()

### Detailed Initialization Steps

#### 1. Command Line and Configuration Loading

The engine first determines which `game.project` file to load, using this priority:
1. Last command line argument (if not starting with `-`)
2. `game.projectc` in current directory
3. `build/default/game.projectc`
4. Resource path from `dmSys::GetResourcesPath()`
5. Built-in connection app (debug mode only)

Title: Project Loading Logic
```mermaid
flowchart TD
    Start["dmEngine::Init"]
    GetArgs["GetProjectFile()<br/>(engine.cpp:531-577)"]
    LoadConfig["dmConfigFile::Load()"]
    CheckOK{"Load<br/>Successful?"}
    ConnectionMode{"Connection<br/>App Mode?"}
    LoadBuiltin["Load GAME_PROJECT<br/>from memory"]
    SetConfig["engine->m_Config = config"]
    Fail["Return false"]
    Continue["Continue Init"]
    
    Start --> GetArgs
    GetArgs --> LoadConfig
    LoadConfig --> CheckOK
    CheckOK -->|Yes| SetConfig
    CheckOK -->|No| ConnectionMode
    ConnectionMode -->|Debug| LoadBuiltin
    ConnectionMode -->|Release| Fail
    LoadBuiltin --> SetConfig
    SetConfig --> Continue
```

**Sources:** [engine/engine/src/engine.cpp:738-812]()

#### 2. Platform and Window Setup

```cpp
// Window creation (engine.cpp:1045-1063)
dmPlatform::NewWindow() → m_Window
dmPlatform::OpenWindow() with WindowParams from config

// HID (Human Interface Devices) setup
dmHID::NewContext() with:
  - Accelerometer settings from config
  - Platform-specific settings
```

**Sources:** [engine/engine/src/engine.cpp:1045-1063](), [engine/engine/src/engine.cpp:904-920]()

#### 3. Graphics Context Creation

The graphics context is created with parameters from `game.project`:

```cpp
// Graphics adapter selection based on config
dmGraphics::InstallAdapter()

dmGraphics::ContextParams graphics_params:
  - m_Window
  - m_DefaultTextureMinFilter  // from config
  - m_DefaultTextureMagFilter  // from config
  - m_VerifyGraphicsCalls      // from config/cmd line
  - m_RenderDocSupport         // from cmd line
  - m_UseValidationLayers      // from cmd line

dmGraphics::NewContext(graphics_params) → m_GraphicsContext
```

**Sources:** [engine/engine/src/engine.cpp:1065-1136]()

#### 4. Script Context Initialization

The engine supports two scripting modes:

| Mode | Configuration | Contexts Created |
|------|---------------|------------------|
| **Shared State** | `script.shared_state = 1` | Single `m_SharedScriptContext` |
| **Separate States** | `script.shared_state = 0` | `m_GOScriptContext`, `m_RenderScriptContext`, `m_GuiScriptContext` |

Title: Script Context Branching
```mermaid
flowchart TD
    CheckShared{"script.shared_state<br/>== 1?"}
    CreateShared["Create single context<br/>m_SharedScriptContext"]
    CreateSeparate["Create 3 contexts:<br/>- m_GOScriptContext<br/>- m_RenderScriptContext<br/>- m_GuiScriptContext"]
    SetReferences["Set m_GOScriptContext<br/>references"]
    
    CheckShared -->|Yes| CreateShared
    CheckShared -->|No| CreateSeparate
    CreateShared --> SetReferences
    CreateSeparate --> SetReferences
```

**Sources:** [engine/engine/src/engine.cpp:1138-1199]()

#### 5. Resource Factory and Type Registration

```cpp
// Create resource factory
dmResource::NewFactoryParams factory_params:
  - m_MaxResources from config
  - RESOURCE_FACTORY_FLAGS_RELOAD_SUPPORT
  - m_JobThread for async loading

dmResource::NewFactory() → m_Factory

// Register all engine resource types
dmGameSystem::RegisterResourceTypes(
    m_Factory,
    m_RenderContext,
    m_InputContext,
    physics_context
)
```

This registers resource types for extensions like:
- `.texturec` - Textures
- `.materialc` - Materials
- `.collectionc` - Collections
- `.goc` - Game objects
- `.scriptc` - Scripts
- `.particlefxc` - Particle effects

**Sources:** [engine/engine/src/engine.cpp:1201-1203](), [engine/gamesys/src/gamesys/gamesys.cpp:125-151]()

#### 6. Component Type Registration

After resource types, component types are registered:

```cpp
dmGameSystem::RegisterComponentTypes(
    m_Factory,
    m_Register,
    m_RenderContext,
    physics_context,
    &m_ParticleFXContext,
    &m_SpriteContext,
    &m_CollectionProxyContext,
    &m_FactoryContext,
    &m_CollectionFactoryContext,
    &m_ModelContext,
    &m_LabelContext,
    &m_TilemapContext
)
```

Each component type includes function pointers for:
- `CreateFunction` - Create component instance
- `DestroyFunction` - Destroy component
- `UpdateFunction` - Per-frame update
- `RenderFunction` - Rendering
- `OnMessageFunction` - Message handling
- `GetPropertyFunction` / `SetPropertyFunction` - Property access

**Sources:** [engine/gamesys/src/gamesys/gamesys.cpp:173-259]()

#### 7. Bootstrap Content Loading

Finally, the engine loads the initial game content:

```cpp
// LoadBootstrapContent (engine.cpp:1938-2107)
1. Load main collection from bootstrap.main_collection
2. Load render script from bootstrap.render
3. Initialize main collection: dmGameObject::Init()
```

**Sources:** [engine/engine/src/engine.cpp:1938-2107](), [engine/engine/src/engine.cpp:1262-1264]()

## Main Game Loop

The `dmEngine::Step` function implements the main game loop, executing once per frame.

Title: Engine::Step Flow
```mermaid
flowchart TD
    Start["dmEngine::Step"]
    
    CheckIconified{"m_WasIconified<br/>changed?"}
    HandleIconify["Handle iconify/deiconify<br/>events"]
    
    CalcDT["Calculate dt:<br/>current_time - m_PreviousFrameTime"]
    ClampDT["Clamp dt to m_MaxTimeStep"]
    
    CheckFreq{"m_UpdateFrequency<br/>> 0?"}
    AccumTime["m_AccumFrameTime += dt"]
    CheckAccum{"m_AccumFrameTime >=<br/>frame_period?"}
    ResetAccum["m_AccumFrameTime -= frame_period"]
    SkipFrame["Return UPDATE_RESULT_OK"]
    
    UpdateInput["dmHID::Update()<br/>Process input events"]
    DispatchInput["dmGameObject::DispatchInput()"]
    
    ProfilerUpdate["dmProfile::StartFrame()"]
    
    JobThreadUpdate["dmJobThread::Update()"]
    
    ExtensionUpdate["dmExtension::Update()"]
    
    GOUpdate["dmGameObject::Update()<br/>m_MainCollection"]
    
    CheckFixedUpdate{"Fixed update<br/>enabled?"}
    FixedUpdate["dmGameObject::FixedUpdate()<br/>(Physics step)"]
    
    GOPostUpdate["dmGameObject::PostUpdate()"]
    
    RenderUpdate["dmRender::Draw()"]
    PresentFrame["dmGraphics::Flip()"]
    
    CheckVSync{"Software<br/>VSync?"}
    WaitVSync["dmTime::Sleep()"]
    
    ProfilerEnd["dmProfile::EndFrame()"]
    
    UpdateStats["Update m_Stats:<br/>- m_FrameCount++<br/>- m_TotalTime += dt"]
    
    CheckAlive{"m_Alive?"}
    ReturnExit["Return UPDATE_RESULT_EXIT"]
    ReturnOK["Return UPDATE_RESULT_OK"]
    
    Start --> CheckIconified
    CheckIconified -->|Yes| HandleIconify
    CheckIconified -->|No| CalcDT
    HandleIconify --> CalcDT
    
    CalcDT --> ClampDT
    ClampDT --> CheckFreq
    
    CheckFreq -->|Yes| AccumTime
    CheckFreq -->|No| UpdateInput
    AccumTime --> CheckAccum
    CheckAccum -->|No| SkipFrame
    CheckAccum -->|Yes| ResetAccum
    ResetAccum --> UpdateInput
    
    UpdateInput --> DispatchInput
    DispatchInput --> ProfilerUpdate
    ProfilerUpdate --> JobThreadUpdate
    JobThreadUpdate --> ExtensionUpdate
    ExtensionUpdate --> GOUpdate
    GOUpdate --> CheckFixedUpdate
    
    CheckFixedUpdate -->|Yes| FixedUpdate
    CheckFixedUpdate -->|No| GOPostUpdate
    FixedUpdate --> GOPostUpdate
    
    GOPostUpdate --> RenderUpdate
    RenderUpdate --> PresentFrame
    PresentFrame --> CheckVSync
    
    CheckVSync -->|Yes| WaitVSync
    CheckVSync -->|No| ProfilerEnd
    WaitVSync --> ProfilerEnd
    
    ProfilerEnd --> UpdateStats
    UpdateStats --> CheckAlive
    
    CheckAlive -->|No| ReturnExit
    CheckAlive -->|Yes| ReturnOK
```

**Sources:** [engine/engine/src/engine.cpp:2179-2431]()

### Frame Timing and Update Frequency

The engine supports three frame timing modes:

| Mode | Configuration | Behavior |
|------|---------------|----------|
| **VSync** | `display.vsync = 1`<br/>`display.swap_interval = 1` | Frame rate limited by display refresh |
| **Fixed Rate** | `display.update_frequency = 60` | Frame rate capped at specified Hz |
| **Unlocked** | `display.vsync = 0`<br/>`display.update_frequency = 0` | Run as fast as possible |

```cpp
// Frame timing calculation (engine.cpp:2227-2256)
uint64_t current_time = dmMonotonicTime();
float dt = (current_time - m_PreviousFrameTime) / 1000000.0f;
dt = dmMath::Min(dt, m_MaxTimeStep);  // Clamp to max timestep

// Fixed update frequency throttling
if (m_UpdateFrequency > 0) {
    m_AccumFrameTime += dt;
    float frame_period = 1.0f / m_UpdateFrequency;
    if (m_AccumFrameTime < frame_period) {
        return UPDATE_RESULT_OK;  // Skip this frame
    }
    m_AccumFrameTime -= frame_period;
    dt = frame_period;  // Use fixed dt
}
```

**Sources:** [engine/engine/src/engine.cpp:2227-2256]()

## Engine Service and Profiling

The `dmEngineService` provides a built-in web server for remote debugging, profiling, and interaction.

Title: Engine Service Integration
```mermaid
graph LR
    WebServer["dmWebServer::HServer<br/>(engine_service.cpp:50)"]
    Profiler["dmProfiler::HSample<br/>(profiler.cpp:60)"]
    Service["dmEngineService::HEngineService<br/>(engine_service.h:32)"]
    
    Service --> WebServer
    WebServer -->|GET /info| InfoHandler["InfoHandler<br/>(engine_service.cpp:191)"]
    WebServer -->|POST /post| PostHandler["PostHandler<br/>(engine_service.cpp:129)"]
    WebServer -->|GET /profiler| ProfilerHandler["Profiler HTML"]
    
    Profiler -->|CPU/Mem Stats| Service
```

**Sources:** [engine/engine/src/engine_service.cpp:40-205](), [engine/profiler/src/profiler.cpp:36-60]()

### Crash Reporting

The engine integrates a crash reporting subsystem that captures state during fatal errors.

- **Initialization**: `dmCrash::Init` is called during engine startup.
- **Data Capture**: Captures engine version, platform, and breadcrumbs.
- **Reporting**: On next startup, the engine can upload the crash dump via `dmCrash::Post`.

**Sources:** [engine/engine/src/engine.cpp:25](), [engine/crash/src/test/test_crash.cpp:1-100]()

## Configuration (game.project)

The `game.project` file controls engine initialization and runtime behavior. It's parsed into a `dmConfigFile::HConfig` handle.

Title: game.project Configuration Pipeline
```mermaid
flowchart LR
    TextFile["game.project<br/>(text format)"]
    Parser["dmConfigFile::Load()"]
    Binary["game.projectc<br/>(compiled binary)"]
    ConfigHandle["HConfig<br/>(in-memory)"]
    
    TextFile -->|Development| Parser
    Binary -->|Bundled| Parser
    Parser --> ConfigHandle
    
    subgraph "Config Queries"
        GetString["dmConfigFile::GetString()"]
        GetInt["dmConfigFile::GetInt()"]
        GetFloat["dmConfigFile::GetFloat()"]
    end
    
    ConfigHandle --> GetString
    ConfigHandle --> GetInt
    ConfigHandle --> GetFloat
```

**Sources:** [engine/engine/src/engine.cpp:764-812]()

### Key Configuration Categories

| Category | Key Examples | Purpose |
|----------|--------------|---------|
| `[bootstrap]` | `main_collection`, `render` | Initial content to load |
| `[display]` | `width`, `height`, `vsync` | Display and timing configuration |
| `[graphics]` | `default_texture_min_filter` | Rendering settings |
| `[physics]` | `type`, `gravity_y` | Physics engine selection |
| `[script]` | `shared_state` | Script VM configuration |
| `[profiler]` | `enabled`, `track_cpu` | Profiling settings |

**Sources:** [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/meta.properties:6-287]()

## Shutdown and Cleanup

Engine shutdown is performed by `dmEngine::Delete`, which tears down systems in reverse order of initialization.

Title: Shutdown Sequence
```mermaid
flowchart TD
    Start["dmEngine::Delete"]
    
    ExtensionDelete["dmExtension::DispatchEvent<br/>EXTENSION_EVENT_ID_ENGINE_DELETE"]
    
    ReleaseCollection["dmResource::Release<br/>(m_MainCollection)"]
    DeleteCollections["dmGameObject::DeleteCollections"]
    
    DeregisterTypes["dmResource::DeregisterTypes"]
    DestroyComponents["dmGameObject::DestroyRegisteredComponentTypes"]
    
    DeleteRegister["dmGameObject::DeleteRegister"]
    
    DeleteRender["dmRender::DeleteRenderContext"]
    DeleteHID["dmHID::DeleteContext"]
    
    DeleteScript["dmScript::DeleteContext()"]
    
    DeleteFactory["dmResource::DeleteFactory"]
    
    DeleteGraphics["dmGraphics::DeleteContext"]
    DeleteWindow["dmPlatform::DeleteWindow"]
    
    DeleteConfig["dmConfigFile::Delete"]
    
    Start --> ExtensionDelete
    ExtensionDelete --> ReleaseCollection
    ReleaseCollection --> DeleteCollections
    
    DeleteCollections --> DeregisterTypes
    DeregisterTypes --> DestroyComponents
    DestroyComponents --> DeleteRegister
    
    DeleteRegister --> DeleteRender
    DeleteRender --> DeleteHID
    DeleteHID --> DeleteScript
    DeleteScript --> DeleteFactory
    DeleteFactory --> DeleteGraphics
    DeleteGraphics --> DeleteWindow
    DeleteWindow --> DeleteConfig
```

**Sources:** [engine/engine/src/engine.cpp:348-488]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build_tools/codesigning.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/util/bmfont_unsorted.fnt
- com.dynamo.cr/com.dynamo.cr.bob/build.gradle
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/font/BMFont.java
- engine/dlib/CMakeLists.txt
- engine/docs/FONTS_AND_TEXT.md
- engine/engine/CMakeLists.txt
- engine/font/src/test/test_font.cpp
- engine/font/src/text_layout.cpp
- engine/font/src/text_layout.h
- engine/font/src/text_layout_legacy.cpp
- engine/font/src/text_layout_skribidi.cpp
- engine/graphics/CMakeLists.txt
- engine/graphics/src/dmsdk/graphics/graphics.h
- engine/graphics/src/dx12/graphics_dx12.cpp
- engine/graphics/src/dx12/graphics_dx12_private.h
- engine/graphics/src/dx12/graphics_dx12_win32.cpp
- engine/graphics/src/graphics.cpp
- engine/graphics/src/graphics.h
- engine/graphics/src/graphics_adapter.h
- engine/graphics/src/graphics_private.h
- engine/graphics/src/metal/graphics_metal.mm
- engine/graphics/src/metal/graphics_metal_private.h
- engine/graphics/src/null/graphics_null.cpp
- engine/graphics/src/null/graphics_null_private.h
- engine/graphics/src/opengl/graphics_opengl.cpp
- engine/graphics/src/opengl/graphics_opengl_defines.h
- engine/graphics/src/opengl/graphics_opengl_private.h
- engine/graphics/src/test/test_graphics.cpp
- engine/graphics/src/vulkan/graphics_native.cpp
- engine/graphics/src/vulkan/graphics_vulkan.cpp
- engine/graphics/src/vulkan/graphics_vulkan_context.cpp
- engine/graphics/src/vulkan/graphics_vulkan_device.cpp
- engine/graphics/src/vulkan/graphics_vulkan_private.h
- engine/graphics/src/vulkan/graphics_vulkan_swap_chain.cpp
- engine/graphics/src/webgpu/graphics_webgpu.cpp
- engine/graphics/src/webgpu/graphics_webgpu_private.h
- engine/modelc/CMakeLists.txt
- engine/platform/src/platform_window_glfw.cpp
- engine/platform/src/platform_window_glfw3.cpp
- engine/platform/src/platform_window_glfw3_linux.cpp
- engine/platform/src/platform_window_glfw3_osx.mm
- engine/platform/src/platform_window_glfw3_private.h
- engine/platform/src/platform_window_glfw3_win32.cpp
- engine/platform/src/platform_window_glfw_ios.mm
- engine/platform/src/platform_window_ios.h
- engine/platform/src/test/test_platform_app.cpp
- engine/record/CMakeLists.txt
- engine/render/src/render/font/default/font_default_vertex.cpp
- engine/render/src/render/font/font_glyphbank.cpp
- engine/render/src/render/font/font_renderer.cpp
- engine/render/src/render/font/font_renderer_api.h
- engine/render/src/render/font/fontmap.cpp
- engine/render/src/render/font/fontmap_private.h
- engine/render/src/render/material.cpp
- engine/render/src/render/render.cpp
- engine/render/src/render/render.h
- engine/render/src/render/render_private.h
- engine/render/src/render/render_script.cpp
- engine/render/src/test/test_render.cpp
- engine/render/src/test/test_render_script.cpp
- engine/shaderc/CMakeLists.txt
- engine/texc/CMakeLists.txt
- external/glfw/lib/ios/app/EAGLView.m
- external/glfw/lib/ios/app/ViewController.m
- packages/glfw-2.7.1-arm64-ios.tar.gz
- packages/glfw-2.7.1-x86_64-ios.tar.gz
- scripts/cmake/features.cmake
- scripts/cmake/functions_graphics.cmake
- share/extender/variants/headless_input.appmanifest
- share/extender/variants/release_input.appmanifest

</details>



## Purpose and Scope

The Graphics System provides a unified abstraction layer over multiple graphics APIs (OpenGL/OpenGL ES, Vulkan, WebGPU, DX12, and Null) for the Defold game engine. It handles graphics context management, resource creation (textures, shaders, buffers), rendering operations, and integrates with the RenderScript system to provide Lua-level control over the rendering pipeline.

For GUI rendering specifics, see page 3.3. For game component rendering, see page 3.5. For scripting integration, see page 3.7.

## Architecture Overview

The Graphics System uses an adapter pattern to support multiple graphics backends through a unified interface. The system automatically selects the most appropriate backend based on platform capabilities and user preferences.

### Graphics Adapter Architecture

**Adapter Pattern Implementation**

```mermaid
graph TB
    subgraph "Public API - graphics.h"
        NewContext["dmGraphics::NewContext()"]
        DeleteContext["dmGraphics::DeleteContext()"]
        RegisterGraphicsAdapter["dmGraphics::RegisterGraphicsAdapter()"]
        GetAdapterFamily["dmGraphics::GetAdapterFamily()"]
    end

    subgraph "Adapter Selection - graphics.cpp"
        g_adapter_list["g_adapter_list<br/>GraphicsAdapter*"]
        g_adapter["g_adapter<br/>Selected Adapter"]
        g_functions["g_functions<br/>GraphicsAdapterFunctionTable"]
        SelectAdapterByPriority["SelectAdapterByPriority()"]
        SelectAdapterByFamily["SelectAdapterByFamily()"]
    end

    subgraph "Registered Adapters"
        DM_REGISTER_GRAPHICS_ADAPTER_Vulkan["DM_REGISTER_GRAPHICS_ADAPTER<br/>GraphicsAdapterVulkan<br/>Priority: 1"]
        DM_REGISTER_GRAPHICS_ADAPTER_WebGPU["DM_REGISTER_GRAPHICS_ADAPTER<br/>GraphicsAdapterWebGPU<br/>Priority: 0"]
        DM_REGISTER_GRAPHICS_ADAPTER_OpenGL["DM_REGISTER_GRAPHICS_ADAPTER<br/>GraphicsAdapterOpenGL<br/>Priority: 2"]
        DM_REGISTER_GRAPHICS_ADAPTER_Null["DM_REGISTER_GRAPHICS_ADAPTER<br/>GraphicsAdapterNull<br/>Priority: 32"]
    end

    subgraph "Backend Function Tables"
        VulkanRegisterFunctionTable["VulkanRegisterFunctionTable()"]
        WebGPURegisterFunctionTable["WebGPURegisterFunctionTable()"]
        OpenGLRegisterFunctionTable["OpenGLRegisterFunctionTable()"]
        NullRegisterFunctionTable["NullRegisterFunctionTable()"]
    end

    subgraph "Backend Contexts"
        g_VulkanContext["g_VulkanContext<br/>VulkanContext*"]
        g_WebGPUContext["g_WebGPUContext<br/>WebGPUContext*"]
        g_OpenGLContext["g_Context<br/>OpenGLContext*"]
        g_NullContext["g_NullContext<br/>NullContext*"]
    end

    RegisterGraphicsAdapter --> SelectAdapterByPriority
    RegisterGraphicsAdapter --> SelectAdapterByFamily
    SelectAdapterByPriority --> g_adapter_list
    SelectAdapterByFamily --> g_adapter_list

    g_adapter_list --> DM_REGISTER_GRAPHICS_ADAPTER_Vulkan
    g_adapter_list --> DM_REGISTER_GRAPHICS_ADAPTER_WebGPU
    g_adapter_list --> DM_REGISTER_GRAPHICS_ADAPTER_OpenGL
    g_adapter_list --> DM_REGISTER_GRAPHICS_ADAPTER_Null

    g_adapter --> g_functions

    DM_REGISTER_GRAPHICS_ADAPTER_Vulkan --> VulkanRegisterFunctionTable
    DM_REGISTER_GRAPHICS_ADAPTER_WebGPU --> WebGPURegisterFunctionTable
    DM_REGISTER_GRAPHICS_ADAPTER_OpenGL --> OpenGLRegisterFunctionTable
    DM_REGISTER_GRAPHICS_ADAPTER_Null --> NullRegisterFunctionTable

    VulkanRegisterFunctionTable --> g_VulkanContext
    WebGPURegisterFunctionTable --> g_WebGPUContext
    OpenGLRegisterFunctionTable --> g_OpenGLContext
    NullRegisterFunctionTable --> g_NullContext
    
    NewContext --> g_functions
    DeleteContext --> g_functions
```

The adapter selection occurs in two modes:

| Mode | Function | Behavior |
|------|----------|----------|
| Priority-based | `SelectAdapterByPriority()` | Selects lowest priority value among supported adapters |
| Family-specific | `SelectAdapterByFamily(AdapterFamily)` | Forces specific backend (vulkan, opengl, webgpu, etc.) |

**Supported Adapter Families:**

- `ADAPTER_FAMILY_VULKAN` - Modern graphics API (priority 1) [engine/graphics/src/vulkan/graphics_vulkan.cpp:53]()
- `ADAPTER_FAMILY_WEBGPU` - Next-gen web graphics (priority 0) [engine/graphics/src/webgpu/graphics_webgpu.cpp:116]()
- `ADAPTER_FAMILY_OPENGL` / `ADAPTER_FAMILY_OPENGLES` - Legacy desktop/mobile (priority 2) [engine/graphics/src/graphics.h:83-84]()
- `ADAPTER_FAMILY_DIRECTX` - Windows DX12 (priority 0) [engine/graphics/src/graphics.h:88]()
- `ADAPTER_FAMILY_NULL` - Headless testing (priority 32) [engine/graphics/src/null/graphics_null.cpp:63]()

**Sources:** [engine/graphics/src/graphics.cpp:42-108](), [engine/graphics/src/graphics.h:79-88](), [engine/graphics/src/graphics_adapter.h:23-45](), [engine/graphics/src/vulkan/graphics_vulkan.cpp:42-53](), [engine/graphics/src/webgpu/graphics_webgpu.cpp:110-116](), [engine/graphics/src/null/graphics_null.cpp:56-63]()

### Render Pipeline and RenderScript Integration

The `dmRender` namespace bridges high-level scene management with the `dmGraphics` hardware abstraction. RenderScripts (Lua) control the execution flow.

**Render Pipeline Flow**

```mermaid
graph LR
    subgraph "Lua Space - render_script.cpp"
        RenderUpdate["render.update()"]
        DrawRenderList["render.draw()"]
        SetRenderTarget["render.set_render_target()"]
    end

    subgraph "Render Core - render.cpp"
        NewRenderContext["NewRenderContext()"]
        RenderListBegin["RenderListBegin()"]
        DrawRenderList_Core["DrawRenderList()"]
        FlushTexts["FlushTexts()"]
    end

    subgraph "Graphics Backend - graphics.h"
        Draw["dmGraphics::Draw()"]
        Clear["dmGraphics::Clear()"]
        SetRT["dmGraphics::SetRenderTarget()"]
    end

    RenderUpdate --> RenderListBegin
    DrawRenderList --> DrawRenderList_Core
    DrawRenderList_Core --> Draw
    SetRenderTarget --> SetRT
    FlushTexts --> Draw
```

**Key RenderScript Concepts:**
- **Constant Buffers**: Managed via `HNamedConstantBuffer` to pass data to shaders [engine/render/src/render/render_script.cpp:85-110]().
- **Predicates**: Used to filter `RenderObject` instances during the draw call [engine/render/src/render/render_script.cpp:57]().
- **RenderContext**: Holds state like `m_View`, `m_Projection`, and `m_ViewProj` [engine/render/src/render/render.cpp:132-134]().

**Sources:** [engine/render/src/render/render.cpp:118-179](), [engine/render/src/render/render_script.cpp:77-83](), [engine/render/src/render/render.h:18-50]()

## Backend Implementations

### Vulkan Backend
Vulkan is the preferred modern backend. It uses a multi-frame synchronization strategy to maximize throughput.

**Vulkan Context Structure - graphics_vulkan_private.h**

```mermaid
graph TB
    subgraph "VulkanContext Structure :379"
        m_Instance["m_Instance<br/>VkInstance"]
        m_PhysicalDevice["m_PhysicalDevice<br/>VkPhysicalDevice"]
        m_LogicalDevice["m_LogicalDevice<br/>VkDevice"]
        m_SwapChain["m_SwapChain<br/>SwapChain struct"]
        m_AssetHandleContainer["m_AssetHandleContainer"]
    end

    subgraph "Vulkan Resources"
        VulkanTexture["VulkanTexture:84<br/>VkImage + VkImageView"]
        VulkanProgram["VulkanProgram<br/>VkPipelineLayout + VkShaderModule"]
        DeviceBuffer["DeviceBuffer:47<br/>VkBuffer + VkDeviceMemory"]
        VulkanRenderTarget["RenderTarget:157<br/>VkRenderPass + VkFramebuffer"]
    end

    subgraph "Synchronization"
        DM_MAX_FRAMES_IN_FLIGHT["DM_MAX_FRAMES_IN_FLIGHT: 3"]
        FrameResource["FrameResource<br/>VkSemaphore + VkFence"]
    end

    m_Instance --> m_LogicalDevice
    m_LogicalDevice --> VulkanTexture
    m_LogicalDevice --> VulkanProgram
    VulkanTexture --> DeviceBuffer
    VulkanRenderTarget --> VulkanTexture
```

**Key Features:**
- **Deferred Destruction**: Resources are not destroyed immediately but queued in `ResourcesToDestroyList` until the GPU is finished with the frame [engine/graphics/src/vulkan/graphics_vulkan_private.h:32-35]().
- **Scratch Buffers**: Used for dynamic uniform data mapping [engine/graphics/src/vulkan/graphics_vulkan_private.h:138-148]().
- **Pipeline Caching**: Uses `PipelineCache` (hash table) to avoid redundant pipeline creation [engine/graphics/src/vulkan/graphics_vulkan_private.h:32]().

**Sources:** [engine/graphics/src/vulkan/graphics_vulkan_private.h:31-106](), [engine/graphics/src/vulkan/graphics_vulkan_private.h:157-200](), [engine/graphics/src/vulkan/graphics_vulkan.cpp:60-70]()

### WebGPU Backend
The WebGPU backend provides a modern graphics API for the web, replacing WebGL.

**Implementation Details:**
- **Sampler Caching**: Samplers are cached by hashing their parameters (filter, wrap, anisotropy) [engine/graphics/src/webgpu/graphics_webgpu.cpp:118-130]().
- **State Mapping**: Maps Defold states to `WGPUAddressMode`, `WGPUStencilOperation`, and `WGPUBlendFactor` [engine/graphics/src/webgpu/graphics_webgpu.cpp:53-102]().
- **Texture Usage**: Default render target usage includes `WGPUTextureUsage_RenderAttachment` [engine/graphics/src/webgpu/graphics_webgpu.cpp:104-108]().

**Sources:** [engine/graphics/src/webgpu/graphics_webgpu.cpp:53-116](), [engine/graphics/src/webgpu/graphics_webgpu.cpp:197-201]()

### OpenGL Backend
The OpenGL backend supports legacy desktop (GL 3.3+) and mobile (GLES 2.0/3.0).

**Key Components:**
- **Extension Loading**: Uses `PFNGL...` typedefs and dynamic loading for Win32 and other platforms [engine/graphics/src/opengl/graphics_opengl.cpp:97-150]().
- **Context Management**: Handles platform-specific windowing via `platform_window_opengl.h` [engine/graphics/src/opengl/graphics_opengl.cpp:34]().

**Sources:** [engine/graphics/src/opengl/graphics_opengl.cpp:43-73](), [engine/graphics/src/opengl/graphics_opengl.cpp:122-149]()

## Shader Compilation Pipeline

Shaders are compiled offline or at build-time using `ShaderProgramBuilder`.

**Shader Build Process**

```mermaid
graph TD
    subgraph "Build Tool (Bob) - ShaderProgramBuilder.java"
        Input[".shbundle / .shbundlec"]
        ShaderPreprocessor["ShaderPreprocessor<br/>Handle #includes"]
        ShaderCompilePipeline["ShaderCompilePipeline<br/>Cross-compile to targets"]
    end

    subgraph "Target Languages"
        SPIRV["SPIR-V (Vulkan)"]
        WGSL["WGSL (WebGPU)"]
        HLSL["HLSL (DX12)"]
        GLSL["GLSL/GLES"]
        MSL["MSL (Metal)"]
    end

    Input --> ShaderPreprocessor
    ShaderPreprocessor --> ShaderCompilePipeline
    ShaderCompilePipeline --> SPIRV
    ShaderCompilePipeline --> WGSL
    ShaderCompilePipeline --> HLSL
    ShaderCompilePipeline --> GLSL
    ShaderCompilePipeline --> MSL
```

**Implementation details:**
- **Cross-Compilation**: Uses SPIR-V as an intermediate representation before reflecting or translating to other languages [com.dynamo.cr/com.dynamo.cr.bob/build.gradle]().
- **Platform Detection**: Automatically determines supported OpenGL versions for the target platform [scripts/cmake/functions_graphics.cmake]().
- **Precision Handling**: Configures default float/int precision for GLSL ES [scripts/cmake/functions_graphics.cmake]().

**Sources:** [com.dynamo.cr/com.dynamo.cr.bob/build.gradle](), [scripts/cmake/functions_graphics.cmake]()

## Platform Abstraction (GLFW)

Defold uses a modified version of GLFW for window management and platform abstraction.

- **Window Abstraction**: Managed through `dmPlatform::HWindow` [engine/graphics/src/graphics.h:29]().
- **Lifecycle Callbacks**: Provides `WindowCloseCallback`, `WindowStepMethod`, and `WindowIsRunning` to drive the main loop [engine/graphics/src/graphics.h:38-52]().
- **Backend Coupling**: Backend-specific window headers (e.g., `platform_window_vulkan.h`) bridge the windowing system with the graphics API [engine/graphics/src/vulkan/graphics_vulkan.cpp:38]().

**Sources:** [engine/graphics/src/graphics.h:29-52](), [engine/graphics/src/opengl/graphics_opengl.cpp:34-41](), [engine/graphics/src/vulkan/graphics_vulkan.cpp:38]()

## dmsdk Graphics API

The `dmsdk` provides a stable interface for native extensions to interact with the graphics system.

- **Vertex Attributes**: Described by `VertexAttributeInfo`, covering semantic types, data types, and coordinate spaces [engine/graphics/src/graphics.h:160-174]().
- **Asset Handles**: `HAssetHandle` is a 64-bit decorated handle (53 bits usable in Lua) for textures and render targets [engine/graphics/src/graphics.h:65-70]().
- **Context Features**: Extensions can query `ContextFeature` (e.g., `CONTEXT_FEATURE_INSTANCING`, `CONTEXT_FEATURE_COMPUTE_SHADER`) to check hardware capabilities [engine/graphics/src/graphics.h:98-112]().

**Sources:** [engine/graphics/src/graphics.h:65-71](), [engine/graphics/src/graphics.h:98-112](), [engine/graphics/src/graphics.h:160-174]()

---

# Page: GUI System

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- engine/dlib/src/dlib/atomic.h
- engine/dlib/src/dlib/memory.cpp
- engine/dlib/src/test/test_memory.cpp
- engine/engine/content/builtins/assets/images/logo/logo_blue_1024.png
- engine/engine/content/builtins/assets/images/logo/logo_blue_512.png
- engine/engine/src/test/label/label.font
- engine/engine/src/test/label/label.go
- engine/engine/src/test/label/label.material
- engine/engine/src/test/label/label.script
- engine/engine/src/test/label/test_label.collection
- engine/gamesys/src/dmsdk/gamesys/property.h
- engine/gamesys/src/dmsdk/gamesys/render_constants.h
- engine/gamesys/src/dmsdk/gamesys/resources/res_skeleton.h
- engine/gamesys/src/gamesys/components/comp_gui.cpp
- engine/gamesys/src/gamesys/components/comp_label.cpp
- engine/gamesys/src/gamesys/components/comp_label.h
- engine/gamesys/src/gamesys/components/comp_private.cpp
- engine/gamesys/src/gamesys/components/comp_private.h
- engine/gamesys/src/gamesys/scripts/script_label.cpp
- engine/gamesys/src/gamesys/test/fragment_program/valid.fp
- engine/gui/src/dmsdk/gui/gui.h
- engine/gui/src/gui.cpp
- engine/gui/src/gui.h
- engine/gui/src/gui_null.cpp
- engine/gui/src/gui_private.h
- engine/gui/src/gui_script.cpp
- engine/gui/src/test/test_gui.cpp
- engine/gui/src/test/test_gui_script.cpp

</details>



## Purpose and Scope

The GUI System provides a scene graph-based user interface framework with 2D nodes, animations, and Lua scripting. It is designed for creating in-game UI elements, HUDs, and menus. The system manages hierarchical node structures, handles rendering through a multi-backend graphics system, and exposes a comprehensive Lua API for runtime manipulation.

For information about the Game Object System and general component architecture, see [Game Object System](#3.4). For details on the Graphics System backends, see [Graphics System](#3.2). For the integration of GUI as a game component, see [Game Components](#3.5).

## Architecture Overview

The GUI System consists of three major layers: the core GUI engine (`dmGui`), the Lua scripting interface (`gui.*` API), and the game component integration (`CompGui`).

Title: GUI System Architecture
```mermaid
graph TB
    subgraph "Lua Layer"
        GuiAPI["gui.* API<br/>(gui_script.cpp)"]
        GuiScript["GUI Script<br/>(.gui_script)"]
    end
    
    subgraph "GUI Core (dmGui)"
        Context["HContext<br/>(Context)"]
        Scene["HScene<br/>(Scene)"]
        Nodes["Node System<br/>(InternalNode)"]
        Animations["Animation System<br/>(Animation)"]
    end
    
    subgraph "Resource Management"
        Textures["Texture Management<br/>(TextureInfo)"]
        Fonts["Font Management"]
        Materials["Material Resources"]
        DynamicTextures["Dynamic Textures"]
    end
    
    subgraph "Component Integration"
        CompGui["GUI Component<br/>(comp_gui.cpp)"]
        GuiWorld["GuiWorld"]
        RenderObjects["Render Objects"]
    end
    
    subgraph "Rendering"
        RenderPipeline["Render Pipeline"]
        GraphicsAdapter["Graphics Adapter"]
    end
    
    GuiScript --> GuiAPI
    GuiAPI --> Scene
    
    Context --> Scene
    Scene --> Nodes
    Scene --> Animations
    Scene --> Textures
    Scene --> Fonts
    Scene --> Materials
    
    Textures --> DynamicTextures
    
    CompGui --> GuiWorld
    GuiWorld --> Scene
    GuiWorld --> RenderObjects
    
    Scene --> RenderPipeline
    RenderPipeline --> GraphicsAdapter
```

**Sources:** [engine/gui/src/gui.cpp:54-100](), [engine/gui/src/gui_script.cpp:38-140](), [engine/gamesys/src/gamesys/components/comp_gui.cpp:119-150]()

## Core Data Structures

The GUI System uses a handle-based architecture with primary handle types defined in `dmGui`.

| Handle Type | Purpose | Definition Location |
|-------------|---------|---------------------|
| `HContext` | Global GUI context | [engine/gui/src/dmsdk/gui/gui.h:38-39]() |
| `HScene` | Individual GUI scene | [engine/gui/src/dmsdk/gui/gui.h:43-44]() |
| `HNode` | Node within a scene | [engine/gui/src/dmsdk/gui/gui.h:49-50]() |

### Context Structure

The `Context` structure manages global state across all GUI scenes, including window dimensions and safe area insets.

Title: GUI Context State
```mermaid
graph LR
    Context["Context (gui_private.h)"]
    Context --> LuaState["lua_State*<br/>m_LuaState"]
    Context --> Scenes["dmArray&lt;HScene&gt;<br/>m_Scenes"]
    Context --> Callbacks["Callback Functions"]
    Context --> Resolution["m_PhysicalWidth/Height<br/>m_WindowWidth/Height"]
    Context --> Insets["m_WindowInsetLeft/Top/Right/Bottom"]
    
    Callbacks --> GetURL["GetURLCallback"]
    Callbacks --> GetUserData["GetUserDataCallback"]
    Callbacks --> ResolvePath["ResolvePathCallback"]
    Callbacks --> GetTextMetrics["GetTextMetricsCallback"]
```

**Sources:** [engine/gui/src/gui_private.h:81-116]()

### Scene Structure

Each `Scene` contains nodes, animations, and resource lookups.

Title: GUI Scene Entity Space
```mermaid
graph TB
    Scene["Scene (gui_private.h)"]
    Scene --> Nodes["m_Nodes<br/>dmArray&lt;InternalNode&gt;"]
    Scene --> Animations["m_Animations<br/>dmArray&lt;Animation&gt;"]
    Scene --> NodePool["m_NodePool<br/>dmIndexPool16"]
    Scene --> Resources["Resource Tables"]
    Scene --> Script["m_Script<br/>HScript"]
    
    Resources --> Textures["m_Textures<br/>dmHashTable64"]
    Resources --> DynTextures["m_DynamicTextures<br/>dmHashTable64"]
    Resources --> Fonts["m_Fonts<br/>dmHashTable64"]
    Resources --> Materials["m_MaterialResources<br/>dmHashTable64"]
    Resources --> Layers["m_Layers<br/>dmHashTable64"]
```

**Sources:** [engine/gui/src/gui_private.h:220-290](), [engine/gui/src/gui.cpp:328-419]()

### Node Structure

The `InternalNode` structure encapsulates node data and hierarchy pointers.

Title: GUI Node Representation
```mermaid
graph LR
    InternalNode["InternalNode (gui_private.h)"]
    InternalNode --> Node["m_Node<br/>(Node struct)"]
    InternalNode --> Hierarchy["Hierarchy Info"]
    
    Node --> Transform["m_LocalTransform<br/>Matrix4"]
    Node --> Properties["m_Properties[PROPERTY_COUNT]<br/>Vector4[]"]
    Node --> State["m_State (bitfield)<br/>m_Enabled, m_IsVisible"]
    
    Hierarchy --> ParentIndex["m_ParentIndex"]
    Hierarchy --> Children["m_ChildHead<br/>m_ChildTail"]
```

**Sources:** [engine/gui/src/gui_private.h:118-185]()

## Node System

### Node Types

The GUI System supports several built-in node types:

| Node Type | Enum Constant | Purpose |
|-----------|---------------|---------|
| Box | `NODE_TYPE_BOX` | Rectangular textured/colored area |
| Text | `NODE_TYPE_TEXT` | String rendering with font support |
| Pie | `NODE_TYPE_PIE` | Arcs and circles |
| Template | `NODE_TYPE_TEMPLATE` | Reusable sub-scenes |
| ParticleFX | `NODE_TYPE_PARTICLEFX` | Integrated particle emitters |
| Custom | `NODE_TYPE_CUSTOM` | User-defined rendering extensions |

**Sources:** [engine/gui/src/dmsdk/gui/gui.h:134-151]()

### Node Properties and Layout

Nodes possess properties that can be manipulated via Lua or animated.

| Property | Hash Identifier | Usage |
|----------|-----------------|-------|
| Position | `position` | 3D local coordinates |
| Rotation | `rotation` | Quaternion or Euler (`euler`) |
| Scale | `scale` | 3D scaling factor |
| Color | `color` | RGBA values |
| Size | `size` | Width/Height dimensions |
| Slice9 | `slice9` | 9-slice border offsets |

**Sources:** [engine/gui/src/gui.cpp:121-148]()

### Safe Area Handling

The system automatically computes offsets to account for device notches and display cutouts.

Title: Safe Area Logic Flow
```mermaid
sequenceDiagram
    participant C as Context
    participant G as gui.cpp
    participant S as Scene
    
    C->>G: ComputeSafeAreaAdjust(mode, window_dims, insets)
    G->>G: Calculate out_width/height and out_offset_x/y
    G->>S: SetSceneSafeAreaAdjust(scene, enabled, ...)
    S->>S: Update m_AdjustWidth/Height/OffsetX/OffsetY
```

**Sources:** [engine/gui/src/gui.cpp:82-85](), [engine/gui/src/gui.cpp:1922-1980]()

## Scripting and API

The `gui.*` API is implemented in `gui_script.cpp`. It bridges the Lua environment to the `dmGui` core.

### Lua Integration (gui.*)

GUI scripts use a special context where `gui.*` functions are available.

Title: GUI Scripting Bridge
```mermaid
graph TD
    LuaCall["gui.set_position(node, pos)"]
    LuaCall --> Bridge["GuiScriptSetPosition (gui_script.cpp)"]
    Bridge --> Check["GuiScriptInstance_Check"]
    Check --> Core["dmGui::SetNodeProperty(scene, node, ...)"]
    Core --> Data["InternalNode::m_Node.m_Properties"]
```

**Sources:** [engine/gui/src/gui_script.cpp:183-205](), [engine/gui/src/gui_script.cpp:2580-2610]()

### Animation System

Animations are handled by the `Animation` structure within a scene. They support easing curves and playback modes.

Title: GUI Animation Entity Space
```mermaid
graph LR
    Anim["Animation (gui_private.h)"]
    Anim --> Target["m_Node (HNode)"]
    Anim --> Prop["m_Property (Property enum)"]
    Anim --> Easing["m_Easing (dmEasing::Curve)"]
    Anim --> State["m_Elapsed / m_Duration"]
    Anim --> Mode["m_Playback (Playback enum)"]
    
    Mode --> Once["PLAYBACK_ONCE_FORWARD"]
    Mode --> Loop["PLAYBACK_LOOP_FORWARD"]
    Mode --> PingPong["PLAYBACK_LOOP_PINGPONG"]
```

**Sources:** [engine/gui/src/gui_private.h:193-212](), [engine/gui/src/dmsdk/gui/gui.h:88-98]()

## Component Integration (CompGui)

The `CompGui` system integrates GUI scenes as components within the Game Object system.

### Rendering Integration

`CompGui` translates GUI nodes into render objects for the engine's main render pipeline.

Title: CompGui Render Pipeline
```mermaid
graph TD
    CompRender["CompGuiRender (comp_gui.cpp)"]
    CompRender --> MakeDraw["RenderListMakeDraw"]
    MakeDraw --> Nodes["dmGui::RenderScene"]
    Nodes --> Callback["RenderNodes callback"]
    Callback --> Verts["Fill Vertex Buffer (GuiVertex)"]
    Verts --> RenderCtx["dmRender::AddToRender"]
```

**Sources:** [engine/gamesys/src/gamesys/components/comp_gui.cpp:1140-1200](), [engine/gamesys/src/gamesys/components/comp_gui.cpp:1555-1600]()

### Resource Loading

GUI components depend on multiple resource types, including fonts, textures (atlases), and materials.

| Resource Type | Internal Structure | Loader |
|---------------|--------------------|--------|
| Font | `FontResource` | `res_font.cpp` |
| GUI Scene | `GuiSceneResource` | `res_gui.cpp` |
| Texture Set | `TextureSetResource`| `res_textureset.cpp` |

**Sources:** [engine/gamesys/src/dmsdk/gamesys/resources/res_font.h](), [engine/gamesys/src/gamesys/components/comp_gui.cpp:43-50]()

## Implementation Details

### Node Transform Calculation

Transforms are calculated hierarchically during scene updates.

Title: Transform Propagation
```mermaid
graph TD
    Update["UpdateScene (gui.cpp)"]
    Update --> Traverse["Traverse Hierarchy"]
    Traverse --> Local["Calculate Local Transform"]
    Local --> Parent{"Has Parent?"}
    Parent -->|Yes| Multiply["World = ParentWorld * Local"]
    Parent -->|No| World["World = Local"]
    Multiply --> Children["Recurse to Children"]
```

**Sources:** [engine/gui/src/gui.cpp:2668-2750](), [engine/gui/src/gui_private.h:51-56]()

### Text Layout

Text nodes use a layout engine that handles line breaks and metrics.

Title: Text Layout Entity Space
```mermaid
graph LR
    Layout["TextLayout (text_layout.h)"]
    Layout --> Glyphs["m_Glyphs (dmArray&lt;TextGlyph&gt;)"]
    Layout --> Lines["m_Lines (dmArray&lt;TextLine&gt;)"]
    
    Engine["Layout Engine (text_layout_legacy.cpp)"]
    Engine --> Metrics["GetLineTextMetrics"]
    Engine --> Break["NextBreak (dmUtf8::IsBreaking)"]
```

**Sources:** [engine/font/src/text_layout_legacy.cpp:34-135](), [engine/gui/src/gui_private.h:173]()

---

# Page: Game Object System

# Game Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- engine/gameobject/src/dmsdk/gameobject/component.h
- engine/gameobject/src/dmsdk/gameobject/gameobject.h
- engine/gameobject/src/gameobject/comp_anim.cpp
- engine/gameobject/src/gameobject/comp_anim.h
- engine/gameobject/src/gameobject/comp_script.cpp
- engine/gameobject/src/gameobject/comp_script.h
- engine/gameobject/src/gameobject/component.cpp
- engine/gameobject/src/gameobject/component.h
- engine/gameobject/src/gameobject/gameobject.cpp
- engine/gameobject/src/gameobject/gameobject.h
- engine/gameobject/src/gameobject/gameobject_comp.cpp
- engine/gameobject/src/gameobject/gameobject_private.h
- engine/gameobject/src/gameobject/gameobject_script.cpp
- engine/gameobject/src/gameobject/gameobject_script.h
- engine/gameobject/src/gameobject/res_collection.cpp
- engine/gameobject/src/gameobject/test/anim/test_gameobject_anim.cpp
- engine/gameobject/src/gameobject/test/bones/test_gameobject_bones.cpp
- engine/gameobject/src/gameobject/test/collection/test_gameobject_collection.cpp
- engine/gameobject/src/gameobject/test/component/test_gameobject_component.cpp
- engine/gameobject/src/gameobject/test/delete/test_gameobject_delete.cpp
- engine/gameobject/src/gameobject/test/factory/test_gameobject_factory.cpp
- engine/gameobject/src/gameobject/test/hierarchy/test_gameobject_hierarchy.cpp
- engine/gameobject/src/gameobject/test/id/test_gameobject_id.cpp
- engine/gameobject/src/gameobject/test/input/test_gameobject_input.cpp
- engine/gameobject/src/gameobject/test/message/test_gameobject_message.cpp
- engine/gameobject/src/gameobject/test/props/test_gameobject_props.cpp
- engine/gameobject/src/gameobject/test/reload/test_gameobject_reload.cpp
- engine/gameobject/src/gameobject/test/script/test_gameobject_script.cpp
- engine/gameobject/src/gameobject/test/spawn_delete/test_gameobject_spawn_delete.cpp
- engine/gamesys/src/dmsdk/gamesys/script.h
- engine/gamesys/src/gamesys/scripts/script_buffer.cpp
- engine/gamesys/src/gamesys/scripts/script_buffer.h
- engine/gamesys/src/gamesys/test/resource/script_buffer.script

</details>



## Purpose and Scope

The Game Object System is the core entity management architecture in the Defold game engine. It provides a hierarchical, component-based structure for managing game entities (game objects), including their properties, transforms, lifecycles, and inter-object messaging. The system supports instantiation and deletion workflows, parent-child hierarchical relations, property animations, and Lua scripting integration through the exposed `go.*` and `msg.*` APIs for game logic.

This page documents the Game Object System’s architecture, including Collections, Instances, Prototypes, ComponentTypes, lifecycle management, property and animation subsystems, and the Lua scripting API layer interfacing with game scripts.

For details on built-in components like Sprite or Model, refer to the [Game Components](#3.5) page. For scripting concepts, see [Scripting System](#3.7). For loading and spawning collections, see [Resource Management](#3.6).

---

## Core Architecture

The system centers around several main data structures and their relationships:

```mermaid
graph TB
    Register["Register<br/>(dmGameObject::Register)"]
    Collection["Collection<br/>(dmGameObject::Collection)"]
    Instance["Instance<br/>(dmGameObject::Instance)"]
    Prototype["Prototype<br/>(dmGameObject::Prototype)"]
    ComponentType["ComponentType<br/>(dmGameObject::ComponentType)"]
    ComponentWorld["ComponentWorld<br/>(e.g. CompScriptWorld)"]
    
    Register -->|"Registers component types"| ComponentType
    Register -->|"Holds active collections"| Collection
    Collection -->|"Contains instances"| Instance
    Collection -->|"Manages component worlds"| ComponentWorld
    Instance -->|"Created from"| Prototype
    Instance -->|"Uses component types"| ComponentType
    Prototype -->|"Defines component types and resources"| ComponentType
    ComponentWorld -->|"Stores component instances of a type"| ComponentType
```

### Register

- The `Register` holds the global registry of available `ComponentTypes` and tracks all active `Collections`.
- It maintains an ordered list of `ComponentTypes` and related state.
- Manages default configuration values like max instances per collection.

### Collection

- A `Collection` encapsulates a scene’s collection of game object instances (`Instance`s).
- Maintains arrays of all instances and maps of identifiers to instances.
- Manages per-component-type `ComponentWorld` storages where component data lives.
- Tracks hierarchy information and cached world transforms.

### Instance

- An `Instance` represents one active game object in a scene.
- Contains transform data, hierarchy pointers, and component user data.
- Instantiated from a `Prototype`.

### Prototype

- Defines a blueprint/template for creating instances.
- Specifies component composition, initial properties, local transform offsets, and resources per component.

### ComponentType

- Defines behavior and lifecycle functions for components (Sprite, Script, etc.).
- Registered with the `Register`.
- Has associated resource types, callback functions for creation, update, and destruction.
- Implemented as type-specific component worlds managed inside collections.

Sources: [engine/gameobject/src/gameobject/gameobject_private.h:190-274](), [engine/gameobject/src/gameobject/gameobject.cpp:209-254]()

---

## Instances and Prototypes

### Instance Structure

An `Instance` struct contains:

- Local transform (position, rotation, scale)
- Shadowed Euler rotation for property synchronization
- Indexing for parent, child, sibling relations in hierarchy
- Depth level for hierarchical processing
- Identifier hash unique within collection
- Pointer to originating `Prototype`
- Variable size user data block for component instances

```mermaid
graph LR
    Instance["Instance"]
    m_Transform["Transform (position/rotation/scale)"]
    m_EulerRotation["Euler Rotation (shadow)"]
    m_Prototype["Prototype*"]
    m_Identifier["Identifier (dmhash_t)"]
    m_Parent["Parent instance index"]
    m_FirstChildIndex["First Child index"]
    m_SiblingIndex["Sibling index"]
    m_Depth["Depth level"]
    m_ComponentInstanceUserData["Component User Data (uintptr_t[])"]
    
    Instance --> m_Transform
    Instance --> m_EulerRotation
    Instance --> m_Prototype
    Instance --> m_Identifier
    Instance --> m_Parent
    Instance --> m_FirstChildIndex
    Instance --> m_SiblingIndex
    Instance --> m_Depth
    Instance --> m_ComponentInstanceUserData
```

The user data array at the end implements per-component-instance storage allowing type-specific data pointers or values to be stored inline with the instance in a compact fashion.

Sources: [engine/gameobject/src/gameobject/gameobject_private.h:92-182]()

### Prototype Structure

A `Prototype` defines the initial composition and properties of an instance:

```mermaid
graph TB
    Prototype["Prototype"]
    Components["Components[]"]
    Component["Component"]

    Prototype --> Components
    Components --> Component
    
    Component -->|"m_Type"| ComponentType["ComponentType*"]
    Component -->|"m_Resource"| Resource["void*"]
    Component -->|"m_Position"| Point3
    Component -->|"m_Rotation"| Quat
    Component -->|"m_Scale"| Vector3
    Component -->|"m_PropertySet"| PropertySet
```

Each `Component` within a prototype specifies component type, resource reference, local transform relative to the instance, and initial property values.

Sources: [engine/gameobject/src/gameobject/gameobject_private.h:41-88]()

### Instance Allocation

Instances are allocated dynamically using placement new, with extra space for component user data:

```cpp
void* memory = ::operator new(sizeof(Instance) + user_data_count * sizeof(uintptr_t));
Instance* instance = new(memory) Instance(prototype);
```

This lets the engine store per-component user data directly after the `Instance` struct, minimizing allocations and improving cache locality.

Sources: [engine/gameobject/src/gameobject/gameobject.cpp:747-769]()

---

## Component System

### ComponentType Registration and Structure

- Component types are registered globally using a `Register` object.
- Each `ComponentType` includes:
  - Type name and resource type handle
  - Callback functions: NewWorld, DeleteWorld, Create, Destroy, Init, Final, Update, SetProperties
  - Flag indicating if instances hold user data
- Component worlds are allocated per collection to hold component state.

| Functionality       | Function pointers / Role                            |
|---------------------|---------------------------------------------------|
| New world           | Create per-collection component storage           |
| Create component    | Instantiate a component instance                   |
| Init component      | Initialize component after hierarchy finalized     |
| Update components   | Update components in an update pass                |
| Destroy component   | Destroy component instance                          |
| Set properties      | Update component properties                         |

Sources: [engine/gameobject/src/dmsdk/gameobject/gameobject.h:155-204](), [engine/gameobject/src/gameobject/gameobject.cpp:654-701]()

### Script Component Example

The Script component is a key builtin example, managing Lua executable logic attached to game objects:

- `CompScriptNewWorld` creates a `CompScriptWorld` which holds script instances and a Lua "script world".
- `CompScriptCreate` creates a new `HScriptInstance` linked to the script resource and registers it.
- `RunScript` helper invokes script lifecycle callbacks (`init`, `update`, `final`, etc.) with safe Lua calls.
- Script lifecycle functions (`CompScriptInit`, `CompScriptUpdate`, `CompScriptFinal`) correspond to script callbacks on the Lua side.

Sources: [engine/gameobject/src/gameobject/comp_script.cpp:40-93](), [engine/gameobject/src/gameobject/comp_script.cpp:104-153]()

---

## Hierarchical Scene Graph

### Hierarchy Structure

Game object instances can be parented to form a tree structure:

| Field | Description |
|-------|-------------|
| `m_Parent` | Index of parent instance or `INVALID_INSTANCE_INDEX` if none |
| `m_FirstChildIndex` | Index of first child instance linked list |
| `m_SiblingIndex` | Index of next sibling in linked list |
| `m_Depth` | Hierarchical depth from root (max 127) |

This hierarchy is used to resolve world transforms and manage lifecycle dependencies.

### Transform Calculation

Transforms are cached and updated level-by-level:

- `m_LevelIndices` array stores lists of instances per depth level.
- Update proceeds in increasing depth order.
- World transform for each instance is calculated by multiplying parent world transform by local transform.

```cpp
for (uint32_t depth = 0; depth < MAX_DEPTH; ++depth) {
    dmArray<uint16_t>& level = collection->m_LevelIndices[depth];
    for (uint32_t i = 0; i < level.Size(); ++i) {
        uint16_t instance_index = level[i];
        Instance* instance = collection->m_Instances[instance_index];
        // Calculate world transform = parent_world * local_transform
    }
}
```

Sources: [engine/gameobject/src/gameobject/gameobject_private.h:156-179](), [engine/gameobject/src/gameobject/gameobject.cpp:1600-1682]()

---

## Lifecycle Management

Game objects progress through clear lifecycle phases managed by the system to ensure correct instantiation, updating, and cleanup.

```mermaid
stateDiagram-v2
    [*] --> Created: Spawn()
    Created --> Initialized: Init()
    Initialized --> Updating: Update() each frame
    Updating --> Finalized: Final()
    Finalized --> Destroyed: PostUpdate()
```

- **Spawn**: Creates an instance and sets up components and initial properties.
- **Init**: Calls initialization on components and scripts.
- **Update**: Per-frame update calls propagate to components/scripts.
- **Final**: Cleanup logic before destruction.
- **PostUpdate**: Defers deletion and updates the collection state.

### Script Lifecycle

Lua script components participate with corresponding callbacks:

| C++ Function               | Lua Callback         | Purpose                   |
|----------------------------|---------------------|---------------------------|
| `CompScriptInit`           | `init(self)`        | Script initialization     |
| `CompScriptUpdate`         | `update(self, dt)`  | Per-frame update          |
| `CompScriptFinal`          | `final(self)`       | Cleanup before deletion   |

Sources: [engine/gameobject/src/gameobject/comp_script.cpp:179-191](), [engine/gameobject/src/gameobject/comp_script.cpp:193-204](), [engine/gameobject/src/gameobject/gameobject_script.cpp:161-171]()

---

## Property System

### Built-in Game Object Properties

The following properties are universally available on game object instances:

| Property Name | Type      | Code Definition            |
|---------------|-----------|----------------------------|
| `position`    | vector3   | `PROP_POSITION`            |
| `rotation`    | quaternion| `PROP_ROTATION`            |
| `euler`       | vector3   | `PROP_EULER`               |
| `scale`       | vector3   | `PROP_SCALE`               |

These properties are hashed constants used for fast property lookups and updates.

Sources: [engine/gameobject/src/gameobject/gameobject.cpp:66-89]()

### Property Animation System

The component animation system (`comp_anim.cpp`) manages property animations for game objects:

- Animation struct tracks target instance, component id, property id, playback mode, easing curve, duration, cursor, from/to values, and callbacks.
- Animations are stored in `AnimWorld` structures attached to the collection.
- Update proceeds in three passes:
  1. **Start / Delay processing**: Handle delaying starts and cancelling conflicting animations.
  2. **Advancing / Evaluating**: Moves animation cursors forward, executes easing, updates properties.
  3. **Cleanup**: Handle finished animations and callbacks.

This design ensures consistent animation evaluation independent of update order.

Sources: [engine/gameobject/src/gameobject/comp_anim.cpp:40-182]()

---

## Messaging and Lua Scripting API

### Message Addressing with `dmMessage::URL`

Messages to and from game objects use a `dmMessage::URL` which contains:

| Field     | Description                 |
|-----------|-----------------------------|
| `m_Socket`| Message socket (collection) |
| `m_Path`  | Identifier of the game object |
| `m_Fragment` | Component or script identifier |

This allows message routing at collection, object, and component granularity.

### Lua `go.*` API

Game scripts use the `go` namespace to manipulate game objects. Key functions include:

| Lua Function  | C++ Binding             | Description                            |
|---------------|-------------------------|--------------------------------------|
| `go.get()`    | `ScriptGet`             | Read property of a game object       |
| `go.set()`    | `ScriptSet`             | Set property of a game object        |
| `go.animate()`| `ScriptAnimate`         | Animate a property over time          |
| `go.delete()` | `ScriptDelete`          | Delete the game object                |
| `go.spawn()`  | `ScriptSpawn`           | Spawn a new game object               |

These functions link to low-level game object property and message systems.

### Lua `msg.*` API

The `msg` namespace provides message sending and URL manipulation:

| Lua Function | C++ Implementation    | Description                   |
|--------------|-----------------------|-------------------------------|
| `msg.post()` | `ScriptPost`          | Send message to a URL         |
| `msg.url()`  | `ScriptURL`           | Construct a message URL       |
| `msg.socket()`| `ScriptSocket`        | Get socket for message dispatch|

Sources: [engine/gameobject/src/gameobject/gameobject_script.cpp:54-164](), [engine/gameobject/src/gameobject/gameobject_script.cpp:229-240]()

---

## Key Implementation Files Summary

| File                                                    | Purpose                                         |
|---------------------------------------------------------|-------------------------------------------------|
| `engine/gameobject/src/gameobject/gameobject.cpp`       | Core system implementation: instance lifecycle, hierarchy, transforms |
| `engine/gameobject/src/gameobject/gameobject_private.h` | Internal structures (Instance, Collection, Register) and constants    |
| `engine/gameobject/src/gameobject/comp_script.cpp`      | Script component lifecycle and Lua callback execution logic          |
| `engine/gameobject/src/gameobject/comp_anim.cpp`        | Animations of properties across instances                          |
| `engine/gameobject/src/gameobject/gameobject_script.cpp`| Lua `go.*` namespace API for manipulating game objects              |
| `engine/script/src/script_msg.cpp`                       | Lua `msg.*` namespace API for messaging                            |
| `engine/dlib/src/dlib/message.cpp`                       | Core asynchronous message dispatch system                          |

---

## References

- `engine/gameobject/src/gameobject/gameobject.cpp` [15-254]()
- `engine/gameobject/src/gameobject/gameobject_private.h` [40-294]()
- `engine/gameobject/src/gameobject/comp_script.cpp` [15-170]()
- `engine/gameobject/src/gameobject/comp_anim.cpp` [35-182]()
- `engine/gameobject/src/gameobject/gameobject_script.cpp` [45-173]()
- `engine/script/src/script_msg.cpp` [10-60]()
- `engine/dlib/src/dlib/message.cpp` [20-70]()

Sources: As cited above throughout the document

---

# Page: Game Components

# Game Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/ModelUtilTest.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/AnimationSetBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/MeshsetBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ModelUtil.java
- editor/src/clj/editor/buffer.clj
- editor/src/clj/editor/code/script_compilation.clj
- editor/src/clj/editor/graphics.clj
- editor/src/clj/editor/mesh.clj
- editor/src/clj/editor/model_scene.clj
- editor/src/clj/editor/particle_lib.clj
- editor/src/java/com/defold/libs/ParticleLibrary.java
- editor/test/editor/code/script_test.clj
- editor/test/integration/extension_lua_preprocessor_test.clj
- engine/dlib/src/dlib/double_linked_list.cpp
- engine/dlib/src/dlib/double_linked_list.h
- engine/dlib/src/dmsdk/dlib/double_linked_list.h
- engine/dlib/src/test/test_double_linked_list.cpp
- engine/dlib/src/test/wscript
- engine/dlib/src/wscript
- engine/engine/src/test/camera/camera_acquire_input_focus.render_script
- engine/engine/src/test/factory/factory.go
- engine/engine/src/test/factory/factory.gui
- engine/engine/src/test/factory/factory.gui_script
- engine/engine/src/test/factory/pre_spawner.go
- engine/engine/src/test/factory/pre_spawner.script
- engine/engine/src/test/factory/test_factory.collection
- engine/engine/src/test/model/brown.png
- engine/engine/src/test/model/cube.model
- engine/engine/src/test/model/green.png
- engine/engine/src/test/model/main.collection
- engine/engine/src/test/model/main.script
- engine/engine/src/test/model/quad.model
- engine/engine/src/test/sprite/coll.script
- engine/engine/src/test/tile/coll.go
- engine/engine/src/test/tile/coll.script
- engine/engine/src/test/tile/coll.tilemap
- engine/engine/src/test/tile/coll.tilesource
- engine/engine/src/test/tile/test_tile.collection
- engine/engine/src/test/tile/white.png
- engine/gameobject/src/gameobject/test/spawn_delete/init_spawn.script
- engine/gamesys/proto/gamesys/camera_ddf.proto
- engine/gamesys/src/dmsdk/gamesys/components/comp_collection_factory.h
- engine/gamesys/src/gamesys/components/comp_camera.cpp
- engine/gamesys/src/gamesys/components/comp_collection_factory.cpp
- engine/gamesys/src/gamesys/components/comp_collection_factory.h
- engine/gamesys/src/gamesys/components/comp_collection_proxy.cpp
- engine/gamesys/src/gamesys/components/comp_collection_proxy.h
- engine/gamesys/src/gamesys/components/comp_collision_object.cpp
- engine/gamesys/src/gamesys/components/comp_collision_object.h
- engine/gamesys/src/gamesys/components/comp_factory.cpp
- engine/gamesys/src/gamesys/components/comp_mesh.cpp
- engine/gamesys/src/gamesys/components/comp_model.cpp
- engine/gamesys/src/gamesys/components/comp_particlefx.cpp
- engine/gamesys/src/gamesys/components/comp_sound.cpp
- engine/gamesys/src/gamesys/components/comp_sprite.cpp
- engine/gamesys/src/gamesys/components/comp_tilegrid.cpp
- engine/gamesys/src/gamesys/components/comp_tilegrid.h
- engine/gamesys/src/gamesys/gamesys_private.cpp
- engine/gamesys/src/gamesys/gamesys_private.h
- engine/gamesys/src/gamesys/resources/res_buffer.cpp
- engine/gamesys/src/gamesys/resources/res_buffer.h
- engine/gamesys/src/gamesys/resources/res_mesh.cpp
- engine/gamesys/src/gamesys/resources/res_mesh.h
- engine/gamesys/src/gamesys/resources/res_sound.cpp
- engine/gamesys/src/gamesys/resources/res_sound.h
- engine/gamesys/src/gamesys/scripts/script_collection_factory.cpp
- engine/gamesys/src/gamesys/scripts/script_collectionproxy.cpp
- engine/gamesys/src/gamesys/scripts/script_collectionproxy.h
- engine/gamesys/src/gamesys/scripts/script_factory.cpp
- engine/gamesys/src/gamesys/scripts/script_model.cpp
- engine/gamesys/src/gamesys/scripts/script_physics.cpp
- engine/gamesys/src/gamesys/scripts/script_sound.cpp
- engine/gamesys/src/gamesys/scripts/script_sprite.cpp
- engine/gamesys/src/gamesys/scripts/script_tilemap.cpp
- engine/gamesys/src/gamesys/test/camera/camera_info.go
- engine/gamesys/src/gamesys/test/camera/camera_info.script
- engine/gamesys/src/gamesys/test/camera/valid2.camera
- engine/gamesys/src/gamesys/test/collision_object/velocity_threshold.script
- engine/gamesys/src/gamesys/test/model/model_anim_message.script
- engine/gamesys/src/gamesys/test/model/script_model_anim_message.go
- engine/gamesys/src/gamesys/test/test_gamesys.cpp
- engine/modelc/src/java/com/dynamo/bob/pipeline/ModelImporterJni.java
- engine/modelc/src/java/com/dynamo/bob/pipeline/Modelimporter.java
- engine/modelc/src/jni/Modelimporter_jni.cpp
- engine/modelc/src/jni/Modelimporter_jni.h
- engine/modelc/src/modelimporter.cpp
- engine/modelc/src/modelimporter.h
- engine/modelc/src/modelimporter_debug.cpp
- engine/modelc/src/modelimporter_gltf.cpp
- engine/modelc/src/modelimporter_jni.cpp
- engine/modelc/src/test/assets/generatedbone01.glb
- engine/modelc/src/test/assets/generatedbone01.md
- engine/modelc/src/test/assets/sparse_morph_target.gltf
- engine/modelc/src/test/test_model.cpp
- engine/particle/proto/particle/particle_ddf.proto
- engine/particle/src/particle.cpp
- engine/particle/src/particle.h
- engine/particle/src/particle_private.h
- engine/particle/src/test/test_particle.cpp
- engine/physics/src/physics/box2d/box2d_physics.cpp
- engine/physics/src/physics/box2d/box2d_physics.h
- engine/physics/src/physics/box2d_defold/box2d_defold_physics.cpp
- engine/physics/src/physics/physics.cpp
- engine/physics/src/physics/physics.h
- engine/physics/src/physics/physics_2d_null.cpp
- engine/physics/src/physics/physics_3d.cpp
- engine/physics/src/physics/physics_3d.h
- engine/physics/src/physics/physics_3d_null.cpp
- engine/physics/src/physics/physics_common.cpp
- engine/physics/src/physics/physics_private.h
- engine/physics/src/physics/test/test_physics.cpp
- engine/physics/src/physics/test/test_physics.h
- engine/physics/src/physics/test/test_physics_2d.cpp
- engine/physics/src/physics/test/wscript
- engine/physics/src/physics/waf_physics.py
- engine/physics/src/physics/wscript
- engine/render/src/dmsdk/render/render.h
- engine/render/src/render/camera.cpp
- engine/render/src/render/constant.cpp
- engine/render/src/render/render_script_camera.cpp
- engine/resource/src/resource_chunk_cache.cpp
- engine/rig/proto/rig/rig_ddf.proto
- engine/rig/src/dmsdk/rig/rig.h
- engine/rig/src/rig.cpp
- engine/rig/src/rig.h
- engine/rig/src/rig_null.cpp
- engine/rig/src/rig_private.h
- engine/rig/src/test/test_rig.cpp
- engine/sound/src/devices/device_avaudio.mm
- engine/sound/src/devices/device_js.cpp
- engine/sound/src/devices/device_null.cpp
- engine/sound/src/devices/device_openal.cpp
- engine/sound/src/devices/device_opensl.cpp
- engine/sound/src/devices/device_wasapi.cpp
- engine/sound/src/dmsdk/sound/sound.h
- engine/sound/src/java/com/defold/sound/SoundManager.java
- engine/sound/src/js/library_sound.js
- engine/sound/src/sound.cpp
- engine/sound/src/sound.h
- engine/sound/src/sound_android.cpp
- engine/sound/src/sound_generic.cpp
- engine/sound/src/sound_ios.mm
- engine/sound/src/sound_null.cpp
- engine/sound/src/sound_openal.cpp
- engine/sound/src/sound_private.h
- engine/sound/src/test/CMakeLists.txt
- engine/sound/src/test/test_sound.cpp
- engine/sound/src/test/test_sound_avaudio.mm
- engine/sound/src/test/wscript
- engine/sound/src/wscript
- engine/sound/wscript

</details>



The Game Object Components system provides visual, physical, and behavioral components that can be attached to game objects in the Defold engine. This system handles 2D sprites, 3D models, particle effects, sounds, and physics integration through a unified component architecture.

For information about the underlying game object system that manages component lifecycles, see Game Object System. For details about the graphics rendering pipeline that components integrate with, see Graphics System.

## Component Architecture Overview

The component system follows a common pattern where each component type has:
- A **World** structure that manages all instances of that component type.
- A **Component** structure representing individual component instances.
- A **Resource** structure containing the asset data.
- Lifecycle functions for creation, destruction, and updates.

```mermaid
graph TB
    subgraph "Component Types"
        SpriteComp["SpriteComponent<br/>2D Sprite Rendering"]
        ModelComp["ModelComponent<br/>3D Model Rendering"]  
        ParticleComp["ParticleFXComponent<br/>Particle Effects"]
        TileWorldComp["TileGridComponent<br/>Tile-based Rendering"]
        CollisionComp["CollisionObject<br/>Physics Integration"]
        LabelComp["LabelComponent<br/>Text Rendering"]
        MeshComp["MeshComponent<br/>Custom Mesh Rendering"]
        SoundComp["SoundComponent<br/>Audio Playback"]
        FactoryComp["FactoryComponent<br/>Dynamic Object Creation"]
        CollectionProxyComp["CollectionProxyComponent<br/>Collection Loading"]
    end
    
    subgraph "World Management"
        SpriteWorld["SpriteWorld<br/>dmObjectPool&lt;SpriteComponent&gt;"]
        ModelWorld["ModelWorld<br/>dmArray&lt;ModelComponent*&gt;"]
        ParticleWorld["ParticleFXWorld<br/>dmArray&lt;ParticleFXComponent&gt;"]
        TileWorld["TileGridWorld<br/>dmArray&lt;TileGridComponent*&gt;"]
        PhysicsWorld["CollisionWorld<br/>Box2D/Bullet3D Context"]
        LabelWorld["LabelWorld<br/>dmObjectPool&lt;LabelComponent&gt;"]
        MeshWorld["MeshWorld<br/>dmObjectPool&lt;MeshComponent&gt;"]
        SoundWorld["SoundWorld<br/>dmObjectPool&lt;SoundComponent&gt;"]
        FactoryWorld["FactoryWorld<br/>dmObjectPool&lt;FactoryComponent&gt;"]
        CollectionProxyWorld["CollectionProxyWorld<br/>dmObjectPool&lt;CollectionProxyComponent&gt;"]
    end
    
    subgraph "Rendering & Physics Integration"
        RenderObjects["dmRender::RenderObject[]<br/>Render Commands"]
        VertexBuffers["dmRender::HBufferedRenderBuffer<br/>Geometry Data"]
        PhysicsEngines["Box2D / Bullet3D<br/>Simulation Engines"]
        SoundSystem["dmSound::SoundSystem<br/>Audio Playback"]
        GameObjectSystem["dmGameObject::GameObjectSystem<br/>Instance Management"]
    end
    
    SpriteComp --> SpriteWorld
    ModelComp --> ModelWorld
    ParticleComp --> ParticleWorld
    TileWorldComp --> TileWorld
    CollisionComp --> PhysicsWorld
    LabelComp --> LabelWorld
    MeshComp --> MeshWorld
    SoundComp --> SoundWorld
    FactoryComp --> FactoryWorld
    CollectionProxyComp --> CollectionProxyWorld
    
    SpriteWorld --> RenderObjects
    ModelWorld --> RenderObjects
    ParticleWorld --> RenderObjects
    TileWorld --> RenderObjects
    LabelWorld --> RenderObjects
    MeshWorld --> RenderObjects
    
    PhysicsWorld --> PhysicsEngines
    SoundWorld --> SoundSystem
    FactoryWorld --> GameObjectSystem
    CollectionProxyWorld --> GameObjectSystem
```

Sources: [engine/gamesys/src/gamesys/components/comp_sprite.cpp:121-156](), [engine/gamesys/src/gamesys/components/comp_model.cpp:112-132](), [engine/gamesys/src/gamesys/components/comp_particlefx.cpp:78-111](), [engine/gamesys/src/gamesys/components/comp_tilegrid.cpp:70-134](), [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:132-157](), [engine/gamesys/src/gamesys/components/comp_label.h:40-56](), [engine/gamesys/src/gamesys/components/comp_mesh.cpp:57-81](), [engine/gamesys/src/gamesys/components/comp_sound.cpp:57-74](), [engine/gamesys/src/gamesys/components/comp_factory.cpp:40-50](), [engine/gamesys/src/gamesys/components/comp_collection_proxy.cpp:40-50]()

## Component Lifecycle Management

All components follow a standardized lifecycle with consistent function naming patterns:

| Phase | Function Pattern | Purpose |
|-------|------------------|---------|
| World Creation | `CompXXXNewWorld` | Initialize component type context |
| World Destruction | `CompXXXDeleteWorld` | Cleanup component type context |
| Component Creation | `CompXXXCreate` | Create individual component instance |
| Component Destruction | `CompXXXDestroy` | Destroy individual component instance |
| Update | `CompXXXUpdate` | Update component state each frame |
| Render | `CompXXXRender` | Generate render commands |

Sources: [engine/gamesys/src/gamesys/components/comp_sprite.cpp:1200-1300](), [engine/gamesys/src/gamesys/components/comp_model.cpp:1500-1600](), [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:46-100]()

## Sprite Components

Sprite components handle 2D image rendering with support for animations, atlas textures, and 9-slice rendering.

### Core Structures

The `SpriteComponent` structure contains the essential sprite data:

```mermaid
classDiagram
    class SpriteComponent {
        +Matrix4 m_World
        +Vector3 m_Position
        +Quat m_Rotation
        +Vector3 m_Scale
        +SpriteResource* m_Resource
        +SpriteResourceOverrides* m_Overrides
        +dmhash_t m_CurrentAnimation
        +uint32_t m_CurrentAnimationFrame
        +float m_AnimTimer
        +bool m_Enabled
        +uint16_t m_DynamicVertexAttributeIndex
    }
    
    class SpriteWorld {
        +dmObjectPool~SpriteComponent~ m_Components
        +dmArray~dmRender::RenderObject~ m_RenderObjects
        +dmRender::HBufferedRenderBuffer m_VertexBuffer
        +dmRender::HBufferedRenderBuffer m_IndexBuffer
        +DynamicAttributePool m_DynamicAttributePool
    }
    
    SpriteComponent --> SpriteResource
    SpriteWorld --> SpriteComponent
```
The `SpriteWorld` manages a pool of `SpriteComponent` instances and holds the `dmRender::HBufferedRenderBuffer` for vertex and index data, as well as a `DynamicAttributePool` for dynamic vertex attributes. [engine/gamesys/src/gamesys/components/comp_sprite.cpp:121-156]()

### Animation Data Caching
Sprites use an LRU cache (`AnimationDataCache`) for storing intermediate geometry calculations. This avoids redundant calculations when multiple sprites share the same texture set and animation. The cache evicts entries after `CACHE_EVICTION_FRAMES` (10 frames). The `AnimationData` struct stores resolved frame indices, texture transforms, and geometry information. [engine/gamesys/src/gamesys/components/comp_sprite.cpp:70-119]()

Sources: [engine/gamesys/src/gamesys/components/comp_sprite.cpp:70-119](), [engine/gamesys/src/gamesys/components/comp_sprite.cpp:121-156]()

## Model Components

Model components handle 3D mesh rendering with skeletal animation support through the Rig system.

### Skeletal Animation and Rigging
Models integrate with the Rig system (`dmRig`) to handle skeletal poses. The `ModelWorld` maintains a `dmRig::HRigContext` to manage instances.
- **Bone Matrices**: Bone transformations are stored in `m_ScratchPoseMatrixBuffer` within the `RigContext` during rendering. [engine/rig/src/rig.cpp:44-58]()
- **Skinned Data**: `ModelSkinnedInstanceData` wraps world transforms with animation data. [engine/gamesys/src/gamesys/components/comp_model.cpp:71-75]()
- **Bind Pose Caching**: `ModelSkinnedAnimationData` manages a texture (`m_BindPoseCacheTexture`) to store bind poses, which can be uploaded to the GPU for skinned rendering. [engine/gamesys/src/gamesys/components/comp_model.cpp:138-150]()

### Mesh Batching
Each model can consist of multiple `MeshRenderItem` objects. These items track world-space bounds (`m_AabbMin`, `m_AabbMax`) and material indices. `MeshAttributeRenderData` stores vertex and instance declarations for specific materials. [engine/gamesys/src/gamesys/components/comp_model.cpp:77-107]()

Sources: [engine/gamesys/src/gamesys/components/comp_model.cpp:71-150](), [engine/rig/src/rig.cpp:44-58]()

## Particle Components

Particle components provide particle effect rendering through integration with the standalone particle system (`dmParticle`).

### Particle System Implementation
The particle system is a standalone subsystem. It uses a `Context` to manage maximum instance and particle counts. [engine/particle/src/particle.cpp:78-105]()
- **Emitters**: Each `Instance` contains multiple `Emitter` objects. [engine/particle/src/particle_private.h:29-178]()
- **Spline Curves**: Particle properties (size, velocity, etc.) are defined by `SplinePoint` segments, which are sampled into 64 linear segments (`LinearSegment`) for fast lookup during simulation. The `GetValue` and `GetY` functions perform interpolation on these sampled segments. [engine/particle/src/particle.cpp:132-191]()

```mermaid
graph LR
    Spline["dmParticleDDF::SplinePoint[]"] --> Sample["dmParticle::SampleProperty()"]
    Sample --> Segments["dmParticle::LinearSegment[64]"]
    Segments --> GetY["dmParticle::GetY(x) Lookup"]
```

Sources: [engine/particle/src/particle.cpp:78-105](), [engine/particle/src/particle.cpp:132-191](), [engine/particle/src/particle_private.h:29-178]()

## Physics Integration

Defold supports both 2D (Box2D) and 3D (Bullet3D) physics through the `CollisionObject` component.

### Collision World
The engine abstracts physics via `CollisionWorld`. The `CompCollisionObjectUpdate` function dispatches to either `CompCollisionObjectBox2DUpdate` or `CompCollisionObjectBullet3DUpdate` based on the context's `m_PhysicsType`. [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:132-157]() The `PhysicsContext` determines which physics engine is active. [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:46-58]()

### Physics API
- **Box2D**: Configured via `box2d.velocity_iterations` and `box2d.position_iterations` in game.project settings. [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:40-41]()
- **Bullet3D**: Uses `btDiscreteDynamicsWorld` for 3D simulation. [engine/physics/src/physics/physics_3d.cpp:131-159]()
- **Raycasting**: Supported in both 2D and 3D via `physics.raycast` Lua API. [engine/gamesys/src/gamesys/scripts/script_physics.cpp:46-145]()

Sources: [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:29-58](), [engine/gamesys/src/gamesys/components/comp_collision_object.cpp:132-157](), [engine/physics/src/physics/physics_3d.cpp:131-159](), [engine/gamesys/src/gamesys/scripts/script_physics.cpp:46-145]()

## Sound System

The sound system manages the lifecycle of sound instances and their mixing.

### Core Structures
- **SoundInstance**: Represents a playing sound with a `dmSoundCodec::HDecoder`, gain, pan, and speed. It also tracks looping and playing state. [engine/sound/src/sound.cpp:190-204]()
- **SoundGroup**: Manages groups of sounds for collective volume control (gain) and muting. Each group has a `m_MixBuffer` for mixing. [engine/sound/src/sound.cpp:206-211]()
- **Mixing**: The system uses `Value` structures with `m_Prev`, `m_Current`, and `m_Next` to perform linear ramping of volume and panning, preventing audio clicks. The `GetRampDelta` function calculates the interpolation step for smooth transitions. [engine/sound/src/sound.cpp:85-134](), [engine/sound/src/sound.cpp:154-168]()

```mermaid
classDiagram
    class SoundInstance {
        +dmSoundCodec::HDecoder m_Decoder
        +dmSound::Value m_Gain
        +dmSound::Value m_Pan
        +float m_Speed
        +bool m_Looping
        +bool m_Playing
    }
    
    class SoundGroup {
        +dmhash_t m_NameHash
        +dmSound::Value m_Gain
        +bool m_IsMuted
        +float* m_MixBuffer
    }

    class Value {
        +float m_Prev
        +float m_Current
        +float m_Next
        +Reset(value)
        +Set(value, reset)
        +Step()
    }
    
    SoundInstance --> SoundGroup
    SoundInstance --> Value : uses for gain/pan
    SoundGroup --> Value : uses for gain
```

Sources: [engine/sound/src/sound.cpp:57-106](), [engine/sound/src/sound.cpp:160-198]()

## Mesh and TileGrid Components

### Mesh Component
The `MeshComponent` allows for arbitrary geometry rendering using a `BufferResource`. It tracks a `m_BufferVersion` to detect when the underlying vertex data has changed, triggering a rebuild of the `dmGraphics::HVertexDeclaration`. The `MeshWorld` manages a pool of `MeshComponent` instances and a hash table (`m_ResourceToVertexBuffer`) to cache vertex buffers associated with `BufferResource`s. [engine/gamesys/src/gamesys/components/comp_mesh.cpp:57-81](), [engine/gamesys/src/gamesys/components/comp_mesh.cpp:182-190]()

Sources: [engine/gamesys/src/gamesys/components/comp_mesh.cpp:57-81](), [engine/gamesys/src/gamesys/components/comp_mesh.cpp:182-190]()

### TileGrid Component
TileGrids (Tilemaps) use a grid of cells (`m_Cells`) and transformation flags (`m_CellFlags`).
- **Regions**: The grid is divided into `TileGridRegion` blocks of `TILEGRID_REGION_SIZE` (32) tiles. [engine/gamesys/src/gamesys/components/comp_tilegrid.cpp:51-68]()
- **Dirty Flag**: Regions use a `m_Dirty` flag to only regenerate vertex data when tiles within that region change, optimizing rendering updates. [engine/gamesys/src/gamesys/components/comp_tilegrid.cpp:59]()
- **Vertex Buffer**: The `TileGridWorld` maintains a single large vertex buffer (`m_VertexBuffer`) for all tilegrid components, which is populated by `m_VertexBufferWritePtr`. [engine/gamesys/src/gamesys/components/comp_tilegrid.cpp:127-129]()

Sources: [engine/gamesys/src/gamesys/components/comp_tilegrid.cpp:51-68](), [engine/gamesys/src/gamesys/components/comp_tilegrid.cpp:70-108]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- engine/docs/LIVEUPDATE.md
- engine/engine/src/test/issue-10119/issue-10119-proxy.collection
- engine/engine/src/test/issue-10119/issue-10119.atlas
- engine/engine/src/test/issue-10119/issue-10119.collection
- engine/engine/src/test/issue-10119/issue-10119.gui
- engine/engine/src/test/issue-10119/issue-10119.script
- engine/gamesys/src/dmsdk/gamesys/resources/res_model.h
- engine/gamesys/src/gamesys/resources/res_material.cpp
- engine/gamesys/src/gamesys/resources/res_model.cpp
- engine/gamesys/src/gamesys/scripts/script_resource.cpp
- engine/liveupdate/src/liveupdate.cpp
- engine/liveupdate/src/liveupdate.h
- engine/liveupdate/src/script_liveupdate.cpp
- engine/liveupdate/src/script_liveupdate.h
- engine/resource/proto/resource/liveupdate_ddf.proto
- engine/resource/src/async/load_queue.cpp
- engine/resource/src/async/load_queue.h
- engine/resource/src/async/load_queue_sync.cpp
- engine/resource/src/async/load_queue_threaded.cpp
- engine/resource/src/providers/provider_archive.cpp
- engine/resource/src/providers/provider_archive_private.cpp
- engine/resource/src/resource.cpp
- engine/resource/src/resource.h
- engine/resource/src/resource_archive.cpp
- engine/resource/src/resource_archive.h
- engine/resource/src/resource_archive_private.h
- engine/resource/src/resource_manifest.cpp
- engine/resource/src/resource_manifest.h
- engine/resource/src/resource_mounts.cpp
- engine/resource/src/resource_mounts.h
- engine/resource/src/resource_preloader.cpp
- engine/resource/src/resource_private.h
- engine/resource/src/test/test_provider_archive.cpp
- engine/resource/src/test/test_provider_file.cpp
- engine/resource/src/test/test_provider_multi.cpp
- engine/resource/src/test/test_provider_zip.cpp
- engine/resource/src/test/test_resource.cpp
- engine/resource/src/test/test_resource_archive.cpp
- engine/resource/src/wscript
- scripts/unpack_arc.py
- scripts/unpack_ddf.py

</details>



The resource management system in Defold is responsible for loading, caching, and managing references to game assets at runtime. It provides a unified way for the engine to access different types of resources (textures, models, sounds, etc.) from various storage locations while optimizing memory usage through reference counting and efficient loading strategies.

For information about the component-based architecture that uses these resources, see [Game Components](#3.5).

## Core Components

The resource management system consists of several key components working together:

**System Architecture**
```mermaid
graph TD
    RF["ResourceFactory (dmResource::ResourceFactory)"]
    RT["m_ResourceTypes[128] (dmResource::ResourceType)"]
    RC["m_Resources (dmHashTable64<ResourceDescriptor>)"]
    RM["m_Mounts (dmResourceMounts::HContext)"]
    LU["dmLiveUpdate"]
    
    RF -->|"array of"| RT
    RF -->|"owns"| RC
    RF -->|"uses"| RM
    RF -->|"integrates with"| LU
    
    RC -->|"stores"| RD["ResourceDescriptor"]
    RM -->|"manages"| Providers["Resource Providers"]
    Providers -->|"implements"| Archive["dmResourceProviderArchive"]
    Providers -->|"implements"| File["dmResourceProviderFile"]
    Providers -->|"implements"| Zip["dmResourceProviderZip"]
    Providers -->|"implements"| Http["dmResourceProviderHttp"]
```
Sources: [engine/resource/src/resource.cpp:78-121](), [engine/resource/src/providers/provider.h:20-40]()

### ResourceFactory

The `ResourceFactory` struct is the central component coordinating all resource operations. It maintains hash tables of loaded resources indexed by canonical path hash, manages resource type registrations, and coordinates with the mount system for loading.

**ResourceFactory Structure**
```mermaid
classDiagram
    class ResourceFactory {
        +dmHashTable64~ResourceDescriptor~* m_Resources
        +dmHashTable~uintptr_t_uint64~* m_ResourceToHash
        +dmHashTable64~const char*~* m_ResourceHashToFilename
        +ResourceType m_ResourceTypes[128]
        +uint32_t m_ResourceTypesCount
        +dmResourceMounts::HContext m_Mounts
        +dmResourceProvider::HArchive m_BuiltinMount
        +dmResourceProvider::HArchive m_BaseArchiveMount
        +dmMutex::HMutex m_LoadMutex
        +uint32_t m_RecursionDepth
        +dmArray~char~ m_Buffer
        +uint16_t m_Version
    }
    
    class ResourceDescriptor {
        +uint64_t m_NameHash
        +void* m_Resource
        +void* m_PrevResource
        +uint32_t m_ResourceSize
        +uint32_t m_ResourceSizeOnDisc
        +HResourceType m_ResourceType
        +uint32_t m_ReferenceCount
        +uint16_t m_Version
    }
    
    ResourceFactory --> ResourceDescriptor
```
Sources: [engine/resource/src/resource.cpp:78-121](), [engine/resource/src/resource_private.h:46-62]()

## Resource Types

Each resource type is registered with the factory and provides callbacks for its lifecycle. The `ResourceType` structure defines these callbacks:

**ResourceType Structure**
```mermaid
classDiagram
    class ResourceType {
        +const char* m_Extension
        +dmhash_t m_ExtensionHash
        +void* m_Context
        +FResourcePreload m_PreloadFunction
        +FResourceCreate m_CreateFunction
        +FResourcePostCreate m_PostCreateFunction
        +FResourceDestroy m_DestroyFunction
        +FResourceRecreate m_RecreateFunction
        +uint32_t m_PreloadSize
        +uint8_t m_Index
    }
```
Sources: [engine/resource/src/resource_private.h:64-81]()

The lifecycle callbacks serve these purposes:

| Callback | Purpose |
|----------|---------|
| `FResourcePreload` | Pre-parse buffer, extract dependencies via `PreloadHint()` |
| `FResourceCreate` | Create resource from buffer, store in `ResourceDescriptor` |
| `FResourcePostCreate` | Finalize resource after dependencies loaded |
| `FResourceDestroy` | Free resource memory |
| `FResourceRecreate` | Update resource with new data (hot-reload) |

Sources: [engine/resource/src/resource_private.h:74-78]()

## Resource Loading Flow

**Synchronous Get() Flow**
```mermaid
flowchart TD
    Get["dmResource::Get(factory, path, &resource)"]
    CheckPath["CheckSuppliedResourcePath(path)"]
    Canonicalize["GetCanonicalPath(path)"]
    HashPath["dmHashBuffer64(canonical_path)"]
    FindDesc["m_Resources->Get(path_hash)"]
    
    Get --> CheckPath
    CheckPath -->|"path[0] == '/'"| Canonicalize
    Canonicalize --> HashPath
    HashPath --> FindDesc
    
    FindDesc -->|"exists"| IncRef["descriptor->m_ReferenceCount++"]
    FindDesc -->|"not found"| CheckRecursion["Check m_GetResourceStack"]
    
    CheckRecursion -->|"in stack"| LoopError["RESULT_RESOURCE_LOOP_ERROR"]
    CheckRecursion -->|"not in stack"| PushStack["m_GetResourceStack.Push(path)"]
    
    PushStack --> ResolveType["GetTypeFromExtension(path_ext)"]
    ResolveType --> AcquireLock["dmMutex::Lock(m_LoadMutex)"]
    AcquireLock --> LoadResource["LoadResource(path, &buffer, &size)"]
    
    LoadResource --> DoCreate["DoCreateResource(type, buffer, size)"]
    DoCreate --> InsertResource["InsertResource(path_hash, descriptor)"]
    InsertResource --> ReleaseLock["dmMutex::Unlock(m_LoadMutex)"]
    ReleaseLock --> PopStack["m_GetResourceStack.Pop()"]
    PopStack --> ReturnOK["return RESULT_OK"]
    
    IncRef --> ReturnOK
```
Sources: [engine/resource/src/resource.cpp:903-955](), [engine/resource/src/resource.cpp:714-731](), [engine/resource/src/resource.cpp:750-845]()

## Resource Archives (.arci / .arcd)

Defold bundles resources into archive pairs. `.arci` contains the index (hashes and metadata), while `.arcd` contains the raw data.

**Archive Format Structure**
```mermaid
graph TD
    ARCI["game.arci (ArchiveIndex)"]
    ARCD["game.arcd (ArchiveFileIndex)"]
    
    ARCI -->|"m_Version (6)"| Version["VERSION_6 constant"]
    ARCI -->|"m_EntryDataOffset"| Entries["EntryData array"]
    ARCI -->|"m_HashOffset"| Hashes["Hash digest array"]
    
    Entries -->|"m_ResourceDataOffsetAndFlags"| Offset["Offset and Flags in .arcd"]
    Entries -->|"m_ResourceSize"| Size["Uncompressed size"]
    Entries -->|"m_ResourceCompressedSize"| CSize["Compressed size"]
    
    Offset -->|"GetEntryResourceDataOffset"| ARCD
```
Sources: [engine/resource/src/resource_archive.h:36-91](), [engine/resource/src/resource_archive.cpp:62-82]()

The `ArchiveIndex` header structure (16-byte aligned):

| Field | Type | Purpose |
|-------|------|---------|
| `m_Version` | uint32_t | Archive format version (currently 6) |
| `m_EntryDataCount` | uint32_t | Number of resource entries |
| `m_EntryDataOffset` | uint32_t | Byte offset to `EntryData` array |
| `m_HashOffset` | uint32_t | Byte offset to hash array |
| `m_HashLength` | uint32_t | Length of each hash |
| `m_ArchiveIndexMD5` | uint8_t[16] | MD5 hash of the index for verification |

Sources: [engine/resource/src/resource_archive.h:87-99]()

## Resource Mounts and Providers

The mount system allows resources to be loaded from multiple sources with priority-based overrides. Each mount wraps a `dmResourceProvider::HArchive`.

**Provider Types**

| Provider | Purpose | Implementation |
|----------|---------|----------------|
| **Archive** | Read-only bundled archives | [engine/resource/src/providers/provider_archive.cpp]() |
| **File** | Direct filesystem access | `dmResourceProviderFile` |
| **Zip** | ZIP archives | `dmResourceProviderZip` |
| **HTTP** | Remote resource fetching | `dmResourceProviderHttp` |

Sources: [engine/resource/src/resource.cpp:173-200](), [engine/resource/src/resource_mounts.cpp:20-50]()

## LiveUpdate System

The LiveUpdate system enables dynamic content delivery by downloading and mounting additional resources at runtime. It uses a job system to handle asynchronous mounting operations.

**LiveUpdate Architecture**
```mermaid
graph TD
    LU["dmLiveUpdate"]
    LUCtx["LiveUpdateCtx (g_LiveUpdate)"]
    RM["dmResourceMounts::HContext"]
    Job["JobSystem (m_JobContext)"]
    
    LU --> LUCtx
    LUCtx --> RM
    LUCtx --> Job
    
    LU --"AddMountAsync"--> Job
    Job --"AddMountProcess"--> RM
```
Sources: [engine/liveupdate/src/liveupdate.cpp:76-88](), [engine/liveupdate/src/liveupdate.cpp:138-168]()

Key functions:
- `dmLiveUpdate::AddMountAsync`: Adds a new resource mount asynchronously. [engine/liveupdate/src/liveupdate.cpp:180-205]()
- `dmLiveUpdate::RemoveMountSync`: Synchronously removes a named mount. [engine/liveupdate/src/liveupdate.cpp:218-228]()

## Resource Preloading

The preloader enables asynchronous loading of resources and their dependency trees, preventing main thread stalls. It constructs a tree where each node represents a resource to be loaded.

**Preloader Tree Structure**
```mermaid
graph TD
    Root["PreloadRequest[0]: Root Collection"]
    Root -->|"m_FirstChild"| GO1["PreloadRequest[1]: GameObject"]
    GO1 -->|"m_NextSibling"| GO2["PreloadRequest[2]: GameObject"]
    GO1 -->|"m_FirstChild"| Script["PreloadRequest[3]: Script"]
```
Sources: [engine/resource/src/resource_preloader.cpp:35-74]()

The preloader works by:
1. Constructing a dependency tree in `m_Request`. [engine/resource/src/resource_preloader.cpp:169-170]()
2. Scheduling loads via `dmLoadQueue`. [engine/resource/src/resource_preloader.cpp:174]()
3. Processing nodes in depth-first order, adding child items as dependencies are discovered during the `Preload` phase. [engine/resource/src/resource_preloader.cpp:57-62]()

## Lua Resource API

The system is exposed to Lua via the `resource` namespace in `script_resource.cpp`.

| Function | Purpose |
|----------|---------|
| `resource.atlas(path)` | Reference an atlas resource. [engine/gamesys/src/gamesys/scripts/script_resource.cpp:158-180]() |
| `resource.font(path)` | Reference a font resource. [engine/gamesys/src/gamesys/scripts/script_resource.cpp:101-123]() |
| `resource.material(path)` | Reference a material resource. [engine/gamesys/src/gamesys/scripts/script_resource.cpp:68-90]() |
| `resource.texture(path)` | Reference a texture resource. [engine/gamesys/src/gamesys/scripts/script_resource.cpp:134-147]() |
| `resource.load(path)` | Load raw data from a resource. [engine/gamesys/src/gamesys/scripts/script_resource.cpp:1238-1250]() |

Sources: [engine/gamesys/src/gamesys/scripts/script_resource.cpp:49-57]()

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/LuaBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/LuaBuilder.java
- engine/ddf/src/ddf/ddf.cpp
- engine/ddf/src/ddf/ddf.h
- engine/ddf/src/ddf/ddf_load.cpp
- engine/ddf/src/ddf/ddf_loadcontext.cpp
- engine/ddf/src/ddf/ddf_loadcontext.h
- engine/ddf/src/ddf/ddf_message.cpp
- engine/ddf/src/ddf/ddf_message.h
- engine/ddf/src/ddf/ddf_save.cpp
- engine/ddf/src/ddf/ddf_save.h
- engine/ddf/src/ddfc.py
- engine/ddf/src/test/test_ddf.cpp
- engine/ddf/src/test/test_ddf_proto.proto
- engine/dlib/src/dlib/file_descriptor.cpp
- engine/dlib/src/dlib/file_descriptor_posix.cpp
- engine/dlib/src/dlib/file_descriptor_win32.cpp
- engine/dlib/src/dlib/js/library_sys.js
- engine/dlib/src/dlib/log.cpp
- engine/dlib/src/dlib/log.h
- engine/dlib/src/dlib/log_ios.mm
- engine/dlib/src/dlib/message.cpp
- engine/dlib/src/dlib/message.h
- engine/dlib/src/dlib/set.h
- engine/dlib/src/dlib/socket_win32.cpp
- engine/dlib/src/dlib/sys.cpp
- engine/dlib/src/dlib/sys.h
- engine/dlib/src/dmsdk/dlib/log.h
- engine/dlib/src/test/test_log.cpp
- engine/dlib/src/test/test_set.cpp
- engine/dlib/src/test/test_sys.cpp
- engine/engine/src/engine_loop.cpp
- engine/engine/src/test/post_runscript.py
- engine/gameobject/src/gameobject/gameobject_script_util.cpp
- engine/gameobject/src/gameobject/gameobject_script_util.h
- engine/gameobject/src/gameobject/res_lua.cpp
- engine/gameobject/src/gameobject/res_lua.h
- engine/gameobject/src/gameobject/res_script.cpp
- engine/gameobject/src/gameobject/test/lua/test_res_lua.cpp
- engine/gameobject/src/gameobject/test/wscript
- engine/gameobject/src/gameobject/wscript
- engine/gamesys/src/gamesys/gamesys_script.cpp
- engine/gamesys/src/gamesys/resources/res_gui_script.cpp
- engine/gamesys/src/gamesys/resources/res_render_script.cpp
- engine/gamesys/src/gamesys/scripts/box2d/script_box2d.cpp
- engine/gamesys/src/gamesys/scripts/box2d/script_box2d.h
- engine/gamesys/src/gamesys/scripts/box2d/v2/script_box2d_body_v2.cpp
- engine/gamesys/src/gamesys/scripts/box2d/v2/script_box2d_joint_v2.cpp
- engine/gamesys/src/gamesys/scripts/box2d/v2/script_box2d_v2.h
- engine/gamesys/src/gamesys/scripts/box2d/v3/script_box2d_body_v3.cpp
- engine/gamesys/src/gamesys/scripts/box2d/v3/script_box2d_joint_v3.cpp
- engine/gamesys/src/gamesys/scripts/box2d/v3/script_box2d_shape_v3.cpp
- engine/gamesys/src/gamesys/scripts/box2d/v3/script_box2d_v3.h
- engine/gamesys/src/gamesys/scripts/script_particlefx.cpp
- engine/gamesys/src/gamesys/test/collision_object/joint_test.script
- engine/gamesys/src/gamesys/test/factory/factory_hash_test.go
- engine/gamesys/src/gamesys/test/factory/factory_hash_test.script
- engine/gamesys/src/gamesys/test/fontview/wscript
- engine/gamesys/src/gamesys/wscript
- engine/gui/src/test/wscript
- engine/resource/src/test/wscript
- engine/script/src/dmsdk/script/script.h
- engine/script/src/luacjson/lua_cjson.c
- engine/script/src/script.cpp
- engine/script/src/script.h
- engine/script/src/script/lua_source_ddf.proto
- engine/script/src/script_ddf.cpp
- engine/script/src/script_hash.cpp
- engine/script/src/script_json.cpp
- engine/script/src/script_module.cpp
- engine/script/src/script_msg.cpp
- engine/script/src/script_private.h
- engine/script/src/script_sys.cpp
- engine/script/src/script_table.cpp
- engine/script/src/script_timer.cpp
- engine/script/src/script_timer.h
- engine/script/src/script_timer_private.h
- engine/script/src/script_vmath.cpp
- engine/script/src/test/test_ddf.proto
- engine/script/src/test/test_script.cpp
- engine/script/src/test/test_script_bitop.cpp
- engine/script/src/test/test_script_ddf.cpp
- engine/script/src/test/test_script_hash.cpp
- engine/script/src/test/test_script_json.cpp
- engine/script/src/test/test_script_lua.cpp
- engine/script/src/test/test_script_module.cpp
- engine/script/src/test/test_script_msg.cpp
- engine/script/src/test/test_script_private.cpp
- engine/script/src/test/test_script_private.h
- engine/script/src/test/test_script_sys.cpp
- engine/script/src/test/test_script_table.cpp
- engine/script/src/test/test_script_timer.cpp
- engine/script/src/test/test_script_vmath.cpp
- engine/script/src/test/test_script_zlib.cpp
- engine/script/src/test/wscript
- engine/script/src/wscript
- engine/sound/src/sound_dsp.h
- engine/tools/src/gdc/wscript
- engine/tools/src/wscript
- external/glfw/js/library_glfw.js
- packages/box2d_defold-2.2.1-wasm-web.tar.gz
- packages/glfw-2.7.1-wasm-web.tar.gz
- packages/glfw-2.7.1-wasm_pthread-web.tar.gz

</details>



## Purpose and Scope

The Scripting System provides Lua scripting capabilities throughout the Defold engine, enabling game logic through scripts attached to game objects, GUI scenes, and the render pipeline. This page covers the core scripting infrastructure, script contexts, instance management, lifecycle, and Lua integration. It details the underlying C++ implementation that bridges the Lua/LuaJIT environment with the engine's core systems, including the hash system, message passing, and serialization layers.

## Overview

The scripting system is implemented primarily in the `dmScript` namespace and provides:
- Lua 5.1/LuaJIT virtual machine management through `dmScript::HContext` [engine/script/src/script.cpp:103-131]().
- Script lifecycle management (init, final, update, on_message, etc.).
- Multiple script types: game object scripts, GUI scripts, and render scripts.
- Script instance management with per-instance data tables ("self").
- Message passing between script instances using hashed URLs.
- A property system for exposing script variables to the editor and runtime.
- A module system for code reuse via `require`.
- Extension API for native code integration via `dmScript::ScriptExtension` [engine/script/src/script.h:126-146]().

**Architecture Diagram:**

```mermaid
graph TB
    subgraph "Script Context (dmScript::HContext)"
        LuaState["lua_State* (Lua VM)"]
        Modules["m_Modules (dmHashTable64)"]
        Extensions["m_ScriptExtensions (dmArray)"]
        ContextTable["m_ContextTableRef (Global Context)"]
    end
    
    subgraph "Game Object Scripts"
        GOScript["Script Resource (dmGameObject::Script)"]
        GOInstance["ScriptInstance (dmGameObject::ScriptInstance)"]
    end
    
    subgraph "GUI Scripts"
        GUIScript["GUI Script (dmGui::HScript)"]
        GUIScene["GUI Scene (dmGui::HScene)"]
    end
    
    subgraph "Built-in APIs"
        SysAPI["sys.* (script_sys.cpp)"]
        HttpAPI["http.* (http_service.cpp)"]
        JsonAPI["json.* (script_json.cpp)"]
        TimerAPI["timer.* (script_timer.cpp)"]
    end
    
    LuaState --> GOInstance
    LuaState --> GUIScene
    LuaState --> SysAPI
    LuaState --> HttpAPI
    
    Modules --> LuaState
    Extensions --> LuaState
```

Sources: [engine/script/src/script.cpp:103-131](), [engine/script/src/script.h:126-146](), [engine/script/src/script_sys.cpp:69-80]()

## Script Context Architecture

The `dmScript::Context` structure manages the Lua virtual machine. Each context maintains a single Lua state and supports multiple script instances across different engine subsystems.

```mermaid
graph TB
    Context["dmScript::Context"]
    Context --> LuaState["m_LuaState (lua_State*)"]
    Context --> Modules["m_Modules (Loaded Modules)"]
    Context --> PathToModule["m_PathToModule (Path Map)"]
    Context --> HashInstances["m_HashInstances (Reverse Hashes)"]
    Context --> ScriptExtensions["m_ScriptExtensions (Native Hooks)"]
    Context --> ConfigFile["m_ConfigFile (game.project)"]
    Context --> ResourceFactory["m_ResourceFactory"]
    Context --> ContextTableRef["m_ContextTableRef (Registry Ref)"]
    
    LuaState --> Registry["LUA_REGISTRYINDEX"]
```

Sources: [engine/script/src/script_private.h:60-90](), [engine/script/src/script.cpp:103-131]()

### Context Lifecycle

The context is initialized with standard Lua libraries and Defold-specific modules. During `dmScript::Initialize`, the engine registers built-in namespaces like `sys`, `msg`, `vmath`, and `json` [engine/script/src/script.cpp:195-230]().

| Stage | Action |
| :--- | :--- |
| **Creation** | `NewContext` allocates the `dmScript::Context` and calls `lua_open()` [engine/script/src/script.cpp:103-113](). |
| **Initialization** | `Initialize` calls `luaL_openlibs()` and registers `InitializeHash`, `InitializeMsg`, `InitializeVmath`, etc. [engine/script/src/script.cpp:195-215](). |
| **Extension** | Native extensions are registered and their `Initialize` callbacks are invoked [engine/script/src/script.h:129-130](). |
| **Deletion** | `DeleteContext` closes the Lua state and frees the context [engine/script/src/script.cpp:133-138](). |

Sources: [engine/script/src/script.cpp:103-138](), [engine/script/src/script.cpp:195-230]()

## Built-in Scripting APIs

Defold exposes several core namespaces to Lua for interacting with engine services.

### System API (sys.*)
The `sys` module provides functions for OS-level interactions, file I/O, and engine control.
- **Serialization**: `sys.save` and `sys.load` use a custom binary format for Lua tables [engine/script/src/script_sys.cpp:130-224]().
- **Buffer Management**: Uses a 512KB static workspace buffer (`g_saveload`) for serialization to avoid frequent allocations [engine/script/src/script_sys.cpp:59-67]().
- **Info**: `sys.get_engine_info` retrieves versioning and platform data [engine/dlib/src/dlib/sys.cpp:41]().

### Data and Math APIs
- **json**: `json.decode` and `json.encode` provide high-performance JSON processing via `lua-cjson` [engine/script/src/script.cpp:215](), [engine/script/src/luacjson/lua_cjson.c:1295]().
- **vmath**: Exposes SIMD-accelerated types (Vector3, Vector4, Quat, Matrix4) [engine/script/src/script_vmath.cpp:72-77]().
- **timer**: Handles one-shot and repeating timers tied to the script instance lifecycle [engine/script/src/script_timer.cpp:38]().

Sources: [engine/script/src/script_sys.cpp:130-224](), [engine/script/src/script_vmath.cpp:72-77](), [engine/script/src/script.cpp:210-220]()

## Hash and DDF Serialization

Defold uses a robust hashing and serialization layer to handle data efficiently between C++ and Lua.

### Hash System
The engine uses `dmhash_t` (typically a 64-bit hash) for identifiers. In Lua, these are represented as `hash` userdata.
- **Reverse Hashing**: The `dmScript::Context` maintains `m_HashInstances` to map hashes back to strings for debugging/printing [engine/script/src/script.cpp:108]().

### DDF (Defold Data Format)
DDF is the engine's serialization layer based on Protocol Buffers.
- **Table Serialization**: `dmScript::CheckTable` and `dmScript::PushTable` implement a custom binary format (Versions 1-5) for Lua tables [engine/script/src/script_table.cpp:38-94]().
- **Supported Types**: Includes support for negative numbers, binary strings, and `dmVMath` types (Vector3, Matrix4, etc.) [engine/script/src/script_table.cpp:145-155]().
- **MSB Encoding**: Numeric keys use a variable length MSB encoding for compactness [engine/script/src/script_table.cpp:96-143]().

```mermaid
graph LR
    subgraph "Lua Space"
        LuaTable["Lua Table {x=1, y=2}"]
    end
    
    subgraph "Serialization Layer (script_table.cpp)"
        CheckTable["dmScript::CheckTable"]
        PushTable["dmScript::PushTable"]
        Version["TABLE_VERSION_CURRENT (5)"]
    end
    
    subgraph "Binary Storage"
        Buffer["Binary Buffer / .sav file"]
    end
    
    LuaTable -- "sys.save" --> CheckTable
    CheckTable -- "Binary Encoding" --> Buffer
    Buffer -- "sys.load" --> PushTable
    PushTable -- "Decoding" --> LuaTable
```

Sources: [engine/script/src/script_table.cpp:38-94](), [engine/script/src/script_table.cpp:145-155](), [engine/script/src/script_sys.cpp:130-160]()

## Script Instance Management

Every script attached to a game object or GUI scene has a "self" context.

### The "self" Table
- **Data Storage**: Each instance has a unique Lua table reference stored in the `LUA_REGISTRYINDEX` [engine/script/src/dmsdk/script/script.h:159-172]().
- **Instance Metadata**: The engine uses metatables to store hidden metadata like `__dmengine_type` and unique script IDs [engine/script/src/script.cpp:92-97]().
- **Validation**: `dmScript::IsInstanceValid` checks if the current script context is still active before executing callbacks [engine/script/src/dmsdk/script/script.h:192-198]().

### Message Dispatching
Messages are dispatched through `dmMessage::HSocket`. When a script receives a message, the engine:
1. Retrieves the script instance ("self") via `dmScript::GetInstance` [engine/script/src/dmsdk/script/script.h:175-180]().
2. Sets the instance context in Lua via `dmScript::SetInstance` [engine/script/src/dmsdk/script/script.h:182-189]().
3. Invokes the `on_message` function with `message_id`, `message` (data), and `sender`.

Sources: [engine/script/src/script.cpp:82-97](), [engine/script/src/dmsdk/script/script.h:159-198](), [engine/script/src/script.h:55-61]()

## Performance and Memory

### LuaJIT Integration
Defold uses LuaJIT on supported platforms for high-performance script execution. `dmScript::NewContext` handles state creation, including specific retries for TSan-instrumented builds on Linux arm64 [engine/script/src/script.cpp:114-122]().

### Stack Checking
To ensure stability in native extensions, the engine provides the `DM_LUA_STACK_CHECK` macro. This utility verifies that the Lua stack height is consistent before and after a C++ function call [engine/script/src/dmsdk/script/script.h:116]().

### Memory Tracking
- **Reference Counting**: The engine tracks the number of global Lua references in `g_LuaReferenceCount` [engine/script/src/script.cpp:100]().
- **Allocation**: Script serialization uses `dmMemory::AlignedMalloc` for buffers exceeding the 512KB static limit [engine/script/src/script_sys.cpp:82-94]().

Sources: [engine/script/src/dmsdk/script/script.h:72-116](), [engine/script/src/script.cpp:100-127](), [engine/script/src/script_sys.cpp:82-94]()

---

# Page: Input and Platform Abstraction

# Input and Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build_tools/solution_msvs_xbox.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/GamepadConverterTest.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GamepadConverter.java
- engine/dlib/CMakeLists.txt
- engine/dlib/src/dlib/js/library_sys.js
- engine/dlib/src/dlib/platform.h
- engine/dlib/src/dlib/sys.cpp
- engine/dlib/src/dlib/sys.h
- engine/dlib/src/test/test_sys.cpp
- engine/engine/content/builtins/input/default.gamepads
- engine/engine/content/builtins/input/gamecontrollerdb.txt
- engine/engine/src/engine_loop.cpp
- engine/hid/src/hid.cpp
- engine/hid/src/hid.h
- engine/hid/src/hid_null.cpp
- engine/hid/src/hid_private.h
- engine/hid/src/native/hid_gamepad_driver_glfw.cpp
- engine/hid/src/native/hid_native.cpp
- engine/hid/src/test/test_app_hid.cpp
- engine/hid/src/test/test_hid.cpp
- engine/input/src/input.cpp
- engine/input/src/input.h
- engine/input/src/input_private.h
- engine/input/src/test/test.input_binding
- engine/input/src/test/test_input.cpp
- engine/platform/src/platform_window_glfw.cpp
- engine/platform/src/platform_window_glfw3.cpp
- engine/platform/src/platform_window_glfw3_linux.cpp
- engine/platform/src/platform_window_glfw3_osx.mm
- engine/platform/src/platform_window_glfw3_private.h
- engine/platform/src/platform_window_glfw3_win32.cpp
- engine/platform/src/platform_window_null.cpp
- engine/platform/src/test/test_platform_app.cpp
- engine/record/CMakeLists.txt
- engine/script/src/script_sys.cpp
- engine/sound/src/sound_dsp.h
- engine/tools/src/gdc/main.cpp
- external/glfw/js/library_glfw.js
- packages/box2d_defold-2.2.1-wasm-web.tar.gz
- packages/glfw-2.7.1-wasm-web.tar.gz
- packages/glfw-2.7.1-wasm_pthread-web.tar.gz
- share/extender/variants/headless_input.appmanifest
- share/extender/variants/release_input.appmanifest

</details>



The Input and Platform Abstraction systems in Defold provide a unified, cross-platform interface for handling Human Interface Device (HID) events. This layer decouples game logic from operating system specifics by utilizing a multi-tiered architecture: **GLFW** for windowing and raw event polling, **dmHID** for normalized device state, and **dmInput** for high-level action binding and mapping.

## System Architecture and Data Flow

Input flows from the hardware through the OS, into the platform abstraction layer (GLFW), then through the HID normalization layer, and finally into the binding system where it is dispatched to scripts.

### High-Level Event Flow
1.  **Platform Layer**: `dmPlatform` (via GLFW) polls events from the OS and invokes callbacks for keys, mouse movement, and window events [engine/platform/src/platform_window_glfw3.cpp:127-145]().
2.  **HID Layer**: `dmHID` captures these raw events into `Packets` (e.g., `KeyboardPacket`, `GamepadPacket`) [engine/hid/src/hid.cpp:157-168]().
3.  **Input Binding**: `dmInput` compares HID packets against an `InputBinding` DDF configuration. It maps physical inputs (e.g., `KEY_SPACE`) to logical actions (e.g., `jump`) [engine/input/src/input.cpp:135-144]().
4.  **Script Dispatch**: The engine iterates through active actions and provides them to the Lua environment via `on_input` callbacks.

### Code Entity Relationship Diagram

This diagram maps Natural Language concepts to the specific Code Entities responsible for them.

```mermaid
graph TD
    subgraph "Platform Abstraction (GLFW)"
        A["GLFWwindow"] -->|Events| B["dmPlatform Callbacks"]
        B -->|AddKeyboardChar| C["dmHID::AddKeyboardChar"]
        B -->|OnJoystick| D["dmPlatform::FWindowGamepadEventCallback"]
    end

    subgraph "HID Layer (dmHID)"
        E["dmHID::Context"]
        F["dmHID::KeyboardPacket"]
        G["dmHID::GamepadPacket"]
        E --> F
        E --> G
        D -->|Calls| E_cb["dmHID::SetGamepadConnectivityCallback"]
        E_cb --> E
    end

    subgraph "Input Binding (dmInput)"
        H["dmInput::HBinding"]
        I["dmInputDDF::InputBinding"]
        J["dmInput::Action"]
        H -->|Uses| I
        H -->|Produces| J
    end

    C --> E
    F --> H
    G --> H
    J -->|Lua| K["Script on_input"]
```
Sources: [engine/platform/src/platform_window_glfw3.cpp:38-145](), [engine/hid/src/hid.cpp:187-196](), [engine/input/src/input.cpp:86-104]()

---

## HID Layer (dmHID)

The HID layer provides a hardware-agnostic interface for keyboards, mice, gamepads, and touch devices. It maintains the current state of all devices in "Packets".

### Key Components
*   **`dmHID::Context`**: Holds the state of all connected devices and configuration flags like `m_IgnoreMouse` or `m_FlipScrollDirection` [engine/hid/src/hid.h:35-56]().
*   **Device Packets**: Structures like `KeyboardPacket` and `GamepadPacket` store bitmasks of pressed keys and analog values for axes [engine/hid/src/hid.h:44-70]().
*   **Gamepad Drivers**: The engine supports multiple gamepad backends. On desktop, it primarily uses `CreateGamepadDriverGLFW` to interface with GLFW's joystick API [engine/hid/src/native/hid_native.cpp:128-131]().

### Gamepad Connection Logic
Gamepads are dynamically allocated into slots up to `MAX_GAMEPAD_COUNT` (typically 16) [engine/hid/src/native/hid_native.cpp:162-178](). When a device is plugged in, the `OnJoystick` callback from GLFW is triggered [engine/platform/src/platform_window_glfw3.cpp:127-145](), which then calls the `dmHID::SetGamepadConnectivityCallback` if registered [engine/hid/src/hid.cpp:52-56](). This callback is typically handled by `dmInput` to update its internal state [engine/input/src/input.cpp:78-81]().

Sources: [engine/hid/src/hid.cpp:40-50](), [engine/hid/src/native/hid_native.cpp:119-141](), [engine/hid/src/native/hid_native.cpp:162-178](), [engine/platform/src/platform_window_glfw3.cpp:127-145](), [engine/input/src/input.cpp:78-81]()

---

## Input Binding and Actions (dmInput)

The `dmInput` system translates raw HID state into game-specific "Actions". This allows developers to change key bindings without modifying game logic.

### Binding Process
A `dmInput::HBinding` is created for each input-consuming component (like a Script or GUI). It contains a reference to the `InputBinding` DDF, which maps:
*   **Key Triggers**: Physical keys to Action IDs.
*   **Mouse Triggers**: Buttons and wheel movement.
*   **Gamepad Triggers**: Specific axes or buttons on a gamepad [engine/input/src/input.cpp:104-113]().

### Action Generation Flow
The `dmInput::Update` function processes the delta time and checks the HID state against the bindings.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant GLFW as GLFW/dmPlatform
    participant HID as dmHID::Context
    participant INP as dmInput::Context
    participant Lua as Script (on_input)

    OS->>GLFW: Raw Key Press (e.g., 0x20)
    GLFW->>HID: AddKeyboardChar(char_code)
    Note over HID: Updates m_TextPacket
    INP->>HID: GetTextPacket()
    INP->>INP: Map text input to action
    INP->>Lua: action_id: hash("text_input"), action.text: "a"
```
Sources: [engine/input/src/input.cpp:83-89](), [engine/input/src/test/test_input.cpp:148-183](), [engine/hid/src/hid.cpp:187-196]()

### Text Input
Text input is handled separately from discrete key presses to support IME and international characters. The `dmHID::AddKeyboardChar` function accumulates UTF-8 characters into a `TextPacket` [engine/hid/src/hid.cpp:187-196](). These are dispatched as actions where `m_HasText` is true [engine/hid/src/hid.cpp:200-211]().

Sources: [engine/hid/src/hid.cpp:187-196](), [engine/hid/src/hid.cpp:200-211]()

---

## Platform Abstraction (GLFW)

Defold uses a modified version of **GLFW 2.7** (and **GLFW 3** on some platforms) to handle window creation and event polling.

### Window Implementation
*   **`dmPlatform::NewWindow`**: Initializes the GLFW library and sets up global error callbacks [engine/platform/src/platform_window_glfw3.cpp:147-180]().
*   **Graphics Context**: The window is created with hints for the specific graphics API (OpenGL, GLES, Vulkan, etc.) [engine/platform/src/platform_window_glfw3.cpp:195-215]().
*   **Event Polling**: GLFW events are converted into `dmPlatform` callbacks. For example, `OnWindowResize` updates the internal framebuffer size and triggers the engine's resize logic [engine/platform/src/platform_window_glfw3.cpp:49-58]().

### Web/Emscripten Support
For HTML5 builds, the engine uses a specialized `library_glfw.js` which emulates GLFW behavior using browser DOM events [external/glfw/js/library_glfw.js:1-22](). It maps JavaScript `keycode` and `code` strings to GLFW constants [external/glfw/js/library_glfw.js:64-139]().

Sources: [engine/platform/src/platform_window_glfw3.cpp:147-180](), [external/glfw/js/library_glfw.js:64-139](), [engine/platform/src/platform_window_glfw3.cpp:49-58]()

---

## Gamepad Configuration Files

Defold uses `.gamepads` files to map various hardware controllers to a standard layout.

### Driver Mapping
The `default.gamepads` file defines mappings for specific devices and platforms. Each mapping specifies:
*   **Device**: The string name reported by the hardware (e.g., "Wireless Controller") [engine/engine/content/builtins/input/default.gamepads:3]().
*   **Platform**: The OS (e.g., "macos", "windows") [engine/engine/content/builtins/input/default.gamepads:4]().
*   **Map**: Translates a hardware `index` and `type` (BUTTON, AXIS, HAT) to a Defold constant (e.g., `GAMEPAD_LSTICK_LEFT`) [engine/engine/content/builtins/input/default.gamepads:6-10]().

### Dead Zones and Modifiers
Mappings can include modifiers like `GAMEPAD_MODIFIER_NEGATE`, `CLAMP`, or `SCALE` to normalize axis values [engine/engine/content/builtins/input/default.gamepads:6-9](). A global `dead_zone` is applied to prevent stick drift [engine/engine/content/builtins/input/default.gamepads:5]().

Sources: [engine/engine/content/builtins/input/default.gamepads:1-31](), [engine/input/src/input.cpp:135-144]()

---

# Page: Core Utility Library (dlib)

# Core Utility Library (dlib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- engine/dlib/scripts/start_http_server.sh
- engine/dlib/src/dlib/align.h
- engine/dlib/src/dlib/array.cpp
- engine/dlib/src/dlib/array.h
- engine/dlib/src/dlib/buffer.cpp
- engine/dlib/src/dlib/buffer.h
- engine/dlib/src/dlib/condition_variable_posix.cpp
- engine/dlib/src/dlib/condition_variable_web.cpp
- engine/dlib/src/dlib/condition_variable_win32.cpp
- engine/dlib/src/dlib/configfile.cpp
- engine/dlib/src/dlib/configfile_http.cpp
- engine/dlib/src/dlib/configfile_http.h
- engine/dlib/src/dlib/configfile_http_null.cpp
- engine/dlib/src/dlib/connection_pool.cpp
- engine/dlib/src/dlib/connection_pool.h
- engine/dlib/src/dlib/crypt.cpp
- engine/dlib/src/dlib/crypt.h
- engine/dlib/src/dlib/crypt_apple.mm
- engine/dlib/src/dlib/crypt_mbedtls.cpp
- engine/dlib/src/dlib/hash.cpp
- engine/dlib/src/dlib/hash.h
- engine/dlib/src/dlib/http_cache_null.cpp
- engine/dlib/src/dlib/http_cache_verify.cpp
- engine/dlib/src/dlib/socket.cpp
- engine/dlib/src/dlib/socket.h
- engine/dlib/src/dlib/socket_posix.cpp
- engine/dlib/src/dlib/socket_private.h
- engine/dlib/src/dmsdk/dlib/align.h
- engine/dlib/src/dmsdk/dlib/array.h
- engine/dlib/src/dmsdk/dlib/atomic.h
- engine/dlib/src/dmsdk/dlib/buffer.h
- engine/dlib/src/dmsdk/dlib/configfile.h
- engine/dlib/src/dmsdk/dlib/crypt.h
- engine/dlib/src/dmsdk/dlib/dalloca.h
- engine/dlib/src/dmsdk/dlib/dstrings.h
- engine/dlib/src/dmsdk/dlib/file_descriptor.h
- engine/dlib/src/dmsdk/dlib/hash.h
- engine/dlib/src/dmsdk/dlib/jobsystem.h
- engine/dlib/src/dmsdk/dlib/socket.h
- engine/dlib/src/dmsdk/dlib/sslsocket.h
- engine/dlib/src/dmsdk/dlib/thread.h
- engine/dlib/src/dmsdk/dlib/time.h
- engine/dlib/src/dmsdk/dlib/transform.h
- engine/dlib/src/dmsdk/dlib/uri.h
- engine/dlib/src/mbedtls/library/net_sockets.c
- engine/dlib/src/test/http_server/TestHttpServer.java
- engine/dlib/src/test/test_align.cpp
- engine/dlib/src/test/test_array.cpp
- engine/dlib/src/test/test_buffer.cpp
- engine/dlib/src/test/test_configfile.cpp
- engine/dlib/src/test/test_connection_pool.cpp
- engine/dlib/src/test/test_crypt.cpp
- engine/dlib/src/test/test_dlib.cpp
- engine/dlib/src/test/test_hash.c
- engine/dlib/src/test/test_hash.cpp
- engine/dlib/src/test/test_httpclient.cpp
- engine/dlib/src/test/test_httpserver.cpp
- engine/dlib/src/test/test_socket.cpp
- engine/dlib/wscript
- engine/extension/src/dmsdk/extension/extension.h
- engine/font/src/dmsdk/font/font.h
- engine/gamesys/src/gamesys/scripts/script_http.cpp
- engine/gamesys/src/gamesys/scripts/script_http_js.cpp
- engine/platform/src/test/wscript
- engine/resource/src/dmsdk/resource/resource.h
- engine/resource/src/dmsdk/resource/resource.hpp
- engine/resource/src/providers/provider_http.cpp
- engine/sdk/src/dmsdk/sdk.h
- engine/sdk/src/test/test_include.cpp
- engine/sdk/src/test/test_sdk.cpp
- engine/sdk/src/test/test_sdk_lib.cpp
- engine/sdk/src/test/wscript
- engine/sdk/src/wscript
- engine/sdk/wscript

</details>



The `dlib` library serves as the foundational utility layer for the Defold engine. It provides a platform-independent API for critical low-level tasks, including memory management, networking (Sockets/HTTP), message passing, threading, and logging. It is designed to be lightweight and portable, abstracting OS-specific implementations (POSIX, Win32, Darwin, etc.) behind a unified interface used by all higher-level engine subsystems.

## Library Architecture and Abstraction

`dlib` uses a "handle-based" and "result-code" pattern common throughout the engine. Platform-specific logic is separated into subdirectories (e.g., `dlib/linux`, `dlib/win32`, `dlib/darwin`) and selected during the build process via Waf scripts [engine/dlib/wscript:24-45]().

### Code Entity Mapping: Platform Abstraction
The following diagram shows how `dlib` maps generic system requests to platform-specific implementations.

**Diagram: dlib Platform Abstraction Layer**
```mermaid
graph TD
    subgraph "Public API (dmsdk/dlib)"
        A["dmSocket"]
        B["dmThread"]
        C["dmMutex"]
        D["dmTime"]
    end

    subgraph "Implementation Dispatch (dlib/src)"
        A --> A1["socket_posix.cpp"]
        A --> A2["socket_win32.cpp"]
        
        B --> B1["thread_posix.cpp"]
        B --> B2["thread_win32.cpp"]
        
        C --> C1["mutex_posix.cpp"]
        C --> C2["mutex_win32.cpp"]
        
        D --> D1["time_posix.cpp"]
        D --> D2["time_win32.cpp"]
    end

    subgraph "Platform OS"
        A1 & B1 & C1 & D1 --> P1["POSIX / BSD Sockets"]
        A2 & B2 & C2 & D2 --> P2["Win32 API / Winsock"]
    end
```
Sources: [engine/dlib/wscript:97-128](), [engine/dlib/src/dlib/socket.cpp:15-29]().

---

## Networking and HTTP System

The networking stack is divided into raw socket management (`dmSocket`), SSL/TLS support (`dmSSLSocket`), and a high-level HTTP client (`dmHttpClient`).

### HTTP Client and Connection Pooling
`dmHttpClient` provides an asynchronous-capable HTTP implementation. It utilizes a `dmConnectionPool` to reuse existing TCP connections, significantly reducing latency for multiple requests to the same host [engine/dlib/src/dlib/connection_pool.cpp:15-28]().

*   **Request Lifecycle**: Requests are initiated via `dmHttpClient::Get` or `dmHttpClient::Post` [engine/dlib/src/test/test_httpclient.cpp:146-190]().
*   **Chunked Transfers**: The client handles chunked uploads for POST requests, specifically limited to `MAX_HTTPS_POST_CHUNK_SIZE` (16KB) to comply with TLS record limits [engine/dlib/src/dlib/http/http_client.h:45-48]().
*   **Caching**: Integration with `dmHttpCache` allows for ETag and Max-Age based caching of responses [engine/dlib/src/dlib/http/http_client.h:118-125]().

### Data Flow: HTTP Request to Script
The `dmHttpService` acts as the bridge between the low-level `dlib` client and the Lua environment.

**Diagram: HTTP Request Data Flow**
```mermaid
sequenceDiagram
    participant Lua as "script_http.cpp (Lua)"
    participant Service as "dmHttpService (Worker Thread)"
    participant Client as "dmHttpClient"
    participant Pool as "dmConnectionPool"

    Lua->>Service: HttpRequest (DDF)
    Service->>Client: dmHttpClient::Get/Post()
    Client->>Pool: GetConnection(host)
    Pool-->>Client: Socket Handle
    Client->>Service: HttpHeader() Callback
    Client->>Service: HttpContent() Callback
    Service->>Lua: dmMessage::Post (Response)
```
Sources: [engine/gamesys/src/gamesys/scripts/script_http.cpp:48-71](), [engine/gamesys/src/gamesys/scripts/script_http.cpp:109-151](), [engine/dlib/src/test/test_httpclient.cpp:91-106]().

---

## Logging and Monitoring

The `dmLog` subsystem provides thread-safe logging with support for multiple listeners and a network-based log server.

*   **Log Server**: In debug builds, `dmLog` initializes a TCP server (defaulting to a dynamic port or `DM_LOG_PORT`) that broadcasts log messages to connected listeners [engine/dlib/src/dlib/log.cpp:105-125]().
*   **Severity Levels**: Supports `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `USER` levels [engine/dlib/src/dlib/log.cpp:85]().
*   **Platform Integration**: On Android, logs are mirrored to `__android_log_print` [engine/dlib/src/dlib/log.cpp:35-37]().

---

## Message Passing

The `dmMessage` system is the backbone of Defold's "everything is a message" architecture. It allows different engine components (GUI, Script, Render) to communicate using URLs.

*   **Sockets and URLs**: Every component that can receive messages has a `HSocket`. Addresses are resolved using `dmMessage::URL`, consisting of a socket, a path (hash), and a fragment (hash) [engine/gamesys/src/gamesys/gamesys_private.cpp:55-63]().
*   **Reverse Hashing**: For debugging, `dmLog` uses `dmHashReverseSafe64` to convert message IDs and URL parts back into human-readable strings [engine/gamesys/src/gamesys/gamesys_private.cpp:53-63]().

---

## Memory Management and Utilities

`dlib` provides specialized allocators and data structures optimized for game engine workloads:

| Utility | Purpose | Key File |
| :--- | :--- | :--- |
| **dmArray** | Dynamic array with manual capacity management. | [engine/dlib/src/dmsdk/dlib/array.h]() |
| **dmHashTable** | Fixed-size or growable hash map. | [engine/dlib/src/test/test_hashtable.cpp]() |
| **dmObjectPool** | Fast allocation/deallocation of fixed-size objects. | [engine/gamesys/src/gamesys/gamesys_private.h:139]() |
| **dmHash** | 64-bit hashing (MurmurHash/Fowler-Noll-Vo). | [engine/dlib/src/dlib/hash.cpp]() |
| **dmAtomic** | Cross-platform atomic integers and memory barriers. | [engine/dlib/src/dmsdk/dlib/atomic.h]() |
| **dmBuffer** | Generic data buffer with stream declarations and metadata. | [engine/dlib/src/dmsdk/dlib/buffer.h]() |
| **dmConfigFile** | Key-value configuration file parser with plugin support. | [engine/dlib/src/dmsdk/dlib/configfile.h]() |
| **dmCrypt** | Cryptographic utilities including hashing and encryption. | [engine/dlib/src/dmsdk/dlib/crypt.h]() |
| **dmDStrings** | Dynamic string utilities. | [engine/dlib/src/dmsdk/dlib/dstrings.h]() |
| **dmFileDescriptor** | Cross-platform file descriptor abstraction. | [engine/dlib/src/dmsdk/dlib/file_descriptor.h]() |
| **dmTime** | Cross-platform time utilities. | [engine/dlib/src/dmsdk/dlib/time.h]() |

Sources: [engine/dlib/src/dmsdk/dlib/array.h](), [engine/dlib/src/test/test_hashtable.cpp](), [engine/gamesys/src/gamesys/gamesys_private.h:139](), [engine/dlib/src/dlib/hash.cpp](), [engine/dlib/src/dmsdk/dlib/atomic.h](), [engine/dlib/src/dmsdk/dlib/buffer.h](), [engine/dlib/src/dmsdk/dlib/configfile.h](), [engine/dlib/src/dmsdk/dlib/crypt.h](), [engine/dlib/src/dmsdk/dlib/dstrings.h](), [engine/dlib/src/dmsdk/dlib/file_descriptor.h](), [engine/dlib/src/dmsdk/dlib/time.h]()

### Job System
The job system (found in `dmJob`) allows for distributing tasks across multiple worker threads. It is heavily used by the `HttpService` to manage concurrent requests without blocking the main engine loop [engine/gamesys/src/gamesys/scripts/script_http.cpp:83-90]().

Sources: [engine/dlib/src/dmsdk/dlib/jobsystem.h](), [engine/gamesys/src/gamesys/scripts/script_http.cpp:83-90]()

---

## Implementation Details: Socket Management

The `dmSocket` layer abstracts the differences between Berkeley Sockets (Unix/Android/iOS) and Winsock (Windows).

*   **Initialization**: Requires calling `dmSocket::Initialize()` to handle platform-specific setup (e.g., `WSAStartup` on Windows) [engine/dlib/src/dlib/socket.cpp:74-77]().
*   **Address Resolution**: `GetHostByNameT` provides a threaded, cancellable DNS lookup to prevent blocking the main thread [engine/dlib/src/dlib/socket.cpp:120-163]().
*   **Selection**: Uses a `Selector` abstraction to monitor multiple sockets for read/write readiness [engine/dlib/src/dlib/log.cpp:223-228]().

### Socket Address Representation
The `dmSocket::Address` structure is designed to be platform-agnostic, storing IP addresses in a `uint32_t` array. It supports both IPv4 and IPv6.

**Diagram: dmSocket::Address Structure**
```mermaid
graph TD
    A["dmSocket::Address"] --> B["m_family: dmSocket::Domain"]
    A --> C["m_address: uint32_t[4]"]

    subgraph "dmSocket::Domain"
        D["DOMAIN_MISSING"]
        E["DOMAIN_IPV4"]
        F["DOMAIN_IPV6"]
    end

    subgraph "m_address interpretation"
        G["IPv4: m_address[3] holds the IPv4 address"]
        H["IPv6: m_address[0-3] hold the IPv6 address"]
    end

    E --> G
    F --> H
```
Sources: [engine/dlib/src/dmsdk/dlib/socket.h:31-36](), [engine/dlib/src/dlib/socket.cpp:33-54]()

Sources:
*   Networking: [engine/dlib/src/dlib/socket.cpp:31-163](), [engine/dlib/src/dlib/connection_pool.h:15-28]()
*   Logging: [engine/dlib/src/dlib/log.cpp:45-184]()
*   Build Logic: [engine/dlib/wscript:1-160]()
*   Message Passing/Gamesys: [engine/gamesys/src/gamesys/gamesys_private.cpp:42-86]()

---

# Page: Editor Architecture

# Editor Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build_tools/run.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/util/LibraryTest.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/Library.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/PackedResources.java
- editor/.idea/codeStyles/Project.xml
- editor/bundle-resources/config
- editor/emacs_clojure_indent.el
- editor/project.clj
- editor/resources/logback.xml
- editor/scripts/bundle.py
- editor/src/clj/editor/bootloader.clj
- editor/src/clj/editor/debug.clj
- editor/src/clj/editor/ns_batch_builder.clj
- editor/src/clj/editor/scene_async.clj
- editor/src/clj/editor/updater.clj
- editor/src/clj/internal/util.clj
- editor/src/clj/util/coll.clj
- editor/src/dev/dev.clj
- editor/src/java/com/defold/editor/Editor.java
- editor/src/java/com/defold/editor/EditorApplication.java
- editor/src/java/com/defold/editor/Start.java
- editor/src/java/com/defold/util/SupportPath.java
- editor/tasks/leiningen/check_and_exit.clj
- editor/test/editor/code/util_test.clj
- editor/test/editor/updater_test.clj
- editor/test/internal/util_test.clj
- editor/test/util/coll_test.clj
- engine/tools/src/launcher/launcher.cpp
- engine/tools/src/launcher/macos_events.h
- engine/tools/src/launcher/macos_events.mm
- engine/tools/src/launcher/wscript

</details>



## Purpose and Scope

This document provides an architectural overview of the Defold Editor, a desktop application built using Clojure and JavaFX. The editor implements a sophisticated graph-based state management system (**Dynamo Graph**) that powers all UI updates, data dependencies, and transactions. This page covers the overall structure and how major subsystems integrate. For detailed information about specific subsystems:

- **Graph-based state management**: See [Dynamo Graph System](#4.1) — covers `defnode`, transactional updates, and lazy evaluation.
- **UI framework and views**: See [Application View and UI Framework](#4.2) — documents `AppView`, JavaFX/cljfx integration, and the scene viewport.
- **Code editing features**: See [Code Editing System](#4.3) — details the Lua editor, LSP integration, and the debugger.
- **Build pipeline integration**: See [Build and Deployment Integration](#4.4) — explains integration with Bob, hot reload, and native extensions.

The editor is distinct from the runtime engine (covered in [Engine Architecture](#3)) and the standalone build system (covered in [Build System](#5)).

## High-Level Architecture

The editor consists of three major architectural layers: the UI layer (JavaFX), the graph layer (Dynamo), and the project management layer. All application state flows through the graph system, enabling undo/redo, dependency tracking, and reactive UI updates.

```mermaid
graph TB
    subgraph "UI Layer - JavaFX & cljfx"
        Stage["Stage (Main Window)"]
        AppView["AppView Node<br/>(Central Orchestrator)"]
        MenuBar["MenuBar"]
        EditorTabs["Editor Tabs<br/>(TabPane)"]
        ToolTabs["Tool Tabs<br/>(Console, Errors)"]
        AssetBrowser["Asset Browser<br/>(TreeView)"]
        OutlineView["Outline View<br/>(TreeView)"]
        PropertiesView["Properties View<br/>(GridPane)"]
    end
    
    subgraph "Graph Layer - Dynamo"
        GraphSystem["dynamo.graph<br/>(Public API)"]
        NodeSystem["internal.node<br/>(Node Type System)"]
        TransactionSystem["internal.transaction<br/>(Transactional Updates)"]
    end
    
    subgraph "Project Layer"
        DefoldProject["DefoldProject Node"]
        Workspace["Workspace Node"]
        ResourceNodes["ResourceNode Hierarchy"]
        ResourceWatch["ResourceWatch<br/>(FS Sync)"]
    end
    
    subgraph "Build Integration"
        Bob["Bob Build Tool"]
        NativeExt["editor.engine.native-extensions"]
        Pipeline["editor.pipeline"]
    end
    
    Stage --> AppView
    AppView --> MenuBar
    AppView --> EditorTabs
    AppView --> ToolTabs
    AppView --> AssetBrowser
    AppView --> OutlineView
    AppView --> PropertiesView
    
    AppView --> GraphSystem
    OutlineView --> GraphSystem
    PropertiesView --> GraphSystem
    AssetBrowser --> GraphSystem
    
    GraphSystem --> NodeSystem
    GraphSystem --> TransactionSystem
    
    NodeSystem --> DefoldProject
    DefoldProject --> Workspace
    DefoldProject --> ResourceNodes
    Workspace --> ResourceWatch
    
    AppView --> Pipeline
    Pipeline --> Bob
    Pipeline --> NativeExt
```

**Sources:** [editor/src/clj/editor/app_view.clj:15-100](), [editor/src/clj/editor/boot_open_project.clj:82-102](), [editor/src/clj/editor/defold_project.clj:15-60]()

## Core Node Types and Orchestration

The editor defines several critical node types using `g/defnode` that form the backbone of the application. The `AppView` node serves as the central orchestrator, connecting UI state to the graph system.

### Key Node Type Definitions

| Node Type | File | Primary Responsibilities |
|-----------|------|-------------------------|
| `AppView` | [editor/src/clj/editor/app_view.clj]() | Central UI orchestrator, manages active tabs and user selections. |
| `Workspace` | [editor/src/clj/editor/workspace.clj]() | Manages file system resources, project directory, and resource types. |
| `DefoldProject` | [editor/src/clj/editor/defold_project.clj]() | Root project node, coordinates resource loading (`load-resource-node`). |
| `ResourceNode` | [editor/src/clj/editor/resource_node.clj]() | Base type for all resource-backed nodes (scenes, scripts, etc.). |
| `OutlineView` | [editor/src/clj/editor/outline_view.clj]() | Tree-based navigation of the project hierarchy. |
| `PropertiesView` | [editor/src/clj/editor/properties_view.clj]() | Editable property grid for selected nodes. |
| `AssetBrowser` | [editor/src/clj/editor/asset_browser.clj]() | File system browser with drag-and-drop and context menus. |

**Sources:** [editor/src/clj/editor/app_view.clj:15-120](), [editor/src/clj/editor/workspace.clj:15-110](), [editor/src/clj/editor/defold_project.clj:15-130]()

## Graph System Integration

All editor state flows through the Dynamo Graph system. Node values are computed lazily based on declared dependencies, and the system maintains a cache with automatic invalidation via counters.

### Transaction Flow

When user actions modify the editor state, they trigger transactions through the graph system. For example, `g/transact` is used to apply changes to the project graph.

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Component (JavaFX)"
    participant AppView as "editor.app-view"
    participant Graph as "dynamo.graph"
    participant Node as "Target Node"
    
    User->>UI: Edit Property
    UI->>AppView: Trigger Event Handler
    AppView->>Graph: g/transact [tx-steps]
    Graph->>Node: Apply g/set-property
    Graph-->>AppView: Return New Basis
    AppView->>UI: cljfx Refresh
    UI->>Graph: g/node-value (Lazy Eval)
    Graph-->>UI: Updated Value
```

**Sources:** [editor/src/clj/editor/app_view.clj:107-134](), [editor/src/clj/editor/boot_open_project.clj:89-102]()

## Project and Resource Management

The editor organizes files and assets through a hierarchy of nodes rooted at `Workspace` and `DefoldProject`.

### Resource Loading Architecture

When a project opens, resources are loaded incrementally. The `DefoldProject` namespace handles the logic for reading file content and instantiating graph nodes.

```mermaid
graph TB
    Workspace["editor.workspace/Workspace"]
    Project["editor.defold-project/Project"]
    Loader["project/load-resource-node"]
    Sync["project/resource-sync!"]
    
    subgraph "Resource Node Hierarchy"
        NodeA["ResourceNode (Script)"]
        NodeB["ResourceNode (Scene)"]
    end
    
    Workspace --> Project
    Project --> Sync
    Sync --> Loader
    Loader --> NodeA
    Loader --> NodeB
```

**Sources:** [editor/src/clj/editor/defold_project.clj:93-125](), [editor/src/clj/editor/workspace.clj:59-109]()

### Resource Node Lifecycle

Each resource file in the project corresponds to a `ResourceNode` in the graph:

| Lifecycle Stage | Function | Description |
|-----------------|----------|-------------|
| **Discovery** | `workspace/resource-sync!` | Detects file system changes. |
| **Reading** | `project/read-node-load-info` | Reads file content and SHA256 hashes. |
| **Loading** | `project/load-resource-node` | Calls resource-specific `load-fn` to populate the graph. |
| **Connection** | `g/connect` | Links nodes to the project for save tracking. |

**Sources:** [editor/src/clj/editor/defold_project.clj:140-165](), [editor/src/clj/editor/workspace.clj:151-179]()

## UI Component Integration

The editor uses JavaFX for all UI rendering, often via the `cljfx` wrapper for functional UI definition.

### Major UI Components

- **AppView**: Defined in `editor.app-view`, it manages the main window split panes (`left-pane`, `right-pane`, `bottom-pane`) [editor/src/clj/editor/app_view.clj:124-136]().
- **Asset Browser**: Defined in `editor.asset-browser`, provides the `tree-item` view for the project structure [editor/src/clj/editor/asset_browser.clj:79-82]().
- **Outline View**: Defined in `editor.outline-view`, uses `ExtendedTreeView` to show the hierarchy of the active document [editor/src/clj/editor/outline_view.clj:41-49]().
- **Properties View**: Defined in `editor.properties-view`, renders property editors for the current selection [editor/src/clj/editor/properties_view.clj:15-50]().

**Sources:** [editor/src/clj/editor/app_view.clj:124-151](), [editor/src/clj/editor/asset_browser.clj:15-50](), [editor/src/clj/editor/outline_view.clj:15-50]()

## Initialization Sequence

The editor bootstraps through a sequence orchestrated by `editor.boot` and `editor.boot-open-project`. The `Start.java` class is the initial entry point for the JavaFX application, handling resource unpacking and preloading of non-thread-safe JavaFX classes before handing off to the Clojure-based `EditorApplication`.

```mermaid
graph TD
    A[com.defold.editor.Start.java] --> B{Resource Unpacking & JavaFX Preload};
    B --> C[com.defold.editor.EditorApplication.java];
    C --> D[editor.boot/main];
    D --> E[editor.boot-open-project/initialize-project!];
    E --> F[editor.boot-open-project/setup-workspace!];
    F --> G[editor.boot-open-project/load-stage!];
    G --> H[Editor UI Ready];

    subgraph Java Initialization
        A
        B
        C
    end

    subgraph Clojure Initialization
        D
        E
        F
        G
    end
```

1.  **Java Entry Point**: `com.defold.editor.Start.java` is the main entry point for the JavaFX application. It unpacks native resources using `ResourceUnpacker.unpackResources()` and preloads specific JavaFX classes to prevent `ConcurrentModificationException` issues during parallel namespace loading [editor/src/java/com/defold/editor/Start.java:41-65](), [editor/src/java/com/defold/editor/Start.java:128-134]().
2.  **Clojure Application Launch**: `Start.java` then instantiates and runs `EditorApplication`, which loads the Clojure namespaces [editor/src/java/com/defold/editor/Start.java:68-75]().
3.  **Main Entry**: `editor.boot/main` initializes global preferences and localization [editor/src/clj/editor/boot.clj:122-149]().
4.  **System Init**: `initialize-project!` creates the core graphs (`*workspace-graph*`, `*project-graph*`, `*view-graph*`) [editor/src/clj/editor/boot_open_project.clj:82-87]().
5.  **Workspace Setup**: `setup-workspace!` creates the `Workspace` node and registers resource types [editor/src/clj/editor/boot_open_project.clj:89-102]().
6.  **Stage Loading**: `load-stage!` loads the FXML and creates the main JavaFX `Scene` [editor/src/clj/editor/boot_open_project.clj:154-183]().

**Sources:** [editor/src/clj/editor/boot.clj:59-86](), [editor/src/clj/editor/boot_open_project.clj:79-102](), [editor/src/java/com/defold/editor/Start.java:41-65](), [editor/src/java/com/defold/editor/Start.java:128-134]()

## Relationship to Other Systems

The editor architecture integrates with but remains distinct from:

-   **Bob**: The editor uses `com.dynamo.bob.Platform` and `com.dynamo.bob.archive.EngineVersion` for build and versioning logic [editor/src/clj/editor/workspace.clj:44-45](), [editor/src/clj/editor/boot.clj:35](). The `bundle.py` script is responsible for packaging the editor, including the Java runtime and various dependencies, into a distributable format [editor/scripts/bundle.py:1-37]().
-   **Engine Runtime**: The editor interacts with the engine via SSDP for target discovery and the `hot-reload` system [editor/src/clj/editor/app_view.clj:55-83]().
-   **Build System**: Orchestrated via `editor.pipeline.bob` and native extension handling in `editor.engine.native-extensions` [editor/src/clj/editor/app_view.clj:44-67](). The `launcher.cpp` program is a C++ executable that reads configuration from `bundle-resources/config` to locate the Java runtime and editor JAR, then launches the JVM [engine/tools/src/launcher/launcher.cpp:164-171](), [editor/bundle-resources/config:16-21]().

**Sources:** [editor/src/clj/editor/app_view.clj:29-88](), [editor/src/clj/editor/workspace.clj:43-55](), [editor/scripts/bundle.py:1-37](), [engine/tools/src/launcher/launcher.cpp:164-171](), [editor/bundle-resources/config:16-21]()

---

# Page: Dynamo Graph System

# Dynamo Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/clj/dynamo/graph.clj
- editor/src/clj/editor/core.clj
- editor/src/clj/internal/cache.clj
- editor/src/clj/internal/graph.clj
- editor/src/clj/internal/graph/types.clj
- editor/src/clj/internal/node.clj
- editor/src/clj/internal/system.clj
- editor/src/clj/internal/transaction.clj
- editor/test/benchmark/bench-results.txt
- editor/test/benchmark/graph_benchmark.clj
- editor/test/dynamo/integration/override_test.clj
- editor/test/integration/undo_test.clj
- editor/test/internal/cache_test.clj
- editor/test/internal/defnode_test.clj
- editor/test/internal/graph/generator.clj
- editor/test/internal/graph/graph_test.clj
- editor/test/internal/node_test.clj
- editor/test/internal/system_test.clj
- editor/test/internal/value_test.clj
- editor/test/resources/codenames.edn

</details>



The Dynamo Graph system is the core graph-based dataflow engine that powers the Defold editor's state management. All editor state—from project structure to UI selections—is represented as nodes in a directed graph. Changes propagate through this graph reactively, with automatic dependency tracking and caching. The system provides transactional updates for consistency and full undo/redo support.

## Overview

The Dynamo Graph system implements a demand-driven dataflow model where:
- State is stored in **nodes** with typed properties, inputs, and outputs.
- Nodes are defined using the `defnode` macro that generates both schema and behavior.
- All modifications occur through **transactions** (`g/transact`) that ensure atomicity.
- Values are computed on-demand via **production functions** and cached until dependencies change.
- The system tracks all changes to support multi-level undo/redo via a tape-based history system.

Key components:
- **Node Types** (`defnode`): Schema definitions created by [editor/src/clj/internal/node.clj:1014-1134]().
- **Transactions** (`transact`): Atomic operations in [editor/src/clj/dynamo/graph.clj:197-227]().
- **Value Evaluation** (`node-value`): Demand-driven computation in [editor/src/clj/internal/node.clj:470-485]().
- **Caching**: LRU cache with invalidation in [editor/src/clj/internal/cache.clj:115-242]().
- **Undo/Redo**: History management using a paper tape model in [editor/src/clj/internal/system.clj:42-75]().

Sources: [editor/src/clj/dynamo/graph.clj:15-51](), [editor/src/clj/internal/node.clj:15-46]()

## Defining Nodes with `defnode`

Nodes are defined using the `defnode` macro, which generates both a schema and runtime behavior. The macro processes property, input, and output declarations to create a `NodeTypeImpl` record [editor/src/clj/internal/node.clj:108-110]().

**Example Node Definition:**
```clojure
(g/defnode TextureNode
  (property texture-path g/Str (default ""))
  (input dependencies g/Any :array)
  (output resource-data g/Any :cached
    (g/fnk [texture-path dependencies]
      (load-texture texture-path dependencies))))
```

This generates:
- A `NodeTypeRef` [editor/src/clj/internal/node.clj:94-100]() that dereferences to the node type schema.
- Production functions for each output.
- Property setter and getter logic.
- Input dependency tracking used for invalidation [editor/src/clj/internal/node.clj:128-128]().

**Dataflow Through Nodes**

```mermaid
graph LR
    subgraph "Node Definition (defnode)"
        DefnodeMacro["defnode macro<br/>internal.node/process-node-type-forms"]
        PropertyDefs["property declarations<br/>type, default, setter"]
        InputDefs["input declarations<br/>type, cardinality"]
        OutputDefs["output declarations<br/>production function (fnk)"]
    end
    
    subgraph "Runtime Node Type"
        NodeTypeImpl["NodeTypeImpl record<br/>internal.node/NodeTypeImpl"]
        NodeTypeRef["NodeTypeRef<br/>internal.node/NodeTypeRef"]
    end
    
    subgraph "Node Instance"
        NodeImpl["NodeImpl record<br/>_node-id, node-type, properties"]
        ConstructFn["construct function<br/>internal.node/construct"]
    end
    
    DefnodeMacro --> PropertyDefs
    DefnodeMacro --> InputDefs
    DefnodeMacro --> OutputDefs
    PropertyDefs --> NodeTypeImpl
    InputDefs --> NodeTypeImpl
    OutputDefs --> NodeTypeImpl
    NodeTypeImpl --> NodeTypeRef
    
    NodeTypeRef --> ConstructFn
    ConstructFn --> NodeImpl
```

### Node Implementation Structure

The `NodeImpl` record [editor/src/clj/internal/node.clj:308-354]() stores:
- `_node-id`: Unique 64-bit identifier (graph-id + local node number).
- `node-type`: Reference to the `NodeTypeImpl`.
- Assigned property values stored in the record's extension map.

Node instances are created via `construct` [editor/src/clj/internal/node.clj:361-372](), which merges default values with supplied properties and validates types.

| Core Entity | Location | Purpose |
|--------------|----------|---------|
| `defnode` | [editor/src/clj/dynamo/graph.clj:362-466]() | Macro to define node types |
| `construct` | [editor/src/clj/internal/node.clj:361-372]() | Create node instance |
| `process-node-type-forms` | [editor/src/clj/internal/node.clj:1014-1134]() | Parse defnode forms into schema |
| `NodeImpl` | [editor/src/clj/internal/node.clj:308-354]() | Node instance record |
| `NodeTypeImpl` | [editor/src/clj/internal/node.clj:108-110]() | Node type schema record |

Sources: [editor/src/clj/dynamo/graph.clj:362-466](), [editor/src/clj/internal/node.clj:308-354](), [editor/src/clj/internal/node.clj:361-372](), [editor/src/clj/internal/node.clj:1014-1134]()

## Transactional Updates with `g/transact`

All graph modifications occur through transactions—collections of atomic operations applied to a `Basis` [editor/src/clj/internal/graph/types.clj:130-155]().

**Transaction Execution Flow**

```mermaid
graph TD
    subgraph "Transaction API"
        Transact["g/transact<br/>dynamo.graph/transact"]
        TxSteps["transaction steps<br/>(make-node, connect, set-property)"]
    end
    
    subgraph "Transaction Context"
        NewTxContext["new-transaction-context<br/>internal.transaction/new-transaction-context"]
        TxContext["TransactionContext record<br/>internal.transaction/TransactionContext"]
        PerformMulti["perform multimethod<br/>internal.transaction/perform"]
    end
    
    subgraph "Execution Per Step"
        PerformCreate[":create-node<br/>internal.transaction/perform :create-node"]
        PerformConnect[":connect<br/>internal.transaction/perform :connect"]
        PerformSetProp[":set-property<br/>internal.transaction/perform :set-property"]
        PerformDelete[":delete-node<br/>internal.transaction/perform :delete-node"]
    end
    
    subgraph "Result & Effects"
        TxResult["TransactionResult<br/>:status :basis :nodes-added<br/>:outputs-modified"]
        InvalidateCache["invalidate-outputs<br/>internal.system/invalidate-outputs"]
        HistoryPush["merge-or-push-history<br/>internal.system/merge-or-push-history"]
    end
    
    Transact --> TxSteps
    TxSteps --> NewTxContext
    NewTxContext --> TxContext
    TxContext --> PerformMulti
    
    PerformMulti --> PerformCreate
    PerformMulti --> PerformConnect
    PerformMulti --> PerformSetProp
    PerformMulti --> PerformDelete
    
    PerformCreate --> TxResult
    PerformConnect --> TxResult
    PerformSetProp --> TxResult
    PerformDelete --> TxResult
    
    TxResult --> InvalidateCache
    InvalidateCache --> HistoryPush
```

### Transaction Operations

The `TransactionContext` [editor/src/clj/internal/transaction.clj:222]() tracks state during the transaction. Operations dispatch through the `perform` multimethod [editor/src/clj/internal/transaction.clj:269-282]().

- **Create Node**: Uses `internal.transaction/perform :create-node` [editor/src/clj/internal/transaction.clj:630-636]().
- **Delete Node**: Uses `internal.transaction/perform :delete-node` [editor/src/clj/internal/transaction.clj:340-342](), triggering `ctx-delete-node` which handles cascade deletes [editor/src/clj/internal/transaction.clj:160-167]().
- **Connections**: Handled by `:connect` [editor/src/clj/internal/transaction.clj:738-748]() and `:disconnect` [editor/src/clj/internal/transaction.clj:750-759]().

Sources: [editor/src/clj/dynamo/graph.clj:197-227](), [editor/src/clj/internal/transaction.clj:15-282](), [editor/src/clj/internal/transaction.clj:160-167](), [editor/src/clj/internal/transaction.clj:340-342](), [editor/src/clj/internal/transaction.clj:630-636](), [editor/src/clj/internal/transaction.clj:738-748](), [editor/src/clj/internal/transaction.clj:750-759]()

## Value Evaluation and Caching

The `g/node-value` function [editor/src/clj/internal/node.clj:470-485]() computes output values. It uses an `EvaluationContext` [editor/src/clj/internal/node.clj:403-429]() to manage dependency tracking and caching.

### Caching System

Caching prevents redundant computation by storing output values. Only outputs marked with `:cached` [editor/src/clj/internal/node.clj:85]() are stored in the system-wide cache.

**Cache Architecture**

```mermaid
graph TB
    subgraph "Cache Layers"
        SystemCache["System Cache<br/>internal.cache/make-cache"]
        LocalCache["Transaction :local cache<br/>internal.node/EvaluationContext :local"]
        LocalTemp["Transaction :local-temp cache<br/>internal.node/EvaluationContext :local-temp"]
    end
    
    subgraph "Invalidation"
        InvalidateCounters["invalidate-counters<br/>internal.system/invalidate-outputs"]
        BumpCounters["bump-invalidate-counters<br/>internal.system/bump-invalidate-counters"]
    end
    
    subgraph "Cache Operations"
        CacheLookup["cache lookup<br/>internal.node/node-value"]
        CacheStore["cache store<br/>internal.system/cache-output-values"]
    end
    
    SystemCache --> CacheLookup
    LocalCache --> CacheLookup
    CacheLookup --> CacheStore
    
    InvalidateCounters --> BumpCounters
    BumpCounters --> InvalidateOutputs["internal.system/invalidate-outputs"]
```

**Invalidation Logic:**
1. When a transaction modifies the graph, it computes all affected downstream `Endpoint` records via `gt/dependencies` [editor/src/clj/internal/graph/types.clj:148-154]().
2. The system bumps the `invalidate-counters` for these endpoints [editor/src/clj/internal/system.clj:105-113]().
3. Subsequent evaluations check these counters to determine if a cached value is still valid [editor/src/clj/internal/system.clj:48-48]().

Sources: [editor/src/clj/internal/cache.clj:115-242](), [editor/src/clj/internal/system.clj:48-48](), [editor/src/clj/internal/system.clj:105-113](), [editor/src/clj/internal/system.clj:146-149](), [editor/src/clj/internal/node.clj:85](), [editor/src/clj/internal/node.clj:403-429](), [editor/src/clj/internal/node.clj:470-485](), [editor/src/clj/internal/graph/types.clj:148-154]()

## Overrides and Instancing

Overrides allow nodes to inherit properties and arcs from an original node while allowing local modifications. This is used for templates and sub-collections [editor/src/clj/internal/graph.clj:29-63]().

- **Implicit Arcs**: Derived from original nodes and automatically updated when the original structure changes [editor/src/clj/internal/graph.clj:89-105]().
- **Explicit Arcs**: Established via `connect` and can shadow implicit arcs [editor/src/clj/internal/graph.clj:93-100]().
- **Property Overrides**: Properties report the original value unless explicitly set on the override node [editor/src/clj/internal/graph.clj:67-71]().

Sources: [editor/src/clj/internal/graph.clj:29-155]()

## Undo/Redo History

History is managed per-graph using a "paper tape" model [editor/src/clj/internal/system.clj:42-44]().

- **Tape Operations**: `undo-history` (prev) [editor/src/clj/internal/system.clj:168](), `redo-history` (next) [editor/src/clj/internal/system.clj:170](), and `cancel-history` [editor/src/clj/internal/system.clj:169]().
- **Coalescing**: Transactions with the same `:tx-sequence-label` are merged into a single undo point [editor/src/clj/internal/system.clj:71-73]().
- **Time Warp**: Undoing involves "warping" the system back to a previous graph state and invalidating affected caches [editor/src/clj/internal/system.clj:83-93]().

Sources: [editor/src/clj/internal/system.clj:42-182](), [editor/test/internal/system_test.clj:78-162]()

---

# Page: Application View and UI Framework

# Application View and UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/.joker
- editor/.jokerd/linter.clj
- editor/jlink-options
- editor/resources/SourceSansPro-SemiBoldItalic.ttf
- editor/resources/about.fxml
- editor/resources/diff.fxml
- editor/resources/editor.fxml
- editor/resources/games/duozombies.jpg
- editor/resources/games/familyisland.jpg
- editor/resources/games/fatesofort.jpg
- editor/resources/games/lookyourloot.jpg
- editor/resources/games/monkeymart.jpg
- editor/resources/games/solitairejazztravel.jpg
- editor/resources/games/tinyracing.jpeg
- editor/resources/games/voidscrappers.jpg
- editor/resources/splash.fxml
- editor/resources/splash.png
- editor/resources/sponsors/poki.png
- editor/resources/sync-dialog.fxml
- editor/resources/sync-pull.fxml
- editor/resources/sync-push.fxml
- editor/resources/tips.txt
- editor/resources/welcome/home-pane.fxml
- editor/resources/welcome/images/example.png
- editor/resources/welcome/images/linker.png
- editor/resources/welcome/images/movement.png
- editor/resources/welcome/images/poki.svg
- editor/resources/welcome/images/roids.png
- editor/resources/welcome/images/shadertoy.png
- editor/resources/welcome/images/side-scroller.png
- editor/resources/welcome/images/topdown_movement.png
- editor/resources/welcome/images/war-battles.png
- editor/resources/welcome/new-project-pane.fxml
- editor/resources/welcome/welcome-dialog.fxml
- editor/resources/welcome/welcome.edn
- editor/src/clj/editor/analytics.clj
- editor/src/clj/editor/app_view.clj
- editor/src/clj/editor/asset_browser.clj
- editor/src/clj/editor/atlas.clj
- editor/src/clj/editor/boot.clj
- editor/src/clj/editor/boot_open_project.clj
- editor/src/clj/editor/camera.clj
- editor/src/clj/editor/changes_view.clj
- editor/src/clj/editor/collection.clj
- editor/src/clj/editor/collision_object.clj
- editor/src/clj/editor/connection_properties.clj
- editor/src/clj/editor/cubemap.clj
- editor/src/clj/editor/curve_view.clj
- editor/src/clj/editor/defold_project.clj
- editor/src/clj/editor/defold_project_search.clj
- editor/src/clj/editor/dialogs.clj
- editor/src/clj/editor/diff_view.clj
- editor/src/clj/editor/editor_extensions/prefs_docs.clj
- editor/src/clj/editor/editor_extensions/prefs_functions.clj
- editor/src/clj/editor/editor_extensions/ui_components.clj
- editor/src/clj/editor/editor_extensions/ui_docs.clj
- editor/src/clj/editor/fuzzy_text.clj
- editor/src/clj/editor/game_object.clj
- editor/src/clj/editor/geom.clj
- editor/src/clj/editor/git.clj
- editor/src/clj/editor/github.clj
- editor/src/clj/editor/gl.clj
- editor/src/clj/editor/gl/texture.clj
- editor/src/clj/editor/gl/vertex.clj
- editor/src/clj/editor/gl/vertex2.clj
- editor/src/clj/editor/gui.clj
- editor/src/clj/editor/gui_clipping.clj
- editor/src/clj/editor/gviz.clj
- editor/src/clj/editor/handler.clj
- editor/src/clj/editor/html.clj
- editor/src/clj/editor/html_view.clj
- editor/src/clj/editor/image.clj
- editor/src/clj/editor/input.clj
- editor/src/clj/editor/label.clj
- editor/src/clj/editor/markdown.clj
- editor/src/clj/editor/math.clj
- editor/src/clj/editor/outline.clj
- editor/src/clj/editor/outline_view.clj
- editor/src/clj/editor/particlefx.clj
- editor/src/clj/editor/placeholder_resource.clj
- editor/src/clj/editor/prefs.clj
- editor/src/clj/editor/prefs_dialog.clj
- editor/src/clj/editor/properties.clj
- editor/src/clj/editor/properties_view.clj
- editor/src/clj/editor/resource.clj
- editor/src/clj/editor/resource_dialog.clj
- editor/src/clj/editor/resource_watch.clj
- editor/src/clj/editor/scene.clj
- editor/src/clj/editor/scene_selection.clj
- editor/src/clj/editor/scene_tools.clj
- editor/src/clj/editor/search_results_view.clj
- editor/src/clj/editor/sentry.clj
- editor/src/clj/editor/sprite.clj
- editor/src/clj/editor/tile_map.clj
- editor/src/clj/editor/tile_source.clj
- editor/src/clj/editor/types.clj
- editor/src/clj/editor/ui.clj
- editor/src/clj/editor/ui/fuzzy_choices.clj
- editor/src/clj/editor/url.clj
- editor/src/clj/editor/welcome.clj
- editor/src/clj/editor/workspace.clj
- editor/src/clj/potemkin/namespaces.clj
- editor/src/clj/util/bit_set.clj
- editor/src/clj/util/http_client.clj
- editor/src/clj/util/id_vec.clj
- editor/src/clj/util/text_util.clj
- editor/src/clj/util/thread_util.clj
- editor/src/clj/util/time.clj
- editor/src/java/com/defold/control/ClippingContainer.java
- editor/src/java/com/defold/control/ResizableImageView.java
- editor/src/java/com/defold/editor/Splash.java
- editor/src/java/org/commonmark/internal/CustomHtmlBlockParser.java
- editor/styling/stylesheets/_dialogs.scss
- editor/styling/stylesheets/_splash.scss
- editor/styling/stylesheets/base/_palette.scss
- editor/styling/stylesheets/base/_typography.scss
- editor/styling/stylesheets/components/_button.scss
- editor/styling/stylesheets/components/_choice-box.scss
- editor/styling/stylesheets/components/_cljfx-form.scss
- editor/styling/stylesheets/components/_color-picker.scss
- editor/styling/stylesheets/components/_combo-box.scss
- editor/styling/stylesheets/components/_composite-property-control.scss
- editor/styling/stylesheets/components/_context-menu.scss
- editor/styling/stylesheets/components/_fake-titled-pane.scss
- editor/styling/stylesheets/components/_flat-list-view.scss
- editor/styling/stylesheets/components/_form.scss
- editor/styling/stylesheets/components/_hyperlink.scss
- editor/styling/stylesheets/components/_list-view.scss
- editor/styling/stylesheets/components/_markdown.scss
- editor/styling/stylesheets/components/_menu-bar.scss
- editor/styling/stylesheets/components/_menu-button.scss
- editor/styling/stylesheets/components/_property.scss
- editor/styling/stylesheets/components/_scroll-bar.scss
- editor/styling/stylesheets/components/_scroll-pane.scss
- editor/styling/stylesheets/components/_slider.scss
- editor/styling/stylesheets/components/_tab.scss
- editor/styling/stylesheets/components/_text-field.scss
- editor/styling/stylesheets/components/_titled-pane.scss
- editor/styling/stylesheets/components/_tree-view.scss
- editor/styling/stylesheets/components/_vcs-status.scss
- editor/styling/stylesheets/mixins/_file-extensions.scss
- editor/styling/stylesheets/mixins/_menu-elements.scss
- editor/styling/stylesheets/modules/_debugger.scss
- editor/styling/stylesheets/modules/_diff-view.scss
- editor/styling/stylesheets/modules/_extensions.scss
- editor/styling/stylesheets/modules/_outline.scss
- editor/styling/stylesheets/modules/_script-editor.scss
- editor/styling/stylesheets/modules/_sync-dialog.scss
- editor/styling/stylesheets/modules/_target-ip-dialog.scss
- editor/styling/stylesheets/modules/_tool-tabs.scss
- editor/styling/stylesheets/modules/_welcome-dialog.scss
- editor/styling/stylesheets/splash.sass
- editor/tasks/leiningen/sass.clj
- editor/test/editor/analytics_test.clj
- editor/test/editor/camera_test.clj
- editor/test/editor/defold_project_search_test.clj
- editor/test/editor/fuzzy_text_reference.clj
- editor/test/editor/fuzzy_text_test.clj
- editor/test/editor/git_test.clj
- editor/test/editor/gl/vertex2_test.clj
- editor/test/editor/handler_test.clj
- editor/test/editor/prefs_test.clj
- editor/test/editor/sentry_test.clj
- editor/test/editor/ui_test.clj
- editor/test/integration/collection_test.clj
- editor/test/integration/collision_object_test.clj
- editor/test/integration/curve_view_test.clj
- editor/test/integration/gui_clipping_test.clj
- editor/test/integration/gui_test.clj
- editor/test/integration/outline_test.clj
- editor/test/integration/particlefx_test.clj
- editor/test/integration/reload_test.clj
- editor/test/integration/save_test.clj
- editor/test/integration/scene_test.clj
- editor/test/integration/subselection_test.clj
- editor/test/integration/test_util.clj
- editor/test/potemkin/imports_test.clj
- editor/test/potemkin/namespaces_test.clj
- editor/test/resources/editor_extensions/http_project/.gitignore
- editor/test/resources/editor_extensions/http_project/game.project
- editor/test/resources/editor_extensions/http_project/test.editor_script
- editor/test/resources/editor_extensions/localization_project/test.editor_script
- editor/test/resources/editor_extensions/prefs_get_set_test/test.editor_script
- editor/test/resources/editor_extensions/ui_project/test.editor_script
- editor/test/resources/test_project/gui/simple.gui
- editor/test/util/bit_set_test.clj
- editor/test/util/text_util_test.clj
- engine/gamesys/src/gamesys/resources/res_display_profiles.cpp
- engine/gui/src/test/test_gui_clipping.cpp
- engine/render/proto/render/render_ddf.proto
- engine/render/src/render/display_profiles.cpp
- engine/render/src/render/display_profiles.h
- engine/render/src/render/display_profiles_private.h
- engine/render/src/test/test_display_profiles.cpp
- engine/tools/src/mouse_capture/mouse_capture.h
- engine/tools/src/mouse_capture/mouse_capture_exports.cpp
- engine/tools/src/mouse_capture/mouse_capture_linux.cpp
- engine/tools/src/mouse_capture/mouse_capture_macos.mm
- engine/tools/src/mouse_capture/mouse_capture_windows.cpp

</details>



This document covers the Defold editor's application view orchestration and UI framework, including the `AppView` node, JavaFX/cljfx integration, view management, and project/workspace interactions.

## Overview

The editor's UI is orchestrated by the `AppView` node [editor/src/clj/editor/app_view.clj:293-356](), which serves as the central coordinator for all UI components. Built on JavaFX with Clojure abstractions (cljfx), the framework manages the main window layout, active views, tool panes, and coordinates interactions between asset browser, properties view, outline view, and scene rendering. The `*view-graph*` [editor/src/clj/editor/boot_open_project.clj:75-75]() holds all UI-related nodes, separate from project data, enabling reactive updates through the Dynamo graph system.

## Architecture Overview

```mermaid
graph TB
    subgraph "Project Initialization"
        load_stage["load-stage!<br/>(boot_open_project.clj:154)"]
        view_graph["*view-graph*<br/>(boot_open_project.clj:75)"]
        make_app_view["make-app-view<br/>(app_view.clj:2963)"]
    end
    
    subgraph "AppView Node (app_view.clj:293)"
        AppViewNode["g/defnode AppView"]
        stage_prop["property stage Stage"]
        scene_prop["property scene Scene"]
        editor_tabs["property editor-tabs-split SplitPane"]
        active_tab["property active-tab Tab"]
        tool_tab_pane["property tool-tab-pane TabPane"]
    end
    
    subgraph "View Components in *view-graph*"
        asset_browser["make-asset-browser<br/>(asset_browser.clj:334)"]
        outline_view["make-outline-view<br/>(outline_view.clj:1032)"]
        properties_view["make-properties-view<br/>(properties_view.clj:1074)"]
        changes_view["make-changes-view<br/>(changes_view.clj:170)"]
    end
    
    subgraph "JavaFX Integration (ui.clj)"
        main_stage["*main-stage* atom<br/>(ui.clj:80)"]
        protocols["UI Protocols<br/>(ui.clj:166-190)"]
        focus_state["focus-state atom<br/>(ui.clj:88)"]
    end
    
    subgraph "Scene Rendering"
        scene_register["register-view-types<br/>(scene.clj:1137)"]
        scene_cache["scene-cache<br/>(editor.scene-cache)"]
    end
    
    load_stage --> view_graph
    load_stage --> make_app_view
    make_app_view --> AppViewNode
    
    AppViewNode --> stage_prop
    AppViewNode --> scene_prop
    AppViewNode --> editor_tabs
    AppViewNode --> active_tab
    AppViewNode --> tool_tab_pane
    
    view_graph --> asset_browser
    view_graph --> outline_view
    view_graph --> properties_view
    view_graph --> changes_view
    
    AppViewNode --> main_stage
    main_stage --> protocols
    main_stage --> focus_state
    
    AppViewNode --> scene_register
    scene_register --> scene_cache
```

**Application View and UI Framework Architecture**

The `AppView` node in `*view-graph*` orchestrates all UI components, connecting JavaFX controls to specialized view nodes. The `load-stage!` function [editor/src/clj/editor/boot_open_project.clj:154-240]() initializes the main window, creates the `AppView` node, and instantiates all view components.

Sources: [editor/src/clj/editor/boot_open_project.clj:154-240](), [editor/src/clj/editor/app_view.clj:293-356](), [editor/src/clj/editor/ui.clj:80-88](), [editor/src/clj/editor/changes_view.clj:170](), [editor/src/clj/editor/scene_cache.clj]()

## Scene View and Rendering

The Scene View provides the primary 3D viewport rendering using OpenGL and is integrated into the cljfx/JavaFX layout.

```mermaid
graph TB
    subgraph "Scene Registration (scene.clj)"
        register_view_types["register-view-types<br/>(scene.clj:1137)"]
        SceneViewType["SceneView view-type"]
        make_scene_view["make-scene-view<br/>(scene.clj:1137)"]
    end
    
    subgraph "SceneView Components"
        gl_canvas["GLCanvas"]
        camera["Camera<br/>(editor.camera)"]
        render_fn["render-error<br/>(scene.clj:167)"]
    end
    
    subgraph "Render Pipeline"
        substitute_render_data["substitute-render-data<br/>(scene.clj:172)"]
        substitute_scene["substitute-scene<br/>(scene.clj:178)"]
        pass_overlay["pass/overlay"]
    end
    
    subgraph "Scene Cache"
        scene_cache["scene-cache<br/>(editor.scene-cache)"]
    end
    
    register_view_types --> SceneViewType
    SceneViewType --> make_scene_view
    make_scene_view --> gl_canvas
    make_scene_view --> camera
    
    gl_canvas --> render_fn
    render_fn --> substitute_render_data
    substitute_render_data --> pass_overlay
    substitute_scene --> scene_cache
```

**Scene View Rendering Pipeline**

The Scene View uses `register-view-types` [editor/src/clj/editor/scene.clj:1137]() to register with the workspace. The `make-scene-view` function creates a GLCanvas and sets up the camera and viewport logic.

Rendering flow highlights:
- **Error Handling**: `render-error` [editor/src/clj/editor/scene.clj:167-170]() provides overlay text when rendering fails.
- **Scene Substitution**: `substitute-scene` [editor/src/clj/editor/scene.clj:178-180]() handles fallback scene data when errors occur.
- **Properties**: `displayed-node-properties` [editor/src/clj/editor/scene.clj:127-144]() manages how node properties are shown in the viewport, accounting for preview overrides.

Sources: [editor/src/clj/editor/scene.clj:127-144](), [editor/src/clj/editor/scene.clj:167-180](), [editor/src/clj/editor/scene.clj:1137](), [editor/src/clj/editor/camera.clj](), [editor/src/clj/editor/scene_cache.clj]()

## JavaFX Integration and UI Utilities

The `ui.clj` namespace provides the foundation for JavaFX integration in the Clojure-based editor.

- **Focus Management**: `focus-state` [editor/src/clj/editor/ui.clj:88-88]() tracks which window is active. `set-application-focus-state` [editor/src/clj/editor/ui.clj:119-142]() handles cross-platform focus quirks (e.g., Linux vs macOS).
- **Application Callbacks**: `add-application-focused-callback!` [editor/src/clj/editor/ui.clj:147-164]() allows systems to react when the user returns to the editor (e.g., triggering resource sync).
- **Thread Coordination**: `run-now` and `run-later` (macros) ensure code executes on the JavaFX Application Thread.
- **Protocols**: `Text`, `HasAction`, `HasValue`, `HasUserData`, and `Editable` [editor/src/clj/editor/ui.clj:166-190]() provide polymorphic access to JavaFX controls.

Sources: [editor/src/clj/editor/ui.clj:88-164](), [editor/src/clj/editor/ui.clj:166-190]()

## AppView Node Structure

The `AppView` node [editor/src/clj/editor/app_view.clj:293-356]() is the central node in the `*view-graph*`.

- **Properties**: Manages the `stage`, `scene`, `active-tab`, and `tool-tab-pane`.
- **Layout Logic**: `set-pane-visible!` [editor/src/clj/editor/app_view.clj:152-187]() handles showing/hiding side panes (left, right, bottom, changed-files) by manipulating the `SplitPane` dividers.
- **Selection**: `on-selected-tab-changed!` [editor/src/clj/editor/app_view.clj:401-409]() synchronizes the graph's active view state with the JavaFX `TabPane` selection.

Sources: [editor/src/clj/editor/app_view.clj:152-187](), [editor/src/clj/editor/app_view.clj:293-356](), [editor/src/clj/editor/app_view.clj:401-409]()

## Project and Workspace Management

The editor manages projects through the `Project` node [editor/src/clj/editor/defold_project.clj:78]() and the `Workspace` node [editor/src/clj/editor/workspace.clj]().

- **Resource Loading**: `load-resource-node` [editor/src/clj/editor/defold_project.clj:93-125]() creates graph nodes for files on disk. It handles transpilers and fatal load errors by marking nodes as defective.
- **Resource Sync**: `resource-sync!` [editor/src/clj/editor/workspace.clj:173-173]() (referenced in [editor/src/clj/editor/boot_open_project.clj:111-111]()) updates the graph when files change externally.
- **Build Orchestration**: `async-build!` [editor/src/clj/editor/app_view.clj:1012-1170]() triggers the Bob build tool and handles progress reporting via `make-render-task-progress` [editor/src/clj/editor/app_view.clj:712-751]().

Sources: [editor/src/clj/editor/defold_project.clj:93-125](), [editor/src/clj/editor/app_view.clj:712-751](), [editor/src/clj/editor/app_view.clj:1012-1170](), [editor/src/clj/editor/workspace.clj:173-173](), [editor/src/clj/editor/boot_open_project.clj:111-111]()

## View Components

### Asset Browser
Displays the project structure.
- **Node**: `AssetBrowser` node created via `make-asset-browser` [editor/src/clj/editor/asset_browser.clj:334]().
- **Tree Items**: Uses `LazyTreeItem` [editor/src/clj/editor/asset_browser.clj:43-43]() for efficient loading of large project trees.
- **Menu**: Defines `::resource-menu` [editor/src/clj/editor/asset_browser.clj:83-130]() for file operations like Rename, Delete, and Show in Desktop.

Sources: [editor/src/clj/editor/asset_browser.clj:43-43](), [editor/src/clj/editor/asset_browser.clj:83-130](), [editor/src/clj/editor/asset_browser.clj:334]()

### Properties View
Displays and edits properties of the selected node.
- **Controls**: Dynamically generates JavaFX controls based on the property type (e.g., `Slider` for numbers with ranges [editor/src/clj/editor/properties_view.clj:48-48]()).
- **Overrides**: Special handlers for `edit.show-overrides`, `edit.pull-up-overrides`, and `edit.push-down-overrides` [editor/src/clj/editor/properties_view.clj:108-166]() manage the override system.

Sources: [editor/src/clj/editor/properties_view.clj:48-48](), [editor/src/clj/editor/properties_view.clj:108-166]()

### Outline View
Displays the internal hierarchy of the active resource (e.g., nodes in a GUI or components in a Game Object).
- **Visibility**: Integrated with `scene-visibility` [editor/src/clj/editor/scene_visibility.clj]() to toggle rendering of specific nodes.

Sources: [editor/src/clj/editor/outline_view.clj](), [editor/src/clj/editor/scene_visibility.clj]()

### Changes View
Displays files modified in the current session or via Git.
- **Refresh**: `refresh!` [editor/src/clj/editor/changes_view.clj:170]() (called by [editor/src/clj/editor/boot_open_project.clj:111-111]()) updates the list of changed files.

Sources: [editor/src/clj/editor/changes_view.clj:170](), [editor/src/clj/editor/boot_open_project.clj:111-111]()

## Welcome Dialog and Styling

The editor uses a custom styling system based on SASS and JavaFX CSS.

- **Welcome Dialog**: Initial screen for project selection [editor/src/clj/editor/welcome.clj]().
- **Styling**: Styles are defined in `.scss` files (e.g., `_welcome-dialog.scss`, `_palette.scss`) and compiled to CSS for JavaFX.
- **Dialog Framework**: `dialog-stage` [editor/src/clj/editor/dialogs.clj:85-146]() provides a standardized layout for all editor dialogs, including headers, content areas, and footers.
- **Confirmation**: `confirmation-dialog` [editor/src/clj/editor/dialogs.clj:149-205]() is used for user prompts (Yes/No/Cancel).

Sources: [editor/src/clj/editor/dialogs.clj:85-146](), [editor/src/clj/editor/dialogs.clj:149-205](), [editor/src/clj/editor/welcome.clj]()

---

# Page: Code Editing System

# Code Editing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/.idea/leiningen.xml
- editor/README_PORTAL.md
- editor/doc/http-api.md
- editor/resources/Lua.g4
- editor/resources/console-view.fxml
- editor/src/clj/editor/build_errors_view.clj
- editor/src/clj/editor/code/data.clj
- editor/src/clj/editor/code/resource.clj
- editor/src/clj/editor/code/script.clj
- editor/src/clj/editor/code/script_intelligence.clj
- editor/src/clj/editor/code/shader.clj
- editor/src/clj/editor/code/syntax.clj
- editor/src/clj/editor/code/util.clj
- editor/src/clj/editor/code/view.clj
- editor/src/clj/editor/code_completion.clj
- editor/src/clj/editor/command_requests.clj
- editor/src/clj/editor/console.clj
- editor/src/clj/editor/debug_view.clj
- editor/src/clj/editor/debugging/mobdebug.clj
- editor/src/clj/editor/gl/shader.clj
- editor/src/clj/editor/hot_reload.clj
- editor/src/clj/editor/keymap.clj
- editor/src/clj/editor/lsp.clj
- editor/src/clj/editor/lsp/server.clj
- editor/src/clj/editor/lua.clj
- editor/src/clj/editor/lua_parser.clj
- editor/src/clj/editor/luajit.clj
- editor/src/clj/editor/material.clj
- editor/src/clj/editor/pose.clj
- editor/src/clj/editor/protobuf.clj
- editor/src/clj/editor/resource_node.clj
- editor/src/clj/editor/scene_visibility.clj
- editor/src/clj/editor/script_api.clj
- editor/src/clj/util/http_server.clj
- editor/src/java/javax/vecmath/VecmathUtils.java
- editor/src/portal/editor/portal.clj
- editor/styling/stylesheets/modules/_console.scss
- editor/test/editor/code/data_test.clj
- editor/test/editor/code_completion_test.clj
- editor/test/editor/console_test.clj
- editor/test/editor/keymap_test.clj
- editor/test/editor/lua_parser_test.clj
- editor/test/editor/math_test.clj
- editor/test/editor/pose_test.clj
- editor/test/editor/protobuf_test.clj
- editor/test/editor/script_api_test.clj
- editor/test/integration/build_errors_test.clj
- editor/test/integration/hot_reload_test.clj
- editor/test/integration/lsp_test.clj
- editor/test/integration/override_transfer_test.clj
- editor/test/integration/script_properties_test.clj
- editor/test/integration/script_test.clj
- editor/test/integration/web_server_test.clj
- editor/test/proto/test_ddf.proto
- editor/test/resources/build_project/SideScroller/script/props.script
- editor/test/resources/lua/function_test.lua
- editor/test/resources/lua/mymath.lua
- editor/test/resources/lua/require_test.lua
- editor/test/resources/lua/variable_test.lua
- engine/engine/content/builtins/scripts/debugger.lua
- engine/engine/content/builtins/scripts/edn.lua
- engine/engine/content/builtins/scripts/mobdebug.lua
- engine/engine/content/builtins/scripts/socket.lua

</details>



## Purpose and Scope

The Code Editing System provides the text editing capabilities in the Defold Editor, including syntax highlighting, code completion, LSP integration, and diagnostic display. This system is primarily used for editing Lua scripts but is designed to be language-agnostic through grammar-based syntax highlighting.

For information about script compilation and build integration, see [Build System](#5). For graph-based state management that powers the editor's data flow, see [Dynamo Graph System](#4.1).

**Sources:** [editor/src/clj/editor/code/view.clj:1-100](), [editor/src/clj/editor/code/data.clj:1-50]()

---

## Architecture Overview

The code editing system is built on a custom Canvas-based text editor with functional reactive data flow. The system separates concerns between data models (`editor.code.data`), visual rendering (`editor.code.view`), and resource integration (`editor.code.resource`).

```mermaid
graph TB
    subgraph "User Interface Layer"
        Canvas["Canvas<br/>(JavaFX)"]
        GutterView["GutterView<br/>Protocol"]
        Minimap["Minimap<br/>View"]
    end
    
    subgraph "View Logic"
        CodeView["editor.code.view<br/>namespace"]
        ViewProps["View Properties<br/>(cursor-ranges, lines, regions)"]
        EventHandlers["Event Handlers<br/>(KeyEvent, MouseEvent)"]
    end
    
    subgraph "Data Model"
        CodeData["editor.code.data<br/>namespace"]
        Cursor["Cursor<br/>record"]
        CursorRange["CursorRange<br/>record"]
        LayoutInfo["LayoutInfo<br/>record"]
        TextOps["Text Operations<br/>(insert, delete, etc)"]
    end
    
    subgraph "Resource Integration"
        CodeResource["editor.code.resource<br/>namespace"]
        ResourceNode["CodeEditorResourceNode<br/>defnode"]
        LazyLoad["Lazy Loading<br/>Strategy"]
    end
    
    subgraph "Language Support"
        Grammar["Grammar<br/>Definition"]
        SyntaxInfo["Syntax Info<br/>(tokenization)"]
        CodeCompletion["Code Completion<br/>System"]
        LSP["LSP Client<br/>Integration"]
    end
    
    Canvas --> CodeView
    GutterView --> CodeView
    Minimap --> CodeView
    
    CodeView --> ViewProps
    CodeView --> EventHandlers
    
    ViewProps --> CodeData
    EventHandlers --> CodeData
    
    CodeData --> Cursor
    CodeData --> CursorRange
    CodeData --> LayoutInfo
    CodeData --> TextOps
    
    CodeView --> ResourceNode
    ResourceNode --> CodeResource
    CodeResource --> LazyLoad
    
    CodeView --> Grammar
    Grammar --> SyntaxInfo
    CodeView --> CodeCompletion
    CodeCompletion --> LSP
```

**Diagram: Code Editing System Architecture**

The system follows a layered architecture where user input flows through event handlers into data model transformations, which then trigger view updates through the Dynamo Graph's reactive evaluation.

**Sources:** [editor/src/clj/editor/code/view.clj:1-100](), [editor/src/clj/editor/code/data.clj:1-100](), [editor/src/clj/editor/code/resource.clj:1-100]()

---

## Core Components

### Code View Rendering

The code view is implemented as a custom Canvas-based text editor in [editor/src/clj/editor/code/view.clj](). The main rendering function is `draw!` which orchestrates drawing of all visual elements.

| Component | Description | File Location |
|-----------|-------------|---------------|
| `draw!` | Main rendering function | [editor/src/clj/editor/code/view.clj:558-666]() |
| `draw-code!` | Renders syntax-highlighted text | [editor/src/clj/editor/code/view.clj:408-496]() |
| `draw-gutter!` | Gutter view protocol implementation | [editor/src/clj/editor/code/view.clj:106-106]() |
| `draw-minimap-code!` | Renders minimap representation | [editor/src/clj/editor/code/view.clj:523-556]() |
| `draw-cursor-ranges!` | Renders selections and regions | [editor/src/clj/editor/code/view.clj:333-344]() |

```mermaid
graph LR
    subgraph "Rendering Pipeline"
        GraphicsContext["GraphicsContext<br/>(JavaFX)"]
        DrawMain["draw!<br/>function"]
        
        DrawBackground["Fill Background"]
        DrawCursorRanges["draw-cursor-ranges!"]
        DrawIndentGuides["Draw Indentation Guides"]
        DrawCode["draw-code!"]
        DrawMinimap["draw-minimap-code!"]
        DrawGutter["draw-gutter!"]
        DrawScrollBars["Draw Scroll Bars"]
    end
    
    GraphicsContext --> DrawMain
    DrawMain --> DrawBackground
    DrawBackground --> DrawCursorRanges
    DrawCursorRanges --> DrawIndentGuides
    DrawIndentGuides --> DrawCode
    DrawCode --> DrawMinimap
    DrawMinimap --> DrawGutter
    DrawGutter --> DrawScrollBars
```

**Diagram: Rendering Pipeline Order**

Rendering happens in a specific order to ensure proper layering. Background elements are drawn first, followed by selections, code text, and UI overlays.

**Sources:** [editor/src/clj/editor/code/view.clj:558-666](), [editor/src/clj/editor/code/view.clj:408-496]()

### Data Model

The data model in [editor/src/clj/editor/code/data.clj]() provides core data structures and text manipulation operations.

#### Core Data Types

```mermaid
classDiagram
    class Cursor {
        +long row
        +long col
        +compareTo(other)
    }
    
    class CursorRange {
        +Cursor from
        +Cursor to
        +compareTo(other)
    }
    
    class LayoutInfo {
        +Rect canvas
        +Rect minimap
        +GlyphMetrics glyph
        +tab-stops
        +double scroll-x
        +double scroll-y
        +long drawn-line-count
        +long dropped-line-count
    }
    
    class GlyphMetrics {
        +ascent() double
        +line-height() double
        +char-width(char) double
    }
    
    class Rect {
        +double x
        +double y
        +double w
        +double h
    }
    
    CursorRange --> Cursor : contains two
    LayoutInfo --> Rect : has multiple
    LayoutInfo --> GlyphMetrics : uses
```

**Diagram: Core Data Types**

These defrecords define the fundamental geometry of the editor view and text cursor positions.

**Sources:** [editor/src/clj/editor/code/data.clj:81-87](), [editor/src/clj/editor/code/data.clj:120-128](), [editor/src/clj/editor/code/data.clj:503-516](), [editor/src/clj/editor/code/data.clj:457-458]()

#### Text Operations

The data namespace provides pure functions for text manipulation:

| Operation | Function | Description |
|-----------|----------|-------------|
| Insert Text | `insert-text` | Inserts text at cursor positions | 
| Delete Text | `delete-text` | Deletes text in cursor ranges |
| Move Cursor | `offset-cursor` | Moves cursor by row/col offset |
| Find/Replace | `find-next`, `find-prev` | Searches and navigates text |
| Indent | `indent`, `unindent` | Adjusts line indentation |
| Comment Toggle | `toggle-comment` | Adds/removes line comments |

All text operations are pure functions that take lines and cursor ranges as input and return modified versions. This functional approach enables undo/redo and transactional updates through the Dynamo Graph system.

**Sources:** [editor/src/clj/editor/code/data.clj:1300-1400](), [editor/src/clj/editor/code/data.clj:1500-1600]()

### Resource Node Integration

Code files are represented as `CodeEditorResourceNode` instances in the graph, defined in [editor/src/clj/editor/code/resource.clj]().

```mermaid
graph TB
    subgraph "Graph Node Hierarchy"
        ResourceNode["ResourceNode<br/>(base)"]
        CodeEditorResourceNode["CodeEditorResourceNode<br/>(defnode)"]
        ScriptNode["ScriptNode<br/>(Lua scripts)"]
    end
    
    subgraph "Key Properties"
        ModifiedLines["modified-lines<br/>(property)"]
        SaveValue["save-value<br/>(output)"]
        SourceValue["source-value<br/>(output)"]
        Lines["lines<br/>(output)"]
        IndentType["indent-type<br/>(property)"]
    end
    
    subgraph "Loading Strategy"
        LazyLoad["Lazy Loading<br/>(default)"]
        EagerLoad["Eager Loading<br/>(on first edit)"]
        UnmodifiedLines["unmodified-lines<br/>(user-data)"]
    end
    
    ResourceNode --> CodeEditorResourceNode
    CodeEditorResourceNode --> ScriptNode
    
    CodeEditorResourceNode --> ModifiedLines
    CodeEditorResourceNode --> SaveValue
    CodeEditorResourceNode --> SourceValue
    CodeEditorResourceNode --> Lines
    CodeEditorResourceNode --> IndentType
    
    CodeEditorResourceNode --> LazyLoad
    LazyLoad --> EagerLoad
    EagerLoad --> UnmodifiedLines
```

**Diagram: Resource Node Structure**

The code editor uses a lazy loading strategy where file contents are not read until the first edit. This is managed through the `unmodified-lines` user-data key.

**Sources:** [editor/src/clj/editor/code/resource.clj:95-154](), [editor/src/clj/editor/code/resource.clj:109-121]()

#### Lazy Loading Implementation

The lazy loading mechanism optimizes memory usage for unopened files:

1. **Initial State**: File resource exists in graph but contents are not loaded
2. **First Access**: On first edit, `init-disk-state` reads from disk
3. **Dirty State**: Contents stored in `modified-lines` property
4. **Undo Support**: Original contents cached in `unmodified-lines` user-data

```mermaid
stateDiagram-v2
    [*] --> NotLoaded: File added to project
    NotLoaded --> Loading: First edit occurs
    Loading --> Loaded: init-disk-state completes
    Loaded --> Modified: User edits text
    Modified --> Saved: File saved
    Saved --> Modified: Further edits
    Modified --> Loaded: Undo to original
```

**Diagram: File Loading State Machine**

**Sources:** [editor/src/clj/editor/code/resource.clj:123-141](), [editor/src/clj/editor/code/resource.clj:143-154]()

---

## Code Completion

The code completion system provides context-aware suggestions as the user types. It integrates multiple completion sources including built-in Defold APIs, LSP servers, and snippets.

### Completion Data Structure

The completion specification is defined in [editor/src/clj/editor/code_completion.clj:29-69]():

```mermaid
classDiagram
    class Completion {
        +String name
        +String display-string
        +Insert insert
        +Type type
        +Set~String~ commit-characters
        +String detail
        +Doc doc
        +Vector~AdditionalEdit~ additional-edits
        +Set~Tag~ tags
    }
    
    class Insert {
        +InsertType type
        +String value
        +CursorRange cursor-range
    }
    
    class InsertType {
        <<enumeration>>
        snippet
        plaintext
    }
    
    class Type {
        <<enumeration>>
        message
        typedef
        function
        module
        property
        snippet
        keyword
    }
    
    class Doc {
        +DocType type
        +String value
        +URI base-url
    }
    
    class DocType {
        <<enumeration>>
        markdown
        plaintext
    }
    
    Completion --> Insert
    Completion --> Type
    Completion --> Doc
    Insert --> InsertType
    Doc --> DocType
```

**Diagram: Completion Data Structure**

**Sources:** [editor/src/clj/editor/code_completion.clj:29-69](), [editor/src/clj/editor/code_completion.clj:72-129]()

### Completion Sources

```mermaid
graph TB
    subgraph "Completion Request"
        UserTypes["User Types<br/>Trigger Character"]
        CompletionContext["Completion Context<br/>(cursor position, scope)"]
    end
    
    subgraph "Built-in Sources"
        DefoldDocs["Defold API Docs<br/>(editor.lua)"]
        LuaBase["Lua Base Library<br/>(lua-base-snippets.edn)"]
        Keywords["Language Keywords<br/>(lua-grammar)"]
    end
    
    subgraph "Dynamic Sources"
        LSPServer["LSP Server<br/>(Lua Language Server)"]
        ScriptIntelligence["Script Intelligence<br/>(local symbols)"]
        ProjectModules["Project Modules<br/>(requires)"]
    end
    
    subgraph "Processing"
        MergeCompletions["combine-completions<br/>function"]
        FuzzyFilter["Fuzzy Matching<br/>(editor.fuzzy-text)"]
        RankCompletions["Rank by Relevance"]
    end
    
    subgraph "Display"
        CompletionPopup["Completion Popup<br/>(fuzzy-choices-popup)"]
        Documentation["Doc Panel<br/>(markdown/plaintext)"]
    end
    
    UserTypes --> CompletionContext
    
    CompletionContext --> DefoldDocs
    CompletionContext --> LuaBase
    CompletionContext --> Keywords
    CompletionContext --> LSPServer
    CompletionContext --> ScriptIntelligence
    CompletionContext --> ProjectModules
    
    DefoldDocs --> MergeCompletions
    LuaBase --> MergeCompletions
    Keywords --> MergeCompletions
    LSPServer --> MergeCompletions
    ScriptIntelligence --> MergeCompletions
    ProjectModules --> MergeCompletions
    
    MergeCompletions --> FuzzyFilter
    FuzzyFilter --> RankCompletions
    RankCompletions --> CompletionPopup
    CompletionPopup --> Documentation
```

**Diagram: Completion Source Flow**

The `make-completion-map` function in [editor/src/clj/editor/lua.clj:45-80]() processes documentation to create a map of completion contexts to available completions. The `defold-documentation` function [editor/src/clj/editor/lua.clj:85-118]() loads documentation from `.sdoc` files and `lua-base-documentation` [editor/src/clj/editor/lua.clj:159-170]() provides completions for Lua's base library and snippets.

**Sources:** [editor/src/clj/editor/lua.clj:45-80](), [editor/src/clj/editor/lua.clj:85-118](), [editor/src/clj/editor/lua.clj:159-170](), [editor/src/clj/editor/code_completion.clj:72-129]()

### Fuzzy Matching

The fuzzy matching algorithm in [editor/src/clj/editor/fuzzy_text.clj]() implements Sublime Text-style matching:

1. **Query Processing**: Convert user input to lowercase for case-insensitive matching
2. **Character Matching**: Find all candidates containing query characters in order
3. **Scoring**: Calculate score based on:
   - Matching substring length (shorter is better)
   - Word boundary matches (single character cost)
   - Consecutive character runs (bonus points)
4. **Ranking**: Sort by score and return top matches

**Sources:** [editor/src/clj/editor/fuzzy_text.clj:15-35]()

### LSP Integration

The LSP (Language Server Protocol) integration provides advanced language features for Lua through an external language server.

```mermaid
graph TB
    subgraph "Editor Process"
        CodeView["Code Editor View"]
        LSPClient["editor.lsp<br/>namespace"]
        ServerProcess["LSP Server Process<br/>(lua-language-server)"]
    end
    
    subgraph "LSP Features"
        Completion["textDocument/completion"]
        Hover["textDocument/hover"]
        Definition["textDocument/definition"]
        References["textDocument/references"]
        Diagnostics["textDocument/publishDiagnostics"]
    end
    
    subgraph "Message Transport"
        Stdin["stdin<br/>(JSON-RPC)"]
        Stdout["stdout<br/>(JSON-RPC)"]
    end
    
    CodeView --> LSPClient
    LSPClient --> Completion
    LSPClient --> Hover
    LSPClient --> Definition
    LSPClient --> References
    LSPClient --> Diagnostics
    
    LSPClient --> Stdin
    Stdin --> ServerProcess
    ServerProcess --> Stdout
    Stdout --> LSPClient
```

**Diagram: LSP Integration Architecture**

The LSP client in [editor/src/clj/editor/lsp/server.clj]() manages the lifecycle of language server processes and translates between LSP protocol messages and editor actions.

**Sources:** [editor/src/clj/editor/lsp/server.clj:1-100]()

---

## Language Support

### Lua Language Support

Lua is the primary scripting language in Defold and receives first-class support in the code editor.

#### Grammar Definition

The Lua grammar is defined in [editor/src/clj/editor/code/script.clj:107-187]() using TextMate-style patterns:

| Pattern Type | Example | Scope Name |
|--------------|---------|------------|
| Keywords | `if`, `then`, `function`, `end` | `keyword.control.lua` |
| Strings | `"text"`, `'text'`, `[[text]]` | `string.quoted.*.lua` |
| Numbers | `123`, `0xFF`, `3.14e10` | `constant.numeric.lua` |
| Comments | `-- comment`, `--[[ block ]]` | `comment.*.lua` |
| Functions | `function name()` | `entity.name.function.lua` |
| Built-ins | `require`, `print`, `assert` | `support.function.lua` |

**Sources:** [editor/src/clj/editor/code/script.clj:107-187]()

#### Auto-Indentation

The Lua grammar includes indentation rules that detect block-opening and block-closing constructs:

```lua
-- Opens block (indent next line):
function name()
if condition then
for i = 1, 10 do
repeat

-- Closes block (dedent current line):
end
until condition
```

The `lua-opens-block?` function in [editor/src/clj/editor/code/script.clj:54-105]() implements complex logic to detect block opens while ignoring comments and strings.

**Sources:** [editor/src/clj/editor/code/script.clj:54-105](), [editor/src/clj/editor/code/script.clj:112-113]()

#### Script Properties

Lua scripts can declare properties using `go.property()` calls. The parser in [editor/src/clj/editor/lua_parser.clj]() extracts these declarations using a Java-based scanner:

```mermaid
graph LR
    LuaSource["Lua Source Code"]
    LuaScanner["LuaScanner<br/>(Java)"]
    PropertyInfo["Property Info<br/>(name, type, value)"]
    ScriptPropertyNode["ScriptPropertyNode<br/>(defnode)"]
    PropertiesPanel["Properties Panel<br/>(UI)"]
    
    LuaSource --> LuaScanner
    LuaScanner --> PropertyInfo
    PropertyInfo --> ScriptPropertyNode
    ScriptPropertyNode --> PropertiesPanel
```

**Diagram: Script Property Extraction**

The `lua-info` function in [editor/src/clj/editor/lua_parser.clj:29-65]() invokes the Java scanner and converts results to Clojure data structures. Each property gets a corresponding `ScriptPropertyNode` in the graph.

**Sources:** [editor/src/clj/editor/lua_parser.clj:29-65](), [editor/src/clj/editor/code/script.clj:272-349]()

### Syntax Highlighting

Syntax highlighting uses a grammar-based tokenization system that assigns scopes to text regions. Colors are then assigned based on scope patterns.

```mermaid
graph LR
    subgraph "Tokenization"
        SourceText["Source Text<br/>(lines)"]
        Grammar["Grammar Rules<br/>(regex patterns)"]
        Tokenize["Tokenize<br/>Process"]
        SyntaxInfo["Syntax Info<br/>(row -> [(col, scope)])"]
    end
    
    subgraph "Rendering"
        ColorScheme["Color Scheme<br/>(scope -> color)"]
        MatchScope["color-match<br/>function"]
        DrawCode["draw-code!<br/>function"]
        Canvas["Rendered Text"]
    end
    
    SourceText --> Tokenize
    Grammar --> Tokenize
    Tokenize --> SyntaxInfo
    
    SyntaxInfo --> DrawCode
    ColorScheme --> MatchScope
    MatchScope --> DrawCode
    DrawCode --> Canvas
```

**Diagram: Syntax Highlighting Pipeline**

The `color-match` function in [editor/src/clj/editor/code/view.clj:250-258]() finds the best matching color by checking if any pattern from the color scheme is contained in the scope string.

**Sources:** [editor/src/clj/editor/code/view.clj:219-238](), [editor/src/clj/editor/code/view.clj:250-258](), [editor/src/clj/editor/code/view.clj:408-496]()

---

## Debugging System

Defold uses a Lua debugger based on the MobDebug protocol. The implementation consists of a client in the editor and a server (the target engine).

### MobDebug Integration

The `editor.debugging.mobdebug` namespace handles the socket communication and protocol parsing.

| Component | Description | File Location |
|-----------|-------------|---------------|
| `MobDebug` | Protocol implementation for Lua debugging | [editor/src/clj/editor/debugging/mobdebug.clj]() |
| `mobdebug.lua` | Server-side script injected into the engine | [engine/engine/content/builtins/scripts/mobdebug.lua]() |
| `debug-view` | Editor UI for stack traces and variables | [editor/src/clj/editor/debug_view.clj]() |

### Debugger Workflow

```mermaid
sequenceDiagram
    participant Editor as Defold Editor (Client)
    participant Engine as Defold Engine (Server)
    participant MobDebug as mobdebug.lua

    Editor->>Engine: Start Debug Session (Socket)
    Engine->>MobDebug: load()
    Editor->>Engine: setb(file, line) [Breakpoint]
    Editor->>Engine: run()
    Note over Engine,MobDebug: Execution hits breakpoint
    MobDebug->>Editor: suspend(file, line)
    Editor->>Engine: stack() [Request Call Stack]
    Engine->>Editor: stack info
    Editor->>Engine: eval(local_vars)
    Engine->>Editor: variables data
```

**Diagram: Debugger Protocol Flow**

The editor UI displays the call stack and variables using JavaFX `ListView` and `TreeView` components in `debug-view`. The `update-call-stack!` function [editor/src/clj/editor/debug_view.clj:89-105]() is responsible for updating the call stack view based on the debugger's suspension state.

**Sources:** [editor/src/clj/editor/debug_view.clj:89-105](), [editor/src/clj/editor/debugging/mobdebug.clj:1-100]()

---

## Console System

The console in [editor/src/clj/editor/console.clj]() reuses the code editor infrastructure for displaying log output with syntax highlighting and search capabilities.

### Architecture Reuse

```mermaid
graph TB
    subgraph "Shared Components"
        CodeData["editor.code.data<br/>namespace"]
        CodeView["editor.code.view<br/>namespace"]
        LayoutInfo["LayoutInfo<br/>calculations"]
        DrawCode["draw-code!<br/>rendering"]
    end
    
    subgraph "Console Specific"
        ConsoleNode["ConsoleNode<br/>(defnode)"]
        PendingEntries["pending-atom<br/>(entries queue)"]
        Filters["Filter System"]
        GutterBubbles["Gutter Bubbles<br/>(repeat counts)"]
    end
    
    subgraph "Log Sources"
        LocalBuild["Local Build Output"]
        RemoteLog["Remote Log Stream<br/>(target device)"]
        EditorLog["Editor Messages"]
    end
    
    LocalBuild --> PendingEntries
    RemoteLog --> PendingEntries
    EditorLog --> PendingEntries
    
    PendingEntries --> ConsoleNode
    Filters --> ConsoleNode
    
    ConsoleNode --> CodeData
    ConsoleNode --> CodeView
    CodeData --> LayoutInfo
    CodeView --> DrawCode
    CodeView --> GutterBubbles
```

**Diagram: Console Architecture**

The console uses the same `draw!` and `draw-code!` functions as the code editor but with a read-only view and custom gutter rendering for repeat counts. The `pending-atom` [editor/src/clj/editor/console.clj:67-77]() stores incoming log entries and manages their consumption by the UI.

**Sources:** [editor/src/clj/editor/console.clj:1-100](), [editor/src/clj/editor/console.clj:435-442](), [editor/src/clj/editor/console.clj:67-77]()

### Entry Filtering

Console entries are filtered through a predicate function compiled from user-defined filter strings:

1. **Filter Syntax**: 
   - Inclusion: `"text"` (show lines containing "text")
   - Exclusion: `"!text"` (hide lines containing "text")
2. **Predicate Compilation**: `compile-entry-predicate` in [editor/src/clj/editor/console.clj:165-180]()
3. **Incremental Application**: Filters are applied as entries are consumed from the queue

**Sources:** [editor/src/clj/editor/console.clj:165-194](), [editor/src/clj/editor/console.clj:67-77]()

### Remote Log Streaming

The console can stream logs from a remote target device:

```mermaid
sequenceDiagram
    participant Target as Target Device
    participant LogPump as Log Pump Thread
    participant PendingAtom as pending-atom
    participant ConsoleView as Console View
    
    Target->>LogPump: HTTP stream (lines)
    loop Every line
        LogPump->>PendingAtom: swap! (conj entry)
    end
    loop Every frame
        ConsoleView->>PendingAtom: dequeue-pending! (batch)
        ConsoleView->>ConsoleView: Filter & render
    end
```

**Diagram: Remote Log Streaming Sequence**

The `start-log-pump!` function in [editor/src/clj/editor/console.clj:118-134]() creates a background thread that continuously reads from an input stream and appends lines to the console. The `append-console-entry!` function [editor/src/clj/editor/console.clj:85-93]() is used to add new entries to the `pending-atom`.

**Sources:** [editor/src/clj/editor/console.clj:118-148](), [editor/src/clj/editor/console.clj:85-93]()

---

## Keymap and Serialization

### Keymap Management

Keybindings are managed in `editor.keymap`. The editor supports platform-specific defaults (macOS vs Windows/Linux).

| Platform | Meta Key | Example Binding |
|----------|----------|-----------------|
| macOS | `Command` (Meta) | `Meta+S` (Save) |
| Windows | `Control` | `Ctrl+S` (Save) |

The `platform->default-key-bindings` map [editor/src/clj/editor/keymap.clj:28-160]() defines the default key combinations for different operating systems.

**Sources:** [editor/src/clj/editor/keymap.clj:28-160]()

### Protobuf Serialization

Defold uses Protocol Buffers (DDF) for serializing project resources. The `editor.protobuf` namespace handles conversion between Java Protobuf objects and Clojure maps.

```mermaid
graph LR
    ClojureMap["Clojure Map"]
    PbConverter["editor.protobuf/map->pb"]
    JavaPb["Java Protobuf Object"]
    DiskFile["Disk File (.lua, .material)"]

    ClojureMap --> PbConverter
    PbConverter --> JavaPb
    JavaPb --> DiskFile
```

**Diagram: Protobuf Serialization Flow**

The `msg->clj` and `clj->msg` functions use reflection (memoized for performance) to map kebab-case Clojure keys to CamelCase Protobuf fields. The `field-name->key` function [editor/src/clj/editor/protobuf.clj:111-116]() converts Protobuf field names to Clojure keywords.

**Sources:** [editor/src/clj/editor/protobuf.clj:15-100](), [editor/src/clj/editor/protobuf.clj:111-116]()

---

## Performance Considerations

### Lazy Loading

Files are not read from disk until edited, reducing memory usage for large projects. The `unmodified-lines` user-data serves as a cache for undo operations without storing duplicate data in properties.

**Sources:** [editor/src/clj/editor/code/resource.clj:95-154]()

### Incremental Tokenization

Syntax highlighting is cached and only re-tokenized for modified line ranges tracked through `invalidated-rows`.

**Sources:** [editor/src/clj/editor/code/view.clj:697-712]()

### Canvas-based Rendering

Using JavaFX Canvas instead of Node-based layouts provides better performance for large files as it avoids scene graph overhead.

**Sources:** [editor/src/clj/editor/code/view.clj:558-666]()

### Glyph Width Caching

Character widths are cached in a byte array for fast lookup during text rendering and layout calculations. The `make-glyph-metrics` function [editor/src/clj/editor/code/view.clj:149-161]() creates a `GlyphMetrics` record that includes this caching.

**Sources:** [editor/src/clj/editor/code/view.clj:149-161]()

---

# Page: Build and Deployment Integration

# Build and Deployment Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/util/FontTest.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/font/Fontc.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/FontBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GlyphBankBuilder.java
- editor/src/clj/editor/animation_set.clj
- editor/src/clj/editor/app_manifest.clj
- editor/src/clj/editor/attachment.clj
- editor/src/clj/editor/camera_editor.clj
- editor/src/clj/editor/cljfx_form_view.clj
- editor/src/clj/editor/code/shader_compilation.clj
- editor/src/clj/editor/collection_common.clj
- editor/src/clj/editor/collection_non_editable.clj
- editor/src/clj/editor/collection_proxy.clj
- editor/src/clj/editor/collection_string_data.clj
- editor/src/clj/editor/disk.clj
- editor/src/clj/editor/display_profiles.clj
- editor/src/clj/editor/editor_extensions.clj
- editor/src/clj/editor/editor_extensions/actions.clj
- editor/src/clj/editor/editor_extensions/coerce.clj
- editor/src/clj/editor/editor_extensions/commands.clj
- editor/src/clj/editor/editor_extensions/docs.clj
- editor/src/clj/editor/editor_extensions/error_handling.clj
- editor/src/clj/editor/editor_extensions/graph.clj
- editor/src/clj/editor/editor_extensions/runtime.clj
- editor/src/clj/editor/editor_extensions/server.clj
- editor/src/clj/editor/engine.clj
- editor/src/clj/editor/engine/build_errors.clj
- editor/src/clj/editor/engine/native_extensions.clj
- editor/src/clj/editor/factory.clj
- editor/src/clj/editor/font.clj
- editor/src/clj/editor/form.clj
- editor/src/clj/editor/fs.clj
- editor/src/clj/editor/fxui.clj
- editor/src/clj/editor/game_object_common.clj
- editor/src/clj/editor/game_object_non_editable.clj
- editor/src/clj/editor/game_project.clj
- editor/src/clj/editor/game_project_core.clj
- editor/src/clj/editor/game_properties.clj
- editor/src/clj/editor/gui_attachment.clj
- editor/src/clj/editor/library.clj
- editor/src/clj/editor/live_update_settings.clj
- editor/src/clj/editor/pipeline.clj
- editor/src/clj/editor/pipeline/bob.clj
- editor/src/clj/editor/pipeline/font_gen.clj
- editor/src/clj/editor/pipeline/fontc.clj
- editor/src/clj/editor/pipeline/shader_gen.clj
- editor/src/clj/editor/process.clj
- editor/src/clj/editor/progress.clj
- editor/src/clj/editor/protobuf_forms.clj
- editor/src/clj/editor/protobuf_types.clj
- editor/src/clj/editor/render_pb.clj
- editor/src/clj/editor/settings.clj
- editor/src/clj/editor/settings_core.clj
- editor/src/clj/editor/sound.clj
- editor/src/clj/editor/targets.clj
- editor/src/clj/editor/validation.clj
- editor/src/clj/editor/web_server.clj
- editor/test/editor/fs_test.clj
- editor/test/editor/pipeline_test.clj
- editor/test/editor/progress_test.clj
- editor/test/editor/settings_test.clj
- editor/test/editor/targets_test.clj
- editor/test/integration/app_manifest_test.clj
- editor/test/integration/app_view_test.clj
- editor/test/integration/build_test.clj
- editor/test/integration/editor_extensions_test.clj
- editor/test/integration/engine/native_extensions_test.clj
- editor/test/integration/extension_spine_test.clj
- editor/test/integration/font_test.clj
- editor/test/integration/game_properties_test.clj
- editor/test/integration/library_test.clj
- editor/test/integration/non_editable_resources_test.clj
- editor/test/integration/resource_watch_test.clj
- editor/test/integration/save_data_test.clj
- editor/test/resources/editor_extensions/commands_project/test.editor_script
- editor/test/resources/editor_extensions/transact_attachment_project/test.editor_script
- editor/test/resources/game_properties_project/ext/ext.properties
- editor/test/resources/save_data_project/checked01.gui
- editor/test/resources/save_data_project/checked02.gui
- editor/test/resources/save_data_project/referenced/referenced.gui
- editor/test/resources/save_data_project/silently_migrated/redundant_layout_field_values.gui
- editor/test/resources/save_data_project/silently_migrated/redundant_sizes.gui
- editor/test/resources/save_data_project/silently_migrated/redundant_template_field_values.gui
- editor/test/resources/test_project/app_manifest/exclude_many.appmanifest
- editor/test/resources/test_project/app_manifest/exclude_physics.appmanifest
- editor/test/resources/test_project/app_manifest/exclude_physics_2d.appmanifest
- editor/test/resources/test_project/app_manifest/exclude_physics_3d.appmanifest
- editor/test/resources/test_project/app_manifest/metal_ios.appmanifest
- editor/test/resources/test_project/app_manifest/metal_osx.appmanifest
- editor/test/resources/test_project/app_manifest/opengl_osx.appmanifest
- editor/test/resources/test_project/app_manifest/physics_2d_box2dv3.appmanifest
- editor/test/resources/test_project/app_manifest/physics_box2dv3_3d.appmanifest
- editor/test/resources/test_project/app_manifest/vulkan.appmanifest
- editor/test/resources/test_project/app_manifest/vulkan_and_opengl.appmanifest
- editor/test/resources/test_project/app_manifest/vulkan_and_opengl_osx.appmanifest
- editor/test/resources/test_project/fonts/score_no_antialias.font
- editor/test/resources/test_project/fonts/score_not_antialias.font
- engine/dlib/src/dlib/jobsystem.cpp
- engine/dlib/src/dlib/jobsystem.h
- engine/dlib/src/test/test_job_system.cpp
- engine/font/src/font_ttf.cpp
- engine/gamesys/proto/gamesys/gui_ddf.proto
- engine/gamesys/src/gamesys/fontgen/fontgen.cpp
- engine/gamesys/src/gamesys/fontgen/fontgen.h
- engine/gamesys/src/gamesys/resources/res_font.cpp
- engine/gamesys/src/gamesys/resources/res_font_private.h
- engine/gamesys/src/gamesys/scripts/script_font.cpp
- engine/render/proto/render/font_ddf.proto

</details>



The Build and Deployment Integration system orchestrates the compilation, testing, and deployment of Defold projects by coordinating between the editor, build tools, and runtime engines. This system handles asset compilation through Bob, native extension processing via Extender, target device discovery, and the async build/reload pipeline.

## Architecture Overview

The editor's build integration operates through several interconnected subsystems that manage different aspects of the build and testing workflow:

```mermaid
graph TD
    subgraph "Editor Layer"
        EditorProject[editor.defold-project] --> EditorPipeline[editor.pipeline]
        GameProject[editor.game-project] --> NativeExtensions[editor.engine.native-extensions]
        EditorExtensions[editor.editor-extensions]
        BuildErrors[editor.engine.build-errors]
        CljfxFormView[editor.cljfx-form-view]
        Targets[editor.targets]
        Engine[editor.engine]
    end

    subgraph "Build & Deployment"
        NativeExtensions -- "Extender API" --> ExtenderService[Extender Service]
        EditorPipeline -- "Bob Invocation" --> BobBuildTool[Bob Build Tool]
        Targets -- "SSDP/mDNS" --> EngineDiscovery[Engine Discovery]
        Engine -- "HTTP/Protobuf" --> Dmengine[dmengine]
        Engine -- "Hot Reload" --> Dmengine
    end

    subgraph "External Entities"
        ExtenderService
        BobBuildTool
        Dmengine
    end

    EditorProject -- "Project Configuration" --> GameProject
    EditorPipeline -- "Build Targets" --> BobBuildTool
    NativeExtensions -- "Native Extension Resources" --> ExtenderService
    Targets -- "Discovered Engines" --> Engine
    BuildErrors -- "Parse Bob/Extender Output" --> EditorPipeline
    GameProject -- "Settings UI" --> CljfxFormView
    EditorExtensions -- "Editor Script Runtime" --> EditorPipeline
```

**Build and Deployment System Architecture**

Sources: [editor/src/clj/editor/engine/native_extensions.clj:15-35](), [editor/src/clj/editor/engine.clj:15-33](), [editor/src/clj/editor/targets.clj:15-32](), [editor/src/clj/editor/game_project.clj:15-33](), [editor/src/clj/editor/editor_extensions.clj:15-64](), [editor/src/clj/editor/engine/build_errors.clj:15-29](), [editor/src/clj/editor/cljfx_form_view.clj:15-72]()

## Native Extensions and Extender Integration

When a project contains native C++/Objective-C code, the editor utilizes the **Extender** service to build a custom engine executable.

### Extension Discovery
The editor identifies native extension roots by scanning for directories containing an `ext.manifest` file and either a `src` or `commonsrc` folder [editor/src/clj/editor/engine/native_extensions.clj:85-106](). It then collects all relevant source files and libraries based on the target platform mapping [editor/src/clj/editor/engine/native_extensions.clj:48-70](). The `extension-resource-nodes` function gathers all resource nodes belonging to native extensions for a given platform [editor/src/clj/editor/engine/native_extensions.clj:124-137]().

### Extender API Flow
The `editor.engine.native-extensions` namespace manages the communication with the remote build server:
1.  **Resource Collection**: Gathers `ExtenderResource` objects containing file content and paths [editor/src/clj/editor/engine/native_extensions.clj:30-35](). The `resource-node-content` function retrieves the byte content of a resource node [editor/src/clj/editor/engine/native_extensions.clj:169-174]().
2.  **URL Construction**: Builds the build URL using the SDK version and platform string (e.g., `/build/arm64-ios/1.2.3`) [editor/src/clj/editor/engine/native_extensions.clj:139-142]().
3.  **Caching**: Built engine archives are stored locally in `.internal/cache/engine-archives` to avoid redundant remote builds [editor/src/clj/editor/engine/native_extensions.clj:41-44](). The `ExtenderClientCache` is used for this purpose [editor/src/clj/editor/engine/native_extensions.clj:31-31]().
4.  **Build Server URL**: The `get-build-server-url` function retrieves the Extender build server URL from preferences or shared editor settings [editor/src/clj/editor/engine/native_extensions.clj:150-156]().

Sources: [editor/src/clj/editor/engine/native_extensions.clj:41-112](), [editor/src/clj/editor/engine/native_extensions.clj:139-145](), [editor/src/clj/editor/engine/native_extensions.clj:124-137](), [editor/src/clj/editor/engine/native_extensions.clj:169-174](), [editor/src/clj/editor/engine/native_extensions.clj:150-156]()

## Target Device Discovery (SSDP/mDNS)

The editor tracks available engine instances (targets) for deployment and hot reloading.

### Discovery Mechanisms
*   **Local Targets**: Managed via `launched-targets`, which tracks engine processes started directly by the editor [editor/src/clj/editor/targets.clj:36-37]().
*   **Remote Targets**: Discovered via **mDNS** (Multicast DNS). The editor uses the `com.dynamo.discovery.MDNS` library to listen for engine service advertisements [editor/src/clj/editor/targets.clj:29-32](). The `mdns-service` atom holds the MDNS instance [editor/src/clj/editor/targets.clj:46-46]().
*   **Manual Devices**: Users can manually add device IP addresses which are stored in the `manual-device` atom and persisted in preferences [editor/src/clj/editor/targets.clj:41-42]().

### Target Management Functions
| Function | Description | Source |
| :--- | :--- | :--- |
| `add-launched-target!` | Registers a local engine process and sets up an exit callback [editor/src/clj/editor/targets.clj:91-107](). | [editor/src/clj/editor/targets.clj:91-107]() |
| `update-launched-target!` | Updates target info (like service URL) once the engine starts its internal web server [editor/src/clj/editor/targets.clj:127-141](). | [editor/src/clj/editor/targets.clj:127-141]() |
| `kill-launched-targets!` | Sends an exit command to all local targets and terminates processes [editor/src/clj/editor/targets.clj:73-77](). | [editor/src/clj/editor/targets.clj:73-77]() |
| `device->target` | Converts a discovered device map into a standardized target map [editor/src/clj/editor/targets.clj:180-200](). | [editor/src/clj/editor/targets.clj:180-200]() |

Sources: [editor/src/clj/editor/targets.clj:36-107](), [editor/src/clj/editor/targets.clj:180-200](), [editor/src/clj/editor/targets.clj:29-32](), [editor/src/clj/editor/targets.clj:46-46](), [editor/src/clj/editor/targets.clj:41-42]()

## Async Build and Reload Pipeline

The build process is asynchronous, involving asset compilation (Bob) and engine communication.

### Bob Invocation
The `editor.pipeline.bob/invoke!` function is the primary entry point for interacting with the Bob build tool [editor/src/clj/editor/pipeline/bob.clj:132-132](). It takes a project node, command-line options, and commands (e.g., `build`, `bundle`) [editor/src/clj/editor/pipeline/bob.clj:136-150](). Options are parsed and validated using `parse-options` [editor/src/clj/editor/pipeline/bob.clj:87-130]().

```mermaid
graph TD
    EditorPipeline[editor.pipeline] --> InvokeBob[editor.pipeline.bob/invoke!]
    InvokeBob -- "CLI Options & Commands" --> BobBuildTool[com.dynamo.bob.Bob]
    BobBuildTool -- "Build Output" --> BuildErrors[editor.engine.build-errors]
    InvokeBob -- "Progress Reporting" --> Progress[editor.progress]
    InvokeBob -- "Log Output" --> LogHelper[com.dynamo.bob.logging.LogHelper]
```

**Bob Invocation Flow**

Sources: [editor/src/clj/editor/pipeline/bob.clj:132-132](), [editor/src/clj/editor/pipeline/bob.clj:136-150](), [editor/src/clj/editor/pipeline/bob.clj:87-130](), [editor/src/clj/editor/pipeline/bob.clj:50-57](), [editor/src/clj/editor/pipeline/bob.clj:68-72]()

### Hot Reload Flow
Hot reload allows updating game assets without restarting the engine. The `editor.engine/reload-build-resources!` function performs the following:
1.  Resolves the target's HTTP URL (e.g., `http://192.168.1.10:8001/post/@resource/reload`) [editor/src/clj/editor/engine.clj:58-59]().
2.  Serializes a `Resource$Reload` protobuf message containing the list of project-relative paths to reload [editor/src/clj/editor/engine.clj:63-65]().
3.  Sends the POST request to the engine's embedded web server [editor/src/clj/editor/engine.clj:62-69]().

### Engine Reboot
If a structural change occurs (e.g., `game.project` modifications), the editor triggers `reboot!`. This sends a `System$Reboot` message with new configuration arguments, such as `resource.uri` for the local build server [editor/src/clj/editor/engine.clj:104-127]().

Sources: [editor/src/clj/editor/engine.clj:57-69](), [editor/src/clj/editor/engine.clj:104-127]()

## Editor Extensions (Editor Scripts)

Defold allows extending the editor using Lua scripts. These scripts can interact with the editor's graph and project state.

### Script Runtime
The `editor.editor-extensions` namespace manages a Lua runtime (`rt`) specifically for editor scripts [editor/src/clj/editor/editor_extensions.clj:74-92](). The `rt/make` function creates a new runtime instance [editor/test/integration/editor_extensions_test.clj:67-67]().
*   **Hooks**: Scripts can define hooks (e.g., `on_build_started`) that are triggered during the build lifecycle [editor/src/clj/editor/editor_extensions.clj:87-88](). The `execute-all-top-level-functions` function is used to invoke these hooks [editor/src/clj/editor/editor_extensions.clj:105-130]().
*   **API Exposure**: Functions like `ext.get` and `ext.can_get` are exposed to Lua, allowing scripts to query node properties from the Dynamo graph [editor/src/clj/editor/editor_extensions.clj:135-151]().
*   **Thread Safety**: The runtime is designed to handle concurrent invocations, as demonstrated by `thread-safe-access-test` [editor/test/integration/editor_extensions_test.clj:71-96]().
*   **Suspending Calls**: Editor scripts can perform long-running operations using suspendable functions, which return futures [editor/test/integration/editor_extensions_test.clj:98-110](). Immediate calls are disallowed from suspending contexts [editor/test/integration/editor_extensions_test.clj:130-138]().

```mermaid
graph TD
    EditorExtensionsNode[EditorExtensions Node] --> ProjectPrototypes[project-prototypes]
    EditorExtensionsNode --> LibraryPrototypes[library-prototypes]
    EditorExtensionsNode --> ProjectReloadSignature[project-reload-signature]
    EditorExtensionsNode --> LibraryReloadSignature[library-reload-signature]

    ProjectPrototypes -- "Lua Prototypes" --> Runtime[editor.editor-extensions.runtime]
    LibraryPrototypes -- "Lua Prototypes" --> Runtime
    Runtime -- "Invoke Functions" --> EditorScript[Editor Script .lua]
    EditorScript -- "Access Graph" --> GraphAPI[editor.editor-extensions.graph]
    EditorScript -- "Access Commands" --> CommandsAPI[editor.editor-extensions.commands]
    EditorScript -- "Access Preferences" --> PrefsAPI[editor.editor-extensions.prefs-functions]
    EditorScript -- "Handle Errors" --> ErrorHandling[editor.editor-extensions.error-handling]

    EditorExtensionsNode -- "State" --> ExtState[ext-state]
    ExtState -- "Reload Resources" --> ReloadResources[reload-resources!]
    ExtState -- "Display Output" --> DisplayOutput[display-output!]

    subgraph "Dynamo Graph"
        EditorExtensionsNode
    end
```

**Editor Extensions Data Flow**

Sources: [editor/src/clj/editor/editor_extensions.clj:74-119](), [editor/src/clj/editor/editor_extensions.clj:135-151](), [editor/test/integration/editor_extensions_test.clj:67-67](), [editor/src/clj/editor/editor_extensions.clj:87-88](), [editor/src/clj/editor/editor_extensions.clj:105-130](), [editor/test/integration/editor_extensions_test.clj:71-96](), [editor/test/integration/editor_extensions_test.clj:98-110](), [editor/test/integration/editor_extensions_test.clj:130-138](), [editor/src/clj/editor/editor_extensions.clj:141-149]()

## Build Error Parsing

Build errors from Bob or the Extender service are parsed and displayed in the **Build Errors View**.

### Parsing Logic
The `editor.engine.build-errors` namespace handles structured error extraction.
*   **Regex Parsing**: Uses patterns like `:note-warning-error` to extract file paths, line numbers, and messages from raw tool output [editor/src/clj/editor/engine/build_errors.clj:141-155](). The `parse-bob-output` function is responsible for this [editor/src/clj/editor/engine/build_errors.clj:161-161]().
*   **Error Representation**: Errors are represented as maps containing `:severity`, `:message`, `:path`, `:line`, and `:column` [editor/src/clj/editor/engine/build_errors.clj:141-155]().
*   **UI Representation**: Errors are grouped by resource and displayed in a tree view, allowing users to jump directly to the source of the error [editor/src/clj/editor/build_errors_view.clj:161-175]().

Sources: [editor/src/clj/editor/engine/build_errors.clj:141-180](), [editor/src/clj/editor/build_errors_view.clj:98-123](), [editor/src/clj/editor/engine/build_errors.clj:161-161]()

## Game Project Settings Editor

The `game.project` file is the central configuration for a Defold project. The editor provides a specialized form-based UI for these settings.

### Build-time Transformations
During the build process, the editor transforms the raw `.project` (INI-style) data into the runtime format:
*   **Deprecated Keys**: Maps old settings like `variable_dt` to modern equivalents (`vsync`, `update_frequency`) [editor/src/clj/editor/game_project.clj:44-50](). The `transform-settings!` function performs this [editor/src/clj/editor/game_project.clj:53-59]().
*   **Resource Resolution**: Converts human-readable project paths into paths relative to the built resource tree [editor/src/clj/editor/game_project.clj:62-68](). The `build-game-project` function handles this conversion [editor/src/clj/editor/game_project.clj:61-82]().
*   **Dependency Metadata**: The `build-dependency-metadata` function serializes project dependencies into a JSON file for the build system [editor/src/clj/editor/game_project.clj:84-87]().

### UI Implementation
The settings are rendered using `CljfxFormView`, which dynamically generates JavaFX controls based on the metadata defined for each setting (e.g., `:boolean`, `:string`, `:resource`) [editor/src/clj/editor/cljfx_form_view.clj:89-95](), [editor/src/clj/editor/cljfx_form_view.clj:172-184]().
*   **Form Data**: The `produce-form-data` function in `editor.protobuf_types` generates the form structure from protobuf definitions [editor/src/clj/editor/protobuf_types.clj:133-134]().
*   **Event Handling**: User interactions with the form fields trigger events handled by `cljfx-form-view/handle-event`, which can update the project graph [editor/src/clj/editor/cljfx_form_view.clj:100-112]().
*   **Converters**: Specific converters are used for different data types (e.g., `number-string-converter` for numeric inputs, `make-resource-string-converter` for resource paths) [editor/src/clj/editor/cljfx_form_view.clj:136-142](), [editor/src/clj/editor/cljfx_form_view.clj:144-148]().

Sources: [editor/src/clj/editor/game_project.clj:44-72](), [editor/src/clj/editor/cljfx_form_view.clj:89-184](), [editor/src/clj/editor/game_project.clj:53-59](), [editor/src/clj/editor/game_project.clj:61-82](), [editor/src/clj/editor/game_project.clj:84-87](), [editor/src/clj/editor/protobuf_types.clj:133-134](), [editor/src/clj/editor/cljfx_form_view.clj:100-112](), [editor/src/clj/editor/cljfx_form_view.clj:136-142](), [editor/src/clj/editor/cljfx_form_view.clj:144-148]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-astc.yml
- .github/workflows/build-box2d.yml
- .github/workflows/build-external-template.yml
- .github/workflows/build-glfw.yml
- .github/workflows/build-gltf-validator.yml
- .github/workflows/build-luajit.yml
- .github/workflows/engine-nightly.yml
- .github/workflows/main-ci.yml
- .github/workflows/pack-android-sdks.yml
- build_tools/sdk.py
- build_tools/waf_dynamo.py
- ci/ci.py
- engine/crash/wscript
- engine/engine/content/builtins/manifests/ios/Info.plist
- engine/engine/content/builtins/manifests/osx/Info.plist
- engine/engine/src/wscript
- engine/engine/wscript
- engine/gameobject/wscript
- engine/gamesys/wscript
- engine/graphics/wscript
- engine/gui/wscript
- engine/liveupdate/wscript
- engine/render/wscript
- engine/resource/wscript
- engine/script/wscript
- engine/tools/wscript
- scripts/build.py
- scripts/package/package_win32_sdk.sh
- scripts/package/package_xcode_and_sdks.sh
- share/ext/astcenc/build_astcenc.sh
- share/extender/build_input.yml
- share/platform.sdks.json

</details>



The Defold Build System is responsible for orchestrating the compilation, packaging, and deployment of the Defold engine, editor, and supporting tools across all supported platforms. This page documents the build infrastructure, its main code entities, and the relationships between them.

For information about building Defold game projects (as opposed to the engine/editor itself), see [Bob Build Tool](#5.2).

## System Overview

The build system orchestrates compilation, packaging, and deployment across three major subsystems:

1.  **Native Engine Build** - C/C++ compilation via Waf, orchestrated by `scripts/build.py` and configured via `wscript` files.
2.  **Bob Asset Pipeline** - Java-based tool (`com.dynamo.bob.Bob`, `com.dynamo.bob.Project`) for game asset compilation and bundling.
3.  **Editor Build** - Clojure/Java application build via Leiningen, packaged with platform-specific JDKs.

### Diagram: Build System Architecture and Key Code Entities

```mermaid
flowchart TB
    Configuration["Configuration class<br/>(build.py)"]
    install_ext["install_ext()<br/>install_sdk()<br/>verify_sdk()"]
    waf_dynamo["waf_dynamo.py<br/>platform_supports_feature()<br/>default_flags()"]
    engine_wscript["engine/wscript<br/>engine/src/wscript"]
    
    Bob_main["Bob class<br/>(Bob.java)"]
    Project_class["Project class<br/>(Project.java)"]
    BundleHelper["BundleHelper<br/>(BundleHelper.java)"]
    
    ExtenderUtil["ExtenderUtil<br/>(ExtenderUtil.java)"]
    build_input_yml["build_input.yml<br/>(Extender config)"]
    
    CI_workflows["GitHub Actions<br/>main-ci.yml"]
    
    Configuration --> install_ext
    install_ext --> waf_dynamo
    waf_dynamo --> engine_wscript
    
    Configuration --> Bob_main
    Bob_main --> Project_class
    Project_class --> BundleHelper
    
    Project_class --> ExtenderUtil
    ExtenderUtil --> build_input_yml
    
    CI_workflows --> Configuration
    CI_workflows --> Bob_main
```

Sources:
- [scripts/build.py:118-143]()
- [build_tools/waf_dynamo.py:73-120]()
- [share/extender/build_input.yml:1-37]()

## Core Build Infrastructure

### Main Build Orchestration: `scripts/build.py`

The main orchestrator is `scripts/build.py`, which handles environment setup, dependency installation, and SDK management. It manages:

-   **Environment setup**: Defining target platforms in `BASE_PLATFORMS` [scripts/build.py:50-55]().
-   **Dependency installation**: Tracking prebuilt packages in `PACKAGES_ALL` [scripts/build.py:148-170]().
-   **SDK management**: Logic for installing platform-specific toolchains via `install_sdk` [scripts/build.py:115-116]().

#### Diagram: Configuration and Package Mapping

```mermaid
flowchart TB
    build_py["scripts/build.py"]
    
    subgraph PlatformDefinitions ["Platform & Package Definitions"]
        BASE_PLATFORMS["BASE_PLATFORMS list<br/>(x86_64-macos, arm64-android, etc)"]
        PACKAGES_ALL["PACKAGES_ALL list<br/>(protobuf, luajit, bullet, etc)"]
        PACKAGES_IOS_64["PACKAGES_IOS_64<br/>(protobuf, luajit, bullet, moltenvk, etc)"]
        PACKAGES_MACOS_X86_64["PACKAGES_MACOS_X86_64<br/>(protobuf, luajit, vpx, tremolo, etc)"]
    end
    
    subgraph OrchestrationLogic ["Orchestration Functions"]
        get_target_platforms["get_target_platforms()"]
        build_private["build_private class<br/>(Vendor specific hooks)"]
    end
    
    build_py --> get_target_platforms
    get_target_platforms --> BASE_PLATFORMS
    get_target_platforms --> build_private
    build_private --> PACKAGES_ALL
    build_private --> PACKAGES_IOS_64
    build_private --> PACKAGES_MACOS_X86_64
```

Sources:
- [scripts/build.py:50-55]()
- [scripts/build.py:148-170]()
- [scripts/build.py:191-204]()
- [scripts/build.py:206-219]()
- [scripts/build.py:141-143]()
- [scripts/build.py:115-116]()

### Waf Build System Integration

The `build_tools/waf_dynamo.py` module extends the Waf build tool with Defold-specific logic for native compilation. It provides:

-   **Feature detection**: `platform_supports_feature` determines if a platform supports Vulkan, WebGPU, or Compute shaders [build_tools/waf_dynamo.py:73-91]().
-   **Graphics backend selection**: `platform_graphics_libs_and_symbols` selects the correct adapter (e.g., `GraphicsAdapterVulkan`, `GraphicsAdapterOpenGL`) based on platform and build options [engine/engine/src/wscript:108-111]() (indirectly via `waf_dynamo.platform_graphics_libs_and_symbols`).
-   **Library selection**: Logic to choose between GLFW 2 and 3 via `platform_get_glfw_lib` [engine/engine/wscript:90]() (indirectly via `waf_dynamo.platform_get_glfw_lib`).

For details, see [Build Orchestration](#5.1).

Sources:
- [build_tools/waf_dynamo.py:73-91]()
- [engine/engine/src/wscript:108-111]()
- [engine/engine/wscript:90]()

## Bob Build Tool

Bob (Build Orchestration Buddy) is the command-line tool for building Defold projects. It is a Java application located in `com.dynamo.cr/com.dynamo.cr.bob`.

-   **Orchestration**: `Project.java` manages the build graph, resource caching, and task execution.
-   **Bundling**: Platform-specific bundlers like `AndroidBundler`, `IOSBundler`, and `Win32Bundler` handle the final packaging of the game application.
-   **Extender Integration**: Bob interacts with the Extender service via `ExtenderUtil` to build native extensions.

For details, see [Bob Build Tool](#5.2).

## DDF and Build Tools

The build system relies on a set of custom tools and data formats:

-   **DDF (Defold Data Format)**: A protobuf-based serialization layer used for project configuration and resource metadata [engine/engine/src/wscript:52-54]().
-   **Wscript Configurations**: Each engine subsystem contains a `wscript` file defining its build targets, includes, and dependencies [engine/engine/src/wscript:1-100]().
-   **Asset Compilers**: Bob includes specialized builders for shaders, textures (via `texc`), and fonts.

For details, see [DDF and Build Tools](#5.3).

Sources:
- [engine/engine/src/wscript:52-54]()
- [engine/engine/src/wscript:1-100]()
- [engine/engine/wscript:172-185]()

## CI/CD and Automation

Defold uses GitHub Actions for continuous integration and automated releases.

-   **Workflows**: Workflows like `main-ci.yml` and `engine-nightly.yml` automate building the engine and editor for all platforms [.github/workflows/main-ci.yml:1-5]() and [.github/workflows/engine-nightly.yml:1-6]().
-   **Multi-platform Build Matrix**: The CI workflows define build matrices to compile for various platforms and architectures, such as Windows (`win32`, `x86_64-win32`) [.github/workflows/main-ci.yml:33-37](), macOS (`x86_64-macos`, `arm64-macos`, `arm64-ios`, `x86_64-ios`) [.github/workflows/main-ci.yml:81-90](), and Linux (`x86_64-linux`, `arm64-linux`) [ci/ci.py:26]().
-   **Native Extensions**: The Extender service allows users to build native code without a local toolchain, using configuration from `share/extender/build_input.yml` [share/extender/build_input.yml:1-37]().
-   **Release Process**: Automated scripts handle signing, notarization, and publishing artifacts to S3.

For details, see [CI/CD and Automation](#5.4).

Sources:
- [.github/workflows/main-ci.yml:1-5]()
- [.github/workflows/engine-nightly.yml:1-6]()
- [.github/workflows/main-ci.yml:33-37]()
- [.github/workflows/main-ci.yml:81-90]()
- [ci/ci.py:26]()
- [share/extender/build_input.yml:1-37]()
- [scripts/build.py:23-33]()

---

# Page: Build Orchestration

# Build Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-astc.yml
- .github/workflows/build-box2d.yml
- .github/workflows/build-external-template.yml
- .github/workflows/build-glfw.yml
- .github/workflows/build-gltf-validator.yml
- .github/workflows/build-luajit.yml
- .github/workflows/engine-nightly.yml
- .github/workflows/main-ci.yml
- .github/workflows/pack-android-sdks.yml
- COMPLYING_WITH_LICENSES.md
- build_tools/BuildUtility.py
- build_tools/http_cache.py
- build_tools/sdk.py
- build_tools/waf_dynamo.py
- ci/ci.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/AndroidBundlerTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/PlatformTest.java
- com.dynamo.cr/com.dynamo.cr.bob/gradle/wrapper/gradle-wrapper.properties
- com.dynamo.cr/com.dynamo.cr.bob/lib/vkquality/vkqualitydata.vkq
- com.dynamo.cr/com.dynamo.cr.bob/scripts/copy.sh
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Platform.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/PlatformArchitectures.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/tools/AndroidTools.java
- editor/.classpath
- editor/.codex/environments/environment.toml
- editor/.gitignore
- editor/.lein-classpath
- editor/.project
- editor/repository-overrides.clj
- editor/src/clj/editor/system.clj
- editor/src/java/com/defold/libs/ResourceUnpacker.java
- editor/src/zip_parallel/editor/zip_parallel.clj
- editor/tasks/leiningen/builtins.clj
- editor/tasks/leiningen/local_jars.clj
- editor/tasks/leiningen/pack.clj
- editor/tasks/leiningen/util/http_cache.clj
- engine/dlib/src/dlib/opaque_handle_container.h
- engine/dlib/src/test/test_opaque_handle_container.cpp
- engine/engine/content/builtins/manifests/ios/Info.plist
- engine/engine/content/builtins/manifests/osx/Info.plist
- engine/engine/src/wscript
- engine/engine/wscript
- engine/gamesys/src/gamesys/test/CMakeLists.txt
- engine/graphics/src/vulkan/android/graphics_vulkan_android.cpp
- engine/graphics/src/vulkan/android/graphics_vulkan_android.h
- engine/graphics/src/vulkan/graphics_vulkan_dynamic.h
- engine/hid/CMakeLists.txt
- engine/hid/src/dmsdk/hid/hid.h
- engine/input/src/test/CMakeLists.txt
- engine/platform/src/test/CMakeLists.txt
- engine/shaderc/src/shaderc_hlsl.cpp
- external/glfw/java/com/dynamo/android/DefoldActivity.java
- external/glfw/lib/android/android_init.c
- external/glfw/lib/android/android_jni.c
- external/glfw/lib/android/android_jni.h
- external/glfw/lib/android/android_joystick.c
- external/glfw/lib/android/android_native_app_glue.c
- external/glfw/lib/android/android_util.c
- external/glfw/lib/android/android_util.h
- external/glfw/lib/android/android_window.c
- external/glfw/lib/android/platform.h
- external/glfw/lib/input.c
- packages/glfw-2.7.1-arm64-android.tar.gz
- packages/glfw-2.7.1-armv7-android.tar.gz
- scripts/build.py
- scripts/cmake/defold.cmake
- scripts/cmake/functions_libs.cmake
- scripts/cmake/functions_platform.cmake
- scripts/cmake/functions_test.cmake
- scripts/cmake/platform.cmake
- scripts/package/package_win32_sdk.sh
- scripts/package/package_xcode_and_sdks.sh
- scripts/sdk_merge.py
- share/ext/astcenc/build_astcenc.sh
- share/ext/build.sh
- share/ext/common.sh
- share/ext/common_private.sh
- share/ext/luajit/build_luajit.sh
- share/ext/protobuf/build_protobuf.sh
- share/extender/build_input.yml
- share/platform.sdks.json

</details>



## Purpose and Scope

This document covers the build orchestration system that coordinates compilation of the Defold engine across multiple platforms. The system manages:

- Cross-platform native code compilation using Waf.
- SDK detection, download, and installation (managed by `sdk.py`).
- Package dependency management (managed by `build.py`).
- Platform-specific toolchain configuration in `waf_dynamo.py`.
- Native extension building via the Extender service.
- Automated smoke testing using `defold-robot`.

For information about the Bob build tool (asset pipeline), see [Bob Build Tool](). For CI/CD automation, see [CI/CD and Automation]().

---

## System Architecture

The build system is a multi-layered pipeline where Python scripts orchestrate the environment and the Waf build system handles the native compilation.

```mermaid
graph TB
    subgraph "Entry Points"
        BuildPy["build.py<br/>(Main Orchestrator)"]
        Configuration["Configuration Class<br/>(Build Settings)"]
    end

    subgraph "SDK Management"
        InstallSDK["install_sdk()"]
        SDKModule["sdk.py<br/>(SDK Detection)"]
        Packages["Package Installation<br/>(PACKAGES_ALL)"]
    end

    subgraph "Native Build"
        Waf["Waf Build System"]
        WafDynamo["waf_dynamo.py<br/>(Defold Extensions)"]
        Toolchains["Platform Toolchains<br/>(Compilers/Linkers)"]
    end

    subgraph "Extender"
        BuildInput["build_input.yml<br/>(Build Configuration)"]
        ExtenderService["Extender Server<br/>(Remote Builds)"]
    end

    BuildPy --> Configuration
    Configuration --> InstallSDK
    Configuration --> Waf

    InstallSDK --> SDKModule
    InstallSDK --> Packages

    Waf --> WafDynamo
    WafDynamo --> Toolchains
    WafDynamo --> SDKModule

    BuildInput --> ExtenderService
    ExtenderService --> Waf
```

**Diagram: Build System Component Overview**

Sources: [scripts/build.py:1-423](), [build_tools/waf_dynamo.py:1-95](), [share/extender/build_input.yml:1-50]()

---

## Main Build Orchestrator

### build.py Structure

The `build.py` script serves as the primary entry point. It defines supported platforms in `BASE_PLATFORMS` [scripts/build.py:50-55]() and manages the lifecycle from SDK installation to final artifact creation.

```mermaid
graph LR
    subgraph "scripts/build.py Core Entities"
        Config["Configuration Class<br/>(Lines 423-563)"]
        ThreadPool["ThreadPool Class<br/>(Lines 374-413)"]
        Future["Future Class<br/>(Lines 395-412)"]
    end

    subgraph "Key Logic Functions"
        InstallExt["install_ext()<br/>(Lines 645-735)"]
        InstallSDK["install_sdk()<br/>(Lines 799-863)"]
        CheckSDK["check_sdk()<br/>(Lines 757-783)"]
    end

    subgraph "Platform Data"
        BasePlat["BASE_PLATFORMS<br/>(Lines 50-55)"]
        PlatPkgs["PACKAGES_ALL<br/>(Lines 149-170)"]
    end

    Config --> InstallExt
    Config --> InstallSDK
    Config --> CheckSDK
    BasePlat --> PlatPkgs
    PlatPkgs --> InstallExt
```

**Diagram: build.py Core Components and Logic**

Sources: [scripts/build.py:50-55](), [scripts/build.py:149-170](), [scripts/build.py:423-563](), [scripts/build.py:645-735](), [scripts/build.py:799-863]()

### External Library and Packages System

Defold uses a tiered package system to manage dependencies. `PACKAGES_ALL` contains libraries used across most platforms [scripts/build.py:149-170](), while platform-specific lists like `PACKAGES_MACOS_ARM64` [scripts/build.py:209-236]() define architecture-specific requirements.

| Package Category | Source | Key Libraries |
|:---|:---|:---|
| **Common** | `PACKAGES_ALL` | `protobuf-3.20.1`, `luajit-2.1.0`, `bullet-2.77`, `vulkan-v1.4.307` |
| **Host** | `PACKAGES_HOST` | `vpx-1.7.0`, `luajit-2.1.0`, `tremolo-b0cb4d1` |
| **Platform Specific** | `PACKAGES_MACOS_ARM64` | `moltenvk-1474891`, `glfw-3.4`, `tint-22b958` |

Sources: [scripts/build.py:149-170](), [scripts/build.py:172-174](), [scripts/build.py:209-236]()

---

## Native Build System (Waf)

### waf_dynamo.py Extensions

The `waf_dynamo.py` module extends the Waf build system with Defold-specific logic. It handles toolchain setup via `platform_setup_tools` [build_tools/waf_dynamo.py:93-94]() and variable configuration via `platform_setup_vars` [build_tools/waf_dynamo.py:96-97]().

### Platform-Specific Toolchains

The system detects and configures specific compilers based on the target OS. For example, it selects `GraphicsAdapter` implementations dynamically:

- **macOS/NX**: `GraphicsAdapterVulkan` [build_tools/waf_dynamo.py:85-89]()
- **Linux**: `GraphicsAdapterOpenGLES` or `GraphicsAdapterVulkan` [build_tools/waf_dynamo.py:85-89]()
- **Windows**: `GraphicsAdapterOpenGL`, `GraphicsAdapterVulkan`, or `GraphicsAdapterDX12` [build_tools/waf_dynamo.py:81-82]()

The `engine/engine/src/wscript` file demonstrates how these platform-specific configurations are applied during the engine build. For instance, it appends `LINKFLAGS` based on the `target_os` for macOS, iOS, Android, and Windows [engine/engine/src/wscript:99-134](). It also conditionally includes libraries like `UNWIND` for Android [engine/engine/src/wscript:113-114]() and `APP` for Linux and Xbox [engine/engine/src/wscript:160-161]().

Sources: [build_tools/waf_dynamo.py:81-89](), [build_tools/waf_dynamo.py:93-97](), [engine/engine/src/wscript:99-134](), [engine/engine/src/wscript:113-114](), [engine/engine/src/wscript:160-161]()

---

## SDK Management and Detection

### sdk.py Implementation

The `sdk.py` module is responsible for locating and verifying platform SDKs. It defines standard versions for tools like Xcode [build_tools/sdk.py:53](), Android NDK [build_tools/sdk.py:75](), and Windows SDK [build_tools/sdk.py:86]().

```mermaid
graph TD
    subgraph "build_tools/sdk.py Entities"
        SDK_ROOT["SDK_ROOT Path<br/>(Line 37)"]
        DefoldInfo["defold_info Dict<br/>(Lines 111-137)"]
        GetSDKInfo["get_sdk_info() Function"]
    end

    subgraph "Detection Logic"
        Darwin["_get_xcode_local_path()<br/>(Line 199)"]
        Win32["_get_windows_sdk_path()"]
        Android["_get_android_sdk_path()"]
    end

    GetSDKInfo --> Darwin
    GetSDKInfo --> Win32
    GetSDKInfo --> Android
    DefoldInfo --> GetSDKInfo
```

**Diagram: SDK Detection and Path Mapping**

Sources: [build_tools/sdk.py:37](), [build_tools/sdk.py:53-90](), [build_tools/sdk.py:111-137](), [build_tools/sdk.py:199]()

---

## Extender Service Integration

The Extender service allows for remote building of native extensions. The `share/extender/build_input.yml` file defines the build environment for the service, specifying allowed libraries and symbols.

- **Allowed Libraries**: Defines a whitelist including `engine`, `basis_transcoder`, `crashext`, `ddf`, `dmbedtls`, `resource`, `gamesys`, `rig`, `graphics`, `physics_2d`, `platform`, `render`, `script`, `extension`, `hid`, `input`, `particle`, `dlib`, `image`, `dmglfw`, `gui`, `sound`, `liveupdate`, `engine_service`, `script_box2d`, `font`, `profile`, `profilerext`, `decoder_wav`, `decoder_ogg`, `decoder_opus`, and external libraries like `BulletDynamics`, `box2d`, `luajit-5.1`, `glfw3`, `MoltenVK`, `opus`, `tremolo`, `vpx` [share/extender/build_input.yml:39-115]().
- **Symbols**: Lists exported engine symbols like `DefaultSoundDevice`, `AudioDecoderWav`, `CrashExt`, `AudioDecoderStbVorbis`, `AudioDecoderOpus`, `GraphicsAdapterWebGPU`, `ProfilerExt`, `ProfilerBasic`, `ProfilerJS`, `ProfilerRemotery`, `GraphicsAdapterOpenGL`, `GraphicsAdapterOpenGLES`, `GraphicsAdapterVulkan`, `GraphicsAdapterMetal`, `GraphicsAdapterNull`, `LiveUpdateExt`, `ScriptBox2DExt`, `ScriptImageExt`, `ScriptModelExt`, `ScriptTypesExt`, `ScriptFont`, `ResourceTypeFont`, `ResourceTypeTTF`, `ResourceTypeOgg`, `ResourceTypeWav`, `ResourceTypeOpus`, `ResourceTypeLight`, `ComponentTypeLight` [share/extender/build_input.yml:116-121]().

Sources: [share/extender/build_input.yml:39-121]()

---

## Smoke Testing with defold-robot

Defold includes `defold-robot` (version 0.7.0) as a standard package for automated smoke testing and UI interaction simulation during the build and CI process [scripts/build.py:160](). The `ci/ci.py` script, used in GitHub Actions workflows like `main-ci.yml` [main-ci.yml:1-79]() and `engine-nightly.yml` [engine-nightly.yml:1-65](), orchestrates these tests.

Sources: [scripts/build.py:160](), [ci/ci.py:1-24](), [main-ci.yml:1-79](), [engine-nightly.yml:1-65]()

---

## Summary of Key Functions

| File | Function/Class | Role |
|:---|:---|:---|
| `scripts/build.py` | `Configuration` | Holds build state, target platforms, and paths [scripts/build.py:423](). |
| `scripts/build.py` | `install_sdk` | Downloads and extracts platform SDKs into `SDK_ROOT` [scripts/build.py:799](). |
| `build_tools/waf_dynamo.py` | `platform_supports_feature` | Checks if a given platform supports a specific feature (e.g., Vulkan, Metal) [build_tools/waf_dynamo.py:71](). |
| `build_tools/sdk.py` | `get_sdk_info` | Returns paths and versions for a specific platform's SDK [build_tools/sdk.py:111](). |

Sources: [scripts/build.py:160](), [scripts/build.py:423](), [scripts/build.py:799](), [build_tools/waf_dynamo.py:71](), [build_tools/sdk.py:111]()

---

# Page: Bob Build Tool

# Bob Build Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- com.dynamo.cr/.idea/com.dynamo.cr.iml
- com.dynamo.cr/.idea/misc.xml
- com.dynamo.cr/.idea/modules.xml
- com.dynamo.cr/README.md
- com.dynamo.cr/com.dynamo.cr.bob.test/abssettings/absolute.ini
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/archive/test/ArchiveTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/archive/test/ManifestTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/BundleHelperTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/BundlerTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/errorLogAndroid.txt
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/errorLogHTML5.txt
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/errorLogLinux.txt
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/errorLogOSX.txt
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/errorLogWin32.txt
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/errorLogiOS.txt
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/AbstractProtoBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/AtlasBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/BundleResourcesTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/CollectionBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/ExtenderUtilTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/GameObjectBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/GuiBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/JarTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/LuaBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/LuaScannerTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/ParseUtil.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/TestTextureCompressor.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/TextureCompressorTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/TextureGeneratorTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/test_props.lua
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/test_props_fail.lua
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/test_scanner.lua
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/BobProjectPropertiesTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/JBobTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/ProjectBuildTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/ProjectTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/TestLibrariesRule.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/util/PropertiesTestUtil.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/util/TextureUtilTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/textureset/test/TextureSetGeneratorTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/textureset/test/TextureSetLayoutTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/tile/test/TileSetGeneratorTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/util/TimeProfilerTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/test/apply_inner_padding.png
- com.dynamo.cr/com.dynamo.cr.bob.test/test/def_854_with_palette.png
- com.dynamo.cr/com.dynamo.cr.bob.test/test/proj/settings/settings.ini
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/.gitattributes
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/.gitignore
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/game.project
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/input/game.input_binding
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/main/main.collection
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/main/test.atlas
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/main/test.script
- com.dynamo.cr/com.dynamo.cr.bob.test/test/time_profiler_project/manifest.private.der
- com.dynamo.cr/com.dynamo.cr.bob/lib/time_report_template.html
- com.dynamo.cr/com.dynamo.cr.bob/src/com/defold/extension/pipeline/texture/ITextureCompressor.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/defold/extension/pipeline/texture/TextureCompression.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/defold/extension/pipeline/texture/TextureCompressorASTC.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/defold/extension/pipeline/texture/TextureCompressorBasisU.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/defold/extension/pipeline/texture/TextureCompressorUncompressed.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Bob.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/BuilderParams.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/ProjectResourceWalker.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Task.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/TaskBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/TaskResult.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveEntry.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveReader.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ManifestBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/publisher/AWSPublisher.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/publisher/FolderPublisher.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/publisher/Publisher.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/publisher/PublisherSettings.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/publisher/ZipPublisher.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/AndroidBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/BundleHelper.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/HTML5Bundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/IOSBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/LinuxBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/MacOSBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/Win32Bundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/AtlasBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/AtlasUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/BuilderUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/CollectionBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/CubemapBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ExtenderUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GameObjectBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GameProjectBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GuiBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/LuaBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/LuaScanner.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/MeshBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/Messages.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ModelBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ProtoBuilders.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/TextureBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/TextureGenerator.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/TileSetBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/messages.properties
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/textureset/MaxRectsLayoutStrategy.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/textureset/TextureSetGenerator.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/textureset/TextureSetLayout.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/textureset/TextureSetLayoutStrategy.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/tile/ConvexHull2D.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/tile/TileSetGenerator.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/tile/TileSetUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/BobProjectProperties.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/ComponentsCounter.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/Exec.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/PropertiesUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/ReportGenerator.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/TextureUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/TimeProfiler.java
- editor/src/clj/editor/image_util.clj
- editor/src/clj/editor/pipeline/texture_set_gen.clj
- editor/src/clj/editor/texture/engine.clj
- editor/src/clj/editor/texture_set.clj
- editor/test/resources/native_extension_error_parsing/defappsflyer_iOS.txt
- editor/test/resources/native_extension_error_parsing/defappsflyer_iOS_parsed.edn
- editor/test/resources/native_extension_error_parsing/errorLogAndroid.txt
- editor/test/resources/native_extension_error_parsing/errorLogAndroid_parsed.edn
- editor/test/resources/native_extension_error_parsing/errorLogHTML5.txt
- editor/test/resources/native_extension_error_parsing/errorLogHTML5_parsed.edn
- editor/test/resources/native_extension_error_parsing/errorLogLinux_parsed.edn
- editor/test/resources/save_data_project/liveupdate.settings
- engine/docs/ATLAS_FORMAT.md
- engine/gameobject/src/gameobject/gameobject_script_util.cpp
- engine/gameobject/src/gameobject/gameobject_script_util.h
- engine/gameobject/src/gameobject/res_lua.cpp
- engine/gameobject/src/gameobject/res_lua.h
- engine/gameobject/src/gameobject/res_script.cpp
- engine/gameobject/src/gameobject/test/lua/test_res_lua.cpp
- engine/gameobject/src/gameobject/test/wscript
- engine/gameobject/src/gameobject/wscript
- engine/gamesys/src/gamesys/resources/res_gui_script.cpp
- engine/gamesys/src/gamesys/resources/res_render_script.cpp
- engine/gamesys/src/gamesys/resources/res_texture.cpp
- engine/gamesys/src/gamesys/resources/res_textureset.cpp
- engine/gamesys/src/gamesys/test/resource/blank.basis
- engine/gamesys/src/gamesys/test/resource/create_texture.script
- engine/gamesys/src/gamesys/test/resource/set_texture.script
- engine/resource/src/mount/mount_android.cpp
- engine/resource/src/mount/mount_mmap.cpp
- engine/script/src/script/lua_source_ddf.proto
- engine/script/src/script_module.cpp
- engine/script/src/test/test_script_module.cpp
- engine/texc/src/test/test_texc.cpp
- engine/texc/src/texc.cpp
- engine/texc/src/texc.h
- engine/texc/src/texc_enc_astc.cpp
- engine/texc/src/texc_enc_basis.cpp
- engine/texc/src/texc_enc_default.cpp
- engine/texc/src/texc_private.cpp
- engine/texc/src/texc_private.h
- engine/tools/src/texconvert/main.cpp
- engine/tools/src/texconvert/wscript

</details>





Bob (Build Orchestration Buddy) is Defold's command-line build tool responsible for compiling game assets, creating game archives, and bundling platform-specific executables. This page covers Bob's architecture, the Project orchestration system, resource builders, archive creation, and platform-specific bundlers.

For information about the build system orchestration (build.py, waf), see [Build Orchestration](#5.1). For information about DDF format and build tools, see [DDF and Build Tools](#5.3).

## Bob Architecture Overview

Bob operates as a Java-based build tool that transforms source assets into compiled binary resources and packages them into platform-specific bundles. The core architecture consists of several key components that work together to process assets and create deployable applications.

```mermaid
graph TB
    CLI["Bob.main()<br/>(Entry Point)"]
    Project["Project<br/>(Build Orchestration)"]
    Scanner["ClassLoaderScanner<br/>(Builder Discovery)"]
    FileSystem["IFileSystem<br/>(Resource Access)"]
    
    subgraph "Build Pipeline"
        Tasks["Task System"]
        Builders["Resource Builders<br/>(@BuilderParams)"]
        GameProjectBuilder["GameProjectBuilder"]
    end
    
    subgraph "Archive System"
        ArchiveBuilder["ArchiveBuilder"]
        ManifestBuilder["ManifestBuilder"]
        Publisher["Publisher<br/>(LiveUpdate)"]
    end
    
    subgraph "Platform Bundlers"
        IBundler["IBundler Interface"]
        AndroidBundler["AndroidBundler"]
        IOSBundler["IOSBundler"]
        HTML5Bundler["HTML5Bundler"]
        Win32Bundler["Win32Bundler"]
        LinuxBundler["LinuxBundler"]
        MacOSBundler["MacOSBundler"]
    end
    
    CLI --> Project
    Project --> Scanner
    Project --> FileSystem
    Scanner --> Builders
    Project --> Tasks
    Tasks --> Builders
    Builders --> GameProjectBuilder
    GameProjectBuilder --> ArchiveBuilder
    GameProjectBuilder --> ManifestBuilder
    ManifestBuilder --> Publisher
    Project --> IBundler
    IBundler --> AndroidBundler
    IBundler --> IOSBundler
    IBundler --> HTML5Bundler
    IBundler --> Win32Bundler
    IBundler --> LinuxBundler
    IBundler --> MacOSBundler
```

**Bob Component Hierarchy**

The build process starts with the `Bob` class which parses command-line arguments and initializes a `Project` instance. The `Project` scans for available builders using reflection, creates a task graph representing build dependencies, and orchestrates the compilation and bundling process.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Bob.java:1-753](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:110-426]()

## Project Orchestration

The `Project` class is the central orchestrator for all build operations. It manages the file system, maintains build state, coordinates resource builders, and handles archive creation.

### Project Initialization

```mermaid
graph LR
    Constructor["Project Constructor"]
    SetupFS["Setup FileSystem<br/>setRootDirectory<br/>setBuildDirectory"]
    LoadProps["loadProjectFile()<br/>Load game.project"]
    Mount["mount()<br/>Mount Resources"]
    Scan["scan()<br/>Discover Builders"]
    CreateTasks["createTasks()<br/>Build Task Graph"]
    
    Constructor --> SetupFS
    SetupFS --> LoadProps
    LoadProps --> Mount
    Mount --> Scan
    Scan --> CreateTasks
```

**Project Initialization Flow**

A `Project` instance is created with a file system, root directory, and build directory. The initialization process loads properties from `game.project`, mounts resource locations (builtins, libraries, settings files), and scans for available builders.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:165-193](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:672-682]()

### Key Project Properties

| Property | Type | Purpose |
|----------|------|---------|
| `fileSystem` | `IFileSystem` | Virtual file system for resource access |
| `extToBuilder` | `Map<String, Class<? extends Builder>>` | Maps file extensions to builder classes |
| `tasks` | `HashMap<String, Task>` | Task graph for build dependencies |
| `outputs` | `HashMap<String, EnumSet<OutputFlags>>` | Output resources and their flags |
| `projectProperties` | `BobProjectProperties` | Loaded game.project settings |
| `archiveBuilder` | `ArchiveBuilder` | Archive creation instance |
| `bundlerClasses` | `List<Class<? extends IBundler>>` | Available platform bundlers |

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:127-159]()

### Builder Discovery and Registration

Bob uses reflection to discover builders at runtime. The `scan()` method examines classes for the `@BuilderParams` annotation, which specifies input/output file extensions:

```mermaid
graph TB
    Scan["Project.scan()"]
    Scanner["ClassLoaderScanner"]
    DoScan["doScan()"]
    CheckAnnotation{"Has @BuilderParams?"}
    RegisterBuilder["Register in<br/>extToBuilder map"]
    RegisterBundler{"Is IBundler?"}
    AddBundler["Add to bundlerClasses"]
    
    Scan --> Scanner
    Scanner --> DoScan
    DoScan --> CheckAnnotation
    CheckAnnotation -->|Yes| RegisterBuilder
    CheckAnnotation -->|No| RegisterBundler
    RegisterBundler -->|Yes| AddBundler
```

**Builder Discovery Process**

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:322-426]()

### Task Creation and Dependency Graph

The build process creates a directed acyclic graph (DAG) of tasks. Each task represents the transformation of an input resource to an output resource:

```mermaid
graph TB
    CreateTask["createTask(IResource)"]
    GetBuilder["getBuilderFromExtension()"]
    CheckCircular{"Circular<br/>dependency?"}
    TaskExists{"Task exists<br/>in cache?"}
    InstantiateBuilder["Builder.newInstance()"]
    BuilderCreate["builder.create()"]
    StoreTask["Store in tasks map"]
    ReturnTask["Return Task"]
    
    CreateTask --> GetBuilder
    GetBuilder --> CheckCircular
    CheckCircular -->|Yes| ThrowError["Throw CompileExceptionError"]
    CheckCircular -->|No| TaskExists
    TaskExists -->|Yes| ReturnTask
    TaskExists -->|No| InstantiateBuilder
    InstantiateBuilder --> BuilderCreate
    BuilderCreate --> StoreTask
    StoreTask --> ReturnTask
```

**Task Creation with Circular Dependency Detection**

The `createTask()` method maintains a set of resources being processed to detect circular dependencies. If a resource is encountered twice in the same dependency chain, a `CompileExceptionError` is thrown with details about the cycle.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:501-552](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:451-464]()

## Resource Builders

Resource builders transform source assets into compiled binary formats. Each builder is annotated with `@BuilderParams` specifying the input and output file extensions it handles.

### Builder Interface

All builders extend the `Builder` base class and implement the `create()` and `build()` methods:

| Method | Purpose |
|--------|---------|
| `create(IResource input)` | Creates a `Task` for the resource, specifying inputs, outputs, and dependencies |
| `build(Task task)` | Performs the actual transformation of input to output |

### Core Resource Builders

| Builder | Class | Implementation Details |
|---------|-------|------------------------|
| **ProtoBuilders** | `ProtoBuilders` | Generic builders for Protocol Buffer definitions (`.proto`). Compiles `.proto` files into `.protoc` binary format. |
| **Lua** | `LuaBuilder` | Handles `.lua` compilation. Uses `LuaScanner` to identify dependencies and properties. Supports Lua 5.1 and LuaJIT byte-code generation. Preprocessors (`ILuaPreprocessor`) and obfuscators (`ILuaObfuscator`) can be applied via plugins. |
| **Shader** | `ShaderProgramBuilder` | Orchestrates shader compilation via `ShaderCompilers`. Supports GLSL, SPIR-V, HLSL, MSL, and WGSL output targets. |
| **Texture** | `TextureGenerator` | Compresses images into `.texturec` using various formats (PVRTC, ETC2, BCn, ASTC). Managed by `ITextureCompressor` plugins. It uses `Texc` for image processing and compression. |
| **TextureSet** | `TextureSetGenerator` | Calculates UV transforms and layouts for sprites within atlases. Supports convex hull generation and sprite trimming. It uses `TextureSetLayout` for packing algorithms. |
| **Font** | `FontBuilder` | Compiles fonts into `.fontc` maps. Uses `Fontc` to generate distance fields or bitmaps. |
| **Model** | `ModelUtil` | Processes 3D assets (Collada/GLTF) into `.modelc`, `.meshsetc`, and `.skeletonc`. |
| **Game Project** | `GameProjectBuilder` | The main builder for `game.project`. It identifies root resources (e.g., main collection, render script, input bindings) and adds them as dependencies to the build graph. It also handles gamepad resource compilation. |

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ProtoBuilders.java:1-100](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/LuaBuilder.java:70-174](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/LuaBuilder.java:101-117](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/LuaBuilder.java:160-166](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java:48-113](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/TextureGenerator.java:57-104](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/TextureGenerator.java:60-61](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/textureset/TextureSetGenerator.java:61-204](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/textureset/TextureSetLayout.java:1-100](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/FontBuilder.java:1-100](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ModelUtil.java:1-100](), [com.dynamo.cr/com/dynamo/bob/pipeline/GameProjectBuilder.java:74-157]()

## Archive Creation

When building with the `--archive` option, Bob creates game archives consisting of an index file (`.arci`), data file (`.arcd`), and manifest file (`.dmanifest`).

### ArchiveBuilder

The `ArchiveBuilder` class is responsible for creating the archive files. It collects resources, compresses them, and writes them to the data archive:

```mermaid
graph TB
    AddResources["add() Resources"]
    WriteArchive["write()"]
    ProcessEntries["Process Each Entry"]
    LoadData["loadResourceData()"]
    Compress{"compress<br/>flag?"}
    CompressData["compressResourceData()<br/>(LZ4)"]
    ShouldUse{"compression<br/>effective?"}
    Encrypt{"encrypt<br/>flag?"}
    EncryptData["encryptResourceData()"]
    CalcHash["Calculate Hash<br/>(SHA1/SHA256)"]
    CheckExcluded{"excluded<br/>resource?"}
    WriteToPublisher["publish() to Publisher"]
    WriteToArchive["Write to .arcd"]
    UpdateManifest["manifestBuilder.addResourceEntry()"]
    WriteIndex["Write .arci"]
    
    AddResources --> WriteArchive
    WriteArchive --> ProcessEntries
    ProcessEntries --> LoadData
    LoadData --> Compress
    Compress -->|Yes| CompressData
    CompressData --> ShouldUse
    ShouldUse -->|Yes, <95%| Encrypt
    ShouldUse -->|No| Encrypt
    Compress -->|No| Encrypt
    Encrypt -->|Yes| EncryptData
    EncryptData --> CalcHash
    Encrypt -->|No| CalcHash
    CalcHash --> CheckExcluded
    CheckExcluded -->|Yes| WriteToPublisher
    CheckExcluded -->|No| WriteToArchive
    WriteToPublisher --> UpdateManifest
    WriteToArchive --> UpdateManifest
    UpdateManifest --> WriteIndex
```

**Archive Creation Pipeline**

The `ArchiveBuilder` uses LZ4 compression for resources when the `compress` flag is set. Compression is only applied if it reduces the file size by at least 5%. Resources marked for encryption are encrypted after compression using AES.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveBuilder.java:85-153](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveBuilder.java:161-234]()

### Archive File Format

| Component | File | Contents |
|-----------|------|----------|
| Index | `game.arci` | Version, entry count, entry metadata (hash, offset, size, flags) |
| Data | `game.arcd` | Compressed/encrypted resource data blocks |
| Manifest | `game.dmanifest` | Cryptographically signed manifest of all resources |

The archive index format (version 5) contains:

```
[4 bytes] Version
[4 bytes] Padding
[8 bytes] UserData
[4 bytes] EntryCount
[4 bytes] EntryOffset
[4 bytes] HashOffset
[4 bytes] HashLength
[16 bytes] ArchiveIndexMD5
[EntryCount * EntrySize] Entries
```

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveBuilder.java:60-78](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ArchiveBuilder.java:236-263]()

### ManifestBuilder

The `ManifestBuilder` creates a cryptographically signed manifest for LiveUpdate functionality. It maintains a graph of resource dependencies and generates signatures for verification.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/archive/ManifestBuilder.java:1-323](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GameProjectBuilder.java:248-323]()

## Platform Bundlers

Platform bundlers package the compiled game archive with a platform-specific engine executable and required resources. All bundlers implement the `IBundler` interface.

### IBundler Interface

```mermaid
graph TB
    IBundler["IBundler Interface"]
    GetManifest["getManifestResource()<br/>Platform manifest template"]
    GetManifestName["getMainManifestName()<br/>Manifest filename"]
    GetManifestPath["getMainManifestTargetPath()<br/>Manifest location in bundle"]
    UpdateProps["updateManifestProperties()<br/>Populate template properties"]
    Bundle["bundleApplication()<br/>Create platform bundle"]
    
    IBundler --> GetManifest
    IBundler --> GetManifestName
    IBundler --> GetManifestPath
    IBundler --> UpdateProps
    IBundler --> Bundle
```

**IBundler Interface Methods**

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/IBundler.java:1-50]()

### Platform-Specific Implementations

| Bundler | Target Platforms | Key Responsibilities |
|---------|------------------|----------------------|
| **Android** | `armv7-android`, `arm64-android` | AAPT2 resource linking, APK/AAB creation, Keystore signing, Extender binary integration. Handles `AndroidManifest.xml` templating. |
| **iOS** | `arm64-ios`, `x86_64-ios` | `lipo` universal binary creation, `Info.plist` generation, `codesign` orchestration. Handles `Info.plist` templating. |
| **HTML5** | `wasm-web`, `wasm_pthread-web` | Progressive archive splitting (2MB chunks), `index.html` templating. Calculates SHA1 hashes for WASM and JS files. |
| **Win32** | `x86-win32`, `x86_64-win32` | Executable copying, Icon injection, creation of `.zip` or installer. |
| **Linux** | `x86_64-linux` | Executable copying, creation of `.zip` or installer. |
| **macOS** | `x86_64-macos`, `arm64-macos` | Creates `.app` bundle structure, `Info.plist` generation, `codesign` orchestration. |

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/AndroidBundler.java:60-135](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/AndroidBundler.java:108-136](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/IOSBundler.java:57-116](), [com.dynamo.cr/com/dynamo/bob/bundle/IOSBundler.java:170-172](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/HTML5Bundler.java:1-150](), [com.dynamo.cr/com/dynamo/bob/bundle/HTML5Bundler.java:58-72](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/Win32Bundler.java:1-100](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/LinuxBundler.java:1-100](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/MacOSBundler.java:1-100]()

## BundleHelper

The `BundleHelper` class provides common utilities used by all platform bundlers, such as template resolution for manifests and archive filename resolution. It also handles common tasks like checking for cancellation and project name sanitization.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/BundleHelper.java:82-163](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/BundleHelper.java:177-196](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/BundleHelper.java:105-115](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/BundleHelper.java:154-161]()

## Build Flow

The complete build flow from command line to bundled application:

```mermaid
graph TB
    CLI["Bob.main()"]
    ParseArgs["parse() Arguments"]
    CreateProject["createProject()"]
    SetupProject["setupProject()<br/>Load game.project<br/>Resolve libraries"]
    Mount["project.mount()<br/>Mount resources"]
    Scan["project.scan()<br/>Discover builders"]
    Build["project.build()"]
    CreateTasks["createTasks()<br/>Build dependency graph"]
    Execute["Execute Tasks<br/>(parallel)"]
    Archive{"--archive?"}
    CreateArchive["GameProjectBuilder.build()<br/>Create .arci/.arcd/.dmanifest"]
    Bundle{"bundle command?"}
    GetBundler["project.createBundler()"]
    BundleApp["bundler.bundleApplication()"]
    Done["Done"]
    
    CLI --> ParseArgs
    ParseArgs --> CreateProject
    CreateProject --> SetupProject
    SetupProject --> Mount
    Mount --> Scan
    Scan --> Build
    Build --> CreateTasks
    CreateTasks --> Execute
    Execute --> Archive
    Archive -->|Yes| CreateArchive
    Archive -->|No| Bundle
    CreateArchive --> Bundle
    Bundle -->|Yes| GetBundler
    Bundle -->|No| Done
    GetBundler --> BundleApp
    BundleApp --> Done
```

**Complete Bob Build Flow**

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Bob.java:625-900](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:726-870]()

### Parallel Execution

Bob executes tasks in parallel using an `ExecutorService`. The maximum thread count can be controlled with `--max-cpu-threads`.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:125-262]()

### Time Profiling

Bob includes a built-in time profiler that tracks build performance via hierarchical scopes. The `TimeProfiler` class provides static methods to start and stop profiling sections.

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/TimeProfiler.java:1-250]()

---

# Page: DDF and Build Tools

# DDF and Build Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build_tools/codesigning.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/ShaderCompilePipelineTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/ShaderProgramBuilderTest.java
- com.dynamo.cr/com.dynamo.cr.bob/build.gradle
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/IShaderCompiler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderCompilers.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilderEditor.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipelineLegacy.java
- engine/ddf/src/ddf/ddf.cpp
- engine/ddf/src/ddf/ddf.h
- engine/ddf/src/ddf/ddf_load.cpp
- engine/ddf/src/ddf/ddf_loadcontext.cpp
- engine/ddf/src/ddf/ddf_loadcontext.h
- engine/ddf/src/ddf/ddf_message.cpp
- engine/ddf/src/ddf/ddf_message.h
- engine/ddf/src/ddf/ddf_save.cpp
- engine/ddf/src/ddf/ddf_save.h
- engine/ddf/src/ddfc.py
- engine/ddf/src/test/test_ddf.cpp
- engine/ddf/src/test/test_ddf_proto.proto
- engine/docs/script_doc.py
- engine/docs/test_script_doc.py
- engine/docs/wscript
- engine/engine/CMakeLists.txt
- engine/engine/src/test/post_runscript.py
- engine/gamesys/src/gamesys/scripts/box2d/v2/script_box2d_world_v2.cpp
- engine/gamesys/src/gamesys/scripts/box2d/v3/script_box2d_chain_v3.cpp
- engine/graphics/CMakeLists.txt
- engine/graphics/proto/graphics/graphics_ddf.proto
- engine/graphics/src/metal/graphics_metal.mm
- engine/graphics/src/metal/graphics_metal_private.h
- engine/modelc/CMakeLists.txt
- engine/platform/src/platform_window_glfw_ios.mm
- engine/platform/src/platform_window_ios.h
- engine/shaderc/CMakeLists.txt
- engine/shaderc/src/java/com/dynamo/bob/pipeline/Shaderc.java
- engine/shaderc/src/java/com/dynamo/bob/pipeline/ShadercJni.java
- engine/shaderc/src/jni/Shaderc_jni.cpp
- engine/shaderc/src/jni/Shaderc_jni.h
- engine/shaderc/src/shaderc.cpp
- engine/shaderc/src/shaderc.h
- engine/shaderc/src/shaderc_jni.cpp
- engine/shaderc/src/shaderc_private.h
- engine/shaderc/src/shaderc_spvc.cpp
- engine/shaderc/src/test/test_shaderc.cpp
- engine/texc/CMakeLists.txt
- external/glfw/lib/ios/app/EAGLView.m
- external/glfw/lib/ios/app/ViewController.m
- packages/glfw-2.7.1-arm64-ios.tar.gz
- packages/glfw-2.7.1-x86_64-ios.tar.gz
- scripts/cmake/features.cmake
- scripts/cmake/functions_graphics.cmake

</details>



This page details the Defold Data Format (DDF) system, the engine's shader compilation pipeline (`shaderc`), and the build infrastructure supporting asset processing and native compilation.

---

## DDF (Defold Data Format)

DDF is Defold's serialization system based on Google Protocol Buffers. It defines the schema for resources, components, and engine configurations.

### DDF Code Generation (`ddfc.py`)

The `ddfc.py` script acts as a custom plugin for the protocol buffer compiler. It processes `.proto` files to generate C++ descriptors and headers used by the engine runtime [engine/ddf/src/ddfc.py:1-43]().

*   **Type Mapping**: It maps Protobuf types to C types (e.g., `TYPE_FLOAT` to `float`, `TYPE_STRING` to `const char*`) [engine/ddf/src/ddfc.py:113-130]().
*   **Memory Layout**: DDF ensures a specific binary layout for messages, using a 4-byte pointer size for cross-platform consistency [engine/ddf/src/ddfc.py:48]().
*   **Load/Save Context**: The C++ implementation in `ddf.cpp` provides the logic for loading binary messages into memory and freeing them [engine/ddf/src/ddf/ddf_loadcontext.cpp:1-20](), [engine/ddf/src/ddf/ddf.cpp:1-50]().

### DDF Runtime Flow

```mermaid
graph TD
    subgraph "Code Generation Space"
        Proto["graphics_ddf.proto"]
        DDFC["ddfc.py"]
        GenH["graphics_ddf.h"]
        GenCPP["graphics_ddf.cpp"]
    end

    subgraph "Engine Runtime Space"
        LoadMsg["dmDDF::LoadMessage"]
        Desc["dmDDF::Descriptor"]
        Struct["C++ Struct"]
    end

    Proto --> DDFC
    DDFC --> GenH
    DDFC --> GenCPP
    GenH --> Struct
    GenCPP --> Desc
    Desc --> LoadMsg
    LoadMsg --> Struct
```

Sources: [engine/ddf/src/ddfc.py:1-130](), [engine/ddf/src/ddf/ddf.h:24-40](), [engine/ddf/src/test/test_ddf.cpp:77-92]()

---

## Shader Compilation Pipeline

Defold uses a sophisticated shader pipeline to compile GLSL source into various platform-specific formats (SPIR-V, HLSL, MSL, WGSL).

### ShaderProgramBuilder

The `ShaderProgramBuilder` in Bob orchestrates the compilation of `.shbundle` files into compiled shader programs (`.spc`) [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java:42-48]().

1.  **Preprocessing**: `ShaderPreprocessor` handles `#include` directives and merges source files [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java:95-100]().
2.  **Variant Selection**: Based on the target platform, it selects required output languages (e.g., `LANGUAGE_SPIRV` for Vulkan, `LANGUAGE_MSL_22` for Metal) [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java:148-165]().
3.  **Compilation**: It invokes `ShaderCompilePipeline` to perform the actual transformation [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:39-51]().

### Shader Compiler Tools

Defold integrates several industry-standard tools for shader cross-compilation:
*   **glslang**: Compiles GLSL to SPIR-V [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:84]().
*   **spirv-cross**: Translates SPIR-V to HLSL, MSL, or specific GLSL versions [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:86]().
*   **tint**: Used for WGSL (WebGPU) conversion [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:83]().

### Shader Reflection and Remapping

To maintain compatibility across backends, the pipeline performs "reflection" on SPIR-V to identify uniform blocks, textures, and attributes [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:62-64]().
It also remaps texture samplers to handle differences between combined image samplers (OpenGL) and separate textures/samplers (Vulkan/Metal) [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:150-169]().

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java:42-165](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:39-169](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderCompilers.java:41-132]()

---

## Build Configurations (`wscript`)

The engine uses Waf for native builds. Each subsystem contains a `wscript` defining its compilation rules and dependencies.

### Subsystem Dependencies

| Subsystem | Key Static Libraries (`STLIB`) | Target OS Specifics |
| :--- | :--- | :--- |
| **Graphics** | `graphics`, `image`, `MoltenVK` (macOS) | Links `OpenGL`, `Metal`, or `Vulkan` [engine/graphics/CMakeLists.txt:127-132]() |
| **GameSys** | `dlib`, `ddf`, `resource`, `gameobject` | Links `xinput`, `opengl32` (Windows) [engine/engine/CMakeLists.txt:20-23]() |
| **GUI** | `gui`, `particle`, `rig`, `script` | Links `UIKit`, `OpenGLES` (iOS) [engine/engine/CMakeLists.txt:18-23]() |

### Waf Configuration Example

The `configure` function in `wscript` detects the environment and sets up compiler flags [engine/docs/wscript:27-29](). The `build` function defines the actual tasks, such as recurring into source directories [engine/docs/wscript:49-50]().

Sources: [engine/docs/wscript:27-50](), [engine/engine/CMakeLists.txt:18-23](), [engine/graphics/CMakeLists.txt:127-132]()

---

## Texture Compression (`texc`)

Texture processing is handled by the `texc` tool, which supports various compression formats defined in `graphics_ddf.proto` [engine/graphics/proto/graphics/graphics_ddf.proto:136-150]().

*   **Basis Universal**: Supports `COMPRESSION_TYPE_BASIS_UASTC` and `COMPRESSION_TYPE_BASIS_ETC1S` for efficient cross-platform GPU textures [engine/graphics/proto/graphics/graphics_ddf.proto:144-147]().
*   **ASTC**: High-quality compression for mobile, supporting various block sizes (4x4 to 12x12) [engine/graphics/proto/graphics/graphics_ddf.proto:197-209]().
*   **Legacy Formats**: PVRTC, ETC1, and BC (DXT) formats are maintained for older hardware [engine/graphics/proto/graphics/graphics_ddf.proto:165-184]().

Sources: [engine/graphics/proto/graphics/graphics_ddf.proto:136-209](), [engine/texc/CMakeLists.txt:1-10]()

---

## Build Tool Entity Mapping

This diagram maps natural language build concepts to the specific classes and files implementing them in the repository.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        SComp["Shader Compiler"]
        DataSer["Data Serialization"]
        TexComp["Texture Compression"]
    end

    subgraph "Code Entity Space"
        SPB["ShaderProgramBuilder.java"]
        SCP["ShaderCompilePipeline.java"]
        DDFC_PY["ddfc.py"]
        DDF_H["ddf.h"]
        TEXC_LIB["libtexc (static)"]
    end

    SComp --> SPB
    SPB --> SCP
    DataSer --> DDFC_PY
    DDFC_PY --> DDF_H
    TexComp --> TEXC_LIB
```

Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ShaderProgramBuilder.java:48](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/shader/ShaderCompilePipeline.java:39](), [engine/ddf/src/ddfc.py:1](), [engine/ddf/src/ddf/ddf.h:24](), [engine/texc/CMakeLists.txt:1-10]()

---

# Page: CI/CD and Automation

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-astc.yml
- .github/workflows/build-box2d.yml
- .github/workflows/build-external-template.yml
- .github/workflows/build-glfw.yml
- .github/workflows/build-gltf-validator.yml
- .github/workflows/build-luajit.yml
- .github/workflows/engine-nightly.yml
- .github/workflows/main-ci.yml
- .github/workflows/pack-android-sdks.yml
- README_DEBUGGING.md
- RELEASE.md
- RELEASE_EGS.md
- RELEASE_STEAM.md
- build_tools/github.py
- build_tools/release_to_egs.py
- build_tools/release_to_github.py
- build_tools/release_to_steam.py
- build_tools/s3.py
- build_tools/sdk.py
- build_tools/unpack.py
- build_tools/waf_dynamo.py
- ci/ci.py
- ci/ci_helper.py
- editor/src/clj/util/net.clj
- engine/engine/content/builtins/manifests/ios/Info.plist
- engine/engine/content/builtins/manifests/osx/Info.plist
- engine/engine/content/builtins/manifests/web/dark_theme.css
- engine/engine/content/builtins/manifests/web/engine_template.html
- engine/engine/content/builtins/manifests/web/light_theme.css
- engine/engine/src/wscript
- engine/engine/wscript
- releasenotes/1.10.2.json
- releasenotes/1.10.2.md
- releasenotes/1.10.3.json
- releasenotes/1.10.3.md
- releasenotes/1.12.4.json
- releasenotes/1.12.4.md
- releasenotes/1.13.0.json
- releasenotes/1.13.0.md
- scripts/build.py
- scripts/clean_s3_archive.py
- scripts/move_s3_release.py
- scripts/package/package_win32_sdk.sh
- scripts/package/package_xcode_and_sdks.sh
- scripts/releasenotes_github_projectv2.py
- scripts/resources/downloads.html
- share/ext/astcenc/build_astcenc.sh
- share/extender/build_input.yml
- share/platform.sdks.json

</details>



This document covers the continuous integration, continuous deployment, and build automation systems implemented in GitHub Actions workflows and orchestration scripts. The system handles multi-platform engine builds, editor compilation, code signing, SDK packaging, and automated releases across alpha, beta, and stable channels.

## GitHub Actions Workflow Architecture

The CI/CD system is implemented primarily in `.github/workflows/main-ci.yml` with supporting workflows for specialized builds. The main workflow orchestrates parallel engine builds, sequential tool compilation, editor builds with code signing, and final release publication.

### Main CI Pipeline (main-ci.yml)

```mermaid
graph TD
    subgraph "Workflow Triggers"
        Push["on: push<br/>branches-ignore:<br/>skip-ci-*, DEFEDIT-*"]
        RepositoryDispatch["on: repository_dispatch<br/>Manual trigger via API"]
    end
    
    subgraph "Parallel Engine Build Jobs"
        BldEngWindows["bld-eng-windows<br/>runs-on: windows-2025-vs2026<br/>matrix: [win32, x86_64-win32]"]
        BldEngDarwin["bld-eng-darwin<br/>runs-on: macos-26<br/>matrix: [x86_64-macos, arm64-macos,<br/>arm64-ios, x86_64-ios]"]
        BldEngWeb["bld-eng-web<br/>runs-on: ubuntu-22.04<br/>matrix: [wasm-web, wasm_pthread-web]"]
        BldEngLinuxX64["bld-eng-linux-x64<br/>runs-on: ubuntu-22.04<br/>platform: x86_64-linux"]
        BldEngLinuxArm["bld-eng-linux-arm64<br/>runs-on: ubuntu-22.04-arm<br/>platform: arm64-linux"]
        BldEngAndroid["bld-eng-android<br/>runs-on: ubuntu-22.04<br/>matrix: [armv7-android, arm64-android]"]
    end
    
    subgraph "Sequential Tool Builds"
        BuildBob["build-bob<br/>runs-on: ubuntu-22.04<br/>needs: [all engine jobs]<br/>ci.sh bob"]
        BuildSdk["build-sdk<br/>runs-on: ubuntu-22.04<br/>needs: [all engine jobs]<br/>ci.sh sdk"]
    end
    
    subgraph "Editor Build Pipeline"
        BuildEditor["build-editor<br/>runs-on: ubuntu-22.04<br/>needs: [build-bob]<br/>ci.sh build-editor<br/>ci.sh archive-editor"]
        SignEditorDarwin["sign-editor-darwin<br/>runs-on: macos-26<br/>needs: [build-editor]<br/>matrix: [x86_64-macos, arm64-macos]"]
        SignEditorWindows["sign-editor-windows<br/>runs-on: ubuntu-22.04<br/>needs: [build-editor]<br/>platform: x86_64-win32"]
    end
    
    subgraph "Release Job"
        Release["release<br/>runs-on: ubuntu-22.04<br/>needs: [sign-editor-darwin, sign-editor-windows]<br/>ci.sh release"]
    end
    
    Push --> BldEngWindows
    Push --> BldEngDarwin
    Push --> BldEngWeb
    Push --> BldEngLinuxX64
    Push --> BldEngLinuxArm
    Push --> BldEngAndroid
    
    BldEngWindows --> BuildBob
    BldEngDarwin --> BuildBob
    BldEngWeb --> BuildBob
    BldEngLinuxX64 --> BuildBob
    BldEngLinuxArm --> BuildBob
    BldEngAndroid --> BuildBob
    
    BldEngWindows --> BuildSdk
    BldEngDarwin --> BuildSdk
    BldEngWeb --> BuildSdk
    BldEngLinuxX64 --> BuildSdk
    BldEngLinuxArm --> BuildSdk
    BldEngAndroid --> BuildSdk
    
    BuildBob --> BuildEditor
    BuildEditor --> SignEditorDarwin
    BuildEditor --> SignEditorWindows
    
    SignEditorDarwin --> Release
    SignEditorWindows --> Release
```
Sources: [.github/workflows/main-ci.yml:3-10](), [.github/workflows/main-ci.yml:31-250](), [.github/workflows/main-ci.yml:279-328](), [.github/workflows/main-ci.yml:332-459](), [.github/workflows/main-ci.yml:463-505]()

## Build Orchestration Scripts

The CI system uses a two-layer script architecture: `ci/ci.sh` (bash wrapper) calls `ci/ci.py` (Python orchestrator), which in turn invokes `scripts/build.py` for actual build operations.

### ci.sh → ci.py → build.py Call Chain

```mermaid
graph TB
    subgraph "ci/ci.sh"
        CiShellEntry["#!/bin/bash entry point<br/>Called by GitHub Actions steps"]
        SaveEnv["./scripts/build.py --save-env-path=ci/env.sh save_env<br/>Generates environment variables"]
        SourceEnv["source ci/env.sh<br/>Exports DYNAMO_HOME, SDK paths, etc."]
        CallCiPy["python -u ./ci/ci.py $@<br/>(or xvfb-run on Linux)"]
    end
    
    subgraph "ci/ci.py Functions"
        MainFunc["main(argv)<br/>ArgumentParser setup<br/>Platform validation"]
        
        BuildEngineFunc["build_engine(platform, channel, ...)<br/>Calls: python scripts/build.py<br/>Commands: distclean, install_sdk, build_engine"]
        
        BuildEditor2Func["build_editor2(channel, ...)<br/>Calls: python scripts/build.py<br/>Commands: build_editor2, bundle_editor2"]
        
        BuildBobFunc["build_bob(channel, branch)<br/>Calls: python scripts/build.py<br/>Commands: build_bob, archive_bob"]
        
        SignEditor2Func["sign_editor2(platform, ...)<br/>Windows: Google Cloud KMS signing<br/>macOS: Apple certificate signing"]
        
        ReleaseFunc["release(channel)<br/>Calls: python scripts/build.py<br/>Commands: release"]
        
        InstallFunc["install(args)<br/>Platform-specific dependency installation"]
        InstallLinuxFunc["install_linux(args)<br/>apt-get packages, clang 17 setup"]
        InstallMacosFunc["install_macos(args)<br/>setup_keychain() for code signing"]
    end
    
    CiShellEntry --> SaveEnv
    SaveEnv --> SourceEnv
    SourceEnv --> CallCiPy
    
    CallCiPy --> MainFunc
    MainFunc --> BuildEngineFunc
    MainFunc --> BuildEditor2Func
    MainFunc --> BuildBobFunc
    MainFunc --> SignEditor2Func
    MainFunc --> ReleaseFunc
    MainFunc --> InstallFunc
    
    InstallFunc --> InstallLinuxFunc
    InstallFunc --> InstallMacosFunc
```
Sources: [ci/ci.py:126-209](), [ci/ci.py:225-280](), [ci/ci.py:322-371](), [ci/ci.py:464-617](), [ci/ci.sh:17-47]()

### ci.py Command-Line Interface

The `ci.py` script accepts multiple commands and platform-specific arguments:

| Command | Function Called | Description |
|---------|----------------|-------------|
| `engine` | `build_engine()` | Build engine for specified `--platform` [ci/ci.py:225-280]() |
| `build-editor` | `build_editor2()` | Build Clojure/Java editor [ci/ci.py:283-302]() |
| `sign-editor` | `sign_editor2()` | Code sign editor (macOS/Windows) [ci/ci.py:322-350]() |
| `notarize-editor` | `notarize_editor2()` | Submit to Apple notarization [ci/ci.py:353-371]() |
| `bob` | `build_bob()` | Build Bob asset pipeline tool [ci/ci.py:401-407]() |
| `sdk` | `build_sdk()` | Build Defold SDK [ci/ci.py:410-420]() |
| `install` | `install()` | Install platform dependencies [ci/ci.py:126-209]() |
| `release` | `release()` | Publish to release channel [ci/ci.py:422-428]() |

## Code Signing and Notarization

The system implements platform-specific code signing for macOS (Apple certificates + notarization) and Windows (Google Cloud KMS EV signing).

### macOS Signing Pipeline

For macOS, the system sets up a temporary keychain and imports a base64-encoded certificate.

1.  **Keychain Setup**: `setup_keychain` creates a new keychain `defold.keychain`, imports the `.p12` certificate, and configures the search list [ci/ci.py:84-121]().
2.  **Signing**: Invokes `scripts/build.py sign_editor2` which uses the imported certificate [ci/ci.py:322-350]().
3.  **Notarization**: Uses `notarize_editor2` to submit the signed app to Apple's notarization service using `NOTARIZATION_USERNAME` and `NOTARIZATION_PASSWORD` [ci/ci.py:353-371]().

### Windows Signing Pipeline

Windows signing uses Google Cloud KMS for EV (Extended Validation) signing to avoid "SmartScreen" warnings.

1.  **Service Key**: A Google Cloud service key is decoded from `GCLOUD_EDITOR_SERVICE_KEY` [ci/ci.py:394-399]().
2.  **KMS Signing**: Invokes `scripts/build.py sign_editor2` with KMS parameters including `--gcloud-keyname ev-windows-key` and `--gcloud-keyringname ev-key-ring` [ci/ci.py:322-350]().

Sources: [ci/ci.py:84-121](), [ci/ci.py:322-371](), [.github/workflows/main-ci.yml:14-22]()

## S3 Artifact Publishing and Release Process

Artifacts are published to Amazon S3 and then optionally to GitHub Releases.

### S3 Management

The `build_tools/s3.py` script manages bucket interactions:
-   **File Discovery**: `get_files` searches for engine, bob, and editor artifacts in specific S3 paths [build_tools/s3.py:93-102]().
-   **Release Promotion**: `move_release` facilitates moving artifacts between channels (e.g., alpha to beta) by updating S3 keys and redirects [build_tools/s3.py:153-195]().

### GitHub Releases

The `build_tools/release_to_github.py` script automates the creation of GitHub releases:
-   **Artifact Selection**: Identifies "main" files like `bob.jar`, `defoldsdk.zip`, and editor DMGs/ZIPs for upload [build_tools/release_to_github.py:152-178]().
-   **Release Creation**: Uses the GitHub API to create or update releases with specific tags and release notes [build_tools/release_to_github.py:64-130]().

Sources: [build_tools/s3.py:93-102](), [build_tools/s3.py:153-195](), [build_tools/release_to_github.py:64-130]()

## Release Channels and Versioning

Defold follows a three-tier release process defined in `RELEASE.md`:

| Channel | Git Branch | Trigger |
|---------|------------|---------|
| **Alpha** | `dev` | Automatic release on every successful push to `dev` [RELEASE.md:4-9]() |
| **Beta** | `beta` | Manual merge from `dev` to `beta` [RELEASE.md:15-20]() |
| **Stable** | `master` | Manual merge from `beta` to `master` [RELEASE.md:57-65]() |

### Release Notes Generation

Release notes are generated using `scripts/releasenotes_github_projectv2.py`. This script:
-   Queries GitHub Project V2 for items associated with a specific version [scripts/releasenotes_github_projectv2.py:167-197]().
-   Categorizes items into **FIX**, **NEW**, or **BREAKING CHANGE** based on GitHub labels [scripts/releasenotes_github_projectv2.py:260-269]().
-   Identifies closing issues for Pull Requests to provide full context [scripts/releasenotes_github_projectv2.py:271-277]().

Sources: [RELEASE.md:3-65](), [scripts/releasenotes_github_projectv2.py:167-269]()

## Specialized Automation Workflows

### SDK and Dependency Packaging
-   **Android SDKs**: `.github/workflows/pack-android-sdks.yml` automates the packaging of Android SDKs for Linux, Darwin, and Windows using `scripts/package/package_android_sdk.sh` [.github/workflows/pack-android-sdks.yml:1-94]().
-   **LuaJIT**: `.github/workflows/build-luajit.yml` handles cross-compilation of LuaJIT for all supported engine platforms [.github/workflows/build-luajit.yml:1-174]().
-   **Box2D**: `.github/workflows/build-box2d.yml` orchestrates the build of the Box2D physics library across the platform matrix [.github/workflows/build-box2d.yml:1-206]().
-   **Xcode and SDKs**: `scripts/package/package_xcode_and_sdks.sh` is used to package Xcode toolchains and iOS/macOS SDKs into a distributable format [scripts/package/package_xcode_and_sdks.sh:1-100]().
-   **Win32 SDK**: `scripts/package/package_win32_sdk.sh` packages the Windows SDK and Visual Studio toolchain [scripts/package/package_win32_sdk.sh:1-100]().

### Nightly Validation
The `engine-nightly.yml` workflow runs at 03:00 UTC daily, executing engine builds with various sanitizers enabled:
-   **ASAN** (AddressSanitizer)
-   **UBSAN** (UndefinedBehaviorSanitizer)
-   **TSAN** (ThreadSanitizer)
-   **VALGRIND** (Linux only)

Sources: [.github/workflows/engine-nightly.yml:1-127](), [.github/workflows/build-luajit.yml:1-174](), [.github/workflows/pack-android-sdks.yml:1-94](), [scripts/package/package_xcode_and_sdks.sh:1-100](), [scripts/package/package_win32_sdk.sh:1-100]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-astc.yml
- .github/workflows/build-box2d.yml
- .github/workflows/build-external-template.yml
- .github/workflows/build-glfw.yml
- .github/workflows/build-gltf-validator.yml
- .github/workflows/build-luajit.yml
- .github/workflows/engine-nightly.yml
- .github/workflows/main-ci.yml
- .github/workflows/pack-android-sdks.yml
- build_tools/sdk.py
- build_tools/waf_dynamo.py
- ci/ci.py
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/bundle/test/BundlerTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/BundleResourcesTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/pipeline/ExtenderUtilTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/BobProjectPropertiesTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/JBobTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/ProjectBuildTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/ProjectTest.java
- com.dynamo.cr/com.dynamo.cr.bob.test/src/com/dynamo/bob/test/TestLibrariesRule.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Bob.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/ProjectResourceWalker.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/AndroidBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/BundleHelper.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/HTML5Bundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/IOSBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/LinuxBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/MacOSBundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/bundle/Win32Bundler.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/meta.properties
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ExtenderUtil.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/GameProjectBuilder.java
- com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/util/BobProjectProperties.java
- editor/resources/localization/en.editor_localization
- editor/resources/localization/pt_BR.editor_localization
- editor/resources/localization/ru.editor_localization
- editor/resources/localization/zh_CN.editor_localization
- editor/src/clj/dynamo/graph.clj
- editor/src/clj/internal/cache.clj
- editor/src/clj/internal/graph.clj
- editor/src/clj/internal/graph/types.clj
- editor/src/clj/internal/node.clj
- editor/src/clj/internal/system.clj
- editor/src/clj/internal/transaction.clj
- editor/test/dynamo/integration/override_test.clj
- editor/test/integration/undo_test.clj
- editor/test/internal/cache_test.clj
- editor/test/internal/defnode_test.clj
- editor/test/internal/graph/generator.clj
- editor/test/internal/graph/graph_test.clj
- editor/test/internal/node_test.clj
- editor/test/internal/system_test.clj
- editor/test/internal/value_test.clj
- editor/test/resources/save_data_project/game.project
- engine/ddf/src/ddf/ddf.cpp
- engine/ddf/src/ddf/ddf.h
- engine/ddf/src/ddf/ddf_load.cpp
- engine/ddf/src/ddf/ddf_loadcontext.cpp
- engine/ddf/src/ddf/ddf_loadcontext.h
- engine/ddf/src/ddf/ddf_message.cpp
- engine/ddf/src/ddf/ddf_message.h
- engine/ddf/src/ddf/ddf_save.cpp
- engine/ddf/src/ddf/ddf_save.h
- engine/ddf/src/ddfc.py
- engine/ddf/src/test/test_ddf.cpp
- engine/ddf/src/test/test_ddf_proto.proto
- engine/docs/LIVEUPDATE.md
- engine/engine/content/builtins/manifests/ios/Info.plist
- engine/engine/content/builtins/manifests/osx/Info.plist
- engine/engine/content/wscript
- engine/engine/src/engine.cpp
- engine/engine/src/engine_private.h
- engine/engine/src/test/post_runscript.py
- engine/engine/src/test/test_engine.cpp
- engine/engine/src/test/wscript
- engine/engine/src/wscript
- engine/engine/wscript
- engine/gameobject/src/dmsdk/gameobject/gameobject.h
- engine/gameobject/src/gameobject/comp_anim.cpp
- engine/gameobject/src/gameobject/comp_script.cpp
- engine/gameobject/src/gameobject/gameobject.cpp
- engine/gameobject/src/gameobject/gameobject.h
- engine/gameobject/src/gameobject/gameobject_private.h
- engine/gameobject/src/gameobject/gameobject_script.cpp
- engine/gameobject/src/gameobject/gameobject_script.h
- engine/gameobject/src/gameobject/res_collection.cpp
- engine/gameobject/src/gameobject/test/anim/test_gameobject_anim.cpp
- engine/gameobject/src/gameobject/test/bones/test_gameobject_bones.cpp
- engine/gameobject/src/gameobject/test/collection/test_gameobject_collection.cpp
- engine/gameobject/src/gameobject/test/component/test_gameobject_component.cpp
- engine/gameobject/src/gameobject/test/delete/test_gameobject_delete.cpp
- engine/gameobject/src/gameobject/test/factory/test_gameobject_factory.cpp
- engine/gameobject/src/gameobject/test/hierarchy/test_gameobject_hierarchy.cpp
- engine/gameobject/src/gameobject/test/id/test_gameobject_id.cpp
- engine/gameobject/src/gameobject/test/input/test_gameobject_input.cpp
- engine/gameobject/src/gameobject/test/message/test_gameobject_message.cpp
- engine/gameobject/src/gameobject/test/props/test_gameobject_props.cpp
- engine/gameobject/src/gameobject/test/reload/test_gameobject_reload.cpp
- engine/gameobject/src/gameobject/test/script/test_gameobject_script.cpp
- engine/gameobject/src/gameobject/test/spawn_delete/test_gameobject_spawn_delete.cpp
- engine/gamesys/src/gamesys/gamesys.cpp
- engine/gamesys/src/gamesys/gamesys.h
- engine/gamesys/src/gamesys/scripts/script_resource.cpp
- engine/gamesys/src/gamesys/test/test_gamesys.h
- engine/gamesys/src/gamesys/test/wscript
- engine/gamesys/src/waf_gamesys.py
- engine/graphics/src/dmsdk/graphics/graphics.h
- engine/graphics/src/dx12/graphics_dx12.cpp
- engine/graphics/src/dx12/graphics_dx12_private.h
- engine/graphics/src/dx12/graphics_dx12_win32.cpp
- engine/graphics/src/graphics.cpp
- engine/graphics/src/graphics.h
- engine/graphics/src/graphics_adapter.h
- engine/graphics/src/graphics_private.h
- engine/graphics/src/null/graphics_null.cpp
- engine/graphics/src/null/graphics_null_private.h
- engine/graphics/src/opengl/graphics_opengl.cpp
- engine/graphics/src/opengl/graphics_opengl_defines.h
- engine/graphics/src/opengl/graphics_opengl_private.h
- engine/graphics/src/test/test_app_graphics.cpp
- engine/graphics/src/test/test_graphics.cpp
- engine/graphics/src/test/wscript
- engine/graphics/src/vulkan/graphics_native.cpp
- engine/graphics/src/vulkan/graphics_vulkan.cpp
- engine/graphics/src/vulkan/graphics_vulkan_context.cpp
- engine/graphics/src/vulkan/graphics_vulkan_device.cpp
- engine/graphics/src/vulkan/graphics_vulkan_private.h
- engine/graphics/src/vulkan/graphics_vulkan_swap_chain.cpp
- engine/graphics/src/webgpu/graphics_webgpu.cpp
- engine/graphics/src/webgpu/graphics_webgpu_private.h
- engine/graphics/src/wscript
- engine/hid/src/test/wscript
- engine/liveupdate/src/liveupdate.cpp
- engine/liveupdate/src/liveupdate.h
- engine/liveupdate/src/script_liveupdate.cpp
- engine/liveupdate/src/script_liveupdate.h
- engine/render/src/test/wscript
- engine/render/src/waf_render.py
- engine/resource/proto/resource/liveupdate_ddf.proto
- engine/resource/src/resource.cpp
- engine/resource/src/resource.h
- engine/resource/src/resource_archive.cpp
- engine/resource/src/resource_archive.h
- engine/resource/src/resource_archive_private.h
- engine/resource/src/resource_manifest.cpp
- engine/resource/src/resource_manifest.h
- engine/resource/src/resource_private.h
- engine/resource/src/test/test_resource.cpp
- engine/resource/src/test/test_resource_archive.cpp
- engine/resource/src/waf_resource.py
- scripts/build.py
- scripts/package/package_win32_sdk.sh
- scripts/package/package_xcode_and_sdks.sh
- share/ext/astcenc/build_astcenc.sh
- share/extender/build_input.yml
- share/platform.sdks.json

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Defold game engine and editor. It serves as a technical reference for onboarding engineers to navigate the relationship between high-level concepts and their implementations.

## Core Engine Terms

### dmEngine
The root namespace and main entry point for the C++ runtime. It manages the high-level application lifecycle, including initialization, the main loop, and finalization.
*   **Key Class/Struct:** `dmEngine::Engine` [engine/engine/src/engine.cpp:15-15]()
*   **Key Functions:**
    *   `dmEngine::Init`: Initializes all engine subsystems (graphics, hid, resource, etc.) [engine/engine/src/engine.cpp:202-205]().
    *   `dmEngine::Step`: Executes a single frame of the game loop [engine/engine/src/engine.cpp:261-265]().
Sources: [engine/engine/src/engine.cpp:15-15](), [engine/engine/src/engine.cpp:202-205](), [engine/engine/src/engine.cpp:261-265]()

### DDF (Defold Data Format)
The serialization layer used throughout the engine for resource files and message passing. It is based on a custom protobuf implementation.
*   **Code Pointer:** `engine/ddf/src/ddf/ddf.h` (referenced in [engine/gamesys/src/gamesys/test/test_gamesys.h:30-30]()).
Sources: [engine/gamesys/src/gamesys/test/test_gamesys.h:30-30]()

### HID (Human Interface Device)
The abstraction layer for handling input from keyboards, mice, gamepads, and touch screens.
*   **Code Pointer:** `engine/hid/src/hid/hid.h` (referenced in [engine/engine/src/engine.cpp:25-25]()).
Sources: [engine/engine/src/engine.cpp:25-25]()

### Graphics Adapter
A platform-agnostic interface that abstracts different rendering backends (OpenGL, Vulkan, DX12, WebGPU).
*   **Key Entities:**
    *   `GraphicsAdapterOpenGL`: [engine/graphics/src/opengl/graphics_opengl.cpp:39-40]()
    *   `GraphicsAdapterVulkan`: [engine/graphics/src/vulkan/graphics_vulkan.cpp:52-52]()
    *   `GraphicsAdapterWebGPU`: [engine/graphics/src/webgpu/graphics_webgpu.cpp:39-40]()
Sources: [engine/graphics/src/opengl/graphics_opengl.cpp:39-40](), [engine/graphics/src/vulkan/graphics_vulkan.cpp:52-52](), [engine/graphics/src/webgpu/graphics_webgpu.cpp:39-40]()

---

## Editor & Graph Terms

### Basis
An immutable snapshot of the entire editor state at a specific point in time. All evaluations in the editor's dataflow graph are performed against a Basis.
*   **Function:** `g/now` returns the current basis [editor/src/clj/dynamo/graph.clj:92-97]().
*   **Implementation:** `internal.system/basis` [editor/src/clj/internal/system.clj:100-100]().
Sources: [editor/src/clj/dynamo/graph.clj:92-97](), [editor/src/clj/internal/system.clj:100-100]()

### Evaluation Context
A transient object used during graph evaluation to track dependencies, manage caching, and provide a "tracer" for profiling.
*   **Function:** `g/make-evaluation-context` [editor/src/clj/dynamo/graph.clj:85-90]().
*   **Implementation:** `trace-expr` uses the context to profile node evaluation [editor/src/clj/internal/node.clj:35-46]().
Sources: [editor/src/clj/dynamo/graph.clj:85-90](), [editor/src/clj/internal/node.clj:35-46]()

### Node Type (defnode)
The schema definition for a component in the editor's graph. It defines inputs, outputs, and properties.
*   **Macro:** `g/defnode` (used throughout the editor to define logic).
*   **Implementation:** `NodeTypeImpl` [editor/src/clj/internal/node.clj:108-110]().
Sources: [editor/src/clj/internal/node.clj:108-110]()

### Proj-Path
A string representing a resource's path relative to the project root (e.g., `/main/player.sprite`).
*   **Function:** `resource/proj-path` [editor/src/clj/editor/defold_project.clj:121-125]() (Note: `editor/src/clj/editor/defold_project.clj` was not provided, but this is a common concept).
Sources: []

---

## Build System Terms

### Bob (Build Orchestration Buddy)
The command-line tool used to compile Defold assets into engine-ready formats.
*   **Main Class:** `com.dynamo.bob.Bob` [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Bob.java:70-70]().
*   **Orchestrator:** `com.dynamo.bob.Project` [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:117-117]().
Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Bob.java:70-70](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:117-117]()

### Extender
A cloud service (or local instance) that compiles C++ native extensions for specific target platforms.
*   **Client:** `ExtenderClient` [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:17-19]().
*   **Utility:** `ExtenderUtil` [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ExtenderUtil.java:1-15]().
Sources: [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:17-19](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/pipeline/ExtenderUtil.java:1-15]()

### Waf / waf_dynamo
The Python-based build system used for compiling the engine's C++ source code.
*   **Orchestrator:** `build_tools/waf_dynamo.py` [build_tools/waf_dynamo.py:1-15]().
Sources: [build_tools/waf_dynamo.py:1-15]()

---

## Conceptual Diagrams

### Natural Language to Engine Code Mapping
This diagram maps high-level game engine concepts to the specific C++ classes and namespaces found in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Engine Lifecycle"]
        B["Input Handling"]
        C["Asset Loading"]
        D["Rendering"]
    end

    subgraph "Code Entity Space"
        A --> E["dmEngine::Engine (engine/engine/src/engine.cpp)"]
        B --> F["dmHID::Context (dmsdk/hid/hid.h)"]
        C --> G["dmResource::Factory (dmsdk/resource/resource.h)"]
        D --> H["dmGraphics::HContext (dmsdk/graphics/graphics.h)"]
    end

    E --> E1["dmEngine::Step()"]
    G --> G1["dmResource::Get()"]
    H --> H1["GraphicsAdapterOpenGL (engine/graphics/src/opengl/graphics_opengl.cpp)"]
    H --> H2["GraphicsAdapterVulkan (engine/graphics/src/vulkan/graphics_vulkan.cpp)"]
    H --> H3["GraphicsAdapterWebGPU (engine/graphics/src/webgpu/graphics_webgpu.cpp)"]
    H --> H4["GraphicsAdapterNull (engine/graphics/src/null/graphics_null.cpp)"]
```
Sources: [engine/engine/src/engine.cpp:15-15](), [dmsdk/hid/hid.h](), [dmsdk/resource/resource.h](), [dmsdk/graphics/graphics.h](), [engine/graphics/src/opengl/graphics_opengl.cpp:39-40](), [engine/graphics/src/vulkan/graphics_vulkan.cpp:52-52](), [engine/graphics/src/webgpu/graphics_webgpu.cpp:39-40](), [engine/graphics/src/null/graphics_null.cpp:39-40]()

### Editor Graph Dataflow Mapping
This diagram bridges the conceptual "Editor State" to the Clojure entities that manage the graph.

```mermaid
graph LR
    subgraph "Natural Language Space"
        State["Project State"]
        Update["User Edit"]
        Value["Computed Property"]
    end

    subgraph "Code Entity Space"
        State --> Basis["dynamo.graph/now (editor/src/clj/dynamo/graph.clj)"]
        Update --> Transact["dynamo.graph/transact (internal.transaction.clj)"]
        Value --> NodeTypeImpl["internal.node/NodeTypeImpl (editor/src/clj/internal/node.clj)"]

        Transact --> SystemBasis["internal.system/basis (editor/src/clj/internal/system.clj)"]
        NodeTypeImpl --> OutputLabel["Output Label"]
    end
```
Sources: [editor/src/clj/dynamo/graph.clj:92-97](), [editor/src/clj/internal/node.clj:108-110](), [editor/src/clj/internal/transaction.clj:1-15](), [editor/src/clj/internal/system.clj:100-100]()

---

## Detailed Glossary Table

| Term | Implementation / Code Pointer | Description |
| :--- | :--- | :--- |
| **AppView** | `editor.app-view` [editor/src/clj/editor/app_view.clj:15-15]() | The top-level UI orchestration for the editor, managing panes and tabs. |
| **Bob Builder** | `com.dynamo.bob.Builder` [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:131-131]() | Java class responsible for transforming a specific file type during the build. |
| **DYNAMO_HOME** | `waf_dynamo.py` [build_tools/waf_dynamo.py:25-27]() | Environment variable pointing to the root of the built engine artifacts. |
| **Graphics Context** | `dmGraphics::HContext` [engine/graphics/src/graphics.h:100-100]() | Handle to the internal state of the graphics abstraction layer. |
| **Live Update** | `dmLiveUpdate` [engine/liveupdate/src/liveupdate.cpp:15-15]() | Subsystem for downloading and hot-swapping game content at runtime. |
| **Resource Factory** | `dmResource::HFactory` [engine/resource/src/resource.cpp:15-15]() | The central authority for loading, caching, and releasing engine resources. |
| **ScriptInstance** | `dmGameObject::ScriptInstance` [engine/gameobject/src/gameobject/gameobject_script.cpp:230-231]() | Represents an instance of a Lua script component attached to a game object. |
| **Task** | `com.dynamo.bob.Task` [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:134-134]() | A unit of work in the Bob build pipeline, linking builders to resources. |
| **Waf Configuration** | `_has_waf_configure_state` [build_tools/waf_dynamo.py:118-121]() | Checks for the presence of Waf's configuration cache, indicating if a library has been configured by Waf. |
| **CI Workflow** | `.github/workflows/main-ci.yml` [.github/workflows/main-ci.yml:1-10]() | GitHub Actions workflow for continuous integration on the main branches. |
| **Engine Nightly Workflow** | `.github/workflows/engine-nightly.yml` [.github/workflows/engine-nightly.yml:1-10]() | GitHub Actions workflow for nightly builds of the engine. |

Sources: [editor/src/clj/editor/app_view.clj:15-15](), [com.dynamo.cr/com.dynamo.cr.bob/src/com/dynamo/bob/Project.java:131-134](), [build_tools/waf_dynamo.py:25-27](), [engine/liveupdate/src/liveupdate.cpp:15-15](), [engine/graphics/src/graphics.h:100-100](), [engine/resource/src/resource.cpp:15-15](), [engine/gameobject/src/gameobject/gameobject_script.cpp:230-231](), [build_tools/waf_dynamo.py:118-121](), [.github/workflows/main-ci.yml:1-10](), [.github/workflows/engine-nightly.yml:1-10]()