# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- build.gradle.kts
- gradle.properties
- settings.gradle.kts

</details>



This document provides a comprehensive introduction to KorGE, a modern multiplatform game engine written entirely in Kotlin. It covers the engine's architecture, core features, and how various components work together to provide a cohesive game development environment. For detailed information about the build system, see [Build System](#2), and for specifics on multiplatform support, refer to [Multiplatform Support](#3).

## What is KorGE?

KorGE is a modern game engine that enables developers to create games in Kotlin and deploy them across multiple platforms from a single codebase. It's designed to be lightweight, easy to use, and fully integrated with the Kotlin ecosystem.

Key features include:
- **Hot Reloading**: See changes immediately without restarting the application
- **100% Kotlin**: Designed from the ground up to use modern Kotlin features
- **Multiplatform**: Targets JVM (desktop/Android), JavaScript, WebAssembly, iOS, and more
- **Small Footprint**: No external dependencies, using only platform-available libraries
- **Debugging Support**: Live debugging for games
- **KProject Support**: Share and reuse code and resources via GitHub

Sources: [README.md:20-41]()

## System Architecture

KorGE is structured as a collection of libraries and tools that work together to provide a complete game development environment.

### High-Level Architecture

```mermaid
flowchart TD
    A["KorGE Engine"] --> B["Core Libraries"]
    A --> C["Build System"]
    A --> D["Multiplatform Support"]
    
    B --> B1["korge-core"]
    B --> B2["korio (I/O)"]
    B --> B3["korim (Images)"]
    B --> B4["korau (Audio)"]
    B --> B5["korma (Math)"]
    B --> B6["kmem (Memory)"]
    
    C --> C1["Gradle Plugin"]
    C --> C2["Resource Processors"]
    
    D --> D1["JVM Target"]
    D --> D2["JavaScript Target"]
    D --> D3["WebAssembly Target"]
    D --> D4["iOS Target"]
    D --> D5["Android Target"]
```

The architecture is designed around a set of independent libraries that together form the KorGE ecosystem. The engine uses Kotlin Multiplatform to abstract platform-specific implementations while maintaining a consistent API across all targets.

Sources: [settings.gradle.kts:28-40](), [README.md:20-41]()

### Build System Components

KorGE employs a sophisticated build system based on Gradle, with custom plugins to streamline the development process.

```mermaid
flowchart LR
    A["Project"] --> B["settings.gradle.kts"]
    A --> C["build.gradle.kts"]
    A --> D["gradle.properties"]
    
    B --> E["Project Structure Definition"]
    C --> F["RootKorlibsPlugin Configuration"]
    D --> G["Build Properties"]
    
    F --> H["KorgeExtension"]
    H --> I["Target Configuration"]
    H --> J["Resource Processing"]
    H --> K["Dependency Management"]
    
    I --> I1["targetJvm()"]
    I --> I2["targetJs()"]
    I --> I3["targetWasmJs()"]
    I --> I4["targetAndroid()"]
    I --> I5["targetIos()"]
```

The build system handles platform-specific configurations, resource processing, and dependency management, making it easier for developers to target multiple platforms without dealing with the underlying complexity.

Sources: [build.gradle.kts:1-10](), [settings.gradle.kts:1-15](), [gradle.properties:1-80]()

## Core Libraries

KorGE is organized into several core libraries, each with a specific purpose:

| Library | Purpose |
|---------|---------|
| korge-core | Core game engine components and rendering |
| korio | Input/Output abstractions, asynchronous operations |
| korim | Image loading, processing, and rendering |
| korau | Audio loading and playback |
| korma | Mathematics utilities for 2D/3D operations |
| kmem | Memory management utilities |

These libraries are designed to be used together but can also be used independently in non-game projects that require specific functionality (e.g., using korim for image processing in a non-game application).

Sources: [settings.gradle.kts:28-40]()

## Multiplatform Support

KorGE leverages Kotlin Multiplatform to target multiple platforms from a single codebase. The build system configures each target platform with appropriate settings and dependencies.

```mermaid
flowchart TD
    A["Kotlin Source Code"] --> B["Kotlin Multiplatform Compiler"]
    
    B --> C["JVM Bytecode"]
    B --> D["JavaScript"]
    B --> E["WebAssembly"]
    B --> F["Native Binaries"]
    
    C --> C1["Desktop JVM"]
    C --> C2["Android"]
    
    D --> D1["Browser JS"]
    
    E --> E1["Browser WASM"]
    
    F --> F1["iOS"]
    F --> F2["macOS Native"]
    F --> F3["Windows Native"]
    F --> F4["Linux Native"]
```

The engine uses platform-specific implementations where necessary (e.g., rendering backends, audio systems) while maintaining a consistent API across all platforms. This allows developers to write most of their code once and have it work everywhere.

Sources: [gradle.properties:7-11](), [README.md:32-33]()

## Development Workflow

KorGE is designed to facilitate a productive development workflow:

1. **Setup**: Developers can use the KorGE IntelliJ Plugin or clone a template project to get started quickly
2. **Development**: Code is written once in Kotlin and can be tested immediately on the JVM
3. **Hot Reloading**: Changes are visible immediately without restarting the application
4. **Debugging**: Full debugging support is available, especially on JVM targets
5. **Deployment**: The build system handles packaging and deployment to various platforms

For local development and testing, KorGE provides a sandbox environment:

```mermaid
flowchart LR
    A["Developer"] -->|"Makes changes"| B["Source Code"]
    B --> C["Hot Reloading Agent"]
    C -->|"Updates running application"| D["Running Game"]
    D -->|"Visual feedback"| A
    
    B -->|"./gradlew :korge-sandbox:runJvm"| E["JVM Target"]
    B -->|"./gradlew :korge-sandbox:runJs"| F["JS Target"]
    B -->|"./gradlew :korge-sandbox:runAndroidRelease"| G["Android Target"]
    B -->|"./gradlew :korge-sandbox:runIosDeviceRelease"| H["iOS Target"]
```

This workflow allows developers to iterate quickly during development and then deploy to multiple platforms when ready.

Sources: [README.md:59-71]()

## Project Organization

KorGE and its related libraries are organized in a monorepo structure, making it easier to develop and maintain the ecosystem as a whole.

```mermaid
flowchart TD
    A["korge-root"] --> B["korge"]
    A --> C["korge-core"]
    A --> D["korge-gradle-plugin"]
    A --> E["korge-gradle-plugin-common"]
    A --> F["korge-gradle-plugin-settings"]
    A --> G["korge-reload-agent"]
    A --> H["korge-ipc"]
    A --> I["korge-sandbox"]
    A --> J["korge-benchmarks (optional)"]
```

The modular structure allows developers to use only the components they need, while also making it easier to contribute to specific parts of the ecosystem.

Sources: [settings.gradle.kts:28-40]()

## Extending KorGE

KorGE can be extended through KProjects - reusable components and plugins that can be shared via GitHub. The KorGE Store (https://store.korge.org/) provides a catalog of extensions created by the community.

For developers looking to create games with KorGE, refer to the [Development Guide](#5) for detailed information on setting up the development environment, using hot reloading, and processing resources.

Sources: [README.md:73-79]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



The KorGE Build System is a comprehensive Gradle-based solution that enables cross-platform game development through Kotlin Multiplatform. It manages compilation, resource processing, dependency resolution, and deployment across JVM, JavaScript, WebAssembly, Android, and iOS platforms from a single codebase.

For information about setting up your development environment, see [Setting Up the Development Environment](#5.1), and for resource processing specifics, see [Resource Processing](#5.3).

## Architecture Overview

The KorGE build system is built around several key components that work together to support multiplatform development.

```mermaid
flowchart TD
    A["KorGE Gradle Plugin"] --> B["KorgeExtension"]
    A --> C["Gradle Tasks"]
    B --> D["Target Configuration"]
    B --> E["Resource Processing"]
    B --> F["Dependency Management"]
    
    D --> G["JVM"]
    D --> H["JavaScript/Web"]
    D --> I["Android"]
    D --> J["iOS"]
    D --> K["WebAssembly"]
    
    C --> L["Compile Tasks"]
    C --> M["Resource Tasks"]
    C --> N["Package Tasks"]
    C --> O["Deployment Tasks"]
    
    E --> P["KorgeResourceProcessor"]
    F --> Q["Multi-platform Dependencies"]
```

Sources: 
- [korge-gradle-plugin/build.gradle.kts:28-66]()
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:33-87]()

## Core Configuration Files

The build system relies on several key configuration files:

| File | Purpose |
|------|---------|
| `gradle.properties` | Global properties including versions, platform flags, and performance settings |
| `build.gradle.kts` | Root build script defining global tasks and configurations |
| `settings.gradle.kts` | Project structure configuration and repository settings |
| `gradle/libs.versions.toml` | Centralized dependency version management |

The `gradle.properties` file contains important flags that control which platforms are enabled:

```
enableKotlinNative=true
enableKotlinMobile=true
enableKotlinAndroid=true
enableKotlinMobileTvos=true
```

Sources:
- [gradle.properties:1-81]()
- [build.gradle.kts:1-96]()
- [settings.gradle.kts:1-41]()
- [gradle/libs.versions.toml:1-67]()

## Project Initialization

When a KorGE project is created, the build system is initialized through the `RootKorlibsPlugin`, which performs a series of setup operations.

```mermaid
sequenceDiagram
    participant Root as "Root Project"
    participant RKP as "RootKorlibsPlugin"
    participant Repos as "Repositories"
    participant Plugins as "Gradle Plugins"
    participant KMP as "Kotlin Multiplatform"
    
    Root->>RKP: doInit(rootProject)
    RKP->>RKP: init()
    RKP->>RKP: checkMinimumJavaVersion()
    RKP->>Plugins: initPlugins()
    Note over Plugins: Applies java, kotlin-multiplatform, signing, maven-publish
    RKP->>Repos: initAllRepositories()
    Note over Repos: Configures Maven repositories
    RKP->>KMP: initRootKotlinJvmTarget()
    RKP->>RKP: initGroupOverrides()
    RKP->>RKP: initNodeJSFixes()
    RKP->>RKP: initPublishing()
    RKP->>RKP: initKMM()
    RKP->>RKP: initAllTargets()
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:38-91]()
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:206-228]()

## KorgeExtension and DSL

The `KorgeExtension` class provides a Domain-Specific Language (DSL) for configuring KorGE projects. It's the primary interface developers use to customize their build.

```mermaid
classDiagram
    class KorgeExtension {
        +targetJvm()
        +targetJs()
        +targetWasmJs()
        +targetAndroid()
        +targetIos()
        +targetDefault()
        +targetAll()
        +addResourceProcessor()
        +dependencyMulti()
        +plugin()
        +config()
        +androidPermission()
    }
    
    KorgeExtension -- KorgePluginsContainer
    KorgeExtension -- ProjectType
    KorgeExtension -- Orientation
    KorgeExtension -- DisplayCutout
    
    class KorgePluginsContainer {
        +addPlugin()
    }
```

This extension allows developers to specify which platforms their game should target, configure platform-specific settings, manage dependencies, and add resource processors:

```kotlin
korge {
    id = "com.example.game"
    targetJvm()
    targetJs()
    targetAndroid()
    dependencyMulti("com.example:mylibrary:1.0.0")
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:86-724]()
- [korge-gradle-plugin/build.gradle.kts:28-66]()

## Target Configuration

KorGE supports multiple platforms through specialized configuration methods:

### JVM Configuration

The JVM target is configured using the `targetJvm()` method, which sets up the necessary tasks for running the application on the JVM platform.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:247-250]()

### JavaScript Configuration

JavaScript configuration is handled by `targetJs()`, which sets up browser targets and configures necessary tasks for web deployment.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:256-260]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:20-98]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145]()

### Android Configuration

Android targets are set up with `targetAndroid()`, which configures the Android Gradle plugin, manifest generation, and activity creation.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:297-304]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:18-231]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt:13-275]()

### iOS Configuration

iOS targets are configured through `targetIos()`, which sets up the necessary Kotlin/Native targets and iOS-specific settings.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:309-315]()

### WebAssembly Configuration

WebAssembly support is configured via `targetWasmJs()`, setting up the necessary Kotlin/Wasm targets.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:270-276]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:14-56]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt:7-41]()

## Dependency Management

KorGE provides robust dependency management tools for multiplatform development.

```mermaid
flowchart TD
    A["dependencyMulti()"] --> B["Common"]
    A --> C["JVM"]
    A --> D["JavaScript"]
    A --> E["Native"]
    A --> F["Android"]
    
    G["plugin()"] --> H["KorgePluginsContainer"]
    
    I["artifactSubstitution"] --> J["Dependency Resolution"]
    K["versionSubstitution"] --> J
```

The `dependencyMulti()` method adds a dependency to all platforms, while platform-specific dependencies can be added using Kotlin Multiplatform's standard dependency configuration:

```kotlin
dependencies {
    commonMainApi("com.example:shared:1.0.0")
    jvmMainImplementation("com.example:jvm-specific:1.0.0")
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:646-660]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:405-434]()

## Resource Processing

The build system includes a comprehensive resource processing system that handles game assets across different platforms.

```mermaid
flowchart TD
    A["KorgeGenerateResourcesTask"] --> B["Input Resource Folders"]
    A --> C["Resource Processors"]
    A --> D["Generated Resources"]
    
    C --> E["TypedResourceProcessor"]
    C --> F["TextureProcessor"]
    C --> G["CustomResourceProcessor"]
    
    D --> H["JVM Resources"]
    D --> I["Android Assets"]
    D --> J["Web Assets"]
```

Resource processors transform and optimize game assets for each target platform. Developers can add custom resource processors using the `addResourceProcessor()` method.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:16-193]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:369-371]()

## KProject Dependency System

KorGE includes a system called KProject for managing complex dependency structures, including git-based dependencies.

```mermaid
flowchart TD
    A["KProjectPlugin"] --> B["NewKProjectResolver"]
    B --> C["Git Dependencies"]
    B --> D["Maven Dependencies"]
    B --> E["Local Project Dependencies"]
    
    A --> F["Gradle Configuration"]
    F --> G["Source Sets"]
    F --> H["Dependencies"]
```

KProject allows developers to define dependencies in a `kproject.yml` file, which can reference other projects, git repositories, or Maven artifacts.

Sources:
- [korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt:15-203]()

## Platform-Specific Configuration

Each platform has specific configuration details that are handled by the build system.

### Android Specifics

Android requires manifests, activities, and resource files, which the build system generates automatically.

```mermaid
flowchart TD
    A["AndroidGenerated"] --> B["AndroidManifest.xml"]
    A --> C["MainActivity.kt"]
    A --> D["Resource Files"]
    
    E["AndroidDirect.kt"] --> F["Configure Android Plugin"]
    E --> G["Configure Source Sets"]
    E --> H["Configure Build Types"]
    
    I["AndroidRun.kt"] --> J["Installation Tasks"]
    I --> K["Run Tasks"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt:36-130]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt:6-107]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt:6-16]()

### JavaScript and Web Specifics

JavaScript targets require special handling for bundling, optimization, and HTML generation.

```mermaid
flowchart TD
    A["JavaScript.kt"] --> B["Configure Kotlin/JS"]
    A --> C["Configure Source Sets"]
    
    D["Esbuild.kt"] --> E["Bundle JS"]
    D --> F["Optimize JS"]
    D --> G["Generate HTML"]
    
    H["JsCreateIndexTask"] --> I["index.html"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:20-98]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt:9-25]()

## Source Set Organization

KorGE uses a hierarchical source set structure to share code between platforms efficiently:

```mermaid
flowchart TD
    A["common"] --- B["js"]
    A --- C["concurrent"]
    A --- D["wasmJs"]
    
    C --- E["jvmAndroid"]
    C --- F["native"]
    
    E --- G["jvm"]
    E --- H["android"]
    
    F --- I["posix"]
    I --- J["apple"]
    J --- K["darwin"]
    K --- L["iosTvos"]
    L --- M["ios"]
    L --- N["tvos"]
```

This structure allows developers to share code where possible while still providing platform-specific implementations when needed.

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:382-467]()
- [korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt:137-171]()

## Best Practices

When working with the KorGE build system, consider these best practices:

1. Use `targetDefault()` unless you need specific platform configurations
2. Manage dependencies with `dependencyMulti()` for cross-platform libraries
3. Use resource processors for asset optimization
4. Configure Android-specific settings with the appropriate methods
5. Use source sets appropriately to share code between platforms

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:332-340]()

## Conclusion

The KorGE build system provides a powerful foundation for multiplatform game development with Kotlin. By abstracting away the complexities of building for different platforms, it allows developers to focus on creating their games rather than managing build configurations.

The system is designed to be flexible and extensible, allowing developers to customize it for their specific needs while providing sensible defaults for common use cases.

---

# Page: Gradle Configuration

# Gradle Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- gradle.properties
- gradle/repositories.settings.gradle
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- settings.gradle.kts

</details>



This page documents the core Gradle build configuration system used in the KorGE multiplatform game engine. It explains the primary Gradle configuration files, their purposes, and how they work together to enable cross-platform development. For information about the KorGE Gradle plugin specifically, see [Korge Gradle Plugin](#2.2).

## Core Configuration Files

KorGE's build system relies on several key Gradle configuration files that define how the project is structured, built, and published.

### File Structure Overview

```mermaid
graph TD
    A["Project Root"] --> B["build.gradle.kts"]
    A --> C["settings.gradle.kts"]
    A --> D["gradle.properties"]
    A --> E["gradle/"]
    E --> F["gradle/wrapper/gradle-wrapper.properties"]
    E --> G["gradle/repositories.settings.gradle"]
    A --> H["gradlew & gradlew.bat"]
    
    B -->|"Initializes"| J["RootKorlibsPlugin"]
    B -->|"Defines"| K["Build Tasks"]
    C -->|"Includes"| L["Project Modules"]
    C -->|"Configures"| M["Plugin Repositories"]
    D -->|"Defines"| N["Build Properties"]
    F -->|"Specifies"| O["Gradle Version"]
```

Sources: [build.gradle.kts](), [settings.gradle.kts](), [gradle.properties](), [gradle/wrapper/gradle-wrapper.properties]()

## settings.gradle.kts

The `settings.gradle.kts` file defines the project structure and configures the repositories for plugin resolution.

### Repository Configuration

```mermaid
graph TD
    A["pluginManagement"] --> B["repositories"]
    B --> C["mavenLocal()"]
    B --> D["mavenCentral()"]
    B --> E["google()"]
    B --> F["gradlePluginPortal()"]
    B --> G["JetBrains Repositories"]
    G --> H["kotlin/bootstrap"]
    G --> I["kotlin/temporary"]
    G --> J["kotlin/dev"]
    G --> K["kotlinx-coroutines"]
    G --> L["wasm/experimental"]
    B --> M["sonatype snapshots"]
