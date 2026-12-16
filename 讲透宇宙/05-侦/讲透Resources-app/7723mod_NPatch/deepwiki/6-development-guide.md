<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [build.gradle.kts](build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [patch-loader/build.gradle.kts](patch-loader/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This guide provides essential information for developers working on the NPatch codebase, covering the build system architecture, development environment setup, and key workflows. This document focuses on the technical aspects of building and modifying NPatch itself.

For information about using NPatch to patch applications, see [Getting Started](#2). For details about NPatch's internal architecture, see [System Architecture](#3). For information about specific core components, see [Core Components](#4).

## Development Environment Setup

NPatch uses a Gradle-based build system with specific requirements for Android development and native compilation. The project requires Java 21 and supports both Windows and Unix-like development environments through Gradle wrapper scripts.

### Prerequisites

The build system is configured with the following requirements:
- **Java Version**: Java 21 [[build.gradle.kts:52-53]()]
- **Android Compile SDK**: API Level 37 [[build.gradle.kts:49]()]
- **Android Target SDK**: API Level 37 [[build.gradle.kts:48]()]
- **Android Min SDK**: API Level 28 [[build.gradle.kts:47]()]
- **NDK Version**: 29.0.13846066 [[build.gradle.kts:50]()]
- **CMake Version**: 3.29.8+ [[build.gradle.kts:90]()]

### Build Scripts

The project provides cross-platform build scripts:
- **Unix/Linux/macOS**: Use `gradlew` [[gradlew:1-200]()]
- **Windows**: Use `gradlew.bat` [[gradlew.bat:1-95]()]

The Gradle wrapper uses a pre-compiled JAR to bootstrap the build process [[gradle/wrapper/gradle-wrapper.jar:1]()] and project settings are managed in `settings.gradle.kts` [[settings.gradle.kts:1-50]()].

**Sources**: [build.gradle.kts:47-53](), [build.gradle.kts:90](), [gradlew:1-200](), [gradlew.bat:1-95](), [settings.gradle.kts:1-50]()

## Build System Architecture

The NPatch build system uses a multi-module Gradle configuration that integrates Android application building, native compilation via CMake, and version management.

### Build System Structure

```mermaid
graph TD
    ROOT["build.gradle.kts<br/>Root Configuration"] --> VERSION["Version Management<br/>commitCount, verCode, verName"]
    ROOT --> ANDROID["Android Configuration<br/>configureBaseExtension()"]
    ROOT --> TASKS["Build Tasks<br/>buildDebug, buildRelease"]
    
    VERSION --> GIT["Git Integration<br/>FileRepository, Git.log()"]
    VERSION --> CORE["Core Submodule<br/>coreCommitCount, coreVerCode"]
    
    ANDROID --> SDK["SDK Configuration<br/>compileSdkVersion, targetSdk"]
    ANDROID --> NDK["NDK Configuration<br/>CMake, JNI Flags"]
    
    TASKS --> JAR["jar module<br/>npatch.jar"]
    TASKS --> MANAGER["manager module<br/>NPatch APK"]
    TASKS --> REMOTE["remote-api module<br/>Remote API AAR"]
    
    NDK --> CMAKE["CMake Arguments<br/>VECTOR_ROOT, CORE_ROOT"]
    NDK --> FLAGS["Compiler Flags<br/>-std=c++20, -flto=thin"]
```

For a deep dive into the build orchestration and CI/CD, see [Build System](#6.1).

**Sources**: [build.gradle.kts:26-181](), [build.gradle.kts:59-81]()

### Key Configuration Variables

The build system centralizes critical configuration through shared variables:

```mermaid
graph LR
    CONFIG["Build Configuration"] --> PKG["defaultManagerPackageName<br/>top.nkbe.npatch"]
    CONFIG --> API["apiCode: 102"]
    CONFIG --> VER["verName: 1.0.7<br/>coreVerName: v2.2-core"]
    CONFIG --> SDK_CONFIG["SDK Versions<br/>min:28, target:37, compile:37"]
    CONFIG --> NDK_CONFIG["NDK Version<br/>29.0.13846066"]
    CONFIG --> JAVA_CONFIG["Java Compatibility<br/>VERSION_21"]
```

These variables are defined in [build.gradle.kts:41-54]() and used throughout the build process via the `extra` property system.

**Sources**: [build.gradle.kts:41-54]()

## Module Structure

The project is organized into several subprojects, each handling a specific part of the patching or runtime ecosystem.

| Module | Description |
|---|---|
| `:patch` | The primary patching engine for APK modification. |
| `:patch-loader` | Native loader component (`libnpatch.so`). |
| `:meta-loader` | Bootstrap stub for initial entry. |
| `:jar` | CLI wrapper for the patching engine. |
| `:manager` | The Android management application. |
| `:share:java` | Shared Java constants and configurations. |
| `:share:android` | Shared Android-specific utilities and loaders. |
| `:apkzlib` | Low-level ZIP/APK manipulation library. |
| `:remote-api` | Remote API for third-party integration. |

For details on how these modules interact, see [Module Structure](#6.2).

**Sources**: [settings.gradle.kts:28-38]()

## Dependency Management

NPatch manages dependencies through Gradle version catalogs and Git submodules.

- **Submodules**: The project includes `apksigner`, `core` (Vector), and `remote-api` as submodules [[.gitmodules:1-13]()].
- **Version Catalogs**: Dependencies are centralized in `core/gradle/libs.versions.toml` and `gradle/npatch.versions.toml` [[settings.gradle.kts:17-24]()].
- **Dependency Substitution**: The `core` build is included and its modules are substituted with local projects (e.g., `vector:core` is substituted by `:xposed`) [[settings.gradle.kts:40-49]()].

For a complete list and documentation of external libraries, see [Dependencies and Libraries](#6.3).

**Sources**: [.gitmodules:1-13](), [settings.gradle.kts:17-49]()

## Asset Generation Pipeline

The build process involves a complex chain where components from one module are compiled and embedded as assets into another.

1. **Meta-loader**: Compiled into a DEX and provided to the patching engine.
2. **Patch-loader**: Compiled into `libnpatch.so` and `loader.dex`. The `copyDex` and `copySo` tasks move these artifacts to the `out/assets` directory [[patch-loader/build.gradle.kts:57-88]()].
3. **Manager Merge**: These artifacts are eventually merged into the Manager's assets folder for use during the patching process.

For details on the task chain and asset locations, see [Asset Generation Pipeline](#6.4).

**Sources**: [patch-loader/build.gradle.kts:57-88]()

## Version Management System

NPatch implements a version management system that calculates version codes based on git commit history for both the main project and the `Vector` core submodule.

### Version Calculation Logic

The build system calculates version information using git repository data:

```mermaid
graph TD
    REPO["Git Repository"] --> MAIN["refs/remotes/origin/miuix<br/>commitCount calculation"]
    REPO --> CORE["Core Submodule<br/>core/.git"]
    
    MAIN --> VER_CODE["verCode<br/>commitCount"]
    CORE --> CORE_COUNT["coreCommitCount<br/>Git log count"]
    
    VER_CODE --> MANIFEST["AndroidManifest.xml<br/>versionCode"]
    CORE_COUNT --> BUILD_ARGS["CMAKE arguments<br/>VERSION_CODE"]
```

The version calculation occurs in [build.gradle.kts:26-40](), where the main project commit count is calculated from the `miuix` branch, and the core submodule version is extracted from the `core` directory.

**Sources**: [build.gradle.kts:26-40]()

## Build Tasks and Workflows

### Standard Build Tasks

The root build script defines high-level build tasks:

| Task Name | Description | Dependencies |
|-----------|-------------|--------------|
| `buildDebug` | Build debug variant | `:jar:buildDebug`, `:manager:buildDebug`, `buildRemoteApiDebug` |
| `buildRelease` | Build release variant | `:jar:buildRelease`, `:manager:buildRelease`, `buildRemoteApiRelease` |
| `buildAll` | Build all variants | `buildDebug`, `buildRelease` |
| `clean` | Clean build artifacts | Deletes `layout.buildDirectory` |

These tasks are defined in [build.gradle.kts:55-81]().

**Sources**: [build.gradle.kts:55-81]()

---

