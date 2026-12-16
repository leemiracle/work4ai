<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Library Architecture and Build System · fetched 2026-11-13 -->

# Library Architecture and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/community/kotlin/CHANGELOG.md](sdks/community/kotlin/CHANGELOG.md)
- [sdks/community/kotlin/examples/chatapp-java/gradle/libs.versions.toml](sdks/community/kotlin/examples/chatapp-java/gradle/libs.versions.toml)
- [sdks/community/kotlin/examples/chatapp-java/settings.gradle](sdks/community/kotlin/examples/chatapp-java/settings.gradle)
- [sdks/community/kotlin/examples/chatapp-shared/settings.gradle.kts](sdks/community/kotlin/examples/chatapp-shared/settings.gradle.kts)
- [sdks/community/kotlin/examples/chatapp-shared/src/commonMain/kotlin/com/agui/example/chatapp/chat/ChatController.kt](sdks/community/kotlin/examples/chatapp-shared/src/commonMain/kotlin/com/agui/example/chatapp/chat/ChatController.kt)
- [sdks/community/kotlin/examples/chatapp-swiftui/gradle/libs.versions.toml](sdks/community/kotlin/examples/chatapp-swiftui/gradle/libs.versions.toml)
- [sdks/community/kotlin/examples/chatapp-swiftui/settings.gradle.kts](sdks/community/kotlin/examples/chatapp-swiftui/settings.gradle.kts)
- [sdks/community/kotlin/examples/chatapp-wearos/gradle/libs.versions.toml](sdks/community/kotlin/examples/chatapp-wearos/gradle/libs.versions.toml)
- [sdks/community/kotlin/examples/chatapp-wearos/settings.gradle.kts](sdks/community/kotlin/examples/chatapp-wearos/settings.gradle.kts)
- [sdks/community/kotlin/examples/chatapp/gradle/libs.versions.toml](sdks/community/kotlin/examples/chatapp/gradle/libs.versions.toml)
- [sdks/community/kotlin/examples/chatapp/settings.gradle.kts](sdks/community/kotlin/examples/chatapp/settings.gradle.kts)
- [sdks/community/kotlin/examples/chatapp/shared/build.gradle.kts](sdks/community/kotlin/examples/chatapp/shared/build.gradle.kts)
- [sdks/community/kotlin/examples/chatapp/shared/src/commonMain/kotlin/com/agui/example/chatapp/ui/screens/chat/components/MessageBubble.kt](sdks/community/kotlin/examples/chatapp/shared/src/commonMain/kotlin/com/agui/example/chatapp/ui/screens/chat/components/MessageBubble.kt)
- [sdks/community/kotlin/examples/tools/gradle/libs.versions.toml](sdks/community/kotlin/examples/tools/gradle/libs.versions.toml)
- [sdks/community/kotlin/library/README.md](sdks/community/kotlin/library/README.md)
- [sdks/community/kotlin/library/build.gradle.kts](sdks/community/kotlin/library/build.gradle.kts)
- [sdks/community/kotlin/library/gradle.properties](sdks/community/kotlin/library/gradle.properties)
- [sdks/community/kotlin/library/gradle/libs.versions.toml](sdks/community/kotlin/library/gradle/libs.versions.toml)
- [sdks/community/kotlin/publish.sh](sdks/community/kotlin/publish.sh)

</details>



## Purpose and Scope

This document details the Kotlin Multiplatform SDK's library architecture and its associated build system. It explains the multi-module Gradle project layout, Kotlin multiplatform target configuration, dependency management, and the pipeline for publishing artifacts to Maven Central. The SDK is designed to offer a seamless Kotlin-native experience for the AG-UI protocol across JVM, Android, and iOS platforms.

---

## Module Structure

The Kotlin SDK is organized as a multi-module Gradle project comprising three primary library modules, each fulfilling distinct roles, along with a dedicated examples directory for sample applications.

### Library Modules