```

The repositories are configured in the `pluginManagement` block at the top of the settings file:

[settings.gradle.kts:1-15]()

### Project Structure

The project name is set based on the directory name:

[settings.gradle.kts:19]()

The file then includes the necessary modules for the KorGE engine:

[settings.gradle.kts:28-40]()

Note the conditional inclusion of certain modules based on environment variables:

- `korge-sandbox` is included only if `DISABLE_SANDBOX` is not set to "true"
- `korge-benchmarks` is included only when not in CI or when `ENABLE_BENCHMARKS` is set to "true"

Sources: [settings.gradle.kts]()

## build.gradle.kts

The root build script initializes the project and defines tasks for building and publishing artifacts.

### Root Project Initialization

The project is initialized by the `RootKorlibsPlugin`:

[build.gradle.kts:10]()

### Build Tasks

The file defines several important tasks:

1. `checkModulePublication` - Verifies the published module artifacts include the necessary platform targets:

[build.gradle.kts:13-25]()

2. Artifact generation tasks:
   - `copyArtifactsToDirectory` - Copies artifacts to a build directory
   - `generateArtifactsZip` - Creates a ZIP archive of artifacts
   - `generateArtifactsTar` - Creates a TAR archive of artifacts
   - `generateArtifactsTarZstd` - Compresses the TAR archive using Zstandard

[build.gradle.kts:63-94]()

Sources: [build.gradle.kts]()

## gradle.properties

The `gradle.properties` file contains numerous configuration properties that define how the build system operates. These are organized into logical groups:

### Memory Configuration

```mermaid
graph LR
    A["Memory Configuration"] --> B["org.gradle.jvmargs"]
    B --> C["Gradle Daemon: 2GB"]
    B --> D["Kotlin Daemon: 3GB"]
    B --> E["Heap Dump On OOM"]
```

Memory settings are crucial for native compilation:

[gradle.properties:23]()

### Platform Support Flags

```mermaid
graph TD
    A["Platform Flags"] --> B["enableKotlinNative=true"]
    A --> C["enableKotlinMobile=true"]
    A --> D["enableKotlinAndroid=true"]
    A --> E["enableKotlinMobileTvos=true"]
    A --> F["enableMetalPlayground=false"]
    A --> G["enabledSandboxResourceProcessor=true"]
```

These flags control which platforms are enabled in the build:

[gradle.properties:5-11]()

### Gradle Performance Settings

```mermaid
graph TD
    A["Performance Settings"] --> B["org.gradle.daemon=true"]
    A --> C["org.gradle.parallel=true"]
    A --> D["org.gradle.caching=true"]
    A --> E["kotlin.incremental.useClasspathSnapshot=true"]
```

Performance settings to optimize build speed:

[gradle.properties:60-69]()

### Project Metadata

The file also defines project metadata:

[gradle.properties:38-43]()

Sources: [gradle.properties]()

## Gradle Wrapper Configuration

The Gradle wrapper ensures consistent builds across different development environments by using a specific Gradle version.

### gradle-wrapper.properties

The wrapper is configured to use Gradle 8.10:

[gradle/wrapper/gradle-wrapper.properties:1-7]()

### Wrapper Scripts

The wrapper scripts (`gradlew` for Unix/Mac and `gradlew.bat` for Windows) allow running Gradle commands without having Gradle installed on the system:

- [gradlew]() - Shell script for Unix-based systems
- [gradlew.bat]() - Batch script for Windows

Sources: [gradle/wrapper/gradle-wrapper.properties](), [gradlew](), [gradlew.bat]()

## Build Process Flow

The following diagram illustrates the high-level build process flow in KorGE:

```mermaid
flowchart TD
    A["./gradlew build"] --> B["Parse settings.gradle.kts"]
    B --> C["Initialize Project Structure"]
    C --> D["Apply RootKorlibsPlugin"]
    D --> E["Configure Platform Targets"]
    E --> F["Resolve Dependencies"]
    F --> G["Compile Code for Targets"]
    G --> H["Run Tests"]
    H --> I["Package Artifacts"]
    I --> J["Generate Distribution Archives"]
    
    K["build.gradle.kts"] --> D
    L["gradle.properties"] --> E
    M["settings.gradle.kts"] --> B
```

Sources: [build.gradle.kts](), [settings.gradle.kts](), [gradle.properties]()

## Repository Configuration

Maven repositories for dependency resolution are configured in both `settings.gradle.kts` and `gradle/repositories.settings.gradle`:

[gradle/repositories.settings.gradle:3-14]()

This ensures that all dependencies, including Kotlin's experimental WASM support and snapshot versions, can be resolved.

Sources: [settings.gradle.kts](), [gradle/repositories.settings.gradle]()

## Important Properties and Their Effects

The following table summarizes some of the most important properties in `gradle.properties` and their effects on the build:

| Property | Value | Effect |
|----------|-------|--------|
| `version` | `999.0.0.999` | Development version number |
| `android.useAndroidX` | `true` | Enables AndroidX support |
| `enableKotlinNative` | `true` | Enables Kotlin/Native targets |
| `enableKotlinAndroid` | `true` | Enables Android target |
| `org.gradle.jvmargs` | `-Xmx2g -Dkotlin.daemon.jvm.options="-Xmx3g"` | Sets memory limits for Gradle and Kotlin daemon |
| `org.gradle.daemon` | `true` | Keeps Gradle daemon running between builds |
| `org.gradle.parallel` | `true` | Enables parallel task execution |
| `org.gradle.caching` | `true` | Enables build cache |
| `kotlin.incremental.useClasspathSnapshot` | `true` | Enables new incremental compilation approach |
| `kotlin.mpp.applyDefaultHierarchyTemplate` | `false` | Disables default hierarchy template for multiplatform |

Sources: [gradle.properties]()

## Network Configuration

The `gradle.properties` file also contains settings to handle network timeouts and retries for dependency resolution:

[gradle.properties:31-35]()

These settings are particularly useful when dealing with large dependencies or unstable network connections.

Sources: [gradle.properties]()

## Conclusion

KorGE's Gradle configuration provides a robust foundation for multiplatform development. The configuration files work together to define the project structure, enable the appropriate platforms, optimize build performance, and ensure consistent builds across different environments.

Understanding these core configuration files is essential for working with KorGE, as they control how the entire build system functions. For more specific information about how dependencies are managed, see [Dependency Management](#2.3).

---

# Page: Korge Gradle Plugin

# Korge Gradle Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



The Korge Gradle Plugin is the core build system component for the Korge game engine ecosystem. It provides a powerful DSL for configuring multi-platform game projects, enabling developers to target JVM, JavaScript, WebAssembly, Android, and iOS platforms from a single Kotlin codebase. This page covers the plugin's architecture, configuration options, and core functionality.

For information about specific dependency management features, see [Dependency Management](#2.3).

## Plugin Architecture

The Korge Gradle Plugin consists of several interconnected components that work together to configure and build Korge projects.

```mermaid
graph TD
    A["Gradle Build"] --> B["Korge Gradle Plugin"]
    B --> C["KorgeExtension DSL"]
    C --> D["Target Configurators"]
    C --> E["Resource Processors"]
    C --> F["Version Management"]
    
    D --> D1["JVM Configurator"]
    D --> D2["JavaScript Configurator"]
    D --> D3["WebAssembly Configurator"]
    D --> D4["Android Configurator"]
    D --> D5["iOS Configurator"]
    
    E --> E1["Resource Processing Pipeline"]
    E --> E2["Generated Resources"]
    
    F --> F1["Version Substitutions"]
    F --> F2["Artifact Substitutions"]
```

Sources: [korge-gradle-plugin/build.gradle.kts:28-66](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:86-134]()

The plugin is organized into several key components:

1. **Plugin Registration** - Registers multiple plugins with the Gradle plugin system
2. **KorgeExtension** - Provides the DSL for configuration
3. **Target Configurators** - Platform-specific build configurations
4. **Resource Processors** - Processes and transforms game resources
5. **Version Management** - Ensures compatible dependencies

## Plugin Registration and Usage

The Korge Gradle Plugin registers several plugins with different roles:

| Plugin ID | Implementation Class | Purpose |
|-----------|----------------------|---------|
| `com.soywiz.korge` | `korlibs.korge.gradle.KorgeGradlePlugin` | Main plugin for Korge game projects |
| `com.soywiz.korge.library` | `korlibs.korge.gradle.KorgeLibraryGradlePlugin` | For creating Korge libraries |
| `com.soywiz.korge.kotlinplugin` | `korlibs.korge.kotlin.plugin.KorgeKotlinCompilerPlugin` | Kotlin compiler plugin integration |
| `com.soywiz.kproject` | `com.soywiz.kproject.KProjectPlugin` | Sourcecode & git-based dependencies |
| `com.soywiz.kproject.root` | `com.soywiz.kproject.KProjectRootPlugin` | Root configuration for KProject |

Sources: [korge-gradle-plugin/build.gradle.kts:28-66]()

To use the plugin in a Korge project, add it to your `build.gradle.kts`:

```kotlin
plugins {
    id("com.soywiz.korge") version "4.0.0"
}

korge {
    id = "com.example.game"
    name = "My Game"
    
    // Configure target platforms
    targetJvm()
    targetJs()
}
```

## KorgeExtension DSL

The core of the plugin is the KorgeExtension class, which provides a rich DSL for configuring Korge projects.

```mermaid
classDiagram
    class KorgeExtension {
        +String id
        +String name
        +String version
        +Int versionCode
        +Orientation orientation
        +DisplayCutout displayCutout
        +Boolean fullscreen
        +File icon
        +File banner
        
        +targetJvm()
        +targetJs()
        +targetWasmJs()
        +targetAndroid()
        +targetIos()
        +targetDefault()
        +targetAll()
        
        +addResourceProcessor()
        +dependencyMulti()
        +androidPermission()
        +config()
    }
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:86-724]()

### Key Configuration Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | String | Application ID (e.g., "com.example.game") |
| `name` | String | Game name |
| `version` | String | Version string |
| `versionCode` | Int | Version code (for Android) |
| `orientation` | Orientation | Screen orientation (DEFAULT, LANDSCAPE, PORTRAIT) |
| `displayCutout` | DisplayCutout | Display cutout handling (DEFAULT, SHORT_EDGES, NEVER, ALWAYS) |
| `fullscreen` | Boolean? | Whether to run in fullscreen mode |
| `icon` | File | Game icon file |
| `banner` | File | Game banner image |

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:382-486]()

### Target Platform Configuration

The KorgeExtension provides methods to configure target platforms:

```mermaid
graph TD
    A["korge { ... }"] --> B["targetJvm()"]
    A --> C["targetJs()"]
    A --> D["targetWasmJs()"]
    A --> E["targetAndroid()"]
    A --> F["targetIos()"]
    A --> G["targetDefault()"]
    A --> H["targetAll()"]
    
    G --> G1["Environment Detection"]
    G1 --> B
    G1 --> C
    G1 --> E
    G1 --> F
    
    H --> B
    H --> C
    H --> D
    H --> E
    H --> F
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:243-351]()

- `targetJvm()` - Configures JVM target
- `targetJs()` - Configures JavaScript target
- `targetWasmJs()` - Configures WebAssembly target
- `targetAndroid()` - Configures Android target
- `targetIos()` - Configures iOS target (only on macOS)
- `targetDefault()` - Configures targets based on environment variables and Gradle properties
- `targetAll()` - Configures all supported platforms

### Android-specific Configuration

The extension provides many Android-specific configuration options:

```kotlin
korge {
    // Android SDK configuration
    androidSdk(compileSdk = 33, minSdk = 21, targetSdk = 33)
    
    // Android permissions
    androidPermission("android.permission.INTERNET")
    
    // Android manifest customization
    androidManifestChunk("<uses-feature android:name=\"android.hardware.touchscreen\" android:required=\"false\" />")
    androidManifestApplicationChunk("<meta-data android:name=\"example\" android:value=\"value\" />")
    
    // Android custom attributes
    androidCustomApplicationAttribute("android:usesCleartextTraffic", "true")
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:519-603]()

## Resource Processing System

The plugin includes a powerful resource processing system that transforms game resources during the build process.

```mermaid
flowchart TD
    A["Resource Files"] --> B["KorgeResourceProcessor"]
    B --> C["Processed Resources"]
    C --> D["Platform-specific Resources"]
    D --> E["Final Build Artifacts"]
    
    F["korge.addResourceProcessor()"] --> B
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:16-193](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:367-371]()

Resource processors can be registered through the DSL:

```kotlin
korge {
    addResourceProcessor(MyCustomResourceProcessor())
}
```

The processors transform resources in the `src/commonMain/resources` directory and make them available to all target platforms.

## Plugin Implementation

The Korge Gradle Plugin builds on Kotlin's Multiplatform Plugin to create a seamless development experience for game developers.

```mermaid
flowchart TD
    A["Gradle Project"] --> B["Kotlin Multiplatform Plugin"]
    A --> C["Korge Gradle Plugin"]
    
    C --> D["KorgeExtension"]
    D --> E["Target Configuration"]
    
    E --> F["KMP Source Sets"]
    F --> F1["common"]
    F --> F2["concurrent"]
    F --> F3["jvmAndroid"]
    F --> F4["jvm"]
    F --> F5["android"]
    F --> F6["js"]
    F --> F7["wasmJs"]
    F --> F8["native/*"]
    
    D --> G["Task Configuration"]
    G --> G1["Resource Processing Tasks"]
    G --> G2["Run Tasks"]
    G --> G3["Package Tasks"]
```

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:63-211](), [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:230-505]()

The plugin creates a hierarchy of Kotlin source sets to manage code across platforms:

- `common` - Code shared across all platforms
- `concurrent` - Code for platforms supporting concurrency
- `jvmAndroid` - Code shared between JVM and Android
- Platform-specific source sets (jvm, android, js, wasmJs, etc.)

## Target Configuration

Each target platform has its own configuration function that sets up the necessary Kotlin multiplatform configuration, tasks, and resources.

### JVM Target

When you call `targetJvm()`, the plugin:

1. Configures the Kotlin JVM target
2. Sets up resource processing 
3. Creates run tasks with the appropriate JVM arguments

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/JavaExec.kt:1-205]()

### JavaScript Target

When you call `targetJs()`, the plugin:

1. Configures the Kotlin JS target with IR compiler
2. Sets up JavaScript-specific resource processing
3. Integrates with esbuild for optimized JavaScript builds
4. Creates development and production builds

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:19-184](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145]()

### Android Target

When you call `targetAndroid()`, the plugin:

1. Configures the Android application or library
2. Generates the Android manifest
3. Sets up Android resource processing
4. Creates tasks for installing and running on devices/emulators

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:18-231](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt:12-313]()

### iOS Target

When you call `targetIos()`, the plugin (only on macOS):

1. Configures Kotlin/Native targets for iOS
2. Sets up iOS-specific resource processing
3. Creates tasks for iOS device and simulator deployment

## Version and Artifact Management

The plugin includes sophisticated version and artifact management to ensure compatibility between Korge components.

```mermaid
flowchart LR
    A["korge {}"] --> B["versionSubstitutions"]
    A --> C["artifactSubstitution"]
    
    B --> D["Enforce Compatible Versions"]
    C --> E["Remap Legacy Artifacts"]
    
    D --> F["Final Dependencies"]
    E --> F
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:405-442]()

The plugin automatically substitutes:
- Version numbers to ensure compatible Korge components
- Legacy artifact coordinates to their current equivalents

## KProject Integration

The Korge Gradle Plugin integrates with KProject, a system for managing source code and Git-based dependencies.

```mermaid
flowchart TD
    A["Korge Project"] --> B["KProject Plugin"]
    B --> C["Git Repository Dependencies"]
    B --> D["Source Code Dependencies"]
    C --> E["Source Code Resolution"]
    D --> E
    E --> F["Kotlin Multiplatform Project"]
```

Sources: [korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt:15-212]()

KProject enables:
- Using Git repositories as dependencies
- Including source code directly in your project
- Creating complex dependency graphs with source code

## Example Usage

Here's a complete example of a Korge project configuration:

```kotlin
plugins {
    id("com.soywiz.korge") version "4.0.0"
}

korge {
    id = "com.example.game"
    name = "My Awesome Game"
    version = "1.0.0"
    
    // Target platforms
    targetJvm()
    targetJs()
    targetAndroid()
    
    // iOS only on macOS
    if (System.getProperty("os.name").contains("Mac")) {
        targetIos()
    }
    
    // Android configuration
    androidPermission("android.permission.INTERNET")
    
    // Resources
    addResourceProcessor(CustomResourceProcessor())
    
    // Dependencies
    dependencyMulti("com.example:game-library:1.0.0")
}
```

This configuration creates a multi-platform Korge game project targeting JVM, JavaScript, and Android (plus iOS on macOS), with custom resource processing and dependencies.

## Summary

The Korge Gradle Plugin provides a comprehensive system for configuring and building Korge game projects across multiple platforms. Through its rich DSL, it simplifies the complexity of multi-platform development, allowing game developers to focus on creating their games rather than managing build configurations.

The plugin's architecture is designed to be flexible and extensible, enabling custom resource processing, platform-specific configurations, and integration with other systems like KProject for advanced dependency management.

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle/libs.versions.toml
- gradle/repositories.settings.gradle
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts

</details>



This page documents how dependencies are managed and resolved in the KorGE engine. It covers the version management system, dependency declaration APIs, platform-specific dependencies, version substitution mechanisms, and repository configuration.

## Dependency Version Management

KorGE uses Gradle's version catalog feature to centrally manage dependency versions. The catalog is defined in `gradle/libs.versions.toml`, which contains three main sections:

- `[versions]`: Defines version numbers for reuse
- `[libraries]`: Defines library coordinates with references to versions
- `[bundles]`: Defines groups of libraries that can be used together

```mermaid
flowchart LR
    A["gradle/libs.versions.toml"] --> B["[versions]"]
    A --> C["[libraries]"]
    A --> D["[bundles]"]
    
    B --> B1["kotlin = '2.0.20'"]
    B --> B2["kotlinx-coroutines = '1.9.0-RC.2'"]
    B --> B3["kotlinx-serialization = '1.7.1'"]
    
    C --> C1["kotlinx-coroutines-core = {...}"]
    C --> C2["kotlin-gradle-plugin = {...}"]
    C --> C3["korlibs-audio = {...}"]
    
    D --> D1["kotlin-test Bundle"]
    D --> D2["korlibs-all Bundle"]
```

This catalog is then referenced in dependency declarations using the `libs` accessor:

