<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 7 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/build.gradle.kts](composeApp/build.gradle.kts)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



This document covers the build system, development environment setup, and release management for Dalvikus. It describes the Gradle-based build configuration, dependency management for Android reverse engineering tools, cross-platform compilation targets, and the development workflow.

For information about application configuration and settings management, see [Configuration and Settings](#6). For details about external tool integration during runtime, see [Android SDK Integration](#7.3).

## Build Configuration

Dalvikus uses a Gradle-based build system with Kotlin Multiplatform and Compose Multiplatform to create a cross-platform desktop application. The build is configured to target the JVM platform and produce native distributions for multiple operating systems.

### Core Build Structure

```mermaid
graph TD
    subgraph "Build Configuration"
        buildGradle["build.gradle.kts<br/>Main Build Script"]
        libsVersions["libs.versions.toml<br/>Version Catalog"]
        proguardRules["proguard-rules.pro<br/>Code Shrinking Rules"]
    end
    
    subgraph "Gradle Plugins"
        multiplatform["kotlin.multiplatform<br/>Cross-platform Support"]
        composeCompiler["kotlin.plugin.compose<br/>Compose Compiler"]
        compose["jetbrains.compose<br/>Compose Multiplatform"]
        hotReload["compose.hot-reload<br/>Development Hot Reload"]
    end
    
    subgraph "Build Targets"
        jvmTarget["JVM Target<br/>Desktop Application"]
        commonMain["commonMain<br/>Shared Source Set"]
        commonTest["commonTest<br/>Shared Test Code"]
        jvmMain["jvmMain<br/>JVM-specific Code"]
    end
    
    buildGradle --> multiplatform
    buildGradle --> composeCompiler
    buildGradle --> compose
    buildGradle --> hotReload
    libsVersions --> buildGradle
    
    multiplatform --> jvmTarget
    jvmTarget --> commonMain
    jvmTarget --> commonTest
    jvmTarget --> jvmMain
    
    proguardRules -.->|"Optional"| buildGradle
```

The build system is configured with a main class of `MainKt` and application version `1.0.9`. ProGuard optimization is available but currently disabled in the release build type.

Sources: [composeApp/build.gradle.kts:6-11](), [composeApp/build.gradle.kts:68-80]()

### Dependency Management

Dalvikus integrates numerous external libraries for Android reverse engineering functionality. Dependencies are organized by category and managed through a centralized version catalog.

| Category | Libraries | Purpose |
|----------|-----------|---------|
| **UI Framework** | `compose.runtime`, `compose.foundation`, `compose.material3` | Compose Multiplatform UI |
| **Android Tools** | `smali`, `smaliDexlib2`, `smaliBaksmali`, `apksig`, `ddmlib` | Core Android reverse engineering |
| **Decompilers** | `jadx`, `cfr`, `vineflower`, `dex2jarNicoMexis` | Java decompilation from bytecode |
| **Language Processing** | `antlr4` | Parser generation for syntax highlighting |
| **Utilities** | `kermit`, `multiplatformSettings`, `kotlinxCoroutinesSwing` | Logging, settings, async operations |

```mermaid
graph LR
    subgraph "Version Catalog"
        versionsToml["libs.versions.toml"]
    end
    
    subgraph "Android Reverse Engineering"
        smali["smali: 3.0.9<br/>Dalvik Assembly"]
        jadx["jadx: 1.5.2<br/>DEX to Java"]
        apksig["apksig: 8.13.0-alpha04<br/>APK Signing"]
        ddmlib["ddmlib: 31.13.0-alpha04<br/>ADB Communication"]
        apktool["apktoolLib: 2.12.0<br/>APK Resource Processing"]
    end
    
    subgraph "Additional Decompilers"
        cfr["cfr: 0.152<br/>Java Decompiler"]
        vineflower["vineflower: 1.11.1<br/>Java Decompiler"]
        dex2jar["dex2jarNicoMexis: 2.4.32<br/>DEX to JAR"]
    end
    
    subgraph "Language Processing"
        antlr["antlr4: 4.13.2<br/>Parser Generator"]
    end
    
    versionsToml --> smali
    versionsToml --> jadx
    versionsToml --> apksig
    versionsToml --> ddmlib
    versionsToml --> apktool
    versionsToml --> cfr
    versionsToml --> vineflower
    versionsToml --> dex2jar
    versionsToml --> antlr
```

Sources: [gradle/libs.versions.toml:11-19](), [gradle/libs.versions.toml:29-42](), [composeApp/build.gradle.kts:35-52]()

## Cross-Platform Distribution

The build system generates native distributions for multiple operating systems using Compose Multiplatform's packaging capabilities. Each platform has specific configuration for icons, package formats, and metadata.

### Platform Targets

```mermaid
graph TD
    subgraph "Native Distribution Config"
        nativeDistributions["nativeDistributions<br/>Common Settings"]
        packageMetadata["Package Metadata<br/>Name, Version, Vendor"]
        jvmModules["JVM Modules<br/>jdk.zipfs for DEX2JAR"]
    end
    
    subgraph "Linux Distribution"
        linuxDeb["TargetFormat.Deb<br/>Ubuntu/Debian Package"]
        linuxIcon["logo.png<br/>Linux Icon"]
        debMaintainer["debMaintainer<br/>Package Maintainer"]
    end
    
    subgraph "Windows Distribution" 
        windowsMsi["TargetFormat.Msi<br/>Windows Installer"]
        windowsExe["TargetFormat.Exe<br/>Windows Executable"]
        windowsIcon["logo.ico<br/>Windows Icon"]
        windowsShortcuts["Desktop & Menu Shortcuts"]
    end
    
    subgraph "macOS Distribution"
        macosDmg["TargetFormat.Dmg<br/>macOS Disk Image"]
        macosIcon["logo.icns<br/>macOS Icon"]
        bundleId["Bundle ID<br/>me.lkl.dalvikus.desktopApp"]
    end
    
    nativeDistributions --> packageMetadata
    nativeDistributions --> jvmModules
    nativeDistributions --> linuxDeb
    nativeDistributions --> windowsMsi
    nativeDistributions --> windowsExe  
    nativeDistributions --> macosDmg
    
    linuxDeb --> linuxIcon
    linuxDeb --> debMaintainer
    windowsMsi --> windowsIcon
    windowsExe --> windowsIcon
    windowsMsi --> windowsShortcuts
    windowsExe --> windowsShortcuts
    macosDmg --> macosIcon
    macosDmg --> bundleId
```

The build includes the `jdk.zipfs` module specifically to support DEX2JAR functionality, demonstrating integration with Android reverse engineering tools at the JVM module level.

Sources: [composeApp/build.gradle.kts:84-117]()

## Development Environment

### Hot Reload and Development Features

The development environment includes Compose Hot Reload for rapid iteration during UI development. The hot reload system is configured to use the same main class as the production build.

```mermaid
graph LR
    subgraph "Development Tools"
        hotReloadPlugin["compose.hot-reload<br/>Plugin"]
        composeHotRun["ComposeHotRun<br/>Gradle Task"]
        mainClass["MainKt<br/>Application Entry Point"]
    end
    
    subgraph "Compiler Features"
        composeCompiler["Compose Compiler"]
        optimizeNonSkipping["OptimizeNonSkippingGroups<br/>Performance Feature"]
    end
    
    hotReloadPlugin --> composeHotRun
    composeHotRun --> mainClass
    composeCompiler --> optimizeNonSkipping
```

Sources: [composeApp/build.gradle.kts:121-127]()

### Version Management

Application versioning is centralized and used across build configuration, JVM arguments, and package metadata. The current version is defined as a build variable and propagated to the runtime environment.

| Configuration | Usage |
|---------------|-------|
| `appVersion` | Build script variable set to "1.0.9" |
| `packageVersion` | Native distribution package version |
| `app.version` | JVM system property for runtime access |

Sources: [composeApp/build.gradle.kts:68](), [composeApp/build.gradle.kts:82](), [composeApp/build.gradle.kts:91]()

## Release Management

### GitHub Integration

The application includes functionality for checking the latest release from GitHub, enabling update notifications and version comparison.

```mermaid
graph LR
    subgraph "GitHub API Integration"
        getLatestReleaseTag["getLatestReleaseTag()<br/>API Client Function"]
        githubApi["GitHub REST API<br/>/repos/owner/repo/releases/latest"]
        tagRegex["Tag Extraction<br/>Regex Pattern Matching"]
    end
    
    subgraph "Release Information"
        tagName["tag_name<br/>Release Version"]
        responseJson["JSON Response<br/>Release Metadata"]
    end
    
    getLatestReleaseTag --> githubApi
    githubApi --> responseJson
    responseJson --> tagRegex
    tagRegex --> tagName
```

The `getLatestReleaseTag` function in the GitHub utility handles API communication with proper error handling and manual JSON parsing for extracting release tag information.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/util/GitHub.kt:9-37]()

---

