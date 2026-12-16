# Page: LibGDX Overview

# LibGDX Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .github/CONTRIBUTING.md
- .github/FUNDING.yml
- CHANGES
- CLA.txt
- CONTRIBUTORS
- README.md
- backends/gdx-backend-android/AndroidManifest.xml
- backends/gdx-backend-android/build.gradle
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/BufferUtils.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/NumberUtils.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/TimeUtils.java
- build.gradle
- gdx/src/com/badlogic/gdx/Version.java
- gdx/src/com/badlogic/gdx/graphics/g2d/DistanceFieldFont.java
- gdx/src/com/badlogic/gdx/graphics/glutils/ETC1.java
- gdx/src/com/badlogic/gdx/utils/BufferUtils.java
- gdx/src/com/badlogic/gdx/utils/DataBuffer.java
- gdx/src/com/badlogic/gdx/utils/DataInput.java
- gdx/src/com/badlogic/gdx/utils/DataOutput.java
- gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java
- gdx/src/com/badlogic/gdx/utils/NumberUtils.java
- gdx/src/com/badlogic/gdx/utils/StreamUtils.java
- gradle.properties
- gradle/dependencies.gradle
- libgdx_logo_dark.svg
- publish.gradle
- settings.gradle
- tests/gdx-tests-android/build.gradle
- tests/gdx-tests-gwt/build.gradle
- tests/gdx-tests/build.gradle
- tests/gdx-tests/res/com/badlogic/gdx/GdxTests.gwt.xml
- tests/gdx-tests/src/com/badlogic/gdx/tests/BufferUtilsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ETC1Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/net/HttpRequestExample.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/net/NetAPITest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/net/OpenBrowserExample.java

</details>



LibGDX is a cross-platform game development framework written in Java that enables developers to build games and interactive applications targeting multiple platforms with a single shared codebase. It wraps native platform functionalities including graphics rendering, input handling, audio, file IO, and networking behind a unified API layered atop OpenGL (ES). This design facilitates rapid development without enforcing a strict architectural style, giving developers flexibility in coding style and design choices.

For details about setting up a new LibGDX project, see [Project Setup and Configuration](#1.1). For platform-specific backend details, see [Cross-Platform Support](#1.2).

---

## Core Architecture and Key Features

LibGDX maintains a modular architecture that cleanly decouples platform-independent game/application logic from platform-specific backend implementations. This architecture allows writing core game logic once in Java and deploying it across a variety of platforms including Windows, Linux, macOS, Android, iOS, and web browsers (via GWT).

Key subsystems exposed via the core API include:

- **Application**: Controls the lifecycle and threading model of the app.
- **Graphics**: Handles rendering using OpenGL (or WebGL for browsers).
- **Input**: Supports keyboard, mouse, touch, accelerometer, and other input devices.
- **Files**: Abstracts platform-dependent file storage.
- **Audio**: Provides playback and control over sounds and music.
- **Net**: Facilitates HTTP and socket networking.

Developers implement the `ApplicationListener` interface on their main game class to respond to lifecycle events and perform rendering. The core APIs are accessible globally via the static `Gdx` class.

```mermaid
graph TD
    G["Game Code (ApplicationListener)"] --> A["LibGDX Core API (com.badlogic.gdx)"]

    A --> A1["Application"]
    A --> A2["Graphics"]
    A --> A3["Input"]
    A --> A4["Files"]
    A --> A5["Audio"]
    A --> A6["Net"]

    A1 --> B1["Desktop Backend (Lwjgl3Application)"]
    A1 --> B2["Android Backend (AndroidApplication)"]
    A1 --> B3["iOS Backend (IOSApplication)"]
    A1 --> B4["Web Backend (GwtApplication)"]

    A2 --> B1
    A2 --> B2
    A2 --> B3
    A2 --> B4

    A3 --> B1
    A3 --> B2
    A3 --> B3
    A3 --> B4

    A4 --> B1
    A4 --> B2
    A4 --> B3
    A4 --> B4

    A5 --> B1
    A5 --> B2
    A5 --> B3
    A5 --> B4

    A6 --> B1
    A6 --> B2
    A6 --> B3
    A6 --> B4
```

Sources:  
- [gdx/src/com/badlogic/gdx/Application.java:1-100]()  
- [gdx/src/com/badlogic/gdx/Gdx.java:1-43]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:1-100]()  
- [README.md:11-15]()

---

## Application Lifecycle

The LibGDX framework enforces a consistent application lifecycle managed through the `ApplicationListener` interface implemented by the user’s main game class. The primary lifecycle methods are:

- `create()`: Called once when the app is initialized.
- `resize(int width, int height)`: Called upon window size changes or startup.
- `render()`: Called continuously to update game logic and render frames.
- `pause()`: Called when the app is not active (e.g., backgrounded on mobile).
- `resume()`: Called when the app returns to the foreground.
- `dispose()`: Called on app shutdown for cleanup.

The lifecycle is supported uniformly across all supported backends (Desktop, Android, iOS, Web), ensuring platform-independent game logic.

```mermaid
stateDiagram-v2
    [*] --> create: Application Start
    create --> resize: Initial Window Size
    resize --> render: Begin Game Loop
    render --> render: Continuous Loop
    render --> pause: App Paused / Background
    pause --> resume: App Resumed / Focused
    resume --> render
    render --> dispose: Application Exit
    dispose --> [*]
```

Sources:  
- [gdx/src/com/badlogic/gdx/ApplicationListener.java:1-55]()  
- [gdx/src/com/badlogic/gdx/Application.java:45-65]()

---

## Platform Abstraction and Backends

LibGDX exposes a set of platform-agnostic interfaces implemented by platform-specific backends to enable cross-platform deployment. The static `Gdx` class serves as a facade providing easy access to these runtime subsystems.

| Subsystem  | Interface        | Gdx Accessor   | Description                                   |
|------------|------------------|---------------|-----------------------------------------------|
| Application | `Application`     | `Gdx.app`     | Manages lifecycle, threading, logging         |
| Graphics    | `Graphics`        | `Gdx.graphics`| OpenGL context, delta time, display info      |
| Input       | `Input`           | `Gdx.input`   | Keyboard, mouse, touch, accelerometer input  |
| Files       | `Files`           | `Gdx.files`   | Platform-independent file handling             |
| Audio       | `Audio`           | `Gdx.audio`   | Sound and music playback                        |
| Network     | `Net`             | `Gdx.net`     | HTTP requests and socket communication         |

### Backends

LibGDX provides specialized backend implementations to target different platforms:

- **Desktop**: Uses LWJGL or LWJGL3 bindings (`LwjglApplication`, `Lwjgl3Application`) with native OpenGL.
- **Android**: Uses Android’s Java runtime and OpenGL ES via `AndroidApplication`.
- **iOS**: Uses RoboVM to compile Java bytecode to native iOS binaries (`IOSApplication`).
- **Web**: Uses Google Web Toolkit (GWT) to compile Java to JavaScript for browser deployment (`GwtApplication`).

This backend architecture abstracts platform differences, allowing core code to remain unchanged.

Sources:  
- [gdx/src/com/badlogic/gdx/Gdx.java:1-43]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:1-100]()  
- [README.md:11-15]()

---

## Dependency Management and Versioning

LibGDX manages its versions and dependencies centrally to maintain compatibility and simplify builds. The current release version is **1.14.3** as defined in the `Version` class.

```java
public static final String VERSION = "1.14.3";
public static final int MAJOR = 1;
public static final int MINOR = 14;
public static final int REVISION = 3;
```

Core dependencies include:

| Dependency       | Version | Notes                        |
|------------------|---------|------------------------------|
| LWJGL 2          | 2.9.3   | Used in older desktop backends |
| LWJGL 3          | 3.3.3   | Latest desktop backend support |
| RoboVM           | 2.3.24  | iOS backend native interface  |
| GWT              | 2.11.0  | Web (browser) backend          |
| Android SDK      | Min SDK 21, Target SDK 36 | For Android builds       |

These versions are defined in `gradle/dependencies.gradle` and referenced during project setup and build.

Sources:  
- [gdx/src/com/badlogic/gdx/Version.java:24-47]()  
- [gradle/dependencies.gradle:25-39]()  
- [gradle.properties:7-7]()

---

## Native Library Loading

Performance-critical native libraries are loaded on supported platforms to provide access to OpenGL, audio, and physics implementations. The loading is managed automatically by utility loaders:

- `SharedLibraryLoader` extracts and loads native dynamic libraries (e.g., `.dll`, `.so`, `.dylib`)
- `GdxNativesLoader` coordinates native LibGDX library loading

```mermaid
graph LR
    LwjglNativesLoader["LwjglNativesLoader.load()"] --> GdxNativesLoader["GdxNativesLoader.load()"]
    GdxNativesLoader --> SharedLibLoader["SharedLibraryLoader.load('gdx')"]
    SharedLibLoader --> SystemLoader["System loads native binaries (.dll, .so, .dylib)"]
```

Native libraries enable using OpenGL contexts, audio backends like OpenAL, and native Box2D/Bullet physics engines efficiently.

Sources:  
- [gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java:25-32]()  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNativesLoader.java:43-91]()

---

## Summary

LibGDX offers a comprehensive Java-based framework for building multi-platform 2D/3D games and interactive applications. It encapsulates platform-specific challenges behind a clean, consistent API enabling developers to prototype rapidly and deploy to desktop, mobile, and web platforms from a unified codebase.

This overview introduces the core concepts, architecture, and major subsystems of LibGDX. Subsequent child pages provide detailed guidance on configuring projects, leveraging cross-platform backends, handling input, audio, rendering, UI, physics, utilities, and development tools.

---

For extensive details, proceed to the child topics:

- [Project Setup and Configuration](#1.1) — Setting up new projects, Gradle dependencies, multi-module structure, and native binaries management.  
- [Cross-Platform Support](#1.2) — Backend implementations for Desktop, Android, iOS, and Web platforms.

---

Sources:  
- [README.md:11-15]()  
- [gdx/src/com/badlogic/gdx/Application.java:1-100]()  
- [gdx/src/com/badlogic/gdx/ApplicationListener.java:1-55]()  
- [gdx/src/com/badlogic/gdx/Version.java:24-47]()  
- [gradle/dependencies.gradle:25-39]()  
- [gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java:25-32]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:1-100]()

---

# Page: Project Setup and Configuration

# Project Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-publish.yml
- .github/workflows/build-pullrequest.yml
- .github/workflows/fix-formatting.yml
- .github/workflows/gradle-wrapper-validation.yml
- CHANGES
- THIRDPARTY
- backends/build.gradle
- backends/gdx-backend-android/AndroidManifest.xml
- backends/gdx-backend-android/build.gradle
- backends/gdx-backend-headless/build.gradle
- backends/gdx-backend-lwjgl/build.gradle
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglCursor.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNativesLoader.java
- backends/gdx-backend-lwjgl3/build.gradle
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Net.java
- backends/gdx-backend-robovm-metalangle/build.gradle
- backends/gdx-backend-robovm-metalangle/gradle.properties
- backends/gdx-backend-robovm-metalangle/res/META-INF/robovm/ios/robovm.xml
- backends/gdx-backend-robovm/build.gradle
- build.gradle
- extensions/build.gradle
- extensions/gdx-box2d/build.gradle
- extensions/gdx-box2d/gdx-box2d/build.gradle
- extensions/gdx-bullet/build.gradle
- extensions/gdx-freetype/build.gradle
- extensions/gdx-tools/build.gradle
- gdx/build.gradle
- gdx/src/com/badlogic/gdx/Version.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/UIUtils.java
- gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java
- gradle.properties
- gradle/dependencies.gradle
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- publish.gradle
- settings.gradle
- tests/build.gradle
- tests/gdx-tests-android/build.gradle
- tests/gdx-tests-android/obb.gradle
- tests/gdx-tests-gwt/build.gradle
- tests/gdx-tests-iosrobovm/build.gradle
- tests/gdx-tests-lwjgl/build.gradle
- tests/gdx-tests-lwjgl3/build.gradle
- tests/gdx-tests/build.gradle
- tests/gdx-tests/res/com/badlogic/gdx/GdxTests.gwt.xml

</details>



This page details the process of setting up a new LibGDX project, configuring its dependencies, and understanding the multi-module project structure. For information about cross-platform functionality, see [Cross-Platform Support](). For details about the application lifecycle, see [Application Lifecycle]().

## Getting Started with LibGDX

LibGDX is a cross-platform game development framework that allows you to write code once and deploy to multiple platforms including Desktop (LWJGL3), Android, iOS (RoboVM), and Web (GWT). Setting up a new LibGDX project requires configuring the core module and platform-specific modules via Gradle.

### Project Generation Tools

The recommended way to create a new LibGDX project is using **gdx-liftoff**, which replaced the older `gdx-setup` tool.

**Gdx-liftoff** is a project generator that helps you:

- Create the core project structure.
- Set up platform-specific projects (Backends).
- Configure Gradle build files and dependencies.
- Add LibGDX extensions (Box2D, Bullet, FreeType, etc.).
- Set up third-party extensions.

Sources: [CHANGES:80-80](), [CHANGES:218-220]()

## Project Structure

A typical LibGDX project follows a multi-module Gradle structure. This allows the shared game logic to reside in a single "Core" module while platform-specific code and native library linking are handled in "Backend" modules.

### Multi-Module Architecture

```mermaid
graph TD
    subgraph "Root Project"
        ROOT["build.gradle<br>settings.gradle"]
    end

    ROOT --> CORE["Core Module<br>(gdx)"]
    ROOT --> LWJGL3["Desktop Module<br>(gdx-backend-lwjgl3)"]
    ROOT --> ANDROID["Android Module<br>(gdx-backend-android)"]
    ROOT --> IOS["iOS Module<br>(gdx-backend-robovm)"]
    ROOT --> GWT["Web Module<br>(gdx-backend-gwt)"]
    
    CORE -.-> LWJGL3
    CORE -.-> ANDROID
    CORE -.-> IOS
    CORE -.-> GWT

    subgraph "Code Entity Space"
        CORE_CLASS["ApplicationListener"]
        LWJGL3_LAUNCH["Lwjgl3Application"]
        ANDROID_LAUNCH["AndroidApplication"]
        IOS_LAUNCH["IOSApplication"]
    end

    CORE --- CORE_CLASS
    LWJGL3 --- LWJGL3_LAUNCH
    ANDROID --- ANDROID_LAUNCH
    IOS --- IOS_LAUNCH
```

### Module Descriptions

- **Core Module**: Contains the shared `ApplicationListener` implementation, game logic, and assets.
- **Desktop (LWJGL3)**: Uses the Light Weight Java Game Library 3 for Windows, macOS, and Linux support. The `gdx-backend-lwjgl3` module depends on LWJGL version 3.3.3 and manages native binaries per platform [gradle/dependencies.gradle:53-110]().
- **Android**: Utilizes the Android Gradle plugin, containing platform-specific code and resources such as `AndroidManifest.xml` [tests/gdx-tests-android/build.gradle:51-61]().
- **iOS (RoboVM)**: Uses RoboVM to compile Java bytecode into native iOS binaries [gradle/dependencies.gradle:125-129]().
- **Web (GWT)**: Compiles Java bytecode to JavaScript for execution in browsers, using Google Web Toolkit (GWT) [gradle/dependencies.gradle:139-142]().

This modular design ensures clean separation of platform-specific implementations while sharing core game logic.

Sources: [build.gradle:55-119](), [publish.gradle:1-17](), [gradle/dependencies.gradle:47-142]()

## Version and Dependencies

### Current Version

The current stable version of LibGDX is **1.14.3**. This is represented in the codebase by the `Version` class, which parses the major, minor, and revision numbers from the version string.

```java
public class Version {
  public static final String VERSION = "1.14.3";
  public static final int MAJOR = 1;
  public static final int MINOR = 14;
  public static final int REVISION = 3;
  // Utility methods for version comparison are also provided
}
```

Sources: [gdx/src/com/badlogic/gdx/Version.java:24-69](), [gradle.properties:7-7]()

### Core Dependencies and Platform Versions

LibGDX manages a centralized list of version numbers and library dependencies in `gradle/dependencies.gradle`. Some notable versions:

| Platform  | Key Dependency          | Version                |
|-----------|------------------------|------------------------|
| Java      | JDK                    | 8 (or higher)          |
| Desktop   | LWJGL                  | 3.3.3                  |
| Android   | Android Plugin         | 8.13.2                 |
| iOS       | RoboVM                 | 2.3.24                 |
| Web       | GWT                    | 2.11.0                 |

These dependencies are injected into the various Gradle subprojects to maintain consistent platform support.

Sources: [gradle/dependencies.gradle:17-43](), [gradle/dependencies.gradle:47-142]()

## Configuration Requirements

### Android Configuration

The Android backend is configured to target modern SDK versions while supporting backward compatibility:

- Compile and target SDK version: **36**
- Minimum supported SDK version: **21**
- AndroidX support is enabled.

The Android module's build script (`build.gradle`) manages native `.so` libraries extraction for all required CPU architectures (e.g., `armeabi-v7a`, `arm64-v8a`, `x86_64`, `x86`), placing them into appropriate `libs/` folders for packaging with the APK.

```groovy
tasks.register('copyAndroidNatives') {
  doFirst {
    // Create architecture folders
    file("libs/armeabi-v7a/").mkdirs()
    file("libs/arm64-v8a/").mkdirs()
    file("libs/x86_64/").mkdirs()
    file("libs/x86/").mkdirs()

    // Copy native libraries (.so) from core and extensions projects
    ['arm64-v8a', 'armeabi-v7a', 'x86_64', 'x86'].each { arch ->
      [project(":gdx"), project(":extensions:gdx-bullet"), project(":extensions:gdx-box2d-parent:gdx-box2d"), project(":extensions:gdx-freetype")].each { p ->
        copy {
          from new File(p.projectDir, "libs/${arch}")
          into "libs/${arch}"
          include "*.so"
        }
      }
    }
  }
}
```

This task runs on every Gradle execution to ensure native dependencies are correctly included in the Android build.

Sources: [tests/gdx-tests-android/build.gradle:88-115](), [gradle/dependencies.gradle:37-42](), [gradle/properties:4-4]()

### Native Library Management Across Platforms

LibGDX uses `gdx-jnigen` to build, package, and load platform-native binaries (`.dll`, `.so`, `.dylib`, `.a`) required by the framework and extensions that have native code (like Box2D, Bullet, FreeType).

The native libraries are built per platform and architecture and then packaged into platform-native JARs (e.g., `gdx-platform.jar`).

The `GdxNativesLoader` class (in the core module) ensures that the native `gdx` shared library is properly loaded at runtime:

```java
public class GdxNativesLoader {
  static private boolean nativesLoaded;

  /** Loads the libgdx native libraries if they have not already been loaded. */
  static public synchronized void load () {
    if (nativesLoaded) return;
    if (disableNativesLoading) return;

    new SharedLibraryLoader().load("gdx");
    nativesLoaded = true;
  }
}
```

For LWJGL Desktop backends, the `LwjglNativesLoader` additionally extracts and loads LWJGL-specific native libraries such as OpenAL and sets system properties like `org.lwjgl.librarypath`.

```java
public final class LwjglNativesLoader {
  static public void load () {
    GdxNativesLoader.load();
    if (GdxNativesLoader.disableNativesLoading) return;
    if (!load) return;

    SharedLibraryLoader loader = new SharedLibraryLoader();
    File nativesDir = loader.extractFile(lwjglLib, null).getParentFile();
    if (!LwjglApplicationConfiguration.disableAudio)
      loader.extractFileTo(openalLib, nativesDir);

    System.setProperty("org.lwjgl.librarypath", nativesDir.getAbsolutePath());
  }
}
```

### Native Library Loading Flow Diagram

```mermaid
graph LR
    JNI["C/C++ Source Files"] --> BUILD["jnigenBuild Task"]
    BUILD --> BIN["Platform Native Binaries (.so/.dll/.dylib)"]
    BIN --> JAR["Packaged Native JARs (e.g. gdx-platform.jar)"]
    JAR --> LOAD["GdxNativesLoader.load()"]
    LOAD --> JVM["JVM Loads Shared Libraries"]
    JVM --> APP["LibGDX Application Usage"]
    
    subgraph Gradle Build
      JNI --> BUILD
    end
    
    subgraph Runtime
      JAR --> LOAD
      LOAD --> JVM
      JVM --> APP
    end
```

Sources: [gdx/build.gradle:101-127](), [publish.gradle:63-81](), [gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java:19-33](), [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNativesLoader.java:26-92]()

## Build Pipeline and Continuous Integration / Delivery (CI/CD)

LibGDX employs GitHub Actions workflows to automate native library builds for all supported platforms and packages them for distribution.

Key workflow features:

1. **Platform-Specific Native Builds**  
   Separate jobs run for each platform:
   - macOS (including iOS)
   - Linux
   - Windows
   - Android

   Each job checks out the source, sets up JDK 17, compiles native binaries using Gradle JNI generation tasks (`jnigenBuildIOS`, `jnigenBuildLinux`, `jnigenBuildWindows64` etc), and packs relevant `.a`, `.dll`, `.dylib`, `.so` files into platform-specific ZIP archives.

2. **Artifact Packing and Uploading**  
   Native library files are collected via file scans in the builds and zipped. Artifacts are uploaded with meaningful names like `natives-ios.zip`, `natives-linux.zip`, etc.

3. **Combined Packaging and Publishing**  
   Another job downloads all native archives, unpacks them, and generates combined native native archives for desktop platforms (using Ant tasks). Finally, the `maven-publish` plugin and `jreleaser` take care of publishing snapshots and releases to Maven Central.

```mermaid
graph TD
  GH["GitHub Actions"] -->|Build natives| IOS_N[ "natives-ios" ]
  GH -->|Build natives| MAC_N[ "natives-macos" ]
  GH -->|Build natives| WIN_N[ "natives-windows" ]
  GH -->|Build natives| LNX_N[ "natives-linux" ]
  GH -->|Build natives| ANDR_N[ "natives-android" ]
  
  IOS_N --> PACK["Pack natives artifacts"]
  MAC_N --> PACK
  WIN_N --> PACK
  LNX_N --> PACK
  ANDR_N --> PACK
  
  PACK --> PUBLISH["Publish builds to Maven Central"]
```

Sources: [.github/workflows/build-publish.yml:1-245](), [publish.gradle:1-171](), [build.gradle:181-217]()

## Common Setup Tasks and Recommendations

- **Adding Extensions:**  
  Additional modules such as `gdx-box2d`, `gdx-bullet`, and `gdx-freetype` must be included in both the core and platform projects to link native binaries correctly.

- **Managing Assets:**  
  Assets are conventionally stored in the Android `assets` folder or a shared `assets/` directory accessible to all platforms.

- **Encoding:**  
  All Java source and test files use UTF-8 encoding, enforced in the Gradle build configuration.

- **IDE support:**  
  Eclipse and IntelliJ IDEA plugins and configurations are included to ease setup, with UTF-8 encoding enforced and build folders excluded for clarity.

Sources: [build.gradle:81-90](), [tests/gdx-tests-android/build.gradle:70-70](), [gradle/dependencies.gradle:152-156](), [build.gradle:121-179]()

---

This page covered the essential steps to establish a new LibGDX project, manage platform dependencies, configure native binaries, and leverage the Gradle build infrastructure. For detailed platform-specific setup or handling cross-platform nuances, see the child pages.

Sources:  
- [CHANGES:80-80](), [CHANGES:218-220]()  
- [build.gradle:16-127](), [gradle/dependencies.gradle:17-142](), [gradle.properties:1-8]()  
- [publish.gradle:1-171]()  
- [gdx/src/com/badlogic/gdx/Version.java:24-69]()  
- [gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java:19-33]()  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNativesLoader.java:26-92]()  
- [tests/gdx-tests-android/build.gradle:43-115]()  
- [.github/workflows/build-publish.yml:1-245]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplicationBase.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidDaydream.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFragmentApplication.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphicsLiveWallpaper.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidLiveWallpaper.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidLiveWallpaperService.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidWallpaperListener.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplicationConfiguration.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessFileHandle.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessFiles.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessNativesLoader.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockAudio.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockAudioDevice.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockAudioRecorder.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockMusic.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockSound.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/LwjglAudio.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationConfiguration.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Input.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowAdapter.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowConfiguration.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowListener.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/Lwjgl3Audio.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OpenALLwjgl3Audio.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/DisabledIOSAudio.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSApplicationConfiguration.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSAudio.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSGraphics.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALIOSAudio.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/DisabledIOSAudio.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplicationConfiguration.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSAudio.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGraphics.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALIOSAudio.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/DefaultGwtAudio.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplication.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplicationConfiguration.java
- backends/gdx-backends-gwt/src/com/google/gwt/webgl/client/WebGLContextAttributes.java
- gdx/src/com/badlogic/gdx/Audio.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/LiveWallpaper.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/LivewallpaperSettings.java
- tests/gdx-tests-gwt/.settings/com.google.gwt.eclipse.core.prefs
- tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestStarter.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglTestStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/AwtTestLWJGL.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/Lwjgl3DebugStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/Lwjgl3TestStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/MultiWindowTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gwt/GwtBinaryTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/utils/AssetsFileGenerator.java

</details>



## Overview

LibGDX facilitates cross-platform game and application development by abstracting platform differences through a backend architecture. This design enables developers to write their application logic once using LibGDX’s core API, while the library handles platform-specific functionality via dedicated backend modules. The main supported platforms are:

- Desktop (LWJGL / LWJGL3)
- Android
- iOS (via RoboVM)
- Web (via GWT)

Each backend implements core LibGDX interfaces such as `Application`, `Graphics`, `Audio`, `Input`, `Files`, and `Net` to provide native functionality while presenting a unified API to the developer.

---

## Core Architecture

At its core, LibGDX separates the **core API** from the **backend implementations**. The core API defines interfaces for subsystems such as rendering, input, and audio. Each platform provides its own implementation of these interfaces. This allows the application code to remain agnostic of the platform it runs on.

### Key Interfaces and Platform Implementation Classes

- **Core interfaces**: 
  - `Application` — manages lifecycle and application state.
  - `Graphics` — provides rendering context and display info.
  - `Audio` — manages sound and music.
  - `Input` — handles user input devices.
  - `Files` — abstracts file access.
  - `Net` — network communication.

- **Backend platform classes**:
  - **Desktop (LWJGL3)**: `Lwjgl3Application`, `Lwjgl3Graphics`, `OpenALLwjgl3Audio`
  - **Android**: `AndroidApplication`, `AndroidGraphics`, `AndroidAudio`
  - **iOS (RoboVM)**: `IOSApplication`, `IOSGraphics`, `OALIOSAudio`
  - **Web (GWT)**: `GwtApplication`, `GwtGraphics`, `DefaultGwtAudio`

```mermaid
graph TD
    subgraph "Core API Space"
        CoreCode["Application Code"]
        IF_Application["Application Interface"]
        IF_Graphics["Graphics Interface"]
        IF_Audio["Audio Interface"]
    end

    subgraph "Backend Implementation Space"
        subgraph "Desktop (LWJGL3)"
            LWJGLApp["Lwjgl3Application"]
            LWJGLGraphics["Lwjgl3Graphics"]
            LWJGLAudio["OpenALLwjgl3Audio"]
        end
        subgraph "Android"
            AndroidApp["AndroidApplication"]
            AndroidGraphics["AndroidGraphics"]
            AndroidAudio["AndroidAudio"]
        end
        subgraph "iOS (RoboVM)"
            IOSApp["IOSApplication"]
            IOSGraphics["IOSGraphics"]
            IOSAudio["OALIOSAudio"]
        end
        subgraph "Web (GWT)"
            GWTApp["GwtApplication"]
            GWTGraphics["GwtGraphics"]
            GWTAudio["DefaultGwtAudio"]
        end
    end

    CoreCode --> IF_Application
    CoreCode --> IF_Graphics
    CoreCode --> IF_Audio

    IF_Application -.-> LWJGLApp
    IF_Application -.-> AndroidApp
    IF_Application -.-> IOSApp
    IF_Application -.-> GWTApp

    IF_Graphics -.-> LWJGLGraphics
    IF_Graphics -.-> AndroidGraphics
    IF_Graphics -.-> IOSGraphics
    IF_Graphics -.-> GWTGraphics

    IF_Audio -.-> LWJGLAudio
    IF_Audio -.-> AndroidAudio
    IF_Audio -.-> IOSAudio
    IF_Audio -.-> GWTAudio
```

Sources:  
- [gdx/src/com/badlogic/gdx/Application.java:43-208]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:61-163]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:45-159]()  
- [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java:52-167]()  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplication.java:69-180]()

---

## Backend Implementations

### Desktop Backend (LWJGL3)

LibGDX uses LWJGL 3 (Lightweight Java Game Library) as the primary desktop backend, leveraging GLFW for window creation, input, and OpenGL context management.

- `Lwjgl3Application` [61-163] is the main application class coordinating the lifecycle, window, and event loop.
- Manages multiple windows through `Lwjgl3Window` instances.
- Uses `Lwjgl3Graphics` for OpenGL rendering context management and high-DPI support.
- Audio uses OpenAL via `OpenALLwjgl3Audio`.

The backend loads native libraries appropriately and provides extensive application configuration via `Lwjgl3ApplicationConfiguration`.

```mermaid
graph LR
    subgraph "Lwjgl3Backend"
        Lwjgl3App["Lwjgl3Application"]
        Lwjgl3Window["Lwjgl3Window"]
        Lwjgl3Graphics["Lwjgl3Graphics"]
        OpenALAudio["OpenALLwjgl3Audio"]
        Config["Lwjgl3ApplicationConfiguration"]
    end

    Lwjgl3App -- creates --> Lwjgl3Window
    Lwjgl3Window -- owns --> Lwjgl3Graphics
    Lwjgl3App -- uses --> OpenALAudio
    Lwjgl3App -- configured by --> Config
```

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:61-163]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java:38-180]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java:44-210]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationConfiguration.java:46-179]()

---

### Android Backend

The Android backend is designed to integrate LibGDX into Android’s Activity lifecycle.

- `AndroidApplication` [45-159] extends Android's `Activity` and implements `AndroidApplicationBase`.
- Uses `AndroidGraphics` which internally manages an OpenGL `GLSurfaceView` or `TextureView` for rendering.
- Handles Android lifecycle events (`onCreate`, `onPause`, `onResume`, etc.) to manage GL context and resources safely.
- The input subsystem utilizes Android's native input system.
- Audio is handled via `AndroidAudio` implementations.
- Files and networking use Android platform APIs wrapped in LibGDX interfaces.
- Initialization is done via the `initialize()` method, providing an `ApplicationListener` and `AndroidApplicationConfiguration`.

```mermaid
graph LR
    subgraph "AndroidBackend"
        AndroidApp["AndroidApplication<:Activity"]
        AndroidGLSurfaceView["GLSurfaceView"]
        AndroidGraphics["AndroidGraphics"]
        AndroidAudio["AndroidAudio"]
        AndroidInput["AndroidInput"]
        AndroidFiles["AndroidFiles"]
        AndroidNet["AndroidNet"]
        AndroidConfig["AndroidApplicationConfiguration"]
    end

    AndroidApp -- owns --> AndroidGraphics
    AndroidApp -- owns --> AndroidAudio
    AndroidApp -- owns --> AndroidInput
    AndroidApp -- owns --> AndroidFiles
    AndroidApp -- owns --> AndroidNet
    AndroidApp -- initialized by --> AndroidConfig
    AndroidGraphics -- uses --> AndroidGLSurfaceView
```

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:45-159]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java:ca. 49-106]() (from contextual knowledge, implicit)  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplicationConfiguration.java](not given fully, inferred)  

---

### iOS Backend (RoboVM)

The iOS backend bridges to native iOS APIs using RoboVM, which compiles Java bytecode into native ARM machine code.

- `IOSApplication` [52-167] manages the iOS app lifecycle and GL view integration.
- Uses `EAGLContext` for OpenGL ES rendering.
- `IOSGraphics` [53-230 approx] wraps OpenGL ES context and handles drawing via a `GLKView`.
- Input is handled via touch events mapped in `IOSInput`.
- Audio services are provided via `OALIOSAudio` (ObjectAL wrapper).
- Files and networking are implemented using iOS-native APIs adapted to LibGDX interfaces.
- Configuration is provided by `IOSApplicationConfiguration`.

```mermaid
graph LR
    subgraph "iOSBackend"
        IOSApp["IOSApplication"]
        IOSGraphics["IOSGraphics<:AbstractGraphics"]
        EAGLContext["EAGLContext"]
        OALAudio["OALIOSAudio"]
        IOSInput["IOSInput"]
        IOSFiles["IOSFiles"]
        IOSNet["IOSNet"]
        IOSConfig["IOSApplicationConfiguration"]
    end

    IOSApp -- creates --> IOSGraphics
    IOSApp -- creates --> OALAudio
    IOSApp -- owns --> IOSInput
    IOSApp -- owns --> IOSFiles
    IOSApp -- owns --> IOSNet
    IOSApp -- configured by --> IOSConfig
    IOSGraphics -- uses --> EAGLContext
```

Sources:  
- [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java:52-167]()  
- [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGraphics.java:53-230]()  
- [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALIOSAudio.java:22-45]()  

---

### Web Backend (GWT)

The WebGL backend leverages Google Web Toolkit (GWT) to transpile Java code into JavaScript, targeting browsers.

- `GwtApplication` [69-180] implements the `Application` interface for web environments.
- Rendering uses HTML5 Canvas and WebGL via GWT bindings (`GwtGraphics`).
- Audio is handled through the Web Audio API with the `DefaultGwtAudio` class.
- Input is integrated with DOM event listeners.
- File access is done through browser mechanisms and asset loading.
- Configuration via `GwtApplicationConfiguration` allows control over details like antialiasing and pixel scaling.

```mermaid
graph LR
    subgraph "WebBackend"
        GWTApp["GwtApplication<:Application, EntryPoint"]
        GWTGraphics["GwtGraphics"]
        GWTAudio["DefaultGwtAudio"]
        GWTInput["GwtInput"]
        GWTFiles["GwtFiles"]
        GWTNet["GwtNet"]
        GWTConfig["GwtApplicationConfiguration"]
        HTMLCanvas["HTML5 Canvas/CANVAS_ELEMENT"]
    end

    GWTApp -- owns --> GWTGraphics
    GWTApp -- owns --> GWTAudio
    GWTApp -- owns --> GWTInput
    GWTApp -- owns --> GWTFiles
    GWTApp -- owns --> GWTNet
    GWTApp -- configured by --> GWTConfig
    GWTGraphics -- rendersOn --> HTMLCanvas
```

Sources:  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplication.java:69-180]()  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplicationConfiguration.java](not provided fully, inferred)  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/DefaultGwtAudio.java](mentioned in overview)  

---

## Initialization and Data Flow

At startup, the platform-specific `Application` class is instantiated and configured with an `ApplicationListener` implementation supplied by the game or app developer. This listener contains the core game logic and lifecycle callbacks (`create`, `render`, `resize`, `pause`, and `dispose`).

1. **Application construction and configuration**: Each backend has a configuration class allowing customization (e.g., window size on desktop, GL version, input methods).
2. **Subsystem initialization**: The backend initializes its platform-dependent subsystems (`Graphics`, `Input`, `Audio`, `Files`, and `Net`).
3. **Binding to platform event loop**: The backend integrates application lifecycle with the native run loop or main thread:
   - Desktop backend manages the GLFW event loop to update and render frames.
   - Android backend hooks into the `Activity` and OpenGL surface lifecycle callbacks.
   - iOS uses `UIApplication` events and GLKView rendering callbacks.
   - Web uses GWT `AnimationScheduler` for frame callbacks and browser events.
4. **Render and Update Cycle**:
   - The backend invokes `ApplicationListener.render()` periodically, either driven by vsync, a timer, or user input.
   - Input events are translated into LibGDX input events and dispatched to the application's input processors.
5. **Resource Management**:
   - Each backend manages native resources such as GL context, audio buffers, and file descriptors appropriately per platform’s constraints.

```mermaid
sequenceDiagram
    participant AppListener as ApplicationListener
    participant PlatformApp as Platform-Specific Application
    participant Graphics as Graphics Subsystem
    participant Input as Input Subsystem
    participant Audio as Audio Subsystem

    Note over PlatformApp: Startup and Initialization
    PlatformApp->>Graphics: create GL context
    PlatformApp->>Input: initialize input listeners
    PlatformApp->>Audio: initialize audio device
    PlatformApp->>AppListener: create()

    Note over PlatformApp: Main Loop (desktop, Android, iOS, Web)
    loop Frame Loop
        PlatformApp->>Input: poll input events
        Input->>AppListener: dispatch input events
        PlatformApp->>AppListener: render()
        AppListener->>Graphics: draw frame
        Audio->>PlatformApp: update sound
    end

    Note over PlatformApp: Lifecycle Events
    PlatformApp->>AppListener: pause(), resume(), dispose()
```

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:165-199]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:85-158]()  
- [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java:116-166]()  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplication.java:170-182]()

---

## Backend Configuration Classes Summary

| Platform       | Configuration Class                 | Key Configuration Options                                         |
|----------------|-----------------------------------|------------------------------------------------------------------|
| Desktop (LWJGL3) | `Lwjgl3ApplicationConfiguration`  | OpenGL version, window size, fullscreen, vsync, audio settings  |
| Android        | `AndroidApplicationConfiguration` | Use accelerometer, immersive mode, wake lock, use GL surface strategies |
| iOS (RoboVM)   | `IOSApplicationConfiguration`     | Audio enabled, preferred FPS, color/depth/stencil bits           |
| Web (GWT)      | `GwtApplicationConfiguration`     | Antialiasing, physical pixels usage, background color            |

---

# Summary

LibGDX’s cross-platform support is realized through well-structured backend implementations that provide platform-specific code fulfilling common core interfaces. Developers interact exclusively with the core API and `ApplicationListener`, while LibGDX backs this with backend classes such as `Lwjgl3Application`, `AndroidApplication`, `IOSApplication`, and `GwtApplication`. This architecture guarantees consistent behavior and seamless support across desktop, mobile, and web platforms.

---

# Additional Diagram: Mapping Backend Systems to Implementation Classes

```mermaid
graph LR
    Listener["ApplicationListener (User Code)"]
    
    subgraph Desktop
        L3App["Lwjgl3Application"]
        L3Config["Lwjgl3ApplicationConfiguration"]
        L3Graphics["Lwjgl3Graphics"]
        L3Audio["OpenALLwjgl3Audio"]
    end

    subgraph Android
        AndApp["AndroidApplication"]
        AndConfig["AndroidApplicationConfiguration"]
        AndGraphics["AndroidGraphics"]
        AndAudio["AndroidAudio"]
    end

    subgraph iOS
        IOSApp["IOSApplication"]
        IOSConfig["IOSApplicationConfiguration"]
        IOSGraphics["IOSGraphics"]
        IOSAudio["OALIOSAudio"]
    end

    subgraph Web
        GwtApp["GwtApplication"]
        GwtConfig["GwtApplicationConfiguration"]
        GwtGraphics["GwtGraphics"]
        GwtAudio["DefaultGwtAudio"]
    end

    Listener -- "Passed to" --> L3App
    L3App -- "Uses config" --> L3Config
    L3App -- "Creates" --> L3Graphics
    L3App -- "Creates" --> L3Audio

    Listener -- "Passed to" --> AndApp
    AndApp -- "Uses config" --> AndConfig
    AndApp -- "Creates" --> AndGraphics
    AndApp -- "Creates" --> AndAudio

    Listener -- "Passed to" --> IOSApp
    IOSApp -- "Uses config" --> IOSConfig
    IOSApp -- "Creates" --> IOSGraphics
    IOSApp -- "Creates" --> IOSAudio

    Listener -- "Passed to" --> GwtApp
    GwtApp -- "Uses config" --> GwtConfig
    GwtApp -- "Creates" --> GwtGraphics
    GwtApp -- "Creates" --> GwtAudio
```

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:119-163]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:73-158]()  
- [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java:111-182]()  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplication.java:69-180]()

---

# References

- LibGDX Core Interfaces  
  gdx/src/com/badlogic/gdx/Application.java  
- Desktop LWJGL3 Backend  
  backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java  
  backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java  
  backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java  
- Android Backend  
  backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java  
- iOS Backend (RoboVM)  
  backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSApplication.java  
  backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGraphics.java  
- Web Backend (GWT)  
  backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplication.java

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/graphics/MockGraphics.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTCanvas.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTFrame.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplicationConfiguration.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglCanvas.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglFrame.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGraphics.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationConfiguration.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Input.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowAdapter.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowConfiguration.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowListener.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGraphics.java
- gdx/src/com/badlogic/gdx/Application.java
- gdx/src/com/badlogic/gdx/Graphics.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglTestStarter.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/SwingLwjglTest.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/AwtTestLWJGL.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/Lwjgl3DebugStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/Lwjgl3TestStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/MultiWindowTest.java

</details>



This page describes the initialization, execution, and termination phases of a LibGDX application across all supported platforms. It covers how LibGDX applications are bootstrapped, how the main loop processes frame updates, and how platform-specific lifecycle events are handled.

For information about the general architecture of LibGDX, see the Framework Architecture Overview. For specifics about the Input System, see [Input System](#2.1).

## Overview of the Application Lifecycle

LibGDX applications follow a consistent lifecycle regardless of the platform they run on (Android, desktop, web, iOS). The lifecycle is managed by platform-specific implementations of the `Application` interface, with a unified API exposed to application code through the `ApplicationListener` interface.

```mermaid
flowchart TD
    A["Application Creation"] --> B["Initialization"]
    B --> C["Main Loop"]
    C --> D["Termination"]
    
    subgraph Initialization ["Initialization"]
        B1["Create platform-specific application"]
        B2["Initialize subsystems"]
        B3["Set up Gdx static references"]
        B4["Call ApplicationListener.create()"]
    end
    
    subgraph MainLoop ["Main Loop"]
        C1["Process Input"]
        C2["Execute Runnables"]
        C3["Update"]
        C4["Render"]
        C5["Handle Platform Events"]
        
        C1 --> C2 --> C3 --> C4 --> C5
        C5 -.-> C1
    end
    
    subgraph Termination ["Termination"]
        D1["Call ApplicationListener.pause()"]
        D2["Call ApplicationListener.dispose()"]
        D3["Dispose subsystems"]
    end
    
    B --> B1 --> B2 --> B3 --> B4
    C --> C1
    D --> D1 --> D2 --> D3
```

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:73-190]()  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java:140-254]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:118-163]()

## Platform-Specific Application Implementations

LibGDX provides platform-specific implementations of the `Application` interface. These handle system-specific details and manage the interaction between the platform and the LibGDX application code.

```mermaid
classDiagram
    class Application {
        <<interface>>
        +getApplicationListener() ApplicationListener
        +getGraphics() Graphics
        +getAudio() Audio
        +getInput() Input
        +getFiles() Files
        +getNet() Net
        +getType() ApplicationType
        +exit() void
        +postRunnable(Runnable) void
        +addLifecycleListener(LifecycleListener) void
    }
    
    class AndroidApplicationBase {
        <<interface>>
    }

    class Lwjgl3ApplicationBase {
        <<interface>>
    }

    Application <|-- AndroidApplicationBase
    Application <|-- Lwjgl3ApplicationBase
    
    AndroidApplicationBase <|-- AndroidApplication
    AndroidApplicationBase <|-- AndroidFragmentApplication
    AndroidApplicationBase <|-- AndroidDaydream
    AndroidApplicationBase <|-- AndroidLiveWallpaper
    
    Lwjgl3ApplicationBase <|-- Lwjgl3Application
    
    class AndroidApplication {
        -ApplicationListener listener
        -AndroidGraphics graphics
        -AndroidInput input
        -AndroidAudio audio
        +initialize(ApplicationListener) void
        #onPause() void
        #onResume() void
    }
    
    class LwjglApplication {
        -ApplicationListener listener
        -LwjglGraphics graphics
        -LwjglInput input
        +mainLoop() void
    }
    
    class Lwjgl3Application {
        -Array~Lwjgl3Window~ windows
        -Lwjgl3Audio audio
        +Lwjgl3Application(ApplicationListener, Lwjgl3ApplicationConfiguration) void
        #loop() void
    }
```

- The **AndroidApplication** class sets up Android-specific subsystems including AndroidGraphics, AndroidInput, and AndroidAudio. It hooks into Android's lifecycle callbacks like `onPause` and `onResume`.  
- The **LwjglApplication** class drives the Desktop LWJGL backend, managing the main loop and initializing graphics, input, audio, and other subsystems.  
- The **Lwjgl3Application** supports LWJGL3 based desktop environments with a multi-window system and GLFW integration.

Sources:  
- [gdx/src/com/badlogic/gdx/Application.java:17-67]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:45-135]()  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java:44-138]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:61-95]()

## Application Initialization

When a LibGDX application starts, it goes through a platform-specific initialization sequence to set up all required subsystems and prepare the environment for rendering and input handling.

### Common Initialization Steps

- Create the platform-specific `Application` instance.  
- Load native libraries using platform-appropriate loaders (e.g., `LwjglNativesLoader` or `Lwjgl3NativesLoader`).  
- Initialize core subsystems: Graphics, Audio, Input, Files, and Networking.  
- Set static references in the `Gdx` class, such as `Gdx.app`, `Gdx.graphics`, `Gdx.audio`, `Gdx.input`, `Gdx.files`, and `Gdx.net`.  
- Call the `create()` method on the provided `ApplicationListener` to initialize game logic and resources.

### Android Initialization

Android initialization occurs typically in the `onCreate` method of an `AndroidApplication` (which extends Android `Activity`). It configures EGL context and graphics surface via `AndroidGraphics`, initializes input and audio, and sets up the OpenGL rendering thread via GLSurfaceView callbacks.

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:116-179]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java:56-86]()

### Desktop LWJGL3 Initialization

The LWJGL3 backend initializes GLFW, sets up the OpenGL context, and configures the primary window. Audio subsystem initialization happens here, and the primary window is created which holds the OpenGL context.

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:118-151]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java:40-113]()

## Main Loop and Rendering

LibGDX applications incorporate a main loop that updates the application state and triggers rendering every frame.

### Android Main Loop

On Android, the `AndroidGraphics` class implements the `GLSurfaceView.Renderer` interface. The `onDrawFrame` callback on the GL thread serves as the main loop iteration for rendering and updating. Lifecycles such as pause and resume are handled via the Android `Activity`.

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java:56-90]()  

### Desktop LWJGL3 Main Loop

LWJGL3 applications run a loop in the main thread where input events are polled, audio is updated, all application windows are updated and rendered, platform events are processed, runnables queued to the render thread are executed, and frame timing is maintained.

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:165-200]()  

### Web (GWT) Main Loop

GWT-based applications rely on the browser's `requestAnimationFrame` mechanism. `GwtGraphics` manages the WebGL context and performs drawing and updating on the browser's render loop.

Sources:  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGraphics.java:58-110]()

## Lifecycle Events

LibGDX uses the `ApplicationListener` interface to communicate lifecycle events to the application:

| Platform | Create                    | Pause                               | Resume                              | Dispose                              |
|----------|---------------------------|-----------------------------------|------------------------------------|------------------------------------|
| Android  | Initialization in `initialize()` | `onPause()` triggers `ApplicationListener.pause()` [AndroidApplication.java:311]() | `onResume()` triggers `ApplicationListener.resume()` [AndroidApplication.java:286]() | `onDestroy()` triggers `ApplicationListener.dispose()` [AndroidApplication.java:345]() |
| LWJGL3   | Constructor / window creation | `focusLost()` triggers `pause()` [Lwjgl3Window.java:75-87]() | `focusGained()` triggers `resume()` [Lwjgl3Window.java:63-74]() | `cleanup()` triggers `dispose()` [Lwjgl3Application.java:247]() |

This design allows the application to respond to platform-specific lifecycle changes in a uniform way.

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:286-350]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java:57-126]()  

## Runnable Execution and Threading Model

To safely execute code on the rendering thread from other threads (such as the main logic thread), LibGDX provides the `postRunnable(Runnable)` method. Submitted runnables are queued and executed sequentially during the main loop on the render thread.

```mermaid
flowchart TD
    subgraph LogicThread ["Logic Thread"]
        A["postRunnable(task)"]
    end
    
    subgraph RenderThread ["Render Thread"]
        B["Start of Main Loop"]
        C["Copy runnable queue to execution list"]
        D["Execute runnables sequentially"]
        E["render()"]
    end
    
    A -->|"Add to runnables queue"| C
    B --> C --> D --> E
```

This mechanism avoids threading issues by serializing execution of async tasks on the main rendering thread.

Sources:  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java:53-55]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:190-198]()  

## Lifecycle Listeners

Besides the main `ApplicationListener`, LibGDX supports `LifecycleListener` instances that can be added to the application to receive lifecycle callbacks such as `pause()`, `resume()`, and `dispose()`. This allows loosely coupled subsystems or extensions to manage their lifecycle behavior independently.

Sources:  
- [gdx/src/com/badlogic/gdx/LifecycleListener.java]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:58]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:75]()

## Configuration and Performance Tuning

Platform behavior can be customized via configuration classes:

- **AndroidApplicationConfiguration** — Controls Android-specific features like immersive mode, use of accelerometer, etc.

- **LwjglApplicationConfiguration** — Controls LWJGL-specific settings such as vsync, window dimensions, fullscreen mode, and frame rates.

- **Lwjgl3ApplicationConfiguration** — Controls GLFW and LWJGL3-specific windowing flags, multi-window support, OpenGL context versions, and audio settings.

These configurations impact lifecycle behavior, main loop timing, and resource initialization.

Sources:  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplicationConfiguration.java:33-117]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationConfiguration.java:43-77]()  

## Related Systems

For more detailed information on specific subsystems, see:  
- [Input System](#2.1) — Platform-specific input handling and `InputProcessor`.  
- [Audio System](#2.2) — Sound and Music lifecycle management and platform audio implementations.  
- [File System and Networking](#2.3) — Cross-platform file access and network request abstractions.

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplicationConfiguration.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidInput.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DefaultAndroidInput.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/GdxNativeLoader.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/keyboardheight/AndroidXKeyboardHeightProvider.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/keyboardheight/KeyboardHeightObserver.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/keyboardheight/StandardKeyboardHeightProvider.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/surfaceview/GLSurfaceView20.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/surfaceview/GdxEglConfigChooser.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/input/MockInput.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/DefaultLwjglInput.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTInput.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglInput.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/DefaultLwjgl3Input.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/DefaultIOSInput.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSUIViewController.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/DefaultIOSInput.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSInput.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSUIViewController.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/DefaultGwtInput.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtInput.java
- gdx/src/com/badlogic/gdx/Input.java
- gdx/src/com/badlogic/gdx/InputAdapter.java
- gdx/src/com/badlogic/gdx/InputMultiplexer.java
- gdx/src/com/badlogic/gdx/InputProcessor.java
- gdx/src/com/badlogic/gdx/input/GestureDetector.java
- gdx/src/com/badlogic/gdx/input/NativeInputConfiguration.java
- gdx/src/com/badlogic/gdx/input/RemoteInput.java
- gdx/src/com/badlogic/gdx/input/RemoteSender.java
- gdx/src/com/badlogic/gdx/math/Interpolation.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Event.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/EventListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/InputEvent.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/InputListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/FocusListener.java
- tests/gdx-tests-android/assets/data/singleTextureAllAdditive.p
- tests/gdx-tests-android/assets/data/test.p
- tests/gdx-tests-android/project.properties
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/GdxTestActivity.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Box2DTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Box2DTestCollection.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GestureDetectorTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/InterpolationTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/KinematicBodyTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/LifeCycleTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MultitouchTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ParticleEmitterTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Scene2dTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteCacheTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/box2d/Box2DTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/box2d/ContactListenerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/box2d/ConveyorBelt.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletTest.java

</details>



The Input System in LibGDX provides a comprehensive, cross-platform framework for handling various types of user input including keyboard, touch, mouse, and device sensors such as accelerometer and gyroscope. It abstracts platform-specific input handling, enabling developers to write consistent input management code across Desktop, Android, iOS, and Web backends.

## Core Architecture

At the core of LibGDX’s input system is the `Input` interface, which defines methods for:

- Polling input device states (key presses, mouse/touch position, buttons, sensors).
- Setting an `InputProcessor` for event-driven input callback handling.

Each backend implements this interface to integrate its native input system.

The primary related interfaces and classes include:

- `Input`: Core interface defining input state queries and configuration.
- `InputProcessor`: Interface for callback-based input event handling.
- `GestureDetector`: An `InputProcessor` implementation that detects gesture patterns like tap, fling, pan, zoom, and pinch.
- Backend-specific `Input` implementations: `AndroidInput`, `LwjglInput`, `IOSInput`, `GwtInput`, etc.
- Platform-specific input implementations such as `DefaultAndroidInput` and `DefaultIOSInput` that extend `Input` and handle native input logic.

```mermaid
classDiagram
    class Input {
        <<interface>>
        +getX() int
        +getY() int
        +isTouched() boolean
        +isKeyPressed(int keycode) boolean
        +setInputProcessor(InputProcessor processor) void
        +isPeripheralAvailable(Peripheral peripheral) boolean
        +getAccelerometerX() float
        +getAccelerometerY() float
        +getAccelerometerZ() float
    }
    
    class InputProcessor {
        <<interface>>
        +keyDown(int keycode) boolean
        +keyUp(int keycode) boolean
        +keyTyped(char character) boolean
        +touchDown(int x, int y, int pointer, int button) boolean
        +touchUp(int x, int y, int pointer, int button) boolean
        +touchDragged(int x, int y, int pointer) boolean
        +mouseMoved(int x, int y) boolean
        +scrolled(float amountX, float amountY) boolean
    }
    
    class GestureDetector {
        +GestureDetector(GestureListener listener)
        +touchDown(float x, float y, int pointer, int button) boolean
        +touchDragged(float x, float y, int pointer) boolean
        +touchUp(float x, float y, int pointer, int button) boolean
    }

    class LwjglInput {
        <<interface>>
        +update() void
        +processEvents() void
    }
    
    class AndroidInput {
        <<interface>>
        +onPause() void
        +onResume() void
        +processEvents() void
    }
    
    class IOSInput {
        <<interface>>
        +setupPeripherals() void
        +onTouch(long touches) void
        +processEvents() void
    }
    
    class GwtInput {
        <<interface>>
        +reset() void
    }
    
    class DefaultAndroidInput {
        -touchHandler AndroidTouchHandler
        -mouseHandler AndroidMouseHandler
        +processEvents() void
    }
    
    Input <|-- LwjglInput
    Input <|-- AndroidInput
    Input <|-- IOSInput
    Input <|-- GwtInput
    AndroidInput <|-- DefaultAndroidInput
    InputProcessor <|-- GestureDetector
```

Sources:  
[gdx/src/com/badlogic/gdx/Input.java:48-944](),  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglInput.java:21-28](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidInput.java:9-35](),  
[backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSInput.java:9-24](),  
[backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtInput.java:6-10](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DefaultAndroidInput.java:87-191](),  
[gdx/src/com/badlogic/gdx/input/GestureDetector.java:27-158]()

## Input Processing Flow

LibGDX supports two main input handling paradigms:

- **Polling:** Query input states directly (e.g., is a key pressed, current touch position).
- **Event-driven:** Use an `InputProcessor` to asynchronously react to input events fired each frame.

Backends accumulate and store native input events during a frame, then invoke `processEvents()` to dispatch these to the registered `InputProcessor`. This call is typically synchronized with the application’s main loop before rendering.

```mermaid
flowchart TD
    subgraph "User Input Devices"
        Keyboard["Keyboard"]
        TouchMouse["Touch / Mouse"]
        Sensors["Sensors (Accelerometer, Gyroscope)"]
    end
    
    subgraph "Platform Input Implementations"
        AndroidInput["DefaultAndroidInput"]
        LwjglInput["DefaultLwjglInput"]
        IOSInput["DefaultIOSInput"]
    end
    
    subgraph "Event Dispatch"
        ProcessEvents["processEvents()"]
    end
    
    subgraph "Application Input Handling"
        Polling["Polling API\n(Gdx.input.isKeyPressed())"]
        EventProcessor["InputProcessor callbacks"]
    end
    
    Keyboard & TouchMouse & Sensors --> AndroidInput & LwjglInput & IOSInput
    AndroidInput & LwjglInput & IOSInput --> ProcessEvents
    ProcessEvents --> Polling
    ProcessEvents --> EventProcessor
```

Sources:  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidInput.java:29-30](),  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglInput.java:26-27](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DefaultAndroidInput.java:181-192]()

## Input Types and Constants

LibGDX defines comprehensive enums and constants for input keys, buttons, and peripherals for consistent cross-platform usage. The key insights:

- Keyboard and mouse button codes are mapped transparently to `Input.Keys` and `Input.Buttons`.
- Peripherals such as accelerometer, compass, vibrator, multitouch, gyroscope, and on-screen keyboard support are represented by `Input.Peripheral`.
- Input constants cover standard keys (A-Z, numbers, function keys), navigation keys (arrows, enter, backspace), system keys (menu, volume), and modifier keys (shift, alt, control).

| Category   | Class             | Key Constants / Members                                |
|------------|-------------------|-------------------------------------------------------|
| Mouse      | `Input.Buttons`    | `LEFT`, `RIGHT`, `MIDDLE`, `BACK`, `FORWARD`          |
| Keyboard   | `Input.Keys`       | `A` through `Z`, `NUM_0`-`NUM_9`, `ENTER`, `SPACE`, `SHIFT_LEFT` etc. |
| Peripherals| `Input.Peripheral` | `Accelerometer`, `Compass`, `Gyroscope`, `MultitouchScreen`, `Vibrator` |

Sources:  
[gdx/src/com/badlogic/gdx/Input.java:58-66](),  
[gdx/src/com/badlogic/gdx/Input.java:71-184]()

## Using the Input System

### Polling-Based Input Handling

Programmers can poll the current state of input hardware anywhere in the game loop, often inside `ApplicationListener.render()`:

```java
if (Gdx.input.isKeyPressed(Input.Keys.W)) {
    player.moveUp();
}

if (Gdx.input.isTouched()) {
    processTouch(Gdx.input.getX(), Gdx.input.getY());
}
```

This method allows querying the state each frame, suitable when tight control or querying multiple states simultaneously is needed.

Sources:  
[gdx/src/com/badlogic/gdx/Input.java:26-29](),  
[gdx/src/com/badlogic/gdx/Input.java:708-746]()

### Event-Based Input Handling

For a more reactive design, developers implement the `InputProcessor` interface or extend `InputAdapter`. `InputProcessor` callbacks correspond to input events and are fired before rendering each frame.

Example snippet setting a touchDown handler:

```java
Gdx.input.setInputProcessor(new InputAdapter() {
   @Override
   public boolean touchDown(int x, int y, int pointer, int button) {
       // custom processing
       return true; // return true to indicate event handled
   }
});
```

Sources:  
[gdx/src/com/badlogic/gdx/Input.java:31-35](),  
[gdx/src/com/badlogic/gdx/InputProcessor.java:25-78]()

## Advanced Input Features

### Gesture Detection

LibGDX offers `GestureDetector`, an `InputProcessor` for detecting multi-touch gestures:

- **Tap:** Recognizes taps within configurable area (`tapRectangleWidth`) and interval (`tapCountInterval`).
- **Long Press:** Fires after a set duration (`longPressTask`) unless touch moves out of bounds.
- **Pan:** Tracks drag movement when touch moves beyond tap bounds.
- **Fling:** Detects quick swipe gestures within a max time delay.
- **Zoom and Pinch:** Utilizes two touch points to detect zoom scale changes and pinch movements.

Gesture state is internally tracked using two pointers `pointer1` and `pointer2` as well as velocity tracking to calculate flings.

```mermaid
flowchart TD
    GestureDetector[GestureDetector (InputProcessor)]
    GestureListener[GestureListener]
    
    GestureDetector --> GestureListener : callback methods like tap(), fling(), zoom()
```

Sources:  
[gdx/src/com/badlogic/gdx/input/GestureDetector.java:27-138](),  
[gdx/src/com/badlogic/gdx/input/GestureDetector.java:155-158]()

### Scene2D Integration

Scene2D uses event listening mechanisms (`InputListener`, `ActorGestureListener`) that internally employ GestureDetector for enriched gesture support on UI actors.

Events flow from native input up to the `Stage`’s `InputProcessor`, then to the affected `Actor` and its gesture listeners.

```mermaid
flowchart LR
    NativeInput["Native Touch/Mouse Input"]
    LibGDXCore["InputProcessor (e.g. Stage)"]
    Actor["Actor"]
    ActorGestureListener["ActorGestureListener"]

    NativeInput --> LibGDXCore
    LibGDXCore --> Actor
    Actor --> ActorGestureListener
```

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java:32-46](),  
[tests/gdx-tests/src/com/badlogic/gdx/tests/Scene2dTest.java:54-77]()

## Platform Implementation Details

### Android

- `DefaultAndroidInput` provides the main input implementation on Android.
- Integrates with the Android sensor framework through `SensorManager` to support accelerometer, gyroscope, compass (as configured in `AndroidApplicationConfiguration`).
- Manages multitouch, key events, and generic motion events via Android view listeners (`OnTouchListener`, `OnKeyListener`, `OnGenericMotionListener`).
- Supports showing/hiding soft keyboard.
- Uses touch and mouse handler helpers (`AndroidTouchHandler`, `AndroidMouseHandler`).
- Processes input events collected asynchronously on the Android UI thread in `processEvents()`.

Key sensors and configuration flags such as `useAccelerometer`, `useGyroscope`, and `useCompass` are toggled in `AndroidApplicationConfiguration`.

```mermaid
classDiagram
    class DefaultAndroidInput {
        +processEvents() void
        -AndroidTouchHandler touchHandler
        -AndroidMouseHandler mouseHandler
    }
    class AndroidApplicationConfiguration {
        +boolean useAccelerometer
        +boolean useGyroscope
        +boolean useCompass
        +void setKeyboardAvailable(boolean)
    }
    
    DefaultAndroidInput --> AndroidApplicationConfiguration
```

Sources:  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DefaultAndroidInput.java:87-191](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplicationConfiguration.java:44-66](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidInput.java:32-33]()

### iOS (RoboVM)

- `DefaultIOSInput` uses RoboVM’s Obj-C bindings to interact with iOS native UI and sensors.
- Touches are tracked as native pointers to `UITouch` objects, wrapped internally.
- Supports pressure-sensitive (force touch) input via `UIForceTouchCapability`.
- Sensors including accelerometer and compass can be set up optionally.
- Events are collected asynchronously; `processEvents()` dispatches these to the `InputProcessor`.
- Provides a soft keyboard interface and keyboard visibility state.

```mermaid
classDiagram
    class DefaultIOSInput {
        +setupPeripherals() void
        +onTouch(long touches) void
        +processEvents() void
        -Pool<TouchEvent> touchEventPool
    }
```

Sources:  
[backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/DefaultIOSInput.java:48-107](),  
[backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/DefaultIOSInput.java:164-167]()

### Desktop (LWJGL)

- Desktop input is managed by `LwjglInput`, an interface implementation used by LWJGL backends.
- Backend collects events from the native windowing system.
- Requires regular calls to `update()` to record new events, and `processEvents()` to dispatch them.
- Supports keyboard, mouse, and scroll wheel input.

```mermaid
classDiagram
    class LwjglInput {
        +update() void
        +processEvents() void
    }
```

Sources:  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglInput.java:21-28]()

### Web (GWT)

- `GwtInput` interface for the HTML5 emulated input.
- The input system is reset after each frame via `reset()`.
- Provides an emulation for touch and keyboard events in the browser environment.

Sources:  
[backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtInput.java:6-10]()


---

This layered input architecture lets LibGDX provide a robust yet flexible input system that is easy to use for simple polling or advanced event-driven processing, and which seamlessly supports platform-specific capabilities through its interface and backend implementations. 

# Summary Diagram: Conceptual Mapping to Code Entities

```mermaid
flowchart LR
    subgraph "NaturalLanguage: Input System Concepts"
        A[Keyboard Input]
        B[Touch/Mouse Input]
        C[Gesture Recognition]
        D[Sensor Input (Accelerometer, Gyro, Compass)]
        E[Soft Keyboard]
        F[Event Processing]
    end

    subgraph "Code Entities"
        I1[Input Interface]
        I2[InputProcessor Interface]
        I3[GestureDetector Class]
        I4[DefaultAndroidInput Class]
        I5[DefaultIOSInput Class]
        I6[LwjglInput Interface]
        I7[GwtInput Interface]
    end

    A -->|pollKey| I1
    B -->|pollTouch| I1
    D -->|sensorData| I1
    E -->|softKeyboard| I4 & I5

    F -->|setInputProcessor| I1
    I1 -->|dispatchEvents| I2
    
    C -->|handles gestures| I3
    I3 -->|implements| I2
    
    I4 -->|implements| I1 & AndroidInput
    I5 -->|implements| I1 & IOSInput
    I6 -->|implements| I1 for desktop
    I7 -->|implements| I1 for web
```

Sources: All above sources.

---

# References

- `Input` main interface: [gdx/src/com/badlogic/gdx/Input.java:48-944]()
- Android input: [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidInput.java:9-35](), [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DefaultAndroidInput.java:87-191]()
- iOS input: [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSInput.java:9-24](), [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/DefaultIOSInput.java:48-107]()
- Desktop input: [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglInput.java:21-28]()
- Web input: [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtInput.java:6-10]()
- Gesture detection: [gdx/src/com/badlogic/gdx/input/GestureDetector.java:27-158]()
- Scene2D gesture integration: [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java:32-46](), [tests/gdx-tests/src/com/badlogic/gdx/tests/Scene2dTest.java:54-77]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidAudio.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidMusic.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidSound.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AsynchronousAndroidAudio.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AsynchronousSound.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DefaultAndroidAudio.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/DisabledAndroidAudio.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/Mp3.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/Ogg.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OggInputStream.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OpenALAudioDevice.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OpenALLwjglAudio.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OpenALMusic.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OpenALSound.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/Wav.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationBase.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/Mp3.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/Ogg.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OggInputStream.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OpenALAudioDevice.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OpenALMusic.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OpenALSound.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/Wav.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSPreferences.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSFileHandle.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSFiles.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSMusic.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSPreferences.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSSound.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/ALBuffer.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/ALChannelSource.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/ALConsts.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/ALSoundSourcePool.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/ALSource.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/ALWrapper.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/AVAudioPlayerDelegate.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/AVAudioPlayerDelegateAdapter.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALAudioSession.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALAudioTrack.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALIOSAudioDevice.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/objectal/OALSimpleAudio.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtAudio.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/webaudio/AudioControlGraph.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/webaudio/AudioControlGraphPool.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/webaudio/WebAudioAPIManager.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/webaudio/WebAudioAPIMusic.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/webaudio/WebAudioAPISound.java
- gdx/src/com/badlogic/gdx/audio/Music.java
- gdx/src/com/badlogic/gdx/audio/Sound.java
- tests/gdx-tests-android/assets/data/8.12.loop.wav
- tests/gdx-tests-android/assets/data/chirp.ogg
- tests/gdx-tests-android/assets/data/tic.ogg
- tests/gdx-tests-android/assets/data/tic_long.ogg
- tests/gdx-tests/src/com/badlogic/gdx/tests/MusicTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ShortSoundTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SoundTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/conformance/AudioSoundAndMusicIsolationTest.java

</details>



The LibGDX audio system provides a unified, cross-platform abstraction for playing sound effects and music streams. It distinctly handles short, memory-resident clips (`Sound`) and longer, streamed audio files (`Music`) while allowing advanced control over playback parameters like pitch, volume, loop, and pan.

---

## Core Interfaces

The foundation of the audio system consists of two primary interfaces located in the core `gdx` module:

- **`Sound`**: Represents short, fully loaded audio clips suitable for sound effects. Supports concurrent playback with an instance ID returned for per-instance control (pitch, volume, pan). Requires manual disposal to free resources. [gdx/src/com/badlogic/gdx/audio/Sound.java:43-130]()
  
- **`Music`**: Represents streamed audio suitable for longer playback such as background music. Supports playback control including play, pause, stop, looping, pan, volume, and position. Automatically paused and resumed by the application lifecycle. Requires manual disposal. [gdx/src/com/badlogic/gdx/audio/Music.java:45-103]()

These interfaces are exposed through the `Audio` interface which can create new instances via `newSound(FileHandle)` and `newMusic(FileHandle)`.

---

## Audio System Architecture and Entity Mapping

This diagram maps the abstract `Sound` and `Music` interfaces to concrete platform-specific implementations and their native audio APIs:

**Audio System Entity Mapping**
```mermaid
graph TD
  subgraph "LibGDX Core API"
    GdxAudio["Gdx.audio (`Audio` interface)"]
    SoundInt["`Sound` Interface"]
    MusicInt["`Music` Interface"]
  end

  subgraph "Desktop (LWJGL3/OpenAL)"
    LwjglAudio["`OpenALLwjgl3Audio`"]
    LwjglSound["`OpenALSound`"]
    LwjglMusic["`OpenALMusic`"]
    OpenAL["OpenAL Native API"]
  end

  subgraph "Android (Media Framework)"
    AndroidAudio["`AndroidAudio` / `DefaultAndroidAudio`"]
    AndroidSound["`AndroidSound`"]
    AndroidMusic["`AndroidMusic`"]
    SoundPool["android.media.SoundPool"]
    MediaPlayer["android.media.MediaPlayer"]
  end

  subgraph "iOS (ObjectAL)"
    IOSMusic["`IOSMusic`"]
    OALTrack["`OALAudioTrack`"]
    ObjectAL["ObjectAL (Wrapper on AVAudioPlayer/AL)"]
  end

  GdxAudio --> LwjglAudio
  GdxAudio --> AndroidAudio

  SoundInt --> LwjglSound
  SoundInt --> AndroidSound

  MusicInt --> LwjglMusic
  MusicInt --> AndroidMusic
  MusicInt --> IOSMusic

  LwjglSound --> OpenAL
  LwjglMusic --> OpenAL

  AndroidSound --> SoundPool
  AndroidMusic --> MediaPlayer

  IOSMusic --> OALTrack
  OALTrack --> ObjectAL
```

This architecture encapsulates platform-specific details, enabling game code to uniformly control audio across desktop, Android, and iOS.

**Sources:**  
[gdx/src/com/badlogic/gdx/audio/Sound.java:43-43](),  
[gdx/src/com/badlogic/gdx/audio/Music.java:45-45](),  
[backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OpenALMusic.java:35-35](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidMusic.java:26-28](),  
[backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSMusic.java:27-29]()

---

## Desktop Implementation (OpenAL)

LibGDX's desktop backend relies on OpenAL for audio playback and streaming.

### Desktop Music Streaming with OpenAL

- `OpenALMusic` is an abstract class implementing streamed music:
  - Uses a set of rotating buffers (default 3 buffers, 40KB each) to continuously stream audio data.
  - Buffers are filled from the audio file by subclasses implementing the `read(byte[] buffer)` method.
  - Manages OpenAL sources and buffers, controlling playback state, looping, volume, and panning.
  - Calling `play()` acquires an OpenAL source from `OpenALLwjgl3Audio`, generates buffers, and queues buffers for streaming playback.
  - Positioning supports seeking by dequeuing buffers and refilling to the desired stream offset.
  
- Setup of OpenAL format (mono or stereo, 8/16 bits) happens in the `setup(int channels, int bitDepth, int sampleRate)` method.

- Playback states tracked include `isPlaying`, `isLooping`, and buffer queueing handled with OpenAL commands.

**Key Classes and Methods:**

| Class / Method               | Role / Description                                      |
|-----------------------------|--------------------------------------------------------|
| `OpenALMusic`                | Abstract streamed music base class                      |
| `setup()`                   | Configure OpenAL format and buffer timing              |
| `play()`                    | Starts or resumes audio streaming                        |
| `stop()`                    | Stops streaming and frees OpenAL sources and buffers   |
| `pause()`                   | Pauses playback                                         |
| `setPosition(float)`        | Seek to position in seconds                             |
| `read(byte[])` (abstract)   | Fill buffer with audio data from file                   |

**Sources:**  
[backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/audio/OpenALMusic.java:35-112]()

### Audio Device for Procedural Audio

- `OpenALAudioDevice` provides low-level access to write samples (PCM data) directly to an OpenAL source.
- Supports mono or stereo output at specified sample rates and buffer sizes.
- Writes samples as byte buffers internally and buffers them in OpenAL for playback.
- Manages source acquisition and handles latency and streaming with buffered writes.

**Sources:**  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OpenALAudioDevice.java:33-118]()

---

## Android Implementation

Android audio is split between short sound effects using `SoundPool` and long music using `MediaPlayer`.

### Android Sound - `AndroidSound`

- Wraps the native `android.media.SoundPool`.
- Manages fixed maximum concurrent streams (`MAX_STREAMS_COUNT` = 8).
- Play methods provide concurrency by playing the same sound multiple times with separate stream IDs.
- Supports playing with volume, pitch, and panning.
- Looping functionality is implemented by setting loop count to `-1` and adjusting stream priorities appropriately.
- Provides pause, resume, stop, and disposal of individual sound instances and all streams.

**Key Points:**

| Feature       | Notes                                                |
|---------------|-----------------------------------------------------|
| Max Streams   | 8 simultaneous sound streams                         |
| Play          | Returns stream ID or -1 on failure                   |
| Looping       | Uses SoundPool loop flag, priority updates          |
| Volume/Pan    | Supports left/right volume adjustments for pan      |

**Sources:**  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidSound.java:25-172]()

### Android Music - `AndroidMusic`

- Wraps `android.media.MediaPlayer` for streamed audio playback.
- Tracks its internal state with an `isPrepared` flag indicating readiness for playback.
- Supports play, pause, stop, looping, volume, pan, and position seeking.
- Implements `MediaPlayer.OnCompletionListener` to detect when playback finishes.
- Completion events are posted back to the LibGDX main thread using `Gdx.app.postRunnable(...)`.
- Provides error handling around illegal states and IOExceptions, logging issues gracefully.

**Key Features:**

| Feature             | Details                                     |
|---------------------|---------------------------------------------|
| Playback control    | `play()`, `pause()`, `stop()`               |
| Looping            | Set looping flag on the MediaPlayer          |
| Volume and Pan     | Directly set left/right volumes on MediaPlayer|
| Completion listener | Listens and posts completion Runnable       |
| Position control   | `seekTo(int)` with preparation check         |

**Sources:**  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidMusic.java:26-187]()

---

## iOS Implementation via ObjectAL

The iOS backend utilizes the ObjectAL audio engine, a wrapper around OpenAL and Apple's `AVAudioPlayer`.

### iOS Music - `IOSMusic`

- Wraps `OALAudioTrack` from ObjectAL for streamed playback.
- Supports playback, pause, stop, looping, volume, pan, and position control.
- Uses `AVAudioPlayerDelegateAdapter` to subscribe to completion events.
- Completion callback dispatches via `Gdx.app.postRunnable(...)` to the main thread.
- Supports preloading audio buffers to minimize latency for performance-critical situations.

**Key Aspects:**

| Feature               | Details                                     |
|-----------------------|---------------------------------------------|
| Playback Control      | Play, pause, stop                           |
| Looping               | Using ObjectAL loops count                   |
| Volume/Pan            | Directly set on `OALAudioTrack`              |
| Completion Listener   | Set delegate for AVAudioPlayer events        |
| Preloading            | `preload()` to buffer audio before playback |

**Sources:**  
[backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSMusic.java:17-145]()

---

## Supported Audio Formats and Loading Process

LibGDX backends generally support WAV, MP3, and OGG. The desktop backend uses format-specific classes (`Wav`, `Mp3`, and `Ogg`) that extend `OpenALMusic`.

### WAV Loading on Desktop

- The `Wav.WavInputStream` class reads the RIFF wave header and validates:
  - Presence of 'RIFF' and 'WAVE' chunks.
  - PCM format (`type` 0x0001 or 0x0003).
  - Supported channel counts (1 or 2).
  - Supported bit depths (8 or 16 bits).
- Prepares properties such as channels, bit depth, sample rate for OpenAL buffer setup.
- Input stream reads data in chunks for streaming.

### Loading Sequence for a WAV Sound

**WAV Loading Sequence**
```mermaid
sequenceDiagram
    participant User as "Application Code"
    participant GdxAudio as "Gdx.audio"
    participant WavSound as "Wav$Sound"
    participant WavStream as "WavInputStream"
    participant OpenALSound as "OpenALSound"

    User->>GdxAudio: newSound(fileHandle)
    GdxAudio->>WavSound: construct Wav$Sound(audio, fileHandle)
    WavSound->>WavStream: new WavInputStream(file)
    WavStream-->>WavSound: Returns Channels, BitDepth, SampleRate
    WavSound->>OpenALSound: setup(pcmData, channels, bitDepth, sampleRate)
    OpenALSound-->>User: returns Sound instance
```

**Sources:**  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/Wav.java:27-75](),  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/audio/OpenALSound.java:1-30]()

---

## Implementation Notes Summary

| Feature              | Desktop (OpenAL)               | Android                            | iOS (ObjectAL)                   |
|----------------------|-------------------------------|----------------------------------|---------------------------------|
| Backend Class        | `OpenALLwjgl3Audio`            | `DefaultAndroidAudio`            | `IOSAudio`                      |
| Sound Engine         | OpenAL                        | `SoundPool`                      | OpenAL (via ObjectAL)           |
| Music Engine         | OpenAL Streaming              | `MediaPlayer`                    | `AVAudioPlayer` (ObjectAL)      |
| Pan Support          | Mono only (OpenAL limitation) | Software Pan                    | Software Pan                    |
| Max Concurrent Sounds | Limited by OpenAL sources     | 8 (hardcoded max streams)        | Defined by ObjectAL/OpenAL      |

---

---

# Page: File System and Networking

# File System and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFileHandle.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFiles.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidNet.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessNet.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessPreferences.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglFileHandle.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglFiles.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNet.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSNet.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSNet.java
- backends/gdx-backends-gwt/issues.txt
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtFileHandle.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtFiles.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtNet.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtPreferences.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/assets/AssetLoadingTask.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/files/FileHandle.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/io/DataInputStream.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/io/DataOutputStream.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/io/File.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/io/RandomAccessFile.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/channels/FileChannel.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/AssetDownloader.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/AssetFilter.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/Blob.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/DefaultAssetFilter.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/FileWrapper.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/Preloader.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/preloader/PreloaderBundleGenerator.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/widgets/PlaceholderTextBox.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/widgets/ProgressBar.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/widgets/ResizableWidget.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/widgets/ResizableWidgetCollection.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/widgets/TextInputDialogBox.java
- gdx/src/com/badlogic/gdx/Files.java
- gdx/src/com/badlogic/gdx/Net.java
- gdx/src/com/badlogic/gdx/files/FileHandle.java
- gdx/src/com/badlogic/gdx/net/HttpRequestHeader.java
- gdx/src/com/badlogic/gdx/net/HttpResponseHeader.java
- gdx/src/com/badlogic/gdx/net/NetJavaImpl.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FilesTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TextInputDialogTest.java

</details>



This section covers the LibGDX abstractions for cross-platform file access and networking operations. LibGDX provides a unified API to handle the disparate file systems of desktop, mobile, and web platforms, alongside a robust networking interface for HTTP requests and TCP socket communication.

## File System Abstraction

LibGDX uses the `Files` interface and the `FileHandle` class to provide a consistent way to access files across all supported backends [gdx/src/com/badlogic/gdx/Files.java:1-50](). Instead of using `java.io.File` directly, which lacks support for specialized storage like Android assets or the GWT preloader, developers use `FileHandle` to represent a file or directory [gdx/src/com/badlogic/gdx/files/FileHandle.java:47-152]().

### File Types

LibGDX defines five types of file storage via the `Files.FileType` enum [gdx/src/com/badlogic/gdx/Files.java:27-46]():

| FileType   | Description                                                                                                                               | Accessibility          |
|------------|-------------------------------------------------------------------------------------------------------------------------------------------|-----------------------|
| `Internal` | Read-only assets packaged with the application. On Android, these are in the `assets` folder; on Desktop, they are relative to the working directory or in the JAR [gdx/src/com/badlogic/gdx/files/FileHandle.java:139-144](). | Read-only             |
| `Local`    | Private files local to the application (e.g., save games). Persists between updates [tests/gdx-tests/src/com/badlogic/gdx/tests/FilesTest.java:99-101](). | Read/Write             |
| `External` | Files on external storage (e.g., SD card on Android, home directory on Desktop) [tests/gdx-tests/src/com/badlogic/gdx/tests/FilesTest.java:47-49](). | Read/Write             |
| `Classpath`| Read-only files found in the application's classpath [gdx/src/com/badlogic/gdx/files/FileHandle.java:139-141]().                            | Read-only             |
| `Absolute` | Fully qualified paths on the host file system. Not recommended for cross-platform code [gdx/src/com/badlogic/gdx/files/FileHandle.java:63-69](). | Read/Write             |

### FileHandle Data Flow and API

The `FileHandle` class abstracts the file access methods, including reading and writing. It manages platform-specific details such as reading from an Android APK asset or from the file system on desktop platforms.

Key methods in `FileHandle` include:
- `read()`: Returns an `InputStream` to read the file contents.
- `write(boolean append)`: Returns an `OutputStream` to write data (for writable file types).
- `child(String name)`, `sibling(String name)`, `parent()`: For navigating the file hierarchy.
- Metadata accessors like `path()`, `name()`, `extension()`, and variants with or without extension.
- `map(FileChannel.MapMode mode)`: Memory maps the file for efficient random access (with platform-specific support).

On Android, an `AndroidFileHandle` overrides these methods to use the `AssetManager` for `Internal` files, enabling asset extraction from the APK [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFileHandle.java:40-107](). On GWT (Web), the `GwtFileHandle` fetches file data through the `Preloader` system that manages resources before the application starts [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtFileHandle.java:40-191]().

The abstraction lets application code use the same API regardless of platform, hiding the complexity of each platform's storage system.

**File Access Logic Architecture**

```mermaid
graph TD
    subgraph "Application Layer"
        A["Gdx.files"] --> FH["FileHandle API"]
    end

    subgraph "Platform Layer"
        FH --> AFH["AndroidFileHandle (Android)"]
        FH --> LFH["LwjglFileHandle (Desktop)"]
        FH --> GFH["GwtFileHandle (Web)"]
    end

    AFH --> |"Internal FileType uses"| AM["android.content.res.AssetManager"]
    LFH --> |"Direct java.io.File access"| JIO["java.io.File & IO Streams"]
    GFH --> |"Asset Fetching via"| PL["GWT Preloader System"]
    
    FH --> |"read() returns"| IS["InputStream"]
    FH --> |"write() returns"| OS["OutputStream"]
```

Sources:  
[gdx/src/com/badlogic/gdx/files/FileHandle.java:56-152](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFileHandle.java:40-107](),  
[backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtFileHandle.java:41-191]().

## Networking Abstraction

The `Net` interface in LibGDX standardizes network-related operations, including asynchronous HTTP requests and TCP socket communication [gdx/src/com/badlogic/gdx/Net.java:59-250](). It defines abstractions for:

- HTTP Requests/Responses (`HttpRequest`, `HttpResponse`, `HttpResponseListener`)
- TCP Client Sockets (`Socket`)
- TCP Server Sockets (`ServerSocket`)

### HTTP Requests

HTTP requests are submitted by creating a `HttpRequest` object specifying method, URL, headers, timeout, and optional content data. The request is then sent asynchronously via `Gdx.net.sendHttpRequest(...)` with a callback listener for response handling [gdx/src/com/badlogic/gdx/Net.java:37-45]().

#### Desktop and Android Implementation

Both Desktop and Android backends reuse a core implementation named `NetJavaImpl` which is based on Java's `HttpURLConnection` [gdx/src/com/badlogic/gdx/net/NetJavaImpl.java:47-230](). This implementation:

- Creates an executor thread pool (`ThreadPoolExecutor`) to run network operations asynchronously.
- Manages connection objects, listeners, and `Future` tasks for cancellation and lifecycle management.
- Sends HTTP requests by configuring the `HttpURLConnection` with the method, headers, content, and timeouts.
- On completion, reads the response (status, headers, body) and calls back on the listener.
- Supports HTTP methods: GET, POST, HEAD, PUT, PATCH, DELETE.

**HTTP Request Lifecycle**

```mermaid
sequenceDiagram
    participant App as Application Code
    participant NetJava as NetJavaImpl
    participant ThreadPool as Executor Threads
    participant Conn as HttpURLConnection

    App->>NetJava: sendHttpRequest(HttpRequest, HttpResponseListener)
    NetJava->>NetJava: register HttpRequest and listener
    NetJava->>ThreadPool: submit Runnable task
    activate ThreadPool
    ThreadPool->>Conn: open and configure HTTP connection
    ThreadPool->>Conn: write request body if any
    ThreadPool->>Conn: get response headers and body
    ThreadPool-->>App: callback handleHttpResponse(HttpResponse)
    deactivate ThreadPool
    NetJava->>NetJava: clean up request and listener
```

Sources:
[gdx/src/com/badlogic/gdx/net/NetJavaImpl.java:47-230](),  
[tests/gdx-tests/src/com/badlogic/gdx/tests/NetAPITest.java:120-135]().

#### Web (GWT) Implementation

For the Web backend, the `GwtNet` class handles HTTP requests using GWT's `RequestBuilder` API, which works with browser networking capabilities [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtNet.java:42-204](). Unlike the Java implementation, the GWT backend:

- Does not provide direct `InputStream` or byte array results due to browser sandbox limitations.
- Encourages use of `getResultAsString()` for HTTP response bodies.
- Supports asynchronous callbacks via GWT's `RequestCallback`.
- Throws exceptions for unsupported operations like server/client sockets, since browsers disallow raw TCP.

### Sockets

LibGDX provides socket abstractions for TCP client and server communication for Desktop and Android:

- `newClientSocket(...)` creates non-blocking TCP clients with connection parameters (protocol, host, port, hints).
- `newServerSocket(...)` creates server sockets listening for incoming connections.

These socket interfaces expose `InputStream` and `OutputStream` for byte-level communication.

The implementations `NetJavaSocketImpl` and `NetJavaServerSocketImpl` leverage Java `java.net.Socket` and `java.net.ServerSocket` internally [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidNet.java:63-75]().

For GWT, raw TCP sockets are not supported due to browser security restrictions, and thus the `GwtNet` implementation throws `UnsupportedOperationException` on socket creation requests [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtNet.java:207-213]().

### Net Interface and Platform Implementations Overview

```mermaid
graph TD
    NL["Natural Language: Network Operations"] --> NetCode["com.badlogic.gdx.Net Interface"]

    subgraph JavaNetImplLayer ["Java-based Networking (Desktop & Android)"]
        direction TB
        NetJavaImpl["NetJavaImpl"]
        NetJavaImpl --> HttpURLConnection["java.net.HttpURLConnection"]
        NetJavaImpl --> ThreadPool["ThreadPoolExecutor"]
    end

    subgraph AndroidBackend["Android Backend"]
        AndroidNet["AndroidNet implements Net"]
        AndroidNet --> NetJavaImpl
        AndroidNet --> AndroidIntent["Android Intent (openURI)"]
    end

    subgraph LwjglBackend["Desktop LWJGL Backend"]
        LwjglNet["LwjglNet implements Net"]
        LwjglNet --> NetJavaImpl
        LwjglNet --> LWJGLSys["org.lwjgl.Sys (openURI)"]
    end

    subgraph GWTBackend["GWT Web Backend"]
        GwtNet["GwtNet implements Net"]
        GwtNet --> RequestBuilder["GWT RequestBuilder"]
        GwtNet -.-> "Sockets unsupported"
        GwtNet --> GWTWindow["com.google.gwt.user.client.Window (openURI)"]
    end

    NetCode --> AndroidNet
    NetCode --> LwjglNet
    NetCode --> GwtNet
```

Sources:
[gdx/src/com/badlogic/gdx/Net.java:59-250](),  
[gdx/src/com/badlogic/gdx/net/NetJavaImpl.java:47-230](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidNet.java:35-93](),  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNet.java:32-75](),  
[backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtNet.java:42-204]().

## Platform-Specific Implementation Summary

| Backend           | File System Implementation           | Networking Implementation                         | URI Opening Mechanism                          |
|-------------------|------------------------------------|-------------------------------------------------|-----------------------------------------------|
| **Android**       | `AndroidFiles` / `AndroidFileHandle` [AndroidFileHandle.java:40-107]() | `AndroidNet` using `NetJavaImpl` [AndroidNet.java:35-93]() | Android `Intent.ACTION_VIEW` via `startActivity()` [AndroidNet.java:78-91]() |
| **Desktop (LWJGL)** | `LwjglFiles` / `LwjglFileHandle` | `LwjglNet` using `NetJavaImpl` [LwjglNet.java:32-75]() | `org.lwjgl.Sys.openURL()` [LwjglNet.java:70-73]()                    |
| **Web (GWT)**     | `GwtFileHandle` via `Preloader`   | `GwtNet` using GWT `RequestBuilder` [GwtNet.java:42-204]() | `com.google.gwt.user.client.Window.open()`  |

This modular design allows LibGDX applications to seamlessly operate file I/O and networking across all supported platforms under a uniform interface, abstracting platform details from game logic.

Sources:  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidNet.java:35-93](),  
[backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglNet.java:32-75](),  
[backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtNet.java:42-204](),  
[gdx/src/com/badlogic/gdx/files/FileHandle.java:56-152](),  
[backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFileHandle.java:40-107](),  
[backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtFileHandle.java:41-191]().

# Summary

LibGDX provides robust cross-platform support for file system access and networking through a well-defined set of abstractions and platform-specific implementations:

- The `FileHandle` abstraction encapsulates file references, enabling access to resources stored in various locations (APK assets, classpath, external storage, etc.) transparently.
- The `Net` interface standardizes asynchronous HTTP communication and socket networking, backed by Java's `HttpURLConnection` on most platforms and a browser-compliant API on GWT.
- Backend implementations tailor these interfaces to platform specifics while exposing a consistent developer experience.

Understanding the interaction between these abstractions and their backing implementations is critical for extending or debugging LibGDX applications that rely on file and network I/O.

# End of 2.3 File System and Networking Section

---

# Page: Graphics and Rendering

# Graphics and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/graphics/MockGraphics.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTCanvas.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTFrame.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplicationConfiguration.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglCanvas.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglFrame.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGraphics.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGraphics.java
- gdx/src/com/badlogic/gdx/Application.java
- gdx/src/com/badlogic/gdx/Graphics.java
- gdx/src/com/badlogic/gdx/graphics/Color.java
- gdx/src/com/badlogic/gdx/graphics/Colors.java
- gdx/src/com/badlogic/gdx/graphics/g2d/NinePatch.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/BaseDrawable.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/Cullable.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/Drawable.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/NinePatchDrawable.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/SpriteDrawable.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/TextureRegionDrawable.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/TiledDrawable.java
- tests/gdx-tests-android/assets/data/testAtlas.atlas
- tests/gdx-tests-android/assets/data/testAtlas.png
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/SwingLwjglTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledDrawableTest.java

</details>



This page provides an overview of the graphics capabilities and rendering pipeline in LibGDX. It covers the core rendering infrastructure, texture handling, cameras, and OpenGL utilities. LibGDX offers a cross-platform abstraction over OpenGL ES 2.0 and 3.0, enabling high-performance 2D and 3D rendering across Desktop, Android, iOS, and Web targets.

## Overview

The LibGDX graphics system is centered around the `Graphics` interface, which provides access to the GPU, display modes, and timing information. Each backend implements this interface (e.g., `LwjglGraphics` for desktop, `AndroidGraphics` for Android, `GwtGraphics` for Web).

```mermaid
graph TD
    subgraph "Core API"
        G["Graphics (Interface)"]
        GL["GL20 / GL30 (OpenGL)"]
        DT["getDeltaTime()"]
        FPS["getFramesPerSecond()"]
    end

    subgraph "Backends"
        LG["LwjglGraphics"]
        AG["AndroidGraphics"]
        GG["GwtGraphics"]
    end

    LG -- "implements" --> G
    AG -- "implements" --> G
    GG -- "implements" --> G
    
    G --> GL
    G --> DT
    G --> FPS
```

The `Graphics` interface exposes methods to retrieve FPS, frame timing (`deltaTime`), display dimensions, and OpenGL versions (2.0, 3.0, etc). These backends handle platform-specific GL context creation and management.

Sources: [gdx/src/com/badlogic/gdx/Graphics.java:50-185](), [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGraphics.java:51-137](), [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java:56-181]()

---

## Rendering Architecture

LibGDX abstracts low-level OpenGL state management through specialized classes. The rendering pipeline is split into high-level 2D/3D APIs and low-level utility classes.

### 2D Rendering with SpriteBatch

Efficient 2D rendering relies on batching draw calls to minimize state changes and GPU overhead. The `SpriteBatch` class, which implements the `Batch` interface, collects sprites and other 2D geometry and flushes them in large batches.

The batcher supports features like polygon rendering, sprite caching, and works closely with texture atlases to manage GPU textures efficiently.

For detailed usage and classes (`SpriteBatch`, `TextureAtlas`, `Animation`, `Batch`), see [2D Rendering with SpriteBatch](#3.1).

### Text Rendering

LibGDX provides robust text rendering through bitmap fonts. The main classes include:

- `BitmapFont`: font data for rendering.
- `GlyphLayout`: computes layout including scaling, wrapping, and alignment.
- `BitmapFontCache`: optimized glyph drawing with batching.
- FreeType extension for dynamic TTF font generation.

For full details on text layout, caching, and font generation, see [Text Rendering](#3.2).

### Textures and Pixmaps

Textures represent images uploaded to the GPU. `Texture` and its internal `GLTexture` implementations manage handle creation, binding, filtering (Nearest, Linear, Mipmaps), and wrapping modes.

`Pixmap` represents bitmap images in CPU memory: their pixels can be manipulated before uploading to a texture.

Texture atlases pack multiple images into a single texture to reduce draw calls.

`FrameBuffer` objects enable off-screen rendering by wrapping OpenGL FBOs.

For comprehensive info on texture management, filtering, mipmaps, pixmap operations, and framebuffers, see [Textures and Pixmaps](#3.3).

Sources: [gdx/src/com/badlogic/gdx/graphics/Texture.java:48-105](), [gdx/src/com/badlogic/gdx/Graphics.java:26-48]()

---

## Cameras and Viewports

LibGDX uses a camera system to manage view and projection matrices fundamental to rendering. The core `Camera` class holds position, direction, and matrices:

- **OrthographicCamera**: used mainly for 2D rendering; projects without perspective.
- **PerspectiveCamera**: used for 3D scenes with perspective projection.

The `Viewport` class wraps a camera to handle resizing, screen aspect ratio differences, and coordinate transformations between world and screen spaces. Various viewport strategies (e.g., `StretchViewport`, `FitViewport`) adapt the rendering area.

```mermaid
classDiagram
    class Camera {
        +position: Vector3
        +direction: Vector3
        +up: Vector3
        +projection: Matrix4
        +view: Matrix4
        +combined: Matrix4
        +update()
    }
    class OrthographicCamera {
        +zoom: float
        +setToOrtho(yDown)
    }
    class PerspectiveCamera {
        +fieldOfView: float
    }
    class Viewport {
        +camera: Camera
        +worldWidth: float
        +worldHeight: float
        +update(width, height)
        +project(worldCoords)
        +unproject(screenCoords)
    }
    Camera <|-- OrthographicCamera
    Camera <|-- PerspectiveCamera
    Viewport o-- Camera
```

For comprehensive discussion on cameras, projection strategies, and viewport types, see [Cameras and Viewports](#3.4).

Sources: [gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java:27-114](), [gdx/src/com/badlogic/gdx/graphics/Camera.java:1-50]()

---

## 3D Rendering Pipeline

LibGDX’s 3D system is a higher-level abstraction comprised of these main elements:

- **Model**: represents 3D geometry, materials, and meshes.
- **ModelInstance**: an instance of a Model with a transform in the world.
- **ModelBatch**: responsible for batching and rendering multiple model instances efficiently.
- **Shaders**: programmable GLSL shaders, including `DefaultShader` for standard rendering and configurable base shaders.
- **Materials and Attributes**: describe surface properties like textures, colors, and lighting parameters.
- **Lighting**: includes ambient, directional, point, and spot lights.
- **Decal system**: for rendering sprites or billboards in 3D scenes.

For detailed explanation and usage of these classes and the 3D rendering flow, see [3D Rendering](#3.5).

---

## Low-Level OpenGL and Mesh

For advanced rendering needs, LibGDX exposes a thin abstraction over OpenGL ES:

| Class            | Responsibility                         |
|------------------|--------------------------------------|
| `GL20`, `GL30`   | Provide the OpenGL ES 2.0 and 3.0 API calls |
| `Mesh`           | Manages vertex buffers, attributes, and index data |
| `ShaderProgram`  | Compiles and manages GLSL shader programs |
| `VertexBufferObject` | Handles GPU vertex buffer objects, including static and dynamic buffers |
| `IndexBufferObject`  | Handles GPU index buffers |
| `FrameBuffer`    | Manages off-screen rendering target textures |

These classes provide fine-grained GPU control for performance, custom shaders, and geometry. They handle managed resources ensuring automatic reloads on context loss (common on mobile platforms).

For extensive details, see [Low-Level OpenGL and Mesh](#3.6).

Sources: [gdx/src/com/badlogic/gdx/Graphics.java:126-169](), [gdx/src/com/badlogic/gdx/graphics/Texture.java:186-192]()

---

## Performance Considerations

To achieve optimal graphics performance with LibGDX:

1. **Minimize State Changes:** Group draw calls by textures, shaders, and render states to reduce costly state changes.
2. **Use Texture Atlases:** Combine many small images into large texture atlases to avoid frequent texture binds.
3. **Batch Rendering Calls:** Use `SpriteBatch` and `ModelBatch` to submit large numbers of sprites or models in single draw calls.
4. **Continuous vs. Non-Continuous Rendering:** Control rendering frequency using `setContinuousRendering(false)` when suitable to save battery on mobile devices.
5. **Managed Resources:** Use LibGDX’s managed resources infrastructure to automatically reload textures, shaders, and meshes after OpenGL context loss.
6. **Mipmaps and Filtering:** Employ mipmaps and appropriate filtering modes to improve visual quality and performance.

Sources: [gdx/src/com/badlogic/gdx/graphics/Texture.java:35-47](), [gdx/src/com/badlogic/gdx/Graphics.java:42-44]()

---

This page serves as a centralized high-level overview with pointers to detailed child pages which cover specific topics and subsystems in depth. For further exploration, please visit the following child pages:

- [2D Rendering with SpriteBatch](#3.1)
- [Text Rendering](#3.2)
- [Textures and Pixmaps](#3.3)
- [Cameras and Viewports](#3.4)
- [3D Rendering](#3.5)
- [Low-Level OpenGL and Mesh](#3.6)

---

# Page: 2D Rendering with SpriteBatch

# 2D Rendering with SpriteBatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/graphics/g2d/Animation.java
- gdx/src/com/badlogic/gdx/graphics/g2d/Batch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/CpuSpriteBatch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonRegion.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonRegionLoader.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSprite.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSpriteBatch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/Sprite.java
- gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/SpriteCache.java
- gdx/src/com/badlogic/gdx/graphics/g2d/TextureAtlas.java
- gdx/src/com/badlogic/gdx/graphics/glutils/ImmediateModeRenderer.java
- gdx/src/com/badlogic/gdx/graphics/glutils/ImmediateModeRenderer20.java
- gdx/src/com/badlogic/gdx/graphics/glutils/ShapeRenderer.java
- gdx/src/com/badlogic/gdx/math/EarClippingTriangulator.java
- tests/gdx-tests-android/assets/data/animation.png
- tests/gdx-tests-android/assets/data/bobargb8888-32x32.png
- tests/gdx-tests-android/assets/data/bobrgb888-32x32.png
- tests/gdx-tests-android/assets/data/pack1.png
- tests/gdx-tests/src/com/badlogic/gdx/tests/AnimationTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/BlitTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ComplexActionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/CpuSpriteBatchTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/EarClippingTriangulatorTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/IndexBufferObjectShaderTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MipMapTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PolygonRegionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PolygonSpriteTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ProjectiveTextureTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ShaderMultitextureTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ShapeRendererAlphaTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ShapeRendererTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SimpleAnimationTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteBatchPerformanceTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteBatchRotationTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteBatchShaderTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteBatchTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TextureAtlasTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Vector2dTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles2/HelloTriangle.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles2/MipMap2D.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles2/Shapes.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles2/SimpleVertexShader.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gwt/GwtInputTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/superkoalio/SuperKoalio.java

</details>



SpriteBatch is the primary class for efficient 2D rendering in LibGDX. It provides a mechanism to batch multiple draw calls together, reducing GPU state changes and significantly improving rendering performance. This page explains how SpriteBatch works and how to use it effectively for 2D graphics rendering.

## Core Concepts

### Batching Process

`SpriteBatch` works by collecting multiple sprite draw commands and processing them together in batches, minimizing the number of draw calls to the GPU. It uses a `Mesh` internally to store vertex data (position, color, and texture coordinates) [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:50-52](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:187-212](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:965-996](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1123-1129]().

```mermaid
graph TD
    A["SpriteBatch.begin()"] --> B["Set up rendering state & shader"]
    B --> C["Multiple SpriteBatch.draw() calls"]
    C --> D["Add vertices to float[] buffer"]
    D --> E{"Is batch full or texture changed?"}
    E -->|"Yes"| F["SpriteBatch.flush()"]
    F --> G["Upload mesh to GPU & glDrawElements"]
    G --> C
    E -->|"No"| C
    C --> H["SpriteBatch.end()"]
    H --> I["Final flush() if needed"]
    I --> J["Clean up rendering state"]
```

The batch buffers vertex attributes for sprites, including 4 vertices per sprite, each with positional data, packed color, and texture coordinates. When the batch is full or the texture changes, the batch is flushed to the GPU.

### Texture Management

SpriteBatch renders textured quads. It tracks the current texture being drawn (`lastTexture`) and automatically flushes the batch when switching textures to maintain efficient rendering [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:54-55](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1089-1111](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1129]().

```mermaid
graph LR
    A["Game Code"] --> B["draw(texture1, ...)"]
    B --> C["Add sprite vertices to buffer"]
    C --> D["draw(texture2, ...)"]
    D --> E{"texture2 == lastTexture?"}
    E -->|"No"| F["switchTexture(texture2)"]
    F --> G["flush() current batch"]
    G --> H["Set new lastTexture"]
    E -->|"Yes"| I["Add to current vertices buffer"]
```

When a texture switch is detected, `SpriteBatch` calls `flush()` to render the accumulated sprites and then continues with the new texture. This behavior ensures that all sprites using the same texture are drawn together to minimize expensive texture binds.

### Transformation Matrices

SpriteBatch uses two main matrices to transform sprites:

- **projectionMatrix**: Defines the 2D orthographic projection, typically set to match the screen size or camera combined matrix.

- **transformMatrix**: Additional transformations like scaling, rotation, or translation applied to all draws.

These matrices are combined into the uniform `u_projTrans` passed to the shader for vertex transformation [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:59-61](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1054-1087]().

```java
batch.setProjectionMatrix(camera.combined);
batch.setTransformMatrix(myMatrix);
```

## Basic Usage

### Initialization and Setup

Creating a `SpriteBatch` involves specifying the maximum number of sprites it can hold in a single batch (max 8191). The default is 1000 sprites [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:87-150]().

```java
// Default constructor uses 1000 sprites
SpriteBatch batch = new SpriteBatch(); 

// Custom size (e.g., 2000 sprites)
SpriteBatch batch = new SpriteBatch(2000);
```

Internally, a `Mesh` is created with vertex attributes for `Position`, `ColorPacked`, and `TextureCoordinates` [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:117-120]().

Indices for triangles are pre-calculated (6 indices per sprite) to render quads using two triangles.

### Drawing Methods

`SpriteBatch` provides multiple overloaded `draw()` methods for various 2D drawing needs:

| Class   | Method Example                                                                                          | Description                                   |
|---------|-------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| SpriteBatch | `draw(Texture texture, float x, float y)`                                                      | Draw texture at coordinates                    |
| SpriteBatch | `draw(TextureRegion region, float x, float y, float width, float height)`                        | Draw region with explicit size                 |
| SpriteBatch | `draw(Texture texture, float x, float y, float originX, float originY, float width, float height, float scaleX, float scaleY, float rotation, int srcX, int srcY, int srcWidth, int srcHeight, boolean flipX, boolean flipY)` | Advanced draw with transformations and flip flags |
| Sprite      | `sprite.draw(Batch batch)`                                                                         | Draw sprite using its internal position, scale, rotation, and color state |

Example from `Sprite` class (delegates actual GPU drawing to the batch):

```java
public void draw(Batch batch) {
  batch.draw(texture, x, y, originX, originY, width, height, scaleX, scaleY, rotation, (int)regionX, (int)regionY, regionWidth, regionHeight, flipX, flipY);
}
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:519-963](), [gdx/src/com/badlogic/gdx/graphics/g2d/Sprite.java:584-595]()

## Animation and Atlases

### TextureAtlas

`TextureAtlas` manages packed texture regions loaded from TexturePacker data files. It organizes multiple texture pages and their corresponding regions (subtextures). `TextureAtlas` acts as a resource loader and manager for sprites and animations [gdx/src/com/badlogic/gdx/graphics/g2d/TextureAtlas.java:39-79]().

Key responsibilities:

- Loading page textures with proper filtering and wrapping.

- Creating `AtlasRegion` instances representing subimages.

- Lookup regions by name or index.

- Creating sprites based on atlas regions for easy drawing.

Diagram of data flow using TextureAtlas for rendering:

```mermaid
graph TD
    TA["TextureAtlas(packFile)"] --> TAD["TextureAtlasData"]
    TAD --> TP["Load Texture Pages (Texture objects)"]
    TAD --> AR["Create AtlasRegions (sub-textures)"]
    AR --> FR["findRegion(name)"]
    FR --> SB["SpriteBatch.draw(region, ...)"]
```

This allows efficient texture management and animation frame grouping through indexed regions.

### Animation

The `Animation` class stores a sequence of key frames (typically `TextureRegion` objects) defining an animated sequence [gdx/src/com/badlogic/gdx/graphics/g2d/Animation.java:26-158]().

Core features:

- Frame duration: Time between frames.

- Play modes: `NORMAL`, `REVERSED`, `LOOP`, `LOOP_PINGPONG`, `LOOP_RANDOM` [gdx/src/com/badlogic/gdx/graphics/g2d/Animation.java:38-40]().

- Returns the correct frame according to elapsed `stateTime` and the current play mode [gdx/src/com/badlogic/gdx/graphics/g2d/Animation.java:114-117]().

Use case:

```java
TextureRegion currentFrame = animation.getKeyFrame(stateTime, looping);
batch.draw(currentFrame, x, y);
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/Animation.java:38-158]()

## Advanced Rendering Features

### Polygon Rendering

`PolygonSpriteBatch` extends the batching concept to render polygons (not just quads), allowing rendering of arbitrary textured polygons. It uses indexed drawing with triangles, enabling more complex shapes [gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSpriteBatch.java:34-58]().

To prepare polygons, developers typically use the `EarClippingTriangulator` class, which takes polygon vertices and produces triangle indices fitting GPU rendering [com/badlogic/gdx/math/EarClippingTriangulator.java:23-41](), [com/badlogic/gdx/math/EarClippingTriangulator.java:67-97]().

```mermaid
graph TD
    PolyVertices["Polygon Vertices"] --> EarClipping["EarClippingTriangulator"]
    EarClipping --> Triangles["Triangle Indices"]
    Triangles & PolyVertices --> PolygonSpriteBatch.draw()
```

This enables using non-rectangle sprites with textures and arbitrary shapes.

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSpriteBatch.java:124-148](), [com/badlogic/gdx/math/EarClippingTriangulator.java:67-97]()

### Sprite Caching

`SpriteCache` provides a mechanism to store static sprite geometry in GPU memory, optimizing rendering for static scenes or backgrounds. Unlike `SpriteBatch`, it stores vertex data once and reuses it, avoiding repeated CPU-GPU transfers [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteCache.java:41-68]().

Key workflow:

1. Call `beginCache()` to start defining static geometry.

2. Call `add()` or `add(int x, int y, TextureRegion region)` methods to cache sprite data.

3. Call `endCache()` to finalize and get an ID representing the cached geometry.

4. Use `draw(cacheID)` in the rendering loop to render cached sprites efficiently.

```mermaid
graph TD
    BeginCache["SpriteCache.beginCache()"] --> AddSprites["Add sprites to cache"]
    AddSprites --> EndCache["SpriteCache.endCache() -> returns cacheID"]
    RenderLoop["Rendering Loop"] --> DrawCache["SpriteCache.draw(cacheID)"]
```

Matrix management and shaders are also supported similarly to `SpriteBatch`.

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteCache.java:41-68]()

### Shape Rendering (Lines, Points, Polygons)

For immediate-mode polygon rendering (lines, points, filled shapes), `ShapeRenderer` is provided [gdx/src/com/badlogic/gdx/graphics/glutils/ShapeRenderer.java:29-93]().

Features:

- Supports shape types: `Point`, `Line`, `Filled`.

- Uses projection and transform matrices similar to SpriteBatch.

- Allows flexible transformation with translation, rotation, scaling applied via matrix operations.

Example usage:

```java
shapeRenderer.begin(ShapeRenderer.ShapeType.Filled);
shapeRenderer.setColor(Color.RED);
shapeRenderer.rect(x, y, width, height);
shapeRenderer.end();
```

Internally, it leverages an `ImmediateModeRenderer` to send vertex data per frame [gdx/src/com/badlogic/gdx/graphics/glutils/ShapeRenderer.java:95-99]().

Sources: [gdx/src/com/badlogic/gdx/graphics/glutils/ShapeRenderer.java:35-68](), [gdx/src/com/badlogic/gdx/graphics/glutils/ShapeRenderer.java:81-93]()

## Performance Considerations

### Minimizing Batch Flushes

Flushing is necessary whenever:

1. **Texture Changes**: Switching textures forces a flush to maintain batching rules [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1089-1094]()

2. **Buffer Overflows**: The vertex buffer reaches capacity and must be flushed [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1123-1126]()

3. **State Changes**: Changing shader or blend mode triggers flushing [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1028-1033]()

Optimizing your rendering workload to draw sprites grouped by texture and minimize state changes improves performance.

### Transformation Matrix Usage

Applying transformations using `projectionMatrix` and `transformMatrix` avoids manually computing vertex positions for translation, scaling, and rotation. They feed into the shader’s uniform `u_projTrans`, enabling a clean vertex transformation stage [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:1054-1087]().

Example:

```java
batch.setProjectionMatrix(camera.combined);
batch.setTransformMatrix(new Matrix4().translate(10, 20, 0));
batch.begin();
batch.draw(texture, x, y);
batch.end();
```

## Integration with Scene2D

`SpriteBatch` is the underlying rendering engine for the Scene2D UI framework. `Actors` and `Drawables`, such as `SpriteDrawable` or `NinePatchDrawable`, use `SpriteBatch` to render textured elements efficiently [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/SpriteDrawable.java:42-53](), [gdx/src/com/badlogic/gdx/graphics/g2d/NinePatch.java:353-388]().

NinePatch drawable textures enable scalable UI components that maintain corner details while stretching edges.

---

# Summary Diagram: Rendering Pipeline and Key Classes

```mermaid
graph TD
    GameCode["Game Code"] -->|uses| SB[SpriteBatch]
    SB --> Mesh[Mesh (vertex & index buffers)]
    SB --> Shader[ShaderProgram (vertex + fragment shader)]
    SB --> Texture[Texture / TextureRegion / AtlasRegion]
    TextureAtlas --> AtlasRegion["AtlasRegion (sub-texture)"]
    AtlasRegion --> Sprite["Sprite (geometry + region)"]
    Animation --> TextureRegion["TextureRegion[] (frames)"]
    Animation -->|frame| TextureRegion
    Sprite -->|draw(Batch)| SB
    SB -->|flush| GPU["GPU Rendering"]
```

---

# Summary Diagram: Sprite Caching vs Immediate Draw

```mermaid
flowchart LR
    subgraph ImmediateModeDrawing
        GM[Game Code] --> SBDraw[SpriteBatch.draw()]
        SBDraw --> VertexBuffer[CPU-side vertex buffer]
        VertexBuffer --> GPUFlush[Flush to GPU]
    end

    subgraph CachedDrawing
        GM --> SC[SpriteCache.beginCache()]
        SC --> AddSprites[Add cached sprites]
        AddSprites --> SCEnd[SpriteCache.endCache() returns cacheID]
        GM -->|render| SCDraw[SpriteCache.draw(cacheID)]
        SCDraw --> GPU["GPU rendering from cached GPU memory"]
    end
```

## References

- `SpriteBatch.java` lines 38–150, 187–212, 965–996, 1123–1153  
- `Sprite.java` lines 34–595  
- `TextureAtlas.java` lines 39–140  
- `Animation.java` lines 26–158  
- `PolygonSpriteBatch.java` lines 34–148  
- `EarClippingTriangulator.java` lines 23–97  
- `SpriteCache.java` lines 41–68  
- `ShapeRenderer.java` lines 29–93, 95–99  
- `Batch.java` lines 17–146  
- `SpriteDrawable.java` (Scene2D integration)  
- `NinePatch.java` (UI scaling drawable)

Sources:  
[gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:38-150,187-212,965-996,1123-1129](),  
[gdx/src/com/badlogic/gdx/graphics/g2d/Sprite.java:34-595](),  
[gdx/src/com/badlogic/gdx/graphics/g2d/TextureAtlas.java:39-140](),  
[gdx/src/com/badlogic/gdx/graphics/g2d/Animation.java:26-158](),  
[gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSpriteBatch.java:34-148](),  
[com/badlogic/gdx/math/EarClippingTriangulator.java:23-97](),  
[gdx/src/com/badlogic/gdx/graphics/g2d/SpriteCache.java:41-68](),  
[gdx/src/com/badlogic/gdx/graphics/glutils/ShapeRenderer.java:29-93,95-99](),  
[gdx/src/com/badlogic/gdx/graphics/g2d/Batch.java:17-146]()

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeType.java
- extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeTypeFontGenerator.java
- gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java
- gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFontCache.java
- gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPackerIO.java
- tests/gdx-tests-android/assets/data/textfield.9.png
- tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontAlignmentTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontDistanceFieldTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontFlipTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PixelsPerInchTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PixmapPackerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypeAtlasTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypePackTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypeTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/InternationalFontsTest.java

</details>



Text rendering in LibGDX is managed by a comprehensive bitmap font system that efficiently displays text in 2D scenes, games, and applications. This page details the core text rendering classes—`BitmapFont`, `GlyphLayout`, `BitmapFontCache`—and the FreeType extension enabling dynamic font generation from TrueType or OpenType fonts.

## Overview

LibGDX uses bitmap fonts to render text by storing pre-rendered glyphs (characters) in textures. This approach allows for fast rendering, supports text wrapping, multi-line and aligned text, markup for color/styling, multi-page fonts, and resource-efficient caching. The system integrates tightly with `SpriteBatch` for batched rendering.

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        A["Text Content"]
        B["Layout and Wrapping"]
        C["Caching Geometry"]
        D["Rendering"]
    end

    subgraph "Code_Entity_Space"
        BF["BitmapFont"]
        GL["GlyphLayout"]
        BFC["BitmapFontCache"]
        SB["SpriteBatch"]
    end

    A --> BF["BitmapFont"]
    BF --> GL["GlyphLayout"]
    GL --> BFC["BitmapFontCache"]
    BFC --> SB["SpriteBatch"]
    BF --> SB["Direct Drawing"]

    style A fill:none,stroke-dasharray: 5 5
    style B fill:none,stroke-dasharray: 5 5
    style C fill:none,stroke-dasharray: 5 5
    style D fill:none,stroke-dasharray: 5 5
```

| Component         | Role                                                     |
|-------------------|----------------------------------------------------------|
| `BitmapFont`      | Loads font data, holds glyphs and texture regions, renders text |
| `GlyphLayout`     | Computes glyph positioning for layout, wrapping, alignment |
| `BitmapFontCache` | Caches glyph vertex data for efficient repeated rendering  |
| `SpriteBatch`     | Renders batched vertex data to the screen                  |

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java:44-56](), [gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java:33-80](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFontCache.java:31-82]()

---

## BitmapFont: Loading and Rendering Bitmap Fonts

`BitmapFont` is the core class that loads font data and glyph images, and draws text using a `SpriteBatch`.

- **Font Data & Texture Regions**  
  Internally, `BitmapFont` contains:
  - `BitmapFontData` describing the font metrics, glyph info, kerning, etc.
  - One or more `TextureRegion`s that hold the glyph images (often slices from atlas textures).
  - Glyphs are arranged in pages (one per texture).

- **Construction**:  
  Common ways to create a font include:
  - Default font (built-in Liberation Sans 15pt): `new BitmapFont()`
  - Loading from `.fnt` font file (AngelCode BMFont format):  
    `new BitmapFont(Gdx.files.internal("font.fnt"))`
  - Loading from font file plus a specific `TextureRegion`  
  - Using the `flip` parameter to invert glyphs vertically for OpenGL coordinate systems

- **Key fields and methods**:
  - `data` — Font metric and glyph data
  - `regions` — Texture pages storing glyph images
  - `draw(Batch, CharSequence, float x, float y)` — Draws text immediately
  - `newFontCache()` — Returns a `BitmapFontCache` for caching geometry

- **Rendering**:  
  Text can be rendered immediately via `draw()` or through cached geometry via `BitmapFontCache`.

```java
BitmapFont font = new BitmapFont(Gdx.files.internal("myfont.fnt"));
font.draw(batch, "Hello LibGDX", x, y);
```

- **Advanced usage**:  
  Supports wrapped text, alignment, markup color, partial draws, and more.

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java:57-133](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java:190-235](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java:237-352]()

---

## GlyphLayout: Text Measurement and Layout

`GlyphLayout` is responsible for parsing, wrapping, and positioning glyphs in the text string. It produces runs of glyphs that can be rendered and queried for size.

- **Composition**:  
  - `runs`: Array of `GlyphRun`, each representing a line of glyphs with positions.
  - `colors`: Color information encoded per glyph index.
  - `width`, `height`: Overall dimensions of laid out text.
  - `glyphCount`: Number of glyphs laid out.

- **Layout operations**:  
  - `setText(BitmapFont font, CharSequence str)` — Lays out text with no wrapping.
  - Overloads support wrapping at target width, truncation, alignment (left, center, right), and justification.

- **Color Markup**:  
  Supports inline color tags if `BitmapFontData.markupEnabled` is true, parsing `[RED]`, `[BLUE]`, hex colors `[ #RRGGBB ]`, and revert `[]`.

```java
GlyphLayout layout = new GlyphLayout();
layout.setText(font, "Colored [RED]text[]");
float width = layout.width;
float height = layout.height;
```

- **GlyphRun** holds the glyphs and their relative X/Y advances and position per line, enabling efficient rendering.

```mermaid
classDiagram
    class GlyphLayout {
        +Array~GlyphRun~ runs
        +IntArray colors
        +float width
        +float height
        +int glyphCount
        +setText(...)
    }
    class GlyphRun {
        +Array~Glyph~ glyphs
        +FloatArray xAdvances
        +float x
        +float y
        +float width
    }
    GlyphLayout --> GlyphRun : contains
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java:33-107](), [gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java:450-495]()

---

## BitmapFontCache: Efficient Static Text Rendering

`BitmapFontCache` caches vertex data for the glyphs of static text so it can be efficiently rendered many times without recalculating glyph positions or geometry.

- **Creation**:  
  Created from a `BitmapFont` instance:
  ```java
  BitmapFontCache cache = font.newFontCache();
  ```

- **Usage**:
  - Set text once with `cache.setText(...)` to cache geometry.
  - Render with `cache.draw(batch)`.
  - Move text cheaply with `cache.setPosition(x, y)` or `translate(dx, dy)` without recalculating.
  - Change tint or alpha with `tint()`, `setColors()`, or `setAlphas()`.

- **Page management**:  
  Supports multi-page fonts by maintaining vertex arrays per page (`pageVertices`), handling atlas pages transparently.

- **Text recoloring**:  
  Can recolor cached text efficiently by modulating vertex color attributes.

```java
cache.setText("Hello World", x, y);
cache.setColors(Color.RED);
cache.draw(batch);
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFontCache.java:36-113](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFontCache.java:173-190]()

---

## Markup and Styling

If enabled, color markup tags in the text string are parsed and applied during layout and rendering:

- Bracket notation `[COLOR_NAME]` and `[ #HEXCODE ]`
- Close tag `[]` to revert
- This only affects glyph colors, not font or background.

Example markup:

```java
font.getData().markupEnabled = true;
font.draw(batch, "[RED]Red [BLUE]Blue[] Normal", x, y);
```

Supported color names map to `Colors` entries.

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java:450-498](), [gdx/src/com/badlogic/gdx/graphics/Colors.java:30-31]()

---

## BitmapFont Internals: Glyph Structure and Multi-Page Fonts

- Glyphs are represented by the nested `BitmapFont.Glyph` class, encapsulating:
  - Character code (`id`)
  - Texture coordinates for glyph image
  - Glyph offsets (`xoffset`, `yoffset`)
  - Advance X for positioning next glyph
  - Kerning info with other glyphs

- Fonts can be made of multiple texture pages for large character sets:
  - `BitmapFont.regions` holds these texture pages.
  - Each glyph knows the page index it resides on.

```mermaid
flowchart TD
    BF["BitmapFont"] --> BFD["BitmapFontData"]
    BF --> TR["TextureRegion(s)"]
    BFD --> GlyphPages["Glyph[][] pages"]
    GlyphPages --> Glyphs["Individual Glyphs"]
    Glyphs --> GlyphProps["Properties (offsets, UV, advance, kerning)"]
    TR --> Textures["Font Texture(s)"]
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java:392-423](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java:262-277]()

---

## FreeType Extension: Dynamic Font Generation

LibGDX provides the `gdx-freetype` extension for generating `BitmapFont` instances from arbitrary TrueType/OpenType fonts at runtime.

```mermaid
flowchart TD
    FTFile["Font File (e.g. .ttf)"] --> FTGen["FreeTypeFontGenerator"]
    FTGen -- "generateFont(FreeTypeFontParameter)" --> BF["BitmapFont"]
    BF --> BFD["BitmapFontData"]
    BF --> TR["TextureRegion(s)"]

    subgraph "gdx-freetype extension"
        FTGen
    end
```

- **FreeTypeFontGenerator**:  
  - Initialized with a font file handle.
  - Generates fonts according to parameters like size, border, shadow, character set.
  - Produces font textures dynamically packed with `PixmapPacker`.

- **FreeTypeFontParameter**:  
  Controls font generation settings:
  - Size in pixels
  - Border width/color
  - Shadow offset/color
  - Characters included
  - Texture filters & mipmaps
  - Incremental glyph generation
  - Flip (y-axis flip)
  - Hinting method
  - Custom `PixmapPacker` for texture packing

Example usage:

```java
FreeTypeFontGenerator generator = new FreeTypeFontGenerator(Gdx.files.internal("myfont.ttf"));
FreeTypeFontParameter parameter = new FreeTypeFontParameter();
parameter.size = 24;
parameter.color = Color.WHITE;
parameter.borderWidth = 1f;
parameter.borderColor = Color.BLACK;
parameter.shadowOffsetX = 2;
parameter.shadowOffsetY = 2;
parameter.shadowColor = new Color(0, 0, 0, 0.75f);
parameter.characters = FreeTypeFontGenerator.DEFAULT_CHARS;
parameter.flip = true;
parameter.genMipMaps = true;

BitmapFont font = generator.generateFont(parameter);
generator.dispose();
```

- **PixmapPacker integration**:  
  Used to optimally pack glyph pixmaps into texture atlases, supporting padding and border duplication.

```mermaid
graph TD
    FreeTypeFontGenerator -->|generate font bitmap pages| PixmapPacker
    PixmapPacker -->|arranges glyph pixmaps| TextureAtlas
    TextureAtlas --> BitmapFontData["BitmapFontData with regions"]
    BitmapFontData --> BitmapFont
```

Sources: [extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeTypeFontGenerator.java:52-180](), [extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeTypeFontGenerator.java:150-250](), [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:99-145]()

### FreeType Low-Level API

- `FreeType` class provides Java bindings to the native FreeType library, exposing:
  - Library creation/destruction
  - Loading font faces from file or memory
  - Accessing glyph slots & metrics
  - Creating and managing stroker outlines

This is generally used internally by the font generator but can be used for advanced font processing.

Sources: [extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeType.java:15-270]()

---

## Text Rendering Flow Summary

```mermaid
flowchart LR
    input["Input Text"] --> parse["Parse Text & Markup (GlyphLayout)"]
    parse --> select["Select Glyphs from BitmapFontData"]
    select --> position["Position Glyphs with layout"]
    position --> vertices["Generate Vertex Data (BitmapFontCache)"]
    vertices --> render["Render via SpriteBatch"]
```

- Text input is parsed by `GlyphLayout`, which outputs runs of glyphs with positions.
- `BitmapFontCache` creates vertex arrays from glyph runs, providing cached geometry.
- Rendering is performed by drawing cached vertices using `SpriteBatch`, minimizing overhead.

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java:130-270](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFontCache.java:160-250]()

---

## Common Usage Patterns

- **Quick rendering of dynamic text**:

```java
BitmapFont font = new BitmapFont();
font.draw(batch, "Hello World!", 100, 200);
```

- **Multi-line wrapped and aligned text**:

```java
font.draw(batch, "Long text...", x, y, width, Align.center, true);
```

- **Caching static texts**:

```java
BitmapFontCache cache = font.newFontCache();
cache.setText("Static label", 50, 100);
cache.draw(batch);
```

- **Enabling color markup**:

```java
font.getData().markupEnabled = true;
font.draw(batch, "[RED]Warning[]: Low Health!", x, y);
```

- **Dynamic font generation with FreeType**:

```java
FreeTypeFontGenerator gen = new FreeTypeFontGenerator(Gdx.files.internal("font.ttf"));
FreeTypeFontParameter param = new FreeTypeFontParameter();
param.size = 18;
BitmapFont dynamicFont = gen.generateFont(param);
gen.dispose();
```

- **Dispose fonts when no longer needed to free GPU resources**:

```java
font.dispose();
```

Sources: [tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontTest.java:40-130](), [tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypeTest.java:30-79]()

---

This detailed system enables high-performance, flexible, and styled text rendering in LibGDX across all supported platforms. The inclusion of the FreeType extension offers potent dynamic text capabilities beyond pre-generated bitmap fonts.

---

# Page: Textures and Pixmaps

# Textures and Pixmaps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGL20.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGL30.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGL30Debug.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/graphics/Pixmap.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/util/regex/Matcher.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/util/regex/Pattern.java
- backends/gdx-backends-gwt/src/com/google/gwt/webgl/client/WebGL2RenderingContext.java
- backends/gdx-backends-gwt/src/com/google/gwt/webgl/client/WebGLQuery.java
- backends/gdx-backends-gwt/src/com/google/gwt/webgl/client/WebGLSampler.java
- backends/gdx-backends-gwt/src/com/google/gwt/webgl/client/WebGLTransformFeedback.java
- backends/gdx-backends-gwt/src/com/google/gwt/webgl/client/WebGLVertexArrayObject.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/org/jbox2d/collision/ManifoldPoint.java
- gdx/jni/gdx2d/gdx2d.c
- gdx/jni/gdx2d/gdx2d.h
- gdx/src/com/badlogic/gdx/graphics/Cubemap.java
- gdx/src/com/badlogic/gdx/graphics/GLTexture.java
- gdx/src/com/badlogic/gdx/graphics/Pixmap.java
- gdx/src/com/badlogic/gdx/graphics/PixmapIO.java
- gdx/src/com/badlogic/gdx/graphics/Texture.java
- gdx/src/com/badlogic/gdx/graphics/TextureData.java
- gdx/src/com/badlogic/gdx/graphics/g2d/Gdx2DPixmap.java
- gdx/src/com/badlogic/gdx/graphics/g2d/TextureRegion.java
- gdx/src/com/badlogic/gdx/graphics/glutils/ETC1TextureData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/FileTextureData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/FloatFrameBuffer.java
- gdx/src/com/badlogic/gdx/graphics/glutils/FloatTextureData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/FrameBuffer.java
- gdx/src/com/badlogic/gdx/graphics/glutils/FrameBufferCubemap.java
- gdx/src/com/badlogic/gdx/graphics/glutils/GLFrameBuffer.java
- gdx/src/com/badlogic/gdx/graphics/glutils/GLVersion.java
- gdx/src/com/badlogic/gdx/graphics/glutils/MipMapGenerator.java
- gdx/src/com/badlogic/gdx/graphics/glutils/PixmapTextureData.java
- tests/gdx-tests-android/assets/data/shaders/shape-renderer-mrt-frag.glsl
- tests/gdx-tests-android/assets/data/shaders/shape-renderer-mrt-vert.glsl
- tests/gdx-tests/src/com/badlogic/gdx/tests/Gdx2DTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PngTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/AnisotropyTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/FrameBufferCubemapTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles2/GlTexImage2D.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles3/GL30FrameBufferMultisampleMRTTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles3/GL30FrameBufferMultisampleTest.java

</details>



This page covers the core graphics components in LibGDX responsible for handling image data both on the CPU and the GPU. It details the `Texture` and `GLTexture` classes and their management, various `TextureData` implementations, CPU-side `Pixmap` for image manipulation, texture atlases, mipmap generation, and framebuffer objects (FBOs).

---

## Pixmaps: CPU-Side Image Manipulation

A `Pixmap` represents an image loaded or created in native memory and provides pixel-level access and manipulation before sending image data to the GPU for rendering. It serves as the CPU-side counterpart to GPU `Texture`s.

### Characteristics and Usage

- **Native Memory Storage**: Pixmap pixel data resides in native heap memory and must be explicitly disposed by calling `dispose()` to avoid memory leaks [com/badlogic/gdx/graphics/Pixmap.java:40-41]().

- **Coordinate System**: Pixel coordinates have the origin `(0,0)` at the top-left corner. The x-axis increases to the right, and the y-axis increases downward [com/badlogic/gdx/graphics/Pixmap.java:33]().

- **Pixel Formats**: Supports multiple pixel formats such as `Alpha`, `RGB565`, `RGBA4444`, `RGB888`, and `RGBA8888`. The formats are mapped internally to native formats via `Gdx2DPixmap`, the JNI-backed implementation [com/badlogic/gdx/graphics/Pixmap.java:47-78](), [com/badlogic/gdx/graphics/g2d/Gdx2DPixmap.java:29-74]().

- **Underlying Implementation**: Internally, `Pixmap` uses `Gdx2DPixmap`, which is a JNI wrapper over the native `gdx2d` C implementation that leverages the popular `stb_image` library for decoding image data and provides efficient pixel operations [com/badlogic/gdx/graphics/g2d/Gdx2DPixmap.java:29-175](), [gdx/jni/gdx2d/gdx2d.c:14-185]().

- **Image Loading**: Pixmap can be created from image bytes (PNG, JPEG, BMP), files, or framebuffer data, with optional format conversion on load [com/badlogic/gdx/graphics/Pixmap.java:112-180]().

### Drawing and Blending

Pixmap supports a variety of drawing primitives such as lines, rectangles, circles, and pixmap blitting with scaling [com/badlogic/gdx/graphics/Pixmap.java:185-214](). Blending operation modes are controllable by `Blending` enum with the default being `SourceOver` (alpha blending) [com/badlogic/gdx/graphics/Pixmap.java:119](), [com/badlogic/gdx/graphics/Pixmap.java:109]().

### Pixmap Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Java Layer"
        Pixmap["Pixmap (Pixmap.java)"]
        Gdx2DPixmap["Gdx2DPixmap (Gdx2DPixmap.java)"]
    end

    subgraph "Native Layer"
        gdx2dC["gdx2d.c (native)"]
        stb_image["stb_image.h (via gdx2d.c)"]
        PixelData["Pixel Data (native heap)"]
    end

    Pixmap -->|delegates image ops| Gdx2DPixmap
    Gdx2DPixmap -->|native call newPixmap/loadByteBuffer| gdx2dC
    gdx2dC -->|image decoding| stb_image
    stb_image -->|decodes to| PixelData
    gdx2dC -->|allocates| PixelData
    PixelData -->|wrapped by| Gdx2DPixmap
```

**Sources:**  
[com/badlogic/gdx/graphics/Pixmap.java:43-180]()  
[com/badlogic/gdx/graphics/g2d/Gdx2DPixmap.java:29-175]()  
[gdx/jni/gdx2d/gdx2d.c:14-185]()

---

## Textures: GPU-Side Image Data

A `Texture` represents an image stored as an OpenGL texture on the GPU. It handles binding, data uploading, filtering, wrapping, and lifecycle management including context loss recovery.

### Core Classes and Hierarchy

- **GLTexture (Abstract Base)**: Stores the OpenGL texture handle (`glHandle`) and target (`glTarget`, e.g., `GL_TEXTURE_2D`). Manages texture state such as filters and wraps. Provides methods to bind the texture for rendering [com/badlogic/gdx/graphics/GLTexture.java:35-84]().

- **Texture**: Extends `GLTexture`. Can be constructed from various sources: files, pixmaps, texture data implementations. Supports managed textures which reload on context loss automatically [com/badlogic/gdx/graphics/Texture.java:35-195]().

### Texture Management and Data Flow

- **Managed Textures**: LibGDX tracks managed textures per application instance. Managed textures automatically handle OpenGL context loss by regenerating their OpenGL texture objects and re-uploading pixel data via their associated `TextureData` [com/badlogic/gdx/graphics/Texture.java:37-53, 109-179]().

- **Texture Filters and Wraps**: Texture filtering modes are controlled by `TextureFilter` enum (`Nearest`, `Linear`, `MipMap*` variants). Wrapping modes through `TextureWrap` (`ClampToEdge`, `Repeat`, `MirroredRepeat`) impact how textures behave outside their normal [0,1] coordinates [com/badlogic/gdx/graphics/Texture.java:52-106](), [com/badlogic/gdx/graphics/GLTexture.java:93-139]().

- **Uploading Texture Data**: Texture data is abstracted by the `TextureData` interface. The `Texture` class calls `load(TextureData)` to upload pixel data to GPU via OpenGL calls (`glTexImage2D`, `glTexSubImage2D`). The data can come from `PixmapTextureData`, `FileTextureData`, `FloatTextureData`, or custom implementations [com/badlogic/gdx/graphics/Texture.java:155-169](), [com/badlogic/gdx/graphics/GLTexture.java:177-200]().

- **Drawing to Textures**: Unmanaged textures allow drawing pixel data directly from a `Pixmap` into the texture with `draw(Pixmap, x, y)`, causing GPU updates at mipmap level 0 [com/badlogic/gdx/graphics/Texture.java:180-192]().

### Texture Loading Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Code Entities"
        TD["TextureData Interface"]
        T["Texture (Texture.java)"]
        GL["GLTexture (GLTexture.java)"]
        GPU["GPU Memory (OpenGL Texture)"]
    end

    TD -->|"prepare()"| TD
    T -->|"load(TextureData)"| TD
    T -->|"bind()"| GL
    T -->|"uploadImageData()"| GL
    GL -->|"OpenGL glTexImage2D/glTexSubImage2D"| GPU
```

**Sources:**  
[com/badlogic/gdx/graphics/Texture.java:155-169]()  
[com/badlogic/gdx/graphics/GLTexture.java:177-200]()

---

## Texture Atlases

*Note: Texture atlases are covered in detail on other pages, but generally involve combining multiple smaller images into a single larger texture and using `TextureRegion` to define subareas.*

- `TextureRegion` defines rectangular sections of a `Texture` for efficient batching and rendering [com/badlogic/gdx/graphics/g2d/TextureRegion.java:25-230]().

---

## Mipmap Generation and Filtering

Mipmaps improve rendering quality and performance by using pre-scaled smaller versions of the texture when the texture is minified on screen.

### Mipmap Generation

- LibGDX provides the `MipMapGenerator` class which can generate mipmaps either by utilizing GPU hardware support (where available) or manually through software scaling [com/badlogic/gdx/graphics/glutils/MipMapGenerator.java:20-115]().

- **Hardware Generation** uses OpenGL’s `glGenerateMipmap` functions if supported by the current OpenGL version or extension [com/badlogic/gdx/graphics/glutils/MipMapGenerator.java:62-65]().

- **Software Generation** iteratively scales down a `Pixmap` to create each mipmap level and uploads it to the GPU texture manually [com/badlogic/gdx/graphics/glutils/MipMapGenerator.java:81-113]().

### Anisotropic Filtering

- Supported via the anisotropic filter extension, improves texture quality at oblique viewing angles [com/badlogic/gdx/graphics/GLTexture.java:170-190]().

- Set by calling `setAnisotropicFilter(level)`, which adjusts the anisotropic filtering level on the OpenGL texture.

**Sources:**  
[com/badlogic/gdx/graphics/glutils/MipMapGenerator.java:20-115]()  
[com/badlogic/gdx/graphics/GLTexture.java:170-190]()

---

## Framebuffer Objects (FBOs)

Framebuffer Objects allow rendering directly into textures rather than to the default framebuffer (screen). This enables effects like render-to-texture, dynamic textures, offscreen rendering, and shadow maps.

### GLFrameBuffer: Generic Base Class

- Abstracts a GL Framebuffer Object and its attachments (color textures, depth and stencil buffers) [com/badlogic/gdx/graphics/glutils/GLFrameBuffer.java:56-207]().

- Supports Multiple Render Targets (MRT) by allowing several color attachments.

- Manages OpenGL framebuffer handle, renderbuffers, and texture attachments.

- Automatically handles context loss by recreating framebuffer and its attachments.

- Provides interface methods to create textures (`createTexture`), dispose them, and attach them to the FBO (`attachFrameBufferColorTexture`).

### FrameBuffer (2D Texture)

- Derived from `GLFrameBuffer<Texture>`, automatically creates a 2D texture as color attachment and optionally attaches depth/stencil buffers [com/badlogic/gdx/graphics/glutils/FrameBuffer.java:44-108]().

- Provides convenient constructors for specifying size, format, and depth/stencil attachment presence.

- Automatically sets texture filters and wrap modes on attachment textures.

### FrameBufferCubemap

- Specialized framebuffer for rendering into the six faces of a cubemap texture [com/badlogic/gdx/graphics/glutils/FrameBufferCubemap.java:63-168]().

- Provides cycling through cubemap sides for rendering environment maps.

### FrameBuffer Lifecycle

- **Begin**: Bind the framebuffer so subsequent rendering commands target the FBO texture [com/badlogic/gdx/graphics/glutils/GLFrameBuffer.java:249-260]().

- **Render**: Render scene or primitives as usual.

- **End**: Unbind the framebuffer, restoring rendering to the default framebuffer (screen) [com/badlogic/gdx/graphics/glutils/GLFrameBuffer.java:271-279]().

### FrameBuffer Object Diagram

```mermaid
flowchart TD
    App["Application"]
    GLFB["GLFrameBuffer<T>"]
    GL["OpenGL Context (GL20/GL30)"]
    Tex["Texture (or Cubemap)"]
    RB["Renderbuffer (Depth/Stencil)"]
    GPUFB["OpenGL Framebuffer Object"]
    GPUTexture["OpenGL Texture Memory"]

    App -->|creates| GLFB
    GLFB -->|creates| Tex
    GLFB -->|creates| RB
    GLFB -->|creates| GPUFB
    GPUFB -->|attached to| Tex
    GPUFB -->|attached to| RB
    Tex -->|bind and upload| GPUTexture
    GLFB -->|bind()/unbind()| GL
```

**Sources:**  
[com/badlogic/gdx/graphics/glutils/GLFrameBuffer.java:56-207]()  
[com/badlogic/gdx/graphics/glutils/FrameBuffer.java:44-108]()  
[com/badlogic/gdx/graphics/glutils/FrameBufferCubemap.java:63-168]()

---

## Cubemaps and TextureData Implementation

- `Cubemap` textures consist of six 2D textures representing faces of a cube [com/badlogic/gdx/graphics/Cubemap.java:36-84]().

- Uses `FacedCubemapData` for managing six separate `TextureData` instances (one per face) [com/badlogic/gdx/graphics/Cubemap.java:140-170]().

- Allows rendering to a cubemap via `FrameBufferCubemap`, which cycles through faces [com/badlogic/gdx/graphics/glutils/FrameBufferCubemap.java:145-155]().

---

# Summary Mermaid Diagram: Natural Language to Code Entities Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        Pixmaps["Pixmap (CPU-side Image)"]
        Textures["Texture (GPU Image)"]
        Mipmaps["Mipmaps (Texture Filtering)"]
        FBOs["Framebuffer Objects (Render-to-Texture)"]
        CubemapConcept["Cubemap (6-Sided Textures)"]
    end

    subgraph "Code Entities"
        PixmapClass["Pixmap (Pixmap.java)"]
        Gdx2DPixMap["Gdx2DPixmap (Gdx2DPixmap.java)"]
        TextureClass["Texture (Texture.java)"]
        GLTextureClass["GLTexture (GLTexture.java)"]
        TextureDataInterface["TextureData"]
        MipMapGeneratorClass["MipMapGenerator (glutils/MipMapGenerator.java)"]
        GLFrameBufferClass["GLFrameBuffer<T> (glutils/GLFrameBuffer.java)"]
        FrameBuffer2DClass["FrameBuffer (glutils/FrameBuffer.java)"]
        FrameBufferCubeClass["FrameBufferCubemap (glutils/FrameBufferCubemap.java)"]
        CubemapClass["Cubemap (Cubemap.java)"]
    end

    Pixmaps --> PixmapClass
    PixmapClass --> Gdx2DPixMap
    Gdx2DPixMap --> "Native gdx2d.c"

    Textures --> TextureClass
    TextureClass --> GLTextureClass
    TextureClass --> TextureDataInterface
    TextureClass --> MipMapGeneratorClass

    FBOs --> GLFrameBufferClass
    GLFrameBufferClass --> FrameBuffer2DClass
    GLFrameBufferClass --> FrameBufferCubeClass
    FrameBufferCubeClass --> CubemapClass
```

---

# Additional Notes

- Drawing directly onto managed textures is not allowed because their contents are reloaded automatically and overwritten from stored `TextureData` on context loss [com/badlogic/gdx/graphics/Texture.java:180-188]().

- The Pixmap implementation in GWT backend uses HTML5 Canvas and JavaScript TypedArrays for compatibility but not detailed here.

---

# References and Sources

- [com/badlogic/gdx/graphics/Pixmap.java:43-180]()  
- [com/badlogic/gdx/graphics/g2d/Gdx2DPixmap.java:29-175]()  
- [gdx/jni/gdx2d/gdx2d.c:14-185]()  
- [com/badlogic/gdx/graphics/Texture.java:35-195]()  
- [com/badlogic/gdx/graphics/GLTexture.java:35-90,150-200]()  
- [com/badlogic/gdx/graphics/TextureData.java]() (interface and implementations)  
- [com/badlogic/gdx/graphics/glutils/MipMapGenerator.java:20-115]()  
- [com/badlogic/gdx/graphics/glutils/GLFrameBuffer.java:56-207]()  
- [com/badlogic/gdx/graphics/glutils/FrameBuffer.java:44-108]()  
- [com/badlogic/gdx/graphics/glutils/FrameBufferCubemap.java:63-168]()  
- [com/badlogic/gdx/graphics/Cubemap.java:36-170]()  
- [com/badlogic/gdx/graphics/g2d/TextureRegion.java]() for texture atlas references

---

# Page: Cameras and Viewports

# Cameras and Viewports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/graphics/Camera.java
- gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java
- gdx/src/com/badlogic/gdx/graphics/PerspectiveCamera.java
- gdx/src/com/badlogic/gdx/utils/viewport/ExtendViewport.java
- gdx/src/com/badlogic/gdx/utils/viewport/ScalingViewport.java
- gdx/src/com/badlogic/gdx/utils/viewport/ScreenViewport.java
- gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/CoordinatesTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PixelPerfectTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ViewportTest1.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ViewportTest2.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ViewportTest3.java

</details>



The Camera and Viewport systems in LibGDX manage how a 3D or 2D world is projected onto a 2D screen. While `Camera` handles the mathematical matrices for projection and viewing, `Viewport` manages the scaling strategies required to accommodate different screen sizes, resolutions, and aspect ratios.

---

## The Camera System

The `Camera` class is the abstract base for all projection types, centralizing data and behavior related to the camera's position, orientation, and projection in 3D space.

### Key Camera Components

- **Matrices**:
  - `projection`: Defines the camera's projection matrix specifying how 3D points are mapped to the normalized device coordinates, shaping the view frustum [gdx/src/com/badlogic/gdx/graphics/Camera.java:40]().
  - `view`: Defines the camera's view matrix, positioning and orienting the coordinate system to the camera's point of view [gdx/src/com/badlogic/gdx/graphics/Camera.java:42]().
  - `combined`: The product of `projection * view`, used for rendering and coordinate transformations [gdx/src/com/badlogic/gdx/graphics/Camera.java:44]().
  - `invProjectionView`: The inverse combined matrix, important for coordinate unprojection [gdx/src/com/badlogic/gdx/graphics/Camera.java:46]().
- **Vectors**:
  - `position`: Camera's location in world space [gdx/src/com/badlogic/gdx/graphics/Camera.java:33]().
  - `direction`: Normalized vector pointing where the camera looks [gdx/src/com/badlogic/gdx/graphics/Camera.java:35]().
  - `up`: Normalized vector defining the camera's upward direction [gdx/src/com/badlogic/gdx/graphics/Camera.java:37]().
- **Clipping Planes**:
  - `near` and `far`: Define the near and far clipping distances for the view frustum [gdx/src/com/badlogic/gdx/graphics/Camera.java:49-51]().

### Key Behaviors

- **update()**: Abstract method to recompute the projection and view matrices, along with updating the frustum planes, called after modifying camera attributes [gdx/src/com/badlogic/gdx/graphics/Camera.java:64-70]().
- **lookAt(...)**: Adjusts the camera's direction to look at a specified target point, properly handling cases where `up` and `direction` might become collinear [gdx/src/com/badlogic/gdx/graphics/Camera.java:72-90]().
- **normalizeUp()**: Ensures that `direction` and `up` vectors remain orthonormal after rotations [gdx/src/com/badlogic/gdx/graphics/Camera.java:99-103]().
- **rotate(...)**: Various overloads to rotate camera's `direction` and `up` vectors around axes or matrices without immediate orthogonalization [gdx/src/com/badlogic/gdx/graphics/Camera.java:105-144]().
- **translate(...)**: Moves the camera's position by given deltas [gdx/src/com/badlogic/gdx/graphics/Camera.java:172-180]().

### OrthographicCamera

Specialized camera suitable for 2D rendering or 3D without perspective distortion. It supports a `zoom` parameter to scale the view [gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java:27-29]().

- Projection is orthographic, specifying left, right, bottom, and top boundaries based on viewport dimensions and zoom [gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java:55-68]().
- Provides convenience methods like `setToOrtho()` to configure its orientation and viewport centered conveniently [gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java:73-94]().

### PerspectiveCamera

Used for 3D rendering with perspective foreshortening.

- Holds a `fieldOfView` property (vertical FOV in degrees) [gdx/src/com/badlogic/gdx/graphics/PerspectiveCamera.java:25-27]().
- Projection matrix represents a perspective frustum computed from FOV, aspect ratio, and clipping planes [gdx/src/com/badlogic/gdx/graphics/PerspectiveCamera.java:54-66]().

---

### Camera Class Relationships and Data Flow
```mermaid
classDiagram
    class Camera {
        <<abstract>>
        +Vector3 position
        +Vector3 direction
        +Vector3 up
        +Matrix4 projection
        +Matrix4 view
        +Matrix4 combined
        +Matrix4 invProjectionView
        +Frustum frustum
        +update()
        +rotate(Vector3 axis, float angle)
        +translate(float x, float y, float z)
        +lookAt(Vector3 target)
        +project(Vector3 worldCoords)
        +unproject(Vector3 screenCoords)
    }
    class OrthographicCamera {
        +float zoom
        +setToOrtho(boolean yDown)
        +update()
    }
    class PerspectiveCamera {
        +float fieldOfView
        +update()
    }
    Camera <|-- OrthographicCamera
    Camera <|-- PerspectiveCamera
    Camera o-- Frustum : frustum
```
Sources: [gdx/src/com/badlogic/gdx/graphics/Camera.java:31-180](), [gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java:27-114](), [gdx/src/com/badlogic/gdx/graphics/PerspectiveCamera.java:25-67]().

---

## The Viewport System

`Viewport` manages how world units are mapped to screen pixels, handling scaling, letterboxing (black bars), and stretching to accommodate different screen resolutions and aspect ratios. It encapsulates a `Camera` and resizes or translates its viewport accordingly.

### Core Responsibilities

- Set the OpenGL viewport rectangle (`glViewport`) to match the scaled world area on screen [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:48-54]().
- Maintain world and screen dimensions (`worldWidth/Height`, `screenX/Y`, `screenWidth/Height`) [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:36-191]().
- Coordinate transformations between screen and world coordinates, including:
  - `unproject()`: Map screen/touch coordinates into world coordinates [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:73-96]().
  - `project()`: Map world coordinates into screen coordinates [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:83-104]().
- Manage camera updating and repositioning on resize events [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:57-67]().

### Common Viewport Implementations

LibGDX provides several commonly used `Viewport` subclasses applying different scaling strategies:

| Viewport Type      | Description                                                                                              | Scaling Strategy                                         |
|--------------------|----------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| `StretchViewport`  | Scales the world to exactly fill the screen, ignoring aspect ratio (can stretch or squash content).      | `Scaling.stretch`                                         |
| `FitViewport`      | Scales the world to fit inside the screen while maintaining aspect ratio, letterboxing if necessary.     | `Scaling.fit`                                             |
| `FillViewport`     | Scales the world to fill the entire screen while maintaining aspect ratio, potentially cropping edges.   | `Scaling.fill`                                            |
| `ScreenViewport`   | Uses screen size as the world size; by default 1 world unit == 1 pixel but this ratio can be changed.    | No scaling; world size equals screen pixels scaled by `unitsPerPixel` |
| `ExtendViewport`   | Combines scaling and extending the world size in one dimension to maintain minimum size and aspect ratio. | Starts with `Scaling.fit`, then extends world size to fill |

Each implementation overrides `update(int screenWidth, int screenHeight, boolean centerCamera)` to adjust its viewport bounds and camera positioning accordingly.

### Apply and Update Flow

- On window resize, the application usually calls `Viewport.update`.
- This calculates the viewport's screen bounds, then calls `apply`, which:
  - Sets OpenGL viewport (bottom-left corner, width, height) via `HdpiUtils.glViewport` [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:48-54]().
  - Updates the camera's viewport dimensions, optionally centering the camera [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:48-54]().

---

### Viewport Interaction Overview Diagram

This graph details interaction from application resize events through viewport and camera matrix updates, as well as coordinate transformation flows between world and screen spaces.

```mermaid
graph TD
    NL["Natural Language: App Resize & Input"] 
    NL --> ResizeCall[/"ApplicationListener.resize(w,h) or Screen.resize(w,h)"/]
    ResizeCall --> VP_Update["Viewport.update(screenWidth, screenHeight)"]
    VP_Update -->|Adjust viewport size| VP_ScreenBounds["Viewport.setScreenBounds()"]
    VP_Update -->|Apply Viewport| VP_Apply["Viewport.apply(centerCamera)"]
    VP_Apply --> Hdpi["HdpiUtils.glViewport(screenX, screenY, screenWidth, screenHeight)"]
    VP_Apply --> Cam_Update["Camera.viewportWidth/Height set\nCamera.update()"]
    
    Cam_Update -->|Update matrices| Matrices[/"Camera.\nprojection, view, combined matrices updated"/]
    
    subgraph CoordinateTransforms ["Coordinate Transformations"]
        ScreenCoords[(Screen Coordinates\n(X, Y pixels))]
        WorldCoords[(World Coordinates\n(X, Y Units))]
        VC_Project["Viewport.project()"]
        VC_Unproject["Viewport.unproject()"]
    end
    
    ScreenCoords --> VC_Unproject --> WorldCoords
    WorldCoords --> VC_Project --> ScreenCoords
    
    VP_Update -.-> VC_Project
    VP_Update -.-> VC_Unproject
```

---

## Coordinate Transformations: World ↔ Screen

Coordinate conversions between world space (game logic) and screen space (display/input) are critical and mainly handled through the Camera and Viewport.

### The `unproject` Method

Transforms screen coordinates (such as mouse or touch input) into world coordinates, effectively allowing you to identify which world point the user has interacted with.

- `Viewport.unproject(Vector2 touchCoords)` converts 2D screen touch input (origin top-left, y-axis pointing down) into world coordinates in the camera's space [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:73-78]().
- Internally uses `Camera.unproject(Vector3 screenCoords)` which multiplies by the inverse combined projection-view matrix and accounts for viewport offset and dimensions [gdx/src/com/badlogic/gdx/graphics/Camera.java:182-204]().

### The `project` Method

Transforms world coordinates into screen coordinates, useful for things like UI alignment, HUD elements, and picking.

- `Viewport.project(Vector2 worldCoords)` converts world coordinate positions into screen coordinates for rendering or input mapping [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:83-88]().
- Uses the camera's combined projection-view matrix for the conversion [gdx/src/com/badlogic/gdx/graphics/Camera.java:236-249]().

---

## Example: ExtendViewport Scaling Logic

The `ExtendViewport` class illustrates how world sizes can be dynamically adjusted to maintain aspect ratio while filling additional screen space when needed.

- Initially applies a `Scaling.fit` to scale the minimum world size within the screen [gdx/src/com/badlogic/gdx/utils/viewport/ExtendViewport.java:62-66]().
- Then extends the smaller dimension to the maximum allowed world size or screen size, avoiding black bars by lengthening the viewport in the necessary axis [gdx/src/com/badlogic/gdx/utils/viewport/ExtendViewport.java:69-86]().

```java
public void update (int screenWidth, int screenHeight, boolean centerCamera) {
    float worldWidth = minWorldWidth;
    float worldHeight = minWorldHeight;

    Vector2 scaled = scaling.apply(worldWidth, worldHeight, screenWidth, screenHeight);
    int viewportWidth = Math.round(scaled.x);
    int viewportHeight = Math.round(scaled.y);

    if (viewportWidth < screenWidth) {
        float toViewportSpace = viewportHeight / worldHeight;
        float toWorldSpace = worldHeight / viewportHeight;
        float lengthen = (screenWidth - viewportWidth) * toWorldSpace;
        if (maxWorldWidth > 0) lengthen = Math.min(lengthen, maxWorldWidth - minWorldWidth);
        worldWidth += lengthen;
        viewportWidth += Math.round(lengthen * toViewportSpace);
    }
    if (viewportHeight < screenHeight) {
        float toViewportSpace = viewportWidth / worldWidth;
        float toWorldSpace = worldWidth / viewportWidth;
        float lengthen = (screenHeight - viewportHeight) * toWorldSpace;
        if (maxWorldHeight > 0) lengthen = Math.min(lengthen, maxWorldHeight - minWorldHeight);
        worldHeight += lengthen;
        viewportHeight += Math.round(lengthen * toViewportSpace);
    }

    setWorldSize(worldWidth, worldHeight);
    setScreenBounds((screenWidth - viewportWidth) / 2, (screenHeight - viewportHeight) / 2, viewportWidth, viewportHeight);
    apply(centerCamera);
}
```

This strategy balances the need to maintain aspect ratio, minimize black bars, and conform to maximum world size constraints.

Sources: [gdx/src/com/badlogic/gdx/utils/viewport/ExtendViewport.java:62-94](), [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:48-104](), [gdx/src/com/badlogic/gdx/graphics/Camera.java:182-249](), [tests/gdx-tests/src/com/badlogic/gdx/tests/CoordinatesTest.java:108-140]().

---

# Summary

LibGDX's Camera and Viewport classes fundamentally control how game worlds of various dimensions are presented on screen. Cameras maintain projection and view matrices, while Viewports manage how the world is scaled and positioned within the display window. Their combined flexibility supports 2D orthographic views with zoom, 3D perspective views, and a variety of screen scaling policies accommodating diverse device resolutions.

Understanding these systems is essential for precise control of rendering, input handling, and UI alignment in LibGDX applications.

---

Sources:  
- [gdx/src/com/badlogic/gdx/graphics/Camera.java:31-180]()  
- [gdx/src/com/badlogic/gdx/graphics/OrthographicCamera.java:27-114]()  
- [gdx/src/com/badlogic/gdx/graphics/PerspectiveCamera.java:25-67]()  
- [gdx/src/com/badlogic/gdx/utils/viewport/Viewport.java:31-191]()  
- [gdx/src/com/badlogic/gdx/utils/viewport/ExtendViewport.java:29-131]()  
- [gdx/src/com/badlogic/gdx/utils/viewport/ScalingViewport.java:24-70]()  
- [gdx/src/com/badlogic/gdx/utils/viewport/ScreenViewport.java:22-53]()  
- [tests/gdx-tests/src/com/badlogic/gdx/tests/CoordinatesTest.java:108-140]()

---

# Page: 3D Rendering

# 3D Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-tools/src/com/badlogic/gdx/tools/ktx/KTXProcessor.java
- gdx/src/com/badlogic/gdx/assets/loaders/CubemapLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/ModelLoader.java
- gdx/src/com/badlogic/gdx/graphics/CubemapData.java
- gdx/src/com/badlogic/gdx/graphics/g3d/Attribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/Attributes.java
- gdx/src/com/badlogic/gdx/graphics/g3d/Material.java
- gdx/src/com/badlogic/gdx/graphics/g3d/Model.java
- gdx/src/com/badlogic/gdx/graphics/g3d/ModelBatch.java
- gdx/src/com/badlogic/gdx/graphics/g3d/ModelInstance.java
- gdx/src/com/badlogic/gdx/graphics/g3d/Renderable.java
- gdx/src/com/badlogic/gdx/graphics/g3d/RenderableProvider.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/BlendingAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/ColorAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/CubemapAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/DepthTestAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/FloatAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/IntAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/attributes/TextureAttribute.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/CameraGroupStrategy.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/Decal.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/DecalBatch.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/DecalMaterial.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/GroupPlug.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/GroupStrategy.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/PluggableGroupStrategy.java
- gdx/src/com/badlogic/gdx/graphics/g3d/decals/SimpleOrthoGroupStrategy.java
- gdx/src/com/badlogic/gdx/graphics/g3d/loader/G3dModelLoader.java
- gdx/src/com/badlogic/gdx/graphics/g3d/loader/ObjLoader.java
- gdx/src/com/badlogic/gdx/graphics/g3d/model/MeshPart.java
- gdx/src/com/badlogic/gdx/graphics/g3d/model/Node.java
- gdx/src/com/badlogic/gdx/graphics/g3d/model/NodePart.java
- gdx/src/com/badlogic/gdx/graphics/g3d/model/data/ModelMaterial.java
- gdx/src/com/badlogic/gdx/graphics/g3d/model/data/ModelNodePart.java
- gdx/src/com/badlogic/gdx/graphics/g3d/model/data/ModelTexture.java
- gdx/src/com/badlogic/gdx/graphics/g3d/shaders/BaseShader.java
- gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DefaultShader.java
- gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DepthShader.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/CameraInputController.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/DefaultShaderProvider.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/DefaultTextureBinder.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/FirstPersonCameraController.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/RenderContext.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/TextureBinder.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/TextureDescriptor.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/TextureProvider.java
- gdx/src/com/badlogic/gdx/graphics/glutils/FacedCubemapData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/KTXTextureData.java
- gdx/src/com/badlogic/gdx/math/Bresenham2.java
- gdx/src/com/badlogic/gdx/math/GridPoint2.java
- gdx/src/com/badlogic/gdx/math/GridPoint3.java
- gdx/src/com/badlogic/gdx/utils/SortedIntList.java
- gdx/test/com/badlogic/gdx/utils/SortedIntListTest.java
- tests/gdx-tests-android/assets/data/8.12.ogg
- tests/gdx-tests-android/assets/data/egg.png
- tests/gdx-tests-android/assets/data/egg.zktx
- tests/gdx-tests-android/assets/data/g3d/head.g3db
- tests/gdx-tests-android/assets/data/g3d/ship.mtl
- tests/gdx-tests-android/assets/data/g3d/ship.obj
- tests/gdx-tests-android/assets/data/g3d/ship.png
- tests/gdx-tests-android/assets/data/g3d/teapot.g3db
- tests/gdx-tests-android/assets/data/g3d/tiles.png
- tests/gdx-tests-android/assets/data/sys.png
- tests/gdx-tests/src/com/badlogic/gdx/tests/Bresenham2Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/CullTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/DecalTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FramebufferToTextureTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/KTXTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PixmapTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ProjectTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SimpleDecalTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/BaseG3dHudTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/BaseG3dTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/Basic3DTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/LightsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/ModelTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/ShaderCollectionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/ShaderTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/ShadowMappingTextureTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/SkeletonTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shaders/MultiPassShader.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/voxel/PerlinNoiseGenerator.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/voxel/VoxelChunk.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/voxel/VoxelTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/voxel/VoxelWorld.java

</details>



The LibGDX 3D rendering system is a high-level API designed to manage and render 3D assets efficiently. It abstracts low-level OpenGL calls into a structured pipeline involving models, materials, lighting environments, and shader management. The system enables developers to load complex 3D models, apply materials and lighting, and render scenes with optimized GPU usage.

---

## 3D Rendering Pipeline

At the core of LibGDX's 3D rendering is the `ModelBatch` class, which manages the collection, sorting, and rendering of 3D objects.

### Core Rendering Flow

1. **Collection of Renderables**:  
   `ModelBatch` gathers `Renderable` objects from `RenderableProvider`s such as `ModelInstance`. Each `Renderable` encapsulates mesh, material, environment, and transformation information needed for rendering [gdx/src/com/badlogic/gdx/graphics/g3d/ModelBatch.java:40-43]().
   
2. **Sorting of Renderables**:  
   Renderables are sorted using a `RenderableSorter` (defaulting to `DefaultRenderableSorter`), optimizing draw call order to minimize GPU state changes and correctly handle transparency [gdx/src/com/badlogic/gdx/graphics/g3d/ModelBatch.java:34-36]().
   
3. **Shader Selection**:  
   For each Renderable, a compatible `Shader` is selected or created by the `ShaderProvider` (defaulting to `DefaultShaderProvider` which returns `DefaultShader`) based on material and environment attributes [gdx/src/com/badlogic/gdx/graphics/g3d/ModelBatch.java:69-70]().
   
4. **Rendering Execution**:  
   The `Renderable` objects are drawn by binding shaders and setting GPU state through the `RenderContext`, then issuing draw calls on the meshes [gdx/src/com/badlogic/gdx/graphics/g3d/ModelBatch.java:38-40]().

### Pipeline Architecture Diagram

```mermaid
graph TD
    subgraph "Scene Space"
        M["Model"] 
        MI["ModelInstance"]
        ENV["Environment (Lighting)"] 
    end

    subgraph "Batching System"
        MB["ModelBatch"]
        RS["RenderableSorter"]
        SP["ShaderProvider (DefaultShaderProvider)"]
    end

    subgraph "GPU Interface"
        RC["RenderContext"]
        S["Shader (BaseShader / DefaultShader)"]
        MESH["Mesh (via MeshPart)"]
    end

    M --> MI["creates"]
    MI --> R["Renderable(s)"]
    ENV --> R
    MB --> R["Collects Renderables"]
    MB --> RS["Sorts Renderables"]
    MB --> SP["Fetches Shader"]
    SP --> S["Returns compatible shaders"]
    MB --> S["Executes Rendering"]
    S --> RC["Binds shader and sets state"]
    S --> MESH["Renders Mesh"]
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/ModelBatch.java:34-43](), [gdx/src/com/badlogic/gdx/graphics/g3d/Renderable.java:24-50]()

---

## Models and Instances

### Model

- Represents a 3D asset containing meshes, materials, nodes, and optional animations.  
- Nodes are arranged in a hierarchy, each with local transforms and optional `MeshPart` and `Material` references, defining the visual and transform structure of the model [gdx/src/com/badlogic/gdx/graphics/g3d/Model.java:61-63]().  
- `Model` owns the underlying GPU resources (meshes, textures) and is responsible for their disposal [gdx/src/com/badlogic/gdx/graphics/g3d/Model.java:76-89]().

### ModelInstance

- Represents a renderable instance of a `Model` with its own global transform and copies of materials, allowing per-instance modifications without altering the original model's data [gdx/src/com/badlogic/gdx/graphics/g3d/ModelInstance.java:32-57]().
- Copies nodes, animations, and materials from the `Model` during construction for flexibility while sharing underlying GPU resources with the model [gdx/src/com/badlogic/gdx/graphics/g3d/ModelInstance.java:40-100]().
- Implements `RenderableProvider`, supplying `Renderable` objects for the rendering pipeline.

### Mesh Construction

- Procedural geometry can be created using `MeshBuilder` and `ModelBuilder` utilities, which help assemble vertex buffers and mesh parts with specified vertex attributes [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java:118-135]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/Model.java:75-89](), [gdx/src/com/badlogic/gdx/graphics/g3d/ModelInstance.java:32-130]()

---

## Materials and Attributes

LibGDX materials are composed of multiple `Attribute` objects that describe various surface and rendering properties. This attribute-driven design allows shaders to flexibly handle different visual effects.

| Attribute Class        | Purpose                    | Common Constants                         |
| ----------------------|----------------------------|----------------------------------------|
| `ColorAttribute`      | Color properties (diffuse, specular, ambient) | `Diffuse`, `Specular`, `Ambient` |
| `TextureAttribute`    | Associate textures (diffuse, normal, emissive) | `Diffuse`, `Normal`, `Emissive`       |
| `FloatAttribute`      | Scalar properties like shininess, alpha testing | `Shininess`, `AlphaTest`              |
| `BlendingAttribute`   | Controls OpenGL blending (e.g., transparency) | `Type`                                |
| `DepthTestAttribute`  | Manages depth buffer states and tests          | `Type`                                |
| `IntAttribute`        | Integer-based rendering properties               | Various custom flags                  |

Attributes use a bitmask system internally for efficient presence queries by shaders and renderers [gdx/src/com/badlogic/gdx/graphics/g3d/Attributes.java:24-30](), [gdx/src/com/badlogic/gdx/graphics/g3d/attributes/ColorAttribute.java:24-30]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/Attributes.java:24-40](), [gdx/src/com/badlogic/gdx/graphics/g3d/attributes/ColorAttribute.java:25-45](), [gdx/src/com/badlogic/gdx/graphics/g3d/attributes/TextureAttribute.java:28-50]()

---

## Shaders and BaseShader

The shader system in LibGDX follows an "uber-shader" approach, mostly handled by `DefaultShader`, which dynamically enables features based on material attributes and lighting conditions.

### BaseShader

- Abstracts a GLSL shader program by managing uniform and attribute locations, and updating uniform values per renderable or globally [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/BaseShader.java:42-115]().
- Supports registration of uniforms along with `Validator` and `Setter` callbacks, distinguishing global uniforms (set once per frame) and local uniforms (set per renderable) [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/BaseShader.java:43-68]().
- Implements validation logic to determine whether a shader can support a given renderable based on attributes [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/BaseShader.java:70-101]().

### DefaultShader

- Built on top of `BaseShader`, this shader implements standard lighting (directional, point, spot) and texture support, designed as a configurable uber-shader [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DefaultShader.java:51-81]().
- It supports skeletal animation through bones and weights, multiple texture types (diffuse, specular, emissive), and alpha testing [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DefaultShader.java:51-81]().

### Shader Class Diagram

```mermaid
classDiagram
    class Shader {
        <<interface>>
        +init()
        +begin(Camera, RenderContext)
        +render(Renderable)
        +end()
    }
    class BaseShader {
        <<abstract>>
        -Array<String> uniforms
        -IntIntMap attributes
        +register(Uniform, Setter)
        +init(ShaderProgram, Renderable)
        +begin(Camera, RenderContext)
        +render(Renderable)
        +end()
    }
    class DefaultShader {
        +Config config
        +render(Renderable, Attributes)
    }
    Shader <|-- BaseShader
    BaseShader <|-- DefaultShader
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/BaseShader.java:42-115](), [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DefaultShader.java:51-81]()

---

## Lighting and Environment

The `Environment` class groups lighting attributes used to inform shaders about scene illumination [gdx/src/com/badlogic/gdx/graphics/g3d/Environment.java:26-35]().

### Light Types

- **DirectionalLight**: Represents light from a distant source with no attenuation, affecting objects based on direction and color [gdx/src/com/badlogic/gdx/graphics/g3d/environment/DirectionalLight.java:21-30]().
- **PointLight**: Positioned light source with attenuation over distance [gdx/src/com/badlogic/gdx/graphics/g3d/environment/PointLight.java:21-30]().
- **SpotLight**: Directional light with cone angle and attenuation (not detailed here but supported).
- **AmbientCubemap**: Provides ambient lighting from all directions, useful for environment lighting [gdx/src/com/badlogic/gdx/graphics/g3d/environment/AmbientCubemap.java:27-40]().

These lighting attributes are passed to shaders typically via `DirectionalLightsAttribute`, `PointLightsAttribute`, and are managed by `DefaultShader` during rendering [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DefaultShader.java:118-123]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/Environment.java:25-50](), [gdx/src/com/badlogic/gdx/graphics/g3d/shaders/DefaultShader.java:118-123]()

---

## Decal System

The decal system provides a lightweight, efficient mechanism to render 2D sprites positioned and rotated in 3D space, often used for effects like bullet holes, UI elements in world space, or simple billboards.

### Decal

- Encapsulates a textured quad in 3D space with position (`Vector3`), rotation (`Quaternion`), scale (`Vector2`), and color.  
- Supports transformation pivot adjustments with a `transformationOffset` for customized rotation/scaling origins [gdx/src/com/badlogic/gdx/graphics/g3d/decals/Decal.java:28-94]().
- Maintains its vertex data for efficient rendering updates.

### DecalBatch

- Responsible for batching and rendering multiple `Decal` instances.  
- Groups decals by material and applies sorting and blending optimizations for correct transparency and depth handling [gdx/src/com/badlogic/gdx/graphics/g3d/decals/DecalBatch.java:35-75]().
- Supports custom sorting strategies through `GroupStrategy` interface implementations such as `CameraGroupStrategy` that sort decals based on camera distance.

### Decal System Diagram

```mermaid
graph TD
    DEC["Decal (Textured Quad in 3D)"]
    DB["DecalBatch"]
    GS["GroupStrategy (e.g., CameraGroupStrategy)"]
    GL["OpenGL Render Calls"]

    DEC --> DB["Submitted to"]
    DB --> GS["Uses sorting and grouping"]
    GS --> DB
    DB --> GL["Issues draw calls with batching"]
```

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/decals/Decal.java:28-154](), [gdx/src/com/badlogic/gdx/graphics/g3d/decals/DecalBatch.java:35-75]()

---

This completes an overview and detailed breakdown of the LibGDX 3D rendering pipeline, covering model management, rendering orchestration, shader systems, material and attribute handling, lighting, and the decal system for sprite-based 3D effects. This system provides a powerful and flexible foundation for implementing 3D graphics within LibGDX applications.

---

# Page: Low-Level OpenGL and Mesh

# Low-Level OpenGL and Mesh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGL30.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGL20.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGL30.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3GL20.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3GL30.java
- backends/gdx-backend-robovm-metalangle/generator/JavaCodeGenerator.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSGLES20.java
- backends/gdx-backend-robovm-metalangle/src/com/badlogic/gdx/backends/iosrobovm/IOSGLES30.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGLES20.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGLES30.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtApplicationLogger.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGL20Debug.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/graphics/glutils/IndexBufferObject.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/graphics/glutils/VertexBufferObject.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/graphics/profiling/GLErrorListener.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/SerializationException.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/ByteBuffer.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/CharBuffer.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/DoubleBuffer.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/FloatBuffer.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/IntBuffer.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/LongBuffer.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/nio/ShortBuffer.java
- extensions/gdx-bullet/src/com/badlogic/gdx/physics/bullet/Bullet.java
- gdx/jni/iosgl/iosgl20.cpp
- gdx/jni/iosgl/iosgl20.h
- gdx/jni/iosgl/iosgl30.cpp
- gdx/jni/iosgl/iosgl30.h
- gdx/src/com/badlogic/gdx/graphics/GL20.java
- gdx/src/com/badlogic/gdx/graphics/GL30.java
- gdx/src/com/badlogic/gdx/graphics/Mesh.java
- gdx/src/com/badlogic/gdx/graphics/VertexAttribute.java
- gdx/src/com/badlogic/gdx/graphics/VertexAttributes.java
- gdx/src/com/badlogic/gdx/graphics/g3d/Environment.java
- gdx/src/com/badlogic/gdx/graphics/g3d/environment/DirectionalShadowLight.java
- gdx/src/com/badlogic/gdx/graphics/glutils/IndexArray.java
- gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObject.java
- gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObjectSubData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/IndexData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java
- gdx/src/com/badlogic/gdx/graphics/glutils/VertexArray.java
- gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObject.java
- gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObjectSubData.java
- gdx/src/com/badlogic/gdx/graphics/glutils/VertexData.java
- gdx/src/com/badlogic/gdx/graphics/profiling/GL20Interceptor.java
- gdx/src/com/badlogic/gdx/graphics/profiling/GL30Interceptor.java
- gdx/src/com/badlogic/gdx/graphics/profiling/GLErrorListener.java
- gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/DeviceInfoTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/EdgeDetectionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ExternalMusicTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FloatTextureTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FrameBufferTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GLProfilerErrorTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MeshShaderTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TextureDownloadTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/VertexBufferObjectShaderTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/Benchmark3DTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gles3/PixelBufferObjectTest.java

</details>



The low-level graphics layer in LibGDX provides a cross-platform abstraction over OpenGL ES 2.0 and 3.0. It allows developers to manage GPU resources directly through buffers, shaders, and mesh objects, bypassing higher-level scene graphs when maximum performance or custom rendering effects are required.

## OpenGL Abstraction (GL20 and GL30)

LibGDX abstracts OpenGL through interfaces that correspond to specific versions of the specification. This allows the same rendering code to run on Desktop (LWJGL), Android, iOS, and Web (GWT) backends.

*   **`GL20`**: The core interface wrapping OpenGL ES 2.0 methods [gdx/src/com/badlogic/gdx/graphics/GL20.java:25-25]().
*   **`GL30`**: Extends `GL20` to include OpenGL ES 3.0 functionality, such as Vertex Array Objects (VAOs) and Multiple Render Targets [gdx/src/com/badlogic/gdx/graphics/GL30.java:25-25]().
*   **Static Access**: The active GL context is globally accessible via `Gdx.gl`, `Gdx.gl20`, or `Gdx.gl30`. The `GLProfiler` facilitates this by swapping these global references with interceptors when enabled [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:76-80]().

### Backend Implementation
Each backend provides its own implementation of these interfaces, mapping the calls to the underlying native library (e.g., LWJGL for desktop or NDK for Android).

| Backend | GL20 Implementation | GL30 Implementation |
| :--- | :--- | :--- |
| LWJGL (Desktop) | `LwjglGL20` [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGL20.java:41-41]() | `LwjglGL30` [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGL30.java:32-32]() |
| Android | `AndroidGL20` | `AndroidGL30` [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGL30.java:27-27]() |
| iOS | `IOSGLES20` [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGLES20.java:29-29]() | `IOSGLES30` [backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSGLES30.java:28-28]() |

Sources: [gdx/src/com/badlogic/gdx/graphics/GL20.java:25-25](), [gdx/src/com/badlogic/gdx/graphics/GL30.java:25-25](), [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGL20.java:41-41](), [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:76-80]().

## Mesh and Vertex Data

The `Mesh` class is the primary container for geometric data. It holds vertices and optionally indices that define how those vertices form primitives (usually triangles) [gdx/src/com/badlogic/gdx/graphics/Mesh.java:63-68]().

### Vertex Attributes
`VertexAttributes` define the structure of a single vertex. Each `VertexAttribute` consists of a `Usage` (e.g., `Position`, `Normal`, `ColorPacked`), number of components, and a shader `alias` [gdx/src/com/badlogic/gdx/graphics/VertexAttribute.java:22-26]().

*   **`Usage`**: Static constants used for identification [gdx/src/com/badlogic/gdx/graphics/VertexAttributes.java:33-43]().
*   **`calculateOffsets`**: Automatically determines the byte offset of each attribute within the interleaved buffer [gdx/src/com/badlogic/gdx/graphics/VertexAttributes.java:97-106]().

### Data Flow: Mesh to GPU
The `Mesh` class delegates the actual buffer management to `VertexData` and `IndexData` implementations.

Vertex Data Management Flow:
```mermaid
graph TD
    subgraph "Mesh Entity Space"
        MESH["Mesh"] -- "contains" --> VD["VertexData"]
        MESH -- "contains" --> ID["IndexData"]
    end

    subgraph "Implementation Space"
        VD -- "GL2.0 Default" --> VBO["VertexBufferObject"]
        VD -- "GL3.0 Optimized" --> VAO["VertexBufferObjectWithVAO"]
        VD -- "Legacy/Fallback" --> VA["VertexArray"]
        VD -- "SubData Update" --> VBSD["VertexBufferObjectSubData"]
        
        ID -- "Default" --> IBO["IndexBufferObject"]
        ID -- "SubData Update" --> IBSD["IndexBufferObjectSubData"]
    end

    subgraph "GPU Space"
        VBO -- "glBufferData" --> GL_VBO["GL_ARRAY_BUFFER"]
        IBO -- "glBufferData" --> GL_IBO["GL_ELEMENT_ARRAY_BUFFER"]
        VBSD -- "glBufferSubData" --> GL_VBO
        VAO -- "glBindVertexArray" --> GL_VAO["Vertex Array Object"]
    end
```
Sources: [gdx/src/com/badlogic/gdx/graphics/Mesh.java:79-80](), [gdx/src/com/badlogic/gdx/graphics/Mesh.java:143-149](), [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObject.java:181-189](), [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObjectSubData.java:117-122]().

### VertexData Implementations
*   **`VertexBufferObject` (VBO)**: Stores vertex data in VRAM. It uses `glGenBuffer`, `glBindBuffer`, and `glBufferData` to transfer data to the GPU [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObject.java:67-72]().
*   **`VertexBufferObjectWithVAO`**: An OpenGL 3.0+ implementation that encapsulates vertex attribute state in a Vertex Array Object (VAO), reducing the overhead of binding attributes during draw calls [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObjectWithVAO.java:35-35]().
*   **`VertexArray`**: A legacy fallback that stores data in client-side RAM and passes it to the GPU on every draw call via `glVertexAttribPointer` [gdx/src/com/badlogic/gdx/graphics/glutils/VertexArray.java:30-35]().
*   **`VertexBufferObjectSubData`**: Optimized for frequently updated (dynamic) data by using `glBufferSubData` instead of reallocating the whole buffer [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObjectSubData.java:117-122]().

Sources: [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObject.java:42-42](), [gdx/src/com/badlogic/gdx/graphics/glutils/VertexArray.java:39-39](), [gdx/src/com/badlogic/gdx/graphics/glutils/VertexBufferObjectSubData.java:42-42]().

## ShaderProgram

The `ShaderProgram` class manages the compilation, linking, and execution of GLSL vertex and fragment shaders [gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java:42-46]().

### Key Functions
*   **Compilation**: Shaders are compiled and linked upon construction. If compilation fails, the error log can be retrieved via `getLog()` [gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java:167-173]().
*   **Uniform Management**: Provides methods like `setUniformMatrix`, `setUniformf`, and `setUniformi` to pass data to the shader [gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java:53-54]().
*   **Attribute Binding**: Used by `Mesh` to map vertex attributes (like `a_position` or `a_texCoord`) to the correct shader input locations using `getAttributeLocation` [gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java:115-125]().

### Shader Resource Lifecycle
```mermaid
sequenceDiagram
    participant App as Application
    participant SP as ShaderProgram
    participant GL as GL20 Context

    App->>SP: new ShaderProgram(vertex, fragment)
    SP->>GL: glCreateShader(GL_VERTEX_SHADER)
    SP->>GL: glShaderSource() & glCompileShader()
    SP->>GL: glCreateProgram()
    SP->>GL: glAttachShader() & glLinkProgram()
    App->>SP: bind()
    SP->>GL: glUseProgram(handle)
    App->>SP: setUniformf("u_color", ...)
    SP->>GL: glUniform4f(location, ...)
    App->>SP: dispose()
    SP->>GL: glDeleteProgram()
```
Sources: [gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java:156-173](), [gdx/src/com/badlogic/gdx/graphics/glutils/ShaderProgram.java:183-186]().

## GPU Buffer Management

LibGDX uses `IndexData` and `VertexData` to handle the low-level interactions with GPU memory.

### IndexBufferObject (IBO)
Wraps OpenGL's index buffer functionality. It allows the GPU to reuse vertices by referring to them by index, which is more memory-efficient for complex meshes [gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObject.java:30-32]().
*   **`setIndices`**: Uploads short arrays to the GPU buffer via `glBufferData` [gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObject.java:126-138]().
*   **`bind`**: Activates the `GL_ELEMENT_ARRAY_BUFFER` for subsequent `glDrawElements` calls [gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObject.java:186-196]().

### IndexBufferObjectSubData
Similar to its vertex counterpart, it uses `glBufferSubData` to update portions of the index buffer without full reallocation [gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObjectSubData.java:176-182]().

### Context Loss and Management
On certain platforms (primarily Android), the OpenGL context can be lost when the application is paused. LibGDX manages this automatically:
*   **Managed Meshes**: `Mesh` instances are registered in a static `meshes` map [gdx/src/com/badlogic/gdx/graphics/Mesh.java:77-77]().
*   **Invalidation**: When the context is lost, buffers are invalidated. LibGDX automatically reloads the data from RAM back to VRAM when the context is restored via `invalidate()` [gdx/src/com/badlogic/gdx/graphics/Mesh.java:57-60]().

Sources: [gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObject.java:49-49](), [gdx/src/com/badlogic/gdx/graphics/Mesh.java:71-77](), [gdx/src/com/badlogic/gdx/graphics/glutils/IndexBufferObjectSubData.java:44-44]().

## Profiling and Debugging

The `GLProfiler` allows developers to monitor the performance of low-level GL calls.

*   **`enable()`**: Wraps the active `Gdx.gl` instance with an interceptor (e.g., `GL20Interceptor`) [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:62-83]().
*   **Statistics**: Tracks the number of draw calls, texture bindings, shader switches, and total vertices rendered per frame [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:127-149]().
*   **Error Checking**: Can be configured with a `GLErrorListener` (defaulting to `LOGGING_LISTENER`) to automatically log or throw exceptions when a GL error occurs [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:58-58](), [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:112-114]().

Sources: [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:34-34](), [gdx/src/com/badlogic/gdx/graphics/profiling/GLProfiler.java:127-149]().

---

# Page: Scene2D Framework

# Scene2D Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/Actions.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Value.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Widget.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/WidgetGroup.java
- gdx/src/com/badlogic/gdx/utils/PoolManager.java
- gdx/src/com/badlogic/gdx/utils/Pools.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GroupTest.java

</details>



Scene2D is a 2D scene graph framework for building user interfaces and 2D scenes in LibGDX. It provides a hierarchical structure of actors, input event handling, and a comprehensive set of UI widgets for building game interfaces.

## Overview

The Scene2D framework is designed around the concept of a stage containing actors in a hierarchical structure. It supports:

- Hierarchical scene organization
- Event handling through an event propagation system
- Layout management through specialized containers
- Rich set of UI widgets (buttons, labels, text fields, etc.)
- Skinning system for customized visual appearance

```mermaid
graph TD
    A["Scene2D Framework"] --> B["Stage"]
    A --> C["Actors"]
    A --> D["Event System"]
    A --> E["UI Widgets"]
    
    B --> B1["Viewport Management"]
    B --> B2["Input Processing"]
    B --> B3["Rendering"]
    
    C --> C1["Actor"]
    C --> C2["Group"]
    C --> C3["Widget"]
    
    D --> D1["Listeners"]
    D --> D2["Event Propagation"]
    
    E --> E1["Button"]
    E --> E2["TextField"]
    E --> E3["Label"]
    E --> E4["Table"]
    E --> E5["ScrollPane"]
    E --> E6["Window"]
    E --> E7["List/SelectBox"]
```

Sources: 
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:51-65]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:41-58]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:38-47]()

## Core Components

### Stage

The `Stage` is the root container for all actors and manages rendering and input processing. It maintains a hierarchical structure of actors and distributes input events to them. A `Stage` can be initialized with a `Viewport` and a `Batch` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:108-122](). If no `Batch` is provided, it defaults to `SpriteBatch` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:92-95]().

Key responsibilities:
- Managing viewport and coordinate systems [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:53-54]()
- Handling input events (touch, keyboard, etc.) [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:56-58]()
- Rendering actors with proper transformations [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:131-133]()
- Managing focus for keyboard and scroll events [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:81-81]()

```java
// Creating a stage with default viewport
Stage stage = new Stage(); // Uses ScalingViewport and SpriteBatch [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:92-95]()

// Creating a stage with a custom viewport
Stage stage = new Stage(new ScalingViewport(Scaling.stretch, Gdx.graphics.getWidth(), Gdx.graphics.getHeight(), new OrthographicCamera())); // Uses SpriteBatch [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:100-103]()

// Setting the stage as the input processor
Gdx.input.setInputProcessor(stage);
```

For details, see [Stage and Actors](#4.1).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:66-896]()

### Actor

`Actor` is the base class for all elements in a Scene2D hierarchy. It provides:
- Position, size, scale, rotation properties [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:79-83]()
- Drawing and event handling capabilities [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:96-167]()
- Parent-child relationships through the `parent` field [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:71]()

Every UI element in Scene2D extends from `Actor`.

```mermaid
classDiagram
    Actor <|-- Group
    Group <|-- WidgetGroup
    WidgetGroup <|-- Table
    WidgetGroup <|-- Container
    WidgetGroup <|-- HorizontalGroup
    WidgetGroup <|-- VerticalGroup
    Actor <|-- Widget
    Widget <|-- Button
    Widget <|-- Label
    Widget <|-- TextField
    Button <|-- TextButton
    Button <|-- ImageButton
    
    class Actor {
        +float x, y
        +float width, height
        +float scaleX, scaleY
        +float rotation
        +Color color
        +draw(Batch, float)
        +act(float)
        +hit(float, float, boolean)
        +fire(Event)
    }
    
    class Group {
        +children: SnapshotArray<Actor>
        +addActor(Actor)
        +removeActor(Actor)
    }

    class WidgetGroup {
        +layout()
        +invalidate()
        +invalidateHierarchy()
    }
```

For details, see [Stage and Actors](#4.1).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:59-591]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:36-442]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/WidgetGroup.java:36-170]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:48-512]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:20-53]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java:40-52]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java:40-52]()

## Event System

Scene2D has a comprehensive event handling system that allows actors to respond to user input. Events propagate through the actor hierarchy in two phases:

1.  **Capture Phase**: Events travel from the root down to the target actor, notifying `captureListeners` [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:151-155]().
2.  **Bubble Phase**: Events travel from the target actor back up to the root, notifying regular `listeners` if `event.getBubbles()` is true [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:157-161]().

```mermaid
sequenceDiagram
    participant User
    participant Stage
    participant Parent as "Parent Actor (Group)"
    participant Child as "Child Actor (Target)"
    
    User->>Stage: touchDown(x, y, pointer, button)
    Stage->>Stage: Find target actor at (x,y) using hit()
    Stage->>Parent: Event.setTarget(Child)
    Parent->>Parent: Notify captureListeners
    Parent->>Child: Event.setTarget(Child)
    Child->>Child: Notify captureListeners
    Note over Child: Target actor processes event
    Child->>Child: Notify regular listeners
    Child->>Parent: Event.setTarget(Child) (if event.bubbles)
    Parent->>Parent: Notify regular listeners (if event.bubbles)
    Parent->>Stage: Event.setTarget(Child) (if event.bubbles)
```

Key event listeners:
- `InputListener`: Base listener for input events.
- `ClickListener`: Detects clicks, over states, etc. [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ClickListener.java]()
- `ActorGestureListener`: Detects gestures like tap, longPress, fling, etc. [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java]()

For details, see [Stage and Actors](#4.1).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:126-167]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ClickListener.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java]()

## UI Widgets

Scene2D provides a comprehensive set of UI widgets for creating interfaces. Each widget has a corresponding style class that defines its visual appearance.

### Core Widgets

#### Label

A text display widget that can display wrapped or clipped text.

```java
// Creating a label
Label label = new Label("Hello, World!", skin);

// Setting alignment
label.setAlignment(Align.center);

// Enabling word wrap
label.setWrap(true);
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:33-307]()

#### Button

A clickable widget with pressed, unpressed, and checked states.

```java
// Creating a button
Button button = new Button(skin);

// Adding a click listener
button.addListener(new ClickListener() {
    @Override
    public void clicked(InputEvent event, float x, float y) {
        // Handle click
    }
});
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:44-227]()

#### TextField

A single-line text input field with copy/paste and cursor navigation.

```java
// Creating a text field
TextField textField = new TextField("", skin);

// Setting placeholder text
textField.setMessageText("Enter text...");

// Adding a listener for text changes
textField.setTextFieldListener((textField, c) -> {
    // Handle text changes
});
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:65-1105]()

#### ScrollPane

A scrollable container for actors that exceed its bounds.

```java
// Creating a scroll pane with a large content actor
Table content = new Table();
// Add many elements to content...
ScrollPane scrollPane = new ScrollPane(content, skin);

// Configure scrolling behavior
scrollPane.setScrollingDisabled(true, false); // Disable horizontal scrolling
scrollPane.setFadeScrollBars(false); // Always show scrollbars
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:48-859]()

#### SelectBox

A dropdown list for selecting one of multiple values.

```java
// Creating a select box
SelectBox<String> selectBox = new SelectBox<>(skin);
selectBox.setItems("Option 1", "Option 2", "Option 3");

// Adding a selection change listener
selectBox.addListener(new ChangeListener() {
    @Override
    public void changed(ChangeEvent event, Actor actor) {
        String selected = selectBox.getSelected();
        // Handle selection
    }
});
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:56-400]()

## Layout System

Scene2D provides a powerful layout system for organizing UI elements, primarily through the `Table` widget, which implements a rows and columns based layout similar to HTML tables.

### Table

`Table` is the most versatile layout container in Scene2D. It arranges actors in rows and columns, similar to HTML tables or CSS flexbox [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:38-47]().

```java
// Creating a table
Table table = new Table();
table.setFillParent(true); // Make table fill the stage

// Adding components with various constraints
table.add(new Label("Name:", skin)).right().padRight(10);
table.add(new TextField("", skin)).width(150).row();

table.add(new Label("Address:", skin)).right().padRight(10);
table.add(new TextField("", skin)).width(150).row();

// Adding a button that spans both columns
table.add(new TextButton("Submit", skin)).colspan(2).center();
```

Key `Table` features:
- Automatic row and column sizing [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:69-72]()
- Cell-based constraints (padding, alignment, expansion) [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:23-32]()
- Spanning multiple columns or rows using `colspan` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:31]()
- Nested tables for complex layouts

```mermaid
graph TD
    A["Table Layout System"] --> B["Rows & Columns"]
    A --> C["Cell Properties"]
    A --> D["Nesting Support"]
    
    B --> B1["Automatic sizing"]
    B --> B2["Manual sizing"]
    
    C --> C1["minWidth/prefWidth/maxWidth"]
    C --> C2["minHeight/prefHeight/maxHeight"]
    C --> C3["spaceTop/spaceLeft/spaceBottom/spaceRight"]
    C --> C4["padTop/padLeft/padBottom/padRight"]
    C --> C5["fillX/fillY"]
    C --> C6["align"]
    C --> C7["expandX/expandY"]
    C --> C8["colspan"]
    
    D --> D1["Nested Tables"]
    D --> D2["Complex Layouts"]
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:48-512]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:14-43]()

### Other Layout Containers

#### Container

A simple layout that contains a single widget with various positioning options [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:17-18]().

```java
// Creating a container with a label
Container<Label> container = new Container<>(new Label("Centered", skin));
container.center(); // Center the content
container.fill(); // Make content fill the container
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:20-53]()

#### HorizontalGroup and VerticalGroup

Simple layout containers that arrange children in horizontal or vertical orientations, respectively [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java:28-30](), [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java:28-30]().

```java
// Creating a horizontal group
HorizontalGroup hGroup = new HorizontalGroup();
hGroup.space(10); // Space between components
hGroup.addActor(new TextButton("Button 1", skin));
hGroup.addActor(new TextButton("Button 2", skin));
hGroup.addActor(new TextButton("Button 3", skin));
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java]()

## Styling and Skinning

Scene2D uses a skin system for styling UI components. A `Skin` holds resources like textures, fonts, colors, and style definitions.

```mermaid
graph TD
    A["Skin System"] --> B["Resources"]
    A --> C["Styles"]
    A --> D["Resource Loading"]
    
    B --> B1["Textures/Regions"]
    B --> B2["BitmapFonts"]
    B --> B3["Colors"]
    B --> B4["Drawables"]
    
    C --> C1["TextButtonStyle"]
    C --> C2["LabelStyle"]
    C3["TextFieldStyle"]
    C4["WindowStyle"]
    
    D --> D1["JSON Loading"]
    D --> D2["Atlas Integration"]
```

Each widget has a corresponding style class that defines its visual appearance:

| Widget | Style Class | Key Properties |
|--------|-------------|----------------|
| Label | `LabelStyle` | `font`, `fontColor`, `background` |
| Button | `ButtonStyle` | `up`, `down`, `checked`, `disabled` drawables |
| TextField | `TextFieldStyle` | `font`, `fontColor`, `background`, `cursor`, `selection` |
| Window | `WindowStyle` | `titleFont`, `titleFontColor`, `background` |
| ScrollPane | `ScrollPaneStyle` | `background`, `scrollBars`, `knobs` |

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:1105-1130]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:231-271]()

## Putting It All Together

Here's how the Scene2D components are typically integrated in a game:

```mermaid
graph TD
    A["Game Screen"] --> B["Stage"]
    B --> C["Root Table"]
    C --> D["UI Elements"]
    
    D --> D1["Window"]
    D --> D2["Buttons"]
    D --> D3["Labels"]
    
    D1 --> E1["Window Content"]
    E1 --> F1["ScrollPane"]
    F1 --> G1["Content Table"]
    
    A -- "1. Input" --> H["Input Processing"]
    H -- "2. Pass to" --> B
    B -- "3. Handle Events" --> D
    
    A -- "4. Update" --> I["Update Logic"]
    I -- "5. stage.act(delta)" --> B
    
    A -- "6. Render" --> J["Rendering"]
    J -- "7. stage.draw()" --> B
```

## Basic Usage Example

Here's a typical integration of Scene2D in a LibGDX screen:

```java
public class GameScreen implements Screen {
    private Stage stage;
    private Skin skin;
    
    @Override
    public void show() {
        // Create stage with viewport
        stage = new Stage(new FitViewport(800, 480));
        
        // Set stage as input processor
        Gdx.input.setInputProcessor(stage);
        
        // Load skin
        skin = new Skin(Gdx.files.internal("uiskin.json"));
        
        // Create root table
        Table root = new Table();
        root.setFillParent(true);
        stage.addActor(root);
        
        // Add UI elements
        Label titleLabel = new Label("Game Title", skin, "title");
        root.add(titleLabel).pad(20).row();
        
        TextButton playButton = new TextButton("Play", skin);
        playButton.addListener(new ClickListener() {
            @Override
            public void clicked(InputEvent event, float x, float y) {
                // Handle play button click
            }
        });
        root.add(playButton).pad(10).row();
        
        TextButton optionsButton = new TextButton("Options", skin);
        root.add(optionsButton).pad(10).row();
        
        TextButton exitButton = new TextButton("Exit", skin);
        root.add(exitButton).pad(10);
    }
    
    @Override
    public void render(float delta) {
        // Clear screen
        Gdx.gl.glClearColor(0.2f, 0.2f, 0.2f, 1);
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT);
        
        // Update stage
        stage.act(delta);
        
        // Draw stage
        stage.draw();
    }
    
    @Override
    public void resize(int width, int height) {
        // Update viewport
        stage.getViewport().update(width, height, true);
    }
    
    @Override
    public void dispose() {
        // Dispose resources
        stage.dispose();
        skin.dispose();
    }
    
    // Other Screen methods...
}
```

## Summary

The Scene2D framework provides a comprehensive solution for building UIs in LibGDX applications:

1.  **Hierarchical Actor System**: Organize UI elements in a parent-child hierarchy.
2.  **Event Handling**: Robust event system with capture and bubble phases.
3.  **Layout Management**: Flexible layout options, especially with `Table`.
4.  **Styling System**: Customize appearance with skins and style classes.
5.  **Rich Widget Set**: Buttons, labels, text fields, lists, and more.

For detailed information on specific topics, refer to the child pages:
- [Stage and Actors](#4.1)
- [UI Components](#4.2)
- [Advanced UI Components](#4.3)

Sources:
- [tests/gdx-tests/src/com/badlogic/gdx/tests/GroupTest.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java]()

---

# Page: Stage and Actors

# Stage and Actors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/input/GestureDetector.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Action.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Event.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/EventListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/InputEvent.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/InputListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/Actions.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/AddAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/AddListenerAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/AfterAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/AlphaAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/ColorAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/DelayAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/DelegateAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/FinishableAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/FloatAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/IntAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/LayoutAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/MoveByAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/MoveToAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/ParallelAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RelativeTemporalAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RemoveAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RemoveActorAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RemoveListenerAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RepeatAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RotateByAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RotateToAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/RunnableAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/ScaleByAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/ScaleToAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/SequenceAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/SizeByAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/SizeToAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/TemporalAction.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Value.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Widget.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/WidgetGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ClickListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragScrollListener.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/FocusListener.java
- gdx/src/com/badlogic/gdx/utils/PoolManager.java
- gdx/src/com/badlogic/gdx/utils/Pools.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ActionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Box2DTestCollection.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GestureDetectorTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GroupTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Scene2dTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/box2d/ContactListenerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/box2d/ConveyorBelt.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletTest.java

</details>



The Stage and Actors system forms the foundation of LibGDX's Scene2D framework, providing a hierarchical 2D scene graph for building rich user interfaces and structured 2D scenes. This page covers the core classes `Stage`, `Actor`, and `Group` which together enable developers to create complex interactive 2D layouts.

## Overview of Stage and Actors

The Scene2D system organizes visual elements in a tree structure, where each node is an `Actor`, and `Actors` can be organized within `Groups`. The `Stage` serves as the root container that manages the entire scene graph, handles input events, and coordinates drawing.

```mermaid
graph TD
    Stage["Stage"] --> RootGroup["root: Group"]
    RootGroup --> Actor1["Actor"]
    RootGroup --> Group1["Group"]
    RootGroup --> Widget1["Widget / Table"]
    Group1 --> Actor2["Actor"]
    Group1 --> Actor3["Actor"]
    Widget1 --> Actor4["Actor"]
```

This hierarchy enables several key features:
- **Transformation inheritance**: Children are drawn in their parent's coordinate system [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:56-60]().
- **Event propagation**: Input events flow down and up the hierarchy [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:126-137]().
- **Depth sorting**: Z-index determines draw order and event priority [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:32-33]().
- **Component composition**: Complex UI elements are built by combining Actors.

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:51-65](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:41-58](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:30-35]()

## Stage

The `Stage` class serves as the container for all Actors in the scene and coordinates several critical functions:

1. **Viewport management**: Handles screen-to-stage coordinate conversions [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:53-54]().
2. **Input processing**: Distributes input events to appropriate Actors [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:56-59]().
3. **Drawing**: Calls draw methods on all visible Actors [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:124-137]().
4. **Acting**: Updates all Actors each frame [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:172-180]().
5. **Focus management**: Tracks keyboard, scroll, and touch focus [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:81-82]().

### Stage Setup and Integration

To use a `Stage`, you must provide it with a `Viewport` and a `Batch`. If not provided, it defaults to a `ScalingViewport` and `SpriteBatch` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:92-96]().

```mermaid
sequenceDiagram
    participant Game as "Game Class"
    participant Stage as "Stage"
    participant GdxInput as "Gdx.input"
    participant Batch as "Batch"
    
    Game->>Stage: new Stage(viewport, batch)
    Game->>GdxInput: setInputProcessor(stage)
    
    loop Every Frame
        Game->>Stage: act(delta)
        Stage->>Stage: root.act(delta)
        Game->>Stage: draw()
        Stage->>Batch: begin()
        Stage->>Batch: setProjectionMatrix(camera.combined)
        Stage->>Stage: root.draw(batch, 1)
        Stage->>Batch: end()
    end
```

Key lifecycle methods of `Stage`:
- **`act(float delta)`**: Updates the root group and all its descendants [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:172-180]().
- **`draw()`**: Sets the batch projection matrix from the camera and triggers the recursive `draw` call on the `root` group [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:124-137]().
- **`addActor(Actor actor)`**: Delegates to `root.addActor(actor)` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:553-557]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:108-122](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:172-180]()

### Input Handling and Focus

The `Stage` implements `InputAdapter`, allowing it to receive input events directly from LibGDX. It converts screen coordinates to stage coordinates using its `Viewport` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:261-263]().

| Focus Type | Description | Key Functions |
| :--- | :--- | :--- |
| **Keyboard** | Receives all key events. | `setKeyboardFocus(Actor)` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:792-805]() |
| **Scroll** | Receives all mouse scroll events. | `setScrollFocus(Actor)` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:814-825]() |
| **Touch** | Tracks actors that received a `touchDown`. | `addTouchFocus(EventListener, ...)` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:835-846]() |

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:261-362](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:632-700]()

## Actor

The `Actor` class is the fundamental node of the Scene2D graph. It defines a rectangular area with a position, size, origin, scale, and rotation [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:41-43]().

### Actor Properties and Lifecycle

```mermaid
classDiagram
    class Actor {
        +float x, y
        +float width, height
        +float originX, originY
        +float scaleX, scaleY
        +float rotation
        +Color color
        +Touchable touchable
        +boolean visible
        +act(float delta)
        +draw(Batch batch, float parentAlpha)
        +hit(float x, float y, boolean touchable)
        +fire(Event event)
    }
```

- **`act(float delta)`**: Updates the actor's state and processes any attached `Actions` [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:103-124]().
- **`draw(Batch batch, float parentAlpha)`**: The default implementation does nothing; subclasses override this to render textures or shapes [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:96-97]().
- **`hit(float x, float y, boolean touchable)`**: Returns the deepest actor at the local coordinates, provided it is touchable and visible [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:555-562]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:70-85](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:555-562]()

### Event Propagation System

Events in Scene2D follow a two-phase propagation model: **Capture** and **Bubble** [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:126-137]().

```mermaid
flowchart TD
    Start["Actor.fire(event)"] --> CapturePhase["1. Capture Phase (Top-Down)"]
    CapturePhase --> CaptureListeners["Notify Stage.root down to Target Actor"]
    CaptureListeners --> BubblePhase["2. Bubble Phase (Bottom-Up)"]
    BubblePhase --> TargetNotify["Notify Target Actor"]
    TargetNotify --> BubbleUp{"event.getBubbles()?"}
    BubbleUp -- Yes --> NotifyAscendants["Notify Target.parent up to Stage.root"]
    BubbleUp -- No --> End["End Propagation"]
    NotifyAscendants --> End
```

- **Capture Listeners**: Triggered first, from the root down to the target. Useful for parents to intercept events before children [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:151-163]().
- **Regular Listeners**: Triggered after capture, from the target up to the root (if bubbling is enabled) [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:165-175]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:138-185](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:221-257]()

## Group

`Group` is an `Actor` that contains other actors. It handles the recursive propagation of `act` and `draw` calls to its children [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:30-36]().

### Child Management and Z-Order

Actors in a group have a Z-order based on their index in the `children` array. Actors added later are drawn on top of earlier actors [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:32-33]().

- **`addActor(Actor)`**: Adds a child to the group and sets its `parent` and `stage` [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:262-273]().
- **`removeActor(Actor)`**: Removes a child and clears its `parent` and `stage` [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:326-340]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:39-43](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:262-373]()

### Group Transformations

Groups can apply a coordinate transformation (rotation, scale, translation) to their children. If `transform` is `true`, the `Group` calculates a `computedTransform` matrix and applies it to the `Batch` before drawing children [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:56-60]().

- **Culling**: If a `cullingArea` is set, the group will skip drawing children that are entirely outside the specified rectangle [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:70-76]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:56-133](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:182-227]()

## Actions System

The `Action` system allows for time-based manipulation of Actors. Actions are updated during the `Actor.act(float)` call [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:103-119]().

### Common Action Types

LibGDX provides a wide variety of built-in actions, often accessed via the static `Actions` factory class.

| Category | Classes | Purpose |
| :--- | :--- | :--- |
| **Manipulation** | `MoveToAction`, `RotateByAction`, `ScaleToAction` | Change actor properties over time. |
| **Composition** | `SequenceAction`, `ParallelAction` | Chain actions or run them simultaneously. |
| **Control** | `DelayAction`, `RepeatAction`, `RunnableAction` | Logic control and task execution. |

### Pooling Actions

To avoid excessive garbage collection, actions should be pooled. The `Actor` class uses a static `PoolManager` to handle internal object pooling for rectangles and arrays [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:61-68]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:103-124](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:70-71]()

## Coordinate Systems

Scene2D involves three main coordinate spaces:
1. **Screen Coordinates**: Raw pixels, origin at top-left.
2. **Stage Coordinates**: Defined by the `Stage` viewport, origin at bottom-left.
3. **Local Coordinates**: Relative to an `Actor`'s position (0,0 is the actor's bottom-left), origin at bottom-left.

Actors provide utility methods for conversion:
- **`localToStageCoordinates(Vector2)`**: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:849-854]()
- **`stageToLocalCoordinates(Vector2)`**: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:862-867]()
- **`localToParentCoordinates(Vector2)`**: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:904-916]()

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:849-935](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:53-54]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/res/com/badlogic/gdx/utils/JsonReader.rl
- gdx/res/com/badlogic/gdx/utils/JsonSkimmer.rl
- gdx/res/com/badlogic/gdx/utils/PatternParser.rl
- gdx/res/com/badlogic/gdx/utils/XmlReader.rl
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/CheckBox.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Image.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ImageButton.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ImageTextButton.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/List.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ProgressBar.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Slider.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SplitPane.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextArea.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextButton.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Touchpad.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ArraySelection.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/Selection.java
- gdx/src/com/badlogic/gdx/utils/BaseJsonReader.java
- gdx/src/com/badlogic/gdx/utils/Json.java
- gdx/src/com/badlogic/gdx/utils/JsonMatcher.java
- gdx/src/com/badlogic/gdx/utils/JsonReader.java
- gdx/src/com/badlogic/gdx/utils/JsonSkimmer.java
- gdx/src/com/badlogic/gdx/utils/JsonString.java
- gdx/src/com/badlogic/gdx/utils/JsonValue.java
- gdx/src/com/badlogic/gdx/utils/JsonWriter.java
- gdx/src/com/badlogic/gdx/utils/PatternParser.java
- gdx/src/com/badlogic/gdx/utils/UBJsonReader.java
- gdx/src/com/badlogic/gdx/utils/UBJsonWriter.java
- gdx/src/com/badlogic/gdx/utils/XmlReader.java
- gdx/test/com/badlogic/gdx/utils/JsonMatcherTests.java
- gdx/test/com/badlogic/gdx/utils/JsonTest.java
- gdx/test/com/badlogic/gdx/utils/JsonValueTest.java
- tests/gdx-tests-android/assets-raw/skin/default-round-down.9.png
- tests/gdx-tests-android/assets-raw/skin/default-scroll.9.png
- tests/gdx-tests-android/assets-raw/skin/default.png
- tests/gdx-tests-android/assets-raw/skin/white.png
- tests/gdx-tests-android/assets/data/uiskin.atlas
- tests/gdx-tests-android/assets/data/uiskin.json
- tests/gdx-tests-android/assets/data/uiskin.png
- tests/gdx-tests/src/com/badlogic/gdx/tests/JsonTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SimpleStageCullingTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/StageTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/UBJsonTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/UITest.java

</details>



This page documents the standard UI components (widgets) available in LibGDX's Scene2D UI framework. These components are designed to create game interfaces and provide a variety of interactive elements for user input and information display. For information about the underlying Scene2D architecture, see [Scene2D Framework](), and for details about Stage and Actors that form the foundation, see [Stage and Actors]().

---

## Component Hierarchy

LibGDX's UI components inherit from a common hierarchy that extends `Actor` to create various interactive and display widgets. Most UI components extend the `Widget` class, which itself extends `Actor`. Some complex components, like `Button` and `Window`, extend `Table` to leverage its layout capabilities.

### Natural Language to Code Entity Mapping: Hierarchy
The following diagram maps high-level UI concepts to their specific class implementations in the `com.badlogic.gdx.scenes.scene2d.ui` package.

```mermaid
graph TD
    Actor["Actor (com.badlogic.gdx.scenes.scene2d.Actor)"] --> Widget["Widget (com.badlogic.gdx.scenes.scene2d.ui.Widget)"]
    Actor --> Group["Group (com.badlogic.gdx.scenes.scene2d.Group)"]
    Group --> Table["Table (com.badlogic.gdx.scenes.scene2d.ui.Table)"]
    Group --> WidgetGroup["WidgetGroup (com.badlogic.gdx.scenes.scene2d.ui.WidgetGroup)"]
    
    Widget --> Label["Label"]
    Widget --> TextField["TextField"]
    Widget --> SelectBox["SelectBox"]
    Widget --> ProgressBar["ProgressBar"]
    ProgressBar --> Slider["Slider"]
    
    Table --> Button["Button"]
    Button --> TextButton["TextButton"]
    Button --> CheckBox["CheckBox"]
    Button --> ImageButton["ImageButton"]
    Table --> Window["Window"]
    
    WidgetGroup --> ScrollPane["ScrollPane"]
```

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:68](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:43](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:34](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:52](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Slider.java:40](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:40](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:55]()

---

## Styling System

Each UI component uses style classes to define appearance. These style classes hold `Drawable`, `BitmapFont`, `Color`, and various graphical properties. The styles are typically loaded from a `Skin` resource that manages all UI assets and styles in a structured manner.

### Natural Language to Code Entity Mapping: Skin & Styles
This diagram illustrates how the `Skin` class aggregates resources and provides them to specific `Style` inner classes used by widgets.

```mermaid
graph LR
    Skin["Skin (com.badlogic.gdx.scenes.scene2d.ui.Skin)"] -- "get(name, type)" --> Style["Styleable Interface"]
    
    subgraph "Code Entities: Styles"
        ButtonStyle["Button.ButtonStyle"]
        LabelStyle["Label.LabelStyle"]
        TextFieldStyle["TextField.TextFieldStyle"]
        SliderStyle["Slider.SliderStyle"]
    end
    
    Style --> ButtonStyle
    Style --> LabelStyle
    Style --> TextFieldStyle
    Style --> SliderStyle

    ButtonStyle -- "uses" --> Drawable["com.badlogic.gdx.scenes.scene2d.utils.Drawable"]
    LabelStyle -- "uses" --> BitmapFont["com.badlogic.gdx.graphics.g2d.BitmapFont"]
    TextFieldStyle -- "uses" --> Color["com.badlogic.gdx.graphics.Color"]
```

A `Skin` supplies style instances by name or default, facilitating easy swapping or customization of the look of UI widgets [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:147-164]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:266-302](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:371-390](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:1104-1146](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:59-137]()

---

## Text Components

### Label

`Label` is a widget to display uneditable text, optionally with word wrapping and alignment [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:30-33]().

- **Rendering**: Backed by a `BitmapFontCache` for efficient text rendering [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:43]().
- **Alignment**: Supports horizontal and vertical alignment through `Align` constants [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:44-45]().
- **Wrapping**: Can enable word wrapping and ellipsis (`"..."`) for overflow text [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:46-51]().
- **Style**: Uses `Label.LabelStyle` defining `font`, `fontColor`, and `background` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:371-390]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:30-87](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:169-200]()

### TextField

`TextField` is a single-line text input widget that allows users to enter and edit text [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:52]().

- **Interaction**: Handles cursor positioning, selection, and keyboard navigation via a `TextFieldClickListener` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:160-163]().
- **Input Control**: Supports `TextFieldFilter` for character validation and `TextFieldListener` for change notifications [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:102-103]().
- **Password Mode**: Can mask input characters using `setPasswordMode(true)` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:606-614]().
- **Onscreen Keyboard**: Integrates with `OnscreenKeyboard` for mobile platforms [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:62-65]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:52-163](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:1104-1146]()

---

## Button Components

### Button

`Button` is a `Table` with a checked state and visual feedback based on interaction states [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:32-42]().

- **States**: Manages `up`, `down`, `over`, `checked`, `focused`, and `disabled` drawables [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:189-210]().
- **Events**: Fires a `ChangeEvent` when the checked state is toggled [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:122-127]().
- **Grouping**: Can be added to a `ButtonGroup` for radio-button behavior (mutually exclusive selection) [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:119]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:43-127](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:266-302]()

### Specialized Buttons

| Component | Description | Source |
|-----------|-------------|--------|
| `TextButton` | A button containing a `Label`. | [TextButton.java:29-54]() |
| `CheckBox` | A button with a checkbox image and a label. | [CheckBox.java:28-55]() |
| `ImageButton` | A button containing an `Image`. | [ImageButton.java:29-64]() |
| `ImageTextButton` | A button containing both an `Image` and a `Label`. | [ImageTextButton.java:29-55]() |

---

## Selection and Range Components

### SelectBox

`SelectBox` (drop-down list) allows selecting one value from a hidden list [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:46-54]().

- **Composition**: Internally uses a `SelectBoxScrollPane` and a `List` to show options when clicked [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:89-99]().
- **Selection**: Uses `ArraySelection` to track the chosen item [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:67-72]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:55-102](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:607-648]()

### Slider and ProgressBar

`ProgressBar` displays a value within a range. `Slider` extends it to add user interaction [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Slider.java:31-39]().

- **Logic**: Both use `min`, `max`, and `stepSize` to define valid values [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Slider.java:65-66]().
- **Slider Interaction**: Adds an `InputListener` to handle `touchDown` and `touchDragged` for changing the value [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Slider.java:68-101]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Slider.java:40-102](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ProgressBar.java:44-83]()

---

## Container Components

### ScrollPane

`ScrollPane` scrolls a single child actor using scrollbars or touch dragging [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:39-51]().

- **Flick Scroll**: Supports touch-based flicking with velocity and inertia [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:73-76]().
- **Culling**: Implements `Cullable` to avoid rendering children outside the scroll area [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:59]().
- **Layout**: The child is sized to its preferred size; scrollbars appear if it exceeds the pane's dimensions [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:40-43]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:52-110](),  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:238-260]()

### Window

`Window` is a `Table` that can be dragged and act as a modal dialog [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:35-39]().

- **Title Bar**: Features a `titleTable` containing a `titleLabel` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:49-51]().
- **Modal Behavior**: When `isModal` is true, it intercepts all input events to prevent interaction with underlying actors [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:122-189]().
- **Draggable**: Users can move the window by clicking and dragging the title bar [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:110-143]().

Sources:  
[gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:40-195]()

---

# Page: Advanced UI Components

# Advanced UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ButtonGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Dialog.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextTooltip.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Tooltip.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TooltipManager.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Tree.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java
- gdx/src/com/badlogic/gdx/utils/Timer.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ContainerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/DragAndDropTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GroupCullingTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ImageTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/LabelScaleTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/LabelTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ScrollPane2Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ScrollPaneScrollBarsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ScrollPaneTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TableLayoutTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TableTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TimerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TreeTest.java

</details>



This document explores the more complex UI components available in LibGDX's `scene2d.ui` package. While basic UI components cover elements like buttons, labels, and text fields, advanced components provide more sophisticated functionality for creating complex user interfaces, managing layouts, and handling user interactions like drag-and-drop or tooltips.

## Layout and Container Systems

Advanced layout in LibGDX is primarily handled by `Table`, which uses a cell-based constraint system, and specialized groups like `Container`, `HorizontalGroup`, and `VerticalGroup`.

### Table

The `Table` class is the most powerful layout widget in LibGDX. It sizes and positions children using table constraints [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:38-41]().

- **Cells**: Children added to a table are wrapped in a `Cell` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:14-14](). Constraints like `expand`, `fill`, `pad`, and `align` are set on the cell to control actor placement [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:81-145]().
- **Invalidation**: When constraints change, the table calls `invalidateHierarchy()` to trigger a layout recalculation in the next frame [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:154-154]().
- **Debug Rendering**: Table provides built-in debug lines to visualize cell boundaries and alignment [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:49-51]().

### Specialized Groups

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `Container` | A group with a single child that sizes and positions it using constraints. Lightweight alternative to a Table with one cell. | [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:20-20]() |
| `HorizontalGroup` | Lays out children side-by-side horizontally. Supports wrapping and reversing. | [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java:40-40]() |
| `VerticalGroup` | Lays out children top-to-bottom vertically. Supports wrapping and reversing. | [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java:40-40]() |

## ScrollPane

The `ScrollPane` is a container that allows scrolling through content that exceeds its visible bounds. It's essential for displaying large content areas in limited screen space.

### Key Features
- **Flick Scrolling**: Supports touch-based flicking with momentum [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:47-108]().
- **Culling**: Automatically avoids drawing children that are outside the visible scroll area [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:518-545]().
- **Scrollbars**: Supports fading scrollbars and customizable knob drawables via `ScrollPaneStyle`.

## Tree

The `Tree` component displays hierarchical data with expandable/collapsible nodes. Each node can have an icon, content actor, and child nodes [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Tree.java:38-45]().

### Node Structure and Selection
Nodes are managed via the `Tree.Node` class [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Tree.java:588-588](). Selection is handled by the `Selection` class, which supports single or multiple selection modes [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Tree.java:68-81]().

### Tree Class Relationship Diagram
```mermaid
classDiagram
    direction TB
    class Tree {
        <<WidgetGroup>>
        -Array rootNodes
        -Selection selection
        +add(Node)
        +insert(int, Node)
        +remove(Node)
    }
    class Node {
        -Actor actor
        -Array children
        -Node parent
        -boolean expanded
        +setExpanded(boolean)
    }
    class Selection {
        -Array items
        -boolean multiple
        +choose(T)
    }
    Tree "1" *-- "many" Node : "rootNodes"
    Node "1" *-- "many" Node : "children"
    Tree "1" o-- "1" Selection : "selection"
```
Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Tree.java:46-84](), [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/Selection.java:16-33]().

## Windows and Dialogs

`Window` is a resizable, movable container with a title [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Window.java:38-40](). `Dialog` extends `Window` to provide a modal popup with content and button tables.

- **Modal Behavior**: Dialogs can be set to modal, which blocks input to actors below the dialog [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Dialog.java:76-76]().
- **Result Handling**: Buttons in a Dialog can be associated with an object. When clicked, `result(Object)` is called, and the dialog is hidden [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Dialog.java:86-95]().
- **Focus Management**: Dialogs remember the previous keyboard and scroll focus and restore them when hidden [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Dialog.java:46-47]().

## DragAndDrop

The `DragAndDrop` class manages transfer of data between registered `Source` and `Target` actors [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:32-32]().

### Data Flow
1. **Source**: When a drag starts, the `Source` provides a `Payload` [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:65-65]().
2. **Payload**: Contains the `dragActor` (follows the cursor), `validDragActor`, and `invalidDragActor` [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:36-37]().
3. **Target**: As the cursor moves, `DragAndDrop` checks for a `Target` under the pointer [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:98-108](). If found, `target.drag(...)` is called to validate the drop [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:117-117]().
4. **Drop**: On release, if over a valid target, `target.drop(...)` is executed [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:159-159]().

### DragAndDrop Event Sequence
```mermaid
sequenceDiagram
    participant S as "Source (Source.java)"
    participant DND as "DragAndDrop (DragAndDrop.java)"
    participant T as "Target (Target.java)"
    
    S->>DND: dragStart(InputEvent)
    DND->>S: dragStart(event, x, y, pointer)
    Note over DND: Obtain Payload object
    loop Every Frame (drag)
        DND->>DND: hit(stageX, stageY)
        DND->>T: drag(source, payload, x, y, pointer)
        T-->>DND: isValidTarget (boolean)
    end
    DND->>T: drop(source, payload, x, y, pointer)
    T->>T: process dropped payload
    DND->>S: dragStop(event, x, y, pointer, payload, target)
```
Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/DragAndDrop.java:54-169]().

## Tooltips

Tooltips are actors that appear when the mouse hovers over a target actor for a specific duration.

- **TooltipManager**: Manages the timing and display of all tooltips, ensuring only one is visible at a time [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TooltipManager.java:24-28]().
- **TextTooltip**: A specialized tooltip that displays a label inside a background [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextTooltip.java:25-30]().
- **Lifecycle**: Tooltips use a `Timer` to manage the initial delay before appearing and the subsequent fade-out [gdx/src/com/badlogic/gdx/utils/Timer.java:26-30]().

## Performance and Culling

Advanced UI components are designed for efficiency:
- **Culling Area**: `Group` and `Container` support `setCullingArea(Rectangle)`. Actors outside this rectangle are not drawn [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:70-76](), [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:156-169]().
- **Pooling**: Classes like `Cell` and `InputEvent` are pooled via `PoolManager` to reduce GC pressure during layout updates and input processing [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:53-57](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:114-116]().
- **Transform**: Groups can disable transforms (`setTransform(false)`) to avoid expensive `Batch.flush()` calls and matrix multiplications if rotation/scaling is not needed [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:56-60]().

Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:48-128](), [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:518-545](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:36-133]().

---

# Page: Math and Physics

# Math and Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/math/Matrix4.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/distancefield/DistanceFieldGenerator.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/effects/DistanceFieldEffect.java
- gdx/src/com/badlogic/gdx/math/Affine2.java
- gdx/src/com/badlogic/gdx/math/MathUtils.java
- gdx/src/com/badlogic/gdx/math/Matrix3.java
- gdx/src/com/badlogic/gdx/math/Matrix4.java
- gdx/src/com/badlogic/gdx/math/Plane.java
- gdx/src/com/badlogic/gdx/math/Quaternion.java
- gdx/src/com/badlogic/gdx/math/Vector.java
- gdx/src/com/badlogic/gdx/math/Vector2.java
- gdx/src/com/badlogic/gdx/math/Vector3.java
- gdx/src/com/badlogic/gdx/math/Vector4.java
- gdx/test/com/badlogic/gdx/math/MathUtilsTest.java
- gdx/test/com/badlogic/gdx/math/Vector4Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Affine2Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MatrixJNITest.java

</details>



The LibGDX Math and Physics system provides essential utilities for game development, including linear algebra, geometry, collision detection, and physics extensions. These components form the foundation for implementing movement, physics simulations, transformations, and coordinate handling in both 2D and 3D games.

## Core Components Overview

The math system is designed for efficiency, utilizing a clean, chainable API and optimized internal structures like lookup tables for trigonometric functions.

```mermaid
graph TD
    A["Math System"] --> B["Vector Math"]
    A --> C["Matrix Math"]
    A --> D["Quaternions"]
    A --> E["Geometry & Shapes"]
    A --> F["Collision Detection"]
    A --> G["Physics Extensions"]
    
    B --> B1["Vector2"]
    B --> B2["Vector3"]
    B --> B3["Vector4"]
    
    C --> C1["Matrix3"]
    C --> C2["Matrix4"]
    C --> C3["Affine2"]
    
    E --> E1["Rectangle/Circle"]
    E --> E2["Polygon/Polyline"]
    E --> E3["Bezier/BSpline"]
    
    F --> F1["Intersector"]
    F --> F2["BoundingBox"]
    F --> F3["Frustum"]
    
    G --> G1["Box2D (2D)"]
    G --> G2["Bullet (3D)"]
```

Sources: 
- [gdx/src/com/badlogic/gdx/math/Vector2.java:26-37]()
- [gdx/src/com/badlogic/gdx/math/Vector3.java:26-40]()
- [gdx/src/com/badlogic/gdx/math/Matrix3.java:27-38]()
- [gdx/src/com/badlogic/gdx/math/Matrix4.java:29-87]()
- [gdx/src/com/badlogic/gdx/math/Quaternion.java:28-37]()
- [gdx/src/com/badlogic/gdx/math/MathUtils.java:25-54]()

## Vector and Matrix Math

LibGDX provides a comprehensive suite for linear algebra. Vectors (`Vector2`, `Vector3`, `Vector4`) and Matrices (`Matrix3`, `Matrix4`) are the primary entities for representing spatial data and transformations.

- **Vectors**: Implement the `Vector` interface, supporting common operations like `add`, `sub`, `scl`, `nor` (normalize), and `lerp` (linear interpolation) [gdx/src/com/badlogic/gdx/math/Vector.java:22-113](). `Vector2` handles 2D coordinates [gdx/src/com/badlogic/gdx/math/Vector2.java:35-37](), while `Vector3` handles 3D [gdx/src/com/badlogic/gdx/math/Vector3.java:30-34]().
- **Matrices**: `Matrix4` is a column-major 4x4 matrix typically used for 3D transforms [gdx/src/com/badlogic/gdx/math/Matrix4.java:21-29](). `Matrix3` is a 3x3 matrix useful for 2D transforms or normal matrices [gdx/src/com/badlogic/gdx/math/Matrix3.java:23-27]().
- **Affine2**: A specialized 3x3 matrix for efficient 2D transformations (translation, rotation, scale, shear) that assumes the last row is always (0, 0, 1) [gdx/src/com/badlogic/gdx/math/Affine2.java:23-29]().
- **MathUtils**: Provides fast trigonometric functions using lookup tables [gdx/src/com/badlogic/gdx/math/MathUtils.java:56-93]() and utility methods for random numbers, clamping, and interpolation [gdx/src/com/badlogic/gdx/math/MathUtils.java:25-38]().

For details, see [Vector and Matrix Math](#5.1).

## Collision Detection

Collision detection involves determining if two geometric entities intersect. LibGDX provides both primitive shape classes and high-level intersection utilities.

- **Shapes**: Primitive classes like `Rectangle`, `Circle`, `Polygon`, and `Ellipse` provide basic containment and overlap checks.
- **Bounding Volumes**: `BoundingBox` and `OrientedBoundingBox` are used for complex 3D objects.
- **Intersector**: A utility class containing static methods for complex intersection tests, such as ray-triangle or polygon overlaps.
- **Frustum**: Encapsulates the 6 planes of a camera view frustum to determine if an object is visible [gdx/src/com/badlogic/gdx/math/Plane.java:27-33]().
- **Plane**: Represents a 3D surface defined by a normal and distance from the origin [gdx/src/com/badlogic/gdx/math/Plane.java:24-36]().

For details, see [Collision Detection](#5.2).

## Geometry and Curves

Beyond simple shapes, LibGDX includes utilities for complex geometric operations and parametric curves.

- **Triangulation**: Classes like `DelaunayTriangulator` and `EarClippingTriangulator` convert polygons into triangles for rendering or physics.
- **Convex Hull**: Computes the smallest convex polygon that encloses a set of points.
- **Curves**: Support for `Bezier`, `BSpline`, and `CatmullRomSpline` allows for smooth pathing and interpolation in 2D and 3D space.
- **GeometryUtils**: Contains helper methods for calculating polygon area, centroids, and barycentric coordinates.

For details, see [Geometry and Curves](#5.3).

## Physics Extensions

While the core `math` package handles geometry, LibGDX provides two major extensions for rigid body dynamics and advanced physics simulation.

- **Box2D**: A 2D physics engine. It uses a `World` to manage `Body` objects, which are composed of `Fixture` shapes and connected by `Joint` constraints.
- **Bullet**: A 3D physics engine wrapper. It supports rigid body dynamics, soft body simulation, and advanced collision detection (ray casting, sweep tests).

For details, see [Physics Extensions](#5.4).

## Entity Mapping

The following diagram bridges mathematical concepts to their specific code implementations within the `com.badlogic.gdx.math` package.

```mermaid
graph LR
    subgraph "Linear_Algebra"
        V2["Vector2 (x, y)"]
        V3["Vector3 (x, y, z)"]
        M3["Matrix3 (3x3)"]
        M4["Matrix4 (4x4)"]
        Q["Quaternion (x, y, z, w)"]
    end

    subgraph "Spatial_Logic"
        PL["Plane (normal, d)"]
        FR["Frustum (6 planes)"]
        BB["BoundingBox (min, max)"]
    end

    subgraph "Calculations"
        MU["MathUtils (sin/cos tables)"]
        IS["Intersector (static tests)"]
    end

    V3 -- "mul(Matrix4)" --> M4
    V3 -- "dot(Plane)" --> PL
    M4 -- "extractFrustum()" --> FR
    IS -- "uses" --> BB
    MU -- "provides" --> Q
```

Sources:
- [gdx/src/com/badlogic/gdx/math/Vector3.java:547-550]()
- [gdx/src/com/badlogic/gdx/math/Matrix4.java:87-95]()
- [gdx/src/com/badlogic/gdx/math/Plane.java:35-36]()
- [gdx/src/com/badlogic/gdx/math/MathUtils.java:70-81]()
- [gdx/src/com/badlogic/gdx/math/Quaternion.java:121-130]()

## Implementation Details

| Class | Purpose | Primary Data Structure |
| :--- | :--- | :--- |
| `Vector2` | 2D Vector | `float x, y` [gdx/src/com/badlogic/gdx/math/Vector2.java:35-37]() |
| `Vector3` | 3D Vector | `float x, y, z` [gdx/src/com/badlogic/gdx/math/Vector3.java:30-34]() |
| `Matrix4` | 3D Transform | `float[16] val` [gdx/src/com/badlogic/gdx/math/Matrix4.java:87]() |
| `Matrix3` | 2D Transform | `float[9] val` [gdx/src/com/badlogic/gdx/math/Matrix3.java:38]() |
| `Affine2` | Optimized 2D | `float m00, m01, m02...` [gdx/src/com/badlogic/gdx/math/Affine2.java:32-33]() |
| `Quaternion` | 3D Rotation | `float x, y, z, w` [gdx/src/com/badlogic/gdx/math/Quaternion.java:33-36]() |
| `Plane` | 3D Surface | `Vector3 normal, float d` [gdx/src/com/badlogic/gdx/math/Plane.java:35-36]() |

Sources:
- [gdx/src/com/badlogic/gdx/math/Vector2.java:34-37]()
- [gdx/src/com/badlogic/gdx/math/Vector3.java:29-34]()
- [gdx/src/com/badlogic/gdx/math/Matrix4.java:87]()
- [gdx/src/com/badlogic/gdx/math/Matrix3.java:38]()
- [gdx/src/com/badlogic/gdx/math/Affine2.java:32-33]()
- [gdx/src/com/badlogic/gdx/math/Quaternion.java:33-36]()
- [gdx/src/com/badlogic/gdx/math/Plane.java:35-36]()

---

# Page: Vector and Matrix Math

# Vector and Matrix Math

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/math/Matrix4.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/distancefield/DistanceFieldGenerator.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/effects/DistanceFieldEffect.java
- gdx/src/com/badlogic/gdx/InputAdapter.java
- gdx/src/com/badlogic/gdx/InputMultiplexer.java
- gdx/src/com/badlogic/gdx/InputProcessor.java
- gdx/src/com/badlogic/gdx/input/RemoteSender.java
- gdx/src/com/badlogic/gdx/math/Affine2.java
- gdx/src/com/badlogic/gdx/math/Interpolation.java
- gdx/src/com/badlogic/gdx/math/MathUtils.java
- gdx/src/com/badlogic/gdx/math/Matrix3.java
- gdx/src/com/badlogic/gdx/math/Matrix4.java
- gdx/src/com/badlogic/gdx/math/Plane.java
- gdx/src/com/badlogic/gdx/math/Quaternion.java
- gdx/src/com/badlogic/gdx/math/Vector.java
- gdx/src/com/badlogic/gdx/math/Vector2.java
- gdx/src/com/badlogic/gdx/math/Vector3.java
- gdx/src/com/badlogic/gdx/math/Vector4.java
- gdx/test/com/badlogic/gdx/math/MathUtilsTest.java
- gdx/test/com/badlogic/gdx/math/Vector4Test.java
- tests/gdx-tests-android/assets/data/singleTextureAllAdditive.p
- tests/gdx-tests-android/assets/data/test.p
- tests/gdx-tests/src/com/badlogic/gdx/tests/Affine2Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Box2DTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/InterpolationTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/KinematicBodyTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/LifeCycleTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MatrixJNITest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MultitouchTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ParticleEmitterTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteCacheTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/box2d/Box2DTest.java

</details>



This page documents the vector and matrix mathematics components of LibGDX. These components provide the foundation for 2D and 3D transformations, collision detection, and physics calculations in games.

## Overview

LibGDX provides several classes for vector and matrix operations used in game development:

- Vector classes (`Vector2`, `Vector3`, `Vector4`)
- Matrix classes (`Matrix3`, `Matrix4`)
- Quaternion class for rotations
- Specialized classes like `Affine2` for 2D transformations
- Math utilities in `MathUtils`

All vector and matrix classes allow method chaining by returning a reference to itself, enabling concise and readable code [gdx/src/com/badlogic/gdx/math/Vector2.java:24-26](), [gdx/src/com/badlogic/gdx/math/Matrix4.java:21-28]().

### Code Entity Relationships

The following diagram maps the mathematical concepts to their specific class implementations within the `com.badlogic.gdx.math` package.

**Math Entity Graph**
```mermaid
graph TD
    subgraph "Vector Entities"
        V2["Vector2<br>2D vectors (x,y)"]
        V3["Vector3<br>3D vectors (x,y,z)"]
        V4["Vector4<br>4D vectors (x,y,z,w)"]
    end
    
    subgraph "Matrix Entities"
        M3["Matrix3<br>3x3 matrices for 2D"]
        M4["Matrix4<br>4x4 matrices for 3D"]
        A2["Affine2<br>Efficient 2D transforms"]
    end
    
    subgraph "Rotation & Interpolation"
        Q["Quaternion<br>3D rotations"]
        INT["Interpolation<br>Non-linear mapping"]
    end
    
    subgraph "Utility Support"
        MU["MathUtils<br>Fast math functions"]
    end
    
    V2 -- "mul(Matrix3)" --> M3
    V3 -- "mul(Matrix4)" --> M4
    V3 -- "rotate(Quaternion)" --> Q
    M3 -- "derived from" --> A2
    Q -- "toMatrix(Matrix4)" --> M4
    INT -- "used by" --> V2
    INT -- "used by" --> V3
```

Sources: [gdx/src/com/badlogic/gdx/math/Vector2.java:26-38](), [gdx/src/com/badlogic/gdx/math/Vector3.java:26-41](), [gdx/src/com/badlogic/gdx/math/Vector4.java:25-39](), [gdx/src/com/badlogic/gdx/math/Matrix3.java:27-38](), [gdx/src/com/badlogic/gdx/math/Matrix4.java:29-87](), [gdx/src/com/badlogic/gdx/math/Quaternion.java:28-37](), [gdx/src/com/badlogic/gdx/math/Interpolation.java:21-36](), [gdx/src/com/badlogic/gdx/math/MathUtils.java:25-30]()

## Vector Classes

LibGDX vectors implement the `Vector` interface, which defines standard operations like addition, subtraction, scaling, and interpolation [gdx/src/com/badlogic/gdx/math/Vector.java:22-113]().

### Vector2
`Vector2` encapsulates a 2D vector with `x` and `y` components [gdx/src/com/badlogic/gdx/math/Vector2.java:34-37](). It is primarily used for 2D positioning and physics in worlds like Box2D [tests/gdx-tests/src/com/badlogic/gdx/tests/Box2DTest.java:121-124]().

| Operation | Implementation | Description |
|-----------|----------------|-------------|
| Normalization | `nor()` | Scales to unit length [gdx/src/com/badlogic/gdx/math/Vector2.java:115-122]() |
| Dot Product | `dot(Vector2)` | Standard dot product [gdx/src/com/badlogic/gdx/math/Vector2.java:146-148]() |
| Distance | `dst(Vector2)` | Euclidean distance [gdx/src/com/badlogic/gdx/math/Vector2.java:204-208]() |
| Rotation | `rotateDeg(float)` | Rotates vector by degrees [gdx/src/com/badlogic/gdx/math/Vector2.java:292-294]() |

### Vector3
`Vector3` adds a `z` component [gdx/src/com/badlogic/gdx/math/Vector3.java:30-34](). It includes operations for 3D space such as the cross product (`crs`) [gdx/src/com/badlogic/gdx/math/Vector3.java:253-261]() and matrix transformations (`mul`) [gdx/src/com/badlogic/gdx/math/Vector3.java:464-468]().

### Vector4
`Vector4` provides `x, y, z, w` components [gdx/src/com/badlogic/gdx/math/Vector4.java:31-34](). It is frequently used for homogeneous coordinates or color representations (RGBA) in shaders.

Sources: [gdx/src/com/badlogic/gdx/math/Vector2.java:26-37](), [gdx/src/com/badlogic/gdx/math/Vector3.java:26-34](), [gdx/src/com/badlogic/gdx/math/Vector4.java:25-34](), [gdx/src/com/badlogic/gdx/math/Vector.java:22-113]()

## Matrix Classes

LibGDX matrices are stored in **column-major order** to match OpenGL's internal memory layout [gdx/src/com/badlogic/gdx/math/Matrix4.java:21-23]().

### Matrix3
A 3x3 matrix useful for 2D transformations (translation, rotation, scale) [gdx/src/com/badlogic/gdx/math/Matrix3.java:23-26](). 
- **Identity**: `idt()` [gdx/src/com/badlogic/gdx/math/Matrix3.java:62-74]().
- **Translation**: `setToTranslation(float x, float y)` [gdx/src/com/badlogic/gdx/math/Matrix3.java:201-218]().
- **Rotation**: `setToRotation(float degrees)` [gdx/src/com/badlogic/gdx/math/Matrix3.java:151-153]().

### Matrix4
A 4x4 matrix for 3D transformations. It contains 16 float values in a single array `val` [gdx/src/com/badlogic/gdx/math/Matrix4.java:87]().

| Transform Type | Method | Description |
|----------------|--------|-------------|
| **Perspective** | `setToProjection` | Perspective projection matrix [gdx/src/com/badlogic/gdx/math/Matrix4.java:446-449]() |
| **Orthographic** | `setToOrtho` | Parallel projection [gdx/src/com/badlogic/gdx/math/Matrix4.java:493-500]() |
| **View** | `setToLookAt` | Camera "look at" matrix [gdx/src/com/badlogic/gdx/math/Matrix4.java:536-541]() |
| **Translation** | `trn(Vector3)` | Post-multiplies translation [gdx/src/com/badlogic/gdx/math/Matrix4.java:335-340]() |

### Affine2
`Affine2` represents an affine transformation in 2D space [gdx/src/com/badlogic/gdx/math/Affine2.java:24](). It is more memory-efficient than `Matrix3` for operations that do not require full 3x3 general matrix math, specifically avoiding the third row of the matrix which is usually `[0, 0, 1]`.

Sources: [gdx/src/com/badlogic/gdx/math/Matrix3.java:23-38](), [gdx/src/com/badlogic/gdx/math/Matrix4.java:21-87](), [gdx/src/com/badlogic/gdx/math/Affine2.java:24-40]()

## Quaternions

Quaternions represent 3D rotations and are used to avoid "gimbal lock" [gdx/src/com/badlogic/gdx/math/Quaternion.java:23-27](). They allow for smooth interpolation between orientations using Spherical Linear Interpolation (`slerp`) [gdx/src/com/badlogic/gdx/math/Quaternion.java:537-540]().

**Rotation Data Flow**
```mermaid
graph LR
    subgraph "Input Formats"
        EUL["Euler Angles<br>(Yaw, Pitch, Roll)"]
        AXA["Axis-Angle<br>(Vector3, float)"]
    end
    
    subgraph "Processing"
        Q["Quaternion<br>(x, y, z, w)"]
    end
    
    subgraph "Output Formats"
        M4["Matrix4<br>(Rotation Matrix)"]
    end
    
    EUL -- "setEulerAngles()" --> Q
    AXA -- "setFromAxis()" --> Q
    Q -- "toMatrix()" --> M4
```

Sources: [gdx/src/com/badlogic/gdx/math/Quaternion.java:121-124](), [gdx/src/com/badlogic/gdx/math/Quaternion.java:87-94](), [gdx/src/com/badlogic/gdx/math/Quaternion.java:537-540]()

## MathUtils

`MathUtils` provides highly optimized math functions, often using lookup tables for speed (e.g., sine and cosine) [gdx/src/com/badlogic/gdx/math/MathUtils.java:21-24]().

- **Trigonometry**: `sin(float radians)` and `cos(float radians)` use a pre-calculated table `Sin.table` [gdx/src/com/badlogic/gdx/math/MathUtils.java:57-81]().
- **Random**: `random(int range)` and `random(float min, float max)` [gdx/src/com/badlogic/gdx/math/MathUtils.java:311-322]().
- **Clamping**: `clamp(float value, float min, float max)` restricts values to a range [gdx/src/com/badlogic/gdx/math/MathUtils.java:251-255]().
- **Interpolation**: Linear interpolation `lerp(float from, float to, float progress)` [gdx/src/com/badlogic/gdx/math/MathUtils.java:369-371]().

Sources: [gdx/src/com/badlogic/gdx/math/MathUtils.java:33-54](), [gdx/src/com/badlogic/gdx/math/MathUtils.java:73-81](), [gdx/src/com/badlogic/gdx/math/MathUtils.java:251-255]()

## Interpolation

The `Interpolation` class provides non-linear mapping of a linear `alpha` value (0-1) to an output value [gdx/src/com/badlogic/gdx/math/Interpolation.java:19-21]().

Common implementations include:
- `linear`: Standard linear mapping [gdx/src/com/badlogic/gdx/math/Interpolation.java:32-36]().
- `smooth`: Polynomial smoothstep ($3a^2 - 2a^3$) [gdx/src/com/badlogic/gdx/math/Interpolation.java:41-45]().
- `bounce`: Simulates bouncing behavior [gdx/src/com/badlogic/gdx/math/Interpolation.java:165-167]().
- `elastic`: Simulates an elastic spring [gdx/src/com/badlogic/gdx/math/Interpolation.java:157-159]().

Sources: [gdx/src/com/badlogic/gdx/math/Interpolation.java:19-63](), [gdx/src/com/badlogic/gdx/math/Interpolation.java:157-167]()

## Performance Considerations

### Reducing Garbage Collection
LibGDX math classes are designed to be mutable. To avoid excessive object creation and subsequent garbage collection, users should reuse existing instances and utilize the provided `set` methods [gdx/src/com/badlogic/gdx/math/Vector2.java:81-85](), [gdx/src/com/badlogic/gdx/math/Matrix4.java:128-130](). Classes like `Matrix4` also provide internal static temporaries like `tmpMat` for internal calculations to minimize allocation [gdx/src/com/badlogic/gdx/math/Matrix4.java:82]().

### Native Optimization
Some operations in `Matrix4` are optimized via JNI (Java Native Interface) to use platform-specific SIMD instructions where available, particularly for matrix multiplication [tests/gdx-tests/src/com/badlogic/gdx/tests/MatrixJNITest.java:1-40](). In GWT (Web) environments, these are emulated in Java [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/math/Matrix4.java:29-78]().

Sources: [gdx/src/com/badlogic/gdx/math/Matrix4.java:138-141](), [tests/gdx-tests/src/com/badlogic/gdx/tests/MatrixJNITest.java:1-40](), [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/math/Matrix4.java:29-78]()

---

# Page: Collision Detection

# Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/math/Circle.java
- gdx/src/com/badlogic/gdx/math/Ellipse.java
- gdx/src/com/badlogic/gdx/math/Frustum.java
- gdx/src/com/badlogic/gdx/math/Intersector.java
- gdx/src/com/badlogic/gdx/math/Polygon.java
- gdx/src/com/badlogic/gdx/math/Polyline.java
- gdx/src/com/badlogic/gdx/math/Rectangle.java
- gdx/src/com/badlogic/gdx/math/Shape2D.java
- gdx/src/com/badlogic/gdx/math/collision/BoundingBox.java
- gdx/src/com/badlogic/gdx/math/collision/OrientedBoundingBox.java
- gdx/src/com/badlogic/gdx/math/collision/Ray.java
- gdx/src/com/badlogic/gdx/math/collision/Segment.java
- gdx/src/com/badlogic/gdx/math/collision/Sphere.java
- gdx/src/com/badlogic/gdx/utils/Bits.java
- gdx/test/com/badlogic/gdx/math/IntersectorTest.java
- gdx/test/com/badlogic/gdx/math/Shape2DTest.java
- gdx/test/com/badlogic/gdx/math/collision/CollisionTest.java
- gdx/test/com/badlogic/gdx/utils/BitsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/system/BaseShadowSystem.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/system/ShadowSystem.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/AABBNearFarAnalyzer.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/AllLightFilter.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/BoundingSphereDirectionalAnalyzer.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/DirectionalAnalyzer.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/FixedShadowMapAllocator.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/FrustumLightFilter.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/LightFilter.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/NearFarAnalyzer.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/shadows/utils/ShadowMapAllocator.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/math/collision/OrientedBoundingBoxTest.java

</details>



This page documents LibGDX's collision detection capabilities, which provide tools for determining when and how geometric shapes intersect. The system supports both 2D and 3D collision testing with a focus on performance and ease of use. For related mathematics operations like vector and matrix calculations, see [Vector and Matrix Math](#5.1).

## Overview of Collision Detection in LibGDX

LibGDX provides a comprehensive set of classes and methods for collision detection, primarily through the `Intersector` class and various shape implementations. The collision detection system allows you to:

- Test if points are inside shapes.
- Detect overlaps between geometric shapes.
- Find intersections between lines, rays, and various shapes.
- Calculate distances between geometric objects.
- Obtain detailed collision information for physics simulations.

### Code Entity Relationship

The following diagram maps the high-level geometric concepts to their specific class implementations within the LibGDX `math` package.

```mermaid
graph TD
    A["Collision Detection System"]
    
    A --> B["2D Collision"]
    A --> C["3D Collision"]
    
    subgraph Shape2D_Entities["com.badlogic.gdx.math"]
        D["Shape2D Interface"]
        D --> D1["Rectangle"]
        D --> D2["Circle"] 
        D --> D3["Polygon"]
        D --> D4["Ellipse"]
        D --> D5["Polyline"]
    end
    
    subgraph Collision_Entities["com.badlogic.gdx.math.collision"]
        E1["BoundingBox"]
        E2["OrientedBoundingBox"]
        E3["Ray"]
        E5["Sphere"]
        E6["Segment"]
    end
    
    F["Intersector"]
    F --- B
    F --- C
```

Sources:
- [gdx/src/com/badlogic/gdx/math/Intersector.java:29-33]()
- [gdx/src/com/badlogic/gdx/math/Shape2D.java:19-20]()
- [gdx/src/com/badlogic/gdx/math/collision/BoundingBox.java:25-29]()
- [gdx/src/com/badlogic/gdx/math/collision/OrientedBoundingBox.java:25-47]()

## The Intersector Class

The `Intersector` class is the backbone of LibGDX's collision detection system, providing a rich collection of static methods for testing intersections between various geometric objects. It utilizes internal static temporary variables like `v0`, `v1`, and `v2` to minimize garbage collection during frequent math operations [gdx/src/com/badlogic/gdx/math/Intersector.java:37-39]().

```mermaid
classDiagram
    class Intersector {
        +static boolean isPointInTriangle(Vector2, Vector2, Vector2, Vector2)
        +static boolean isPointInPolygon(Array<Vector2>, Vector2)
        +static boolean intersectPolygons(Polygon, Polygon, Polygon)
        +static boolean overlaps(Circle, Circle)
        +static boolean intersectSegmentCircle(Vector2, Vector2, Circle, MTV)
        +static boolean intersectRayBounds(Ray, BoundingBox, Vector3)
        +static boolean intersectRayTriangle(Ray, Vector3, Vector3, Vector3, Vector3)
        +static boolean intersectRaySphere(Ray, Vector3, float, Vector3)
        +static float distanceSegmentPoint(Vector2, Vector2, Vector2)
        +static Vector2 nearestSegmentPoint(Vector2, Vector2, Vector2, Vector2)
    }
```

Sources:
- [gdx/src/com/badlogic/gdx/math/Intersector.java:33-41]()
- [gdx/src/com/badlogic/gdx/math/Intersector.java:52-842]()

### Key Features of Intersector

The `Intersector` class includes methods for:

1.  **Point-in-shape testing**:
    *   Checking if a point is inside a triangle [gdx/src/com/badlogic/gdx/math/Intersector.java:52-63](), polygon [gdx/src/com/badlogic/gdx/math/Intersector.java:108-120](), or other shapes.
    *   Determining which side of a line a point is on using `pointLineSide` [gdx/src/com/badlogic/gdx/math/Intersector.java:94-97]().

2.  **Line and ray intersections**:
    *   Ray-triangle [gdx/src/com/badlogic/gdx/math/Intersector.java:488-525](), ray-sphere [gdx/src/com/badlogic/gdx/math/Intersector.java:536-546](), ray-plane [gdx/src/com/badlogic/gdx/math/Intersector.java:422-435]() intersections.
    *   Segment-plane [gdx/src/com/badlogic/gdx/math/Intersector.java:80-89]() and segment-circle [gdx/src/com/badlogic/gdx/math/Intersector.java:294-312]() intersections.

3.  **Shape-to-shape intersections**:
    *   Polygon-polygon intersection with resulting intersection polygon using the Sutherland-Hodgman algorithm [gdx/src/com/badlogic/gdx/math/Intersector.java:149-215]().
    *   BoundingBox and OrientedBoundingBox intersections [gdx/src/com/badlogic/gdx/math/Intersector.java:355-395]().

4.  **Distance calculations**:
    *   Distance between points and lines [gdx/src/com/badlogic/gdx/math/Intersector.java:250-253]() or segments [gdx/src/com/badlogic/gdx/math/Intersector.java:256-263]().

Sources:
- [gdx/src/com/badlogic/gdx/math/Intersector.java:33-842]()

## 2D Collision Detection

### Shape2D Interface

The foundation of 2D collision detection is the `Shape2D` interface, which defines methods for testing if a point is inside a shape [gdx/src/com/badlogic/gdx/math/Shape2D.java:19-27]().

### 2D Shape Implementations

| Shape | Key Implementation | Collision Utilities |
| :--- | :--- | :--- |
| **Rectangle** | `x, y, width, height` [gdx/src/com/badlogic/gdx/math/Rectangle.java:32-33]() | `overlaps(Rectangle)`, `contains(Circle)` [gdx/src/com/badlogic/gdx/math/Rectangle.java:200-222]() |
| **Circle** | `x, y, radius` [gdx/src/com/badlogic/gdx/math/Circle.java:23-24]() | `overlaps(Circle)`, `contains(Circle)` [gdx/src/com/badlogic/gdx/math/Circle.java:169-187]() |
| **Polygon** | `localVertices`, `worldVertices` [gdx/src/com/badlogic/gdx/math/Polygon.java:21-22]() | `getTransformedVertices()`, `area()`, `contains(x, y)` [gdx/src/com/badlogic/gdx/math/Polygon.java:55-177]() |
| **Ellipse** | `x, y, width, height` [gdx/src/com/badlogic/gdx/math/Ellipse.java:27-28]() | `contains(x, y)`, `area()` [gdx/src/com/badlogic/gdx/math/Ellipse.java:99-187]() |

Sources:
- [gdx/src/com/badlogic/gdx/math/Rectangle.java:22-222]()
- [gdx/src/com/badlogic/gdx/math/Circle.java:22-187]()
- [gdx/src/com/badlogic/gdx/math/Polygon.java:19-177]()
- [gdx/src/com/badlogic/gdx/math/Ellipse.java:25-187]()

## 3D Collision Detection

### Bounding Volumes

#### BoundingBox
An axis-aligned bounding box (AABB) represented by a minimum and maximum `Vector3` [gdx/src/com/badlogic/gdx/math/collision/BoundingBox.java:25-39](). It includes utility methods for extension (`ext`) to encapsulate new points and containment checks [gdx/src/com/badlogic/gdx/math/collision/BoundingBox.java:208-211]().

#### OrientedBoundingBox (OBB)
Allows for bounding boxes that are rotated. It maintains a base `BoundingBox` and a `Matrix4` transform [gdx/src/com/badlogic/gdx/math/collision/OrientedBoundingBox.java:25-44]().
*   **Intersection**: Uses the Separating Axis Theorem (SAT) for intersection testing against other OBBs or AABBs [gdx/src/com/badlogic/gdx/math/collision/OrientedBoundingBox.java:195-244]().
*   **Transformation**: The `mul(Matrix4)` method applies transformations to the OBB, which is useful for moving objects in a 3D scene [gdx/src/com/badlogic/gdx/math/collision/OrientedBoundingBox.java:258-261]().

Sources:
- [gdx/src/com/badlogic/gdx/math/collision/BoundingBox.java:25-211]()
- [gdx/src/com/badlogic/gdx/math/collision/OrientedBoundingBox.java:25-261]()

### Frustum Intersection
The `Frustum` class defines a viewable region using six clipping planes (near, far, left, right, top, bottom) [gdx/src/com/badlogic/gdx/math/Frustum.java:28-46]().
*   **Update**: Planes are updated using an inverse projection-view matrix [gdx/src/com/badlogic/gdx/math/Frustum.java:62-78]().
*   **Point in Frustum**: `pointInFrustum(Vector3 point)` [gdx/src/com/badlogic/gdx/math/Frustum.java:84-90]().
*   **Sphere in Frustum**: `sphereInFrustum(Vector3 center, float radius)` [gdx/src/com/badlogic/gdx/math/Frustum.java:111-116]().
*   **Box in Frustum**: `boundsInFrustum(BoundingBox bounds)` [gdx/src/com/badlogic/gdx/math/Frustum.java:160-176]().

Sources:
- [gdx/src/com/badlogic/gdx/math/Frustum.java:45-176]()

## Intersection Data Flow

The following diagram illustrates how the `Intersector` class interacts with various math entities to perform collision checks.

```mermaid
flowchart LR
    subgraph Input_Entities["Math Entities"]
        Ray["Ray (origin, direction)"]
        BB["BoundingBox (min, max)"]
        OBB["OrientedBoundingBox (bounds, transform)"]
        Poly["Polygon (vertices)"]
    end

    subgraph Intersector_Logic["Intersector Class"]
        RayBox["intersectRayBounds()"]
        RayOBB["intersectRayOrientedBounds()"]
        PolyPoly["intersectPolygons()"]
        PointPoly["isPointInPolygon()"]
    end

    subgraph Output_Results["Collision Results"]
        IntersectionPoint["Intersection Vector3"]
        OverlapPoly["Overlap Polygon"]
        BooleanResult["Boolean (True/False)"]
    end

    Ray --> RayBox
    BB --> RayBox
    RayBox --> IntersectionPoint
    
    Ray --> RayOBB
    OBB --> RayOBB
    RayOBB --> BooleanResult

    Poly --> PolyPoly
    PolyPoly --> OverlapPoly
    
    Poly --> PointPoly
    PointPoly --> BooleanResult
```

Sources:
- [gdx/src/com/badlogic/gdx/math/Intersector.java:108-120]()
- [gdx/src/com/badlogic/gdx/math/Intersector.java:155-215]()
- [gdx/src/com/badlogic/gdx/math/Intersector.java:562-655]()

## Performance Considerations

*   **Temporary Objects**: `Intersector` uses static final temporary vectors (e.g., `v0`, `v1`, `v2`) to avoid frequent allocation and garbage collection [gdx/src/com/badlogic/gdx/math/Intersector.java:37-39]().
*   **Fast Methods**: Methods like `intersectRayBoundsFast` provide quick boolean results by avoiding expensive square root or division operations required for exact intersection points [gdx/src/com/badlogic/gdx/math/Intersector.java:659-700]().
*   **Dirty Flags**: `Polygon` uses a `dirty` flag to only recalculate world vertices when local properties like rotation or scale change, saving CPU cycles [gdx/src/com/badlogic/gdx/math/Polygon.java:27-57]().

Sources:
- [gdx/src/com/badlogic/gdx/math/Intersector.java:37-41]()
- [gdx/src/com/badlogic/gdx/math/Polygon.java:27-57]()
- [gdx/src/com/badlogic/gdx/math/Intersector.java:659-700]()

---

# Page: Geometry and Curves

# Geometry and Curves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TextureUnpacker.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshPartBuilder.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/ModelBuilder.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/shapebuilders/RenderableShapeBuilder.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/shapebuilders/SphereShapeBuilder.java
- gdx/src/com/badlogic/gdx/math/BSpline.java
- gdx/src/com/badlogic/gdx/math/Bezier.java
- gdx/src/com/badlogic/gdx/math/CatmullRomSpline.java
- gdx/src/com/badlogic/gdx/math/ConvexHull.java
- gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java
- gdx/src/com/badlogic/gdx/math/GeometryUtils.java
- gdx/src/com/badlogic/gdx/math/Path.java
- gdx/src/com/badlogic/gdx/math/ShewchukExactPredicates.java
- gdx/src/com/badlogic/gdx/net/HttpParametersUtils.java
- gdx/test/com/badlogic/gdx/math/BSplineTest.java
- gdx/test/com/badlogic/gdx/math/BezierTest.java
- gdx/test/com/badlogic/gdx/math/ConvexHullTest.java
- gdx/test/com/badlogic/gdx/math/DelaunayTriangulatorTest.java
- gdx/test/com/badlogic/gdx/math/PolygonTest.java
- gdx/test/com/badlogic/gdx/math/ShewchukExactPredicatesTest.java
- gdx/test/fixtures/README.md
- gdx/test/fixtures/incircle.txt
- gdx/test/fixtures/insphere.txt
- gdx/test/fixtures/orient2d.txt
- tests/gdx-tests/src/com/badlogic/gdx/tests/DelaunayTriangulatorTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PathTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PixmapPackerIOTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BasicShapesTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/MeshBuilderTest.java

</details>



LibGDX provides a comprehensive suite of mathematical utilities for geometric computation, 3D mesh construction, and curve interpolation. These tools range from low-level geometric predicates in `GeometryUtils` to advanced triangulation algorithms, procedural mesh builders, and parametric splines.

## Geometric Utilities

The core of geometric operations resides in `GeometryUtils`, which provides static methods for triangle analysis and barycentric coordinate transformations.

### Triangle Analysis
`GeometryUtils` includes methods to calculate properties of triangles, such as centroids and circumcenters.
*   **Barycentric Coordinates**: `toBarycoord` computes the weights for a point relative to triangle vertices [gdx/src/com/badlogic/gdx/math/GeometryUtils.java:43-56](). `fromBarycoord` performs the inverse, interpolating values (like position or color) across the triangle surface [gdx/src/com/badlogic/gdx/math/GeometryUtils.java:65-70]().
*   **Circumcenter/Radius**: Essential for Delaunay algorithms, `triangleCircumcenter` finds the center of the circle passing through all three vertices [gdx/src/com/badlogic/gdx/math/GeometryUtils.java:125-136]().
*   **Colinearity**: `colinear` checks if three points lie on the same line within a rounding error [gdx/src/com/badlogic/gdx/math/GeometryUtils.java:111-116]().
*   **Roots**: `lowestPositiveRoot` solves quadratic equations $ax^2 + bx + c = 0$ to find the first positive intersection, commonly used in ray-casting [gdx/src/com/badlogic/gdx/math/GeometryUtils.java:85-109]().

Sources: [gdx/src/com/badlogic/gdx/math/GeometryUtils.java:20-136]()

### Geometric Algorithms Data Flow

The following diagram illustrates how raw point data is processed by various geometric processors to produce higher-level structures like hulls or meshes.

**Geometric Processing Pipeline**
```mermaid
graph TD
    "FloatArray (Points)" --> "ConvexHull.computePolygon()"
    "FloatArray (Points)" --> "DelaunayTriangulator.computeTriangles()"
    
    subgraph "ConvexHull Logic"
        "ConvexHull.computePolygon()" --> "ConvexHull.sort()"
        "ConvexHull.sort()" --> "ConvexHull.ccw()"
        "ConvexHull.ccw()" --> "FloatArray (Hull Polygon)"
    end
    
    subgraph "Delaunay Logic"
        "DelaunayTriangulator.computeTriangles()" --> "DelaunayTriangulator.sort()"
        "DelaunayTriangulator.sort()" --> "DelaunayTriangulator.circumCircle()"
        "DelaunayTriangulator.circumCircle()" --> "ShortArray (Triangle Indices)"
    end

    "FloatArray (Hull Polygon)" --> "Rendering / Physics"
    "ShortArray (Triangle Indices)" --> "Mesh Generation"
```
Sources: [gdx/src/com/badlogic/gdx/math/ConvexHull.java:33-86](), [gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java:48-160]()

## Advanced Geometric Processors

### Convex Hull
The `ConvexHull` class implements **Andrew's Monotone Chain algorithm** (aka Andrew's algorithm) to find the smallest convex polygon containing a set of points [gdx/src/com/badlogic/gdx/math/ConvexHull.java:23-25]().
*   **Usage**: `computePolygon` returns the vertices of the hull in counter-clockwise order [gdx/src/com/badlogic/gdx/math/ConvexHull.java:50-86]().
*   **Performance**: Requires sorting points by X-coordinate first. If points are not pre-sorted, it performs an internal sort using `quicksortStack` [gdx/src/com/badlogic/gdx/math/ConvexHull.java:169-191]().

### Delaunay Triangulator
`DelaunayTriangulator` produces a triangulation such that no point is inside the circumcircle of any triangle [gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java:21-24]().
*   **Implementation**: Adapted from Paul Bourke's algorithm, it uses a "super-triangle" approach to iteratively add points into the mesh [gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java:79-126]().
*   **Precision**: Utilizes `ShewchukExactPredicates` for robust in-circle and orientation tests to handle floating-point precision issues [gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java:36]().

Sources: [gdx/src/com/badlogic/gdx/math/ConvexHull.java:25-154](), [gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java:24-158]()

## Procedural Mesh Construction

LibGDX provides a powerful 3D geometry generation system through `MeshBuilder` and `ModelBuilder`. These classes allow developers to build complex meshes part-by-part.

### MeshBuilder and Shape Builders
`MeshBuilder` implements the `MeshPartBuilder` interface, providing low-level methods to add vertices and indices [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java:53](). 

Key features include:
*   **Vertex Management**: Handles vertex attributes (Position, Normal, Color, UV) and transforms them via `positionTransform` and `normalTransform` [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java:114-115]().
*   **Primitive Support**: Provides methods for `line`, `triangle`, and `rect` primitives [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshPartBuilder.java:128-150]().
*   **Shape Delegation**: Internal shape builders (like `SphereShapeBuilder`, `BoxShapeBuilder`, `CylinderShapeBuilder`) use `MeshPartBuilder` to generate standard 3D primitives [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java:27-34]().

### ModelBuilder
`ModelBuilder` is a higher-level orchestrator that manages multiple `MeshBuilder` instances to create a complete `Model` [gdx/src/com/badlogic/gdx/graphics/g3d/utils/ModelBuilder.java:41-43](). It manages the lifecycle of `Node` and `NodePart` objects [gdx/src/com/badlogic/gdx/graphics/g3d/utils/ModelBuilder.java:104-136]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java:48-116](), [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshPartBuilder.java:31-150](), [gdx/src/com/badlogic/gdx/graphics/g3d/utils/ModelBuilder.java:34-170]()

## Curves and Splines

LibGDX implements the `Path<T>` interface for parametric curves, allowing for position and derivative (velocity) sampling at a given time `t` (normalized 0 to 1).

### Curve Types

| Class | Description | Implementation Details |
| :--- | :--- | :--- |
| `Bezier` | Parametric Bezier curves | Supports Linear (1st deg), Quadratic (2nd deg), and Cubic (3rd deg) [gdx/src/com/badlogic/gdx/math/Bezier.java:24-115](). |
| `BSpline` | Basis Splines | Supports n-degree (typically cubic) continuous paths. Continuous splines loop back to the start [gdx/src/com/badlogic/gdx/math/BSpline.java:22-114](). |
| `CatmullRomSpline` | Catmull-Rom | A spline where the curve passes exactly through its control points [gdx/src/com/badlogic/gdx/math/CatmullRomSpline.java:20-55](). |

### Curve API Entities
The following diagram maps the relationship between the `Path` interface and its concrete spline implementations.

**Path and Spline Class Hierarchy**
```mermaid
classDiagram
    class Path~T~ {
        <<interface>>
        +valueAt(out, t)
        +derivativeAt(out, t)
        +approximate(v)
        +locate(v)
    }
    class Bezier~T~ {
        +Array points
        +linear(out, t, p0, p1, tmp)
        +quadratic(out, t, p0, p1, p2, tmp)
        +cubic(out, t, p0, p1, p2, p3, tmp)
    }
    class BSpline~T~ {
        +T[] controlPoints
        +int degree
        +boolean continuous
        +calculate(out, t, points, degree, continuous, tmp)
    }
    class CatmullRomSpline~T~ {
        +T[] controlPoints
        +boolean continuous
        +calculate(out, t, points, continuous, tmp)
    }

    Path <|.. Bezier
    Path <|.. BSpline
    Path <|.. CatmullRomSpline
```
Sources: [gdx/src/com/badlogic/gdx/math/Bezier.java:24](), [gdx/src/com/badlogic/gdx/math/BSpline.java:22](), [gdx/src/com/badlogic/gdx/math/CatmullRomSpline.java:20]()

### Spline Sampling and Derivatives
Splines allow calculating both the position and the tangent (derivative) at any point `t`.
*   **Position**: `valueAt(out, t)` calculates the interpolated vector at time $t$ [gdx/src/com/badlogic/gdx/math/Bezier.java:164-172]().
*   **Velocity**: `derivativeAt(out, t)` calculates the rate of change (tangent vector), useful for orienting objects along a path [gdx/src/com/badlogic/gdx/math/CatmullRomSpline.java:135-141]().
*   **Localization**: `approximate(v)` finds the value `t` for the point on the spline closest to a given spatial vector `v` [gdx/src/com/badlogic/gdx/math/CatmullRomSpline.java:171-173]().

Sources: [gdx/src/com/badlogic/gdx/math/GeometryUtils.java](), [gdx/src/com/badlogic/gdx/math/DelaunayTriangulator.java](), [gdx/src/com/badlogic/gdx/math/ConvexHull.java](), [gdx/src/com/badlogic/gdx/math/Bezier.java](), [gdx/src/com/badlogic/gdx/math/BSpline.java](), [gdx/src/com/badlogic/gdx/math/CatmullRomSpline.java](), [gdx/src/com/badlogic/gdx/graphics/g3d/utils/MeshBuilder.java](), [gdx/src/com/badlogic/gdx/graphics/g3d/utils/ModelBuilder.java]()

---

# Page: Physics Extensions

# Physics Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/JointDef.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/World.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/WorldManifold.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/joints/MotorJoint.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/joints/MotorJointDef.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/joints/WeldJointDef.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/org/jbox2d/dynamics/joints/MotorJoint.java
- extensions/gdx-box2d/gdx-box2d/jni/Box2D/CHANGES
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/Body.java
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/joints/WeldJoint.java
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/joints/WeldJointDef.java
- extensions/gdx-bullet/jni/swig-src/collision/classes.i
- extensions/gdx-bullet/jni/swig-src/collision/collision_wrap.cpp
- extensions/gdx-bullet/jni/swig-src/collision/collision_wrap.h
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/Collision.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/CollisionConstants.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/CollisionJNI.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/ICollide.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/btCompoundShapeChild.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/btDbvt.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/btDbvtAabbMm.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/btDbvtBroadphase.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/btDbvtNode.java
- extensions/gdx-bullet/jni/swig-src/collision/com/badlogic/gdx/physics/bullet/collision/btDbvtProxy.java
- extensions/gdx-bullet/jni/swig/collision/btDbvt.i
- extensions/gdx-bullet/jni/swig/collision/collision.i
- extensions/gdx-bullet/jni/swig/collision/gimpact.i
- extensions/gdx-bullet/jni/vs/gdxBullet/.vs/gdxBullet/v14/.suo
- extensions/gdx-bullet/jni/vs/gdxBullet/collision/collision.vcxproj
- extensions/gdx-bullet/jni/vs/gdxBullet/collision/collision.vcxproj.filters
- extensions/gdx-bullet/jni/vs/gdxBullet/collision/collision.vcxproj.user
- extensions/gdx-bullet/jni/vs/gdxBullet/dynamics/dynamics.vcxproj
- extensions/gdx-bullet/jni/vs/gdxBullet/dynamics/dynamics.vcxproj.filters
- extensions/gdx-bullet/jni/vs/gdxBullet/dynamics/dynamics.vcxproj.user
- extensions/gdx-bullet/jni/vs/gdxBullet/extras/extras.vcxproj
- extensions/gdx-bullet/jni/vs/gdxBullet/extras/extras.vcxproj.filters
- extensions/gdx-bullet/jni/vs/gdxBullet/extras/extras.vcxproj.user
- extensions/gdx-bullet/jni/vs/gdxBullet/gdxBullet/gdxBullet.vcxproj
- extensions/gdx-bullet/jni/vs/gdxBullet/gdxBullet/gdxBullet.vcxproj.filters
- extensions/gdx-bullet/jni/vs/gdxBullet/linearmath/linearmath.vcxproj
- extensions/gdx-bullet/jni/vs/gdxBullet/softbody/softbody.vcxproj
- tests/gdx-tests/src/com/badlogic/gdx/tests/BulletTestCollection.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BaseBulletTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BaseEntity.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BaseWorld.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletConstructor.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletEntity.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletWorld.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/CollisionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/CollisionWorldTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/ConstraintsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/ContactCallbackTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/ConvexHullTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/FrustumCullingTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/ImportTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/InternalTickTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/MeshShapeTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/RayCastTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/RayPickRagdollTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/ShootTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/SoftBodyTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/SoftMeshTest.java

</details>



LibGDX provides two primary physics extensions: **Box2D** for 2D rigid body simulation and **Bullet** for high-performance 3D physics. Both extensions utilize JNI (Java Native Interface) to wrap industry-standard C++ libraries, ensuring high performance while maintaining a Java-friendly API.

---

## Box2D (2D Physics)

Box2D is a feature-rich 2D rigid body physics engine. The LibGDX implementation wraps the C++ Box2D library and manages the lifecycle of native objects through a mix of JNI calls and Java-side pooling [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:52-55]().

### Core Components
- **World**: The container for the entire simulation. It manages memory for bodies, fixtures, and joints, and handles the physics time-stepping [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:52-55]().
- **Body**: Represents a rigid entity within the world. Bodies have properties like position, velocity, and `BodyType` (Static, Kinematic, or Dynamic) [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:178-188]().
- **Fixture**: Attaches a shape to a body for collision detection and adds material properties like density, friction, and restitution [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:206-211]().
- **Joints**: Constraints that connect two bodies. Supported types include `RevoluteJoint`, `PrismaticJoint`, `DistanceJoint`, `WeldJoint`, and `MotorJoint` [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:22-44]().

### Data Flow and Callbacks
Box2D uses JNI listeners to bridge native C++ events (like collisions) back to Java. The `CustomContactListener` class in the JNI layer maps native `BeginContact` and `EndContact` events to the Java `ContactListener` interface [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:117-157]().

### Box2D Architecture
| Class | Role | Key Native Interaction |
| :--- | :--- | :--- |
| `World` | Simulation Controller | Calls `Step`, manages `b2World` pointer [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:214-214]() |
| `Body` | Physics Entity | Manages `b2Body`, updates transforms [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:198-203]() |
| `Fixture` | Collision Geometry | Manages `b2Fixture`, handles material data [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:206-211]() |
| `ContactListener` | Event Handling | Receives JNI callbacks for collisions [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:117-157]() |

**Sources:** [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:22-223]()

---

## Bullet (3D Physics)

The Bullet extension is a comprehensive wrapper of the Bullet Physics SDK. It supports rigid body dynamics, soft body simulation, and advanced collision queries.

### Initialization and Lifecycle
Bullet must be initialized before use via `Bullet.init()`, which loads the necessary native binaries [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BaseBulletTest.java:55-64](). In a typical setup, a `BulletWorld` is created to encapsulate the collision configuration, dispatcher, broadphase, and constraint solver [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletWorld.java:40-48]().

### 3D Entity Mapping
The following diagram illustrates how Bullet's native C++ entities are mapped to LibGDX classes.

**Bullet Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Java_Space_(LibGDX)"
        A["BulletWorld"] --> B["BulletEntity"]
        B --> C["btRigidBody"]
        B --> D["ModelInstance"]
        A --> E["btCollisionWorld"]
        A --> F["DebugDrawer"]
    end

    subgraph "Native_Space_(Bullet_C++)"
        G["btDiscreteDynamicsWorld"]
        H["btRigidBody_Native"]
        I["btCollisionShape"]
    end

    E -- "JNI_Wrapper" --> G
    C -- "JNI_Wrapper" --> H
    H -- "Collision_Logic" --> I
```
**Sources:** [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletWorld.java:40-80](), [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletEntity.java:1-30]()

### Key Systems
- **Rigid Bodies**: Created using `btRigidBody`. They require a `btCollisionShape` (e.g., `btBoxShape`, `btSphereShape`, or `btCapsuleShape`) and a mass [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BaseBulletTest.java:120-122]().
- **Constraints**: Link bodies together. Examples include `btPoint2PointConstraint` for ball-and-socket joints and `btHingeConstraint` [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/RayPickRagdollTest.java:32-38]().
- **Soft Bodies**: Used for simulating deformable objects like cloth or ropes. These require a `btSoftRigidDynamicsWorld` and `btSoftBodyWorldInfo` [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/SoftBodyTest.java:63-77]().
- **Ray Casting**: Used to detect objects along a line segment. `collisionWorld.rayTest()` is used with a `ClosestRayResultCallback` to find the first object hit by a ray [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/RayPickRagdollTest.java:94-100]().

### Ray Casting and Picking Logic
The interaction between the camera's pick ray and the Bullet collision world is a common pattern for 3D interaction.

**Ray Picking Sequence**
```mermaid
sequenceDiagram
    participant U as "User Input"
    participant C as "PerspectiveCamera"
    participant W as "BulletWorld"
    participant CB as "ClosestRayResultCallback"
    
    U->>C: "getPickRay(screenX, screenY)"
    C-->>U: "Ray (origin, direction)"
    U->>CB: "new ClosestRayResultCallback(origin, target)"
    U->>W: "collisionWorld.rayTest(origin, target, CB)"
    W->>CB: "hasHit()"
    alt Object Hit
        CB->>W: "getCollisionObject()"
        W-->>U: "btRigidBody"
    end
```
**Sources:** [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/RayPickRagdollTest.java:91-118]()

### Advanced Collision Shapes
For complex geometry, Bullet provides specialized shapes:
- **btBvhTriangleMeshShape**: Used for static environment meshes (optimized via a Bounding Volume Hierarchy) [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/MeshShapeTest.java:47-49]().
- **btConvexHullShape**: Used for dynamic objects that require a simplified convex shell around a point cloud [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/FrustumCullingTest.java:83-85]().
- **btCompoundShape**: Allows combining multiple child shapes into a single collision object [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/FrustumCullingTest.java:86-88]().

---

## Comparison Table: Box2D vs. Bullet

| Feature | Box2D | Bullet |
| :--- | :--- | :--- |
| **Dimensions** | 2D | 3D (and 2D via constraints) |
| **Simulation Type** | Rigid Body | Rigid Body, Soft Body, Multi-body |
| **Coordinate System** | Meters/Seconds/Radians | Units/Seconds/Radians |
| **Culling Support** | Frustum via AABB | Frustum via `btGhostObject` [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/FrustumCullingTest.java:75-97]() |
| **Debug Rendering** | `Box2DDebugRenderer` | `DebugDrawer` [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletWorld.java:41]() |

**Sources:** [extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java:52-55](), [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/BulletWorld.java:105-107](), [tests/gdx-tests/src/com/badlogic/gdx/tests/bullet/FrustumCullingTest.java:45-55]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/utils/Array.java
- gdx/src/com/badlogic/gdx/utils/ArrayMap.java
- gdx/src/com/badlogic/gdx/utils/BooleanArray.java
- gdx/src/com/badlogic/gdx/utils/ByteArray.java
- gdx/src/com/badlogic/gdx/utils/CharArray.java
- gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java
- gdx/src/com/badlogic/gdx/utils/FloatArray.java
- gdx/src/com/badlogic/gdx/utils/IdentityMap.java
- gdx/src/com/badlogic/gdx/utils/IntArray.java
- gdx/src/com/badlogic/gdx/utils/IntFloatMap.java
- gdx/src/com/badlogic/gdx/utils/IntIntMap.java
- gdx/src/com/badlogic/gdx/utils/IntMap.java
- gdx/src/com/badlogic/gdx/utils/IntSet.java
- gdx/src/com/badlogic/gdx/utils/LongArray.java
- gdx/src/com/badlogic/gdx/utils/LongMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectFloatMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectIntMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectSet.java
- gdx/src/com/badlogic/gdx/utils/OrderedMap.java
- gdx/src/com/badlogic/gdx/utils/OrderedSet.java
- gdx/src/com/badlogic/gdx/utils/ShortArray.java
- gdx/src/com/badlogic/gdx/utils/SnapshotArray.java

</details>



The LibGDX Utilities package (`com.badlogic.gdx.utils`) provides a comprehensive set of helper classes designed to optimize and simplify common programming tasks in game development. These utilities cover specialized collections, serialization frameworks, asset management, particle systems, and tiled map support. They are tailored for high performance and cross-platform compatibility, ensuring efficient use of memory and CPU across desktop, mobile, and web platforms.

This page gives a high-level overview of the utility subsystems and their interrelations. Detailed explanations and usage guides for each are provided in dedicated child pages.

---

## 6.1 Collections

LibGDX offers an extensive suite of custom collection classes optimized for game development. They are designed to avoid the boxing/unboxing overhead of standard Java collections for primitive types, and to provide fast predictable iteration and modification behaviors.

### Key Features of LibGDX Collections

- **Primitive Collections:** Includes arrays and maps for primitive types such as `IntArray`, `FloatArray`, `LongArray`, `IntIntMap`, `IntFloatMap`, `ObjectIntMap`, and others.
- **Object Collections:** Generic implementations like `Array<T>`, `ObjectMap<K, V>`, and `ObjectSet<T>` providing unordered or ordered collections.
- **Specialized Collections:** Classes such as `SnapshotArray` and `DelayedRemovalArray` support safe modification during iteration.

### Conceptual Diagram of Collections

```mermaid
classDiagram
    class Array~T~ {
        +T[] items
        +int size
        +boolean ordered
        +add()
        +removeIndex()
        +get()
    }
    class IntArray {
        +int[] items
        +int size
        +boolean ordered
        +add()
        +removeIndex()
        +get()
    }
    class FloatArray {
        +float[] items
        +int size
        +boolean ordered
    }
    class ObjectMap~K,V~ {
        +int size
        +K[] keyTable
        +V[] valueTable
        +put()
        +get()
    }
    class IntIntMap {
        +int[] keyTable
        +int[] valueTable
        +put()
        +get()
    }
    class ObjectSet~T~ {
        +T[] keyTable
        +add()
        +contains()
    }
    class SnapshotArray~T~ {
        +begin()
        +end()
        +snapshot
    }
    class DelayedRemovalArray~T~ {
        +begin()
        +end()
        +delayed removal logic
    }

    Array~T~ <|-- SnapshotArray~T~
    Array~T~ <|-- DelayedRemovalArray~T~
```

### Design Highlights

- Collections like `Array<T>` offer both *ordered* and *unordered* modes. Unordered arrays eliminate costly memory copies on removal by swapping with the last element.
- Maps such as `ObjectMap<K,V>` use **linear probing** with **Fibonacci hashing** to minimize collisions and improve lookup speed.
- Primitive specialized collections avoid boxing, enabling better memory and performance characteristics.
- `SnapshotArray` and `DelayedRemovalArray` provide safe iteration with concurrent modifications by snapshotting or delaying removals respectively.

For comprehensive API details and usage patterns, see the child page [Collections](#6.1).

Sources:  
- [gdx/src/com/badlogic/gdx/utils/Array.java:27-36]()  
- [gdx/src/com/badlogic/gdx/utils/IntArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/FloatArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:25-39]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectSet.java:25-40]()

---

## 6.2 Serialization

Serialization utilities in LibGDX support JSON and XML formats, facilitating conversion between Java objects and data representations for storage or transmission.

### JSON Framework

- Core classes include `Json`, `JsonValue`, `JsonReader`, and `JsonWriter`.
- `JsonReader` parses raw JSON text into a tree of `JsonValue` nodes, representing arrays, objects, and primitive values.
- `Json` handles high-level serialization and deserialization with optional configuration for custom serializers.
- Supports advanced features like reading/writing UBJSON (binary JSON).
- Used extensively for data-driven game configuration and saving.

### XML Processing

- `XmlReader` provides a simple DOM-style parser with methods to access elements and attributes.
- Targets lightweight parsing scenarios such as loading tiled map assets and UI skinning resources.

### Serialization Data Flow

```mermaid
flowchart LR
    JsonReader["JsonReader.parse()"] --> JsonValue["JsonValue (tree node)"]
    JsonValue --> Json["Json.toJson() / fromJson()"]
    Json --> JsonWriter["JsonWriter.write()"]
    JsonValue -.-> PrimitiveData["Primitives & Collections"]

    subgraph Serialization_System
        JsonReader
        JsonValue
        Json
        JsonWriter
    end
```

The above flow illustrates parsing JSON text into an in-memory structure (`JsonValue`), then serializing/deserializing to/from Java objects through `Json`.

For detailed mechanisms, customization, and Skin resource integration, see the child page [Serialization](#6.2).

Sources:  
- [gdx/src/com/badlogic/gdx/utils/Json.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonReader.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonValue.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonWriter.java]()

---

## 6.3 Asset Management

LibGDX’s `AssetManager` abstracts asynchronous loading and management of game assets such as textures, fonts, sounds, and skins.

### AssetManager Features:

- **Asynchronous Loading:** Non-blocking load() calls with progress tracking for smooth startup/loading screens.
- **Dependency Resolution:** Automatically loads dependencies between assets (e.g., a Skin’s TextureAtlas).
- **Asset Loaders:** Uses specific `AssetLoader` instances to handle various formats.
- **Reference Counting:** Ensures assets are kept in memory as long as needed and disposed when no longer referenced.

This utility is critical for efficiently managing memory and load times in games with numerous resources.

For detailed concepts, supported asset types, and loader implementation, see the child page [Asset Management](#6.3).

Sources:  
- (Note: AssetManager code not provided in snippets, refer to LibGDX repo)

---

## 6.4 Particle Systems

LibGDX supports sophisticated particle effects in both 2D and 3D, facilitating rich visual effects like smoke, fire, and explosions.

### 2D Particles

- Main classes: `ParticleEffect`, `ParticleEmitter`, `ParticleEffectPool`.
- Particles are described using configuration files, supporting varied behaviors and animations.
- Emitters control particle emission, life cycle, and properties.

### 3D Particles

- Core classes: `ParticleController`, `ParticleSystem`.
- Supports billboard and point sprite batches for performance rendering.
- Modular design for complex particle behaviors combining multiple controllers.

Particle systems integrate with the rendering pipeline and can be pooled for memory efficiency.

For full API and usage examples, see the child page [Particle Systems](#6.4).

---

## 6.5 Tiled Maps

LibGDX provides a comprehensive framework for working with tiled maps created using the Tiled Map Editor.

### Tiled Map Support:

- Loaders for TMX (XML) and TMJ (JSON) formats via `TmxMapLoader` and `TmjMapLoader`.
- Supports tile layers, tile animations, and tile properties.
- Handles diverse map objects for scripting and gameplay logic.
- Offers multiple renderers for drawing tile maps efficiently.

This system enables rapid creation of complex 2D game worlds with flexible layer and object management.

For an in-depth guide, see the child page [Tiled Maps](#6.5).

---

## Utilities Overview Diagram: Concept to Code Entities

```mermaid
graph TD
    Utilities["LibGDX Utilities"] --> Collections["Collections (IntArray, ObjectMap, etc.)"]
    Utilities --> Serialization["Serialization (Json, JsonReader, Skin)"]
    Utilities --> AssetManagement["AssetManager"]
    Utilities --> ParticleSystems["Particle Systems (2D & 3D)"]
    Utilities --> TiledMaps["Tiled Map System"]

    Collections --> ArrayClass["Array.java"]
    Collections --> IntArrayClass["IntArray.java"]
    Collections --> FloatArrayClass["FloatArray.java"]
    Collections --> ObjectMapClass["ObjectMap.java"]

    Serialization --> JsonClass["Json.java"]
    Serialization --> JsonReaderClass["JsonReader.java"]
    Serialization --> JsonValueClass["JsonValue.java"]
    Serialization --> SkinClass["Skin (ui package)"]

    AssetManagement --> AssetManagerClass["AssetManager.java"]

    ParticleSystems --> ParticleEffect2D["ParticleEffect, ParticleEmitter"]
    ParticleSystems --> ParticleController3D["ParticleController, ParticleSystem"]

    TiledMaps --> TmxMapLoaderClass["TmxMapLoader.java"]
    TiledMaps --> TmjMapLoaderClass["TmjMapLoader.java"]
```

This diagram maps the major utility systems to their relevant code entities for easy navigation and understanding how the components relate.

---

## Performance Considerations

LibGDX Utilities are designed with the following performance optimizations:

- **Avoid Boxing:** Primitive type collections (`IntArray`, `FloatArray`, etc.) use raw arrays to eliminate boxing overhead [IntArray.java, FloatArray.java, LongArray.java].
- **Fibonacci Hashing:** Maps utilize Fibonacci hashing with linear probing to reduce collisions and improve lookup times [ObjectMap.java, IntIntMap.java].
- **Direct Array Access:** Collections expose their underlying arrays for direct iteration without method overhead [Array.java].
- **Safe Iteration Support:** Collections like `SnapshotArray` and `DelayedRemovalArray` enable safe modification during iteration without compromising performance.

---

For detailed technical and API documentation, consult the following child pages:

- [Collections](#6.1)
- [Serialization](#6.2)
- [Asset Management](#6.3)
- [Particle Systems](#6.4)
- [Tiled Maps](#6.5)

---

Sources:  
- [gdx/src/com/badlogic/gdx/utils/Array.java:27-36]()  
- [gdx/src/com/badlogic/gdx/utils/IntArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/FloatArray.java:23-29]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:25-39]()  
- [gdx/src/com/badlogic/gdx/utils/ObjectSet.java:25-40]()  
- [gdx/src/com/badlogic/gdx/utils/Json.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonReader.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonValue.java]()  
- [gdx/src/com/badlogic/gdx/utils/JsonWriter.java]()

---

# Page: Collections

# Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/math/FloatCounter.java
- gdx/src/com/badlogic/gdx/utils/Array.java
- gdx/src/com/badlogic/gdx/utils/ArrayMap.java
- gdx/src/com/badlogic/gdx/utils/BinaryHeap.java
- gdx/src/com/badlogic/gdx/utils/BooleanArray.java
- gdx/src/com/badlogic/gdx/utils/ByteArray.java
- gdx/src/com/badlogic/gdx/utils/CharArray.java
- gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java
- gdx/src/com/badlogic/gdx/utils/FloatArray.java
- gdx/src/com/badlogic/gdx/utils/IdentityMap.java
- gdx/src/com/badlogic/gdx/utils/IntArray.java
- gdx/src/com/badlogic/gdx/utils/IntFloatMap.java
- gdx/src/com/badlogic/gdx/utils/IntIntMap.java
- gdx/src/com/badlogic/gdx/utils/IntMap.java
- gdx/src/com/badlogic/gdx/utils/IntSet.java
- gdx/src/com/badlogic/gdx/utils/LongArray.java
- gdx/src/com/badlogic/gdx/utils/LongMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectFloatMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectIntMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectMap.java
- gdx/src/com/badlogic/gdx/utils/ObjectSet.java
- gdx/src/com/badlogic/gdx/utils/OrderedMap.java
- gdx/src/com/badlogic/gdx/utils/OrderedSet.java
- gdx/src/com/badlogic/gdx/utils/PerformanceCounter.java
- gdx/src/com/badlogic/gdx/utils/PerformanceCounters.java
- gdx/src/com/badlogic/gdx/utils/Queue.java
- gdx/src/com/badlogic/gdx/utils/ShortArray.java
- gdx/src/com/badlogic/gdx/utils/SnapshotArray.java
- gdx/test/com/badlogic/gdx/utils/QueueTest.java

</details>



LibGDX provides a set of custom collection classes in the `com.badlogic.gdx.utils` package that offer performance improvements and specialized behaviors compared to Java's standard collections. These collections are designed to avoid the boxing/unboxing overhead of Java's collections when working with primitive types and to provide specialized implementations optimized for the high-performance requirements of game development.

## Overview of LibGDX Collections

LibGDX collections are primarily focused on array-based and hash-table implementations that provide:

1. **Primitive type collections**: Specialized classes for `int`, `float`, `long`, `char`, `short`, `byte`, and `boolean` to avoid boxing/unboxing overhead.
2. **Support for ordered and unordered operations**: Unordered arrays allow for $O(1)$ removal by swapping with the last element [gdx/src/com/badlogic/gdx/utils/Array.java:27-29]().
3. **Fibonacci Hashing**: Maps and Sets use Fibonacci hashing to better distribute poor hash codes and reduce collisions [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:35-38]().
4. **Zero-Allocation Iteration**: Iterators are often cached or designed to minimize object creation during the main game loop.

### Core Collection Hierarchy

The following diagram maps the high-level collection categories to their specific code entities.

**Collection Entity Map**
```mermaid
graph TD
    A["LibGDX Collections"] --> B["Generic Collections"]
    A --> C["Primitive Collections"]
    A --> D["Special Purpose Collections"]
    
    subgraph "Object Based"
    B --> B1["Array<T>"]
    B --> B2["ObjectMap<K, V>"]
    B --> B3["ObjectSet<T>"]
    B --> B4["ObjectIntMap<K>"]
    B --> B5["ObjectFloatMap<K>"]
    B --> B6["ArrayMap<K, V>"]
    end
    
    subgraph "Primitive Specialized"
    C --> C1["IntArray / FloatArray / LongArray"]
    C --> C2["IntIntMap / IntFloatMap"]
    C --> C3["IntMap<V> / LongMap<V>"]
    C --> C4["IntSet"]
    C --> C5["CharArray / ShortArray / ByteArray / BooleanArray"]
    end
    
    subgraph "Game Loop Optimized"
    D --> D1["DelayedRemovalArray<T>"]
    D --> D2["SnapshotArray<T>"]
    D --> D3["OrderedMap / OrderedSet"]
    D --> D4["Queue<T>"]
    D --> D5["BinaryHeap"]
    end
```
Sources: [gdx/src/com/badlogic/gdx/utils/Array.java:30-40](), [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:41-41](), [gdx/src/com/badlogic/gdx/utils/IntIntMap.java:40-40](), [gdx/src/com/badlogic/gdx/utils/IntMap.java:41-41](), [gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java:21-25](), [gdx/src/com/badlogic/gdx/utils/IntArray.java:26-26](), [gdx/src/com/badlogic/gdx/utils/FloatArray.java:26-26]()

## Array Implementations

The `Array<T>` class is the core generic collection, providing a resizable array. LibGDX also provides parallel implementations for primitives.

### Key Features
- **Ordered vs Unordered**: If `ordered` is false, removal methods (like `removeIndex`) swap the last element into the removed slot, avoiding a memory copy ($O(1)$ removal) [gdx/src/com/badlogic/gdx/utils/Array.java:27-29]().
- **Direct Access**: The internal array `items` is public, allowing direct access for high-performance loops [gdx/src/com/badlogic/gdx/utils/Array.java:33-33]().
- **Resizing**: Default growth is approximately 1.75x to balance memory and performance [gdx/src/com/badlogic/gdx/utils/Array.java:119-119]().
- **Bulk Operations**: Multiple `add` methods exist to append up to 8 items simultaneously to reduce resize checks [gdx/src/com/badlogic/gdx/utils/Array.java:123-180]().

| Class | Underlying Type | Key Functionality |
| :--- | :--- | :--- |
| `Array<T>` | `T[]` | Generic object storage [gdx/src/com/badlogic/gdx/utils/Array.java:30-30]() |
| `IntArray` | `int[]` | Primitive ints, includes `incr` and `mul` [gdx/src/com/badlogic/gdx/utils/IntArray.java:190-202]() |
| `FloatArray` | `float[]` | Primitive floats, includes `incr` and `mul` [gdx/src/com/badlogic/gdx/utils/FloatArray.java:191-203]() |
| `LongArray` | `long[]` | Primitive longs [gdx/src/com/badlogic/gdx/utils/LongArray.java:26-26]() |

Sources: [gdx/src/com/badlogic/gdx/utils/Array.java:30-121](), [gdx/src/com/badlogic/gdx/utils/IntArray.java:26-79](), [gdx/src/com/badlogic/gdx/utils/FloatArray.java:26-79](), [gdx/src/com/badlogic/gdx/utils/LongArray.java:26-79]()

## Map and Set Implementations

LibGDX uses hash tables with **linear probing** and **backward shift removal** [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:35-38](). This is significantly more cache-friendly than the "chaining" approach used by `java.util.HashMap`.

### Fibonacci Hashing
To distribute hash codes across power-of-two table sizes, LibGDX uses Fibonacci hashing. The hash code is multiplied by a golden ratio constant (`0x9E3779B97F4A7C15L`) and then shifted [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:107-123]().

### Map Variety
LibGDX provides specific maps for primitive keys and values to eliminate the massive memory overhead of boxed types (`Integer`, `Float`, etc.).

**Map Data Flow**
```mermaid
graph LR
    Key["Key (Object/int/long)"] --> Hash["place(key)"]
    Hash --> Probe["Linear Probing"]
    Probe --> Found{"Key Match?"}
    Found -- Yes --> Return["Return Value"]
    Found -- No --> Empty{"Empty Slot?"}
    Empty -- Yes --> Insert["Insert/Return Null"]
    Empty -- No --> Probe
```
Sources: [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:121-135](), [gdx/src/com/badlogic/gdx/utils/IntIntMap.java:123-135](), [gdx/src/com/badlogic/gdx/utils/LongMap.java:124-136]()

### Specialized Maps
- **ObjectMap<K, V>**: Standard object-to-object map [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:41-41]().
- **IntIntMap**: Maps primitive `int` to primitive `int`. Includes a `zeroValue` field to handle the `0` key without extra logic [gdx/src/com/badlogic/gdx/utils/IntIntMap.java:40-47]().
- **ObjectIntMap<K>**: Maps objects to primitive `int`. Useful for counting or ID mapping [gdx/src/com/badlogic/gdx/utils/ObjectIntMap.java:41-41]().
- **IntFloatMap**: Maps primitive `int` to primitive `float`. Common in game logic for attributes [gdx/src/com/badlogic/gdx/utils/IntFloatMap.java:41-41]().
- **LongMap<V>**: Maps primitive `long` to objects [gdx/src/com/badlogic/gdx/utils/LongMap.java:41-41]().

## Special Purpose Collections

### DelayedRemovalArray
The `DelayedRemovalArray<T>` is critical for game systems where an entity might be removed while a loop is iterating over all entities (e.g., a bullet hitting a target during a physics update).
- `begin()`: Starts a "deferred" state where removals are queued [gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java:39-44]().
- `removeIndex()`: If iterating, adds the index to a list instead of removing immediately [gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java:55-74]().
- `end()`: Processes all queued removals [gdx/src/com/badlogic/gdx/utils/DelayedRemovalArray.java:79-100]().

### SnapshotArray
`SnapshotArray<T>` provides a different approach to modification during iteration. It provides an immutable "snapshot" of the items to iterate over, while allowing the backing array to be modified immediately [gdx/src/com/badlogic/gdx/utils/SnapshotArray.java:21-25]().

### OrderedMap and OrderedSet
Unlike `ObjectMap`, these maintain an `Array` of keys to preserve the insertion order during iteration [gdx/src/com/badlogic/gdx/utils/OrderedMap.java:26-30](). Iteration is significantly faster because it iterates over a contiguous array rather than probing a sparse hash table [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:32-33]().

### BinaryHeap
A min-heap or max-heap implementation used for priority queues, such as in pathfinding algorithms [gdx/src/com/badlogic/gdx/utils/BinaryHeap.java:24-28]().

## Performance Summary

| Feature | LibGDX Collection | Java Standard Collection |
| :--- | :--- | :--- |
| **Primitives** | No boxing (direct array storage) | Requires `Integer`, `Float`, etc. |
| **Iteration** | Fast (Direct field access) | Slower (Iterator objects) |
| **Memory** | Low (Single array/primitive arrays) | High (Entry objects, Wrapper objects) |
| **Removal** | $O(1)$ possible (unordered) | $O(n)$ (shifting) |
| **Hashing** | Fibonacci (Cache friendly) | Chaining (Pointer chasing) |

Sources: [gdx/src/com/badlogic/gdx/utils/Array.java:27-35](), [gdx/src/com/badlogic/gdx/utils/ObjectMap.java:25-40](), [gdx/src/com/badlogic/gdx/utils/IntArray.java:23-25](), [gdx/src/com/badlogic/gdx/utils/FloatArray.java:23-25]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/TextFormatter.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/Annotation.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/ArrayReflection.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/ClassReflection.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/Constructor.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/Field.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/Method.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/lang/NoSuchFieldException.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/java/util/Locale.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/CachedTypeLookup.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/Constructor.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/Field.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/IReflectionCache.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/IReflectionCache2.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/Method.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/Parameter.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/ReflectionCache.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/client/Type.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/gen/ReflectionCacheGenerator.java
- backends/gdx-backends-gwt/src/com/badlogic/gwtref/gen/ReflectionCacheSourceCreator.java
- gdx/res/com/badlogic/gdx/utils/JsonReader.rl
- gdx/res/com/badlogic/gdx/utils/JsonSkimmer.rl
- gdx/res/com/badlogic/gdx/utils/PatternParser.rl
- gdx/res/com/badlogic/gdx/utils/XmlReader.rl
- gdx/src/com/badlogic/gdx/assets/loaders/I18NBundleLoader.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java
- gdx/src/com/badlogic/gdx/utils/BaseJsonReader.java
- gdx/src/com/badlogic/gdx/utils/I18NBundle.java
- gdx/src/com/badlogic/gdx/utils/Json.java
- gdx/src/com/badlogic/gdx/utils/JsonMatcher.java
- gdx/src/com/badlogic/gdx/utils/JsonReader.java
- gdx/src/com/badlogic/gdx/utils/JsonSkimmer.java
- gdx/src/com/badlogic/gdx/utils/JsonString.java
- gdx/src/com/badlogic/gdx/utils/JsonValue.java
- gdx/src/com/badlogic/gdx/utils/JsonWriter.java
- gdx/src/com/badlogic/gdx/utils/PatternParser.java
- gdx/src/com/badlogic/gdx/utils/TextFormatter.java
- gdx/src/com/badlogic/gdx/utils/UBJsonReader.java
- gdx/src/com/badlogic/gdx/utils/UBJsonWriter.java
- gdx/src/com/badlogic/gdx/utils/XmlReader.java
- gdx/src/com/badlogic/gdx/utils/reflect/Annotation.java
- gdx/src/com/badlogic/gdx/utils/reflect/ArrayReflection.java
- gdx/src/com/badlogic/gdx/utils/reflect/ClassReflection.java
- gdx/test/com/badlogic/gdx/utils/JsonMatcherTests.java
- gdx/test/com/badlogic/gdx/utils/JsonTest.java
- gdx/test/com/badlogic/gdx/utils/JsonValueTest.java
- tests/gdx-tests-android/assets/data/i18n/message1.properties
- tests/gdx-tests-android/assets/data/i18n/message2.properties
- tests/gdx-tests-android/assets/data/i18n/message2_en.properties
- tests/gdx-tests-android/assets/data/i18n/message2_it.properties
- tests/gdx-tests/src/com/badlogic/gdx/tests/AnnotationTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/I18NMessageTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/I18NSimpleMessageTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/JsonTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/ReflectionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/UBJsonTest.java

</details>



## Overview

The LibGDX serialization system provides a high-performance suite for converting Java objects to and from various data formats, primarily focusing on JSON and UBJSON (Universal Binary JSON). It also includes lightweight XML parsing and a specialized resource management system for UI via the `Skin` class. The system is designed for game development, prioritizing minimal allocations and flexible data handling through custom reflection and Ragel-based parsers.

## Key Components

The following diagram illustrates the relationship between core serialization classes and their roles in the data flow.

### Serialization Entity Map
```mermaid
classDiagram
    class "Json" {
        -JsonReader reader
        -JsonWriter writer
        +toJson(Object) String
        +fromJson(Class, String) T
        +setSerializer(Class, Serializer)
        +setElementType(Class, String, Class)
    }
    
    class "JsonValue" {
        +ValueType type
        +String name
        +JsonValue child
        +JsonValue next
        +asString() String
        +asInt() int
    }
    
    class "JsonReader" {
        +parse(String) JsonValue
        +parse(FileHandle) JsonValue
    }
    
    class "JsonWriter" {
        +object() JsonWriter
        +array() JsonWriter
        +value(Object) JsonWriter
    }
    
    class "UBJsonReader" {
        +parse(InputStream) JsonValue
    }

    class "UBJsonWriter" {
        +value(byte) UBJsonWriter
        +pop() UBJsonWriter
    }

    class "XmlReader" {
        +parse(String) Element
    }

    "Json" --> "JsonReader" : uses to parse
    "Json" --> "JsonWriter" : uses to emit
    "JsonReader" ..> "JsonValue" : produces DOM
    "UBJsonReader" ..> "JsonValue" : produces DOM
    "Json" ..> "JsonValue" : consumes/produces
```

Sources:
- [gdx/src/com/badlogic/gdx/utils/Json.java:45-69]()
- [gdx/src/com/badlogic/gdx/utils/JsonValue.java:44-58]()
- [gdx/src/com/badlogic/gdx/utils/JsonReader.java:37-41]()
- [gdx/src/com/badlogic/gdx/utils/JsonWriter.java:27-39]()
- [gdx/src/com/badlogic/gdx/utils/UBJsonReader.java:29-35]()
- [gdx/src/com/badlogic/gdx/utils/XmlReader.java:38-44]()

## JSON Serialization System

The `Json` class is the primary entry point for object-graph serialization. It uses the `com.badlogic.gdx.utils.reflect` package to automatically map Java fields to JSON keys across all backends, including GWT [gdx/src/com/badlogic/gdx/utils/Json.java:36-40]().

### Data Flow and Logic
1.  **Writing**: `Json.toJson()` triggers a recursive traversal of the object. It uses `JsonWriter` to emit tokens based on the `OutputType` (minimal, json, or javascript) [gdx/src/com/badlogic/gdx/utils/Json.java:68-73](). It can ignore unknown fields or deprecated fields based on configuration [gdx/src/com/badlogic/gdx/utils/Json.java:77-97]().
2.  **Reading**: `Json.fromJson()` utilizes `JsonReader` to generate a `JsonValue` DOM, which is then mapped back to Java fields [gdx/src/com/badlogic/gdx/utils/Json.java:49-50]().
3.  **Customization**: Developers can implement `Json.Serializer` to override default reflection-based behavior for specific types [gdx/src/com/badlogic/gdx/utils/Json.java:147-153](). Tags can be used instead of fully qualified class names to improve readability [gdx/src/com/badlogic/gdx/utils/Json.java:118-121]().

### Advanced JSON Utilities
-   **JsonValue**: A linked-list based container for JSON data [gdx/src/com/badlogic/gdx/utils/JsonValue.java:54-57](). It supports efficient iteration without iterator allocation via the `child` and `next` pointers [gdx/src/com/badlogic/gdx/utils/JsonValue.java:30-41]().
-   **JsonMatcher**: An efficient, single-pass parser that extracts values matching specific patterns (e.g., `devices/(id,name)`), avoiding the memory overhead of a full DOM for large files [gdx/src/com/badlogic/gdx/utils/JsonMatcher.java:26-54]().
-   **JsonSkimmer**: A Ragel-based event-driven parser used by `JsonMatcher` for high-speed scanning [gdx/src/com/badlogic/gdx/utils/JsonSkimmer.java:153-155]().

Sources:
- [gdx/src/com/badlogic/gdx/utils/Json.java:45-153]()
- [gdx/src/com/badlogic/gdx/utils/JsonValue.java:30-57]()
- [gdx/src/com/badlogic/gdx/utils/JsonMatcher.java:26-54]()
- [gdx/src/com/badlogic/gdx/utils/JsonReader.java:37-41]()

## Universal Binary JSON (UBJSON)

For reduced file size and faster parsing, LibGDX supports UBJSON via `UBJsonReader` and `UBJsonWriter`.

-   **UBJsonReader**: Parses binary streams into the standard `JsonValue` DOM. It supports both the old and current UBJSON formats [gdx/src/com/badlogic/gdx/utils/UBJsonReader.java:29-35](). It handles typed arrays and objects efficiently by reading type markers like `$` and `#` [gdx/src/com/badlogic/gdx/utils/UBJsonReader.java:105-115]().
-   **UBJsonWriter**: Provides a builder-style API to emit binary JSON directly to an `OutputStream` [gdx/src/com/badlogic/gdx/utils/UBJsonWriter.java:26-37]().

Sources:
- [gdx/src/com/badlogic/gdx/utils/UBJsonReader.java:29-115]()
- [gdx/src/com/badlogic/gdx/utils/UBJsonWriter.java:26-37]()

## XML Parsing

`XmlReader` is a lightweight parser supporting elements, attributes, and CDATA. Like the JSON system, it can produce a DOM (`XmlReader.Element`) or be extended for event-driven parsing [gdx/src/com/badlogic/gdx/utils/XmlReader.java:31-37](). The parser is implemented using a Ragel state machine for performance [gdx/src/com/badlogic/gdx/utils/XmlReader.java:3-4]().

Sources:
- [gdx/src/com/badlogic/gdx/utils/XmlReader.java:31-37]()
- [gdx/src/com/badlogic/gdx/utils/XmlReader.java:98-112]()

## Skin Resource Management

The `Skin` system is a specialized application of JSON serialization used to define UI styles (colors, fonts, drawables).

### Skin Loading Pipeline
```mermaid
flowchart TD
    Start["Skin(FileHandle)"] --> Atlas["Load .atlas File"]
    Atlas --> Regions["Add TextureRegions to Skin"]
    Regions --> JsonLoad["getJsonLoader(skinFile)"]
    JsonLoad --> Deserialization["Json.fromJson(Skin.class, ...)"]
    Deserialization --> ResourceMap["Populate resources IdentityMap"]
```

### Key Features
-   **Resource Lookup**: Resources are stored in an `IdentityMap<Class, ObjectMap<String, Object>>` for fast retrieval by type and name [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:60-61]().
-   **Type Handling**: The `Skin` class uses a mapping of simple names to classes to allow short names in JSON instead of fully qualified class names [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:64-69]().
-   **Asset Integration**: It automatically handles `TextureAtlas` regions, converting them into `NinePatch`, `Sprite`, or `Drawable` instances on demand via specific `get` methods [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:157-161]().

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:60-69]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:77-85]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:157-161]()

## Reflection Support

To support serialization on platforms like GWT that lack standard Java reflection, LibGDX uses a custom reflection wrapper.

-   **ClassReflection**: Provides a cross-platform API for instantiating classes and accessing fields/methods [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/ClassReflection.java:26-35]().
-   **ReflectionCache**: On GWT, this is populated by a code generator (`ReflectionCacheSourceCreator`) during the build process to provide metadata at runtime [backends/gdx-backends-gwt/src/com/badlogic/gwtref/gen/ReflectionCacheSourceCreator.java:44-52]().

Sources:
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/utils/reflect/ClassReflection.java:26-35]()
- [backends/gdx-backends-gwt/src/com/badlogic/gwtref/gen/ReflectionCacheSourceCreator.java:101-110]()

## Summary of Serialization Formats

| Format | Reader | Writer | Best For |
| :--- | :--- | :--- | :--- |
| **JSON** | `JsonReader` | `JsonWriter` | Config files, human-readable data |
| **UBJSON** | `UBJsonReader` | `UBJsonWriter` | Large data sets, binary performance |
| **XML** | `XmlReader` | N/A | Legacy integration, simple markup |
| **Skin** | `Skin` | N/A | UI styling and resource aliasing |

Sources:
- [gdx/src/com/badlogic/gdx/utils/Json.java:45-50]()
- [gdx/src/com/badlogic/gdx/utils/UBJsonReader.java:24-29]()
- [gdx/src/com/badlogic/gdx/utils/XmlReader.java:31-38]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Skin.java:52-59]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/assets/loaders/TextureLoader.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/assets/loaders/resolvers/ResolutionFileResolver.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/files/FileHandleStream.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/FileProcessor.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/etc1/ETC1Compressor.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/headers/HeaderFixer.java
- gdx/src/com/badlogic/gdx/assets/AssetDescriptor.java
- gdx/src/com/badlogic/gdx/assets/AssetErrorListener.java
- gdx/src/com/badlogic/gdx/assets/AssetLoadingTask.java
- gdx/src/com/badlogic/gdx/assets/AssetManager.java
- gdx/src/com/badlogic/gdx/assets/loaders/AssetLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/AsynchronousAssetLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/BitmapFontLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/MusicLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/PixmapLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/SkinLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/SoundLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/SynchronousAssetLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/TextureAtlasLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/TextureLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/resolvers/ResolutionFileResolver.java
- gdx/src/com/badlogic/gdx/utils/SerializationException.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/AssetManagerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontMetricsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/IntegerBitmapFontTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypeMetricsTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gwt/GwtTest.java

</details>



The `AssetManager` is a central utility in LibGDX designed to load and manage assets such as textures, bitmap fonts, sound effects, music, and skins. It provides a standardized way to load resources asynchronously, track loading progress, and manage resource lifecycles through reference counting [com/badlogic/gdx/assets/AssetManager.java:67-70]().

## Core Components

The asset management system relies on several key classes to define, locate, and load resources.

| Class | Role |
| :--- | :--- |
| `AssetManager` | The main interface for queuing, loading, and retrieving assets [com/badlogic/gdx/assets/AssetManager.java:69](). |
| `AssetDescriptor` | Describes an asset by its file path, class type, and optional parameters [com/badlogic/gdx/assets/AssetDescriptor.java:24-27](). |
| `AssetLoader` | Abstract base for loading specific types of data (e.g., `TextureLoader`) [com/badlogic/gdx/assets/loaders/AssetLoader.java:28](). |
| `FileHandleResolver` | Strategy for resolving a file name to a `FileHandle` (e.g., Internal, External) [com/badlogic/gdx/assets/loaders/FileHandleResolver.java:23](). |
| `AssetLoaderParameters` | Configuration for how an asset should be loaded (e.g., texture filters) [com/badlogic/gdx/assets/AssetLoaderParameters.java:23](). |

### Asset Management Entity Mapping
The following diagram maps high-level management concepts to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Management_Layer"
        AM["AssetManager"]
        LQ["loadQueue (Array&lt;AssetDescriptor&gt;)"]
        AT["tasks (Array&lt;AssetLoadingTask&gt;)"]
    end

    subgraph "Execution_Layer"
        AE["AsyncExecutor"]
        AL["AssetLoader"]
        SYNC["SynchronousAssetLoader"]
        ASYNC["AsynchronousAssetLoader"]
    end

    subgraph "Data_Entities"
        AD["AssetDescriptor"]
        ALP["AssetLoaderParameters"]
        FH["FileHandle"]
    end

    AM -->|"queues"| LQ
    LQ -->|"wraps"| AD
    AD -->|"configures"| ALP
    AM -->|"executes"| AT
    AT -->|"uses"| AL
    AT -->|"submits_to"| AE
    AL --|> SYNC
    AL --|> ASYNC
    AL -->|"resolves"| FH
```
Sources: [com/badlogic/gdx/assets/AssetManager.java:69-79](), [com/badlogic/gdx/assets/AssetDescriptor.java:24-30](), [com/badlogic/gdx/assets/AssetLoadingTask.java:35-41]()

## The Loading Pipeline

Assets are loaded in a non-blocking manner. The `AssetManager` uses an `AsyncExecutor` with a single background thread to perform I/O and data preparation [com/badlogic/gdx/assets/AssetManager.java:123]().

### 1. Queuing
Assets are added to the queue via `manager.load(fileName, type)`. This creates an `AssetDescriptor` and adds it to the internal `loadQueue` [com/badlogic/gdx/assets/AssetManager.java:463-475]().

### 2. Dependency Resolution
Before an asset is loaded, the `AssetManager` calls `AssetLoader.getDependencies()`. If dependencies (like a `Texture` for a `BitmapFont`) are returned, they are pushed to the front of the loading queue to ensure they are available before the parent asset finishes loading [com/badlogic/gdx/assets/AssetLoadingTask.java:64-68](), [com/badlogic/gdx/assets/loaders/BitmapFontLoader.java:46-75]().

### 3. Asynchronous vs. Synchronous Loading
LibGDX distinguishes between two types of loaders:

*   **`SynchronousAssetLoader`**: The entire loading process happens on the main rendering thread. This is used for simple assets or those that must interact with OpenGL immediately (e.g., `TextureAtlas`) [com/badlogic/gdx/assets/loaders/SynchronousAssetLoader.java:26](), [com/badlogic/gdx/assets/loaders/TextureAtlasLoader.java:34]().
*   **`AsynchronousAssetLoader`**: Loading is split into two phases:
    1.  `loadAsync()`: Performed on a background thread. This handles heavy I/O and CPU-bound tasks (e.g., decoding a PNG into `TextureData`) [com/badlogic/gdx/assets/loaders/TextureLoader.java:49-68]().
    2.  `loadSync()`: Performed on the main thread. This handles OpenGL calls that must occur in the GL context (e.g., uploading `TextureData` to a GPU `Texture` object) [com/badlogic/gdx/assets/loaders/TextureLoader.java:71-84]().

### Loading Task Flow
The following sequence describes how `AssetLoadingTask` coordinates with the `AssetManager` and `AssetLoader`.

```mermaid
sequenceDiagram
    participant AM as "AssetManager"
    participant ALT as "AssetLoadingTask"
    participant AE as "AsyncExecutor"
    participant AL as "AsynchronousAssetLoader"

    AM->>ALT: "update()"
    ALT->>AE: "submit(this.call())"
    activate AE
    AE->>AL: "getDependencies()"
    AE->>AL: "loadAsync()"
    deactivate AE
    Note over AE, AL: Background Thread
    
    ALT-->>AM: "returns false (not done)"
    
    AM->>ALT: "update()"
    ALT->>AL: "loadSync()"
    Note over ALT, AL: Rendering Thread (GL Context)
    ALT-->>AM: "returns true (asset loaded)"
```
Sources: [com/badlogic/gdx/assets/AssetLoadingTask.java:87-93](), [com/badlogic/gdx/assets/AssetLoadingTask.java:110-137]()

## Implementation Details

### Reference Counting
The `AssetManager` tracks how many times an asset has been requested.
*   Calling `load()` on an already loaded asset increments its reference count [com/badlogic/gdx/assets/AssetManager.java:470-473]().
*   Calling `unload(fileName)` decrements the count. The asset is only physically disposed of when the count reaches zero [com/badlogic/gdx/assets/AssetManager.java:541-555]().

### File Resolution
The `FileHandleResolver` allows the manager to look for files in different locations. 
*   **`InternalFileHandleResolver`**: The default, looking in the application's assets folder [com/badlogic/gdx/assets/loaders/resolvers/InternalFileHandleResolver.java:23]().
*   **`ResolutionFileResolver`**: Selects different asset versions (e.g., folders like "1920x1080/") based on the current back buffer size [com/badlogic/gdx/assets/loaders/resolvers/ResolutionFileResolver.java:23-52]().

### Key Functions
*   `update()`: Progresses the loading queue. Returns `true` if all assets are loaded [com/badlogic/gdx/assets/AssetManager.java:329-351]().
*   `finishLoading()`: Blocks the main thread until the queue is empty [com/badlogic/gdx/assets/AssetManager.java:374-383]().
*   `get(String fileName, Class<T> type)`: Retrieves a loaded asset. Throws an exception if the asset is not yet loaded [com/badlogic/gdx/assets/AssetManager.java:143-145]().

### Default Loaders
By default, the `AssetManager` initializes loaders for the following types:
*   `BitmapFont`, `Music`, `Pixmap`, `Sound`, `TextureAtlas`, `Texture`, `Skin`, `ParticleEffect`, `I18NBundle`, `Model` (via `.g3dj`, `.g3db`, `.obj`), `ShaderProgram`, and `Cubemap` [com/badlogic/gdx/assets/AssetManager.java:105-121]().

### Specialized Loaders
*   **`SkinLoader`**: Automatically loads the associated `TextureAtlas` as a dependency. It can also inject custom resources into the skin before JSON parsing [com/badlogic/gdx/assets/loaders/SkinLoader.java:31-36]().
*   **`BitmapFontLoader`**: Handles `.fnt` files and can resolve glyph textures from either standalone files or a `TextureAtlas` [com/badlogic/gdx/assets/loaders/BitmapFontLoader.java:34-37]().

Sources: [com/badlogic/gdx/assets/AssetManager.java:102-124](), [com/badlogic/gdx/assets/loaders/resolvers/ResolutionFileResolver.java:86-92](), [com/badlogic/gdx/assets/AssetManager.java:557-582](), [com/badlogic/gdx/assets/loaders/SkinLoader.java:44-50](), [com/badlogic/gdx/assets/loaders/BitmapFontLoader.java:46-75]()

---

# Page: Particle Systems

# Particle Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/AlignModeWrapper.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/BillboardBatchPanel.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/BlendFunction.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/ColorInfluencerPanel.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/PointSpriteBatchPanel.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/SavePanel.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/SortMode.java
- gdx/src/com/badlogic/gdx/assets/loaders/ParticleEffectLoader.java
- gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java
- gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffectPool.java
- gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEmitter.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParallelArray.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleChannels.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleController.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleControllerComponent.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleEffect.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleEffectLoader.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleSorter.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleSystem.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/ResourceData.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/BillboardParticleBatch.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/BufferedParticleBatch.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/PointSpriteParticleBatch.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/emitters/Emitter.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/emitters/RegularEmitter.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/influencers/DynamicsInfluencer.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/influencers/ModelInfluencer.java
- gdx/src/com/badlogic/gdx/graphics/g3d/particles/influencers/ParticleControllerInfluencer.java
- gdx/src/com/badlogic/gdx/utils/FlushablePool.java
- gdx/src/com/badlogic/gdx/utils/Pool.java
- gdx/src/com/badlogic/gdx/utils/ReflectionPool.java
- gdx/test/com/badlogic/gdx/utils/FlushablePoolTest.java
- tests/gdx-tests-android/assets/data/g3d/heightmap.png
- tests/gdx-tests/src/com/badlogic/gdx/tests/ParticleEmittersTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/HeightField.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/g3d/HeightMapTest.java

</details>



LibGDX provides two distinct particle systems: a lightweight 2D system optimized for sprites and a highly modular 3D system (codenamed "Flame") designed for complex spatial effects.

## 2D Particle System

The 2D particle system is designed for high performance and ease of use in 2D games. It operates by managing collections of `Sprite` objects that evolve over time based on various numeric properties.

### Key Classes and Data Flow

*   **`ParticleEmitter`**: The core logic unit. It manages a pool of `Particle` objects, handles their lifecycle (spawning, updating, and recycling), and defines their behavior through properties like velocity, scale, and transparency [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEmitter.java:31-60]().
*   **`ParticleEffect`**: A container for multiple `ParticleEmitter` instances. This allows complex effects (e.g., a fire effect consisting of a "flame" emitter and a "smoke" emitter) to be treated as a single asset [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:38-39]().
*   **`ParticleEffectPool`**: A specialized `Pool` implementation for `ParticleEffect` objects. Using this is critical for performance to avoid frequent GC overhead when spawning many short-lived effects (like explosions) [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffectPool.java:23-24]().

### 2D Particle Architecture

The following diagram illustrates the relationship between the high-level `ParticleEffect` and the underlying rendering and logic components.

**2D Particle System Entity Map**
```mermaid
graph TD
    subgraph "Logic & State"
        PE["ParticleEffect [ParticleEffect.java]"]
        PEM["ParticleEmitter [ParticleEmitter.java]"]
        P["Particle [ParticleEmitter.Particle.java]"]
    end

    subgraph "Memory Management"
        PEP["ParticleEffectPool [ParticleEffectPool.java]"]
        Pooled["PooledEffect [ParticleEffectPool.PooledEffect.java]"]
    end

    subgraph "Rendering"
        B["Batch [com.badlogic.gdx.graphics.g2d.Batch]"]
        S["Sprite [com.badlogic.gdx.graphics.g2d.Sprite]"]
    end

    PE -->|"contains 1..*"| PEM
    PEM -->|"manages Array"| P
    P --|> S
    
    PEP -->|"creates/recycles"| Pooled
    Pooled --|> PE
    
    PE -->|"draw(Batch)"| B
    PEM -->|"draw(Batch)"| B
```
Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:38-40](), [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEmitter.java:31-68](), [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffectPool.java:19-26]()

### Implementation Details
*   **Loading**: Effects are typically loaded from a `.p` or `.pfx` file using `ParticleEffect.load(FileHandle, FileHandle)` [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:168-171](). It can also load from a `TextureAtlas` [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:173-176]().
*   **Scaling**: The system supports scaling via `ParticleEffect.scaleEffect(float)` which adjusts size, motion, and velocity parameters [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:81-84]().
*   **Pooling**: When using `ParticleEffectPool`, calling `PooledEffect.free()` returns the effect to the pool and resets its internal state to match the template effect [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffectPool.java:37-55]().
*   **Lifecycle**: The `update(float)` method advances the simulation for all emitters [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:87-90](), while `draw(Batch)` handles rendering [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:92-95]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffect.java:81-176](), [gdx/src/com/badlogic/gdx/graphics/g2d/ParticleEffectPool.java:37-65]()

---

## 3D Particle System (Flame)

The 3D particle system is a modular framework where every aspect of a particle's behavior is controlled by specific components. Unlike the 2D system, the 3D system requires a `ParticleSystem` to manage global rendering batches.

### Core Components
1.  **`ParticleController`**: The main controller for a 3D effect. It coordinates the `Emitter`, `Influencers`, and `Renderer` [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:64-68]().
2.  **`Emitter`**: Defines when and how many particles are spawned (e.g., `RegularEmitter`) [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:73-74]().
3.  **`Influencer`**: Modifies particle state over time. Examples include `ColorInfluencer`, `ScaleInfluencer`, and `DynamicsInfluencer` [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:75-83]().
4.  **`ParticleBatch`**: Handles the actual GPU rendering of particles. 3D particles are processed in batches to minimize draw calls [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:69-72]().

### Rendering Batches
The 3D system supports different rendering strategies via specialized batches:
*   **`BillboardParticleBatch`**: Renders particles as 2D quads that always face the camera. It can be configured to use CPU or GPU for alignment logic [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/BillboardParticleBatch.java:49-123]().
*   **`PointSpriteParticleBatch`**: Uses OpenGL Point Sprites for high-performance rendering of many small particles [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/PointSpriteParticleBatch.java:47-91]().
*   **`ModelInstanceParticleBatch`**: Renders each particle as a full 3D `ModelInstance` [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:70]().

### 3D Particle Architecture

The 3D system uses a decoupled architecture where controllers provide data to batches, which are then rendered by the `ParticleSystem`.

**3D Particle System Entity Map**
```mermaid
graph LR
    subgraph "Logic & Management"
        PS["ParticleSystem [ParticleSystem.java]"]
        PE3["ParticleEffect [g3d.particles.ParticleEffect.java]"]
        PC["ParticleController [ParticleController.java]"]
    end

    subgraph "Modular Components"
        EM["Emitter [g3d.particles.emitters.Emitter]"]
        INF["Influencer [g3d.particles.influencers.Influencer]"]
        REN["Renderer [g3d.particles.renderers.ParticleControllerRenderer]"]
    end

    subgraph "GPU Batches"
        PB["ParticleBatch [g3d.particles.batches.ParticleBatch]"]
        BPB["BillboardParticleBatch"]
        PPB["PointSpriteParticleBatch"]
    end

    PE3 -->|"contains 1..*"| PC
    PC --> EM
    PC --> INF
    PC --> REN
    
    REN -->|"submits data to"| PB
    PB --|> BPB
    PB --|> PPB
    
    PS -->|"manages"| PB
    PS -->|"render()"| PB
```
Sources: [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:64-87](), [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/BillboardParticleBatch.java:49](), [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/PointSpriteParticleBatch.java:47]()

### Data Management: ParallelArray
The 3D system uses `ParallelArray` and `ParticleChannels` to store particle data (position, color, life, etc.) in a contiguous memory format optimized for CPU cache efficiency and fast GPU transfer [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/PointSpriteParticleBatch.java:137-142]().

| Channel Type | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Position** | `ParticleChannels.Position` | X, Y, Z coordinates |
| **Color** | `ParticleChannels.Color` | R, G, B, A components |
| **Rotation** | `ParticleChannels.Rotation` | Rotation values for billboards |
| **Scale** | `ParticleChannels.Scale` | Scaling factors |
| **Region** | `ParticleChannels.TextureRegion` | UV coordinates from an atlas |

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/PointSpriteParticleBatch.java:137-156](), [gdx/src/com/badlogic/gdx/graphics/g3d/particles/batches/BillboardParticleBatch.java:32-33](), [gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleChannels.java:1-50]()

### Integration and Asset Management
3D effects are loaded via `ParticleEffectLoader`. Because 3D effects are modular, the loader resolves dependencies for textures and models via an `AssetManager` [gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleEffectLoader.java:55-81]().

*   **Saving**: `ParticleEffectLoader.save` persists the effect structure, including batch configurations and influencer parameters, into a JSON format [gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleEffectLoader.java:86-115]().
*   **System Setup**: A typical 3D setup requires adding batches to the `ParticleSystem` and then adding `ParticleEffect` instances to that system [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:68-72]().
*   **Loading Parameters**: `ParticleEffectLoadParameter` allows passing specific `ParticleBatch` instances to the loader so the effect can be automatically assigned to the correct rendering pipelines [gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleEffectLoader.java:151-157]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g3d/particles/ParticleEffectLoader.java:42-157](), [extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/FlameMain.java:64-68]()

---

# Page: Tiled Maps

# Tiled Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-tools/src/com/badlogic/gdx/tiledmappacker/TiledMapPacker.java
- extensions/gdx-tools/src/com/badlogic/gdx/tiledmappacker/TiledMapPackerTestRender.java
- gdx/res/com/badlogic/gdx.gwt.xml
- gdx/src/com/badlogic/gdx/maps/MapLayer.java
- gdx/src/com/badlogic/gdx/maps/MapLayers.java
- gdx/src/com/badlogic/gdx/maps/MapObjects.java
- gdx/src/com/badlogic/gdx/maps/MapProperties.java
- gdx/src/com/badlogic/gdx/maps/objects/PointMapObject.java
- gdx/src/com/badlogic/gdx/maps/objects/TextMapObject.java
- gdx/src/com/badlogic/gdx/maps/tiled/AtlasTmjMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/AtlasTmxMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/BaseTiledMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/BaseTmjMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/BaseTmxMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/TideMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMap.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapImageLayer.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTile.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTileLayer.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTileSet.java
- gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTileSets.java
- gdx/src/com/badlogic/gdx/maps/tiled/TmjMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/TmxMapLoader.java
- gdx/src/com/badlogic/gdx/maps/tiled/renderers/BatchTiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/renderers/HexagonalTiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/renderers/IsometricStaggeredTiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/renderers/IsometricTiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/renderers/OrthoCachedTiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/renderers/OrthogonalTiledMapRenderer.java
- gdx/src/com/badlogic/gdx/maps/tiled/tiles/AnimatedTiledMapTile.java
- gdx/src/com/badlogic/gdx/maps/tiled/tiles/StaticTiledMapTile.java
- gdx/src/com/badlogic/gdx/utils/reflect/Constructor.java
- gdx/src/com/badlogic/gdx/utils/reflect/Field.java
- gdx/src/com/badlogic/gdx/utils/reflect/Method.java
- gdx/src/com/badlogic/gdx/utils/reflect/ReflectionException.java
- tests/gdx-tests-android/assets/data/maps/tiled-imagelayer/hex_x.tmx
- tests/gdx-tests-android/assets/data/maps/tiled-imagelayer/hex_y.tmx
- tests/gdx-tests-android/assets/data/maps/tiled-imagelayer/iso.tmx
- tests/gdx-tests-android/assets/data/maps/tiled-imagelayer/iso_stag.tmx
- tests/gdx-tests-android/assets/data/maps/tiled-objects/test-load-mapobjects.tmj
- tests/gdx-tests-android/assets/data/maps/tiled-objects/test-load-mapobjects.tmx
- tests/gdx-tests-android/assets/data/maps/tiled-properties/tiled-prop-test.tiled-project
- tests/gdx-tests-android/assets/data/maps/tiled-properties/tiled-prop-test.tmj
- tests/gdx-tests-android/assets/data/maps/tiled-properties/tiled-prop-test.tmx
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapAssetManagerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapAtlasAssetManagerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapDirectLoaderTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapGroupLayerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapGroupLayerWithImagelayerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapJsonAtlasAssetManagerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapJsonObjectLoadingTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapObjectLoadingTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/TiledMapPropertiesTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/bench/TiledMapBench.java

</details>



The LibGDX Tiled Map system provides a comprehensive framework for loading, managing, and rendering maps created with tools like [Tiled](https://www.mapeditor.org/). It supports both XML-based (TMX) and JSON-based (TMJ) formats, handling complex features such as multiple layers, animated tiles, and embedded map objects.

### System Architecture

The system is built around the `TiledMap` class, which acts as a container for tile sets and layers. Data flow typically moves from a file loader into a `TiledMap` instance, which is then passed to a specialized `TiledMapRenderer`.

#### Map Data Hierarchy
"Tiled Map Entity Relationships"
```mermaid
graph TD
    subgraph "Data Structures"
        TM["TiledMap"] --> TS["TiledMapTileSets"]
        TM --> ML["MapLayers"]
        TS --> TST["TiledMapTileSet"]
        ML --> TMTL["TiledMapTileLayer (Cells)"]
        ML --> TMIL["TiledMapImageLayer"]
        ML --> MGL["MapGroupLayer"]
        ML --> MOL["MapLayer (Objects)"]
    end

    subgraph "Code Entities"
        TMTL -- "contains" --> CELL["TiledMapTileLayer.Cell"]
        CELL -- "references" --> TMT["TiledMapTile"]
        TMT -- "impl" --> STMT["StaticTiledMapTile"]
        TMT -- "impl" --> ATMT["AnimatedTiledMapTile"]
    end
```
Sources: [gdx/src/com/badlogic/gdx/maps/tiled/TiledMap.java:27-28](), [gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTileLayer.java:32-40](), [gdx/src/com/badlogic/gdx/maps/tiled/tiles/AnimatedTiledMapTile.java:29-30]()

---

### Loading Maps

LibGDX provides loaders for both synchronous and asynchronous loading via the `AssetManager`. Loaders handle parsing and dependency management (e.g., loading external `.tsx` or image files).

#### Loaders
*   **TmxMapLoader**: The primary loader for TMX (XML) files [gdx/src/com/badlogic/gdx/maps/tiled/TmxMapLoader.java:36]().
*   **TmjMapLoader**: The primary loader for TMJ (JSON) files [gdx/src/com/badlogic/gdx/maps/tiled/TmjMapLoader.java:34]().
*   **AtlasTmxMapLoader / AtlasTmjMapLoader**: Specialized loaders that retrieve tile textures from a `TextureAtlas` rather than individual image files, improving performance by reducing texture swaps [gdx/src/com/badlogic/gdx/maps/tiled/AtlasTmxMapLoader.java:35-43](), [gdx/src/com/badlogic/gdx/maps/tiled/AtlasTmjMapLoader.java:32]().

#### Loading Pipeline
The loaders extend `BaseTiledMapLoader` and use a `FileHandleResolver` to locate assets. During loading, the system parses the map file, identifies dependencies (textures/TSX files), and populates `MapProperties` with metadata like orientation, background color, and tile dimensions [gdx/src/com/badlogic/gdx/maps/tiled/BaseTmxMapLoader.java:113-144]().

"Loading Sequence"
```mermaid
sequenceDiagram
    participant App as "Application"
    participant AM as "AssetManager"
    participant TMX as "TmxMapLoader"
    participant TMap as "TiledMap"

    App->>AM: load("map.tmx", TiledMap.class)
    AM->>TMX: getDependencies()
    TMX-->>AM: List<AssetDescriptor> (Textures)
    AM->>TMX: loadAsync()
    TMX->>TMap: new TiledMap()
    TMX->>TMX: loadTileSet()
    TMX->>TMX: loadLayer()
    AM->>App: map loaded
```
Sources: [gdx/src/com/badlogic/gdx/maps/tiled/TmxMapLoader.java:83-85](), [gdx/src/com/badlogic/gdx/maps/tiled/BaseTmxMapLoader.java:97-172]()

---

### Layers and Tiles

Maps are composed of several layer types stored in an ordered `MapLayers` collection [gdx/src/com/badlogic/gdx/maps/MapLayers.java:25-26]().

| Layer Type | Class | Description |
| :--- | :--- | :--- |
| **Tile Layer** | `TiledMapTileLayer` | A grid of `Cell` objects referencing tiles [gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTileLayer.java:32](). |
| **Image Layer** | `TiledMapImageLayer` | A single large image placed at specific coordinates [gdx/src/com/badlogic/gdx/maps/tiled/TiledMapImageLayer.java:24](). |
| **Object Layer** | `MapLayer` | Contains `MapObjects` (shapes, points, or tiles) for logic/physics [gdx/src/com/badlogic/gdx/maps/MapLayer.java:26](). |
| **Group Layer** | `MapGroupLayer` | A container for nesting other layers, allowing hierarchical parallax [gdx/src/com/badlogic/gdx/maps/tiled/BaseTmxMapLoader.java:174-183](). |

#### Animated Tiles
`AnimatedTiledMapTile` implements `TiledMapTile` by cycling through an array of `StaticTiledMapTile` frames. It uses a static `lastTiledMapRenderTime` updated via `updateAnimationBaseTime()` to ensure all tiles in the map stay in lock-step animation [gdx/src/com/badlogic/gdx/maps/tiled/tiles/AnimatedTiledMapTile.java:149-153]().

Sources: [gdx/src/com/badlogic/gdx/maps/tiled/TiledMapTileLayer.java:32](), [gdx/src/com/badlogic/gdx/maps/tiled/tiles/AnimatedTiledMapTile.java:29-45]()

---

### Map Objects

Map objects represent non-tile entities. The system supports various geometric shapes and specific Tiled object types:
*   `RectangleMapObject`: Standard bounding boxes [gdx/src/com/badlogic/gdx/maps/objects/RectangleMapObject.java:25]().
*   `EllipseMapObject`: Circular or elliptical regions [gdx/src/com/badlogic/gdx/maps/objects/EllipseMapObject.java:24]().
*   `PolygonMapObject`: Complex shapes defined by vertices [gdx/src/com/badlogic/gdx/maps/objects/PolygonMapObject.java:26]().
*   `PolylineMapObject`: Open paths or lines [gdx/src/com/badlogic/gdx/maps/objects/PolylineMapObject.java:26]().
*   `PointMapObject`: A single coordinate point [gdx/src/com/badlogic/gdx/maps/objects/PointMapObject.java:23]().
*   `TextMapObject`: Objects containing text and font properties [gdx/src/com/badlogic/gdx/maps/objects/TextMapObject.java:25]().
*   `TiledMapTileMapObject`: An object that uses a tile as its visual representation, supporting flipping and rotation [gdx/src/com/badlogic/gdx/maps/tiled/objects/TiledMapTileMapObject.java:27]().

---

### Renderers

Renderers handle the visual output of a `TiledMap`. Most inherit from `BatchTiledMapRenderer`, which manages a `Batch` and `viewBounds` for culling [gdx/src/com/badlogic/gdx/maps/tiled/renderers/BatchTiledMapRenderer.java:55-64]().

#### Renderer Implementations

| Renderer | Purpose |
| :--- | :--- |
| `OrthogonalTiledMapRenderer` | Standard top-down or side-scrolling maps [gdx/src/com/badlogic/gdx/maps/tiled/renderers/OrthogonalTiledMapRenderer.java:48](). |
| `IsometricTiledMapRenderer` | Diamond-shaped isometric maps [gdx/src/com/badlogic/gdx/maps/tiled/renderers/IsometricTiledMapRenderer.java:33](). |
| `HexagonalTiledMapRenderer` | Supports staggered hexagonal grids with configurable `hexSideLength` and `staggerAxis` [gdx/src/com/badlogic/gdx/maps/tiled/renderers/HexagonalTiledMapRenderer.java:30-40](). |
| `OrthoCachedTiledMapRenderer` | Caches geometry in a `SpriteCache` for high performance on static maps [gdx/src/com/badlogic/gdx/maps/tiled/renderers/OrthoCachedTiledMapRenderer.java:41](). |

#### Rendering Process
1.  **setView()**: Updates the renderer's projection matrix and `viewBounds` using a `Camera` [gdx/src/com/badlogic/gdx/maps/tiled/renderers/BatchTiledMapRenderer.java:117-124]().
2.  **render()**: Iterates through visible layers and calls specialized methods like `renderTileLayer` or `renderImageLayer` [gdx/src/com/badlogic/gdx/maps/tiled/renderers/BatchTiledMapRenderer.java:133-139]().
3.  **Culling**: Tile layers calculate visible column/row ranges based on `viewBounds` to avoid drawing off-screen tiles [gdx/src/com/badlogic/gdx/maps/tiled/renderers/OrthogonalTiledMapRenderer.java:81-87]().

"Renderer Class Hierarchy"
```mermaid
classDiagram
    class TiledMapRenderer {
        <<interface>>
        +render()
        +render(int[] layers)
        +setView(OrthographicCamera camera)
    }
    class BatchTiledMapRenderer {
        #TiledMap map
        #Batch batch
        #Rectangle viewBounds
        +renderTileLayer(TiledMapTileLayer layer)
    }
    TiledMapRenderer <|.. BatchTiledMapRenderer
    BatchTiledMapRenderer <-- OrthogonalTiledMapRenderer
    BatchTiledMapRenderer <-- IsometricTiledMapRenderer
    BatchTiledMapRenderer <-- HexagonalTiledMapRenderer
```
Sources: [gdx/src/com/badlogic/gdx/maps/tiled/TiledMapRenderer.java:23](), [gdx/src/com/badlogic/gdx/maps/tiled/renderers/BatchTiledMapRenderer.java:55-64](), [gdx/src/com/badlogic/gdx/maps/tiled/renderers/OrthogonalTiledMapRenderer.java:48](), [gdx/src/com/badlogic/gdx/maps/tiled/renderers/HexagonalTiledMapRenderer.java:30]()

---

### Properties and Custom Data

Every major component (`TiledMap`, `MapLayer`, `TiledMapTile`, `MapObject`) contains a `MapProperties` object. This is a key-value store used to retrieve custom data defined in the Tiled editor [gdx/src/com/badlogic/gdx/maps/MapProperties.java:25]().

Loaders automatically cast property values to appropriate Java types (String, Integer, Float, Boolean, or `Color`) based on the type attribute in the map file [gdx/src/com/badlogic/gdx/maps/tiled/BaseTiledMapLoader.java:132-148]().

Sources: [gdx/src/com/badlogic/gdx/maps/MapProperties.java:25](), [gdx/src/com/badlogic/gdx/maps/tiled/BaseTiledMapLoader.java:132-148]()

---

# Page: Developer Tools and Extensions

# Developer Tools and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- THIRDPARTY
- backends/build.gradle
- backends/gdx-backend-headless/build.gradle
- backends/gdx-backend-lwjgl/build.gradle
- backends/gdx-backend-lwjgl3/build.gradle
- backends/gdx-backend-robovm-metalangle/build.gradle
- backends/gdx-backend-robovm-metalangle/gradle.properties
- backends/gdx-backend-robovm-metalangle/res/META-INF/robovm/ios/robovm.xml
- backends/gdx-backend-robovm/build.gradle
- extensions/build.gradle
- extensions/gdx-box2d/build.gradle
- extensions/gdx-tools/build.gradle
- tests/build.gradle
- tests/gdx-tests-android/obb.gradle
- tests/gdx-tests-iosrobovm/build.gradle
- tests/gdx-tests-lwjgl/build.gradle
- tests/gdx-tests-lwjgl3/build.gradle

</details>



The `gdx-tools` extension provides a suite of desktop-based utilities designed to streamline the game development workflow. These tools handle asset processing tasks such as packing textures into efficient atlases, generating bitmap fonts from system or TrueType fonts, and managing 3D model assets and particle effects.

### Toolset Architecture

The tools are primarily housed within the `extensions/gdx-tools` module and leverage the `gdx-backend-lwjgl` and `gdx-freetype` extensions for desktop execution and font processing [extensions/gdx-tools/build.gradle:18-19](). Many of these tools are designed to be run as standalone applications or integrated into build pipelines.

The following diagram illustrates the relationship between the primary tool entities and the LibGDX core classes they produce or manipulate:

**Tool to Core Entity Mapping**
```mermaid
graph TD
    subgraph "gdx-tools (Development Space)"
        TP["TexturePacker"]
        Hiero["Hiero (Bitmap Font Tool)"]
        Flame["Flame (3D Particle Editor)"]
        TMP["TiledMapPacker"]
    end

    subgraph "gdx-core (Runtime Space)"
        TA["TextureAtlas"]
        BF["BitmapFont"]
        P3D["ParticleEffect (3D)"]
        TM["TiledMap"]
    end

    TP -->|"generates .atlas"| TA
    Hiero -->|"generates .fnt"| BF
    Flame -->|"exports .p3d"| P3D
    TMP -->|"packs"| TM
```
Sources: [extensions/gdx-tools/build.gradle:27-30](), [extensions/gdx-tools/build.gradle:71-87]()

---

### Texture Packer

The `TexturePacker` is a utility that packs many smaller images into a few larger images (atlases) to reduce texture binds and improve rendering performance. It is exposed as a main class for command-line or programmatic usage [extensions/gdx-tools/build.gradle:29]().

Key features include:
*   **MaxRects Packing**: Utilizes efficient algorithms to minimize texture waste.
*   **Nine-Patch Support**: Automatically detects and processes `.9.png` files for scalable UI elements.
*   **Runnable Distribution**: The project includes a specific task `distTexturePacker` to create a standalone runnable JAR [extensions/gdx-tools/build.gradle:71-87]().

For detailed information on packing algorithms, settings, and the unpacker, see [Texture Packer](#7.1).

Sources: [extensions/gdx-tools/build.gradle:29](), [extensions/gdx-tools/build.gradle:71-87]()

---

### Font and 3D Tools

LibGDX provides specialized tools for handling complex assets like internationalized text and 3D particle systems.

#### Hiero and Bitmap Font Utilities
`Hiero` is a graphical tool used to generate `BitmapFont` files from TrueType fonts. It is configured as a primary entry point in the tools module [extensions/gdx-tools/build.gradle:28]() and can be built into a standalone tool via the `distHiero` task [extensions/gdx-tools/build.gradle:53-69](). It leverages `gdx-freetype` for high-quality font rasterization [extensions/gdx-tools/build.gradle:19]().

#### 3D Animation and Particle Tools
For 3D development, the `Flame` editor (referred to as `particles3DMainClass`) allows developers to create and preview 3D particle effects [extensions/gdx-tools/build.gradle:27](). These effects are then loaded at runtime using the 3D particle system.

For details on font generation and 3D asset pipelines, see [3D Animation and Model Tools](#7.2).

**Asset Processing Pipeline**
```mermaid
graph LR
    Input["Input Files (.png, .ttf, .tmx)"] --> Processor{"gdx-tools"}
    
    subgraph "Processing Logic"
        Processor --> TP["TexturePacker"]
        Processor --> H["Hiero"]
        Processor --> TMP["TiledMapPacker"]
    end
    
    TP -->|"Output"| Output1[".atlas / .png"]
    H -->|"Output"| Output2[".fnt / .png"]
    TMP -->|"Output"| Output3["Packed TiledMap"]
    
    style Input stroke-dasharray: 5 5
```
Sources: [extensions/gdx-tools/build.gradle:27-30](), [extensions/gdx-tools/build.gradle:107-113]()

---

### Build and Distribution Utilities

The `gdx-tools` project includes Gradle tasks to bundle these utilities into runnable JAR files for easier distribution to artists and designers.

| Task Name | Main Class | Output File |
| :--- | :--- | :--- |
| `distTexturePacker` | `com.badlogic.gdx.tools.texturepacker.TexturePacker` | `runnable-texturepacker.jar` |
| `distHiero` | `com.badlogic.gdx.tools.hiero.Hiero` | `runnable-hiero.jar` |
| `dist3DParticles` | `com.badlogic.gdx.tools.flame.FlameMain` | `runnable-3D-particles.jar` |
| `distTiledMapPacker` | `com.badlogic.gdx.tiledmappacker.TiledMapPacker` | `runnable-tiledmappacker.jar` |

The `buildRunnables` task can be used to generate all developer tools in one command [extensions/gdx-tools/build.gradle:107-113]().

Sources: [extensions/gdx-tools/build.gradle:35-105]()

---

# Page: Texture Packer

# Texture Packer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeType.java
- extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeTypeFontGenerator.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ColorBleedEffect.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/GridPacker.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePacker.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePackerFileProcessor.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePackerTest.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePackerUpscaleTest.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPackerIO.java
- tests/gdx-tests-android/assets/data/textfield.9.png
- tests/gdx-tests/src/com/badlogic/gdx/tests/BitmapFontDistanceFieldTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PixmapPackerTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypeAtlasTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypePackTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/FreeTypeTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/extensions/InternationalFontsTest.java

</details>



The **Texture Packer** is a developer tool used to optimize 2D graphics by packing multiple individual images into larger textures called "atlases". This process reduces the number of texture swaps and draw calls during rendering, significantly improving performance. The tool is primarily located in the `gdx-tools` extension.

## Overview and Core Architecture

The system is designed around a pipeline that processes raw images, arranges them using packing algorithms, and writes the results as texture pages accompanied by an atlas descriptor file.

### High-Level Data Flow
1.  **Input**: Raw image files (PNG, JPG) or `BufferedImage` objects are added to `TexturePacker` [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePacker.java:117-129]().
2.  **Processing**: The `ImageProcessor` handles scaling, whitespace stripping, and alias detection (finding duplicate images to point to the same region) [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java:92-117]().
3.  **Packing**: A `Packer` implementation (e.g., `MaxRectsPacker`) determines the optimal coordinates for each image within the defined maximum page size [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:86-94]().
4.  **Output**: The tool generates one or more image files (the pages) and a `.atlas` text file describing the regions [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePacker.java:176-190]().

### Texture Packer System Map
This diagram shows the relationship between the main orchestration classes and the processing logic.

```mermaid
graph TD
    "TexturePacker"["TexturePacker (TexturePacker.java)"] --> "ImageProcessor"["ImageProcessor (ImageProcessor.java)"]
    "TexturePacker" --> "Packer"["Packer (Interface)"]
    "Packer" <|-- "MaxRectsPacker"["MaxRectsPacker (MaxRectsPacker.java)"]
    "Packer" <|-- "GridPacker"["GridPacker (GridPacker.java)"]
    
    "TexturePackerFileProcessor"["TexturePackerFileProcessor (TexturePackerFileProcessor.java)"] --> "TexturePacker"
    
    subgraph "Processing_Logic"
        "ImageProcessor" --> "Rect"["Rect (Internal Data)"]
        "MaxRectsPacker" --> "MaxRects"["MaxRects (Algorithm)"]
    end
```
Sources: [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePacker.java:55-88](), [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/TexturePackerFileProcessor.java:38-50](), [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:34-46]().

---

## Packing Algorithms

LibGDX provides two primary packing strategies:

### MaxRects Algorithm
The `MaxRectsPacker` implements the maximal rectangles bin packing algorithm by Jukka Jylänki [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:31-34](). It uses a brute-force binary search to find the smallest possible bin size (between `minWidth`/`minHeight` and `maxWidth`/`maxHeight`) that fits all images [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:159-174]().

Key features include:
*   **Heuristics**: Supports multiple `FreeRectChoiceHeuristic` values to determine where to place the next rectangle [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:36-37]().
*   **Rotation**: Can rotate images 90 degrees to fit them better if enabled in `Settings` [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:66-74]().
*   **Sorting**: Images are typically sorted by the longest side or width before packing to improve density [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/MaxRectsPacker.java:58-83]().

### Grid Packer
The `GridPacker` is a simpler strategy that arranges images in a uniform grid based on the largest cell size required by the input images [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/GridPacker.java:27-38](). It is less efficient for varying image sizes but useful for uniform sprites.

---

## Image Processing and Features

The `ImageProcessor` class is responsible for preparing images before they are passed to the packer.

### Whitespace Stripping
If enabled, the processor removes transparent pixels from the edges of images. It stores the "original" size and the "offset" (amount of whitespace removed) so that LibGDX can reconstruct the original bounds at runtime [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java:205-211]().

### Nine-Patch Support
The packer automatically detects Nine-Patch images (files ending in `.9.png`). It reads the 1-pixel border containing split and pad information, strips that border, and stores the metadata in the atlas file [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java:159-170]().

### Alias Detection
To save space, the packer can detect identical images by comparing their pixel data using a hash (CRC). If a duplicate is found, it is treated as an "alias" and points to the same texture region in the final atlas [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java:100-113]().

### Image Processing Flow
```mermaid
sequenceDiagram
    participant TP as "TexturePacker"
    participant IP as "ImageProcessor"
    participant R as "Rect"
    
    TP->>IP: "addImage(file, rootPath)"
    IP->>IP: "Read BufferedImage via ImageIO"
    IP->>IP: "Check name for .9 (Nine-Patch)"
    alt "is Nine-Patch"
        IP->>IP: "getSplits() / getPads()"
    else "regular image"
        IP->>IP: "stripWhitespace()"
    end
    IP->>IP: "hash(pixels) for Alias check"
    IP->>R: "new Rect(image, x, y, w, h)"
    IP-->>TP: "return Rect"
```
Sources: [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java:58-117](), [extensions/gdx-tools/src/com/badlogic/gdx/tools/texturepacker/ImageProcessor.java:145-211]().

---

## Runtime Packing: PixmapPacker

While `TexturePacker` is a build-time tool, `PixmapPacker` provides similar functionality at runtime. It is used for dynamic atlas generation, such as packing glyphs generated by `FreeTypeFontGenerator` [extensions/gdx-freetype/src/com/badlogic/gdx/graphics/g2d/freetype/FreeTypeFontGenerator.java:33-37]().

### Key Runtime Functions
*   **`pack(String name, Pixmap image)`**: Inserts a pixmap into the current page or creates a new one if it doesn't fit [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:164-167]().
*   **`generateTextureAtlas(...)`**: Converts the packed pixmap pages into a `TextureAtlas` usable for rendering [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:52-53]().
*   **`updateTextureAtlas(...)`**: Incrementally updates an existing atlas with newly packed pixmaps [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:72-73]().

### PixmapPacker Strategies
*   **`GuillotineStrategy`**: A fast packing algorithm that splits the available space into smaller rectangles [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:116-118]().
*   **`SkylineStrategy`**: An alternative algorithm that packs rectangles into rows, often used for font glyphs [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:37-41]().

Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPacker.java:99-144](), [tests/gdx-tests/src/com/badlogic/gdx/tests/PixmapPackerTest.java:71-82]().

---

## Output and Serialization

The `TexturePacker` outputs the atlas using a custom text format. At runtime, this is read by `TextureAtlas`. For `PixmapPacker`, the `PixmapPackerIO` class can be used to save the dynamic atlas to disk in the same format [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPackerIO.java:45-53]().

### Save Parameters
The output can be customized via `SaveParameters`, including:
*   **`ImageFormat`**: Supports PNG and CIM (LibGDX specific compressed format) [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPackerIO.java:19-35]().
*   **`TextureFilter`**: Defines minification and magnification filters (e.g., `Nearest`, `Linear`) [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPackerIO.java:40-41]().

### PixmapPackerIO Data Mapping
```mermaid
graph LR
    "PixmapPacker"["PixmapPacker (Data)"] -- "save()" --> "PixmapPackerIO"["PixmapPackerIO.java"]
    "PixmapPackerIO" -- "write" --> "Atlas_File"["Atlas Descriptor (.atlas)"]
    "PixmapPackerIO" -- "writePNG/CIM" --> "Image_Pages"["Texture Pages (.png/.cim)"]
    
    subgraph "Serialization_Fields"
        "Atlas_File" --> "xy"
        "Atlas_File" --> "size"
        "Atlas_File" --> "split"
        "Atlas_File" --> "orig/offset"
    end
```
Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/PixmapPackerIO.java:62-115]().

---

# Page: 3D Animation and Model Tools

# 3D Animation and Model Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/gdx-bullet/src/com/badlogic/gdx/physics/bullet/BulletBase.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/bmfont/BitmapFontWriter.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/NumericPanel.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/flame/Slider.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/BMFontUtil.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Hiero.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/HieroSettings.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Kerning.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/Glyph.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/GlyphPage.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/UnicodeFont.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/effects/ColorEffect.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/imagepacker/ImagePacker.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java
- gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java
- gdx/test/com/badlogic/gdx/graphics/g3d/utils/AnimationControllerTest.java
- gdx/test/com/badlogic/gdx/graphics/g3d/utils/AnimationDescTest.java
- tests/gdx-tests-android/assets/data/g3d/concrete.png
- tests/gdx-tests-android/assets/data/g3d/skydome.g3db
- tests/gdx-tests-android/assets/data/g3d/skydome.png

</details>



This section covers the specialized utilities for managing 3D assets, including model loading, hierarchical transformations, and the complex animation system used to drive skeletal and node-based movements. It also covers **Hiero**, a developer tool for generating bitmap fonts.

## 3D Model Loading and Data Structure

LibGDX uses a hierarchical model system where a `Model` serves as a blueprint containing shared resources (meshes, materials, and animations), and a `ModelInstance` represents a specific, transformable occurrence of that model.

### Model Loaders
The framework provides two primary loaders for 3D data:
1.  **G3dModelLoader**: The preferred loader for production. It parses `.g3dj` (JSON) or `.g3db` (Binary) formats, optimized for LibGDX. It handles complex data including vertex attributes, materials, node hierarchies, and skeletal animations.
2.  **ObjLoader**: A loader for the Wavefront `.obj` format. It is intended for testing or simple geometry as it does not support animations and has limited material support.

### Model Hierarchy and Components
The following diagram illustrates how data flows from a raw file into the live rendering components.

**Model Data to Rendering Mapping**
```mermaid
graph TD
    subgraph "File_System_Space"
        ["G3DJ_File"]
        ["OBJ_File"]
    end

    subgraph "Data_Loading_Space"
        ["G3dModelLoader"]
        ["ObjLoader"]
        ["ModelData"]
    end

    subgraph "Code_Entity_Space"
        ["Model"]
        ["ModelInstance"]
        ["Node"]
        ["NodePart"]
        ["MeshPart"]
        ["Material"]
    end

    ["G3DJ_File"] --> ["G3dModelLoader"]
    ["OBJ_File"] --> ["ObjLoader"]
    ["G3dModelLoader"] --> ["ModelData"]
    ["ObjLoader"] --> ["ModelData"]
    ["ModelData"] --> ["Model"]
    ["Model"] --> ["ModelInstance"]
    ["ModelInstance"] -- "contains" --> ["Node"]
    ["Node"] -- "contains" --> ["NodePart"]
    ["NodePart"] -- "references" --> ["MeshPart"]
    ["NodePart"] -- "references" --> ["Material"]
```

### Key Data Structures
| Class | Description |
| :--- | :--- |
| `Node` | A point in the hierarchy with a `localTransform` (relative to parent) and a `globalTransform` [gdx/src/com/badlogic/gdx/graphics/g3d/model/Node.java:31-50](). |
| `NodePart` | Links a specific `MeshPart` to a `Material` for rendering [gdx/src/com/badlogic/gdx/graphics/g3d/model/NodePart.java:29-33](). |
| `Animation` | A collection of `NodeAnimation` objects that modify node transforms over time [gdx/src/com/badlogic/gdx/graphics/g3d/model/Animation.java:24-30](). |
| `Renderable` | The final object passed to the `ModelBatch`, containing the `meshPart`, `material`, and `worldTransform` [gdx/src/com/badlogic/gdx/graphics/g3d/Renderable.java:71-94](). |

---

## 3D Animation System

LibGDX animations are driven by modifying the `localTransform` of `Node` objects within a `ModelInstance`.

### BaseAnimationController
The `BaseAnimationController` is the low-level engine that applies `Animation` data to a `ModelInstance`. It calculates interpolated transforms (LERP for translation/scale, SLERP for rotation) between `NodeKeyframe` entries [gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java:39-44]().
*   **Transform Application**: Uses a `Pool` of `Transform` objects to handle `translation`, `rotation`, and `scale` updates efficiently [gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java:40-44]().
*   **Interpolation**: The `Transform.lerp` method performs linear interpolation for vectors and spherical linear interpolation (slerp) for quaternions [gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java:66-75]().
*   **Lifecycle**: Animation application is wrapped in `begin()`, `apply()`, and `end()` blocks to batch node updates and trigger `target.calculateTransforms()` [gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java:111-133]().

### AnimationController
A high-level wrapper extending `BaseAnimationController` that manages animation state machines, including queuing and blending [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:37-38]().
*   **AnimationDesc**: A descriptor class tracking `speed`, `time`, `offset`, `duration`, and `loopCount` for a specific playing animation [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:55-70]().
*   **setAnimation()**: Immediately replaces the current animation. If `loopCount` is -1, it loops infinitely [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:200-204]().
*   **animate()**: Transitions to a new animation by blending from the current state over a `transitionTime` [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:218-223]().
*   **action()**: Plays a one-off animation (like a "hit" or "jump") on top of the current looping animation [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:249-254]().

**Animation Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant AC["AnimationController"]
    participant BAC["BaseAnimationController"]
    participant MI["ModelInstance"]
    participant N["Node"]

    User->>AC: animate("Walk", -1, 1.0f, listener)
    AC->>AC: update(deltaTime)
    AC->>BAC: begin()
    AC->>BAC: apply(Animation, time, weight)
    Note over BAC: getTranslationAtTime() / getRotationAtTime()
    BAC->>BAC: Interpolate between Keyframes
    AC->>BAC: end()
    BAC->>N: update localTransform
    BAC->>MI: calculateTransforms()
    MI->>N: calculateWorldTransform()
```
**Sources:** [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:76-107](), [gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java:118-133](), [gdx/test/com/badlogic/gdx/graphics/g3d/utils/AnimationControllerTest.java:78-92]().

---

## Hiero Bitmap Font Tool

**Hiero** is a desktop utility in `gdx-tools` used to convert System Fonts or TTF files into the `BMFont` format (`.fnt` and `.png`) compatible with `BitmapFont` [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Hiero.java:108-113]().

### Features and Implementation
*   **UnicodeFont**: The core class representing the font data, supporting effects and glyph packing [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/UnicodeFont.java:59-75]().
*   **Effects Pipeline**: Supports `ColorEffect`, `GradientEffect`, `OutlineEffect`, and `ShadowEffect` [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Hiero.java:73-82]().
*   **Kerning**: Loads kerning information directly from TTF files to ensure proper character spacing in the exported `.fnt` file [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Kerning.java:44-65]().

### Data Flow in Hiero
```mermaid
graph LR
    subgraph "Input_Sources"
        ["TTF_File"]
        ["System_Font"]
    end

    subgraph "Hiero_Processing"
        ["UnicodeFont"]
        ["GlyphPage"]
        ["Effect_Pipeline"]
    end

    subgraph "Serialization"
        ["BMFontUtil"]
        ["BitmapFontWriter"]
    end

    subgraph "Final_Assets"
        ["FNT_Descriptor"]
        ["PNG_Atlas"]
    end

    ["TTF_File"] --> ["UnicodeFont"]
    ["System_Font"] --> ["UnicodeFont"]
    ["UnicodeFont"] --> ["Effect_Pipeline"]
    ["Effect_Pipeline"] --> ["GlyphPage"]
    ["GlyphPage"] --> ["BMFontUtil"]
    ["BMFontUtil"] --> ["BitmapFontWriter"]
    ["BitmapFontWriter"] --> ["FNT_Descriptor"]
    ["BitmapFontWriter"] --> ["PNG_Atlas"]
```

### BitmapFontWriter
This utility handles the serialization of `BitmapFontData` into AngelCode BMFont format. It supports both `Text` (standard for LibGDX) and `XML` formats [extensions/gdx-tools/src/com/badlogic/gdx/tools/bmfont/BitmapFontWriter.java:39-45](). It captures specific font metrics:
*   **Padding**: Applied to each glyph for effects like shadows [extensions/gdx-tools/src/com/badlogic/gdx/tools/bmfont/BitmapFontWriter.java:66-78]().
*   **FontInfo**: Stores face name, size, and styling metadata [extensions/gdx-tools/src/com/badlogic/gdx/tools/bmfont/BitmapFontWriter.java:87-110]().

**Sources:**
*   `AnimationController` logic: [gdx/src/com/badlogic/gdx/graphics/g3d/utils/AnimationController.java:37-160]()
*   `BaseAnimationController` interpolation: [gdx/src/com/badlogic/gdx/graphics/g3d/utils/BaseAnimationController.java:39-100]()
*   `Hiero` tool entry: [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Hiero.java:108-175]()
*   `BitmapFontWriter` formatting: [extensions/gdx-tools/src/com/badlogic/gdx/tools/bmfont/BitmapFontWriter.java:171-196]()
*   `UnicodeFont` management: [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/UnicodeFont.java:126-160]()
*   `Kerning` logic: [extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/Kerning.java:33-65]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-robovm/build-objectal.sh
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSDevice.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/custom/HWMachine.java
- tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java
- tests/gdx-tests-iosrobovm/Info.plist.xml
- tests/gdx-tests-iosrobovm/robovm.xml
- tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FullscreenTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/math/CollisionPlaygroundTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java

</details>



The LibGDX framework includes a comprehensive testing infrastructure to ensure its stability and correctness across various platforms. This system is built around a central registry of tests, `GdxTests`, and provides platform-specific runners for execution on desktop, mobile, and web, as well as for automated continuous integration.

This page provides a high-level overview of the LibGDX testing infrastructure. For detailed information on specific components and their usage, please refer to the linked child pages.

## Test Suite Structure

The core of the LibGDX test suite is the `GdxTests` class [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:110-110](), which acts as a registry for all individual test cases. Each test case is a class that extends `GdxTest` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:107-109](). This centralized approach allows for easy management and execution of tests across different environments.

The registry contains a static list named `tests` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:111-111]() that includes a wide variety of functional and regression tests, ranging from `AccelerometerTest` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:114-114]() to complex 3D scenarios like `ShadowMappingTest` [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:72-72]().

### Registry Relationship Diagram

```mermaid
graph TD
    subgraph "Registry Layer"
        GdxTests["GdxTests"]
    end

    subgraph "Base Definitions"
        GdxTest["GdxTest (Base Class)"]
    end

    subgraph "Concrete Test Implementations"
        FullscreenTest["FullscreenTest"]
        CollisionPlaygroundTest["CollisionPlaygroundTest"]
        BulletTestCollection["BulletTestCollection"]
        Animation3DTest["Animation3DTest"]
    end

    GdxTests -- "contains List<Class<? extends GdxTest>>" --> GdxTest
    FullscreenTest -- "extends" --> GdxTest
    CollisionPlaygroundTest -- "extends" --> GdxTest
    BulletTestCollection -- "extends" --> GdxTest
    Animation3DTest -- "extends" --> GdxTest
```
Sources: [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:107-111](), [tests/gdx-tests/src/com/badlogic/gdx/tests/FullscreenTest.java:28-28](), [tests/gdx-tests/src/com/badlogic/gdx/tests/math/CollisionPlaygroundTest.java:51-51]()

For details on how these tests are registered and executed on different platforms, see [Test Suite and Runners](#8.1).

## Platform-Specific Test Runners

LibGDX provides dedicated test runners for different target platforms, enabling developers to execute the `GdxTests` suite in various environments. These runners handle the platform-specific setup and execution of the `GdxTest` instances.

*   **Desktop Testing:** The `LwjglDebugStarter` [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:24-24]() is used for running tests on desktop platforms using the LWJGL backend. It initializes an `LwjglApplication` [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:42-42]() with a specific `GdxTest` instance.
*   **Web Testing:** For web applications, the `GwtTestWrapper` [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:121-121]() facilitates running tests within a GWT environment. It uses an `Instancer` array [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:123-124]() to provide instances of tests compatible with the browser environment.
*   **iOS Testing:** The `IOSRobovmTests` [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:25-25]() class acts as the entry point for iOS, utilizing `IOSApplication` [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:31-31]() and `IosTestWrapper`.

### Runner Architecture Diagram

```mermaid
graph TD
    subgraph "Core Test Registry"
        Registry["GdxTests.tests"]
    end

    subgraph "Platform Runners"
        LWJGL["LwjglDebugStarter"]
        GWT["GwtTestWrapper"]
        iOS["IOSRobovmTests"]
    end

    subgraph "Backend Implementations"
        LwjglApp["LwjglApplication"]
        GwtApp["GWT Application Context"]
        IOSApp["IOSApplication"]
    end

    Registry -- "Selects Test" --> LWJGL
    Registry -- "Selects Test" --> GWT
    Registry -- "Selects Test" --> iOS

    LWJGL -- "Instantiates" --> LwjglApp
    GWT -- "Uses Instancer for" --> GwtApp
    iOS -- "Instantiates" --> IOSApp
```
Sources: [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:24-42](), [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:121-126](), [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:25-32]()

For a deeper dive into the specifics of each test runner and how they integrate with the `GdxTests` registry, see [Test Suite and Runners](#8.1).

## CI/CD Integration

The LibGDX project leverages GitHub Actions for its Continuous Integration and Continuous Deployment (CI/CD) pipeline. This ensures that code changes are automatically built, tested, and validated across all supported platforms.

Key aspects of the pipeline include:
*   **Native Library Builds:** Automated scripts for compiling platform-specific natives, such as `build-objectal.sh` [backends/gdx-backend-robovm/build-objectal.sh:1-27]() for iOS audio.
*   **Headless Testing:** Automated tests run in a headless environment to validate core logic without requiring a GPU or display.
*   **Cross-Platform Validation:** Ensuring that `robovm.xml` [tests/gdx-tests-iosrobovm/robovm.xml:1-59]() and `Info.plist.xml` [tests/gdx-tests-iosrobovm/Info.plist.xml:1-55]() configurations remain valid for mobile deployment.

For more information on the specific GitHub Actions workflows and their roles in the build process, see [CI/CD and Build Pipeline](#8.2).

---

# Page: Test Suite and Runners

# Test Suite and Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidVisibilityListener.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplicationConfiguration.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessFileHandle.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessFiles.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessNativesLoader.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockAudioDevice.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockAudioRecorder.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockMusic.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/audio/MockSound.java
- backends/gdx-backend-robovm/build-objectal.sh
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/IOSDevice.java
- backends/gdx-backend-robovm/src/com/badlogic/gdx/backends/iosrobovm/custom/HWMachine.java
- gdx/src/com/badlogic/gdx/AbstractInput.java
- tests/gdx-tests-android/AndroidManifest.xml
- tests/gdx-tests-android/res/values/ids.xml
- tests/gdx-tests-android/res/values/strings.xml
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/AndroidTestStarter.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/FragmentTestStarter.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/MatrixTest.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/MicroBenchmarks.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/WindowedTest.java
- tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java
- tests/gdx-tests-iosrobovm/Info.plist.xml
- tests/gdx-tests-iosrobovm/robovm.xml
- tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/BackTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/FullscreenTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/examples/MoveSpriteExample.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/math/CollisionPlaygroundTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java

</details>



The LibGDX testing infrastructure provides a comprehensive set of tools for validating framework functionality across different backends. It consists of a centralized registry of functional tests, platform-specific launchers, and a specialized headless backend for automated environments.

## GdxTests Registry

The core of the testing suite is `GdxTests`, a central registry located in the `gdx-tests` module. This class maintains a list of all functional tests that implement the `GdxTest` interface.

### Key Components
*   **GdxTest**: An abstract class that implements `ApplicationListener` and `InputAdapter`, providing a base for all functional tests [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTest.java:34-34]().
*   **tests**: A static `List<Class<? extends GdxTest>>` containing all registered tests [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:111-111]().
*   **Registration**: Developers add new tests by appending their class to the `tests` list [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:107-111]().

### Data Flow: Test Registry Architecture
The following diagram illustrates how tests move from the registry to platform-specific launchers.

**Diagram: Test Registry Architecture**
```mermaid
graph TD
    subgraph "gdx-tests Module"
        GT["GdxTests.java"]
        GTest["GdxTest.java (Abstract)"]
        Concrete["Concrete Tests (e.g., Box2DTest)"]
    end

    subgraph "Platform Launchers"
        LWJGL["LwjglDebugStarter"]
        Android["AndroidTestStarter"]
        GWT["GwtTestWrapper"]
        IOS["IOSRobovmTests"]
    end

    Concrete -- "extends" --> GTest
    GT -- "holds list of" --> Concrete
    GT -- "provides names/instances to" --> LWJGL
    GT -- "provides names/instances to" --> Android
    GT -- "provides names/instances to" --> GWT
    GT -- "instantiated via IosTestWrapper in" --> IOS
```
Sources: [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTests.java:107-113](), [tests/gdx-tests/src/com/badlogic/gdx/tests/utils/GdxTest.java:34-34](), [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:31-31]().

## Desktop Testing: LwjglDebugStarter

For rapid development and debugging of native code or framework features on the desktop, the `LwjglDebugStarter` is used. This class provides a `main` method that manually instantiates a specific test and launches it using the `LwjglApplication` [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:24-43]().

*   **Manual Configuration**: Developers can hardcode the test to run by instantiating it directly (e.g., `new ScrollPaneScrollBarsTest()`) [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:32-32]().
*   **Native Loading**: It includes hooks (often commented out during standard use) for loading native libraries like `gdx-audio`, `gdx-image`, and `gdx-freetype` manually for debugging native-side issues [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:26-30]().

Sources: [tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglDebugStarter.java:19-43]().

## Web Testing: GwtTestWrapper

The GWT backend uses `GwtTestWrapper` to expose the test suite to the browser. Unlike desktop launchers that can use reflection, GWT requires explicit instantiation due to JavaScript cross-compilation constraints.

*   **AbstractTestWrapper**: The base class managing the selection UI in the browser [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:121-121]().
*   **GwtInstancer**: An internal mechanism to lazily instantiate tests when selected in the GWT UI [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:126-130]().

Sources: [tests/gdx-tests-gwt/src/com/badlogic/gdx/tests/gwt/client/GwtTestWrapper.java:121-130]().

## Android Testing: AndroidTestStarter

On Android, the `AndroidTestStarter` acts as a `ListActivity` that displays all available tests from `GdxTests` [tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/AndroidTestStarter.java:38-48]().

*   **Test Selection**: When a list item is clicked, the activity puts the test name into a `Bundle` and starts `GdxTestActivity` [tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/AndroidTestStarter.java:66-82]().
*   **Permissions**: The starter handles runtime permission requests for features like `RECORD_AUDIO` required by specific tests [tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/AndroidTestStarter.java:56-64]().
*   **Fragment Support**: `FragmentTestStarter` provides an alternative UI using `AndroidFragmentApplication` for testing LibGDX within Android Fragments [tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/FragmentTestStarter.java:28-31]().

Sources: [tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/AndroidTestStarter.java:38-83](), [tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/FragmentTestStarter.java:28-59]().

## iOS Testing: IOSRobovmTests

Testing on iOS is handled via the `IOSRobovmTests` class, which uses the RoboVM backend to launch tests on devices or simulators.

*   **Application Delegate**: It extends `IOSApplication.Delegate` to manage the iOS lifecycle [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:25-25]().
*   **IosTestWrapper**: Similar to the GWT and Android starters, it uses a wrapper to provide a test selection interface [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:31-31]().
*   **Native Configuration**: The `robovm.xml` file specifies resource directories (linking to Android assets) and forced link classes to prevent the tree shaker from removing UI and particle classes needed by tests [tests/gdx-tests-iosrobovm/robovm.xml:9-35]().

Sources: [tests/gdx-tests-iosrobovm/src/com/badlogic/gdx/tests/IOSRobovmTests.java:25-38](), [tests/gdx-tests-iosrobovm/robovm.xml:1-59]().

## Automated Testing: Headless Backend

The `HeadlessApplication` is designed for environments without a graphical user interface, such as servers or CI/CD pipelines. It implements the `Application` interface but uses "Mock" versions of subsystems that require hardware.

### Mock Implementations
The headless backend replaces hardware-dependent interfaces with no-op or simulated versions:
*   **MockGraphics**: Simulates a display and manages frame timing [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:71-72]().
*   **MockAudio**: Provides stubs for `Audio`, `Sound`, and `Music` [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:73-73]().
*   **MockInput**: Implements the `Input` interface without hardware events [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:74-74]().

### Execution Loop
The `HeadlessApplication` runs a dedicated `mainLoopThread` [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:89-103](). It attempts to maintain a target frame rate defined in `HeadlessApplicationConfiguration` [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:112-124]().

**Diagram: Headless Application Lifecycle**
```mermaid
sequenceDiagram
    participant App as "HeadlessApplication"
    participant MLT as "mainLoopThread"
    participant AL as "ApplicationListener"
    participant MG as "MockGraphics"

    App->>MLT: "initialize() & start()"
    MLT->>AL: "create()"
    loop "while running"
        MLT->>App: "executeRunnables()"
        MLT->>MG: "incrementFrameId()"
        MLT->>AL: "render()"
        MLT->>MG: "updateTime()"
        MLT->>MLT: "Thread.sleep() (throttle via getTargetRenderInterval())"
    end
    MLT->>AL: "pause()"
    MLT->>AL: "dispose()"
```
Sources: [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:85-144]().

### Headless Configuration
| Field | Purpose |
| :--- | :--- |
| `updatesPerSecond` | Sets the target frequency for the `render()` loop [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:72-72](). |
| `preferencesDirectory` | Defines where `Preferences` files are stored on disk [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:76-76](). |

Sources: [backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/HeadlessApplication.java:61-76]().

---

# Page: CI/CD and Build Pipeline

# CI/CD and Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-publish.yml
- .github/workflows/build-pullrequest.yml
- .github/workflows/fix-formatting.yml
- .github/workflows/gradle-wrapper-validation.yml
- CHANGES
- backends/gdx-backend-android/AndroidManifest.xml
- backends/gdx-backend-android/build.gradle
- build.gradle
- gdx/src/com/badlogic/gdx/Version.java
- gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java
- gradle.properties
- gradle/dependencies.gradle
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- publish.gradle
- settings.gradle
- tests/gdx-tests-android/build.gradle
- tests/gdx-tests-gwt/build.gradle
- tests/gdx-tests/build.gradle
- tests/gdx-tests/res/com/badlogic/gdx/GdxTests.gwt.xml

</details>



The libGDX build pipeline is a complex multi-stage infrastructure designed to handle cross-platform compilation of Java code and native C++ binaries. It leverages GitHub Actions for continuous integration, `gdx-jnigen` for native glue code generation, and Gradle for dependency management and publishing.

## Infrastructure Overview

The pipeline is primarily defined through GitHub Actions workflows located in `.github/workflows/`. These workflows manage everything from code style enforcement to the compilation of native libraries for Windows, Linux, macOS, Android, and iOS.

### Workflow Architecture

| Workflow | File Path | Purpose |
| :--- | :--- | :--- |
| **Build and Publish** | [.github/workflows/build-publish.yml:1-15]() | Compiles all native libraries, runs full builds, and handles deployment to Maven Central. |
| **Build Pull Request** | [.github/workflows/build-pullrequest.yml:1-5]() | Validates incoming contributions by running tests and checking generated code consistency. |
| **Gradle Wrapper Validation** | [.github/workflows/gradle-wrapper-validation.yml]() | Ensures the integrity of the Gradle wrapper executable. |
| **Fix Formatting** | [.github/workflows/fix-formatting.yml]() | Automatically applies Spotless formatting rules to pull requests. |

Sources: [.github/workflows/build-publish.yml:1-15](), [.github/workflows/build-pullrequest.yml:1-5]()

## Native Library Build Process

libGDX uses a "Build and Publish" workflow to compile native binaries for all supported platforms. This is a multi-job workflow where each platform is built on a specific runner type to ensure compatibility.

### Native Compilation Flow

The process follows a pattern of generating C++ headers/code via `jniGen`, compiling via platform-specific toolchains, and packing artifacts.

Title: Native Build Data Flow
```mermaid
graph TD
    subgraph "Source Space"
        JAVA_SRC["Java Native Methods"]
        CPP_SRC["C++ Implementation"]
    end

    subgraph "Code Entity Space (Gradle Tasks)"
        JNIGEN[":jniGen"]
        BUILD_WIN["jnigenBuildWindows64"]
        BUILD_MAC["jnigenBuildMacOsX64"]
        BUILD_IOS["jnigenBuildIOS"]
        BUILD_AND["jnigenBuildAndroid"]
    end

    subgraph "Artifact Space"
        DLL[".dll (Windows)"]
        DYLIB[".dylib (macOS)"]
        SO[".so (Linux/Android)"]
        A[".a / .xcframework (iOS)"]
    end

    JAVA_SRC --> JNIGEN
    JNIGEN --> BUILD_WIN
    JNIGEN --> BUILD_MAC
    JNIGEN --> BUILD_IOS
    JNIGEN --> BUILD_AND

    BUILD_WIN --> DLL
    BUILD_MAC --> DYLIB
    BUILD_IOS --> A
    BUILD_AND --> SO
```
Sources: [.github/workflows/build-publish.yml:35-182](), [build.gradle:25-25]()

### Platform-Specific Implementations

1.  **Windows**: Built on `ubuntu-22.04` using the `mingw-w64` cross-compilation toolchain [.github/workflows/build-publish.yml:107-132]().
2.  **macOS**: Built on `macos-15` runners. It includes a mandatory code-signing step for `.dylib` files to support running multiple instances on modern macOS [.github/workflows/build-publish.yml:52-81]().
3.  **iOS**: Compiles native libraries and also runs `build-objectal.sh` for the RoboVM backend audio support [.github/workflows/build-publish.yml:18-40]().
4.  **Android**: Requires a specific NDK version (currently `r25c`). The environment variable `NDK_HOME` is set dynamically during the run [.github/workflows/build-publish.yml:144-171]().
5.  **Linux**: Executed within a specialized Docker container via a local action [.github/workflows/build-publish.yml:89-100]().

Sources: [.github/workflows/build-publish.yml:18-171]()

## Pull Request Validation

The `build-pullrequest.yml` workflow acts as the primary gatekeeper for the `master` branch.

### Key Validation Steps
*   **MetalANGLE Consistency**: The workflow runs `./gradlew :backends:gdx-backend-robovm-metalangle:generate` and checks if the git status is "porcelain". This ensures that the generated MetalANGLE backend code is up-to-date with its templates [.github/workflows/build-pullrequest.yml:28-32]().
*   **Natives Fetching**: Before building Java code, it executes `fetchNatives` to pull existing nightlies, ensuring the test environment has access to required binaries [.github/workflows/build-pullrequest.yml:36-37]().
*   **Spotless**: Code style is enforced using the Spotless plugin with an Eclipse formatter configuration [.build.gradle:106-118]().

Sources: [.github/workflows/build-pullrequest.yml:28-37](), [build.gradle:106-118]()

## Publishing and Deployment

The project uses `maven-publish` and `signing` plugins to distribute artifacts.

### Staging and Maven Central
libGDX uses a two-tier publishing strategy:
1.  **Snapshots**: Published directly to Sonatype's snapshot repository if the version ends in `-SNAPSHOT` [.publish.gradle:112-124]().
2.  **Releases**: For release builds (triggered by the `RELEASE` property), artifacts are first dumped to a local `staging-deploy` directory [.publish.gradle:115-115](). Then, **JReleaser** is used to deploy these artifacts to the Maven Central Portal via their API [.publish.gradle:146-165]().

### Artifact Structure
Native libraries are published with a `-platform` suffix (e.g., `gdx-platform`). The `mavenPlatform` publication handles the inclusion of various native jars:
*   `jnigenJarNativesDesktop`: Contains Windows, Linux, and macOS binaries [.publish.gradle:66-67]().
*   `jnigenJarNativesAndroid`: Separate artifacts for `arm64-v8a`, `armeabi-v7a`, `x86_64`, and `x86` [.publish.gradle:69-77]().
*   `jnigenJarNativesIOS`: Contains the iOS static libraries [.publish.gradle:79-80]().

Title: Publishing Logic Hierarchy
```mermaid
classDiagram
    class BuildScript {
        +isReleaseBuild() bool
        +getSnapshotRepositoryUrl() String
    }
    class PublishConfig {
        +mavenJava(Publication)
        +mavenPlatform(Publication)
    }
    class JReleaser {
        +deploy()
        +mavenCentral()
    }

    BuildScript --> PublishConfig : defines logic
    PublishConfig --> JReleaser : feeds staging-deploy
    JReleaser ..> MavenCentral : final destination
```
Sources: [build.gradle:36-53](), [publish.gradle:21-108](), [publish.gradle:146-171]()

## Gradle Configuration and Dependencies

Dependency versions are centralized in `gradle/dependencies.gradle`. This file defines versions for LWJGL, GWT, Android, and RoboVM [.gradle/dependencies.gradle:17-43]().

### Versioning
The project version is defined in `gradle.properties` [.gradle.properties:7-7](). The `Version.java` class in the `gdx` module provides runtime access to this version string, which is split into `MAJOR`, `MINOR`, and `REVISION` components [.gdx/src/com/badlogic/gdx/Version.java:24-47]().

### Native Loading at Runtime
The `GdxNativesLoader` class is responsible for triggering the `SharedLibraryLoader` to extract and load the `gdx` native library [.gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java:19-32](). This mechanism is bypassed if `disableNativesLoading` is set to true [.gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java:28-28]().

Sources:
*   Workflows: [.github/workflows/build-publish.yml](), [.github/workflows/build-pullrequest.yml]()
*   Build Logic: [build.gradle](), [publish.gradle](), [gradle/dependencies.gradle]()
*   Version Management: [gradle.properties](), [gdx/src/com/badlogic/gdx/Version.java]()
*   Native Loading: [gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGES
- backends/gdx-backend-android/AndroidManifest.xml
- backends/gdx-backend-android/build.gradle
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplicationBase.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidDaydream.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidFragmentApplication.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphicsLiveWallpaper.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidLiveWallpaper.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidLiveWallpaperService.java
- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidWallpaperListener.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/emu/com/badlogic/gdx/math/Matrix4.java
- build.gradle
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/JointDef.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/World.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/WorldManifold.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/joints/MotorJoint.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/joints/MotorJointDef.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/com/badlogic/gdx/physics/box2d/joints/WeldJointDef.java
- extensions/gdx-box2d/gdx-box2d-gwt/src/com/badlogic/gdx/physics/box2d/gwt/emu/org/jbox2d/dynamics/joints/MotorJoint.java
- extensions/gdx-box2d/gdx-box2d/jni/Box2D/CHANGES
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/Body.java
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/World.java
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/joints/WeldJoint.java
- extensions/gdx-box2d/gdx-box2d/src/com/badlogic/gdx/physics/box2d/joints/WeldJointDef.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/distancefield/DistanceFieldGenerator.java
- extensions/gdx-tools/src/com/badlogic/gdx/tools/hiero/unicodefont/effects/DistanceFieldEffect.java
- gdx/src/com/badlogic/gdx/Version.java
- gdx/src/com/badlogic/gdx/assets/AssetDescriptor.java
- gdx/src/com/badlogic/gdx/assets/AssetLoadingTask.java
- gdx/src/com/badlogic/gdx/assets/AssetManager.java
- gdx/src/com/badlogic/gdx/assets/loaders/AssetLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/AsynchronousAssetLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/BitmapFontLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/MusicLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/PixmapLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/SkinLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/SoundLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/SynchronousAssetLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/TextureAtlasLoader.java
- gdx/src/com/badlogic/gdx/assets/loaders/TextureLoader.java
- gdx/src/com/badlogic/gdx/graphics/g2d/Batch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/CpuSpriteBatch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonRegion.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonRegionLoader.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSprite.java
- gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSpriteBatch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/Sprite.java
- gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java
- gdx/src/com/badlogic/gdx/graphics/g2d/SpriteCache.java
- gdx/src/com/badlogic/gdx/math/Affine2.java
- gdx/src/com/badlogic/gdx/math/EarClippingTriangulator.java
- gdx/src/com/badlogic/gdx/math/MathUtils.java
- gdx/src/com/badlogic/gdx/math/Matrix3.java
- gdx/src/com/badlogic/gdx/math/Matrix4.java
- gdx/src/com/badlogic/gdx/math/Plane.java
- gdx/src/com/badlogic/gdx/math/Quaternion.java
- gdx/src/com/badlogic/gdx/math/Vector.java
- gdx/src/com/badlogic/gdx/math/Vector2.java
- gdx/src/com/badlogic/gdx/math/Vector3.java
- gdx/src/com/badlogic/gdx/math/Vector4.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/Actions.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Value.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Widget.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/WidgetGroup.java
- gdx/src/com/badlogic/gdx/utils/GdxNativesLoader.java
- gdx/src/com/badlogic/gdx/utils/PoolManager.java
- gdx/src/com/badlogic/gdx/utils/Pools.java
- gdx/test/com/badlogic/gdx/math/MathUtilsTest.java
- gdx/test/com/badlogic/gdx/math/Vector4Test.java
- gradle.properties
- gradle/dependencies.gradle
- publish.gradle
- settings.gradle
- tests/gdx-tests-android/build.gradle
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/LiveWallpaper.java
- tests/gdx-tests-android/src/com/badlogic/gdx/tests/android/LivewallpaperSettings.java
- tests/gdx-tests-gwt/build.gradle
- tests/gdx-tests/build.gradle
- tests/gdx-tests/res/com/badlogic/gdx/GdxTests.gwt.xml
- tests/gdx-tests/src/com/badlogic/gdx/tests/Affine2Test.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/CpuSpriteBatchTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/EarClippingTriangulatorTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GroupTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/MatrixJNITest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PolygonRegionTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/PolygonSpriteTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/SpriteBatchPerformanceTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/Vector2dTest.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/gwt/GwtInputTest.java

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the LibGDX framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow associated with core LibGDX systems.

## Core Framework Concepts

### Application Lifecycle
The execution environment for a LibGDX game. Each platform (Android, iOS, Desktop, Web) implements the `Application` interface to manage the main loop and system events.
*   **Main Loop**: A continuous loop that calls `ApplicationListener#render()` [CHANGES:73]().
*   **Delta Time**: The time elapsed between the current and previous frame, typically retrieved via `Gdx.graphics.getDeltaTime()`. The framework prevents this from being negative [CHANGES:60]().

### Backends
Platform-specific implementations of LibGDX interfaces.
*   **LWJGL/LWJGL3**: Desktop backends using the Lightweight Java Game Library. LWJGL3 is the modern standard, supporting GLFW and OpenAL [gradle/dependencies.gradle:31-32](), [gradle/dependencies.gradle:53-90]().
*   **Android**: Backend using `AndroidApplication`, which manages `AndroidGraphics`, `AndroidInput`, and `AndroidAudio` [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:47-51]().
*   **RoboVM**: The backend used for iOS support, recently updated to version 2.3.24 [gradle/dependencies.gradle:25](), [CHANGES:45]().
*   **GWT**: The Google Web Toolkit backend for browser-based games, using WebGL and Web Audio [gradle/dependencies.gradle:26]().

## Graphics and Rendering

### Batching
The process of grouping multiple draw calls into a single OpenGL command to reduce overhead.
*   **SpriteBatch**: The primary class for 2D batching. It uses a `Mesh` to hold vertex data and flushes to the GPU when the buffer is full or `end()` is called [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:38](). It defaults to `VertexBufferObject` when GLES 3 is unavailable [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:41]().
*   **PolygonSpriteBatch**: Similar to `SpriteBatch` but supports custom polygons and triangulation [gdx/src/com/badlogic/gdx/graphics/g2d/PolygonSpriteBatch.java]().

### Mesh
A collection of vertices and indices that define geometry in 3D or 2D space.
*   **VertexAttribute**: Defines a single component of a vertex, such as `Usage.Position` or `Usage.TextureCoordinates` [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:118-120]().
*   **VAO (Vertex Array Object)**: An OpenGL object that encapsulates vertex attribute state. `SpriteBatch` uses `VertexBufferObjectWithVAO` if `Gdx.gl30` is available [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java:109]().

### BitmapFont
A text rendering system that uses a texture containing glyphs and a `.fnt` file describing their coordinates.
*   **GlyphLayout**: Computes the layout (wrapping, alignment) of a string for rendering. Recently updated to support "Justify" options [CHANGES:47]().
*   **BitmapFontCache**: Caches the vertex data of static text to avoid recomputing layouts every frame. Clearing it resets the glyph count [CHANGES:10]().

**Text Rendering Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        String["Raw String: 'Hello'"]
    end

    subgraph "Code Entity Space"
        BF["com.badlogic.gdx.graphics.g2d.BitmapFont"]
        GL["com.badlogic.gdx.graphics.g2d.GlyphLayout"]
        BFC["com.badlogic.gdx.graphics.g2d.BitmapFontCache"]
        SB["com.badlogic.gdx.graphics.g2d.SpriteBatch"]
    end

    String --> GL
    BF --> GL
    GL -- "setText(font, string)" --> GL
    GL -- "Computed Glyphs" --> BFC
    BFC -- "draw(batch)" --> SB
    SB -- "glDrawElements" --> GPU["GPU / OpenGL"]
```
Sources: [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFont.java](), [gdx/src/com/badlogic/gdx/graphics/g2d/GlyphLayout.java](), [gdx/src/com/badlogic/gdx/graphics/g2d/BitmapFontCache.java](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java]()

## Scene2D (UI Framework)

### Actor
The fundamental 2D scene graph node. It possesses a position, size, scale, and rotation [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:41-43]().
*   **Actions**: Temporal behaviors (like fading or moving) applied to an `Actor` via `act(float)` [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:103-119]().
*   **Listeners**: Objects that handle input or programmatic events, stored in `listeners` and `captureListeners` [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:72-73]().

### Stage
A container and controller for a hierarchy of `Actor` instances. It manages the `Viewport` and distributes input events [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:51](). It uses a `root` Group to hold all actors [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:118]().

### Table
A `WidgetGroup` that uses a table-based layout system to position children using `Cell` constraints [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:38-41](). It uses a `Pool` for `Cell` objects to minimize allocations [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:53-57]().

**Scene2D Hierarchy and Event Flow**
```mermaid
graph BT
    subgraph "Hierarchy"
        A["com.badlogic.gdx.scenes.scene2d.Actor"]
        G["com.badlogic.gdx.scenes.scene2d.Group"]
        T["com.badlogic.gdx.scenes.scene2d.ui.Table"]
        S["com.badlogic.gdx.scenes.scene2d.Stage"]
    end

    A -- "parent" --> G
    G -- "parent" --> T
    T -- "setStage(stage)" --> S

    subgraph "Event Propagation"
        Input["Gdx.input Event"]
        S -- "1. fire(Event) - Capture Phase" --> T
        T -- "1. fire(Event) - Capture Phase" --> G
        G -- "1. fire(Event) - Capture Phase" --> A
        A -- "2. fire(Event) - Bubble Phase" --> G
        G -- "2. fire(Event) - Bubble Phase" --> T
        T -- "2. fire(Event) - Bubble Phase" --> S
    end
```
Sources: [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:74](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:138-154](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:36](), [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:48]()

## Data and Utilities

### AssetManager
Loads and stores assets like textures, bitmap fonts, and sounds asynchronously [gdx/src/com/badlogic/gdx/assets/AssetManager.java:67-69](). It uses `AssetLoader` implementations for different file types [gdx/src/com/badlogic/gdx/assets/AssetManager.java:105-122]().

### Memory Management (Pooling)
A technique to avoid frequent Garbage Collection (GC) by reusing objects.
*   **Pool**: A collection of objects of a certain type that can be "obtained" and then "freed" [gdx/src/com/badlogic/gdx/utils/Pool.java]().
*   **PoolManager**: A utility for managing multiple pools. LibGDX core classes now use pre-populated pools in `PoolManager` to avoid reflection [CHANGES:76](), [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:70]().

### Json Serialization
A system for reading and writing Java objects to/from JSON.
*   **JsonValue**: A light-weight representation of a JSON element. Recently updated to include a `last` pointer for O(1) appends [CHANGES:78](), [gdx/src/com/badlogic/gdx/utils/JsonValue.java]().
*   **JsonMatcher**: A utility to extract values using pattern matching [CHANGES:83]().

## Math and Geometry

### Vectors and Matrices
*   **Vector2 / Vector3**: Representations of 2D and 3D points or directions [gdx/src/com/badlogic/gdx/math/Vector2.java](), [gdx/src/com/badlogic/gdx/math/Vector3.java]().
*   **Matrix4**: A column-major 4x4 matrix used for transformations [gdx/src/com/badlogic/gdx/math/Matrix4.java:21-29]().
*   **Quaternion**: Used for representing 3D rotations, stored as `x, y, z, w` components [gdx/src/com/badlogic/gdx/math/Quaternion.java]().

### Triangulation
*   **DelaunayTriangulator**: Recently improved to handle all non-degenerate inputs using `ShewchukExactPredicates`, offering ~2x performance gains [CHANGES:12-14]().
*   **EarClippingTriangulator**: A simpler triangulation algorithm used for 2D polygons [gdx/src/com/badlogic/gdx/math/EarClippingTriangulator.java]().

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **NinePatch** | `NinePatch` | A 2D image split into 9 segments, allowing for scaling without distorting corners. Can be created from flipped `TextureAtlas` [CHANGES:66](). |
| **ShaderProgram** | `ShaderProgram` | Manages OpenGL shaders. Now supports `setUniform_iv` for integer arrays [CHANGES:84](). |
| **Viewport** | `Viewport` | Manages a `Camera` and how it maps world coordinates to screen coordinates [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:53-55](). |
| **Disposable** | `Disposable` | Interface for resources that must be manually released, like `Stage` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:66](). |

Sources: [gdx/src/com/badlogic/gdx/math/Matrix4.java](), [gdx/src/com/badlogic/gdx/graphics/g2d/SpriteBatch.java](), [gdx/src/com/badlogic/gdx/assets/AssetManager.java](), [CHANGES]()