```
dependencies {
    commonMainApi(libs.bundles.korlibs.all)
    commonMainApi(libs.kotlinx.atomicfu)
    commonMainApi(libs.kotlinx.coroutines.core)
}
```

Sources: [gradle/libs.versions.toml:1-66](), [korge-core/build.gradle.kts:13-31]()

## KorgeExtension Dependency APIs

The KorGE Gradle plugin provides an extension with several dependency management methods. These are defined in the `KorgeExtension` class and provide a simplified API for handling multiplatform dependencies.

```mermaid
classDiagram
    class KorgeExtension {
        +dependencyMulti(group, name, version, targets)
        +dependencyMulti(dependency, targets)
        +addDependency(config, notation)
        +plugin(name, args)
        +androidGradleDependency(dependency)
        +serialization()
        +serializationJson()
        -versionSubstitutions: Map
        -artifactSubstitution: Map
    }
```

### Key Dependency APIs

1. `dependencyMulti`: Adds a dependency across multiple platform targets
2. `plugin`: Registers a KorGE plugin dependency
3. `addDependency`: Adds a dependency to a specific configuration
4. `androidGradleDependency`: Adds an Android-specific dependency

Example usage:
```kotlin
korge {
    // Add dependency to all platforms
    dependencyMulti("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.7.1")
    
    // Enable serialization plugin and add JSON library
    serializationJson()
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:646-660](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:359-364]()

## Dependency Resolution Flow

The following diagram illustrates the dependency resolution process in KorGE:

```mermaid
flowchart TD
    A["Project Configuration"] --> B["KorgeExtension Setup"]
    B --> C["Dependency Declaration"]
    C --> D["Version Substitution Check"]
    D --> E["Artifact Substitution Check"]
    E --> F["Repository Resolution"]
    F --> G["Platform-Specific Compilation"]
    
    C --> C1["dependencyMulti()"]
    C --> C2["plugin()"]
    C --> C3["addDependency()"]
    
    D --> D1["Check versionSubstitutions Map"]
    E --> E1["Check artifactSubstitution Map"]
    
    F --> F1["Maven Local"]
    F --> F2["Maven Central"]
    F --> F3["Google Maven"]
    F --> F4["JetBrains Repositories"]
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:404-434](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt:1-29]()

## Platform-specific Dependencies

KorGE supports multiple platforms through Kotlin Multiplatform. Dependencies can be configured differently for each target platform.

### Target Configuration

```mermaid
flowchart TD
    A["KorgeExtension"] --> B["targetJvm()"]
    A --> C["targetJs()"]
    A --> D["targetWasmJs()"]
    A --> E["targetAndroid()"]
    A --> F["targetIos()"]
    A --> G["targetDefault()"]
    A --> H["targetAll()"]
    
    B --> I["JVM Dependencies"]
    C --> J["JavaScript Dependencies"]
    D --> K["WebAssembly Dependencies"]
    E --> L["Android Dependencies"]
    F --> M["iOS Dependencies"]
    
    L --> L1["androidGradleDependency()"]
    L --> L2["androidGradlePlugin()"]
    L --> L3["androidManifestChunk()"]
```

Each target configuration method configures the appropriate Kotlin Multiplatform target and sets up platform-specific dependencies and configurations.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:247-351](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:56-61]()

## Source Sets and Dependency Scope

KorGE organizes code into source sets to isolate platform-specific code and dependencies:

```mermaid
flowchart TD
    A["common SourceSet"] --> B["concurrent SourceSet"]
    A --> C["js SourceSet"]
    A --> D["wasmJs SourceSet"]
    
    B --> E["jvmAndroid SourceSet"]
    B --> F["native SourceSet"]
    
    E --> G["jvm SourceSet"]
    E --> H["android SourceSet"]
    
    F --> I["posix SourceSet"]
    I --> J["apple SourceSet"]
    J --> K["ios SourceSet"]
    
    A -.-> A1["common dependencies"]
    G -.-> G1["JVM-specific dependencies"]
    C -.-> C1["JS-specific dependencies"]
    H -.-> H1["Android-specific dependencies"]
    K -.-> K1["iOS-specific dependencies"]
```

Dependencies added to a particular source set only affect that platform and any source sets that depend on it. For example, dependencies added to `common` are available to all platforms, while dependencies added to `jvm` are only available to the JVM target.

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:382-498]()

## Version Substitution System

KorGE includes a version substitution system that allows changing dependency versions or replacing entire dependencies with alternative implementations:

```mermaid
flowchart LR
    A["Dependency Declaration"] --> B["versionSubstitutions Check"]
    B -- "Match found" --> C["Apply version override"]
    B -- "No match" --> D["artifactSubstitution Check"]
    D -- "Match found" --> E["Replace with alternative artifact"]
    D -- "No match" --> F["Original dependency used"]

    subgraph "KorgeExtension"
    Z1["versionSubstitution(groupName, version)"]
    Z2["artifactSubstitution(groupName, newGroupNameVersion)"]
    end
```

This system allows for easier migration when libraries are renamed or when specific versions need to be enforced across a project.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:404-444](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:436-444]()

## KProject System

KorGE includes a KProject system for managing source code and git-based dependencies. This is implemented through the `KProjectPlugin`:

```mermaid
classDiagram
    class KProjectPlugin {
        +apply(Project)
        -defineStandardRepositories()
        -configureSourceSets()
    }
    
    class KProjectSettingsPlugin {
        +apply(Settings)
    }
    
    class NewKProjectModel {
        +dependencies: List
        +plugins: List
        +name: String
        +testDependencies: List
    }
    
    class NewKProjectGradleGenerator {
        +generate(path): List~ProjectRef~
    }
    
    KProjectPlugin --> NewKProjectModel: uses
    KProjectPlugin --> NewKProjectGradleGenerator: uses
```

The KProject system allows declaring dependencies in a `kproject.yml` file, which can reference:

1. Maven dependencies with platform targeting
2. Local project dependencies
3. Git repositories with specific commits or branches

Example `kproject.yml`:
```yaml
dependencies:
- maven::common::org.jetbrains.kotlinx:kotlinx-coroutines-core:1.7.1
- https://github.com/example/library.git#commit
```

Sources: [korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt:1-213](), [korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt:1-174]()

## Repository Configuration

KorGE configures several repositories for dependency resolution:

```mermaid
flowchart TD
    A["configureRepositories()"] --> B["mavenLocal()"]
    A --> C["mavenCentral()"]
    A --> D["google()"]
    A --> E["gradlePluginPortal()"]

    subgraph "If Using Dev Kotlin Version"
        A --> F["JetBrains Space Repositories"]
        F --> F1["kotlin/p/kotlin/bootstrap"]
        F --> F2["kotlin/p/kotlin/dev"]
        F --> F3["kotlin/p/wasm/experimental"]
        F --> F4["kotlinx-coroutines/maven"]
    end
```

The repository configuration prioritizes local dependencies (through mavenLocal()), then checks Maven Central and Google's Maven repository before looking in JetBrains' repositories for Kotlin development versions.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt:1-29](), [gradle/repositories.settings.gradle:1-15]()

## Multiplatform Dependency Resolution

When resolving dependencies for multiplatform projects, KorGE uses different configurations for each target platform:

| Platform | Configuration Examples | Description |
|----------|------------------------|-------------|
| Common   | `commonMainApi`, `commonMainImplementation` | Dependencies available to all platforms |
| JVM      | `jvmMainApi`, `jvmMainImplementation` | JVM-specific dependencies |
| JS       | `jsMainApi`, `jsMainImplementation` | JavaScript-specific dependencies |
| Android  | `androidMainApi`, `androidMainImplementation` | Android-specific dependencies |
| iOS      | `iosArm64MainApi`, `iosX64MainImplementation` | iOS-specific dependencies |
| WebAssembly | `wasmJsMainApi`, `wasmJsMainImplementation` | WebAssembly-specific dependencies |

These configurations are automatically created by the Kotlin Multiplatform plugin and extended by KorGE to provide a more streamlined development experience.

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:382-498](), [korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt:137-172]()

## Android-Specific Dependencies

Android dependencies require special handling due to the Android Gradle Plugin integration:

```mermaid
flowchart LR
    A["KorgeExtension"] --> B["androidGradlePlugin()"]
    A --> C["androidGradleClasspath()"]
    A --> D["androidGradleDependency()"]
    A --> E["androidManifestChunk()"]
    A --> F["androidPermission()"]
    
    B --> G["Add Plugin to androidGradlePlugins Set"]
    C --> H["Add Dependency to androidGradleClasspaths Set"]
    D --> I["Add Dependency to androidGradleDependencies Set"]
    E --> J["Add XML to androidManifestChunks Set"]
    F --> K["Add Permission to Manifest"]
```

These Android-specific dependency methods are used to properly configure the Android build, including adding Gradle plugins, dependencies, and manifest entries.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:584-614](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:56-67]()

## Build System Integration

The dependency management system is deeply integrated with the overall build system:

```mermaid
flowchart TD
    A["RootKorlibsPlugin"] --> B["initPlugins()"]
    A --> C["initAllRepositories()"]
    A --> D["initKMM()"]
    A --> E["initPublishing()"]
    
    B --> B1["Apply Kotlin Multiplatform Plugin"]
    B --> B2["Apply Maven Publish Plugin"]
    B --> B3["Apply Signing Plugin"]
    
    C --> C1["Configure Repositories"]
    
    D --> D1["Configure Platform Targets"]
    D --> D2["Configure Source Sets"]
    D --> D3["Configure Dependencies"]
    
    E --> E1["Configure Publication"]
    E --> E2["Configure Signing"]
```

The RootKorlibsPlugin handles initialization of plugins, repositories, Kotlin Multiplatform targets, and publishing configuration, which all work together to create a seamless dependency management experience.

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:33-505](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt:1-29]()

---

# Page: Multiplatform Support

# Multiplatform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



This document explains how KorGE enables cross-platform game development using Kotlin Multiplatform, allowing developers to write code once and deploy to multiple platforms. It covers the architecture, configuration, and platform-specific details of KorGE's multiplatform capabilities.

## Overview of Supported Platforms

KorGE currently supports the following platforms:

| Platform | Description | Configuration Method |
|----------|-------------|---------------------|
| JVM | Desktop applications for Windows, macOS, and Linux | `targetJvm()` |
| JavaScript | Web browser deployment | `targetJs()` |
| WebAssembly | Enhanced browser performance with WASM | `targetWasmJs()` |
| Android | Mobile applications | `targetAndroid()` |
| iOS | Mobile applications via Kotlin/Native | `targetIos()` |

## Multiplatform Architecture

KorGE leverages Kotlin Multiplatform to provide a consistent development experience across platforms while handling platform-specific requirements behind the scenes.

```mermaid
flowchart TD
    A["KorGE Multiplatform System"] --> B["Kotlin Multiplatform Plugin"]
    A --> C["Platform-Specific Targets"]
    A --> D["Shared Source Sets"]
    A --> E["Resource Processing"]

    B --> B1["KorgeExtension DSL"]
    B --> B2["Build Configuration"]

    C --> C1["jvm/JvmMainClass"]
    C --> C2["js/KotlinJsCompiler"]
    C --> C3["wasmJs/Browser"]
    C --> C4["androidTarget/MainActivity"]
    C --> C5["ios/KotlinNativeTarget"]

    D --> D1["common/KorgeCore"]
    D --> D2["concurrent/KorgeAsync"]
    D --> D3["platformSpecific/PlatformImpl"]

    E --> E1["KorgeResourceProcessor"]
    E --> E2["platform-specific-resources"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:290-505]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:246-350]()

## Platform Target Configuration

KorGE provides a simple, declarative DSL for configuring which platforms your project should support. This configuration is typically done in the `build.gradle.kts` file.

### Enabling Specific Platforms

```kotlin
korge {
    // Enable specific platforms individually
    targetJvm()
    targetJs()
    targetWasmJs()
    targetAndroid()
    targetIos()
    
    // Or enable all platforms at once
    targetAll()
    
    // Or use environment-based configuration
    targetDefault()
}
```

The `targetDefault()` method uses properties from `gradle.properties` or environment variables to determine which platforms to enable:

```kotlin
val newDesktopEnabled get() = project.findProperty("korge.enable.desktop") == "true" || System.getenv("KORGE_ENABLE_DESKTOP") == "true"
val newAndroidEnabled get() = project.findProperty("korge.enable.android") == "true" || System.getenv("KORGE_ENABLE_ANDROID") == "true"
val newIosEnabled get() = project.findProperty("korge.enable.ios") == "true" || System.getenv("KORGE_ENABLE_IOS") == "true"
val newJsEnabled get() = project.findProperty("korge.enable.js") == "true" || System.getenv("KORGE_ENABLE_JS") == "true"
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:246-351]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:458-463]()

## Source Set Hierarchy

KorGE uses a sophisticated source set hierarchy to share code across platforms while allowing platform-specific implementations where needed.

```mermaid
flowchart TD
    common["common"] --> concurrent["concurrent"]
    common --> js["js"]
    common --> wasmJs["wasmJs"]
    
    concurrent --> jvmAndroid["jvmAndroid"]
    concurrent --> native["native"]
    
    jvmAndroid --> jvm["jvm"]
    jvmAndroid --> android["android"]
    
    native --> posix["posix"]
    posix --> apple["apple"]
    apple --> darwin["darwin"]
    darwin --> darwinMobile["darwinMobile"]
    darwinMobile --> iosTvos["iosTvos"]
    iosTvos --> ios["ios"]
    iosTvos --> tvos["tvos"]
    
    ios --> iosArm64["iosArm64"]
    ios --> iosX64["iosX64"]
    ios --> iosSimulatorArm64["iosSimulatorArm64"]
```

This hierarchy determines where you put your code:

- `commonMain` - All shared code that works on all platforms
- `concurrentMain` - Code for platforms supporting concurrency (excluding JavaScript)
- `jvmAndroidMain` - Shared code for JVM and Android platforms
- `jvmMain` - JVM-specific code
- `androidMain` - Android-specific code
- `jsMain` - JavaScript-specific code
- `wasmJsMain` - WebAssembly-specific code
- `nativeMain` through `iosMain` - Hierarchy for iOS and other native platforms

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:382-499]()

## Platform-Specific Implementation Details

### JVM Target

The JVM target configures your project for desktop platforms (Windows, macOS, Linux) using the JVM.

```kotlin
fun targetJvm() {
    target("jvm") {
        project.configureJvm(projectType)
    }
}
```

This sets up:
- Application entry point (`jvmMainClassName`)
- Java version configuration
- Resource processing for JVM
- JVM-specific tasks like `runJvm`

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:246-251]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/JvmExt.kt]()

### JavaScript Target

The JavaScript target compiles to JavaScript for web browsers.

```kotlin
fun targetJs() {
    target("js") {
        project.configureJavaScript(projectType)
    }
}
```

JavaScript configuration includes:
- Kotlin/JS IR compiler backend
- Browser target setup
- Source maps (optional)
- ESBuild for bundling and minification
- Dev server configuration
- HTML template generation

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:253-259]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:20-96]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145]()

### WebAssembly Target

The WebAssembly target compiles to WebAssembly for better performance in browsers.

```kotlin
fun targetWasmJs(binaryen: Boolean = false) {
    if (isWasmEnabled(project)) {
        target("wasmJs") {
            project.configureWasm(projectType, binaryen)
        }
    }
}
```

WebAssembly configuration includes:
- WASM target setup
- Browser integration
- Optional Binaryen optimization

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:270-276]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:14-56]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt:7-41]()

### Android Target

The Android target builds for Android devices.

```kotlin
fun targetAndroid() {
    target("android") {
        project.configureAndroidDirect(projectType, isKorge = true)
    }
}
```

Android configuration includes:
- Android Gradle plugin setup
- SDK version configuration
- Manifest generation
- Activity creation
- Package naming and signing configuration
- Resource processing for Android

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:297-303]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:18-231]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt:10-130]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt:13-274]()

### iOS Target

The iOS target builds for iOS devices using Kotlin/Native.

```kotlin
fun targetIos() {
    target("ios") {
        if (supportKotlinNative) {
            project.configureNativeIos(projectType)
        }
    }
}
```

iOS configuration includes:
- Kotlin/Native configuration for iOS
- Xcode project generation
- iOS-specific resources processing
- Deployment tasks

Note: iOS builds only work on macOS due to Xcode requirements.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:309-315]()

## Configuration Properties

KorGE offers various configuration properties to customize your multiplatform project:

### General Configuration

```kotlin
korge {
    // Application ID (used for Android package name, etc.)
    id = "com.example.game"
    
    // Version information
    version = "1.0.0"
    versionCode = 1
    
    // Application name
    name = "My Game"
    
    // Entry point class (without the .kt extension)
    jvmMainClassName = "MainKt"
    
    // Enable/disable source maps for JavaScript
    sourceMaps = true
    
    // Game presentation
    orientation = Orientation.LANDSCAPE  // or PORTRAIT or DEFAULT
    backgroundColor = 0xff000000.toInt()
    
    // Resource processing
    autoGenerateTypedResources = true
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:147-499]()

### Android-Specific Configuration

```kotlin
korge {
    // Android SDK versions
    androidMinSdk = 21
    androidCompileSdk = 33
    androidTargetSdk = 33
    
    // Android manifest customization
    androidManifestChunk("<uses-permission android:name=\"android.permission.INTERNET\" />")
    androidManifestApplicationChunk("<meta-data android:name=\"example\" android:value=\"value\" />")
    androidCustomApplicationAttribute("android:usesCleartextTraffic", "true")
    
    // Common Android permissions
    androidPermission("android.permission.INTERNET")
    supportVibration() // Adds VIBRATE permission
    
    // Display cutout handling
    displayCutout = DisplayCutout.SHORT_EDGES // or NEVER or ALWAYS or DEFAULT
    
    // Anti-aliasing level
    androidMsaa = 4
    
    // Android build configuration
    androidLibrary = false
    
    // Signing configuration
    androidReleaseSignStoreFile = "keystore.jks"
    androidReleaseSignStorePassword = "password"
    androidReleaseSignKeyAlias = "key"
    androidReleaseSignKeyPassword = "password"
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:519-607]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:18-231]()

### JavaScript and WebAssembly Configuration

```kotlin
korge {
    // Enable source maps
    sourceMaps = true
    
    // ESBuild version for JavaScript bundling
    esbuildVersion = "0.21.5"
    
    // Web server configuration for development
    webBindAddress = "0.0.0.0"
    webBindPort = 8080
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:402-480]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145]()

## Environment Detection

KorGE determines which development environment you're using based on a combination of properties and environment variables:

```kotlin
// In gradle.properties
enableKotlinNative=true
enableKotlinMobile=true
enableKotlinAndroid=true

