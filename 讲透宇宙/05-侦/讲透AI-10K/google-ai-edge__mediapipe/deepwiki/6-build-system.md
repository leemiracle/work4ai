<!-- source: DeepWiki mcp.deepwiki.com · repo google-ai-edge/mediapipe · page 6 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [Dockerfile](Dockerfile)
- [WORKSPACE](WORKSPACE)
- [docs/getting_started/install.md](docs/getting_started/install.md)
- [mediapipe/examples/desktop/hello_world/BUILD](mediapipe/examples/desktop/hello_world/BUILD)
- [third_party/com_github_glog_glog.diff](third_party/com_github_glog_glog.diff)
- [third_party/com_github_glog_glog_windows_patch.diff](third_party/com_github_glog_glog_windows_patch.diff)
- [third_party/curl.BUILD](third_party/curl.BUILD)
- [third_party/nlohmann.BUILD](third_party/nlohmann.BUILD)
- [third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff](third_party/org_tensorflow_combine_cc_tests_link_extra_lib.diff)
- [third_party/org_tensorflow_compatibility_fixes.diff](third_party/org_tensorflow_compatibility_fixes.diff)
- [third_party/tensorflow_text_remove_tf_deps.diff](third_party/tensorflow_text_remove_tf_deps.diff)
- [third_party/tensorflow_text_stub_pywrap.diff](third_party/tensorflow_text_stub_pywrap.diff)

</details>



This page documents the MediaPipe build system, which is centered around Bazel. It explains how to configure and use the build system for various platforms (Android, iOS, Linux, macOS, Windows), how to manage external dependencies, and how to customize builds.

