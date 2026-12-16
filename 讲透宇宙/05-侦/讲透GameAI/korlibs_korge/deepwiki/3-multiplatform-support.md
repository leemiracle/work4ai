<!-- source: DeepWiki mcp.deepwiki.com · repo korlibs/korge · page 3 Multiplatform Support · fetched 2026-11-12 -->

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