# Platform-specific enabling
korge.enable.desktop=true
korge.enable.android=true
korge.enable.ios=true
korge.enable.js=true
```

Environment variables can also be used:
- `KORGE_ENABLE_DESKTOP`
- `KORGE_ENABLE_ANDROID`
- `KORGE_ENABLE_IOS`
- `KORGE_ENABLE_JS`

The Android SDK path is detected automatically from common locations or can be specified with:
- `android.sdk.path` property
- `ANDROID_SDK_ROOT` environment variable
- `local.properties` file with `sdk.dir` property

Sources:
- [gradle.properties:7-11]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:458-463]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt:8-59]()

## Dependency Management

KorGE provides specialized methods for managing dependencies across platforms:

```kotlin
korge {
    // Add dependency to all platforms
    dependencyMulti("com.example:library:1.0.0")
    
    // Add with explicit group, name, version
    dependencyMulti("com.example", "library", "1.0.0")
    
    // Add a project dependency
    dependencyProject(":shared-module")
    
    // Version substitution for specific libraries
    versionSubstitution("com.example:library", "1.2.3")
    
    // Artifact substitution (redirecting dependencies)
    artifactSubstitution("old.group:library", "new.group:library:1.0.0")
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:635-660]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:405-434]()

## Resource Processing

KorGE processes resources for each platform, ensuring they're available in the correct format:

```mermaid
flowchart LR
    A["Source Resources"] --> B["KorgeProcessResources"]
    B --> C["Platform Resources"]
    
    A --> A1["commonMain/resources"]
    A --> A2["platformMain/resources"]
    
    B --> B1["KorgeResourceProcessor"]
    B --> B2["Platform-specific transformations"]
    
    C --> C1["JVM: processResources"]
    C --> C2["JS: jsProcessResources"]
    C --> C3["Android: assets"]
    C --> C4["iOS: resources"]
```

You can add custom resource processors:

```kotlin
korge {
    addResourceProcessor(myCustomProcessor)
}
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:16-193]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:367-371]()

## KProject Integration

For more complex projects, KorGE integrates with the KProject plugin, which provides additional features for managing multiplatform dependencies:

```kotlin
plugins {
    id("com.soywiz.kproject")
}
```

This automatically configures Kotlin Multiplatform for different targets based on the contents of `deps.kproject.yml` or similar configuration files.

Sources:
- [korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt:15-203]()

## Platform Detection in Code

Within your Kotlin code, you can use Kotlin Multiplatform's `expect`/`actual` pattern to provide platform-specific implementations:

```kotlin
// In commonMain
expect fun getPlatformInfo(): String

// In jvmMain
actual fun getPlatformInfo(): String = "Running on JVM"

// In jsMain
actual fun getPlatformInfo(): String = "Running in browser"

// In androidMain
actual fun getPlatformInfo(): String = "Running on Android"

// In iosMain
actual fun getPlatformInfo(): String = "Running on iOS"
```

## Building and Running

KorGE configures various tasks for building and running on each platform:

| Platform | Build Task | Run Task |
|----------|------------|----------|
| JVM | `jvmJar` | `runJvm` |
| JavaScript | `jsBrowserProductionWebpack` | `jsRun` |
| WebAssembly | `wasmJsBrowserProductionRun` | `runWasmJs` |
| Android | `installDebug` | `runAndroidDebug` |
| iOS | `linkDebugExecutableIos` | (must run through Xcode) |

Additionally, there are test tasks for each platform:
- `jvmTest`
- `jsTest`
- `wasmJsTest`
- `androidTest`
- `iosTest`

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:618-716]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt:13-110]()

## Version Compatibility

KorGE manages version compatibility with different Kotlin tools through a central `BuildVersions` object:

```kotlin
object BuildVersions {
    const val KOTLIN = "2.0.20"
    const val COROUTINES = "1.9.0-RC.2"
    const val KOTLIN_SERIALIZATION = "1.7.1"
    const val NODE_JS = "20.12.1"
    const val ANDROID_BUILD = "8.2.2"
    // ...
}
```

These versions are used consistently across all platform configurations to ensure compatibility.

Sources:
- [buildSrc/build.gradle.kts:117-136]()
- [gradle/libs.versions.toml:1-62]()

## Conclusion

KorGE's multiplatform support enables developers to create games for multiple platforms from a single codebase, with a focus on simplifying the complexities of cross-platform development. By leveraging Kotlin Multiplatform and providing a unified API, KorGE makes it possible to write your game once and deploy it everywhere.

For platform-specific customizations, refer to the following pages:
- [JVM & Desktop Targets](#3.1)
- [JavaScript & WASM Targets](#3.2)
- [Mobile Targets](#3.3)

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:33-616]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:86-724]()
- [gradle.properties:1-81]()

---

# Page: JVM & Desktop Targets

# JVM & Desktop Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



This page explains how to configure and use the JVM target in KorGE for creating desktop applications on Windows, macOS, and Linux. The JVM target is one of the primary targets supported by KorGE's multiplatform capabilities and serves as the foundation for desktop applications.

## JVM Target Overview

The JVM target enables running KorGE applications on any system with a Java Virtual Machine. Unlike other targets that may require specific configurations per platform, the JVM target is platform-agnostic and provides a consistent runtime environment across operating systems.

**Title: JVM Target Architecture in KorGE**
```mermaid
flowchart TD
    A["KorGE Project"] --> B["KorgeExtension DSL"]
    B --> |"targetJvm()"| C["JVM Target Configuration"]
    C --> D["Kotlin JVM Compilation"]
    C --> E["Resource Processing"]
    C --> F["Run Configuration"]
    D --> G["Desktop Application"]
    E --> G
    F --> G
    G --> H1["Windows"]
    G --> H2["macOS"]
    G --> H3["Linux"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:243-251]()
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:93-100]()

## Configuring the JVM Target

The JVM target is enabled by adding the `targetJvm()` method in your KorGE configuration. This is typically done in your project's `build.gradle.kts` file:

```kotlin
korge {
    targetJvm()
}
```

By default, KorGE will automatically enable the JVM target, even if not explicitly specified, when using the `targetDefault()` method.

**Title: JVM Target Configuration Process**
```mermaid
flowchart LR
    A["build.gradle.kts"] --> |"korge { targetJvm() }"| B["KorgeExtension"]
    B --> |"target('jvm')"| C["configureJvm"]
    C --> D["JVM Configuration Tasks"]
    D --> D1["Set Java Version"]
    D --> D2["Configure Resources"]
    D --> D3["Set Entry Point"]
    D --> D4["Create Run Tasks"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:243-251]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt:147-162]()

### JVM-Specific Settings

You can customize the JVM target with several settings:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| `jvmTarget` | Java version compatibility | "21" |
| `jvmMainClassName` | Entry point class name | "MainKt" |
| `enableConsole` | Show console window in Windows | `null` (depends on build type) |
| `javaAddOpens` | JVM module access options | System dependent |

```kotlin
korge {
    jvmTarget = "17" // Set Java 17 compatibility
    jvmMainClassName = "GameMainKt" // Custom entry point
    enableConsole = false // Hide console window
}
```

When `enableConsole` is set to `null`, the console will be shown in debug builds and hidden in release builds.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:379-380]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:450-451]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:490-491]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:471-472]()

## Resource Processing for JVM

KorGE processes resources specifically for the JVM target to ensure they are correctly packaged and accessible at runtime. This involves copying resources from source directories to output directories and performing any necessary transformations.

**Title: JVM Resource Processing Flow**
```mermaid
flowchart TD
    A["Project Resources"] --> |"KorgeGenerateResourcesTask"| B["Processing Pipeline"]
    B --> C["Processed Resources"]
    C --> D["JVM Output Directory"]
    D --> E["JAR Packaging"]
    
    subgraph "Processing Pipeline"
        B1["Resource Processors"]
        B2["Transformation"]
        B3["Optimization"]
    end
    
    B1 --> B2 --> B3
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:16-29]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:122-164]()

## Running JVM Applications

The KorGE Gradle plugin creates several tasks for running and packaging JVM applications:

| Task | Description |
|------|-------------|
| `runJvm` | Runs the application on the JVM |
| `packageJvmFatJar` | Creates a fat JAR with all dependencies |
| `jvmTest` | Runs JVM tests |
| `jvmTestFix` | Runs JVM tests with reference update |
| `jvmTestInteractive` | Runs JVM tests in interactive mode |

To run your KorGE application on the JVM, use:

```
./gradlew runJvm
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:267-286]()

## Desktop Target Changes

Historically, KorGE supported separate desktop targets using Kotlin/Native for platform-specific builds. However, this approach has been deprecated, and desktop applications are now built using the JVM target.

The deprecated methods include:

```kotlin
// Deprecated methods - do not use
korge {
    targetDesktop()      // Deprecated
    targetDesktopCross() // Deprecated
}
```

Instead, simply use `targetJvm()` for desktop applications.

**Title: Desktop Target Evolution**
```mermaid
flowchart LR
    A["Old Approach"] --> A1["targetDesktop()"]
    A --> A2["targetDesktopCross()"]
    A1 --> B["Kotlin/Native"]
    A2 --> B
    B --> C["Platform-specific Executables"]
    
    D["Current Approach"] --> D1["targetJvm()"]
    D1 --> E["JVM Target"]
    E --> F["Java Application"]
    F --> G["Cross-platform JAR"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:281-292]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt:1-45]()

## Bootstrap Configuration

For desktop applications, KorGE generates a bootstrap file that serves as the entry point for the application. This file is created by the `prepareKotlinNativeBootstrap` task and sets up the environment for running the application.

```mermaid
flowchart TD
    A["prepareKotlinNativeBootstrap Task"] --> B["Generate Bootstrap File"]
    B --> C["Bootstrap.kt"]
    C --> D["Application Entry Point"]
    D --> E["Main Function"]
    E --> F["KorGE Application"]
```

The bootstrap file typically includes:

```kotlin
import [YourEntryPoint]
fun main(args: Array<String> = arrayOf()): Unit = RootGameMain.runMain(args)
object RootGameMain {
    fun runMain() = runMain(arrayOf())
    fun runMain(args: Array<String>): Unit = korlibs.io.Korio { [YourEntryPoint]() }
}
```

Where `[YourEntryPoint]` is the function specified by `jvmMainClassName` in your KorGE configuration.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt:10-37]()

## Multiple Entry Points

KorGE supports configuring multiple entry points for your application, allowing you to have different launch configurations:

```kotlin
korge {
    entrypoint("editor", "com.myapp.EditorMainKt")
    entrypoint("player", "com.myapp.PlayerMainKt")
}
```

This creates additional run tasks for each entry point, allowing you to run different versions of your application.

Sources:
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:499-515]()

## Testing JVM Applications

KorGE sets up JVM-specific test tasks with configurations for different testing scenarios:

```mermaid
flowchart TD
    A["jvmTest"] --> B["Run Standard Tests"]
    C["jvmTestFix"] --> D["Update Test References"]
    E["jvmTestInteractive"] --> F["Interactive Tests"]
    
    A --> G["JUnit Platform"]
    C --> G
    E --> G
    G --> H["Test Results"]
```

The test tasks include:

1. `jvmTest` - Standard test execution
2. `jvmTestFix` - Tests with reference updates enabled (sets `UPDATE_TEST_REF=true`)
3. `jvmTestInteractive` - Tests with interactive mode enabled (sets `INTERACTIVE_SCREENSHOT=true`)

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:267-286]()

## Platform-Specific Considerations

When using the JVM target for desktop applications, there are some platform-specific considerations:

1. **Windows**:
   - The `enableConsole` setting controls whether a console window is shown
   - Default icon and application resources are used

2. **macOS**:
   - JVM applications can be packaged as `.app` bundles
   - Apple-specific settings can be configured

3. **Linux**:
   - Standard JVM launch
   - Required libraries are checked and installed if necessary

```mermaid
flowchart TD
    A["JVM Desktop Application"] --> B["Platform Detection"]
    B --> C["Windows"]
    B --> D["macOS"]
    B --> E["Linux"]
    
    C --> C1["Console Configuration"]
    C --> C2["Windows Resources"]
    
    D --> D1["App Bundle Creation"]
    D --> D2["macOS Resources"]
    
    E --> E1["Library Check"]
    E --> E2["Linux Resources"]
```

Sources:
- [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:184-203]()
- [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:450-451]()

## Conclusion

The JVM target in KorGE provides a solid foundation for creating cross-platform desktop applications with minimal platform-specific configuration. By leveraging the JVM's "write once, run anywhere" capability, KorGE simplifies desktop application development while still allowing for platform-specific customization when needed.

To get started with JVM development in KorGE, simply enable the JVM target in your project configuration and start building your application. The target is automatically enabled by default, so in many cases, no additional configuration is needed.

---

# Page: JavaScript & WASM Targets

# JavaScript & WASM Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



This page documents how the KorGE game engine supports web-based targets through JavaScript and WebAssembly compilation. It covers how to configure, build, and deploy KorGE applications to web browsers using both technologies.

## Overview of Web Targets in KorGE

KorGE supports two primary web deployment targets:

1. **JavaScript (JS)** - Compiles Kotlin code to JavaScript using Kotlin/JS IR compiler
2. **WebAssembly (WASM)** - Compiles Kotlin code to WebAssembly using Kotlin/Wasm compiler

These targets allow KorGE games to run in web browsers without plugins, providing cross-platform capabilities beyond desktop and mobile platforms.

## Enabling Web Targets

### Configuration in build.gradle.kts

To enable JavaScript or WebAssembly targets in a KorGE project, use the target configuration functions in the `korge` block:

```kotlin
korge {
    // Enable JavaScript target
    targetJs()
    
    // Enable WebAssembly target (optional binaryen parameter for optimization)
    targetWasmJs(binaryen = false)
}
```

Alternatively, you can use `targetDefault()` which will check environment variables to determine which targets to enable, or use `targetAll()` to enable all available targets including JS and WASM.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:246-275](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:332-351]()

## JavaScript Target Architecture

```mermaid
flowchart TD
    subgraph "JavaScript Compilation Flow"
        kotlinSource["Kotlin Source Files"] --> kotlinJsIR["Kotlin/JS IR Compiler"]
        kotlinJsIR --> jsOutput["JavaScript Output (.js/.mjs)"]
        jsOutput --> bundleStep["Bundle with esbuild/webpack"]
        resources["Resources"] --> resourceProcessor["Resource Processor"]
        resourceProcessor --> processedResources["Processed Resources"]
        processedResources --> bundleStep
        bundleStep --> finalBundle["Final JS Bundle"]
        templates["HTML Templates"] --> indexGenerator["JsCreateIndexTask"]
        indexGenerator --> indexHtml["index.html"]
        finalBundle --> webDeploy["Web Deployment"]
        indexHtml --> webDeploy
    end
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:20-98](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145]()

### JavaScript Compilation Process

1. **Kotlin to JavaScript**: The Kotlin/JS IR compiler transforms Kotlin code into JavaScript
2. **Resource Processing**: Resources are processed and copied to the output directory
3. **HTML Generation**: An HTML file is generated based on templates
4. **Bundling**: JavaScript is bundled using either esbuild or webpack

The JavaScript target is configured in the `configureJavaScript()` function in `JavaScript.kt`. This function sets up the Kotlin/JS IR compiler with appropriate options and configures the necessary Gradle tasks.

```kotlin
fun Project.configureJavaScript(projectType: ProjectType) {
    // Configuration for the JavaScript target
    gkotlin.apply {
        js(KotlinJsCompilerType.IR) {
            browser {
                binaries.executable()
            }
            // Configure compiler options
            compilations.allThis {
                kotlinOptions.apply {
                    sourceMap = korge.sourceMaps
                    suppressWarnings = korge.supressWarnings
                }
            }
            configureJsTargetOnce()
            configureJSTestsOnce()
        }
    }
    // Additional configuration...
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:20-98]()

### Bundling with esbuild

KorGE uses esbuild as the primary bundler for JavaScript assets. Esbuild is a fast JavaScript bundler that optimizes the size and performance of the final bundle.

The `configureEsbuild()` function in `Esbuild.kt` sets up the esbuild tasks:

```kotlin
fun Project.configureEsbuild() {
    // Set up esbuild configuration
    val esbuildFolder = File(...)
    val wwwFolder = File(buildDir, "www")
    
    // Configure esbuild tasks
    tasks.createThis<Exec>("browserDebugEsbuild") {
        // Debug configuration
    }
    tasks.createThis<Exec>("browserReleaseEsbuild") {
        // Release configuration with minification
    }
}
```

The esbuild version can be configured in the `korge` block using the `esbuildVersion` property (default is `0.21.5`).

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:11-145](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:100-517]()

### HTML Generation

The JavaScript target automatically generates an `index.html` file using templates. The generation is handled by the `JsCreateIndexTask` class:

```mermaid
flowchart LR
    subgraph "HTML Generation Process"
        templates["Template Files"] --> indexTask["JsCreateIndexTask"]
        customCss["custom-styles.template.css"] --> indexTask
        customHead["custom-html-head.template.html"] --> indexTask
        customBody["custom-html-body.template.html"] --> indexTask
        indexTask --> indexHtml["index.html"]
        favicon["Icon Provider"] --> indexTask
        indexTask --> favicon["favicon.ico"]
    end
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:129-184]()

## WebAssembly Target Architecture

```mermaid
flowchart TD
    subgraph "WebAssembly Compilation Flow"
        kotlinSource["Kotlin Source Files"] --> kotlinWasm["Kotlin/Wasm Compiler"]
        kotlinWasm --> wasmOutput["WASM Binary"]
        wasmOutput --> glueJs["JavaScript Glue Code"]
        resources["Resources"] --> resourceProcessor["Resource Processor"]
        resourceProcessor --> processedResources["Processed Resources"]
        glueJs --> bundleStep["Final Bundle"]
        processedResources --> bundleStep
        templates["HTML Templates"] --> indexGenerator["WasmJsCreateIndexTask"]
        indexGenerator --> indexHtml["index.html"]
        bundleStep --> webDeploy["Web Deployment"]
        indexHtml --> webDeploy
    end
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:14-55](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt:7-41]()

### WebAssembly Compilation Process

1. **Kotlin to WASM**: The Kotlin/Wasm compiler transforms Kotlin code into WebAssembly
2. **JavaScript Integration**: Generated WASM is integrated with JavaScript glue code
3. **Resource Processing**: Resources are processed and copied
4. **HTML Generation**: A special index.html file is generated for loading the WASM module

WebAssembly support is configured through the `configureWasm()` function:

