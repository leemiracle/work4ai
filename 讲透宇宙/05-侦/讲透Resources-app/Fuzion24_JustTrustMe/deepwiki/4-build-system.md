<!-- source: DeepWiki mcp.deepwiki.com · repo Fuzion24/JustTrustMe · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/build.gradle](app/build.gradle)
- [build.gradle](build.gradle)
- [build.sh](build.sh)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the build system used by the JustTrustMe Xposed module. It covers the Gradle configuration files, build process, and dependencies required to build the module into a deployable APK. For information about the Xposed Framework integration, see [Xposed Framework Integration](#3).

## Build System Overview

JustTrustMe uses Gradle as its build system. The project follows a standard Android Gradle project structure with configuration spread across multiple files that define how the module should be compiled, packaged, and signed.

The build system serves these key purposes:
- Configuring application properties (package name, versions, SDK targets)
- Managing dependencies
- Building and signing the APK

```mermaid
graph TD
    A["Root build.gradle"] --> B["Gradle Plugin Configuration"]
    A --> C["Repository Configuration"]
    
    D["app/build.gradle"] --> E["App Configuration"]
    D --> F["Build Types"]
    D --> G["Dependencies"]
    
    H["gradle-wrapper.properties"] --> I["Gradle Version"]
    
    J["build.sh"] --> K["Build Process Automation"]
    J --> L["APK Signing"]
    
    E --> E1["SDK Versions"]
    E --> E2["App Metadata"]
    E --> E3["Legacy Library Configuration"]
```

Sources: [build.gradle](), [app/build.gradle](), [gradle/wrapper/gradle-wrapper.properties](), [build.sh]()

## Gradle Configuration

### Root Build Configuration

The root `build.gradle` file sets up the project-wide build environment:

```mermaid
graph LR
    A["build.gradle"] --> B["Repository Configuration"]
    A --> C["Gradle Plugin Version"]
    
    B --> B1["google()"]
    B --> B2["jcenter()"]
    
    C --> C1["com.android.tools.build:gradle:7.2.1"]
```

The root configuration:
- Configures repositories (Google and JCenter) for dependency resolution
- Specifies Android Gradle plugin version 7.2.1
- Sets up repository configuration for all project modules

Sources: [build.gradle:3-21]()

### App-Level Build Configuration

The app-level `build.gradle` contains application-specific configurations:

```mermaid
graph TD
    A["app/build.gradle"] --> B["Android Configuration"]
    A --> C["Dependencies"]
    
    B --> B1["SDK Versions"]
    B --> B2["Application ID & Version"]
    B --> B3["Build Types"]
    B --> B4["Legacy Library Support"]
    
    B1 --> B1A["compileSdkVersion: 30"]
    B1 --> B1B["minSdkVersion: 16"]
    B1 --> B1C["targetSdkVersion: 30"]
    
    B2 --> B2A["applicationId: 'just.trust.me'"]
    B2 --> B2B["versionCode: 3"]
    B2 --> B2C["versionName: '.3'"]
    
    B3 --> B3A["release (minifyEnabled: false)"]
    
    C --> C1["compileOnly: Local JAR files"]
    C --> C2["implementation: Apache HTTP components"]
```

Key configurations include:
- **Application ID**: `just.trust.me`
- **SDK Versions**:
  - Compile SDK: 30
  - Minimum SDK: 16
  - Target SDK: 30
- **Version Information**:
  - Version Code: 3
  - Version Name: .3
- **Build Types**:
  - Release configuration with code minification disabled
- **Special Configuration**:
  - Addition of the legacy Apache HTTP library support

Sources: [app/build.gradle:3-21]()

### Gradle Wrapper

The Gradle Wrapper ensures developers use a consistent Gradle version, specified in `gradle-wrapper.properties`:

| Property | Value |
|----------|-------|
| distributionUrl | https://services.gradle.org/distributions/gradle-7.3.3-all.zip |
| distributionBase | GRADLE_USER_HOME |
| distributionPath | wrapper/dists |
| zipStoreBase | GRADLE_USER_HOME |
| zipStorePath | wrapper/dists |

This configuration specifies Gradle version 7.3.3 with the full distribution package that includes documentation and source code.

Sources: [gradle/wrapper/gradle-wrapper.properties]()

## Dependencies

JustTrustMe has minimal external dependencies:

```mermaid
graph TD
    A["Dependencies"] --> B["Local JAR Dependencies"]
    A --> C["External Dependencies"]
    
    B --> B1["Libraries in 'libs' folder"]
    C --> C1["org.apache.httpcomponents:httpcore:4.4.2"]
    
    D["Legacy Libraries"] --> D1["org.apache.http.legacy"]
```

The module includes:
- **Local dependencies**: JAR files in the 'libs' directory (likely containing Xposed API)
- **External dependencies**: Apache HTTP Core 4.4.2 
- **Legacy libraries**: Apache HTTP legacy support is explicitly enabled

Sources: [app/build.gradle:23-26](), [app/build.gradle:20]()

## Build Process

The build process is automated through a shell script (`build.sh`) that orchestrates the build and signing steps:

```mermaid
sequenceDiagram
    participant BS as "build.sh"
    participant GW as "Gradle Wrapper"
    participant G as "Gradle Build System"
    participant AP as "APK Processor"
    
    BS->>GW: Execute "./gradlew assembleRelease"
    GW->>G: Invoke Gradle build with release configuration
    G->>G: Compile, package resources, and create unsigned APK
    G-->>BS: Return unsigned APK
    BS->>BS: Copy to "bin/JustTrustMe.apk"
    BS->>AP: Call "signapk" to sign the APK
    AP-->>BS: Return signed APK
```

The build script performs these operations:
1. Sets the output path to `bin/JustTrustMe.apk`
2. Creates the `bin` directory if it doesn't exist
3. Executes Gradle's `assembleRelease` task to build the release APK
4. Copies the unsigned APK to the specified output path
5. Signs the APK using an external tool called `signapk`

Sources: [build.sh]()

## Build System Architecture

The following diagram illustrates the complete build system architecture and the relationships between all components:

```mermaid
graph TB
    subgraph "Configuration Files"
        A["build.gradle (Root)"]
        B["app/build.gradle"]
        C["gradle/wrapper/gradle-wrapper.properties"]
    end
    
    subgraph "Build Process"
        D["build.sh"]
        E["gradlew (Gradle Wrapper)"]
        F["Gradle Build System"]
    end
    
    subgraph "Outputs"
        G["app-release-unsigned.apk"]
        H["JustTrustMe.apk (Signed)"]
    end
    
    A --> F
    B --> F
    C --> E
    E --> F
    
    D --> E
    F --> G
    D --> G
    G --> H
    
    I["External Sign Tool (signapk)"] --> H
    D --> I
    
    A --> A1["Repositories Configuration"]
    A --> A2["Plugin Version"]
    
    B --> B1["SDK Configuration"]
    B --> B2["App Configuration"]
    B --> B3["Dependencies"]
    
    C --> C1["Gradle Version: 7.3.3"]
```

Sources: [build.gradle](), [app/build.gradle](), [gradle/wrapper/gradle-wrapper.properties](), [build.sh]()

## Build Configuration Relationship to Code

This diagram shows how the build configuration components relate to the actual code implementation:

```mermaid
graph LR
    subgraph "Build Configuration"
        A["app/build.gradle"] 
        B["applicationId: 'just.trust.me'"]
        C["Apache HTTP dependencies"]
    end
    
    subgraph "Code Implementation"
        D["Main.java (Xposed Module)"]
        E["HTTP/HTTPS Interception"]
        F["Apache HttpClient Hooks"]
    end
    
    A -- "configures" --> B
    A -- "defines" --> C
    
    B -- "defines package for" --> D
    C -- "enables" --> F
    F -- "implemented in" --> D
    D -- "contains" --> E
```

Sources: [app/build.gradle:6](), [app/build.gradle:20](), [app/build.gradle:25]()

## Conclusion

The JustTrustMe module uses a straightforward Gradle-based build system typical of Android applications. Its configuration spans multiple Gradle files that specify the application metadata, dependencies, and build process. The automated build script (`build.sh`) simplifies the build and signing process, producing a ready-to-install APK file.

Understanding this build system is crucial for developers who want to modify, extend, or build the JustTrustMe module from source code.

---

