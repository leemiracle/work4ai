<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 12 Platform-Specific Implementation · fetched 2026-11-12 -->

# Platform-Specific Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/AndroidManifest.xml
- android/build.gradle
- android/proguard-rules.pro
- android/src/mindustry/android/AndroidLauncher.java
- android/src/mindustry/android/AndroidRhinoContext.java
- annotations/build.gradle
- build.gradle
- core/assets-raw/sprites/blocks/props/white-tree-dead.png
- core/assets-raw/sprites/blocks/props/white-tree.png
- core/assets-raw/sprites/units/assembly-drone-cell.png
- core/assets-raw/sprites/units/assembly-drone.png
- core/assets/scripts/base.js
- core/assets/scripts/global.js
- core/build.gradle
- core/src/mindustry/ClientLauncher.java
- core/src/mindustry/content/Weathers.java
- core/src/mindustry/core/Platform.java
- core/src/mindustry/editor/MapInfoDialog.java
- core/src/mindustry/maps/Maps.java
- core/src/mindustry/mod/ClassMap.java
- core/src/mindustry/mod/Scripts.java
- core/src/mindustry/net/BeControl.java
- core/src/mindustry/type/Weather.java
- desktop/build.gradle
- desktop/src/mindustry/desktop/DesktopLauncher.java
- gradle/wrapper/gradle-wrapper.jar
- gradle/wrapper/gradle-wrapper.properties
- gradlew
- gradlew.bat
- ios/src/mindustry/ios/IOSLauncher.java
- server/build.gradle
- settings.gradle
- tests/build.gradle
- tools/build.gradle
- tools/src/mindustry/tools/ScriptMainGenerator.java

</details>



## Purpose and Scope

This document describes how Mindustry abstracts platform-specific functionality across desktop, mobile (Android/iOS), and server deployments. It covers the platform interface, launcher implementations, native integrations (Steam, Discord), file system access, and platform-specific class loading mechanisms.

