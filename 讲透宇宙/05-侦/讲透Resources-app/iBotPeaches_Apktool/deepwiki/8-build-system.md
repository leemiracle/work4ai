<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 8 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.j.util/build.gradle.kts](brut.j.util/build.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This document provides a high-level overview of Apktool's Gradle-based build system, its multi-module architecture, and the automated processes for generating optimized artifacts.

For detailed technical specifications, refer to the child pages:
- [Gradle Build Configuration](#8.1) — Build scripts, module structure, and task details.
- [Gradle Wrapper](#8.2) — Wrapper lifecycle and security.
- [Dependency Management](#8.3) — Version catalogs and external library resolution.
- [Release Process](#8.4) — Versioning logic, signing, and publishing workflows.

## Project Structure

Apktool is organized into a multi-module hierarchy defined in `settings.gradle.kts` [settings.gradle.kts:7-10](). The `apktool-cli` module serves as the final aggregation point, depending on `apktool-lib`, which in turn depends on foundational `brut.j.*` utility modules.

### Code Entity Mapping: Modules to Build Logic
The following diagram illustrates how the logical system components map to specific Gradle modules and their internal dependency relationships.

Title: Module Dependency and Build File Mapping
```mermaid
graph TD
    subgraph "Application Layer"
        CLI[":brut.apktool:apktool-cli"]:::code
    end

    subgraph "Core Logic Layer"
        LIB[":brut.apktool:apktool-lib"]:::code
    end

    subgraph "Foundation Layer (brut.j.*)"
        COMMON[":brut.j.common"]:::code
        UTIL[":brut.j.util"]:::code
        XML[":brut.j.xml"]:::code
        YAML[":brut.j.yaml"]:::code
        ZIP[":brut.j.zip"]:::code
    end

    CLI -- "implementation" --> LIB
    LIB -- "api" --> COMMON
    LIB -- "api" --> UTIL
    LIB -- "api" --> XML
    LIB -- "api" --> YAML
    LIB -- "api" --> ZIP
    
    UTIL -- "implementation" --> COMMON
    
    classDef code font-family:monospace,fill:none,stroke-dasharray: 5 5
```
Sources: [settings.gradle.kts:7-10](), [brut.j.util/build.gradle.kts:1-4]()

## Gradle Configuration and Wrapper

The project uses the Gradle Kotlin DSL (`.gradle.kts`) for all build scripts. Consistency across environments is maintained via the Gradle Wrapper, which is configured to use the `ALL` distribution type [build.gradle.kts:148-150]().

- **Java Compatibility**: Building requires JDK 17 or newer [build.gradle.kts:12-14](), but bytecode compatibility targets Java 8 via the `release` property in `JavaCompile` tasks [build.gradle.kts:82-86]().
- **Testing Infrastructure**: The build supports running tests on older JVM versions via the `testJdkVersion` property, using the `foojay-resolver-convention` toolchain plugin [build.gradle.kts:114-132](), [settings.gradle.kts:1-4]().
- **Toolchain Management**: Subprojects are configured to use a Java 17 toolchain for compilation [build.gradle.kts:76-80]().

For details, see [Gradle Build Configuration](#8.1) and [Gradle Wrapper](#8.2).

## Artifact Generation Pipeline

Apktool produces executable artifacts through a pipeline involving compilation, resource expansion, and packaging. The default build tasks are specified as `build`, `shadowJar`, and `proguard` [build.gradle.kts:10-10]().

### Code Entity Mapping: Task Pipeline
The following diagram maps the natural language "Build Pipeline" to specific Gradle `Task` entities and versioning logic defined in the root build script.

Title: Artifact Generation Pipeline (Tasks to Entities)
```mermaid
flowchart LR
    subgraph "Source Space"
        SRC["Java/Resources"]
        GIT[".git metadata"]
    end

    subgraph "Task Space"
        T1["gitDescribe"]:::task
        T2["shadowJar"]:::task
        T3["proguard"]:::task
    end

    subgraph "Artifact Space"
        VER["apktoolVersion"]
        FAT["apktool-cli-all.jar"]
        FINAL["apktool.jar"]
    end

    GIT --> T1
    T1 -- "git describe --tags" --> VER
    SRC --> T2
    VER --> T2
    T2 -- "Aggregate RuntimeDeps" --> FAT
    FAT --> T3
    T3 -- "Optimization" --> FINAL

    classDef task font-family:monospace,fill:none
```
Sources: [build.gradle.kts:10-10](), [build.gradle.kts:17-26](), [build.gradle.kts:40-55]()

## Dependency Management

External libraries are managed via a Version Catalog [settings.gradle.kts:12-16](). This centralizes versions for critical components like Guava and common libraries.

| Dependency | Purpose | Module Usage |
|------------|---------|--------------|
| `guava` | Google core libraries | `brut.j.util` [brut.j.util/build.gradle.kts:1-4]() |

For details, see [Dependency Management](#8.3).

## Release and Publishing

The release process involves dynamic versioning based on Git tags. If the `release` task is not in the start parameters, the system defaults to a `SNAPSHOT` build [build.gradle.kts:39-50]().

- **Versioning Logic**: The build script executes `git describe --tags` [build.gradle.kts:17-26]() and `git rev-parse --abbrev-ref HEAD` [build.gradle.kts:28-37]() to determine the `gitRevision` and `apktoolVersion`.
- **Publishing**: Library modules apply a specialized `publishing.gradle` script to handle Maven Central deployment [build.gradle.kts:134-142]().
- **Official Releases**: The `release` task [build.gradle.kts:144-146]() triggers the production of non-snapshot versions using the base version defined in the script [build.gradle.kts:3-4](), [build.gradle.kts:51-55]().

For details, see [Release Process](#8.4).

Sources: [build.gradle.kts:3-150](), [settings.gradle.kts:1-16](), [brut.j.util/build.gradle.kts:1-4]()

---

