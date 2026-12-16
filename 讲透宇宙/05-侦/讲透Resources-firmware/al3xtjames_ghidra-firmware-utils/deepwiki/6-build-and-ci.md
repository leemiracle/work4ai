<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 6 Build and CI · fetched 2026-11-16 -->

# Build and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [LICENSE.txt](LICENSE.txt)
- [build.gradle](build.gradle)
- [os/linux_x86_64/README.txt](os/linux_x86_64/README.txt)
- [os/mac_x86_64/README.txt](os/mac_x86_64/README.txt)
- [os/win_x86_64/README.txt](os/win_x86_64/README.txt)
- [src/efidecompress/c/efidecompress.c](src/efidecompress/c/efidecompress.c)
- [src/efidecompress/c/efidecompress.h](src/efidecompress/c/efidecompress.h)

</details>



## Purpose and Scope

This page provides a high-level overview of the build toolchain and continuous integration (CI) architecture for the `ghidra-firmware-utils` project. The build system integrates Java compilation, Gradle extension packaging, and platform-specific native C library compilation for JNI decompression support. Automated validation and release publishing are handled via GitHub Actions pipelines.

For comprehensive technical details, refer to the following child pages:
- [Gradle Build and Wrapper](#6.1) — Covers `build.gradle` configuration, native C compilation, dependency management, and property handling.
- [GitHub Actions CI/CD](#6.2) — Covers the multi-platform matrix pipelines, artifact staging, and release publishing workflows.

Sources: [`build.gradle:1-105`](), `[.github/workflows/main.yml:1-118]()`

---

## Build System Overview

The project relies on Gradle to build a standard Ghidra extension. Because the extension includes native JNI bindings for EFI/Tiano decompression (`libefidecompress`), the build script combines Ghidra's built-in extension plugin with Gradle's native `c` plugin. 

```mermaid
graph TD
    subgraph "Gradle Build System"
        A["build.gradle"] --> B["buildExtension.gradle"]
        A --> C["efidecompress (NativeLibrarySpec)"]
        C --> D["copyLibraries"]
        D --> E["buildExtension"]
    end
    
    subgraph "Output Artifacts"
        E --> F["dist/*.zip"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: High-level Gradle build pipeline connecting native library staging to extension packaging.*

Sources: [`build.gradle:1-105`]()

---

## Gradle Build and Wrapper

The build setup requires an absolute path to a valid Ghidra installation via the `GHIDRA_INSTALL_DIR` environment variable or project property [build.gradle:3-12](). 

Key aspects of the build script include:
- **Extension Integration**: Automatically applies Ghidra's extension build support from `${GHIDRA_INSTALL_DIR}/support/buildExtension.gradle` [build.gradle:30]().
- **Native C Compilation**: Utilizes Gradle's native component model (`NativeLibrarySpec`) to compile `src/efidecompress/c/efidecompress.c` with the `CONFIG_JNI` flag across multiple target operating systems [build.gradle:37-78]().
- **Library Staging**: Automatically copies compiled shared libraries (`.dylib`, `.so`, `.dll`) into platform-specific directories under the `os/` folder before invoking the extension assembly [build.gradle:80-90]().

For detailed configuration parameters, custom cleanup tasks, and wrapper setup, see [Gradle Build and Wrapper](#6.1).

Sources: [`build.gradle:1-105`]()

---

## GitHub Actions CI/CD Pipelines

Continuous integration and delivery are implemented using GitHub Actions workflows [`.github/workflows/main.yml:1-119]()`. The pipeline is split into distinct jobs to separate native compilation from Java extension packaging.

```mermaid
graph TD
    subgraph "CI Pipeline (.github/workflows/main.yml)"
        A["build-natives (Matrix)"] -->|Uploads Artifacts| B["os/mac_x86_64"]
        A -->|Uploads Artifacts| C["os/linux_x86_64"]
        A -->|Uploads Artifacts| D["os/win_x86_64"]
        B --> E["build-extension"]
        C --> E
        D --> E
        E -->|Publish on Release| F["release"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: GitHub Actions CI workflow executing parallel native compilation matrices and packaging tasks.*

Key pipeline stages include:
- **`build-natives`**: Runs on a matrix of operating systems (`macos-latest`, `windows-latest`, `ubuntu-latest`) to compile platform-specific native libraries and stage them into `os/*` directories [`.github/workflows/main.yml:15-53]().
- **`build-extension`**: Downloads precompiled native artifacts, sets up the Ghidra test environment, and builds the final extension package [`.github/workflows/main.yml:54-98]().
- **`release`**: Automatically publishes the built zip archives to GitHub Releases upon publishing a new tag [`.github/workflows/main.yml:99-119]().

For comprehensive workflow job configurations and artifact passing rules, see [GitHub Actions CI/CD](#6.2).

Sources: `[.github/workflows/main.yml:1-118]()`

---