```kotlin
fun Project.configureWasm(projectType: ProjectType, binaryen: Boolean = false) {
    // Configure the WASM target
    configureWasmTarget(executable = true, binaryen = binaryen)
    
    // Set up HTML index for WASM
    val wasmJsCreateIndex = project.tasks.createThis<WasmJsCreateIndexTask>("wasmJsCreateIndex")
    
    // Link to compilation tasks
    project.tasks.findByName("compileDevelopmentExecutableKotlinWasmJs")?.apply {
        dependsOn(wasmJsCreateIndex)
    }
    // Additional configuration...
}
```

The `configureWasmTarget()` function uses Kotlin's wasmJs target and sets up browser distribution:

```kotlin
fun Project.configureWasmTarget(executable: Boolean, binaryen: Boolean = false) {
    kotlin {
        wasmJs {
            if (executable) {
                binaries.executable()
            }
            browser {
                if (executable) {
                    this.distribution {}
                }
            }
            if (binaryen) applyBinaryen()
        }
    }
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:14-55](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt:12-41]()

### WASM-Specific HTML Generation

WebAssembly targets generate a special HTML file that properly loads the WASM module:

```kotlin
open class WasmJsCreateIndexTask : DefaultTask() {
    @TaskAction
    fun run() {
        File(npmDir, "kotlin/index.html").also { it.parentFile.mkdirs() }.writeText(
            """
            <html>
                <script type = 'module'>
                    import module from "./${npmDir.name}.mjs"
                    console.log(module)
                </script>
            </html>
        """.trimIndent()
        )
    }
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:38-55]()

## Build and Run Tasks

KorGE provides several Gradle tasks for building and running JavaScript and WebAssembly targets:

### JavaScript Tasks

```mermaid
flowchart LR
    subgraph "JavaScript Build Tasks"
        jsCompile["jsBrowserDevelopmentRun/jsBrowserProductionRun"] --> jsProcessResources["jsProcessResources"]
        jsProcessResources --> browserEsbuild["browserDebugEsbuild/browserReleaseEsbuild"]
        jsProcessResources --> jsCreateIndexHtml["jsCreateIndexHtml"]
        browserEsbuild --> finalBundle["Final JS Bundle"]
        jsCreateIndexHtml --> indexHtml["index.html"]
    end
```

- `jsCreateIndexHtml` - Generates the HTML file for browser deployment
- `browserDebugEsbuild` - Bundles JS in debug mode (no minification, with source maps)
- `browserReleaseEsbuild` - Bundles JS in release mode (with minification)
- `jsBrowserDevelopmentRun` - Compiles and runs the JS application in development mode
- `jsBrowserProductionRun` - Compiles and runs the JS application in production mode

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:97-144](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:64-87]()

### WebAssembly Tasks

```mermaid
flowchart LR
    subgraph "WebAssembly Build Tasks"
        wasmCompile["compileDevelopmentExecutableKotlinWasmJs/compileProductionExecutableKotlinWasmJs"] --> wasmProcessResources["wasmJsProcessResources"]
        wasmCompile --> wasmJsCreateIndex["wasmJsCreateIndex"]
        wasmProcessResources --> finalBundle["Final WASM Bundle"]
        wasmJsCreateIndex --> indexHtml["index.html"]
        wasmRun["runWasmJs"] --> wasmJsRun["wasmJsRun"]
    end
```

- `wasmJsCreateIndex` - Generates the HTML file for browser deployment
- `compileDevelopmentExecutableKotlinWasmJs` - Compiles WASM in development mode
- `compileProductionExecutableKotlinWasmJs` - Compiles WASM in production mode
- `wasmJsRun` - Runs the WASM application in a browser

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:26-36]()

## Source Set Configuration

KorGE configures Kotlin source sets for JavaScript and WebAssembly targets. Each target has its own source set which extends from the common source set:

```mermaid
flowchart TD
    subgraph "Source Set Structure"
        commonMain["commonMain"] --> jsMain["jsMain"]
        commonMain --> wasmJsMain["wasmJsMain"]
        commonTest["commonTest"] --> jsTest["jsTest"]
        commonTest --> wasmJsTest["wasmJsTest"]
    end
```

These source sets are configured in `RootKorlibsPlugin.kt`:

```kotlin
val js = createPairSourceSet("js", common, project = project) { test ->
    dependencies {
        if (test) {
            implementation(kotlin("test-js"))
        } else {
            implementation(kotlin("stdlib-js"))
        }
    }
}

if (isWasmEnabled(project)) {
    val wasm = createPairSourceSet("wasmJs", common, project = project) { test ->
        dependencies {
            if (test) {
                implementation(kotlin("test-wasm-js"))
            } else {
                implementation(kotlin("stdlib-wasm-js"))
            }
        }
    }
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:425-445]()

## JavaScript/WASM Feature Detection and Enablement

KorGE automatically enables JavaScript and WebAssembly targets based on environment variables and gradle properties:

```kotlin
val newJsEnabled get() = project.findProperty("korge.enable.js") == "true" || System.getenv("KORGE_ENABLE_JS") == "true"

fun isWasmEnabled(project: Project?): Boolean = true
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:462-463](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt:7]()

## Testing Web Targets

KorGE supports testing JavaScript and WebAssembly targets:

### JavaScript Testing

JavaScript tests are configured to run with Karma test runner and Chrome headless browser:

```kotlin
fun KotlinJsTargetDsl.configureJSTestsOnce() {
    browser {
        testRuns.getByName(KotlinTargetWithTests.DEFAULT_TEST_RUN_NAME).executionTask.configure {
            it.useKarma {
                useChromeHeadless()
                File(project.rootProject.rootDir, "karma.config.d").takeIfExists()?.let {
                    useConfigDirectory(it)
                }
            }
        }
    }
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:100-127]()

### WebAssembly Testing

For WebAssembly, special patches are applied to fix test execution:

```kotlin
wasmBrowserTest.doFirst {
    logger.info("!!!!! wasmBrowserTest PATCH :: $wasmBrowserTest : ${wasmBrowserTest::class.java}")

    val npmProjectDir: File = wasmBrowserTest.compilation.npmProject.dir.get().asFile
    val projectName = npmProjectDir.name
    val uninstantiatedMjs = File(npmProjectDir, "kotlin/$projectName.uninstantiated.mjs")

    logger.info("# Updating: $uninstantiatedMjs")

    try {
        uninstantiatedMjs.writeText(uninstantiatedMjs.readText().replace(
            "'kotlin.test.jsThrow' : (jsException) => { throw e },",
            "'kotlin.test.jsThrow' : (jsException) => { throw jsException },",
        ))
    } catch (e: Throwable) {
        e.printStackTrace()
    }
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:314-334]()

## Customization Options

### HTML Templates

You can customize the HTML template by placing the following files in your project's resources:

- `index.v2.template.html` - Main HTML template
- `custom-styles.template.css` - Custom CSS styles
- `custom-html-head.template.html` - Additional content for the HTML head
- `custom-html-body.template.html` - Additional content for the HTML body

The HTML template can use variables like `${OUTPUT}` (JavaScript file name) and `${TITLE}` (project title).

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:147-182]()

### Build Configuration

In the `korge` block, you can configure JavaScript and WebAssembly builds:

```kotlin
korge {
    targetJs()
    targetWasmJs(binaryen = true)
    
    // JavaScript/WASM customization options
    sourceMaps = true // Enable source maps for debugging
    esbuildVersion = "0.21.5" // Specify esbuild version
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:246-275](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:402-403](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:517]()

## Conclusion

KorGE's JavaScript and WebAssembly targets provide a powerful way to deploy Kotlin-based games to web browsers. By using Kotlin's multiplatform capabilities combined with modern web bundling tools like esbuild, KorGE creates optimized web applications that can run efficiently across different browsers.

For developers, the process is simplified through Gradle tasks that handle all the complexities of compilation, resource processing, and bundling. The ability to target both JavaScript and WebAssembly allows for flexibility based on performance requirements and browser compatibility needs.

---

# Page: Mobile Targets

# Mobile Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



This documentation details the configuration and build process for Android and iOS mobile platforms in the KorGE game engine. It explains how to enable mobile targets, configure platform-specific options, and build and run your KorGE applications on mobile devices.

## Overview

KorGE leverages Kotlin Multiplatform to provide cross-platform game development capabilities for mobile platforms. This allows developers to write a single codebase that can target both Android and iOS platforms with minimal platform-specific code.

```mermaid
flowchart TD
    A["KorGE Project"] --> B["KorgeExtension"]
    B --> C["targetAndroid()"]
    B --> D["targetIos()"]
    C --> E["configureAndroidDirect()"]
    D --> F["configureNativeIos()"]
    E --> G["Android Gradle Plugin"]
    F --> H["Kotlin/Native"]
    G --> I["APK/AAB"]
    H --> J["iOS Framework"]
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:248-315](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:18-231]()

## Prerequisites

### Android Development Prerequisites
- Android SDK installed
- Android SDK path configured (automatically detected or specified through `local.properties`)
- JDK 21 or later (specified in Android configuration)

### iOS Development Prerequisites
- macOS operating system (iOS builds can only be performed on macOS)
- Xcode installed
- Apple Developer account for code signing
- Kotlin/Native support enabled (set by `enableKotlinNative=true` in `gradle.properties`)

Sources: [gradle.properties:7-11](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt:1-60]()

## Enabling Mobile Targets

KorGE provides several ways to enable mobile targets through the KorgeExtension DSL in your project's `build.gradle.kts` file.

### Method 1: Specific Platform Targeting

```kotlin
korge {
    targetAndroid()  // Enables Android target
    targetIos()      // Enables iOS target (macOS only)
}
```

### Method 2: Enable All Targets

```kotlin
korge {
    targetAll()  // Enables all platforms including Android and iOS
}
```

### Method 3: Environment-Based Configuration

```kotlin
korge {
    targetDefault()  // Enables targets based on environment variables
}
```

The `targetDefault()` method checks environment variables and Gradle properties to determine which targets to enable:

- `korge.enable.android=true` or `KORGE_ENABLE_ANDROID=true` enables Android
- `korge.enable.ios=true` or `KORGE_ENABLE_IOS=true` enables iOS

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:247-351]()

## Android Configuration

```mermaid
flowchart TD
    A["KorgeExtension.targetAndroid()"] --> B["configureAndroidDirect()"]
    B --> C["Apply Android Plugin"]
    B --> D["Configure Kotlin Android Target"]
    B --> E["Setup Android Resources"]
    
    E --> F["AndroidGenerated"]
    F --> G["Android Manifest XML"]
    F --> H["Main Activity"]
    F --> I["Resource Files"]
    
    B --> J["Install & Run Tasks"]
    J --> K["installAndroidDebug"]
    J --> L["runAndroidDebug"]
    J --> M["adbDeviceList"]
```

### Android Configuration Options

KorGE provides several configuration options for Android builds through the `KorgeExtension` class:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `androidMinSdk` | Minimum Android SDK version | 21 (Android 5.0) |
| `androidCompileSdk` | Target Android SDK for compilation | 33 |
| `androidTargetSdk` | Target Android SDK version | 33 |
| `androidLibrary` | Build as Android library instead of application | `false` |
| `androidTimeoutMs` | Timeout for Android operations | 30000 (30 seconds) |
| `androidExcludePatterns` | Resource files to exclude from Android build | See DEFAULT_ANDROID_EXCLUDE_PATTERNS |

Example:

```kotlin
korge {
    targetAndroid()
    androidMinSdk = 24
    androidCompileSdk = 33
    androidTargetSdk = 33
}
```

### Android Manifest Customization

You can customize the Android manifest by adding XML chunks:

```kotlin
korge {
    androidManifestChunk("<uses-feature android:name=\"android.hardware.sensor.accelerometer\" android:required=\"false\" />")
    androidPermission("android.permission.INTERNET") // Shorthand for adding permissions
    androidManifestApplicationChunk("<meta-data android:name=\"com.google.android.gms.version\" android:value=\"@integer/google_play_services_version\" />")
}
```

### Android Resource Generation

KorGE automatically generates:
- Android manifest based on project configuration
- Main Activity to launch your game
- Resource files (icons, styles, etc.)

The generated files are placed in the build directory and included in the APK at build time.

### Android Build and Run Tasks

The following Gradle tasks are available for Android development:

- `installAndroidDebug`: Installs debug version on connected device/emulator
- `installAndroidRelease`: Installs release version on connected device/emulator
- `runAndroidDebug`: Installs and runs the debug version
- `runAndroidRelease`: Installs and runs the release version
- `adbDeviceList`: Lists connected Android devices
- `androidEmulatorStart`: Starts the Android emulator
- `androidEmulatorDeviceList`: Lists available Android emulators
- `adbLogcat`: Shows Android logcat output

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:18-231](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt:13-313](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt:36-130]()

## iOS Configuration

```mermaid
flowchart TD
    A["KorgeExtension.targetIos()"] --> B["supportKotlinNative Check"]
    B -->|true| C["configureNativeIos()"]
    B -->|false| D["Skip iOS Configuration"]
    C --> E["Configure Kotlin/Native iOS Targets"]
    E --> F["iosX64()"]
    E --> G["iosArm64()"]
    E --> H["iosSimulatorArm64()"]
    C --> I["Configure Source Sets"]
    I --> J["iOS Source Set"]
    I --> K["Native Source Set"]
```

### iOS Configuration Options

The following options can be set for iOS builds:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `appleDevelopmentTeamId` | Apple Development Team ID | From environment variable `DEVELOPMENT_TEAM` |
| `appleOrganizationName` | Organization name for Apple development | "User Name Name" |
| `iosDevelopmentTeam` | iOS development team ID | `null` |
| `preferredIphoneSimulatorVersion` | Preferred iPhone simulator version | 8 |

Example:

```kotlin
korge {
    targetIos()
    appleDevelopmentTeamId = "YOUR_TEAM_ID"
    appleOrganizationName = "Your Organization Name"
}
```

### iOS Targets Configuration

When you enable iOS target, KorGE configures several Kotlin/Native targets:

- `iosX64`: For iOS simulator on Intel Macs
- `iosArm64`: For iOS devices with ARM64 architecture
- `iosSimulatorArm64`: For iOS simulator on Apple Silicon Macs

### iOS Build and Run Tasks

The following Gradle tasks are available for iOS development:

- `iosX64Test`: Runs tests on the iOS simulator (Intel)
- `iosArm64Test`: Runs tests on a physical iOS device
- `iosSimulatorArm64Test`: Runs tests on the iOS simulator (Apple Silicon)
- `publishIosX64Local`: Publishes iOS X64 artifacts to local Maven repository
- `publishIosArm64Local`: Publishes iOS ARM64 artifacts to local Maven repository

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:309-315](), [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:365-499]()

## Common Mobile Configuration

Several configuration options apply to both Android and iOS targets:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `id` | Application ID/bundle identifier | "com.unknown.unknownapp" |
| `version` | Application version | "0.0.1" |
| `versionCode` | Numeric version code for Android | 1 |
| `name` | Application name displayed to users | "unnamed" |
| `description` | Application description | "description" |
| `orientation` | Screen orientation (DEFAULT, LANDSCAPE, PORTRAIT) | Orientation.DEFAULT |
| `displayCutout` | How to handle display cutouts/notches | DisplayCutout.DEFAULT |
| `fullscreen` | Whether to use fullscreen mode | `null` |
| `icon` | Application icon file | "icon.png" in project directory |

Example:

```kotlin
korge {
    id = "com.example.mygame"
    name = "My KorGE Game"
    version = "1.0.0"
    versionCode = 10
    orientation = Orientation.LANDSCAPE
    displayCutout = DisplayCutout.SHORT_EDGES
    
    targetAndroid()
    targetIos()
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:382-487]()

## Building and Running for Multiple Platforms

KorGE supports building for multiple platforms simultaneously. When targeting both Android and iOS, the build system creates separate artifacts for each platform while sharing the common Kotlin code.

```mermaid
flowchart TD
    A["KorGE Source Code"] --> B["Kotlin Multiplatform"]
    B --> C["Common Code"]
    C --> D["Android-Specific Code"]
    C --> E["iOS-Specific Code"]
    D --> F["Android Gradle Plugin"]
    E --> G["Kotlin/Native Compiler"]
    F --> H["APK/AAB"]
    G --> I["iOS Framework"]
    H --> J["Android Device/Emulator"]
    I --> K["iOS Device/Simulator"]
```

### Publishing Mobile Artifacts

KorGE provides convenience tasks for publishing mobile artifacts:

```bash
./gradlew publishMobileLocal     # Publishes JVM, Android, and iOS artifacts locally
./gradlew publishMobileRepo      # Publishes to a custom Maven repository
```

These tasks require Java 8 for compatibility with all platforms.

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:618-716]()

## Troubleshooting

### Android Troubleshooting

- **Android SDK not found**: Ensure ANDROID_HOME or ANDROID_SDK_ROOT environment variable is set, or create a `local.properties` file with `sdk.dir=path/to/android/sdk`
- **Build fails with manifest merger issues**: Check for conflicting entries in the Android manifest or use `androidManifestChunk` to add custom manifest entries
- **Resource conflicts**: Use `androidExcludePatterns` to exclude problematic resources

### iOS Troubleshooting

- **iOS build fails**: Make sure you're using macOS and have Xcode installed
- **"supportKotlinNative" is false**: Ensure `enableKotlinNative=true` is set in `gradle.properties`
- **Signing issues**: Check your Apple Development Team ID in the `appleDevelopmentTeamId` property
- **Simulator not found**: Use Xcode to install the required simulator version

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt:42-58](), [gradle.properties:7-11]()

## Platform-Specific Code

While KorGE aims to provide a platform-independent API, sometimes you need to write platform-specific code. You can use Kotlin Multiplatform's source set system for this:

- `commonMain`: Code shared across all platforms
- `androidMain`: Android-specific code
- `iosMain`: iOS-specific code

The build system automatically includes the appropriate source sets when building for each platform.

Sources: [buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt:382-499]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline for the KorGE game engine. It covers the automated testing across multiple platforms, artifact generation, and deployment processes. For information about the build system itself, see [Build System](#2).

## CI/CD Pipeline Overview

The KorGE CI/CD infrastructure consists of two primary GitHub Actions workflows:

1. **TEST workflow**: Validates code quality across multiple platforms
2. **DEPLOY workflow**: Handles artifact generation and publication to repositories

CI/CD Pipeline Architecture:

```mermaid
flowchart TD
    GitHub["GitHub Repository"] --> CI["CI/CD Pipeline"]
    CI --> TEST["TEST.yml Workflow"]
    CI --> DEPLOY["DEPLOY.yml Workflow"]
    
    TEST --> TestMatrix["Test Matrix"]
    TestMatrix --> iOSTest["iosX64Test"]
    TestMatrix --> JSTest["wasmJsBrowserTest/jsBrowserTest/jsDenoTest"]
    TestMatrix --> AndroidTest["connectedCheck"]
    TestMatrix --> JVMTest["jvmTest (macOS/Linux/Windows)"]
    
    TEST --> E2ETests["E2E Tests"]
    E2ETests --> Sandbox["korge-sandbox"]
    E2ETests --> HotReload["Hot Reload Testing"]
    E2ETests --> PackageFatJar["packageJvmFatJar"]
    
    DEPLOY --> MavenLocal["publishToMavenLocal"]
    DEPLOY --> GenerateArtifacts["generateArtifactsTarZstd"]
    DEPLOY --> MavenCentral["startReleasingMavenCentral"]
    DEPLOY --> PublishAll["publishAllPublicationsToMavenRepository"]
    DEPLOY --> ReleaseMaven["releaseMavenCentral"]
    DEPLOY --> GitHubRelease["GitHub Release"]