| Module       | Artifact ID                            | Purpose                                    | Key Dependencies                        |
|--------------|-------------------------------------|--------------------------------------------|---------------------------------------|
| `kotlin-core` | `com.ag-ui.community:kotlin-core`   | Core protocol types, events, serialization | `kotlinx-serialization-json`, `kotlinx-datetime`, `kermit` |
| `kotlin-client` | `com.ag-ui.community:kotlin-client` | HTTP client, SSE streaming, agent SDKs     | `ktor-client`, depends on `core` and `tools` |
| `kotlin-tools` | `com.ag-ui.community:kotlin-tools`  | Tool execution system, error handling       | `kotlinx-coroutines`, depends on `core` |

### Module Dependency Graph

```mermaid
graph TB
    subgraph "Library_Modules"
        CORE["kotlin-core<br/>Events, Types, Serialization"]
        CLIENT["kotlin-client<br/>HttpAgent, SSE, State Management"]
        TOOLS["kotlin-tools<br/>Tool Execution, Circuit Breakers"]
    end
    
    subgraph "Example_Modules"
        EXTOOLS["examples/tools<br/>Tool Examples"]
        CHATAPP["examples/chatapp<br/>Chat Application"]
        CHATAPP_JAVA["examples/chatapp-java<br/>Java Chat Application"]
        CHATAPP_SWIFTUI["examples/chatapp-swiftui<br/>SwiftUI Chat Application"]
        CHATAPP_WEAROS["examples/chatapp-wearos<br/>Wear OS Chat Application"]
    end
    
    subgraph "External_Dependencies"
        KX["kotlinx-*<br/>serialization, coroutines, datetime"]
        KTOR["ktor-client-*<br/>HTTP + SSE transport"]
    end
    
    CLIENT -->|api| CORE
    CLIENT -->|api| TOOLS
    TOOLS -->|api| CORE
    
    EXTOOLS -->|implementation| CORE
    EXTOOLS -->|implementation| TOOLS
    EXTOOLS -->|testImplementation| CLIENT

    CHATAPP -->|implementation| CLIENT
    CHATAPP_JAVA -->|implementation| CLIENT
    CHATAPP_SWIFTUI -->|implementation| CLIENT
    CHATAPP_WEAROS -->|implementation| CLIENT
    
    CORE --> KX
    CLIENT --> KTOR
    CLIENT --> KX
    TOOLS --> KX
```

**Sources:**  
[sdks/community/kotlin/library/build.gradle.kts:152-165](),  
[sdks/community/kotlin/examples/tools/gradle/libs.versions.toml:27-29](),  
[sdks/community/kotlin/examples/chatapp/gradle/libs.versions.toml:29-31](),  
[sdks/community/kotlin/examples/chatapp-java/gradle/libs.versions.toml:31-33](),  
[sdks/community/kotlin/examples/chatapp-swiftui/gradle/libs.versions.toml:30-32](),  
[sdks/community/kotlin/examples/chatapp-wearos/gradle/libs.versions.toml:32-34]()

---

## Multiplatform Target Configuration

All library modules are consistently configured with the same set of Kotlin Multiplatform targets. This alignment ensures compatibility and reuse of compiled binaries across platforms.

### Supported Targets

```mermaid
graph LR
    subgraph "Kotlin_Multiplatform_Targets"
        ANDROID["androidTarget<br/>Android SDK 24-36"]
        JVM["jvm<br/>JVM 21"]
        IOSX64["iosX64<br/>Intel Mac Simulator"]
        IOSARM64["iosArm64<br/>Physical iOS Devices"]
        IOSSIM["iosSimulatorArm64<br/>Apple Silicon Simulator"]
    end
    
    subgraph "Platform-Specific_Engines"
        ANDROID --> ANDROID_ENGINE["ktor-client-android"]
        JVM --> JVM_ENGINE["ktor-client-cio / ktor-client-java"]
        IOSX64 --> IOS_ENGINE["ktor-client-darwin"]
        IOSARM64 --> IOS_ENGINE
        IOSSIM --> IOS_ENGINE
    end
    
    subgraph "Common_Source_Set"
        COMMON["commonMain<br/>Shared code across all platforms"]
    end
    
    ANDROID --> COMMON
    JVM --> COMMON
    IOSX64 --> COMMON
    IOSARM64 --> COMMON
    IOSSIM --> COMMON
```