For information about the overall framework architecture and components, see [MediaPipe Overview](#1). For detailed guidance on customizing builds for specific platforms, see [Building for Different Platforms](#6.3).

## Build System Architecture

MediaPipe’s build system relies on Bazel with extensive platform-specific configurations and Starlark macros. Core build files include the `WORKSPACE` file that declares external dependencies [WORKSPACE:1-172](), `.bazelrc` for build flag configurations across platforms [.bazelrc:1-135](), `BUILD` files defining individual targets [mediapipe/examples/desktop/hello_world/BUILD:21-32](), and Starlark macro tooling for protobuf and cross-platform compilation.

```mermaid
graph TD
    subgraph "Core_Build_Files"
        WORKSPACE["WORKSPACE<br>(External Dependencies)"]
        BAZELRC[".bazelrc<br>(Build Configurations)"]
        BUILD_FILES["BUILD<br>(Build Targets)"]
        PROTO_TOOL["mediapipe_proto.bzl<br>(Proto Macros)"]
    end
    
    BAZEL["Bazel Build System"]
    
    subgraph "Platform_Builds"
        ANDROID["Android Build (--config=android)"]
        IOS["iOS Build (--config=ios)"]
        LINUX["Linux Build (--config=linux)"]
        MACOS["macOS Build (--config=macos)"]
        WINDOWS["Windows Build (--config=windows)"]
    end
    
    WORKSPACE --> BAZEL
    BAZELRC --> BAZEL
    BUILD_FILES --> BAZEL
    PROTO_TOOL --> BAZEL
    
    BAZEL --> ANDROID
    BAZEL --> IOS
    BAZEL --> LINUX
    BAZEL --> MACOS
    BAZEL --> WINDOWS
```

Sources: [WORKSPACE:1-172](), [.bazelrc:1-135](), [mediapipe/examples/desktop/hello_world/BUILD:21-32]()

## Bazel Configuration Overview

MediaPipe uses Bazel as its primary build automation tool. The key configuration components include:

- **WORKSPACE file:** Declares external dependency repositories with pinned versions and patches, defining libraries such as TensorFlow (`@org_tensorflow`), OpenCV, Abseil, Protobuf (`@com_google_protobuf`), and Glog [WORKSPACE:1-172]().

- **BUILD files:** Positioned throughout the source tree (e.g., [mediapipe/examples/desktop/hello_world/BUILD:21-32]()), these declare targets for libraries, binaries, tests, and proto generation.

- **.bazelrc:** Configures build flags, including platform-specific C++ standards (`-std=c++20`), compiler/linker options, and target architecture settings [.bazelrc:25-47]().

- **Starlark Tooling:** Custom macros automate generating multi-platform protobuf targets (C++, Java, Python, Objective-C) from `.proto` files.

MediaPipe specifies its Bazel version requirement in the `.bazelversion` file [.bazelversion:1](). 

For an exhaustive exploration of Bazel workspace configuration, platform flags, and build macros, see the child page [Bazel Configuration](#6.1).

Sources: [WORKSPACE:1-172](), [.bazelrc:25-47](), [.bazelversion:1](), [mediapipe/examples/desktop/hello_world/BUILD:21-32]()

## External Dependencies Management

External dependencies are retrieved and managed via Bazel’s `http_archive` and similar repository rules declared in the `WORKSPACE` file [WORKSPACE:1-172](). MediaPipe integrates curated external packages and applies patches where necessary using patch files located in `third_party/` [third_party/com_github_glog_glog.diff:1-41](), [third_party/org_tensorflow_compatibility_fixes.diff:1-68]().

```mermaid
graph TD
    WORKSPACE_FILE["WORKSPACE"]
    PATCH_FILES["third_party/*.diff"]
    BUILD_OVERRIDES["third_party/*.BUILD"]

    PROTO_LIB["@com_google_protobuf"]
    ABSL_LIB["@com_google_absl"]
    GLOG_LIB["@com_github_glog_glog"]
    TF_LIB["@org_tensorflow"]

    WORKSPACE_FILE --"loads & pins"--> PROTO_LIB
    WORKSPACE_FILE --"loads & pins"--> ABSL_LIB
    WORKSPACE_FILE --"loads & patches"--> GLOG_LIB
    PATCH_FILES --"apply patches to"--> GLOG_LIB
    PATCH_FILES --"apply patches to"--> TF_LIB
    BUILD_OVERRIDES --"custom build rules for"--> GLOG_LIB
```

Managing dependency patching, hermetic Python environments, WebAssembly libraries, and model assets are detailed in the child page [External Dependencies](#6.2).

Sources: [WORKSPACE:1-172](), [third_party/com_github_glog_glog.diff:1-41](), [third_party/org_tensorflow_compatibility_fixes.diff:1-68]()

## Platform Build Configurations

MediaPipe supports multiple platforms via platform-specific build configurations defined in `.bazelrc` [.bazelrc:1-135](). These profiles set compiler flags, toolchains, CPU architectures, and link options.

| Platform  | Bazel Flag           | Key Settings                                       |
|-----------|---------------------|----------------------------------------------------|
| Linux     | `--config=linux`     | C++20 standard, disables warnings (`-w`), disables AVX512 AMX [.bazelrc:29-32]() |
| Windows   | `--config=windows`   | MSVC C++20, suppress warnings, define `_USE_MATH_DEFINES` [.bazelrc:35-39]() |
| macOS     | `--config=macos`     | C++20, Apple platform type set to macOS, disables AVX512 AMX [.bazelrc:43-46]() |
| Android   | `--config=android`   | Android NDK crosstool, link options for Android system libs [.bazelrc:62-68]() |
| iOS       | `--config=ios`       | Apple platform type iOS, compiler opt `-fno-aligned-allocation` [.bazelrc:83-84]() |

MediaPipe also supports multi-architecture variants, e.g., `android_arm64`, `ios_arm64`, and `darwin_arm64`, configured with specific CPU and platform flags [.bazelrc:77-80, 100-103, 124-127]().

For full `.bazelrc` details and how platform variants are defined, see [Bazel Configuration](#6.1).

Sources: [.bazelrc:25-127]()

## Building for Different Platforms

### Docker-based Build Environment

To ensure consistent builds across Linux systems, MediaPipe provides a Dockerfile based on Ubuntu 22.04 [Dockerfile:15-15](). It installs Bazel, Clang 16, OpenCV libraries, Python 3 packages, and other dependencies required to build MediaPipe from source in a hermetic environment [Dockerfile:24-78]().

### Local Build Examples and Platforms

- **Desktop (Linux/macOS/Windows CPU-only):**  
  Example build command:
  ```bash
  bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1 mediapipe/examples/desktop/hello_world:hello_world
  ```
- **Android:**  
  Example build command:
  ```bash
  bazel build -c opt --config=android_arm64 mediapipe/examples/android/...
  ```
  These utilize `.bazelrc` platform flags and Android-specific NDK toolchains [.bazelrc:77-80]().

For comprehensive instructions about building and packaging for Android (AAR), iOS frameworks, web (WASM/WebGPU), and Docker usage, see the child page [Building for Different Platforms](#6.3).

Sources: [Dockerfile:15-78](), [.bazelrc:77-80](), [mediapipe/examples/desktop/hello_world/BUILD:21-32]()

---

*This page is a parent overview to detailed subpages on MediaPipe’s build system.*  

Sources:  
[WORKSPACE](), [.bazelrc](), [Dockerfile](), [.bazelversion](), [mediapipe/examples/desktop/hello_world/BUILD](), [third_party/com_github_glog_glog.diff](), [third_party/org_tensorflow_compatibility_fixes.diff]()

---

