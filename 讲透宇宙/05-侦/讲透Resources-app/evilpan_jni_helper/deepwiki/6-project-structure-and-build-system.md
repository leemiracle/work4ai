<!-- source: DeepWiki mcp.deepwiki.com · repo evilpan/jni_helper · page 6 Project Structure and Build System · fetched 2026-11-16 -->

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_apk/.idea/other.xml](demo_apk/.idea/other.xml)
- [demo_apk/app/build.gradle.kts](demo_apk/app/build.gradle.kts)

</details>



This document covers the project organization, build configuration, and development environment setup for the JNI Helper toolkit. It focuses on the structural aspects of the codebase and how different components are organized and built together.

For installation and dependency management, see [Dependencies and Requirements](#5.1). For development workflow and CI/CD processes, see [CI/CD Pipeline](#4.1).

## Project Organization

The JNI Helper repository follows a modular structure that separates the core extraction functionality from the various tool plugins and supporting components.

```mermaid
graph TD
    subgraph "Root Directory"
        ROOT["/"]
        EXTRACT["extract_jni.py"]
        REQ["requirements.txt"]
        README["README.md"]
    end
    
    subgraph "Plugin Directory"
        PLUGINS["/plugins/"]
        IDA["ida_jni_helper.py"]
        GHIDRA["ghidra_jni_helper.py"]
        BINJA["binja_jni_helper.py"]
        R2["r2_jni_helper.py"]
    end
    
    subgraph "Demo APK Project"
        DEMO["/demo_apk/"]
        APP["/demo_apk/app/"]
        GRADLE["build.gradle.kts"]
        CMAKE["CMakeLists.txt"]
        JAVA["/src/main/java/"]
        CPP["/src/main/cpp/"]
    end
    
    subgraph "Headers Directory"
        HEADERS["/headers/"]
        JNI_H["jni.h"]
        GHIDRA_H["ghidra_jni.h"]
        IDA_H["ida_jni.h"]
        BINJA_H["binja_jni.h"]
    end
    
    subgraph "CI/CD Configuration"
        GH_ACTIONS["/.github/workflows/"]
        BUILD_YML["build.yml"]
    end
    
    ROOT --> EXTRACT
    ROOT --> PLUGINS
    ROOT --> DEMO
    ROOT --> HEADERS
    ROOT --> GH_ACTIONS
    
    PLUGINS --> IDA
    PLUGINS --> GHIDRA
    PLUGINS --> BINJA
    PLUGINS --> R2
    
    DEMO --> APP
    APP --> GRADLE
    APP --> CMAKE
    APP --> JAVA
    APP --> CPP
    
    HEADERS --> JNI_H
    HEADERS --> GHIDRA_H
    HEADERS --> IDA_H
    HEADERS --> BINJA_H
    
    GH_ACTIONS --> BUILD_YML
```

Sources: [demo_apk/app/build.gradle.kts:1-52](), [demo_apk/.idea/other.xml:1-340]()

## Demo APK Build Configuration

The demo APK serves as a test case for the JNI extraction functionality and provides a concrete example of Android application with native code components.

### Android Application Configuration

The demo APK is configured as a standard Android application with native code support:

```mermaid
graph LR
    subgraph "Android Build Configuration"
        APP_CONFIG["applicationId: com.evilpan.demoapk"]
        API_CONFIG["compileSdk: 33<br/>minSdk: 24<br/>targetSdk: 33"]
        VERSION["versionCode: 1<br/>versionName: 1.0"]
    end
    
    subgraph "Native Build System"
        CMAKE_CONFIG["CMake 3.22.1"]
        CMAKE_PATH["CMakeLists.txt path"]
        NATIVE_LIB["Native Libraries"]
    end
    
    subgraph "Build Features"
        VIEW_BINDING["viewBinding: true"]
        JAVA_COMPAT["Java 1.8 compatibility"]
        MINIMAL_DEPS["Minimal dependencies"]
    end
    
    APP_CONFIG --> CMAKE_CONFIG
    API_CONFIG --> CMAKE_PATH
    VERSION --> NATIVE_LIB
    
    CMAKE_CONFIG --> VIEW_BINDING
    CMAKE_PATH --> JAVA_COMPAT
    NATIVE_LIB --> MINIMAL_DEPS
```

Key configuration details from [demo_apk/app/build.gradle.kts:1-52]():

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `namespace` | `com.evilpan.demoapk` | Application package identifier |
| `compileSdk` | 33 | Android API level for compilation |
| `minSdk` | 24 | Minimum supported Android version |
| `targetSdk` | 33 | Target Android API level |
| `externalNativeBuild.cmake.version` | 3.22.1 | CMake version for native builds |
| `externalNativeBuild.cmake.path` | `src/main/cpp/CMakeLists.txt` | Native build configuration |

Sources: [demo_apk/app/build.gradle.kts:5-37]()

### Build Types and Optimization

The build configuration includes standard Android build types with minimal optimization to ensure clear JNI signatures for testing:

- **Debug Build**: Default configuration for development and testing
- **Release Build**: Configured with `isMinifyEnabled = false` to preserve native function signatures
- **ProGuard**: Disabled to maintain clear JNI method names for extraction

Sources: [demo_apk/app/build.gradle.kts:19-27]()

## IDE Configuration and Development Environment

The project includes comprehensive IDE configuration for Android Studio and IntelliJ IDEA to support development across different Android device targets.

### Device Selection Configuration

The IDE configuration maintains a comprehensive list of Android device profiles for testing:

```mermaid
graph TD
    subgraph "Device Categories"
        PHONES["Phones"]
        TABLETS["Tablets"]
        WEARABLES["Wearables"]
        FOLDABLES["Foldables"]
    end
    
    subgraph "Manufacturer Coverage"
        GOOGLE["Google Pixel Series"]
        SAMSUNG["Samsung Galaxy Series"]
        MOTOROLA["Motorola Devices"]
        FUJITSU["Fujitsu Devices"]
        SHARP["Sharp Devices"]
        LENOVO["Lenovo Devices"]
    end
    
    subgraph "API Level Coverage"
        API_27["API Level 27"]
        API_28_31["API Levels 28-31"]
        API_32_34["API Levels 32-34"]
    end
    
    PHONES --> GOOGLE
    TABLETS --> SAMSUNG
    WEARABLES --> GOOGLE
    FOLDABLES --> SAMSUNG
    
    GOOGLE --> API_32_34
    SAMSUNG --> API_28_31
    MOTOROLA --> API_27
```

The device selection includes modern Android devices spanning API levels 27-34, ensuring compatibility testing across different Android versions and form factors.

Sources: [demo_apk/.idea/other.xml:1-340]()

### Supported Device Profiles

The configuration includes profiles for various device types:

| Device Type | Examples | API Levels | Screen Densities |
|-------------|----------|------------|------------------|
| Phones | Pixel 6-9 series, Galaxy S20-S24 | 29-34 | 420-600 dpi |
| Tablets | Galaxy Tab S8, Pixel Tablet | 33-34 | 320-340 dpi |
| Foldables | Pixel Fold, Galaxy Z Fold5 | 33-34 | 390-420 dpi |
| Wearables | Pixel Watch | 30 | 320 dpi |

Sources: [demo_apk/.idea/other.xml:39-340]()

## Build System Integration

The build system integrates with the overall JNI Helper toolkit through automated workflows and dependency management.

### Native Build Integration

The CMake configuration enables native code compilation and JNI library generation:

```mermaid
sequenceDiagram
    participant GRADLE as "Gradle Build"
    participant CMAKE as "CMake System"
    participant NDK as "Android NDK"
    participant APK as "APK Output"
    participant EXTRACT as "extract_jni.py"
    
    GRADLE->>CMAKE: Configure native build
    NOTE over CMAKE: CMakeLists.txt processing
    CMAKE->>NDK: Compile native sources
    NDK->>APK: Package native libraries
    APK->>EXTRACT: Input for JNI extraction
    EXTRACT->>EXTRACT: Generate signature.json
    
    Note over GRADLE,CMAKE: External native build configuration
    Note over CMAKE,NDK: Native library compilation
    Note over APK,EXTRACT: JNI signature extraction workflow
```

The build process creates native libraries that contain JNI functions, which are then processed by the extraction tool to generate type signatures for reverse engineering tools.

Sources: [demo_apk/app/build.gradle.kts:32-37]()

### Dependency Management

The demo APK uses minimal dependencies to reduce complexity and ensure clear JNI extraction results:

```mermaid
graph LR
    subgraph "Active Dependencies"
        NONE["No runtime dependencies"]
        TEST_RUNNER["AndroidJUnitRunner"]
    end
    
    subgraph "Commented Dependencies"
        APPCOMPAT["androidx.appcompat"]
        MATERIAL["material design"]
        CONSTRAINT["constraintlayout"]
        JUNIT["junit testing"]
        ESPRESSO["espresso testing"]
    end
    
    NONE --> TEST_RUNNER
    TEST_RUNNER -.-> APPCOMPAT
    TEST_RUNNER -.-> MATERIAL
    TEST_RUNNER -.-> CONSTRAINT
    TEST_RUNNER -.-> JUNIT
    TEST_RUNNER -.-> ESPRESSO
```

The minimal dependency approach ensures that the generated APK contains primarily the native code components needed for JNI extraction testing, without additional complexity from third-party libraries.

Sources: [demo_apk/app/build.gradle.kts:43-51]()

## Development Workflow Integration

The project structure supports a development workflow that integrates build processes with JNI extraction and testing across multiple reverse engineering platforms.

### Build and Test Cycle

```mermaid
flowchart TD
    subgraph "Development Phase"
        CODE_CHANGE["Code Changes"]
        LOCAL_BUILD["Local Build"]
        UNIT_TEST["Unit Testing"]
    end
    
    subgraph "CI/CD Phase"
        PUSH["Git Push"]
        CI_BUILD["CI Build Process"]
        APK_GEN["APK Generation"]
        EXTRACT_RUN["JNI Extraction"]
        PLUGIN_TEST["Plugin Testing"]
    end
    
    subgraph "Validation Phase"
        SIGNATURE_VALID["Signature Validation"]
        TOOL_COMPAT["Tool Compatibility"]
        RELEASE_READY["Release Preparation"]
    end
    
    CODE_CHANGE --> LOCAL_BUILD
    LOCAL_BUILD --> UNIT_TEST
    UNIT_TEST --> PUSH
    
    PUSH --> CI_BUILD
    CI_BUILD --> APK_GEN
    APK_GEN --> EXTRACT_RUN
    EXTRACT_RUN --> PLUGIN_TEST
    
    PLUGIN_TEST --> SIGNATURE_VALID
    SIGNATURE_VALID --> TOOL_COMPAT
    TOOL_COMPAT --> RELEASE_READY
```

The build system ensures that changes to the demo APK automatically trigger the full JNI extraction and plugin testing pipeline, maintaining consistency across all supported reverse engineering tools.

Sources: [demo_apk/app/build.gradle.kts:1-52](), [demo_apk/.idea/other.xml:1-340]()