```

Sources: [.github/workflows/TEST.yml](), [.github/workflows/DEPLOY.yml]()

## Testing Workflow

The testing workflow (`TEST.yml`) is designed to verify code functionality across all supported platforms. It's triggered on pushes to main and release branches, as well as on pull requests targeting these branches.

### Test Matrix Configuration

The test matrix runs platform-specific test tasks in parallel across different operating systems:

| Platform | OS | Test Task | Additional Tasks |
|----------|-------|---------|-----------------|
| iOS | macOS | `iosX64Test` | `compileTestKotlinIosX64` |
| JavaScript | Ubuntu | `wasmJsBrowserTest` | `jsBrowserTest`, `jsDenoTest` |
| Android | Ubuntu | `connectedCheck` | `compileDebugAndroidTestSources` |
| JVM (macOS) | macOS | `jvmTest` | `compileTestKotlinJvm` |
| JVM (Linux) | Ubuntu | `jvmTest` | E2E tests, Sandbox tests |
| JVM (Windows) | Windows | `jvmTest` | `compileTestKotlinJvm` |

The workflow uses concurrency controls to cancel in-progress runs when new commits are pushed:

```mermaid
flowchart TD
    Trigger["Trigger: Push/PR"] --> Concurrency["Concurrency Group Check"]
    Concurrency -->|"Cancel in-progress"| NewBuild["Start New Build"]
    Concurrency -->|"Already running"| CancelOld["Cancel Old Build"]
    
    NewBuild --> Matrix["Test Matrix"]
    Matrix --> Platform["Platform-specific Setup"]
    Platform --> Environment["Set Environment Variables"]
    Environment --> RunTests["Run Test Tasks"]
    
    RunTests --> ArchiveResults["Archive Test Results (on failure)"]
    RunTests --> E2E{"E2E Tests?"}
    
    E2E -->|"Yes"| PublishLocal["Publish to Maven Local"]
    PublishLocal --> RunE2E["Run E2E Tests"]
    E2E -->|"No"| Done["Done"]
    RunE2E --> Done
```

Sources: [.github/workflows/TEST.yml:10-33]()

### Environment Configuration

Key environment variables control the test environment:

```
CI: true
SKIP_KORGE_SAMPLES: true
DISPLAY: ":99"
JAVA_VERSION: 21
JAVA_DISTRIBUTION: zulu
ENABLE_BENCHMARKS: false
```

Platform-specific flags are set conditionally:
- `DISABLE_KOTLIN_NATIVE`: Controls Kotlin/Native availability
- `DISABLE_ANDROID`: Controls Android test execution
- `DISABLE_SANDBOX`: Controls sandbox test execution

Sources: [.github/workflows/TEST.yml:14-40]()

### End-to-End Testing

The Linux JVM configuration includes additional end-to-end (E2E) tests that verify:

1. Sandbox compilation (`korge-sandbox:jvmJar`)
2. Maven local publication
3. Reference test execution
4. Hot reload functionality
5. Multi-module project configuration

These tests ensure the engine functions correctly in real-world scenarios and validate the configuration cache compatibility.

Sources: [.github/workflows/TEST.yml:63-70](), [e2e/e2e-test-multi/gradle.properties:1-3]()

## Deployment Workflow

The deployment workflow (`DEPLOY.yml`) handles the release process, including artifact generation and publication to repositories. It's triggered on tag pushes (tags starting with 'v') or manually through workflow dispatch.

### Deployment Process

```mermaid
flowchart TD
    Trigger["Trigger: Tag push or manual"] --> Checkout["Checkout Repository"]
    Checkout --> Setup["Setup Node.js and Java"]
    Setup --> GradlePrep["Prepare Gradle"]
    GradlePrep --> LocalPublish["publishToMavenLocal"]
    LocalPublish --> GenArtifacts["generateArtifactsTarZstd"]
    GenArtifacts --> MavenStaging["startReleasingMavenCentral"]
    MavenStaging --> PublishAll["publishAllPublicationsToMavenRepository"]
    PublishAll --> ReleaseMaven["releaseMavenCentral"]
    ReleaseMaven --> GitHubRelease["Create GitHub Release"]
```

Sources: [.github/workflows/DEPLOY.yml:24-45]()

### Environment Variables and Secrets

The deployment workflow requires several environment variables and secrets:

| Variable/Secret | Purpose |
|-----------------|---------|
| `FORCED_VERSION` | Version to use (from tag or input) |
| `ORG_GRADLE_PROJECT_signingKey` | GPG signing key |
| `ORG_GRADLE_PROJECT_signingPassword` | GPG signing password |
| `SONATYPE_USERNAME` | Sonatype repository username |
| `SONATYPE_PASSWORD` | Sonatype repository password |

Sources: [.github/workflows/DEPLOY.yml:13-21]()

### Artifact Generation

The workflow generates several types of artifacts:

1. Maven artifacts for all supported platforms (JVM, JS, Native)
2. Compressed archive (.tar.zstd) for binary distribution
3. GitHub release with attached artifacts

The `stagedRepositoryId` file is tracked in `.gitignore` to store the Maven Central staging repository ID during the release process.

Sources: [.github/workflows/DEPLOY.yml:35-45](), [.gitignore:25]()

## Headless Testing Support

For CI environments, KorGE provides headless testing with the `KORGE_HEADLESS` environment variable:

```kotlin
actual fun CreateDefaultGameWindow(config: GameWindowCreationConfig): GameWindow = when {
    System.getenv("KORGE_HEADLESS") == "true" -> AwtOffscreenGameWindow(config)
    else -> AwtGameWindow(config)
}
```

This enables testing in environments without graphical displays by using an offscreen rendering context.

Sources: [korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt:6-9]()

## Hot Reload Testing

KorGE supports hot code reloading for rapid development, which is tested in the CI pipeline:

```mermaid
flowchart LR
    Gradle["Gradle --watch-fs"] --> Compile["compileKotlinJvm"]
    Compile --> Notify["compileKotlinJvmAndNotify"]
    Notify --> Agent["KorgeReloadAgent"]
    Agent --> Running["Running Application"]
    Running --> Redefinition["Class Redefinition"]
```

The `KorgeJavaExecWithAutoreload` class configures hot reloading by:
1. Setting up a Java agent for class redefinition
2. Configuring Gradle with `--watch-fs` to monitor file changes
3. Enabling configuration cache for faster incremental builds
4. Configuring the environment with `KORGE_AUTORELOAD=true`

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120](), [.github/workflows/TEST.yml:67-68]()

## Integration with Other Systems

The CI/CD pipeline integrates with other KorGE systems:

1. **Build System** ([#2](#2)): Uses Gradle tasks for compilation, testing, and artifact generation
2. **Gradle Plugin System** ([#2.2](#2.2)): Leverages KorGE Gradle plugins for platform-specific building
3. **Multiplatform Support** ([#3](#3)): Tests across all supported platforms (JVM, JS, Native, Android, iOS)
4. **Resource Processing** ([#5.3](#5.3)): Verifies resource processing in end-to-end tests

This integration ensures all components of the engine work together correctly.

Sources: [.github/workflows/TEST.yml](), [.github/workflows/DEPLOY.yml]()

---

# Page: Testing Workflow

# Testing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt

</details>



This document describes the automated testing workflow implemented in the KorGE game engine. It covers the test matrix configuration, test execution across different platforms, and integration with the CI/CD pipeline. For information about the deployment process after successful testing, see [Deployment Workflow](#4.2).

## Overview

KorGE employs a comprehensive testing strategy to ensure functionality across all supported platforms. The testing workflow is primarily implemented through GitHub Actions and is designed to verify that code changes don't break existing functionality on any target platform.

```mermaid
flowchart TD
    A["KorGE Testing Workflow"] --> B["Platform Test Matrix"]
    A --> C["End-to-End Tests"]
    A --> D["Hot Reload Testing"]
    
    B --> E["JVM Tests"]
    B --> F["JavaScript/WASM Tests"]
    B --> G["Android Tests"]
    B --> H["iOS Tests"]
    
    E --> E1["macOS"]
    E --> E2["Linux"]
    E --> E3["Windows"]
    
    C --> I["E2E Test Projects"]
    I --> I1["e2e-test"]
    I --> I2["e2e-test-multi"]
    
    D --> J["Hot Reload Verification"]
    J --> J1["runJvmAutoreload"]
    J --> J2["compileKotlinJvmAndNotify"]
```

Sources: [.github/workflows/TEST.yml:1-71](), [e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt:1-18]()

## Test Matrix Configuration

The KorGE testing system uses a platform matrix approach to run tests across multiple operating systems and target platforms in parallel. This is defined in the GitHub Actions workflow.

```mermaid
flowchart LR
    A["TEST.yml"] --> B["test job"]
    B --> C["matrix strategy"]
    
    C --> D["testIos (macOS runner)"]
    C --> E["testJs (Ubuntu runner)"]
    C --> F["testAndroid (Ubuntu runner)"]
    C --> G["testJvmMacos (macOS runner)"]
    C --> H["testJvmLinux (Ubuntu runner)"]
    C --> I["testJvmWindows (Windows runner)"]
    
    D --> D1["iosX64Test"]
    E --> E1["wasmJsBrowserTest"]
    E --> E2["jsBrowserTest"]
    E --> E3["jsDenoTest"]
    F --> F1["connectedCheck"]
    G --> G1["jvmTest"]
    H --> H1["jvmTest + e2e tests"]
    I --> I1["jvmTest"]
```

Sources: [.github/workflows/TEST.yml:22-36]()

Each matrix entry defines:
1. A unique output key for identification
2. The operating system to run on
3. The specific Gradle test task to execute
4. Any pre-compilation tasks
5. Additional flags for enabling features like Kotlin Native, Android, or Sandbox

The test matrix ensures all platform combinations are tested in isolation, allowing for parallel execution and clear identification of platform-specific issues.

## Test Setup and Environment Configuration

Before test execution, the workflow configures each platform-specific environment with required dependencies and tools.

| Platform | Setup Steps |
|----------|-------------|
| Ubuntu (Linux) | Install freeglut3, OpenAL, Xvfb for GUI tests |
| Windows | Download and extract OpenGL32 libraries |
| macOS | No additional dependencies required |
| Android | Enable KVM, set up Android emulator with API level 21 |
| iOS | Uses macOS runner with Kotlin/Native compilation |

Sources: [.github/workflows/TEST.yml:42-61]()

Environment variables set for all tests:
- `CI=true` - Indicates running in CI environment
- `SKIP_KORGE_SAMPLES=true` - Skips sample tests for faster execution
- `DISPLAY=:99` - X display for Linux GUI tests
- `JAVA_VERSION=21` and `JAVA_DISTRIBUTION=zulu` - Define JDK configuration

## JVM Test Execution

JVM tests are run on all three major operating systems (macOS, Linux, Windows) using the `KorgeJavaExec` class to configure the execution environment.

```mermaid
flowchart TD
    A["jvmTest task"] --> B["KorgeJavaExec"]
    B --> C["getKorgeClassPath()"]
    C --> D["mainJvmCompilation.runtimeDependencyFiles"]
    C --> E["mainJvmCompilation.compileDependencyFiles"]
    C --> F["mainJvmCompilation.output.allOutputs"]
    C --> G["mainJvmCompilation.output.classesDirs"]
    C --> H["korgeProcessedResourcesFolder"]
    
    B --> I["Configure JVM Args"]
    I --> I1["Platform-specific flags"]
    I --> I2["ZGC + ZGenerational (Java 17+)"]
    I --> I3["XstartOnFirstThread for macOS"]
    
    B --> J["Set system properties"]
    B --> K["Configure character encoding (UTF-8)"]
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:138-179]()

The `KorgeJavaExec` class:
- Configures the classpath with all required dependencies and compiled classes
- Sets appropriate JVM arguments based on platform and Java version
- Configures environment variables like log level
- Properly handles headless mode for testing on CI

## Headless Mode for Testing

To enable automated testing in environments without a display (like CI servers), KorGE supports a headless mode that renders to an offscreen buffer.

```mermaid
flowchart LR
    A["CreateDefaultGameWindow()"] --> B{"KORGE_HEADLESS == true?"}
    B -->|Yes| C["AwtOffscreenGameWindow"]
    B -->|No| D["AwtGameWindow"]
    
    C --> E["Offscreen Rendering"]
    E --> F["OffscreenKmlGlContext"]
    F --> G["framebuffer/renderbuffer"]
```

Sources: [korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt:1-26](), [korge-core/src/korlibs/kgl/KmlGlContext.kt:1-89]()

When the `KORGE_HEADLESS` environment variable is set to "true", the system uses an offscreen rendering context instead of creating a visible window. This allows running visual tests in environments like GitHub Actions without requiring a display server.

## End-to-End Testing

The Linux JVM test configuration includes end-to-end (e2e) tests to verify that KorGE applications can be built and run correctly.

```mermaid
flowchart TD
    A["Linux JVM Test"] --> B["Compile and Test Core Libraries"]
    B --> C["Check sandbox compiles"]
    C --> D["Publish to Maven Local"]
    D --> E["Run E2E Tests"]
    
    E --> F["e2e-test (screenshot test)"]
    E --> G["e2e-test-multi (multimodule test)"]
    
    G --> H["Hot Reload Test"]
    G --> I["runJvmAutoreload Test"]
    G --> J["packageJvmFatJar Test"]
```

Sources: [.github/workflows/TEST.yml:62-70](), [e2e/e2e-test-multi/gradle.properties:1-3]()

The end-to-end tests:
1. Build a KorGE project from scratch using the published artifacts
2. Verify that the project compiles and runs correctly
3. Test multimodule project configuration
4. Test the hot reload functionality
5. Test packaging as a fat JAR

These tests ensure that the entire development workflow functions correctly from a user's perspective.

## Hot Reload Testing

KorGE includes a hot reload feature that allows for code changes to be applied without restarting the application. This feature is tested as part of the e2e tests.

```mermaid
flowchart LR
    A["KorgeJavaExecWithAutoreload"] --> B["Configure JVM Agent"]
    B --> C["Gradle Wrapper with --watch-fs"]
    C --> D["compileKotlinJvm"]
    D --> E["compileKotlinJvmAndNotify"]
    
    A --> F["Enable Redefinition Flag"]
    A --> G["Set KORGE_AUTORELOAD=true"]
    
    A --> H["Monitor Project Paths"]
    H --> I["Reload Classes on Change"]
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120]()

The `KorgeJavaExecWithAutoreload` class configures a Java agent that:
1. Watches the filesystem for changes in Kotlin source files
2. Triggers a recompilation when changes are detected
3. Uses JVM class redefinition to apply changes without restarting
4. Notifies the application of the reloaded classes

This ensures that the hot reload functionality works correctly and provides a smooth development experience.

## Artifact Verification

After successful testing, the workflow checks that the publication correctly includes all required platform artifacts.

```mermaid
flowchart TD
    A["Test Job Completion"] --> B["Publish to Maven Local"]
    B --> C["Check Module Publication"]
    C --> D["Verify iOS Artifacts"]
    
    A --> E["Archive Test Results"]
    E --> F["Test Reports"]
    E --> G["Screenshots"]
    
    A -.->|On Failure| H["Upload Artifacts"]
    H --> I["Debug Information"]
```

Sources: [.github/workflows/TEST.yml:62-70]()

The `checkModulePublication` task verifies that all expected artifacts are correctly included in the publication, ensuring that the deployment will contain all required components for each platform.

## Integration with CI/CD Pipeline

The testing workflow is integrated with the CI/CD pipeline to ensure that only code that passes all tests is deployed.

```mermaid
flowchart LR
    A["Push to main/release branch"] --> B["TEST.yml Workflow"]
    A --> C["Tag with v*"] --> D["DEPLOY.yml Workflow"]
    
    B -->|"Success"| E["Ready for Release"]
    B -->|"Failure"| F["Fix Required"]
    
    E --> G["Manual Tag Creation"]
    G --> D
    
    D --> H["Create Publications"]
    H --> I["Release to Maven Central"]
```

Sources: [.github/workflows/TEST.yml:4-12](), [.github/workflows/DEPLOY.yml:3-12]()

The testing workflow runs on all pushes to main and release branches, as well as on pull requests to these branches. The deployment workflow runs only on tags starting with "v" or through manual dispatch with a forced version.

This integration ensures that:
1. All code changes are tested before merging to main branches
2. Only tested code can be released
3. The release process is separated from the testing process
4. Manual verification can be performed between testing and release

## Summary

The KorGE testing workflow provides comprehensive coverage across all supported platforms through:

1. A matrix-based approach for parallel testing on different platforms
2. Platform-specific configuration for environment setup
3. Headless testing support for graphical components
4. End-to-end testing to verify the complete user workflow
5. Hot reload testing to ensure development experience
6. Integration with the CI/CD pipeline for reliable releases

This ensures that the KorGE engine maintains compatibility across platforms and provides a stable foundation for game development.

---

# Page: Deployment Workflow

# Deployment Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt
- settings.gradle.kts

</details>



This document details the release and publication process for KorGE artifacts. It covers how the codebase is packaged, verified, and deployed to Maven repositories and GitHub Releases. For information about the testing workflow that precedes deployment, see [Testing Workflow](#4.1).

## Overview

The KorGE deployment workflow serves multiple purposes:

1. Publishing artifacts to Maven repositories for dependency consumption
2. Generating compressed archive files for distribution
3. Creating GitHub releases with these artifacts
4. Verifying that cross-platform references are included in publications

```mermaid
flowchart TD
    A["Deployment Process"] --> B["Verify Publication"]
    A --> C["Generate Artifacts"]
    A --> D["Publish to Maven"]
    A --> E["Create GitHub Release"]
    
    B --> B1["Check Cross-Platform References"]
    
    C --> C1["Generate ZIP Archive"]
    C --> C2["Generate TAR Archive"]
    C --> C3["Generate Zstandard-compressed TAR"]
    
    D --> D1["Publish to Maven Local"]
    D --> D2["Start Maven Central Staging"]
    D --> D3["Publish to Maven Repository"]
    D --> D4["Release to Maven Central"]
    
    E --> E1["Attach .tar.zstd Artifact"]
