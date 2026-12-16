<!-- source: DeepWiki mcp.deepwiki.com · repo JingMatrix/Vector · page 11 Build System and CI · fetched 2026-11-16 -->

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/core.yml](.github/workflows/core.yml)
- [build.gradle.kts](build.gradle.kts)
- [daemon/build.gradle.kts](daemon/build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This page provides an overview of the dual build system used by the Vector project—combining Gradle for Java/Kotlin modules and CMake for native C++ components—alongside the GitHub Actions pipeline.

For detailed documentation on specific build configurations, see:
- [Gradle Build](#11.1) — settings, version catalog, tasks like `zipAll` and `GenerateSignInfoTask`, and per-module build scripts.
- [CMake Build](#11.2) — native targets, compiler definitions, and external component integration.
- [CI, Release and Translation Workflows](#11.3) — GitHub Actions pipeline, translation checks, signing, and artifact retention.

Sources: [settings.gradle.kts:19-35](), [.github/workflows/core.yml:1-18]()

---

## Dual Build System Architecture

Vector uses two independent build systems that operate on separate layers of the codebase and are integrated through the Android Gradle Plugin (AGP). Gradle manages the multi-module project layout, while AGP delegates native compilation tasks to CMake via `externalNativeBuild` blocks.

| Layer | Build System | Entry Point | Key Output |
|---|---|---|---|
| Framework & App | Gradle (Kotlin DSL) | `settings.gradle.kts` | `.apk`, `.dex`, ZIP release |
| Native Core Engine | CMake | `native/CMakeLists.txt` | `libnative.a` (static) |
| Native Hooks & Dex2Oat | CMake | `dex2oat/src/main/cpp/CMakeLists.txt` | `liboat_hook.so`, `dex2oat` wrapper |
| External Dependencies | CMake | `external/CMakeLists.txt` | `xz_static`, `lsplant_static`, `dobby_static` |

For details, see [Gradle Build](#11.1) and [CMake Build](#11.2).

Sources: [settings.gradle.kts:19-35](), [daemon/build.gradle.kts:59-59](), [build.gradle.kts:12-21]()

---

## Gradle Build Overview

The top-level orchestration is managed by Gradle using Kotlin DSL. The root project defines version sources derived from Git, such as `GitCommitCountValueSource` and `GitLatestTagValueSource`, and configures global project settings. Dependencies are centralized in `libs.versions.toml` using a type-safe version catalog.

- **`settings.gradle.kts`**: Includes 14 sub-modules covering daemon, manager, services, and framework components [settings.gradle.kts:21-35]().
- **`build.gradle.kts`**: Implements Git-driven versioning [build.gradle.kts:23-61]() and task definitions such as `zipAll`.
- **`daemon/build.gradle.kts`**: Defines `GenerateSignInfoTask` to embed manager signing certificates into the daemon [daemon/build.gradle.kts:68-108]().

For details, see [Gradle Build](#11.1).

**Diagram: Gradle Build Structure to Code Entities**

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Build System Entities"]
        RootBuild["Root Build Script"]
        SettingsFile["Settings File"]
        DaemonGradle["Daemon Build Module"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GitCommitCountValueSource["GitCommitCountValueSource"]
        settings["settings.gradle.kts"]
        GenerateSignInfoTask["GenerateSignInfoTask"]
    end

    RootBuild --> GitCommitCountValueSource
    SettingsFile --> settings
    DaemonGradle --> GenerateSignInfoTask
```

Sources: [build.gradle.kts:24-41](), [settings.gradle.kts:19-35](), [daemon/build.gradle.kts:68-108]()

---

## CMake Build Overview

Native components are compiled using CMake, supporting modern C++ standards and Android requirements. CMake targets include `native` (`libnative.a`), `oat_hook` (`liboat_hook.so`), and third-party dependencies managed under `external/` like `lsplant` and `dobby`.

- **`native/CMakeLists.txt`**: Builds the core static library linking public and private targets.
- **`daemon/src/main/jni/CMakeLists.txt`**: Coordinates JNI-layer native compilation for the daemon.
- **`dex2oat/src/main/cpp/CMakeLists.txt`**: Builds the compiler interception wrapper.

For details, see [CMake Build](#11.2).

**Diagram: CMake Build to Native Code Entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Native Build Targets"]
        CoreLib["Core Static Library"]
        Dex2OatHook["Dex2Oat Hook Library"]
        ExternalDeps["External Dependencies"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        libnative["libnative.a"]
        oat_hook["liboat_hook.so"]
        lsplant["lsplant_static"]
    end

    CoreLib --> libnative
    Dex2OatHook --> oat_hook
    ExternalDeps --> lsplant
```

Sources: [daemon/build.gradle.kts:59-59]()

---

## CI, Release and Translation Workflows

The GitHub Actions pipeline defined in `.github/workflows/core.yml` automates testing, translation checks, signing, and artifact packaging. It uses `ccache` and `ninja` to accelerate native compilation steps and executes `./gradlew zipAll` to generate release packages.

- **`core.yml`**: Handles pull requests, master pushes, and tag releases, uploading debug and release Zygisk module archives [.github/workflows/core.yml:1-150]().
- **Translation Checks**: Validates resource files via Python scripts before building [.github/workflows/core.yml:48-52]().
- **Signing**: Injects keystore properties into `gradle.properties` when publishing upstream builds [.github/workflows/core.yml:59-86]().

For details, see [CI, Release and Translation Workflows](#11.3).

Sources: [.github/workflows/core.yml:1-150]()

---