| Target              | Compile Configuration                  | Notes                                   |
|---------------------|--------------------------------------|-----------------------------------------|
| `androidTarget`     | JVM 21, Compile SDK 36, Min SDK 24   | Publishes only `release` variant |
| `jvm`               | JVM 21                               | Uses JUnit Platform for testing [sdks/community/kotlin/library/build.gradle.kts:75-77]() |
| `iosX64`            | Native                              | Intel iOS Simulator                     |
| `iosArm64`          | Native                              | Physical iOS devices                    |
| `iosSimulatorArm64` | Native                              | Apple Silicon simulator                 |

### Source Set Hierarchy

- iOS targets use an aggregate source set named `iosMain` to share common iOS-specific code among `iosX64`, `iosArm64`, and `iosSimulatorArm64`.
- The client module configures `iosMain` to include `ktor-client-darwin`, while for JVM the client uses either `ktor-client-java` or `ktor-client-cio`.
- All other shared code resides in `commonMain`.

This hierarchical source set setup enables clean separation and reuse of platform-specific dependencies and code.

**Sources:**  
[sdks/community/kotlin/library/build.gradle.kts:75-77]()

---

## Build System and Gradle Configuration

### Root Build Script Architecture

The root `build.gradle.kts` governs the global versioning, plugin application, repository declarations, and common subproject configurations.

```mermaid
graph TB
    ROOT["build.gradle.kts<br/>Root project configuration"]
    
    subgraph "Version_Management"
        VERSION["version = '0.4.1'<br/>group = 'com.ag-ui.community'<br/>Single source of truth"]
    end
    
    subgraph "Applied_Plugins"
        KMP["kotlin('multiplatform')<br/>2.1.20"]
        SERIALIZATION["kotlin('plugin.serialization')<br/>2.1.20"]
        DOKKA["org.jetbrains.dokka<br/>2.0.0"]
        KOVER["org.jetbrains.kotlinx.kover<br/>0.8.3"]
        JRELEASER["org.jreleaser<br/>1.20.0"]
    end
    
    subgraph "Subproject_Configuration"
        MAVEN["maven-publish plugin<br/>Applied to all subprojects"]
        STAGING["staging-deploy directory<br/>rootProject.buildDir/staging-deploy"]
        DOKKA_SUB["Dokka + javadocJar<br/>Attached to JVM publications"]
    end
    
    ROOT --> VERSION
    ROOT --> KMP
    ROOT --> SERIALIZATION
    ROOT --> DOKKA
    ROOT --> KOVER
    ROOT --> JRELEASER
    
    ROOT --> MAVEN
    ROOT --> STAGING
    ROOT --> DOKKA_SUB
```

- Versions and group for all modules are centralized here.
- Plugins include Kotlin Multiplatform, Serialization, Dokka for docs, Kover for testing coverage, and JReleaser for publishing.
- The Maven Publish plugin is applied to all subprojects, configured to publish artifacts to a centralized staging directory inside the root project's build directory.
- Dokka documentation generation is attached only to the JVM artifact to meet Maven Central's requirements without duplicating javadoc JARs for other targets.

**Sources:**  
[sdks/community/kotlin/library/build.gradle.kts:12-31](),  
[sdks/community/kotlin/library/build.gradle.kts:41-57]()

### Centralized Versioning

The root `build.gradle.kts` defines:

```kotlin
version = "0.4.1"
group = "com.ag-ui.community"
```

These values propagate automatically to all subprojects and publishing processes.

**Sources:**  
[sdks/community/kotlin/library/build.gradle.kts:23-31](),  
[sdks/community/kotlin/library/build.gradle.kts:59-61](),  
[sdks/community/kotlin/CHANGELOG.md:10]()

---

## Publishing Pipeline

### Maven Publishing Configuration

Each module's `build.gradle.kts` configures publishing to target the common staging directory `build/staging-deploy` at the root project level.