```

Sources: [.github/workflows/DEPLOY.yml:1-45](), [build.gradle.kts:12-26](), [build.gradle.kts:62-95]()

## Deployment Triggers

The deployment process can be initiated in two ways:

1. **Git Tag Push**: When a tag starting with 'v' is pushed to the repository
2. **Manual Dispatch**: Through the GitHub Actions interface with a specified version

```mermaid
flowchart LR
    A["Deployment Triggers"] --> B["Git Tag Push (v*)"]
    A --> C["Manual Workflow Dispatch"]
    
    C --> D["Provide FORCED_VERSION"]
    
    B --> E["DEPLOY Workflow"]
    D --> E
    
    E --> F["Set Environment Variables"]
    F --> G["Execute Deployment Steps"]
```

Sources: [.github/workflows/DEPLOY.yml:3-15]()

## Publication Verification

Before artifacts are published to Maven Central, they undergo verification to ensure cross-platform references are included, especially for iOS targets which may not be present on the publishing machine (e.g., when publishing from Windows or Linux).

```mermaid
flowchart TD
    A["Publication Verification"] --> B["checkModulePublication Task"]
    
    B --> C["Read .module File"]
    C --> D["Verify Platform References"]
    
    D --> D1["Check JVM References"]
    D --> D2["Check JS References"]
    D --> D3["Check Android References"]
    D --> D4["Check iOS References"]
    
    D --> E["Fail if Any Platform Missing"]
```

Sources: [build.gradle.kts:12-26](), [.github/workflows/TEST.yml:70]()

The verification task checks the `.module` metadata file in the local Maven repository to ensure it contains references to all supported platforms:

```
checkModulePublication {
    doLast {
        val publishedKorgeModule = File("${System.getProperty("user.home")}/.m2/repository/com/soywiz/korge/korge/999.0.0.999/korge-999.0.0.999.module")
        val publishedKorgeModuleText = publishedKorgeModule.readText()
        for (ref in listOf("jvmApiElements", "jsApiElements", "android", "iosArm64")) {
            check (ref in publishedKorgeModuleText) {
                // Fail if platform reference is missing
            }
        }
    }
}
```

Sources: [build.gradle.kts:14-24]()

## Artifact Generation

KorGE generates multiple artifact formats during the deployment process:

1. **ZIP Archive**: Contains all Maven artifacts in a ZIP format
2. **TAR Archive**: Contains all Maven artifacts in a TAR format
3. **Zstandard-compressed TAR**: A highly compressed version used for GitHub releases

```mermaid
flowchart TD
    A["Artifact Generation"] --> B["copyArtifactsToDirectory"]
    B --> C["Copy from Maven Local"]
    
    C --> D["generateArtifactsZip"]
    C --> E["generateArtifactsTar"]
    E --> F["generateArtifactsTarZstd"]
    
    D --> G["korge-{version}.zip"]
    E --> H["korge-{version}.tar"]
    F --> I["korge-{version}.tar.zstd"]
```

Sources: [build.gradle.kts:28-95]()

The artifact generation process:

1. First, all artifacts are published to Maven Local
2. Then, the `copyArtifactsToDirectory` task copies these artifacts from the local Maven repository
3. Finally, the artifacts are packaged into different archive formats

The TAR file with Zstandard compression is created using the following command:

```
zstd -z -17 -f korge-{version}.tar -o korge-{version}.tar.zstd
```

Sources: [build.gradle.kts:85-94]()

## Maven Publication Process

The publication process involves multiple steps to ensure artifacts are correctly published to Maven Central:

```mermaid
flowchart TD
    A["Maven Publication Process"] --> B["Publish to Maven Local"]
    B --> C["Start Maven Central Staging Repository"]
    C --> D["Publish to Maven Repository"]
    D --> E["Release to Maven Central"]
    
    B --> F["Verify Cross-Platform References"]
    F --> C
```

Sources: [.github/workflows/DEPLOY.yml:33-38]()

The publication process follows these steps:

1. **Publish to Maven Local**: Validates that artifacts can be built and published correctly
2. **Start Maven Central Staging Repository**: Creates a staging repository for the artifacts
3. **Publish to Maven Repository**: Uploads all artifacts to the staging repository
4. **Release to Maven Central**: Finalizes the release, making artifacts publicly available

## GitHub Actions Deployment Workflow

The deployment process is implemented as a GitHub Actions workflow:

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["Checkout Code"]
    B --> C["Set Up Node.js"]
    C --> D["Set Up JDK"]
    D --> E["Replace Gradle Wrapper"]
    E --> F["Initialize Gradle"]
    
    F --> G["Publish to Maven Local"]
    G --> H["Generate Artifacts"]
    H --> I["Start Maven Central Staging"]
    I --> J["Publish to Maven Repository"]
    J --> K["Release to Maven Central"]
    
    K --> L["Create GitHub Release"]
    L --> M["Attach .tar.zstd Artifact"]
```

Sources: [.github/workflows/DEPLOY.yml:23-45]()

The workflow runs on macOS to ensure iOS targets can be built and included in the artifact metadata.

### Environment Configuration

The deployment workflow requires several environment variables and secrets:

| Environment Variable/Secret | Purpose |
|----------------------------|---------|
| `FORCED_VERSION` | Used for manual deployments |
| `ORG_GRADLE_PROJECT_signingKey` | GPG key for signing artifacts |
| `ORG_GRADLE_PROJECT_signingPassword` | Password for the GPG key |
| `SONATYPE_USERNAME` | Username for Maven Central |
| `SONATYPE_PASSWORD` | Password for Maven Central |

Sources: [.github/workflows/DEPLOY.yml:13-21]()

## Manual Deployment

While the primary deployment mechanism is the GitHub Actions workflow, you can also perform manual deployment by:

1. Setting the required environment variables
2. Running the following Gradle tasks in sequence:

```
./gradlew publishToMavenLocal
./gradlew generateArtifactsTarZstd
./gradlew startReleasingMavenCentral 
./gradlew publishAllPublicationsToMavenRepository publishJvmPublicationToMavenRepository
./gradlew releaseMavenCentral
```

Sources: [.github/workflows/DEPLOY.yml:34-38]()

## Version Management

The KorGE project uses a special version number (`999.0.0.999`) during development, which is replaced with the actual version during the deployment process through the `FORCED_VERSION` environment variable.

```
version=999.0.0.999
```

Sources: [gradle.properties:1]()

During deployment, the version is derived from either:
1. The Git tag (for tag-based deployments)
2. The manually provided version (for workflow dispatch)

## Artifact Storage

Generated artifacts are stored in several locations:

1. **Maven Local Repository**: `~/.m2/repository`
2. **Build Directory**: `build/artifacts/`
3. **GitHub Release**: Attached to the release as assets

Sources: [build.gradle.kts:39-54](), [.github/workflows/DEPLOY.yml:39-45]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- README.md
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt

</details>



This guide explains how to set up and maintain a development environment for contributing to or customizing the KorGE game engine. For information about using KorGE to develop games, see the other documentation sections.

## Setting Up the Development Environment

This section covers how to set up your environment for developing KorGE itself.

### Prerequisites

To work with the KorGE codebase, you'll need:

| Requirement | Version | Notes |
|-------------|---------|-------|
| JDK | 21+ | Zulu JDK recommended |
| Gradle | 8.6+ | Included with the project wrapper |
| Git | Latest | For source control |
| IntelliJ IDEA | Latest | Recommended IDE |
| Android SDK | Latest | For Android target development |
| Xcode | Latest | For iOS target development (macOS only) |
| Node.js | 20.x+ | For JavaScript target |
| Deno | 1.44+ | For JS/Deno testing |

Sources: [.github/workflows/TEST.yml:18-19](), [.github/workflows/DEPLOY.yml:20-21]()

### Getting the Source Code

Clone the KorGE repository:

```bash
git clone https://github.com/korlibs/korge.git
cd korge
```

### Building the Project

After cloning, run the following command to build the project:

```bash
./gradlew
```

To publish KorGE to your local Maven repository for testing in other projects:

```bash
./gradlew publishToMavenLocal
```

When using locally published versions, reference version `999.0.0.999` in your projects.

Sources: [README.md:57-59]()

## Development Workflow

This section explains the typical workflow for developing KorGE features and fixing issues.

### Project Structure

```mermaid
flowchart TD
    subgraph "KorGE Repository"
        A["korge-core"] --- B["Core Engine"]
        C["buildSrc"] --- D["Gradle Plugins"]
        E["korge-sandbox"] --- F["Testing Environment"]
        G["e2e"] --- H["End-to-End Tests"]
        I["korio"] --- J["I/O Library"]
        K["korim"] --- L["Image Library"]
        M["korau"] --- N["Audio Library"]
        O["korma"] --- P["Math Library"]
    end
```

Sources: [README.md:20-41]()

### Sandbox Development

KorGE includes a sandbox module for rapid experimentation and testing:

```bash
# Run on JVM
./gradlew :korge-sandbox:runJvm

# Run on JavaScript
./gradlew :korge-sandbox:runJs

# Run on Android
./gradlew :korge-sandbox:runAndroidRelease

# Run on iOS (macOS only)
./gradlew :korge-sandbox:runIosDeviceRelease
```

The sandbox uses the `Main.kt` file in `korge-sandbox/src/commonMain/kotlin/` as the entry point.

Sources: [README.md:64-71]()

### Hot Reloading

KorGE features a powerful hot reloading mechanism that allows you to see changes immediately without restarting the application.

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant IDE as "IDE/Editor"
    participant GW as "Gradle Watcher"
    participant RA as "Reload Agent"
    participant KE as "KorGE Engine"
    
    D->>IDE: Modifies source code
    IDE->>GW: Saves file
    GW->>GW: Detects file change
    GW->>GW: Recompiles Kotlin code
    GW->>RA: Notifies of new classes
    RA->>KE: Redefines classes
    KE->>D: Updates UI/game
```

The hot reloading system works by:
1. Running a Gradle task in watch mode to detect changes
2. Using a Java agent to reload modified classes
3. Applying changes to the running application

Key components:
- `KorgeJavaExecWithAutoreload` - Java exec task with hot reloading capabilities
- `korge-reload-agent` - Java agent for class redefinition
- Gradle configuration cache for faster incremental builds

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-119](), [e2e/e2e-test-multi/gradle.properties:1-2]()

### Running in Headless Mode

For CI/CD environments or automated testing, you can run KorGE in headless mode by setting the `KORGE_HEADLESS` environment variable:

```bash
KORGE_HEADLESS=true ./gradlew :korge-sandbox:runJvm
```

This uses the `AwtOffscreenGameWindow` implementation instead of the standard window.

Sources: [korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt:6-8]()

## Testing

KorGE has a comprehensive testing system covering multiple platforms.

### End-to-End Testing

The `e2e` directory contains end-to-end tests that verify KorGE works correctly across various scenarios.

```mermaid
flowchart LR
    subgraph "Testing Framework"
        A["TEST.yml"] --> B["Platform Tests"]
        B --> C["iOS Tests"]
        B --> D["JS/Wasm Tests"]
        B --> E["Android Tests"]
        B --> F["JVM Tests"]
        
        G["e2e-test"] --> H["Reference Tests"]
        I["e2e-test-multi"] --> J["Multi-module Tests"]
        J --> K["Hot Reload Tests"]
        J --> L["Fat JAR Tests"]
    end
```

The testing workflow ensures KorGE works consistently across:
- JVM (Windows, macOS, Linux)
- JavaScript and WebAssembly
- Android
- iOS

Sources: [.github/workflows/TEST.yml:22-70](), [e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt:1-17]()

### Running Tests

To run tests for specific platforms:

```bash
# Run JVM tests
./gradlew jvmTest

# Run JS tests
./gradlew jsTest

# Run WebAssembly tests
./gradlew wasmJsTest

# Run Android tests (requires emulator or device)
./gradlew connectedCheck
```

Sources: [.github/workflows/TEST.yml:53]()

## Contributing to KorGE

### CI/CD Pipeline

KorGE uses GitHub Actions for continuous integration and deployment.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        A["Push to Repository"] --> B["TEST.yml"]
        C["Tag Release"] --> D["DEPLOY.yml"]
        
        B --> E["Run Tests"]
        B --> F["Compile Classes"]
        B --> G["Check E2E Tests"]
        
        D --> H["Publish to Maven Local"]
        D --> I["Generate Artifacts"]
        D --> J["Publish to Maven Central"]
        D --> K["Create GitHub Release"]
    end
```

Key workflows:
- `TEST.yml` - Runs tests on all platforms
- `DEPLOY.yml` - Publishes releases to Maven Central and GitHub

Sources: [.github/workflows/TEST.yml:1-71](), [.github/workflows/DEPLOY.yml:1-45]()

### Release Process

Releases are triggered by pushing a tag with format `vX.Y.Z`, which activates the deployment workflow. The workflow:

1. Builds the project
2. Publishes to Maven Local for verification
3. Creates a Maven Central staging repository
4. Publishes all artifacts
5. Releases the staged repository
6. Creates a GitHub release with archived artifacts

Sources: [.github/workflows/DEPLOY.yml:3-45]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Gradle build fails | Run `./gradlew --stacktrace` for more information |
| Hot reload not working | Check that your IDE is saving files and the Gradle watcher is running |
| Android build issues | Ensure Android SDK is properly installed and configured |
| iOS build issues | Verify Xcode is installed (macOS only) |
| OpenGL errors | Check graphics drivers and consider using software rendering with `LIBGL_ALWAYS_SOFTWARE=true` |

Sources: [.github/workflows/TEST.yml:52-53]()

### Temporary Files & Directories

The build process generates several temporary files and directories that are ignored by Git:

```
.idea            - IntelliJ IDEA project files
.gradle          - Gradle cache and temporary files
build/           - Build output directory
*.iml, *.ipr, *.iws - IntelliJ project files
local.properties - Local configuration properties
```

Sources: [.gitignore:1-26]()

## Recommended Development Setup

For the most productive development experience:

1. Use IntelliJ IDEA with the Kotlin plugin
2. Enable Gradle configuration cache for faster builds
3. Use the sandbox module for feature experimentation
4. Run tests on JVM first, then expand to other platforms
5. Utilize hot reloading for rapid iteration

Sources: [e2e/e2e-test-multi/gradle.properties:1-2](), [README.md:64-71]()

---

# Page: Setting Up the Development Environment

# Setting Up the Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat

</details>



This page provides comprehensive instructions for setting up a development environment for working with or contributing to the KorGE multiplatform game engine. It covers the essential tools, configuration steps, and workflow processes needed to effectively develop with KorGE.

