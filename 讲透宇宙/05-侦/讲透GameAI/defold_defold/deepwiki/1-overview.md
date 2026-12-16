<!-- source: DeepWiki mcp.deepwiki.com · repo defold/defold · page 1 Overview · fetched 2026-11-12 -->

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

