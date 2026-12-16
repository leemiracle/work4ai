<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/FluidMarkdown · page 5 Build System and Configuration · fetched 2026-11-22 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/AntFluid/app-sample/build.gradle](Android/AntFluid/app-sample/build.gradle)
- [Android/AntFluid/app-sample/proguard-rules.pro](Android/AntFluid/app-sample/proguard-rules.pro)
- [Android/AntFluid/app-sample/src/main/AndroidManifest.xml](Android/AntFluid/app-sample/src/main/AndroidManifest.xml)

</details>



## Purpose and Scope

This document describes the build system configuration for the FluidMarkdown Android application. It covers the Gradle build setup, SDK targeting, dependency management, and Android application manifest configuration for the `app-sample` module. This page provides an overview of how the Android application is compiled, packaged, and configured for deployment.

For detailed information about specific configuration aspects, see:
- Gradle build scripts and dependencies: [5.1](#5.1)
- Android Manifest configuration: [5.2](#5.2)
- ProGuard optimization rules: [5.3](#5.3)

---

## Build System Overview

The FluidMarkdown Android application uses the **Gradle build system** with Kotlin DSL for build configuration. The build system is based on the Android Gradle Plugin and supports Kotlin and Jetpack Compose through version catalog-based plugin management.

### Build Configuration Architecture

```mermaid
graph TB
    subgraph "Build System Entry Points"
        BUILDGRADLE["build.gradle<br/>(app-sample module)"]
        MANIFEST["AndroidManifest.xml"]
        PROGUARD["proguard-rules.pro"]
    end
    
    subgraph "Plugin Configuration"
        ANDROIDPLUGIN["android.application plugin"]
        KOTLINPLUGIN["kotlin.android plugin"]
        COMPOSEPLUGIN["kotlin.compose plugin"]
    end
    
    subgraph "Build Outputs"
        DEBUG["Debug APK<br/>(minifyEnabled: false)"]
        RELEASE["Release APK<br/>(minifyEnabled: false)"]
    end
    
    subgraph "External Dependencies"
        ANDROIDX["AndroidX Libraries"]
        COMPOSE["Compose BOM"]
        GLIDE["Glide 5.0.4"]
        FLUIDMD["fluid-markdown module"]
    end
    
    BUILDGRADLE -->|"applies"| ANDROIDPLUGIN
    BUILDGRADLE -->|"applies"| KOTLINPLUGIN
    BUILDGRADLE -->|"applies"| COMPOSEPLUGIN
    BUILDGRADLE -->|"references"| PROGUARD
    BUILDGRADLE -->|"declares"| ANDROIDX
    BUILDGRADLE -->|"declares"| COMPOSE
    BUILDGRADLE -->|"declares"| GLIDE
    BUILDGRADLE -->|"api dependency"| FLUIDMD
    
    MANIFEST -->|"configures"| DEBUG
    MANIFEST -->|"configures"| RELEASE
    
    ANDROIDPLUGIN -->|"produces"| DEBUG
    ANDROIDPLUGIN -->|"produces"| RELEASE
    
    PROGUARD -.->|"(not active)"| RELEASE
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-59](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34]()

The build system uses three Gradle plugins applied via version catalog aliases:
- `libs.plugins.android.application` - Enables Android application module functionality
- `libs.plugins.kotlin.android` - Adds Kotlin language support
- `libs.plugins.kotlin.compose` - Enables Jetpack Compose compiler integration

---

## SDK Configuration and Version Targets

The application is configured to support a wide range of Android devices through appropriate SDK version targeting:

| Configuration | Value | Description |
|--------------|-------|-------------|
| **namespace** | `com.fluid.afm` | Application package namespace |
| **compileSdk** | `35` | Android 15 (API level 35) - compilation target |
| **minSdk** | `21` | Android 5.0 Lollipop (API level 21) - minimum supported |
| **targetSdk** | `35` | Android 15 (API level 35) - target platform version |
| **versionCode** | `1` | Internal version number for Play Store |
| **versionName** | `"1.0"` | User-visible version string |

**Sources:** [Android/AntFluid/app-sample/build.gradle:8-16]()

### Java Version Compatibility

The build system is configured to use Java 11 as the compilation and runtime target:

| Setting | Value |
|---------|-------|
| **sourceCompatibility** | `JavaVersion.VERSION_11` |
| **targetCompatibility** | `JavaVersion.VERSION_11` |
| **jvmTarget** | `'11'` (Kotlin) |

This configuration ensures compatibility with modern Java language features while maintaining support for devices running Android 5.0 and above.

**Sources:** [Android/AntFluid/app-sample/build.gradle:27-33]()

---

## Dependency Management

The application uses Gradle version catalogs (referenced through the `libs` accessor) for centralized dependency management. Dependencies are organized into functional categories:

### Dependency Graph

```mermaid
graph LR
    subgraph "app-sample Module"
        APP["app-sample"]
    end
    
    subgraph "Core Library"
        FLUIDMD["fluid-markdown<br/>(api dependency)"]
    end
    
    subgraph "AndroidX Core"
        APPCOMPAT["androidx.appcompat"]
        COREKTX["androidx.core.ktx"]
        LIFECYCLE["androidx.lifecycle.runtime.ktx"]
        ACTIVITY["androidx.activity"]
        ACTIVITYCOMPOSE["androidx.activity.compose"]
        CONSTRAINT["androidx.constraintlayout"]
    end
    
    subgraph "Jetpack Compose"
        COMPOSEBOM["androidx.compose.bom<br/>(platform)"]
        UI["androidx.ui"]
        UIGRAPHICS["androidx.ui.graphics"]
        UITOOLING["androidx.ui.tooling.preview"]
        MATERIAL3["androidx.material3"]
    end
    
    subgraph "Material Design"
        MATERIAL["material"]
    end
    
    subgraph "Image Loading"
        GLIDE["Glide 5.0.4"]
    end
    
    subgraph "Testing"
        JUNIT["junit"]
        ANDROIDXJUNIT["androidx.junit"]
        ESPRESSO["androidx.espresso.core"]
        UITEST["androidx.ui.test.junit4"]
    end
    
    APP -->|"api"| FLUIDMD
    APP -->|"implementation"| APPCOMPAT
    APP -->|"implementation"| COREKTX
    APP -->|"implementation"| LIFECYCLE
    APP -->|"implementation"| ACTIVITY
    APP -->|"implementation"| ACTIVITYCOMPOSE
    APP -->|"implementation"| CONSTRAINT
    APP -->|"implementation"| MATERIAL
    APP -->|"implementation"| GLIDE
    
    APP -->|"implementation platform"| COMPOSEBOM
    COMPOSEBOM -.->|"provides versions for"| UI
    COMPOSEBOM -.->|"provides versions for"| UIGRAPHICS
    COMPOSEBOM -.->|"provides versions for"| UITOOLING
    COMPOSEBOM -.->|"provides versions for"| MATERIAL3
    
    APP -->|"implementation"| UI
    APP -->|"implementation"| UIGRAPHICS
    APP -->|"implementation"| UITOOLING
    APP -->|"implementation"| MATERIAL3
    
    APP -->|"testImplementation"| JUNIT
    APP -->|"androidTestImplementation"| ANDROIDXJUNIT
    APP -->|"androidTestImplementation"| ESPRESSO
    APP -->|"androidTestImplementation"| UITEST
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-59]()

### Key Dependencies

| Dependency | Configuration | Purpose |
|-----------|---------------|---------|
| `project(':fluid-markdown')` | `api` | Core markdown rendering library (exposed to consumers) |
| `androidx.appcompat` | `implementation` | Backward-compatible Android UI components |
| `androidx.core.ktx` | `implementation` | Kotlin extensions for Android APIs |
| `androidx.lifecycle.runtime.ktx` | `implementation` | Lifecycle-aware components |
| `androidx.compose.bom` | `implementation platform` | Bill of Materials for Compose version alignment |
| `androidx.material3` | `implementation` | Material Design 3 components |
| `com.github.bumptech.glide:glide:5.0.4` | `implementation` | Image loading and caching library |
| `junit` | `testImplementation` | Unit testing framework |
| `androidx.espresso.core` | `androidTestImplementation` | UI testing framework |

**Important:** The `fluid-markdown` dependency uses the `api` configuration, which means it is exposed to any module that depends on `app-sample`. This allows activities and components in the sample app to directly use types from the core markdown library.

**Sources:** [Android/AntFluid/app-sample/build.gradle:36-59]()

---

## Build Configuration Files

### File Structure and Relationships

```mermaid
graph TB
    subgraph "Configuration Files"
        BUILDGRADLE["build.gradle<br/>Line 1-59"]
        MANIFEST["AndroidManifest.xml<br/>Line 1-34"]
        PROGUARD["proguard-rules.pro<br/>Line 1-21"]
    end
    
    subgraph "Application Components"
        MAINACTIVITY["MainActivity<br/>(launcher activity)"]
        PRINTERACTIVITY["PrinterActivity"]
        LISTACTIVITY["ListActivity"]
    end
    
    subgraph "Build Process"
        COMPILE["Compilation<br/>(compileSdk 35)"]
        PACKAGE["Packaging<br/>(namespace com.fluid.afm)"]
        SIGN["Signing<br/>(debug/release)"]
    end
    
    subgraph "Application Metadata"
        APPNAME["app_name"]
        APPICON["ic_launcher"]
        THEME["Theme.AntFluidMarkdown"]
    end
    
    BUILDGRADLE -->|"configures"| COMPILE
    BUILDGRADLE -->|"references"| PROGUARD
    BUILDGRADLE -->|"defines namespace"| PACKAGE
    
    MANIFEST -->|"declares"| MAINACTIVITY
    MANIFEST -->|"declares"| PRINTERACTIVITY
    MANIFEST -->|"declares"| LISTACTIVITY
    MANIFEST -->|"specifies"| APPNAME
    MANIFEST -->|"specifies"| APPICON
    MANIFEST -->|"specifies"| THEME
    
    COMPILE -->|"produces"| PACKAGE
    PACKAGE -->|"includes"| MAINACTIVITY
    PACKAGE -->|"includes"| PRINTERACTIVITY
    PACKAGE -->|"includes"| LISTACTIVITY
    PACKAGE -->|"proceeds to"| SIGN
    
    PROGUARD -.->|"not active<br/>(minifyEnabled: false)"| PACKAGE
```

**Sources:** [Android/AntFluid/app-sample/build.gradle:1-59](), [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

### build.gradle

The primary build configuration file located at [Android/AntFluid/app-sample/build.gradle:1-59](). This file:
- Applies Android and Kotlin plugins via version catalog
- Configures SDK targets and version information
- Declares all project dependencies
- Defines build types (debug and release)
- Sets Java/Kotlin compilation options

### AndroidManifest.xml

The Android application manifest located at [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:1-34](). This file:
- Declares the application package and namespace
- Configures application-level settings (icon, theme, backup rules)
- Declares all activities with their properties
- Specifies the launcher activity via intent filters
- Configures activity export status for security

### proguard-rules.pro

ProGuard configuration file located at [Android/AntFluid/app-sample/proguard-rules.pro:1-21](). Contains commented-out rules for:
- WebView JavaScript interface preservation
- Line number information for debugging
- Source file name obfuscation

**Note:** ProGuard is currently not active in the build configuration (`minifyEnabled false` in [Android/AntFluid/app-sample/build.gradle:23]()).

---

## Application Manifest Configuration

The `AndroidManifest.xml` declares three activities with specific configurations:

| Activity | Package | Export Status | Special Configuration |
|----------|---------|---------------|----------------------|
| `MainActivity` | `com.fluid.markdown.MainActivity` | `exported="true"` | Launcher activity with MAIN/LAUNCHER intent filter |
| `PrinterActivity` | `com.fluid.markdown.demos.PrinterActivity` | Not specified (defaults to false) | Uses theme `Theme.AntFluidMarkdown` |
| `ListActivity` | `com.fluid.markdown.demos.ListActivity` | `exported="false"` | Internal activity only |

**Sources:** [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:15-31]()

### Application-Level Settings

The application element [Android/AntFluid/app-sample/src/main/AndroidManifest.xml:5-14]() configures:

| Setting | Value | Purpose |
|---------|-------|---------|
| `allowBackup` | `true` | Enable automatic data backup |
| `dataExtractionRules` | `@xml/data_extraction_rules` | Android 12+ backup configuration |
| `fullBackupContent` | `@xml/backup_rules` | Legacy backup configuration |
| `icon` | `@mipmap/ic_launcher` | Application icon |
| `roundIcon` | `@mipmap/ic_launcher_round` | Round application icon for supported launchers |
| `supportsRtl` | `true` | Enable right-to-left layout support |
| `theme` | `@style/Theme.AntFluidMarkdown` | Application-wide theme |

---

## Build Types and Optimization

The build configuration defines two build types in [Android/AntFluid/app-sample/build.gradle:21-26]():

### Release Build Type

```
buildTypes {
    release {
        minifyEnabled false
        proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
    }
}
```

**Configuration:**
- **Code minification:** Disabled (`minifyEnabled false`)
- **ProGuard files:** Referenced but not applied due to disabled minification
- **Purpose:** Currently configured for development-friendly release builds without code obfuscation

### Debug Build Type

The debug build type uses default settings (not explicitly declared in the configuration), which include:
- Debug symbols enabled
- No code minification
- Debuggable flag set to true
- Debug signing configuration

**Note:** The absence of active code minification suggests the project prioritizes debuggability and development convenience over APK size optimization. ProGuard rules are prepared in [Android/AntFluid/app-sample/proguard-rules.pro:1-21]() but remain inactive until `minifyEnabled` is set to `true`.

**Sources:** [Android/AntFluid/app-sample/build.gradle:21-26](), [Android/AntFluid/app-sample/proguard-rules.pro:1-21]()

---

## Test Configuration

The build configuration includes support for both unit tests and instrumented Android tests:

### Test Infrastructure

| Test Type | Runner/Framework | Dependencies |
|-----------|-----------------|--------------|
| **Unit Tests** | JUnit | `libs.junit` (testImplementation) |
| **Instrumented Tests** | AndroidJUnitRunner | `libs.androidx.junit`, `libs.androidx.espresso.core` (androidTestImplementation) |
| **Compose UI Tests** | Compose Test Framework | `libs.androidx.ui.test.junit4` (androidTestImplementation) |

The test instrumentation runner is configured at [Android/AntFluid/app-sample/build.gradle:18]():
```
testInstrumentationRunner "androidx.test.runner.AndroidJUnitRunner"
```

This runner enables instrumented tests to execute on Android devices or emulators, with support for Espresso UI testing and Compose test assertions.

**Sources:** [Android/AntFluid/app-sample/build.gradle:18](), [Android/AntFluid/app-sample/build.gradle:50-56]()

---

## Module Relationships

The `app-sample` module depends on the `fluid-markdown` module using the `api` configuration:

```
dependencies {
    api project(':fluid-markdown')
    ...
}
```

**Dependency Type:** `api` (as opposed to `implementation`)

**Implications:**
- The `fluid-markdown` module and its transitive dependencies are exposed to any code that depends on `app-sample`
- Activities like `MainActivity`, `PrinterActivity`, and `ListActivity` can directly import and use classes from the `fluid-markdown` module
- Types from `fluid-markdown` (such as `PrinterMarkDownTextView`, `MarkdownStyles`, `MarkdownParser`) are part of the public API surface of `app-sample`

**Sources:** [Android/AntFluid/app-sample/build.gradle:46]()

---