For information about hot reloading during development, see [Hot Reloading](#5.2). For details on how resources are processed, see [Resource Processing](#5.3).

## Prerequisites

Before you begin developing with KorGE, you need to install the following software:

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| JDK | 11 or higher | Required for Kotlin compilation and running JVM builds |
| Gradle | 8.10 (provided by wrapper) | Build system |
| Git | Any recent version | Version control |
| IDE | IntelliJ IDEA (recommended) | Development environment |

Sources: [gradle/wrapper/gradle-wrapper.properties:3-3](), [README.md:36-37]()

## Development Environment Components

The following diagram illustrates the key components of the KorGE development environment and their relationships:

```mermaid
flowchart TD
    subgraph "Developer Environment"
        IDE["IntelliJ IDEA"]
        JDK["JDK 11+"]
        Gradle["Gradle 8.10"]
    end

    subgraph "KorGE Repository"
        KorGESource["KorGE Source Code"]
        GradleWrapper["Gradle Wrapper
        gradlew/gradlew.bat"]
        BuildScripts["Build Scripts
        build.gradle.kts"]
        KorGEPlugin["KorGE Gradle Plugin"]
    end
    
    subgraph "Build Outputs"
        JVMBuild["JVM Build"]
        JSBuild["JavaScript Build"]
        WASMBuild["WebAssembly Build"]
        AndroidBuild["Android Build"]
        IOSBuild["iOS Build"]
    end

    IDE --> KorGESource
    JDK --> Gradle
    Gradle --> BuildScripts
    GradleWrapper --> Gradle
    BuildScripts --> KorGEPlugin
    KorGEPlugin --> JVMBuild
    KorGEPlugin --> JSBuild
    KorGEPlugin --> WASMBuild
    KorGEPlugin --> AndroidBuild
    KorGEPlugin --> IOSBuild
```

Sources: [README.md:32-34](), [gradle/wrapper/gradle-wrapper.properties:1-7]()

## Cloning the Repository

To get started with KorGE development, first clone the repository:

```bash
git clone https://github.com/korlibs/korge.git
cd korge
```

## Using the Gradle Wrapper

KorGE uses a Gradle wrapper to ensure a consistent build environment. Instead of installing Gradle manually, use the provided wrapper scripts:

| Platform | Command |
|----------|---------|
| Linux/macOS | `./gradlew` |
| Windows | `gradlew.bat` |

Sources: [gradlew:1-246](), [gradlew.bat:1-92]()

## Building KorGE Locally

To use the development version of KorGE in other projects, you'll need to publish it to your local Maven repository:

```bash
./gradlew publishToMavenLocal
```

This makes the KorGE libraries available with version `999.0.0.999` for use in your projects.

Sources: [README.md:53-59]()

## KorGE Build Process

The following diagram shows the KorGE build process and how it generates outputs for different platforms:

```mermaid
flowchart LR
    SourceCode["Kotlin Source Code"] --> GradlePlugin["KorGE Gradle Plugin"]
    Resources["Resources"] --> ResourceProcessor["KorgeResourceProcessor"]
    ResourceProcessor --> ProcessedResources["Processed Resources"]
    
    GradlePlugin --> TargetConfig["Target Configuration"]
    ProcessedResources --> TargetConfig
    
    TargetConfig --> JVM["JVM Target
    KorgeJavaExec"]
    TargetConfig --> JS["JavaScript Target
    Esbuild, Closure Compiler"]
    TargetConfig --> WASM["WebAssembly Target"]
    TargetConfig --> Android["Android Target
    Android Gradle Plugin"]
    TargetConfig --> iOS["iOS Target
    Kotlin/Native"]
    
    JVM --> JVMOutput["JVM Executable/Library"]
    JS --> JSOutput["JS Bundle"]
    WASM --> WASMOutput["WASM Bundle"]
    Android --> APK["Android APK"]
    iOS --> IPA["iOS App"]
```

Sources: [README.md:67-71]()

## Development Workflow with KorGE Sandbox

KorGE provides a sandbox module for quick experimentation and development. This allows you to make changes and test them immediately without creating a new project.

To run the sandbox on different platforms:

| Platform | Command |
|----------|---------|
| JVM | `./gradlew :korge-sandbox:runJvm` |
| JavaScript | `./gradlew :korge-sandbox:runJs` |
| Android | `./gradlew :korge-sandbox:runAndroidRelease` |
| iOS | `./gradlew :korge-sandbox:runIosDeviceRelease` |

The sandbox runs the code in `src/commonMain/kotlin/Main.kt`, which you can modify to test different features.

Sources: [README.md:62-71]()

## IDE Setup

While KorGE development can be done with any Kotlin-compatible IDE, IntelliJ IDEA is recommended for the best development experience.

### IntelliJ IDEA Setup

1. Open IntelliJ IDEA
2. Select "Open" and navigate to the cloned KorGE repository
3. Wait for Gradle to sync and index the project
4. Ensure the Kotlin plugin is installed and updated

IntelliJ IDEA provides several advantages for KorGE development:
- Full debugging capabilities
- Kotlin multiplatform support
- Integrated Gradle tools
- Code navigation in a complex multi-module project

Sources: [README.md:36-37]()

## Working with KorGE Modules

KorGE consists of multiple modules that work together to provide its functionality. The main modules include:

| Module | Purpose |
|--------|---------|
| korge-core | Core engine functionality |
| korio | I/O operations |
| korim | Image handling |
| korau | Audio processing |
| korma | Mathematics |
| kmem | Memory management |
| korge-sandbox | Development sandbox |

To build a specific module:

```bash
./gradlew :module-name:build
```

Sources: [README.md:51-52]()

## Publishing Extensions via KProject

KorGE extensions are now published via KProject in separate repositories instead of being included in the main repository. You can find published extensions at the KorGE Store:

[https://store.korge.org/](https://store.korge.org/)

Sources: [README.md:76-79]()

## Multiplatform Development Setup

KorGE supports multiple platforms through Kotlin Multiplatform. Depending on the target platforms you're developing for, you may need additional tools:

| Platform | Additional Requirements |
|----------|------------------------|
| Android | Android SDK, Android Studio (optional) |
| iOS | macOS, Xcode |
| JavaScript | Node.js (for testing) |
| WebAssembly | No additional requirements |

This multiplatform functionality is provided through the KorGE Gradle plugin, which configures platform-specific build tasks.

Sources: [README.md:32-34]()

## Troubleshooting Common Setup Issues

### JDK Issues
- Ensure you're using JDK 11 or higher
- Check that JAVA_HOME environment variable is correctly set

### Gradle Sync Issues
- Try running `./gradlew --refresh-dependencies`
- Delete the `.gradle` cache directory if needed

### Platform-Specific Issues
- For Android builds: ensure Android SDK is properly configured
- For iOS builds: must be built on macOS with Xcode installed

Remember to check the KorGE Discord server for community support if you encounter persistent issues during setup.

Sources: [README.md:45-47]()

---

# Page: Hot Reloading

# Hot Reloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- README.md
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt

</details>



Hot Reloading in KorGE is a development feature that allows developers to see code changes immediately without having to restart the application. This significantly improves the development workflow by providing instant feedback when modifying code, reducing the time and effort needed during development iterations.

This document explains how hot reloading works in KorGE, how to use it, and the technical details behind its implementation.

## Overview

Hot reloading in KorGE leverages Gradle's file system watching capabilities and a custom Java agent to detect code changes, recompile them, and apply the changes to the running application without restarting it. This process is transparent to the developer, creating a smooth development experience.

```mermaid
flowchart TD
    D["Developer"] -- "Modifies" --> S["Source Code"]
    S -- "Triggers" --> W["Gradle File System Watcher"]
    W -- "Initiates" --> C["Kotlin JVM Compiler"]
    C -- "Produces" --> CF["Compiled Class Files"]
    CF -- "Detected by" --> RA["korge-reload-agent"]
    RA -- "Redefines classes in" --> JVM["Running JVM"]
    JVM -- "Updates" --> A["KorGE Application"]
    A -- "Shows changes to" --> D
```

**Hot Reloading Process Flow**

Sources: [README.md:24-25](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120]()

## Using Hot Reloading

To use hot reloading in your KorGE project, run the `runJvmAutoreload` Gradle task:

```
./gradlew runJvmAutoreload
```

This will:
1. Start your application with hot reloading enabled
2. Watch for changes in your source files
3. Automatically recompile and apply changes when files are modified

The hot reloading functionality is primarily designed for JVM targets during development. The changes appear in your running application without requiring a restart.

Sources: [.github/workflows/TEST.yml:67-68](), [README.md:24-25]()

## Implementation Architecture

The hot reloading system in KorGE consists of several interconnected components that work together to provide the seamless development experience.

```mermaid
flowchart LR
    subgraph "KorGE Hot Reloading Components"
        Task["runJvmAutoreload Task"]
        JavaExec["KorgeJavaExecWithAutoreload"]
        ReloadAgent["korge-reload-agent"]
        GradleWatch["Gradle File System Watching"]
        KotlinCompile["Kotlin JVM Compiler"]
    end
    
    subgraph "Runtime"
        JVM["JVM"]
        App["KorGE Application"]
    end
    
    Task --> JavaExec
    JavaExec -- "Configures" --> GradleWatch
    JavaExec -- "Configures" --> KotlinCompile
    JavaExec -- "Launches with agent" --> JVM
    GradleWatch -- "Triggers" --> KotlinCompile
    KotlinCompile -- "Produces" --> ClassFiles["Class Files"]
    JVM -- "Loads" --> ReloadAgent
    JVM -- "Runs" --> App
    ClassFiles -- "Monitored by" --> ReloadAgent
    ReloadAgent -- "Redefines classes in" --> App
```

**Hot Reloading Component Architecture**

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120]()

### Key Components

1. **KorgeJavaExecWithAutoreload**:
   - Custom Gradle task that extends `KorgeJavaExec`
   - Configures the JVM to use the reload agent
   - Sets up the necessary environment for hot reloading
   - Enables Gradle's file system watching capabilities

2. **korge-reload-agent**:
   - Java agent loaded by the JVM at startup
   - Monitors compiled class files for changes
   - Uses JVM's class redefinition capabilities to apply changes at runtime
   - Communicates with the build system to coordinate reloading

3. **Gradle File System Watching**:
   - Enabled with the `--watch-fs` flag
   - Efficiently detects changes to source files
   - Triggers compilation only when necessary

4. **Continuous Compilation**:
   - Runs with the `-t` (continuous) flag for Gradle
   - Automatically recompiles changed source files
   - Produces updated class files that the agent can use

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120](), [.github/workflows/TEST.yml:67-68]()

## Technical Implementation Details

### KorgeJavaExecWithAutoreload Configuration

The `KorgeJavaExecWithAutoreload` class, defined in [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt](), handles the setup and configuration of the hot reloading environment. Key aspects include:

1. **Java Agent Setup**:
   - Locates the reload agent JAR from either:
     - A local project (`:korge-reload-agent`) if available
     - A predefined configuration otherwise
   - Configures the agent with parameters including:
     - HTTP port for communication
     - Gradle command for continuous compilation
     - Class directories to monitor
     - Redefinition flag settings

2. **Gradle Configuration**:
   - Enables file system watching (`--watch-fs`)
   - Configures continuous compilation for Kotlin JVM sources
   - Enables configuration cache for better performance
   - Sets up project-specific compilation tasks

3. **Environment Variables**:
   - Sets `KORGE_AUTORELOAD=true` to signal the application
   - Optionally configures `KORGE_IPC` for inter-process communication
   - Optionally sets `KORGE_HEADLESS` for headless operation

The class also collects information about project dependencies and their class output directories to ensure all relevant classes are monitored for changes.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120]()

### Communication Between Components

The hot reloading system uses several mechanisms for communication between components:

1. **File System Events**:
   - Gradle's file system watcher detects changes to source files
   - Triggers the Kotlin compiler to produce updated class files

2. **Agent Communication**:
   - The reload agent monitors specific directories for class file changes
   - When new class files are detected, the agent loads and applies them to the running JVM

3. **Environment Flags**:
   - The `KORGE_AUTORELOAD` environment variable signals to the application that it's running in autoreload mode
   - Additional flags can control aspects of the reloading behavior

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:88-117]()

### CI/CD Integration

The hot reloading functionality is tested in the CI/CD pipeline, ensuring it remains functional across releases:

```
- { name: e2e multi test and hotreload, working-directory: e2e/e2e-test-multi, run: "./gradlew --watch-fs --warn --configuration-cache --configuration-cache-problems=warn compileKotlinJvm" }
- { name: e2e multi test runJvmAutoreload, working-directory: e2e/e2e-test-multi, run: "./gradlew --configuration-cache :client:runJvmAutoreload" }
```

These test steps verify that:
1. The compilation with file system watching works correctly
2. The hot reloading task can be executed properly

Sources: [.github/workflows/TEST.yml:67-68]()

## Limitations and Considerations

While hot reloading significantly improves the development workflow, there are some limitations to be aware of:

1. **Type of Changes**:
   - Not all code changes can be hot reloaded
   - Structural changes to classes (like adding/removing methods or fields) typically require a full restart
   - Changes to static initializers may not reload properly

2. **Platform Support**:
   - Hot reloading is primarily designed for the JVM target
   - Other platforms (JS, native) may have limited or no hot reloading support

3. **Performance**:
   - Running with hot reloading enabled may slightly impact runtime performance
   - The additional overhead is generally minimal during development

4. **Environment-Specific Behaviors**:
   - The `enableRedefinition` flag controls whether classes can be fully redefined
   - The `doConfigurationCache` flag enables or disables Gradle's configuration cache

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-25]()

## Conclusion

Hot reloading is a powerful feature of KorGE that enhances the development experience by providing immediate feedback on code changes. By leveraging Gradle's build system capabilities and a custom Java agent, KorGE delivers a seamless development workflow that reduces the time and effort needed during iterative development.

For information about resource processing, which is a related topic when discussing development workflows, see [Resource Processing](#5.3).

---

# Page: Resource Processing

# Resource Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build.gradle.kts
- buildSrc/build.gradle.kts
- buildSrc/src/main/kotlin/korlibs/NativeTools.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/Repos.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/CopyResources.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/module/Idea.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/ProjectType.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/Android.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidConfig.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidMainActivityKt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidManifestXml.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidSdk.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/desktop/DesktopCommon.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/ClosureCompiler.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/native/NativeExt.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/wasm/ConfigureWasm.kt
- buildSrc/src/main/kotlin/korlibs/korge/gradle/util/SpawnExtension.kt
- buildSrc/src/main/kotlin/korlibs/root/RootKorlibsPlugin.kt
- buildSrc/src/main/resources/banners/korge.png
- buildSrc/src/main/resources/icons/korge.png
- gradle.properties
- gradle/libs.versions.toml
- korge-core/build.gradle.kts
- korge-gradle-plugin-common/build.gradle.kts
- korge-gradle-plugin-common/src/main/kotlin/com/soywiz/kproject/model/NewKProjectGradleGenerator.kt
- korge-gradle-plugin-common/src/test/resources/NewKProjectGradleGeneratorTest_test.txt
- korge-gradle-plugin-settings/build.gradle.kts
- korge-gradle-plugin/build.gradle.kts
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/AndroidConfig.kt
- korge-gradle-plugin/src/main/kotlin/com/soywiz/kproject/KProjectPlugin.kt
- korge-gradle-plugin/src/test/kotlin/korlibs/korge/gradle/AndroidTest.kt
- korge-reload-agent/build.gradle.kts
- settings.gradle.kts

</details>



Resource processing is a vital part of the KorGE game engine's build pipeline. It provides a mechanism to transform, optimize, and preprocess game assets and resource files before they are packaged into the final application. This system supports multi-platform development by ensuring resources are correctly formatted for each target platform.

## Architecture Overview

The resource processing system in KorGE is built on Gradle and integrates seamlessly with the build pipeline.

```mermaid
flowchart TD
    A["Source Resources"] --> B["KorgeGenerateResourcesTask"]
    B --> C["Processed Resources"]
    D["KorgeResourceProcessor"] --> B
    
    subgraph "Resource Processors"
        D
        E["Built-in Processors"]
        F["Custom Processors"]
    end
    
    E --> D
    F --> D
    
    C --> G["JVM Resources"]
    C --> H["JavaScript Resources"]
    C --> I["Android Resources"]
    C --> J["iOS Resources"]
    
    K["korge.resourceProcessors"] --> B
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:1-194](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:366-371]()

### Key Components

The resource processing system consists of several key components:

1. **KorgeGenerateResourcesTask**: A Gradle task that orchestrates the resource processing workflow, taking resources from source directories, applying processors, and outputting the results.

2. **KorgeResourceProcessor**: An interface that defines how resource processors should transform resources. Processors can be built-in or custom.

3. **KorgeExtension**: Contains configuration options for resource processing, including the list of resource processors to apply.

4. **Platform-specific Configuration**: Different target platforms may require specific resource transformations.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:122-193](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:366-371]()

## Resource Processing Workflow

```mermaid
sequenceDiagram
    participant GradleTask as "Gradle Build"
    participant KorgeTask as "KorgeGenerateResourcesTask"
    participant Processors as "Resource Processors"
    participant Folders as "Resource Folders"
    
    GradleTask->>KorgeTask: Execute task
    KorgeTask->>Folders: Scan resource directories
    Folders-->>KorgeTask: Resource folder structure
    
    loop For each folder
        KorgeTask->>KorgeTask: Create output folder
        KorgeTask->>Processors: Create processing context
        
        loop For each processor
            KorgeTask->>Processors: Process folder
            Processors-->>KorgeTask: Processed resources
        end
    end
    
    KorgeTask-->>GradleTask: Processed resources available
```

The workflow follows these steps:

1. The build process triggers `KorgeGenerateResourcesTask`
2. The task scans resource directories to find resources to process
3. For each folder, it creates a corresponding output folder
4. It then applies each registered resource processor to the folder
5. The processed resources are stored in the output folder and included in the build

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:164-193]()

## Configuring Resource Processing

### Adding Resource Processors

You can add custom resource processors using the `addResourceProcessor` method in your project's build configuration:

```kotlin
korge {
    addResourceProcessor(MyCustomResourceProcessor())
}
```

The processors you add will be applied in addition to the built-in processors during the build process.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:366-371]()

### Enabling the Sandbox Resource Processor

KorGE includes a sandbox resource processor that can be enabled or disabled through the `gradle.properties` file:

```properties
enabledSandboxResourceProcessor=true
```

Sources: [gradle.properties:5-6]()

## Resource Processing Tasks

KorGE creates several Gradle tasks to manage resource processing:

1. **korgeProcessedResources[Target][Compilation]**: Processes resources for a specific target and compilation (e.g., `korgeProcessedResourcesJvmMain`)

2. **listKorgePlugins**: Lists all available resource processors

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:95-105]()

## Platform-Specific Resource Processing

The resource processing system handles platform-specific needs for different targets:

```mermaid
flowchart LR
    A["Source Resources"] --> B["Resource Processing"]
    B --> C["JVM"]
    B --> D["JavaScript"]
    B --> E["WebAssembly JS"]
    B --> F["Android"]
    B --> G["iOS"]
    
    subgraph "Platform-Specific Tasks"
        C --> C1["JVM Tasks"]
        D --> D1["JS Tasks"]
        E --> E1["WASM Tasks"]
        F --> F1["Android Tasks"]
        G --> G1["iOS Tasks"]
    end
    
    subgraph "Resource Transformations"
        C1 --> C2["JVM Resources"]
        D1 --> D2["JS Resources"]
        E1 --> E2["WASM Resources"]
        F1 --> F2["Android Resources"]
        G1 --> G2["iOS Resources"]
    end
```

### JVM Resources

For JVM targets, the processed resources are included in the JAR file. The task `jvmProcessResources` handles this process.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/JavaScript.kt:62-85]()

### JavaScript Resources

JavaScript resources undergo additional processing:
- The `jsProcessResources` task processes resources for JavaScript targets
- HTML templates are generated for browser deployment
- Resources are bundled using Esbuild or Webpack

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:62-85](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Esbuild.kt:60-85]()

### WebAssembly Resources

WebAssembly (WASM) resources are processed similarly to JavaScript resources but with WASM-specific considerations.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/Wasm.kt:14-55]()

### Android Resources

Android resources require special handling:
- Resources are placed in the appropriate Android resource directories
- The Android manifest is generated or modified
- Resources are bundled into the APK or AAB

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidDirect.kt:168-181](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/android/AndroidRun.kt:33-39]()

### iOS Resources

For iOS targets, resources are processed and bundled into the iOS application package.

## Integration with Build Process

The resource processing system integrates with the KorGE build pipeline through the following mechanisms:

1. **Task Dependencies**: Resource processing tasks are set as dependencies for compilation and packaging tasks.

2. **Target Configuration**: Each target platform (JVM, JS, Android, iOS) configures its own resource processing requirements.

3. **Gradle Task Graph**: The resource processing tasks are incorporated into the Gradle task graph.

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeProcessResources.kt:26-73](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/js/JavaScript.kt:66-86]()

## Customizing Resource Processing

### Creating Custom Resource Processors

You can create custom resource processors by implementing the `KorgeResourceProcessor` interface:

```kotlin
class MyCustomResourceProcessor : KorgeResourceProcessor {
    override fun processFolder(context: KorgeResourceProcessorContext) {
        // Implement resource processing logic
    }
}
```

Then register your processor using:

```kotlin
korge {
    addResourceProcessor(MyCustomResourceProcessor())
}
```

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:366-371]()

### Resource Processing Configuration Options

The KorGE extension provides several configuration options for resource processing:

| Option | Description |
|--------|-------------|
| `autoGenerateTypedResources` | Automatically generate typed resource accessors |
| `searchResourceProcessorsInMainSourceSet` | Search for resource processors in the main source set |
| `resourceProcessors` | List of registered resource processors |

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:147-148](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:367-371](), [buildSrc/src/main/kotlin/korlibs/korge/gradle/KorgeExtension.kt:465]()

## Conclusion

The resource processing system in KorGE provides a flexible mechanism for transforming and optimizing resources for different target platforms. By leveraging Gradle tasks and a modular processor architecture, it allows both built-in and custom resource transformations to be applied during the build process.

Understanding and configuring resource processing effectively can help optimize your game assets and improve cross-platform compatibility in your KorGE projects.