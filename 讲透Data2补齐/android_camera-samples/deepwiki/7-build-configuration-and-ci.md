<!-- source: DeepWiki mcp.deepwiki.com · repo android/camera-samples · page 7 Build Configuration and CI · fetched 2026-11-22 -->

# Build Configuration and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/CreateSampleTask.kt](buildSrc/src/main/kotlin/CreateSampleTask.kt)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [samples/camera2-takeaphoto/build.gradle.kts](samples/camera2-takeaphoto/build.gradle.kts)

</details>



This page provides an overview of the build configuration, dependency management, code generation tools, and continuous integration pipeline for the Android Camera Samples Catalog repository. The project utilizes a modern Gradle setup with Kotlin DSL, a centralized version catalog (`libs.versions.toml`), Spotless code formatting, a custom code generator (`createSample`), and GitHub Actions for CI validation.

For detailed technical breakdowns, refer to the child pages:
- [Gradle Modules and Version Catalog](#7.1)
- [createSample Code Generator](#7.2)
- [Continuous Integration](#7.3)

---

## Gradle Build System and Version Catalog

The repository uses Gradle with Kotlin DSL (`build.gradle.kts`) across all modules. Dependency versions are centrally managed via `gradle/libs.versions.toml` [gradle/libs.versions.toml:1-84](), ensuring version consistency for AndroidX libraries, Jetpack Compose BOM, Hilt, KSP, and Kotlin components. 

All subprojects apply the `com.diffplug.spotless` plugin [build.gradle.kts:53]() configured with `ktlint` to enforce consistent code formatting and copyright headers [build.gradle.kts:58-60]().

```mermaid
error: no colors allowed in diagrams!
```
```mermaid
flowchart TD
    subgraph "VersionCatalogAndModules"
        toml["gradle/libs.versions.toml"]
        rootBuild["build.gradle.kts"]
        settings["settings.gradle.kts"]
        appMod[":app"]
        coreMods[":core-camera, :core-ui, :core-theme"]
        sampleMods[":samples/*"]
        
        toml --> appMod
        toml --> coreMods
        toml --> sampleMods
        rootBuild --> sampleMods
        settings --> appMod
        settings --> coreMods
        settings --> sampleMods
    end
```
Sources: [gradle/libs.versions.toml:1-84](), [build.gradle.kts:46-69]()

For details, see [Gradle Modules and Version Catalog](#7.1).

---

## createSample Code Generator

To accelerate the creation of new Camera2 and CameraX samples, the repository includes a custom Gradle task defined in `buildSrc` named `CreateSampleTask` [buildSrc/src/main/kotlin/CreateSampleTask.kt:19](). Invoked via `./gradlew createSample`, it scaffolds the complete module structure, generates the UDF quad-file pattern (`UiState`, `ViewModel`, `Controller`, `Screen`), and automatically wires the module into `settings.gradle.kts`, `app/build.gradle.kts`, `strings.xml`, and `SampleCatalog.kt` [buildSrc/src/main/kotlin/CreateSampleTask.kt:101-170]().

```mermaid
flowchart TD
    subgraph "CreateSamplePipeline"
        task["CreateSampleTask<br>buildSrc/src/main/kotlin/CreateSampleTask.kt"]
        scaffold["Generate module files<br>build.gradle.kts, UiState, ViewModel, Controller, Screen"]
        wire["Wire into project<br>settings.gradle.kts, app/build.gradle.kts, strings.xml, SampleCatalog.kt"]
        
        task --> scaffold
        scaffold --> wire
    end
```
Sources: [buildSrc/src/main/kotlin/CreateSampleTask.kt:1-171]()

For details, see [createSample Code Generator](#7.2).

---

## Continuous Integration

The repository relies on GitHub Actions to automate building, testing, and formatting verification. Every push and pull request triggers validation checks including `spotlessCheck` and debug builds across all modules to maintain code quality and prevent build regressions.

```mermaid
flowchart TD
    subgraph "CIWorkflow"
        trigger["Push / PR Trigger"]
        checkout["Checkout Repository"]
        setup["Setup JDK and Android SDK"]
        build["Run Gradle Builds & spotlessCheck"]
        artifact["Upload Build Artifacts"]
        
        trigger --> checkout
        checkout --> setup
        setup --> build
        build --> artifact
    end
```
Sources: [build.gradle.kts:46-69]()

For details, see [Continuous Integration](#7.3).

---

