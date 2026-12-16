<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CMakeLists.txt](Core/CMakeLists.txt)
- [build.gradle](build.gradle)
- [demo/build.gradle](demo/build.gradle)
- [dexkit-android/build.gradle](dexkit-android/build.gradle)
- [dexkit/build.gradle](dexkit/build.gradle)
- [dexkit/src/main/cpp/CMakeLists.txt](dexkit/src/main/cpp/CMakeLists.txt)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [settings.gradle](settings.gradle)

</details>



This document describes the Gradle-based build system for DexKit, including the multi-module project structure, dual-platform native compilation strategy (Android and host machine), and the publishing/documentation pipeline. For information on using the published artifacts, see [Installation and Setup](#5.1). For details on the native C++ code being compiled, see [Native Core Engine](#2).

## Module Structure

DexKit is organized as a multi-module Gradle project with five modules, each serving a distinct purpose in the build and distribution pipeline.

```mermaid
graph TB
    subgraph "Published Modules"
        ANDROID["dexkit-android<br/>Android Library<br/>AAR artifact"]
        HOST["dexkit<br/>Java Library<br/>JAR + native libs"]
    end
    
    subgraph "Internal Modules"
        DEMO["demo<br/>Android Application<br/>Test fixture APK"]
        MAIN["main<br/>CLI Application<br/>Command-line tool"]
        LINT["lint-rules<br/>Custom Lint Rules<br/>DexKitCreateDetector"]
    end
    
    subgraph "Shared Resources"
        JAVASRC["Java/Kotlin Sources<br/>dexkit/src/main/java"]
        CORESRC["C++ Core Library<br/>Core/dexkit"]
        SCHEMAS["FlatBuffers Schemas<br/>Core/dexkit/schema"]
    end
    
    ANDROID -->|"source sets"| JAVASRC
    HOST -->|"source sets"| JAVASRC
    ANDROID -->|"CMake externalNativeBuild"| CORESRC
    HOST -->|"gradle-cmake plugin"| CORESRC
    CORESRC -->|"includes"| SCHEMAS
    
    ANDROID -->|"lintPublish"| LINT
    MAIN -->|"depends on"| HOST
    DEMO -->|"compileOnly"| HOST
    DEMO -->|"implementation"| ANDROID
    HOST -->|"evaluationDependsOn"| DEMO
    HOST -->|"uses APK for tests"| DEMO
    
    ANDROID -->|"publishes to Maven Central"| MAVEN[Maven Central Repository]
```

**Module Descriptions:**

| Module | Type | Purpose | Output |
|--------|------|---------|--------|
| `:dexkit-android` | Android Library | Runtime library for Android devices | AAR with native libraries for Android ABIs |
| `:dexkit` | Java Library | Library for host machine (testing, CLI) | JAR with native libraries for host OS |
| `:demo` | Android Application | Example app and test fixture | Obfuscated APK used in test suite |
| `:main` | Java Application | Command-line interface tool | Executable JAR |
| `:lint-rules` | Java Library | Custom lint checks for API usage | Lint rule JAR |

**Sources:** [settings.gradle:17-21](), [build.gradle:1-35]()

## Dual-Platform Compilation Strategy

DexKit employs a dual-compilation approach where the same Kotlin/Java source code and C++ core library are compiled for two different target platforms. This strategy enables both runtime usage on Android devices and local development/testing on developer machines.

```mermaid
graph LR
    subgraph "Shared Source Code"
        KOTLIN["Kotlin/Java API<br/>DexKitBridge<br/>Query Builders<br/>Result Classes"]
        CPP["C++ Core<br/>dexkit.cpp<br/>dex_item.cpp<br/>native-bridge.cpp"]
    end
    
    subgraph "Android Target"
        AGP["Android Gradle Plugin<br/>com.android.library"]
        NDK["Android NDK 26.1<br/>Clang/LLVM"]
        CMAKE_ANDROID["CMakeLists.txt<br/>dexkit-android/"]
        AAR["dexkit-2.0.7.aar<br/>arm64-v8a, armeabi-v7a<br/>x86, x86_64"]
    end
    
    subgraph "Host Target"
        JGP["Java Gradle Plugin<br/>java-library"]
        HOST_COMPILER["Host Compiler<br/>GCC/Clang/MSVC"]
        CMAKE_HOST["CMakeLists.txt<br/>dexkit/src/main/cpp/"]
        JAR["dexkit.jar + libdexkit.so/.dll/.dylib<br/>Host machine architecture"]
    end
    
    KOTLIN -->|"source sets main"| AGP
    KOTLIN -->|"source sets main"| JGP
    CPP -->|"externalNativeBuild"| CMAKE_ANDROID
    CPP -->|"gradle-cmake"| CMAKE_HOST
    
    AGP --> NDK
    NDK --> CMAKE_ANDROID
    CMAKE_ANDROID --> AAR
    
    JGP --> HOST_COMPILER
    HOST_COMPILER --> CMAKE_HOST
    CMAKE_HOST --> JAR
```

**Source Code Sharing:**

The `:dexkit-android` module references the Java/Kotlin sources from the `:dexkit` module using source sets configuration:

[dexkit-android/build.gradle:87-92]()
```
sourceSets {
    main {
        manifest.srcFile("AndroidManifest.xml")
        java.setSrcDirs(["${project(':dexkit').projectDir}/src/main/java"])
    }
}
```

This ensures both modules compile identical API surface code, differing only in their native library compilation targets.

**Sources:** [dexkit-android/build.gradle:87-92](), [dexkit/build.gradle:1-93]()

## Android Library Module Configuration

The `:dexkit-android` module produces an Android AAR library containing native libraries for multiple Android ABIs. It uses the Android Gradle Plugin with external CMake build support.

### Build Configuration

```mermaid
graph TB
    BUILD_GRADLE["build.gradle<br/>Android Library Plugin"]
    
    subgraph "Build Configuration"
        CONFIG["compileSdk: 34<br/>minSdk: 21<br/>targetSdk: 34<br/>ndkVersion: 26.1.10909125"]
        NAMESPACE["namespace:<br/>org.luckypray.dexkit"]
    end
    
    subgraph "CMake Configuration"
        CMAKE_PATH["externalNativeBuild<br/>path: CMakeLists.txt<br/>version: 3.18.1"]
        CMAKE_ARGS["arguments:<br/>-DANDROID_STL=none"]
        COMPILER_FLAGS["cppFlags: -std=c++20<br/>cFlags: -std=c18<br/>Common flags:<br/>-fno-rtti -fno-exceptions<br/>-fvisibility=hidden"]
    end
    
    subgraph "Build Variants"
        RELEASE["Release<br/>-Oz -DNDEBUG<br/>-flto=full<br/>-Wl,--gc-sections<br/>-Wl,--strip-all"]
        DEBUG["Debug<br/>-Og optimization"]
    end
    
    BUILD_GRADLE --> CONFIG
    BUILD_GRADLE --> CMAKE_PATH
    CMAKE_PATH --> CMAKE_ARGS
    CMAKE_PATH --> COMPILER_FLAGS
    BUILD_GRADLE --> RELEASE
    BUILD_GRADLE --> DEBUG
```

### CMake Arguments and Compiler Flags

[dexkit-android/build.gradle:26-44]()

**Base Flags (Debug and Release):**
- `-std=c++20`: C++20 standard for core library features
- `-std=c18`: C18 standard for C code
- `-funwind-tables`, `-fasynchronous-unwind-tables`: Stack unwinding for crash reporting
- `-fno-rtti`, `-fno-exceptions`: Disable runtime type information and exceptions (reduces binary size)
- `-fvisibility=hidden`, `-fvisibility-inlines-hidden`: Hide symbols by default (reduces exported symbol count)
- `-DANDROID_STL=none`: No STL linking (uses libc++ from NDK implicitly)

**Release-Specific Optimizations** [dexkit-android/build.gradle:47-74]():
- `-Oz`: Optimize for size (more aggressive than `-Os`)
- `-DNDEBUG`: Disable assertions
- `-flto=full`: Full link-time optimization
- `-ffunction-sections`, `-fdata-sections`: Place functions/data in separate sections
- `-Wl,--gc-sections`: Remove unused sections at link time
- `-Wl,--exclude-libs,ALL`: Hide symbols from static libraries
- `-Wl,--strip-all`: Strip all symbols from binary
- `-Wl,-z,max-page-size=16384`: Set page size for Android

**Debug-Specific Flags** [dexkit-android/build.gradle:77-83]():
- `-Og`: Optimize for debugging experience

### Dependencies

[dexkit-android/build.gradle:115-126]()

| Dependency | Version | Purpose |
|------------|---------|---------|
| `com.google.flatbuffers:flatbuffers-java` | 23.5.26 | FlatBuffers serialization runtime |
| `dev.rikka.ndk.thirdparty:cxx` | 1.2.0 | libc++ for Android (no STL mode) |
| `org.jetbrains.kotlin:kotlin-stdlib` | ≥1.5.0 | Kotlin standard library |
| `:lint-rules` (lintPublish) | N/A | Custom lint checks for API misuse |

**Sources:** [dexkit-android/build.gradle:15-126]()

## Host Library Module Configuration

The `:dexkit` module produces a JAR file and native library for the host machine (Linux, macOS, Windows). It uses the `io.github.tomtzook.gradle-cmake` plugin to integrate CMake builds into Gradle.

```mermaid
graph TB
    BUILD_GRADLE["build.gradle<br/>Java Library Plugin"]
    
    subgraph "CMake Plugin Configuration"
        CMAKE_PLUGIN["io.github.tomtzook.gradle-cmake<br/>version 1.2.2"]
        CMAKE_TARGET["target: main<br/>cmakeLists:<br/>src/main/cpp/CMakeLists.txt<br/>targetMachines: host<br/>generator: ninja"]
        CMAKE_FLAGS["BUILD_TYPE: Release<br/>CXX_FLAGS: -O3 -DNDEBUG<br/>C_FLAGS: -O3 -DNDEBUG"]
    end
    
    subgraph "Custom Build Tasks"
        CMAKE_BUILD["cmakeBuild<br/>Compiles native library"]
        COPY_LIB["copyLibrary<br/>Extracts .so/.dll/.dylib<br/>to build/library/"]
        COPY_DEMO["copyReleaseDemo<br/>Copies demo-release.apk<br/>to dexkit/apk/demo.apk"]
        JAR_TASK["jar<br/>Packages Java classes<br/>and native library"]
    end
    
    subgraph "Test Configuration"
        TEST_TASK["test<br/>Runs unit tests"]
        TEST_PROPS["systemProperty:<br/>java.library.path<br/>apk.path"]
    end
    
    BUILD_GRADLE --> CMAKE_PLUGIN
    CMAKE_PLUGIN --> CMAKE_TARGET
    CMAKE_TARGET --> CMAKE_FLAGS
    
    CMAKE_BUILD --> COPY_LIB
    COPY_LIB --> JAR_TASK
    
    COPY_DEMO --> TEST_TASK
    COPY_LIB --> TEST_TASK
    TEST_PROPS --> TEST_TASK
```

### CMake Plugin Configuration

[dexkit/build.gradle:9-27]()

The plugin configuration specifies:
- **CMakeLists location**: `src/main/cpp/CMakeLists.txt`
- **Target machine**: `machines.host` (detects current OS/architecture)
- **Generator**: `ninja` (fast parallel build system)
- **Build type**: `Release` with `-O3 -DNDEBUG` optimization flags

### Custom Build Tasks

**`copyLibrary` Task** [dexkit/build.gradle:54-68]():

Extracts the compiled native library from the CMake output directory and flattens it into `build/library/`:
- Input: `build/cmake/**/*.{so,dll,dylib}`
- Output: `build/library/libdexkit.{so,dll,dylib}`
- Depends on: `cmakeBuild`
- Depended by: `jar`, `testClasses`

**`copyReleaseDemo` Task** [dexkit/build.gradle:71-88]():

Copies the obfuscated demo APK for use in unit tests:
- Input: `demo/build/outputs/apk/release/*.apk`
- Output: `dexkit/apk/demo.apk`
- Depends on: `demo:assembleRelease`
- Depended by: `testClasses`

### Test Configuration

[dexkit/build.gradle:43-46]()

Unit tests require access to the native library and demo APK:
- `java.library.path`: Points to `build/library/` for JNI library loading
- `apk.path`: Points to `dexkit/apk/` for test fixture APK access

The `:dexkit` module uses `evaluationDependsOn(":demo")` [dexkit/build.gradle:93]() to ensure the demo module is evaluated before test tasks run.

**Sources:** [dexkit/build.gradle:1-93]()

## Native Build Configuration

Both the Android and host modules compile the same C++ core library using CMake, but with different toolchains and configuration files.

### CMakeLists.txt Structure

**Host CMakeLists.txt** [dexkit/src/main/cpp/CMakeLists.txt:1-26]():

```mermaid
graph TB
    CMAKE_PROJECT["cmake_minimum_required: 3.4.1...3.27<br/>project: dexkit<br/>C++ standard: 20"]
    
    subgraph "Core Library Integration"
        CORE_SUBDIR["add_subdirectory:<br/>../../../../Core<br/>binary_dir: Core"]
        CORE_TARGET["dexkit_static<br/>Static library from Core/"]
    end
    
    subgraph "JNI Integration"
        JNI_FIND["find_package(JNI REQUIRED)"]
        JNI_INCLUDE["include_directories:<br/>JAVA_INCLUDE_PATH<br/>JAVA_INCLUDE_PATH2"]
    end
    
    subgraph "Build Targets"
        SHARED_LIB["add_library:<br/>dexkit SHARED<br/>native-bridge.cpp"]
        LINK["target_link_libraries:<br/>dexkit_static"]
    end
    
    CMAKE_PROJECT --> CORE_SUBDIR
    CORE_SUBDIR --> CORE_TARGET
    CMAKE_PROJECT --> JNI_FIND
    JNI_FIND --> JNI_INCLUDE
    CMAKE_PROJECT --> SHARED_LIB
    SHARED_LIB --> LINK
    CORE_TARGET --> LINK
```

### Key CMake Configuration

**C++ Standard**: C++20 is required for features used in the core library (e.g., concepts, ranges, coroutines).

**Core Library Linking**: The `Core/` directory is added as a subdirectory, which builds the static library `dexkit_static`. This library contains:
- `dexkit.cpp`, `dex_item.cpp` (orchestrator and parser)
- Matcher implementations
- Bean classes
- Third-party dependencies (slicer, parallel-hashmap, ThreadPool, AhoCorasick)

**JNI Integration**: The `find_package(JNI)` command locates the Java Native Interface headers. The variables `JAVA_INCLUDE_PATH` and `JAVA_INCLUDE_PATH2` are added to the include search path for compiling `native-bridge.cpp`.

**Shared Library Output**: The final target is a shared library (`libdexkit.so` on Linux, `libdexkit.dll` on Windows, `libdexkit.dylib` on macOS) that exports JNI functions.

**Optional Logging Control** [dexkit/src/main/cpp/CMakeLists.txt:15-19]():

The `DISABLE_DEXKIT_LOG` CMake option can be enabled to define `-DNDEXKIT_LOG`, which disables native logging macros in the C++ code.

**Sources:** [dexkit/src/main/cpp/CMakeLists.txt:1-26]()

### Android CMakeLists.txt Differences

While not shown in the provided files, the Android module's `CMakeLists.txt` (at `dexkit-android/CMakeLists.txt`) follows a similar structure but uses Android NDK toolchains configured via the Android Gradle Plugin's `externalNativeBuild` block. The key difference is that Android builds compile for multiple ABIs (arm64-v8a, armeabi-v7a, x86, x86_64) while host builds target only the current machine architecture.

## Build Task Dependencies and Execution Order

The build system defines custom tasks with specific dependency relationships to ensure correct build ordering, especially for cross-module dependencies and test preparation.

```mermaid
graph TB
    subgraph "Demo Module Tasks"
        DEMO_ASSEMBLE["demo:assembleRelease<br/>Builds obfuscated APK"]
    end
    
    subgraph "Host Module Native Build"
        CMAKE_BUILD["dexkit:cmakeBuild<br/>Compiles C++ core"]
        COPY_LIBRARY["dexkit:copyLibrary<br/>Extracts native libs<br/>dependsOn: cmakeBuild"]
    end
    
    subgraph "Host Module Packaging"
        JAR["dexkit:jar<br/>Packages JAR<br/>dependsOn: copyLibrary"]
        COPY_DEMO["dexkit:copyReleaseDemo<br/>Copies demo APK<br/>dependsOn: demo:assembleRelease"]
    end
    
    subgraph "Host Module Testing"
        TEST_CLASSES["dexkit:testClasses<br/>Compiles test code<br/>dependsOn: copyLibrary<br/>dependsOn: copyReleaseDemo"]
        TEST["dexkit:test<br/>Runs unit tests<br/>dependsOn: testClasses"]
    end
    
    subgraph "Android Module Packaging"
        ANDROID_ASSEMBLE["dexkit-android:assemble<br/>Builds AAR with natives"]
    end
    
    subgraph "Documentation"
        DOKKA["dexkit-android:dokkaHtml<br/>Generates KDoc HTML"]
        UPDATE_KDOC["dexkit-android:updateKDoc<br/>Deploys to GitHub Pages<br/>dependsOn: dokkaHtml"]
    end
    
    CMAKE_BUILD --> COPY_LIBRARY
    COPY_LIBRARY --> JAR
    COPY_LIBRARY --> TEST_CLASSES
    
    DEMO_ASSEMBLE --> COPY_DEMO
    COPY_DEMO --> TEST_CLASSES
    TEST_CLASSES --> TEST
    
    DOKKA --> UPDATE_KDOC
```

### Evaluation Dependencies

[dexkit/build.gradle:93]()

The `:dexkit` module uses `evaluationDependsOn(":demo")` to ensure the `:demo` module's configuration is evaluated first. This is necessary because:
1. The `:dexkit` module's `copyReleaseDemo` task depends on `demo:assembleRelease`
2. Without evaluation dependency, Gradle might not configure the `:demo` module before attempting to reference its tasks

### Task Execution Flow

**For building the host library:**
```
cmakeBuild → copyLibrary → jar
```

**For running tests:**
```
demo:assembleRelease → copyReleaseDemo → testClasses → test
                      ↑
cmakeBuild → copyLibrary → testClasses
```

**For publishing Android library:**
```
dexkit-android:externalNativeBuild → dexkit-android:assemble → publish
```

**Sources:** [dexkit/build.gradle:53-91](), [dexkit/build.gradle:93]()

## Publishing Configuration

The `:dexkit-android` module is published to Maven Central using the `com.vanniktech.maven.publish` plugin. The `:dexkit` host module is not published as it is intended for local development and testing only.

### Maven Publishing Configuration

[dexkit-android/build.gradle:128-162]()

```mermaid
graph TB
    subgraph "Publishing Configuration"
        PLUGIN["com.vanniktech.maven.publish<br/>version 0.34.0"]
        COORDS["coordinates:<br/>org.luckypray:dexkit:2.0.7"]
    end
    
    subgraph "POM Metadata"
        POM_NAME["name: dexkit"]
        POM_DESC["description: High-performance<br/>runtime parsing library"]
        POM_URL["url: github.com/LuckyPray/DexKit"]
        LICENSES["licenses:<br/>LGPL-3.0 for Core/<br/>Apache-2.0 for other code"]
        DEVS["developers:<br/>luckypray"]
        SCM["scm: Git connection info"]
    end
    
    subgraph "Signing and Repository"
        SIGN["signAllPublications()<br/>GPG signing"]
        CENTRAL["publishToMavenCentral(true)<br/>OSSRH repository"]
    end
    
    PLUGIN --> COORDS
    COORDS --> POM_NAME
    COORDS --> POM_DESC
    COORDS --> POM_URL
    COORDS --> LICENSES
    COORDS --> DEVS
    COORDS --> SCM
    POM_URL --> SIGN
    SIGN --> CENTRAL
```

### Dual License Declaration

[dexkit-android/build.gradle:134-147]()

The POM file declares two licenses:
- **LGPL-3.0**: Applies to the `Core/` directory (C++ core library)
- **Apache-2.0**: Applies to all other code (Kotlin/Java API, JNI bridge)

This dual licensing reflects that the C++ core uses LGPL-licensed dependencies (e.g., parts of slicer), while the API layer is Apache-licensed for maximum flexibility.

### Signing Configuration

[dexkit-android/build.gradle:161]()

All publications are GPG-signed using the `signing` plugin. Credentials are expected to be configured via `~/.gradle/gradle.properties` or environment variables (following Gradle's standard signing conventions).

**Sources:** [dexkit-android/build.gradle:128-162]()

## Documentation Generation

DexKit uses Dokka to generate KDoc documentation from the Kotlin/Java sources, then deploys it to GitHub Pages for public access.

### Dokka Configuration

[dexkit-android/build.gradle:164-172]()

```mermaid
graph LR
    subgraph "Dokka Plugin"
        DOKKA_PLUGIN["org.jetbrains.dokka<br/>version 1.9.10"]
        DOKKA_TASK["dokkaHtml task<br/>Generates HTML docs"]
    end
    
    subgraph "Configuration"
        NO_LINKS["noAndroidSdkLink: true<br/>noStdlibLink: true<br/>noJdkLink: true"]
    end
    
    subgraph "Output"
        OUTPUT["build/dokka/html/<br/>Static HTML files"]
    end
    
    DOKKA_PLUGIN --> DOKKA_TASK
    DOKKA_TASK --> NO_LINKS
    DOKKA_TASK --> OUTPUT
```

**Link Suppression**: The Dokka configuration disables external documentation links for Android SDK, Kotlin stdlib, and JDK. This prevents broken links and keeps the documentation self-contained.

### GitHub Pages Deployment

[dexkit-android/build.gradle:174-200]()

The custom `updateKDoc` task automates deployment to the `LuckyPray/DexKit-Doc` repository:

```mermaid
graph TB
    UPDATE_KDOC["updateKDoc task"]
    
    subgraph "Execution Steps"
        CHECK["Check if build/dokka/html exists"]
        GIT_INIT["git init -b master"]
        GIT_CONFIG["git config user.name/email<br/>from GITHUB_ACTOR env var"]
        GIT_ADD["git add ."]
        GIT_COMMIT["git commit -m 'Auto deploy KDoc'"]
        GIT_PUSH["git push -f to main branch<br/>using ACCESS_TOKEN"]
    end
    
    UPDATE_KDOC --> CHECK
    CHECK --> GIT_INIT
    GIT_INIT --> GIT_CONFIG
    GIT_CONFIG --> GIT_ADD
    GIT_ADD --> GIT_COMMIT
    GIT_COMMIT --> GIT_PUSH
```

**Environment Variables Required:**
- `ACCESS_TOKEN`: GitHub personal access token with repo write permissions
- `GITHUB_ACTOR`: GitHub username for Git commit author

**Deployment Process:**
1. Initializes a fresh Git repository in `build/dokka/html`
2. Configures Git author using GitHub Actions environment variables
3. Commits all generated HTML files
4. Force-pushes to the `main` branch of `LuckyPray/DexKit-Doc`
5. GitHub Pages serves the documentation from that repository

**Sources:** [dexkit-android/build.gradle:164-200]()

## Version Management and Build Metadata

Build versions and plugin versions are centrally managed in the root `build.gradle` file using Gradle's `ext` properties.

### Version Configuration

[build.gradle:3-12]()

| Property | Version | Purpose |
|----------|---------|---------|
| `kotlin_version` | 1.9.20 | Kotlin compiler and Gradle plugin version |
| `kotlin_require_version` | 1.5.0 | Minimum required Kotlin stdlib version (ensures API compatibility) |
| `dokka_version` | 1.9.10 | Dokka documentation generator version |
| `lint_version` | 31.2.0 | Android Lint API version for custom lint rules |
| `android_gradle_plugin` | 8.2.0 | Android Gradle Plugin version |

### Library Version

[dexkit-android/build.gradle:13]()

The published library version is defined locally in the `:dexkit-android` module:
```
def libVersion = "2.0.7"
```

This version is used in the Maven coordinates and should be updated when releasing new versions.

### Gradle Wrapper

[gradle/wrapper/gradle-wrapper.properties:3]()

The project uses Gradle 8.5:
```
distributionUrl=https\://services.gradle.org/distributions/gradle-8.5-bin.zip
```

**Sources:** [build.gradle:3-12](), [dexkit-android/build.gradle:13](), [gradle/wrapper/gradle-wrapper.properties:1-7]()

---

