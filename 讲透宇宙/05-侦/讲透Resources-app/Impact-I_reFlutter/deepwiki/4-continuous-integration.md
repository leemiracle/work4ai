<!-- source: DeepWiki mcp.deepwiki.com · repo Impact-I/reFlutter · page 4 Continuous Integration · fetched 2026-11-16 -->

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)

</details>



This page documents the automated build system used in reFlutter to compile modified Flutter engines. The system ensures that patched binaries for multiple platforms (Android, iOS) and architectures (arm64, armv7, x64) are consistently produced and distributed.

## Purpose and Overview

The CI system provides a reproducible environment for applying reFlutter's custom patches to the Google Flutter engine source code. It handles the complex dependency management required by the Chromium `depot_tools` and `gclient` workflow.

The automation is split into two primary environments:
1.  **GitHub Actions**: Orchestrates the high-level build and release process, specifically handling macOS runners required for iOS framework compilation. For details, see [GitHub Actions Workflow](#4.1).
2.  **Docker**: Provides a Linux-based (Ubuntu 22.04) containerized environment for building Android engines, ensuring toolchain consistency across different developer machines. For details, see [Docker-based Building](#4.2).

### System Entity Mapping
The following diagram bridges the high-level CI concepts to the specific files and commands used in the codebase.

```mermaid
graph LD
    subgraph "CI Orchestration"
        GH_WORKFLOW[".github/workflows/main.yml"]
        DOCKERFILE["Dockerfile"]
    end

    subgraph "Core Logic"
        REFL_CLI["reflutter -b <HASH>"]
        DEPOT["depot_tools / gclient"]
        NINJA["ninja / gn"]
    end

    subgraph "Artifacts"
        SO_FILE["libflutter.so (Android)"]
        FRAMEWORK["Flutter.framework (iOS)"]
    end

    GH_WORKFLOW -- "invokes" --> REFL_CLI
    DOCKERFILE -- "installs" --> DEPOT
    REFL_CLI -- "modifies" --> ENGINE_SRC["Engine Source"]
    ENGINE_SRC -- "compiled by" --> NINJA
    NINJA -- "produces" --> SO_FILE
    NINJA -- "produces" --> FRAMEWORK
```
*Diagram: Relationship between CI configuration and build tools.*

Sources: [.github/workflows/main.yml:1-130](), [Dockerfile:1-28]()

## GitHub Actions Workflow

The primary CI pipeline is defined in `.github/workflows/main.yml`. It uses `macos-14-large` runners to support both Android and iOS engine builds. The workflow is triggered on pull requests to any branch [.github/workflows/main.yml:3-10]().

The workflow manages two distinct build strategies:
*   **Build-v2**: Standard engine patching for traffic interception [.github/workflows/main.yml:9-69]().
*   **Build-v3**: Enhanced patching including the "patch-dump" (`-p`) feature for extracting class information and function offsets [.github/workflows/main.yml:70-130]().

Both jobs utilize the `SNAPSHOT_HASH` file to determine the target Flutter version and use `softprops/action-gh-release` to upload the resulting `.so` and `Flutter` binaries to GitHub Releases [.github/workflows/main.yml:18-21, 57-68]().

For details, see [GitHub Actions Workflow](#4.1).

Sources: [.github/workflows/main.yml:9-130]()

## Docker-based Building

For Android-specific builds, reFlutter provides a `Dockerfile` based on `ubuntu:22.04`. This environment encapsulates all necessary Linux dependencies, including `python3`, `openjdk`, and `depot_tools` [Dockerfile:1, 21]().

The Docker build process is highly parameterized via `ARG` and `ENV` variables:
*   `HASH_PATCH`: The snapshot hash used to identify the engine version [Dockerfile:3]().
*   `COMMIT`: The specific git commit of the Flutter engine to sync [Dockerfile:4]().
*   `arm64/arm/x64`: Boolean flags to toggle specific architecture builds [Dockerfile:5-7]().

The container's `ENTRYPOINT` automates the entire lifecycle: cloning the engine, applying `reflutter -b` patches, running `gclient sync`, and executing `ninja` for the selected ABIs [Dockerfile:24]().

For details, see [Docker-based Building](#4.2).

Sources: [Dockerfile:1-28]()

## Build Lifecycle Integration

The CI system bridges the "Natural Language" requirement of "building an engine" to the "Code Entity" space of specific build commands and targets.

| Phase | Code Entity / Command | Description |
| :--- | :--- | :--- |
| **Setup** | `git clone .../depot_tools.git` | Fetches Chromium build tools [.github/workflows/main.yml:27]() |
| **Sync** | `gclient sync` | Downloads engine dependencies based on `DEPS` file [Dockerfile:24]() |
| **Patch** | `reflutter -b <HASH> -p` | Applies reFlutter modifications to engine C++ source [.github/workflows/main.yml:98]() |
| **Configure** | `gn --no-goma --android-cpu=arm64` | Generates Ninja build files for specific architectures [.github/workflows/main.yml:49]() |
| **Compile** | `ninja -C out/android_release_arm64` | Executes the high-speed C++ compilation [Dockerfile:24]() |

Sources: [.github/workflows/main.yml:27-112](), [Dockerfile:24]()

---

