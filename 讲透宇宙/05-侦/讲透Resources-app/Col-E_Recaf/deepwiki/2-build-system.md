<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 2 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/tasks.gradle](gradle/tasks.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [recaf-core/build.gradle](recaf-core/build.gradle)
- [recaf-ui/build.gradle](recaf-ui/build.gradle)
- [settings.gradle](settings.gradle)

</details>



This document describes the Gradle-based build system used in Recaf. It covers the multi-module project structure, centralized dependency management via version catalogs, and key build tasks. For details on automated testing and deployment, see [CI/CD Pipeline](#2.1). For local environment setup, see [Developer Setup](#2.2).

## Project Structure

Recaf is organized as a multi-module Gradle project. The root project orchestrates common configurations, while specific functionality is split between core logic and the user interface.

| Module | Purpose |
| :--- | :--- |
| `recaf-core` | Contains the workspace model, bytecode manipulation services, and analysis engines. |
| `recaf-ui` | Contains the JavaFX-based user interface and the application entry point. |

### Module Hierarchy and Build Files

```mermaid
graph TD
    Root["Recaf (Root Project)"]
    Core["[:recaf-core] Module"]
    UI["[:recaf-ui] Module"]
    
    Root --- Settings["settings.gradle"]
    Root --- RootBuild["build.gradle"]
    Root --- Catalog["gradle/libs.versions.toml"]
    
    Root --> Core
    Root --> UI
    UI -- "implementation project(':recaf-core')" --> Core
    
    Core --- CoreBuild["recaf-core/build.gradle"]
    UI --- UIBuild["recaf-ui/build.gradle"]
```

Sources: [settings.gradle:1-4](), [build.gradle:12-16](), [recaf-ui/build.gradle:16-16]()

## Dependency Management

Recaf uses Gradle's Version Catalog (`libs.versions.toml`) to manage all external libraries and plugins in a single location. This ensures version consistency across modules.

### Dependency Categories

The build system categorizes dependencies into bundles for easier inclusion:

*   **Bytecode & Analysis**: Includes `asm`, `jasm`, `cafedude`, and various decompilers (`vineflower`, `cfr`, `procyon`).
*   **Platform Support**: Libraries for Android (`dex`), PE files (`pe`), and ELF files (`jelf`).
*   **UI Framework**: JavaFX modules, `atlantafx` for styling, and `docking` for the window system.
*   **Infrastructure**: `cdi` (Weld) for dependency injection and `logging` (Logback).

### Code-to-Catalog Mapping

The following diagram bridges the names used in `build.gradle` files to the definitions in the version catalog.

```mermaid
graph LR
    subgraph "Code Entity Space (build.gradle)"
        CoreDeps["libs.bundles.asm"]
        UIDeps["libs.atlantafx"]
        JFXPlugin["libs.plugins.javafx"]
    end

    subgraph "Natural Language / Catalog Space (libs.versions.toml)"
        AsmDef["[bundles] asm = ['asm-core', 'asm-analysis', ...]"]
        AtlantaDef["[libraries] atlantafx = { module = 'io.github.mkpaz:atlantafx-base' }"]
        JFXDef["[plugins] javafx = { id = 'org.openjfx.javafxplugin' }"]
    end

    CoreDeps -.-> AsmDef
    UIDeps -.-> AtlantaDef
    JFXPlugin -.-> JFXDef
```

Sources: [gradle/libs.versions.toml:54-191](), [recaf-core/build.gradle:10-40](), [recaf-ui/build.gradle:15-27]()

## Build Tasks and Lifecycle

The build system defines several key tasks to manage the compilation and packaging lifecycle.

### Key Build Tasks

| Task | Module | Description |
| :--- | :--- | :--- |
| `createVersionFile` | `recaf-core` | Automatically generates `RecafBuildConfig.java` with the current version and build timestamp. |
| `test` | Root | Aggregates and runs all subproject tests using JUnit 5. |
| `shadowJar` | `recaf-ui` | Creates a "fat" executable JAR containing all dependencies. |
| `cacheToMavenLocal` | Root | Utility to copy all project dependencies to the local Maven repository for offline use. |

### Compilation Workflow

Recaf targets Java 22. The build process ensures that generated source code is available before the main compilation begins.

```mermaid
graph TD
    Start["./gradlew build"]
    GVersion["conditionalBuildConfigUpdate (gversion)"]
    Compile["compileJava (Java 22)"]
    Test["test (JUnit Platform)"]
    Shadow["shadowJar (recaf-ui)"]
    
    Start --> GVersion
    GVersion --> Compile
    Compile --> Test
    Test --> Shadow
    
    subgraph "Generated Entities"
        RecafBuildConfig["software.coley.recaf.RecafBuildConfig"]
    end
    
    GVersion -- "Generates" --> RecafBuildConfig
    RecafBuildConfig -- "Included in" --> Compile
```

Sources: [build.gradle:58-62](), [recaf-core/build.gradle:48-65](), [recaf-ui/build.gradle:43-54](), [gradle/tasks.gradle:7-10]()

## Common Configurations

Shared logic is defined in the `allprojects` and `subprojects` blocks of the root `build.gradle` file:

*   **Toolchains**: Forces the use of Java 22 (or a version specified via `TARGET_VERSION` environment variable).
*   **Compiler Args**: Enables `-Xlint:unchecked`, `-Xlint:deprecation`, and `-parameters` for reflection support.
*   **Testing**: Configures JUnit 5 with parallel execution enabled and dynamic agent loading for Mockito compatibility.
*   **Exclusions**: Filters out transitive annotation libraries (e.g., `org.checkerframework`, `com.google.code.findbugs`) to keep the classpath clean.

Sources: [build.gradle:38-52](), [build.gradle:58-69](), [build.gradle:79-92]()

## Build Performance

Recaf leverages several Gradle features to maintain fast build times:
*   **Build Cache**: Enabled locally in `settings.gradle` and globally via `gradle.properties`.
*   **Incremental Compilation**: Configured in `JavaCompile` tasks.
*   **Parallel Testing**: JUnit 5 is configured to run tests concurrently.

Sources: [settings.gradle:6-11](), [gradle.properties:1-1](), [build.gradle:68-68](), [build.gradle:85-86]()

---

