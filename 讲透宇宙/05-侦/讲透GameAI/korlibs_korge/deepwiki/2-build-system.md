<!-- source: DeepWiki mcp.deepwiki.com · repo korlibs/korge · page 2 Build System · fetched 2026-11-12 -->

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