```kotlin
extensions.configure<PublishingExtension> {
    repositories {
        maven {
            name = "jreleaserStaging"
            url = uri(rootProject.layout.buildDirectory.dir("staging-deploy"))
        }
    }
}
```

This setup allows JReleaser to gather all artifacts from one location before deploying.

### JReleaser Artifact Overrides for iOS

Since iOS native artifacts are `.klib` files rather than JARs, JReleaser is customized with `artifactOverride` entries to disable JAR validation for these native targets.

Overrides exist for every iOS variant across all modules (`core`, `client`, `tools`), ensuring iOS native builds publish correctly without errors.

### Continuous Integration and Release Automation

The GitHub Actions workflow implements the CI/CD pipeline:

- Runs on `macos-latest` to support iOS builds.
- Triggered manually via `workflow_dispatch` with optional `dry_run` input.
- Steps include checkout, JDK setup (JDK 21), Gradle setup, Android SDK installation, running tests (`./gradlew allTests`), caching build artifacts, and publishing.
- Publishing step calls `jreleaserDeploy` to push staged artifacts to Maven Central.
- Dry run mode simulates publishing without uploading.

```mermaid
graph TD
    TRIGGER["workflow_dispatch<br/>(dry_run: boolean)"]
    BUILD_AND_TEST_JOB["build-and-test Job"]
    PUBLISH_JOB["publish Job"]

    subgraph "build-and-test Job"
        BT_CHECKOUT["Checkout code"]
        BT_JDK["Set up JDK 21"]
        BT_GRADLE_SETUP["Setup Gradle"]
        BT_ANDROID_INSTALL["Install Android SDK"]
        BT_ANDROID_COMPONENTS["Install Android SDK 36 components"]
        BT_RUN_TESTS["Run tests<br/>(./gradlew allTests)"]
        BT_PARSE_RESULTS["Parse test results"]
        BT_UPLOAD_CACHE["Upload Gradle build cache"]
    end

    subgraph "publish Job"
        P_CHECKOUT["Checkout code"]
        P_JDK["Set up JDK 21"]
        P_GRADLE_SETUP["Setup Gradle"]
        P_ANDROID_INSTALL["Install Android SDK"]
        P_DOWNLOAD_CACHE["Download Gradle build cache"]
        P_DRY_RUN["Publish (dry-run)<br/>(if inputs.dry_run == true)"]
        P_PROD_PUBLISH["Publish to Maven Central<br/>(if inputs.dry_run == false)"]
        P_UPLOAD_LOGS["Upload JReleaser logs"]
    end

    TRIGGER --> BUILD_AND_TEST_JOB
    BUILD_AND_TEST_JOB --> PUBLISH_JOB

    BT_CHECKOUT --> BT_JDK
    BT_JDK --> BT_GRADLE_SETUP
    BT_GRADLE_SETUP --> BT_ANDROID_INSTALL
    BT_ANDROID_INSTALL --> BT_ANDROID_COMPONENTS
    BT_ANDROID_COMPONENTS --> BT_RUN_TESTS
    BT_RUN_TESTS --> BT_PARSE_RESULTS
    BT_PARSE_RESULTS --> BT_UPLOAD_CACHE

    P_CHECKOUT --> P_JDK
    P_JDK --> P_GRADLE_SETUP
    P_GRADLE_SETUP --> P_ANDROID_INSTALL
    P_ANDROID_INSTALL --> P_DOWNLOAD_CACHE
    P_DOWNLOAD_CACHE --> P_DRY_RUN
    P_DOWNLOAD_CACHE --> P_PROD_PUBLISH
    P_DRY_RUN --> P_UPLOAD_LOGS
    P_PROD_PUBLISH --> P_UPLOAD_LOGS
```

The `publish.sh` script:

- Cleans build and staging directories [sdks/community/kotlin/publish.sh:48]().
- Runs tests [sdks/community/kotlin/publish.sh:49]().
- Builds and publishes artifacts to the staging directory [sdks/community/kotlin/publish.sh:50]().
- Deploys via JReleaser to Maven Central (or performs a dry run) [sdks/community/kotlin/publish.sh:71]().

