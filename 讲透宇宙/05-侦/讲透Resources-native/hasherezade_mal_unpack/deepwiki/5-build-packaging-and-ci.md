<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/mal_unpack · page 5 Build, Packaging and CI · fetched 2026-11-16 -->

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [logo/favicon.ico](logo/favicon.ico)
- [mal_unpack_res.rc](mal_unpack_res.rc)

</details>



## Overview and Scope

This page provides a high-level overview of the build system, continuous integration (CI), packaging configurations, application manifests, and resource definitions for `mal_unpack`. The project uses CMake as its cross-platform build configuration system and integrates multiple Git submodules (such as PE-sieve and ParamKit) to construct the final dynamic unpacking executable [CMakeLists.txt:1-122](). Automated building, matrix testing, and artifact packaging are managed via AppVeyor CI [.appveyor.yml:1-49]().

As a parent page, this section outlines the broad architecture of the build and packaging pipelines. For granular details regarding compiler-specific flags, CTest integration, static vs. dynamic PE-sieve linking options, `.gitignore` rules, or version macro definitions and resource script compilation, please consult the child pages:
- [CMake Build and AppVeyor CI](#5.1)
- [Versioning, Resources and Manifest](#5.2)

Sources: [CMakeLists.txt:1-122](), [.appveyor.yml:1-49]()

---

## Build System and Continuous Integration Overview

The build pipeline relies on `CMakeLists.txt` to configure target executables, manage third-party libraries via submodules, apply appropriate compiler flags (such as static runtime `/MT` for MSVC), and register testing via CTest [CMakeLists.txt:5-130](). The repository uses Git submodules for `pe-sieve` and `paramkit`, which are embedded and built alongside the primary `mal_unpack` binary [CMakeLists.txt:10-18]().

Continuous integration is handled by AppVeyor, which builds matrix configurations across different architectures (`x64` and `x86`) and build configurations (`Release` and `Debug`) [.appveyor.yml:1-27](). The CI script initializes submodules, executes CMake generation, compiles the targets, runs regression testing via CTest, and publishes packaged artifacts [.appveyor.yml:11-48]().

For detailed coverage of build targets, PE-sieve link modes (`STATIC` vs `DLL`), compiler definitions, and AppVeyor matrix setups, see [CMake Build and AppVeyor CI](#5.1).

```mermaid
graph TD
    subgraph "Build System Space"
        CMake["CMakeLists.txt"] --> SubModules["Submodules: pe-sieve & paramkit"]
        CMake --> Executable["Target: mal_unpack"]
        CMake --> Testing["CTest TestRuns"]
    end

    subgraph "CI Pipeline Space"
        AppVeyor[".appveyor.yml"] --> Matrix["Matrix: x64/x86, Release/Debug"]
        Matrix --> BuildStep["cmake --build --target install"]
        BuildStep --> TestStep["ctest -V"]
    end

    Executable -. compiled by .-> BuildStep
    Testing -. validated by .-> TestStep
```
*Diagram 1: Relationship between the CMake build architecture and the AppVeyor CI pipeline execution.*

Sources: [CMakeLists.txt:1-130](), [.appveyor.yml:1-48]()

---

## Versioning, Resources and Application Manifests

Metadata, application icons, and execution privilege requirements are embedded into `mal_unpack` via Windows resource scripts and manifests [mal_unpack_res.rc:1-46](). The resource file `mal_unpack_res.rc` aggregates version strings and copyright notices defined in header macros, attaches the primary icon asset (`favicon.ico`), and binds the application manifest [mal_unpack_res.rc:1-45]().

The application manifest (`mal_unpack.manifest`) specifies process execution requirements (such as administrator execution levels needed for kernel driver communication or process manipulation), while version blocks ensure binaries are properly stamped for distribution and telemetry.

For detailed breakdowns of version macros, resource compiler setups, icon embedding, and manifest privilege levels, see [Versioning, Resources and Manifest](#5.2).

```mermaid
graph TD
    subgraph "Resource Definition Space"
        VerHeader["mal_unpack_ver.h"] --> RCFile["mal_unpack_res.rc"]
        Manifest["mal_unpack.manifest"] --> RCFile
        Icon["logo/favicon.ico"] --> RCFile
    end

    subgraph "Target Packaging Space"
        RCFile --> Binary["mal_unpack.exe"]
    end

    RCFile -. compiled into .-> Binary
```
*Diagram 2: Integration flow of resource headers, manifests, and icons into the final executable resource structure.*

Sources: [mal_unpack_res.rc:1-46]()

---

## Child Pages

- [CMake Build and AppVeyor CI](#5.1) — Covers CMake targets, PE-sieve link modes, MSVC/GNU compiler flags, CTest configurations, and AppVeyor CI matrix jobs.
- [Versioning, Resources and Manifest](#5.2) — Covers version macros (`mal_unpack_ver.h`), resource blocks (`mal_unpack_res.rc`), icon assets, and application manifest privileges.

---

