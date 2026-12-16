<!-- source: DeepWiki mcp.deepwiki.com · repo defold/defold · page 5 Build System · fetched 2026-11-12 -->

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

