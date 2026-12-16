<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 1 LibGDX Overview · fetched 2026-11-12 -->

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