It validates required environment variables and supports dry-run mode for safe test publishing.

**Sources:**  
[sdks/community/kotlin/publish.sh:1-71]()

---

## Documentation and Coverage

### Dokka Documentation Configuration

The root Gradle build applies Dokka documentation generation to all subprojects. However, only the JVM publication attaches the generated `javadocJar` artifact for Maven Central compliance:

- This prevents attaching redundant docs to other platform artifacts like Android or iOS.
- A custom `dokkaHtmlMultiModule` task aggregates documentation from all modules into a unified multi-module HTML site with a master index [sdks/community/kotlin/library/build.gradle.kts:124-185]().

```kotlin
// Attaching javadocJar only to JVM publication
extensions.configure(PublishingExtension::class.java) {
    publications.withType(MavenPublication::class.java) {
        if (name.equals("jvm", ignoreCase = true)) {
            artifact(javadocJar)
        }
    }
}

// Unified multi-module Dokka HTML generation
tasks.register("dokkaHtmlMultiModule") {
    dependsOn(subprojects.map { "${it.name}:dokkaGenerate" })
    group = "documentation"
    description = "Generate unified HTML documentation for all modules"
    
    doLast {
        // Prepare master index and copy module docs to build/dokka/htmlMultiModule/
    }
}
```

### Code Coverage with Kover

The project uses kotlinx Kover plugin for test code coverage [sdks/community/kotlin/library/build.gradle.kts:19](). A root-level task `koverHtmlReportAll` triggers coverage reports across all library modules and consolidates them [sdks/community/kotlin/library/build.gradle.kts:117-121]().

**Sources:**  
[sdks/community/kotlin/library/build.gradle.kts:19](),  
[sdks/community/kotlin/library/build.gradle.kts:62-73](),  
[sdks/community/kotlin/library/build.gradle.kts:84-113](),  
[sdks/community/kotlin/library/build.gradle.kts:117-121]()

---

# Summary Diagram: Mapping Logical Modules to Gradle Modules and Packaging

```mermaid
graph LR
    AGUI_PROTOCOL["AG-UI Protocol Specification"]
    KOTLIN_SDK["Kotlin SDK"]
    
    subgraph "Gradle Project Structure"
        ROOT_BUILD["Root build.gradle.kts<br/>Version/Group + plugins"]
        MODULES["Modules"]
        CORE["kotlin-core<br/>Core types/events"]
        CLIENT["kotlin-client<br/>HttpAgent + SSE + SDK"]
        TOOLS["kotlin-tools<br/>Tool system + error handling"]
    end

    subgraph "Artifacts Published"
        CORE_ARTIFACT["com.ag-ui.community:kotlin-core<br/>Multiplatform (JVM/Android/iOS)"]
        CLIENT_ARTIFACT["com.ag-ui.community:kotlin-client"]
        TOOLS_ARTIFACT["com.ag-ui.community:kotlin-tools"]
    end

    AGUI_PROTOCOL --> KOTLIN_SDK
    KOTLIN_SDK --> ROOT_BUILD
    ROOT_BUILD --> MODULES
    MODULES --> CORE
    MODULES --> CLIENT
    MODULES --> TOOLS
    CORE --> CORE_ARTIFACT
    CLIENT --> CLIENT_ARTIFACT
    TOOLS --> TOOLS_ARTIFACT
```

**Sources:**  
[sdks/community/kotlin/library/build.gradle.kts:1-186]()

# Summary Diagram: Relation of Build System to Publishing Pipeline

```mermaid
graph TD
    DEV["Developer"]
    GIT["GitHub Repository"]
    CI["GitHub Actions CI/CD Pipeline"]
    JRELEASER["JReleaser"]
    MAVEN["Maven Central"]

    DEV --> GIT
    GIT --> CI
    CI --> JRELEASER
    JRELEASER --> MAVEN
    DEV -->|Runs manual publish.sh| JRELEASER
```

**Sources:**  
[sdks/community/kotlin/publish.sh:1-71]()

---

