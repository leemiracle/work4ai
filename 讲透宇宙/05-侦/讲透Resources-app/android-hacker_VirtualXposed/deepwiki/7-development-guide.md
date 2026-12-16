<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHINESE.md](CHINESE.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [VirtualApp/app/build.gradle](VirtualApp/app/build.gradle)
- [VirtualApp/app/src/main/AndroidManifest.xml](VirtualApp/app/src/main/AndroidManifest.xml)
- [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java](VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java)
- [VirtualApp/build.gradle](VirtualApp/build.gradle)
- [VirtualApp/gradle/wrapper/gradle-wrapper.properties](VirtualApp/gradle/wrapper/gradle-wrapper.properties)
- [VirtualApp/lib/build.gradle](VirtualApp/lib/build.gradle)
- [VirtualApp/lib/src/main/aidl/android/net/wifi/IWifiScanner.aidl](VirtualApp/lib/src/main/aidl/android/net/wifi/IWifiScanner.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ActivityFixer.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ActivityFixer.java)

</details>



This document provides comprehensive information for developers interested in contributing to VirtualXposed or creating modules compatible with it. For information about installation and usage, see [Overview](#1), and for details on system architecture, see [System Architecture](#2).

## Building VirtualXposed From Source

### Environment Setup

Before you begin development work with VirtualXposed, ensure you have the following prerequisites installed:

- Android Studio (latest version recommended)
- JDK 8
- Android SDK with API level 28 (compileSdkVersion)
- Android NDK (for native components)
- Git

### Getting the Source Code

Clone the VirtualXposed repository to your local machine:

```bash
git clone https://github.com/android-hacker/VirtualXposed.git
cd VirtualXposed
```

### Project Structure

VirtualXposed is organized into several key modules:

| Module | Description |
|--------|-------------|
| `VirtualApp/app` | Main application module containing UI components and app logic |
| `VirtualApp/lib` | Core library for virtualization and Xposed implementation |
| `VirtualApp/launcher` | Launcher interface for the virtual environment |

Sources: [VirtualApp/build.gradle](), [VirtualApp/app/build.gradle](), [VirtualApp/lib/build.gradle]()

### Build Configuration

VirtualXposed uses Gradle as its build system. The key configuration files are:

- `VirtualApp/build.gradle`: Root project build file
- `VirtualApp/app/build.gradle`: Main application module build file
- `VirtualApp/lib/build.gradle`: Core library build file
- `VirtualApp/gradle/wrapper/gradle-wrapper.properties`: Gradle version configuration

The application is configured with the following key parameters:

```
compileSdkVersion: 28
buildToolsVersion: '28.0.3'
minSdkVersion: 21
targetSdkVersion: 23
supportedABIs: "arm64-v8a", "x86_64"
```

Sources: [VirtualApp/app/build.gradle:10-36](), [VirtualApp/lib/build.gradle:3-17]()

### Building the Project

To build the project:

1. Open the project in Android Studio
2. Sync the project with Gradle files
3. Select the build variant (aosp or fdroid)
4. Build the project using the "Build" menu

Alternatively, you can build from the command line:

```bash
# For AOSP version (with AppCenter analytics)
./gradlew assembleAospDebug

# For F-Droid version (without analytics)
./gradlew assembleFdroidDebug
```

Sources: [VirtualApp/app/build.gradle:38-50](), [VirtualApp/build.gradle:1-35]()

## Project Architecture Overview

### Build System Components

Below is a diagram showing the relationships between build components in VirtualXposed:

```mermaid
flowchart TD
    subgraph "Project Structure"
        RootProject["VirtualXposed Root Project"]
        BuildGradle["build.gradle"]
        AppBuildGradle["app/build.gradle"]
        LibBuildGradle["lib/build.gradle"]
        GradleWrapper["gradle-wrapper.properties"]
    end

    subgraph "Dependencies"
        ExposedCore["exposed-core:0.8.1"]
        Epic["epic:0.11.1"]
        ExposedAPI["exposed-xposedapi:0.4.6"]
        FreeReflection["free_reflection:3.0.1"]
        AndroidSupport["Android Support Libraries"]
    end

    subgraph "Build Variants"
        AOSP["AOSP Flavor"]
        FDroid["F-Droid Flavor"]
        Debug["Debug Build Type"]
        Release["Release Build Type"]
    end

    RootProject --> BuildGradle
    RootProject --> AppBuildGradle
    RootProject --> LibBuildGradle
    RootProject --> GradleWrapper

    AppBuildGradle --> AOSP
    AppBuildGradle --> FDroid
    AppBuildGradle --> Debug
    AppBuildGradle --> Release
    
    LibBuildGradle --> ExposedCore
    LibBuildGradle --> Epic
    LibBuildGradle --> ExposedAPI
    LibBuildGradle --> FreeReflection
    
    AppBuildGradle --> AndroidSupport

    AOSP --> AppCenterAnalytics["AppCenter Analytics"]
```

Sources: [VirtualApp/build.gradle](), [VirtualApp/app/build.gradle](), [VirtualApp/lib/build.gradle](), [VirtualApp/gradle/wrapper/gradle-wrapper.properties]()

### Core Components and Dependencies

VirtualXposed integrates several key components:

```mermaid
flowchart TD
    subgraph "VirtualXposed Main Components"
        App["VirtualApp/app"]
        Lib["VirtualApp/lib"]
        Launcher["VirtualApp/launcher"]
    end

    subgraph "Core Dependencies"
        VirtualApp["VirtualApp Core"]
        ExposedCore["Exposed Core"]
        Epic["Epic Library"]
        ExposedAPI["Exposed Xposed API"]
        FreeReflection["Free Reflection"]
    end

    subgraph "Native Components"
        JNI["JNI Implementation"]
        NDK["Native Development Kit"]
    end

    App --> Lib
    App --> Launcher
    
    Lib --> VirtualApp
    Lib --> ExposedCore
    Lib --> Epic
    Lib --> ExposedAPI
    Lib --> FreeReflection
    
    Lib --> JNI
    JNI --> NDK
```

Sources: [VirtualApp/app/build.gradle:75-102](), [VirtualApp/lib/build.gradle:40-49]()

## Key Development Areas

### Android Manifest Configuration

The Android manifest file defines the components, permissions, and structure of the application. Key elements include:

- Package name: `io.virtualapp`
- Minimum SDK: 21 (Android 5.0)
- Main activities: SplashActivity, NewHomeActivity, LoadingActivity
- Service declarations

Sources: [VirtualApp/app/src/main/AndroidManifest.xml:1-166]()

### Xposed Module Integration

VirtualXposed installs the Xposed Installer as a virtual app to manage modules. When developing, pay attention to:

```mermaid
sequenceDiagram
    participant User
    participant VirtualXposed
    participant XposedInstaller
    participant XposedModule
    participant VirtualizedApp

    User->>VirtualXposed: Install
    User->>VirtualXposed: Launch
    VirtualXposed->>VirtualXposed: Initialize VirtualCore
    User->>VirtualXposed: Install Xposed Module
    VirtualXposed->>XposedInstaller: Register module
    User->>VirtualXposed: Install target app
    User->>XposedInstaller: Enable module
    User->>VirtualXposed: Reboot VirtualXposed
    VirtualXposed->>XposedModule: Load module
    User->>VirtualizedApp: Launch app
    XposedModule->>VirtualizedApp: Hook methods
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:86-147]()

## Developing Xposed Modules for VirtualXposed

### Compatibility Considerations

When developing Xposed modules for VirtualXposed, keep the following limitations in mind:

1. **System Modifications**: VirtualXposed cannot modify the actual system, only apps running within its virtual environment. Modules that attempt to modify system elements will not work.

2. **Resource Hooks**: VirtualXposed does not support resource hooks. Modules relying on resource modifications (like theming modules) will not work as expected.

3. **Performance**: Apps running in VirtualXposed may have slightly lower performance compared to natively installed apps.

Sources: [CHINESE.md:7-10](), [README.md:9-12]()

### Module Development Process

The following diagram illustrates the process for developing and testing a compatible Xposed module:

```mermaid
flowchart TD
    subgraph "Development Process"
        DevModule["Develop Xposed Module"]
        BuildAPK["Build Module APK"]
        TestInVXP["Test in VirtualXposed"]
        Debug["Debug & Fix Issues"]
        Release["Release Module"]
    end

    subgraph "Testing in VirtualXposed"
        InstallVXP["Install VirtualXposed"]
        InstallModule["Install Module in VXP"]
        EnableModule["Enable in Xposed Installer"]
        RebootVXP["Reboot VirtualXposed"]
        InstallTargetApp["Install Target App in VXP"]
        LaunchApp["Launch Target App"]
        VerifyHooks["Verify Hooks are Working"]
    end

    DevModule --> BuildAPK
    BuildAPK --> TestInVXP
    TestInVXP --> Debug
    Debug --> BuildAPK
    Debug --> Release

    TestInVXP --> InstallVXP
    InstallVXP --> InstallModule
    InstallModule --> EnableModule
    EnableModule --> RebootVXP
    RebootVXP --> InstallTargetApp
    InstallTargetApp --> LaunchApp
    LaunchApp --> VerifyHooks
    VerifyHooks --> Debug
```

Sources: [README.md:24-52](), [CHINESE.md:24-36]()

### Module Testing

To test your Xposed module with VirtualXposed:

1. Install your module APK inside VirtualXposed (not on the main system)
2. Install the target application(s) inside VirtualXposed
3. Open Xposed Installer within VirtualXposed and enable your module
4. Reboot VirtualXposed (using the Settings > Reboot option)
5. Launch the target app and verify your module's functionality

Note that all components (modules and target apps) must be installed within VirtualXposed to work properly.

Sources: [README.md:35-40](), [CHINESE.md:28-30]()

## Contributing to VirtualXposed

### Contribution Areas

Developers can contribute to VirtualXposed in several areas:

1. **Core Features**: Enhancing the virtualization engine or Xposed implementation
2. **UI Improvements**: Improving the user interface and experience
3. **Documentation**: Enhancing documentation and guides
4. **Compatibility**: Testing and ensuring compatibility with more Xposed modules
5. **Bug Fixes**: Addressing identified issues

Sources: [README.md:79-86]()

### Contribution Workflow

1. Fork the VirtualXposed repository
2. Create a feature branch
3. Implement your changes
4. Test thoroughly on different Android versions (5.0-10.0)
5. Submit a pull request with a detailed description of your changes

### Community Resources

- GitHub Repository: https://github.com/android-hacker/VirtualXposed
- Issue Tracker: https://github.com/android-hacker/exposed/issues
- Wiki: https://github.com/android-hacker/VirtualXposed/wiki
- Telegram Group: https://t.me/vxp_devs

Sources: [README.md:82-86]()

## License and Legal Considerations

VirtualXposed is released under the GNU General Public License v3.0. Note that VirtualApp, a core component, does not allow commercial use without proper licensing. For commercial applications, contact the VirtualApp author (Lody) for licensing.

Sources: [LICENSE.txt](), [CHINESE.md:13-15]()

## Supported Module Examples

To better understand what types of modules work well with VirtualXposed, here's a table of successfully tested modules:

| Module Name | Description | Repository/Link |
|-------------|-------------|-----------------|
| XPrivacyLua | Privacy manager for Android 6.0+ | https://github.com/android-hacker/VirtualXposed/wiki/Privacy-control(XPrivacyLua) |
| Minminguard | Ad blocker | http://repo.xposed.info/module/tw.fatminmin.xposed.minminguard |
| YouTube AdAway | YouTube ad blocker | http://repo.xposed.info/module/ma.wanam.youtubeadaway |
| WeChat modules | Various WeChat extensions | http://repo.xposed.info/module/com.fkzhang.wechatxposed |
| QQ modules | Various QQ extensions | http://repo.xposed.info/module/com.fkzhang.qqxposed |

Sources: [CHINESE.md:37-61]()

By following this guide, you should be able to set up a development environment for VirtualXposed, understand its architecture, and develop or adapt Xposed modules for use with it.

---