For information about mod loading and content parsing, see [Mod Loading and Management](#9.1). For scripting execution details, see [Content Extensions and Parsing](#9.2).

---

## Platform Abstraction Architecture

Mindustry uses the `Platform` interface to abstract platform-specific operations. Each platform (desktop, Android, iOS, server) implements this interface through its launcher class, which extends `ClientLauncher` (or runs headless for servers).

### Platform Hierarchy

```mermaid
graph TB
    Platform["Platform Interface<br/>(interface)"]
    ClientLauncher["ClientLauncher<br/>(abstract base)"]
    DesktopLauncher["DesktopLauncher"]
    AndroidLauncher["AndroidLauncher"]
    IOSLauncher["IOSLauncher"]
    
    ClientLauncher -->|"implements"| Platform
    DesktopLauncher -->|"extends"| ClientLauncher
    AndroidLauncher -->|"extends"| ClientLauncher
    IOSLauncher -->|"extends"| ClientLauncher
    
    subgraph "Platform Capabilities"
        FileChooser["showFileChooser()"]
        ModLoader["loadJar()"]
        NetProvider["getNet()"]
        ScriptContext["getScriptContext()"]
        UUID["getUUID()"]
    end
    
    Platform -.->|"defines"| FileChooser
    Platform -.->|"defines"| ModLoader
    Platform -.->|"defines"| NetProvider
    Platform -.->|"defines"| ScriptContext
    Platform -.->|"defines"| UUID
    
    subgraph "Desktop-Specific"
        Steam["Steam Integration"]
        Discord["Discord RPC"]
        NativeDialogs["Native File Dialogs"]
    end
    
    DesktopLauncher -.-> Steam
    DesktopLauncher -.-> Discord
    DesktopLauncher -.-> NativeDialogs
    
    subgraph "Android-Specific"
        DEX["DEX Class Loading"]
        SAF["Storage Access Framework"]
        AndroidContext["AndroidRhinoContext"]
    end
    
    AndroidLauncher -.-> DEX
    AndroidLauncher -.-> SAF
    AndroidLauncher -.-> AndroidContext
    
    subgraph "iOS-Specific"
        UIDocBrowser["UIDocumentBrowserViewController"]
        FileSharing["File Sharing"]
    end
    
    IOSLauncher -.-> UIDocBrowser
    IOSLauncher -.-> FileSharing
```

**Sources:** [core/src/mindustry/core/Platform.java:23-319](), [core/src/mindustry/ClientLauncher.java:34-210](), [desktop/src/mindustry/desktop/DesktopLauncher.java:37-419](), [android/src/mindustry/android/AndroidLauncher.java:32-335](), [ios/src/mindustry/ios/IOSLauncher.java:31-260]()

---

## Platform Interface

The `Platform` interface defines the contract for platform-specific operations. All platforms must implement or provide default implementations for these methods:

| Method | Purpose | Default Implementation |
|--------|---------|----------------------|
| `loadJar(Fi jar, ClassLoader parent)` | Dynamic JAR loading with child-first class loading | URLClassLoader (desktop/iOS) |
| `getNet()` | Network provider (Arc vs Steam) | `ArcNetProvider` |
| `createScripts()` | JavaScript engine initialization | `Scripts` |
| `getScriptContext()` | Rhino context setup | Standard Rhino context |
| `showFileChooser()` | Native/custom file dialogs | Platform-specific |
| `showMultiFileChooser()` | Multi-file selection | Platform-specific |
| `getUUID()` | Persistent device identifier | Base64-encoded random bytes |
| `shareFile(Fi file)` | Share functionality (mobile) | No-op (desktop) |

**Sources:** [core/src/mindustry/core/Platform.java:23-319]()

---

## Desktop Platform

The desktop platform uses SDL as its backend and optionally integrates with Steam and Discord.

### Desktop Launcher Architecture

```mermaid
graph TB
    Main["main()"]
    SdlApplication["SdlApplication"]
    DesktopLauncher["DesktopLauncher"]
    
    Main -->|"creates"| SdlApplication
    SdlApplication -->|"initializes"| DesktopLauncher
    
    subgraph "Configuration"
        SdlConfig["SdlConfig"]
        GLVersions["GL Version Selection"]
        WindowSettings["Window Settings"]
    end
    
    DesktopLauncher -->|"configures"| SdlConfig
    SdlConfig --> GLVersions
    SdlConfig --> WindowSettings
    
    subgraph "Steam Integration"
        SteamAPI["SteamAPI.init()"]
        SVars["SVars (static)"]
        SNet["SNet (networking)"]
        SWorkshop["SWorkshop (content)"]
    end
    
    DesktopLauncher -->|"if steam build"| SteamAPI
    
    subgraph "Discord Integration"
        DiscordRPC["DiscordRPC.connect()"]
        RichPresence["RichPresence updates"]
    end
    
    DesktopLauncher -->|"if !nodiscord"| DiscordRPC
    
    subgraph "Intel GPU Workaround"
        IntelGpuCheck["IntelGpuCheck.wasIntel()"]
        ForceGL2["Force OpenGL 2.x"]
    end
    
    DesktopLauncher --> IntelGpuCheck
    IntelGpuCheck -->|"if true"| ForceGL2
```

**Sources:** [desktop/src/mindustry/desktop/DesktopLauncher.java:44-117](), [desktop/src/mindustry/desktop/DesktopLauncher.java:152-264]()

### OpenGL Version Selection

Desktop launcher selects OpenGL versions based on platform and GPU to handle driver bugs:

| Platform | Versions Attempted | Notes |
|----------|-------------------|-------|
| Windows (Intel GPU) | 2.1, 2.0 | Intel drivers buggy with 3.x [DesktopLauncher.java:61-64]() |
| macOS | 4.1, 3.2, 2.1, 2.0 | macOS supports 4.1 max [DesktopLauncher.java:65-67]() |
| Linux/Other | 4.6, 4.5, 4.4... 2.0 | Try essentially every version [DesktopLauncher.java:70]() |

**Sources:** [desktop/src/mindustry/desktop/DesktopLauncher.java:53-113]()

### Steam Integration Details

Steam initialization occurs in the `DesktopLauncher` constructor [desktop/src/mindustry/desktop/DesktopLauncher.java:149-162](). If Steam is not running, the build sets `loadError = true` and displays an error on client load. The launcher also handles the `+connect_lobby` argument for joining Steam lobbies directly [desktop/src/mindustry/desktop/DesktopLauncher.java:241-250]().

**Sources:** [desktop/src/mindustry/desktop/DesktopLauncher.java:152-264]()

---

## Android Platform

Android platform handles DEX-based class loading, storage access framework integration, and Android 14+ security requirements.

### Android DEX Class Loading

Android 14+ requires special handling for JAR loading due to security restrictions:

```mermaid
graph TB
    LoadJar["loadJar(Fi jar, parent)"]
    SetReadOnly["jar.file().setReadOnly()"]
    CreateDex["new DexClassLoader()"]
    
    LoadJar --> SetReadOnly
    SetReadOnly -->|"success"| CreateDex
    SetReadOnly -->|"SecurityException"| CopyToCache
    
    subgraph "Cache Strategy"
        CacheDir["getCacheDir()/mods"]
        ModCache["hash.zip"]
    end
    
    CopyToCache --> CacheDir
    CacheDir --> ModCache
    ModCache --> SetReadOnly2["modCache.setReadOnly()"]
    SetReadOnly2 --> RecursiveLoad["loadJar(modCache, parent)"]
```

**Sources:** [android/src/mindustry/android/AndroidLauncher.java:76-128]()

The `loadJar()` implementation [AndroidLauncher.java:76-128]() attempts to set the JAR as read-only. On Android 14+ with `/sdcard` storage, this can fail, so the code copies the JAR to the app's cache directory [AndroidLauncher.java:101-127]().

### Android Rhino Context

The `AndroidRhinoContext` [AndroidRhinoContext.java:28-233]() converts Java bytecode to DEX bytecode on-the-fly for Rhino script compilation. This is necessary because Android's Dalvik/ART virtual machine cannot execute standard JVM bytecode.

**Sources:** [android/src/mindustry/android/AndroidRhinoContext.java:28-233](), [android/src/mindustry/android/AndroidLauncher.java:67-69]()

---

## iOS and Server Platforms

### iOS Platform
iOS uses `UIDocumentBrowserViewController` for file access and provides share sheet functionality. Orientation is enforced for specific UI states like the map editor [ios/src/mindustry/ios/IOSLauncher.java:167-211]().

### Server Platform
Server deployments run in headless mode using `ServerControl`. It bypasses the `ClientLauncher` asset loading pipeline and provides a console command system for administration.

For details, see [iOS and Server Platforms](#12.3).

**Sources:** [ios/src/mindustry/ios/IOSLauncher.java:34-260](), [core/src/mindustry/net/BeControl.java:1-100]()

---

## Build System and Deployment

Mindustry uses a multi-module Gradle project structure [settings.gradle:5-18]().

### Build Pipeline

```mermaid
graph LR
    subgraph "Core Tasks"
        Pack["tools:pack<br/>(Sprite Packing)"]
        Compile["compileJava"]
    end
    
    subgraph "Platform Tasks"
        Dist["desktop:dist<br/>(Fat JAR)"]
        Packr["desktop:packr<br/>(Native Executable)"]
        APK["android:assembleRelease"]
    end
    
    Pack --> Compile
    Compile --> Dist
    Dist --> Packr
    Compile --> APK
```

**Sources:** [build.gradle:34-179](), [desktop/build.gradle:41-195](), [android/build.gradle:22-28](), [tools/build.gradle:123-193]()

The build system handles sprite packing, antialiasing [tools/build.gradle:158-174](), and platform-specific packaging like `packr` for desktop [desktop/build.gradle:100-195]() and APK signing for Android [android/build.gradle:84-100]().

**Sources:** [build.gradle:1-180](), [desktop/build.gradle:1-195](), [android/build.gradle:1-167](), [tools/build.gradle:1-206]()

---

