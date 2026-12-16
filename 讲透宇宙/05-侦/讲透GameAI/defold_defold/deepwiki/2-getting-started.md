<!-- source: DeepWiki mcp.deepwiki.com · repo defold/defold · page 2 Getting Started · fetched 2026-11-12 -->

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

