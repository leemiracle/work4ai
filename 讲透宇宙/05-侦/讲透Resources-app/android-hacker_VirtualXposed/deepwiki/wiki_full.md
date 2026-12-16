# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHINESE.md](CHINESE.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java](VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java)
- [VirtualApp/app/src/main/res/values-es/strings.xml](VirtualApp/app/src/main/res/values-es/strings.xml)
- [VirtualApp/app/src/main/res/values-fr/strings.xml](VirtualApp/app/src/main/res/values-fr/strings.xml)
- [VirtualApp/app/src/main/res/values-pt-rBR/strings.xml](VirtualApp/app/src/main/res/values-pt-rBR/strings.xml)
- [VirtualApp/app/src/main/res/values-ru/strings.xml](VirtualApp/app/src/main/res/values-ru/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml](VirtualApp/app/src/main/res/values-zh-rCN/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rTW/strings.xml](VirtualApp/app/src/main/res/values-zh-rTW/strings.xml)
- [VirtualApp/app/src/main/res/values/strings.xml](VirtualApp/app/src/main/res/values/strings.xml)
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml](VirtualApp/app/src/main/res/xml/settings_preferences.xml)

</details>



VirtualXposed is an application that allows users to use Xposed modules without requiring root access, unlocking the bootloader, or modifying system images. It creates a virtual environment where applications and Xposed modules can be installed and run, with the Xposed framework functionality working within this isolated environment rather than at the system level.

This page provides a high-level overview of VirtualXposed's architecture, key components, and how they work together to provide Xposed module functionality without root. For detailed information about installation and requirements, see [Installation and Requirements](#1.1), and for information about limitations compared to native Xposed, see [Limitations and Compatibility](#1.2).

## What is VirtualXposed?

VirtualXposed combines two key technologies:

1. **VirtualApp**: Provides application virtualization capabilities, allowing apps to run in an isolated environment.
2. **Epic**: A method hooking library that enables Xposed-like functionality without requiring system modification.

Through this combination, VirtualXposed creates a container where both regular applications and Xposed modules can be installed. Xposed modules can then hook into the virtual apps' methods and modify their behavior, just as they would in a traditional Xposed environment.

Sources:
- [README.md:6-7]()
- [CHINESE.md:5]()

## Key Features

- Run Xposed modules without root access
- Install and manage apps in the virtual environment
- Isolate virtualized apps from the main system
- Support for most Xposed modules except those that:
  - Modify system components
  - Use resource hooks (for theming)

Sources:
- [README.md:9-12]()
- [CHINESE.md:7-10]()

## System Architecture

VirtualXposed consists of several integrated layers that work together to provide a non-root Xposed environment:

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["User Interface Components"]
        Home["Home Activity"]
        Settings["Settings"]
    end
    
    subgraph "Core Virtualization Layer"
        VirtualCore["VirtualCore"]
        VClientImpl["VClientImpl"]
        InvocationStub["InvocationStubManager"]
    end
    
    subgraph "System Service Layer"
        VAMS["VActivityManagerService"]
        VPMS["VPackageManagerService"]
        VAPMS["VAppManagerService"]
    end
    
    subgraph "Xposed Integration"
        ExposedCore["Exposed Core"]
        Epic["Epic Library"]
    end
    
    subgraph "Native Components"
        IOUniformer["IOUniformer"]
        VMPatch["VMPatch"]
    end
    
    UI --> VirtualCore
    Home --> VirtualCore
    Settings --> VirtualCore
    
    VirtualCore --> VClientImpl
    VirtualCore --> VAMS
    VirtualCore --> VPMS
    VirtualCore --> VAPMS
    
    VClientImpl --> InvocationStub
    InvocationStub --> IOUniformer
    InvocationStub --> VMPatch
    
    VirtualCore --> ExposedCore
    ExposedCore --> Epic
```

Sources:
- [README.md:91-93]()
- [CHINESE.md:94-95]()

### Core Components

1. **VirtualCore**: The central manager of the virtualization system, responsible for coordinating all the virtual environment operations.

2. **VClientImpl**: Handles the client-side of virtual app execution, including process initialization, application lifefycle management, and method hooking.

3. **System Services**:
   - **VActivityManagerService**: Manages the lifecycle of activities in the virtual environment
   - **VPackageManagerService**: Handles package information and management
   - **VAppManagerService**: Manages the installation and uninstallation of apps

4. **Xposed Integration**:
   - **Exposed Core**: Implements the Xposed API and interfaces with the Epic library
   - **Epic Library**: Provides method hooking capabilities, essential for Xposed functionality

5. **Native Components**:
   - **IOUniformer**: Redirects file system operations to the virtual environment
   - **VMPatch**: Performs low-level hooking of the Android runtime

Sources:
- [README.md:91-93]()
- [VirtualApp/app/src/main/res/values/strings.xml:3-4]()

## Application Workflow

The following diagram illustrates how applications are installed and launched within VirtualXposed:

```mermaid
sequenceDiagram
    participant User
    participant HomeUI["Home UI"]
    participant VCore["VirtualCore"]
    participant VAPMS["VAppManagerService"]
    participant VPMS["VPackageManagerService"]
    participant VAMS["VActivityManagerService"]
    participant VClient["VClientImpl"]
    
    User->>HomeUI: Select app to install
    HomeUI->>VAPMS: installPackage(apkPath)
    VAPMS->>VPMS: parsePackage(apkFile)
    VPMS-->>VAPMS: Package information
    VAPMS-->>HomeUI: Installation result
    HomeUI-->>User: Show success message
    
    User->>HomeUI: Click app icon
    HomeUI->>VCore: launchApp(packageName)
    VCore->>VAMS: startActivity(intent)
    VAMS->>VClient: bindApplication(packageName)
    VClient->>VClient: setupVirtualEnvironment()
    VClient-->>User: App launches in virtual environment
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:8-9]()
- [VirtualApp/app/src/main/res/values/strings.xml:32-33]()

## Xposed Integration Process

VirtualXposed integrates Xposed functionality through the following process:

```mermaid
graph TD
    Install["Install Xposed Module"]
    Enable["Enable Module in XposedInstaller"]
    Reboot["Restart VirtualXposed"]
    Hook["Module hooks into virtual app"]
    Execute["Modified app behavior"]
    
    Install --> Enable
    Enable --> Reboot
    Reboot --> Hook
    Hook --> Execute
    
    subgraph "Behind the scenes"
        ExposedCore["ExposedCore"]
        Epic["Epic Library"]
        VMPatch["VM Patching"]
        MethodHook["Method Hooking"]
    end
    
    Hook --> ExposedCore
    ExposedCore --> Epic
    Epic --> VMPatch
    VMPatch --> MethodHook
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:32-33]()
- [README.md:42-52]()

## I/O Redirection System

VirtualXposed creates a virtual file system for applications using I/O redirection:

```mermaid
flowchart TD
    subgraph "Virtual App Process"
        App["Virtualized App"]
        FileCalls["File System Calls"]
    end
    
    subgraph "Redirection Layer"
        IOUniformer["IOUniformer"]
        VirtualFS["Virtual File System"]
    end
    
    subgraph "Physical Storage"
        RealFS["Real File System"]
    end
    
    App -->|"open(), read(), write()"| FileCalls
    FileCalls --> IOUniformer
    IOUniformer -->|"Internal app paths"| VirtualFS
    IOUniformer -->|"Allowed system paths"| RealFS
```

This I/O redirection system ensures that:
1. Virtual apps operate in an isolated file system environment
2. Apps cannot access sensitive areas of the real file system
3. Each virtual app has its own data directory within the virtual environment

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:102-109]()

## User Interface Components

VirtualXposed provides a user interface for managing virtual applications and Xposed modules:

| Component | Purpose |
|-----------|---------|
| Home Activity | Main launcher interface to access installed virtual apps |
| Settings | Configure VirtualXposed behavior and manage installed apps |
| Add App | Interface for installing new apps or cloning existing system apps |
| Module Management | Enable/disable Xposed modules via XposedInstaller |

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:4-22]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:37-81]()

## Installation Methods

VirtualXposed provides three ways to install applications:

1. **Clone existing apps** from the host system
2. **Install directly** from APK files
3. **Install via** XposedInstaller for Xposed modules

Once applications and modules are installed, modules must be activated in the XposedInstaller application within VirtualXposed and then the environment must be restarted for changes to take effect.

Sources:
- [README.md:30-39]()
- [CHINESE.md:30-35]()

## Limitations

VirtualXposed has two main limitations compared to native Xposed:

1. **Unable to modify system components** - Since VirtualXposed runs in a sandboxed environment, modules that need to modify system behavior (like system UI modifications) won't work.

2. **No resource hook support** - VirtualXposed doesn't support resource hooks, which means theming modules or any modules that modify application resources won't function properly.

Sources:
- [README.md:9-12]()
- [CHINESE.md:7-10]()

## Core Technology Integration

The following diagram shows how the key technologies are integrated to enable VirtualXposed's functionality:

```mermaid
graph LR
    subgraph "VirtualXposed"
        VirtualApp["VirtualApp Core"]
        Xposed["Exposed Core"]
        Epic["Epic Library"]
        UI["User Interface"]
    end
    
    subgraph "Client Apps"
        VirtualizedApps["Virtualized Apps"]
        XposedModules["Xposed Modules"]
    end
    
    VirtualApp -->|"Creates virtual environment"| VirtualizedApps
    Xposed -->|"Provides module API"| XposedModules
    Epic -->|"Method hooking"| VirtualizedApps
    XposedModules -->|"Hook into"| VirtualizedApps
    UI -->|"Manages"| VirtualizedApps
    UI -->|"Configures"| XposedModules
```

Sources:
- [README.md:91-93]()
- [CHINESE.md:94-95]()

VirtualXposed represents a technical achievement in Android application virtualization and method hooking, providing users with the ability to use powerful Xposed modules without requiring root access or system modifications. This approach enhances both accessibility and security while maintaining most of the flexibility that Xposed is known for.

---

# Page: Installation and Requirements

# Installation and Requirements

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



This page provides detailed instructions for installing VirtualXposed on your Android device and explains the system requirements needed for proper operation. VirtualXposed allows you to use Xposed modules without requiring root access or system modifications. For information about the limitations compared to native Xposed, see [Limitations and Compatibility](#1.2).

## System Requirements

### Android Version Compatibility

VirtualXposed supports devices running Android 5.0 (Lollipop) through Android 10.0. This is reflected in the configuration files:

```
Minimum Android Version: 5.0 (Lollipop, API 21)
Target Android Version: 6.0 (Marshmallow, API 23)
Supported through: Android 10.0
```

Sources: [VirtualApp/app/build.gradle:22-26](), [README.md:7]()

### Architecture Support

VirtualXposed is compatible with the following CPU architectures:
- arm64-v8a
- x86_64

Sources: [VirtualApp/app/build.gradle:31-33]()

### Device-Specific Considerations

- Meizu devices running Android versions below 7.0 (Nougat) may experience issues with Xposed Installer
- All devices benefit from disabling battery optimization for VirtualXposed

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:260-279]()

## Installation Process

### Installation Flow Diagram

```mermaid
flowchart TD
    A["Download APK from GitHub Releases"] --> B["Enable 'Unknown Sources' in Security Settings"]
    B --> C["Open the Downloaded APK"]
    C --> D["Android Package Installer launches"]
    D --> E["Review and accept permissions"]
    E --> F["Complete installation"]
    F --> G["Launch VirtualXposed"]
    G --> H["First-time initialization begins"]
    H --> I["Automatic Xposed Installer setup"]
    I --> J["Battery optimization dialog appears"]
    J --> K["VirtualXposed ready to use"]
```

Sources: [README.md:19-25](), [CHINESE.md:17-23]()

### Download and Installation

1. Download the latest APK from the [GitHub releases page](https://github.com/android-hacker/VirtualXposed/releases)
2. Enable installation from unknown sources in your device settings
3. Open the downloaded APK file and follow the installation prompts
4. Launch VirtualXposed after installation completes

If using GameGuardian, download the special GameGuardian version mentioned in the release notes.

Sources: [README.md:24-25](), [README.md:62-66]()

### Permissions Required

VirtualXposed requires the following permissions:
- Internet access (for updates and module functionality)
- Permission to ignore battery optimizations (for better background performance)

Sources: [VirtualApp/app/src/main/AndroidManifest.xml:6-7]()

## First Launch Process

### Initialization Sequence

When you first launch VirtualXposed, several automatic processes occur:

```mermaid
sequenceDiagram
    participant User as "User"
    participant VXP as "VirtualXposed App"
    participant VCore as "VirtualCore"
    participant VAMS as "VAppManagerService"
    participant XI as "XposedInstaller"

    User->>VXP: "Launch app first time"
    VXP->>VCore: "isXposedEnabled()"
    VCore-->>VXP: "true/false"
    
    VXP->>VCore: "isAppInstalled(XPOSED_INSTALLER_PACKAGE)"
    VCore-->>VXP: "false (first launch)"
    
    VXP->>VXP: "Extract XposedInstaller_3.1.5.apk"
    VXP->>VCore: "installPackage(xposedInstallerApk.getPath())"
    VCore->>VAMS: "installPackage()"
    VAMS-->>VCore: "Installation result"
    VCore-->>VXP: "Success"
    
    VXP->>VXP: "Check for battery optimization"
    VXP->>User: "Display battery optimization dialog"
    User->>VXP: "Accept battery optimization exemption"
    
    VXP->>User: "Show home screen"
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:86-147](), [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:282-329]()

### Automatic Xposed Installer Setup

VirtualXposed automatically installs the Xposed Installer within its virtual environment if it's not already present. This happens during the first launch and requires no user intervention.

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:86-147]()

### Battery Optimization Settings

During first launch, you'll likely see a prompt asking to exclude VirtualXposed from battery optimization:

1. When prompted, tap "Yes" to be directed to the appropriate settings
2. This setting helps ensure VirtualXposed maintains proper functionality in the background
3. If you accidentally dismiss this dialog, you can manually exclude VirtualXposed from battery optimization in your device settings

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:282-329]()

## System Architecture Components

The following diagram shows the key components involved in the installation and initialization of VirtualXposed:

```mermaid
graph TD
    subgraph "Installation Components"
        APK["VirtualXposed APK"] --> PackageInstaller["Android PackageInstaller"]
        PackageInstaller --> XApp["io.virtualapp.XApp"]
    end
    
    subgraph "Core Components"
        XApp --> VirtualCore["com.lody.virtual.client.core.VirtualCore"]
        XApp --> NewHomeActivity["io.virtualapp.home.NewHomeActivity"]
        
        VirtualCore --> VAppManagerService["VAppManagerService"]
        VirtualCore --> VActivityManagerService["VActivityManagerService"]
        VirtualCore --> InstallStrategy["InstallStrategy.TERMINATE_IF_EXIST"]
    end
    
    subgraph "Xposed Integration"
        VirtualCore --> XposedIntegration["Xposed Integration"]
        XposedIntegration --> ExposedCore["me.weishu.exposed:exposed-core:0.8.1"]
        XposedIntegration --> EpicLibrary["me.weishu:epic:0.11.1"]
        XposedIntegration --> XposedAPI["me.weishu.exposed:exposed-xposedapi:0.4.6"]
    end
    
    subgraph "Auto-installed Components"
        NewHomeActivity --> XposedInstaller["XposedInstaller_3.1.5.apk"]
        NewHomeActivity --> LoadingActivity["io.virtualapp.home.LoadingActivity"]
        NewHomeActivity --> BatteryOptimization["Battery Optimization Dialog"]
    end
```

Sources: [VirtualApp/lib/build.gradle:40-49](), [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:86-147](), [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:282-329]()

## Hardware and System Recommendations

### Recommended Specifications

For optimal performance with VirtualXposed:

| Component | Minimum Recommendation | Notes |
|-----------|------------------------|-------|
| RAM | 3GB+ | More RAM allows more virtual apps to run simultaneously |
| Storage | 1GB+ free space | For VirtualXposed and virtual applications |
| Processor | 64-bit processor | Required for arm64-v8a or x86_64 architecture support |
| Android Version | 6.0 (Marshmallow) | Target API level, optimal compatibility |

## Troubleshooting Installation Issues

### Common Problems and Solutions

1. **"App not installed" error**
   - Make sure you have enough storage space
   - Check that you've enabled installation from unknown sources
   - Download the version matching your device architecture

2. **Verification errors or security warnings**
   - VirtualXposed may trigger false positives in security software
   - The application is open source and safe to use
   - If concerned, review the source code on GitHub

3. **Meizu device compatibility issues**
   - Users of Meizu devices running Android below 7.0 may see a warning dialog
   - Some features may be limited on these devices

4. **Battery optimization warnings**
   - Always choose to exempt VirtualXposed from battery optimization
   - This ensures proper functioning of modules and virtual apps in the background

Sources: [README.md:69-74](), [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:260-279]()

## Next Steps

After successfully installing VirtualXposed:

1. Install Xposed modules within VirtualXposed (not in the main system)
2. Install the apps you want to modify with Xposed modules (also within VirtualXposed)
3. Activate the desired modules in the Xposed Installer
4. Reboot VirtualXposed (not your device) through the VirtualXposed settings menu

For more information about using VirtualXposed after installation, see [System Architecture](#2) and [Xposed Integration](#2.2).

---

# Page: Limitations and Compatibility

# Limitations and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHINESE.md](CHINESE.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java](VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java)
- [VirtualApp/app/src/main/res/values-es/strings.xml](VirtualApp/app/src/main/res/values-es/strings.xml)
- [VirtualApp/app/src/main/res/values-fr/strings.xml](VirtualApp/app/src/main/res/values-fr/strings.xml)
- [VirtualApp/app/src/main/res/values-pt-rBR/strings.xml](VirtualApp/app/src/main/res/values-pt-rBR/strings.xml)
- [VirtualApp/app/src/main/res/values-ru/strings.xml](VirtualApp/app/src/main/res/values-ru/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml](VirtualApp/app/src/main/res/values-zh-rCN/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rTW/strings.xml](VirtualApp/app/src/main/res/values-zh-rTW/strings.xml)
- [VirtualApp/app/src/main/res/values/strings.xml](VirtualApp/app/src/main/res/values/strings.xml)
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml](VirtualApp/app/src/main/res/xml/settings_preferences.xml)

</details>



This page documents the limitations of VirtualXposed and its compatibility with different Android versions, device manufacturers, and Xposed modules. VirtualXposed allows you to use Xposed modules without requiring root access, bootloader unlocking, or system modification, but it has some inherent restrictions that users should understand. For general information about VirtualXposed, see [Overview](#1).

## 1. Key Limitations

VirtualXposed has two fundamental limitations that affect which Xposed modules can be used:

1. **Cannot modify system components**: VirtualXposed operates within a virtual environment and cannot modify the actual Android system components. It can only affect applications running within its virtual container.

2. **No resource hook support**: VirtualXposed does not support resource hooks, which means modules that rely on modifying resources (such as theming modules) will not function properly.

```mermaid
flowchart TD
    subgraph "VirtualXposed Environment"
        VXP["VirtualXposed"]
        VirtualApp["VirtualApp Core"]
        XposedBridge["Xposed Bridge"]
        VirtualizedApps["Virtualized Apps"]
    end
    
    subgraph "Accessible for Modification"
        AppCode["Application Code"]
        AppMethodCalls["App Method Calls"]
        VirtualizedAppData["Virtualized App Data"]
    end
    
    subgraph "Inaccessible for Modification"
        SystemFramework["System Framework"]
        SystemUI["System UI"]
        SystemResources["System Resources"]
        AppResources["App Resources"]
    end
    
    VXP --> VirtualApp
    VXP --> XposedBridge
    VirtualApp --> VirtualizedApps
    XposedBridge --> AppCode
    XposedBridge --> AppMethodCalls
    XposedBridge -.- SystemFramework
    XposedBridge -.- SystemUI
    XposedBridge -.- SystemResources
    XposedBridge -.- AppResources
    
    classDef accessible fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef inaccessible fill:#f9f9f9,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    
    class AppCode,AppMethodCalls,VirtualizedAppData accessible;
    class SystemFramework,SystemUI,SystemResources,AppResources inaccessible;
```

Sources: [README.md:9-12](), [CHINESE.md:7-10]()

### 1.1 System Modification Restrictions

Modules that attempt to modify system components or interact with system services cannot function properly in VirtualXposed. These include:

- System framework modifications
- System UI modifications
- System service modifications (like notification services)
- Modifications to protected system settings

Examples of incompatible modules include GravityBox, Xposed Edge, and other system tweaking tools.

Sources: [README.md:11](), [CHINESE.md:9]()

### 1.2 Resource Hook Limitations

Resource hooks allow modules to modify application resources, such as layouts, drawables, and values. VirtualXposed does not support this feature, which means:

- Theming modules will not work
- Modules that modify application appearances 
- Modules that replace application resources

This limitation exists because the resource hooking mechanism requires deeper system integration than VirtualXposed can provide in its virtual environment.

Sources: [README.md:12](), [CHINESE.md:10]()

### 1.3 Other Technical Limitations

VirtualXposed has additional technical limitations to be aware of:

1. **Background Processing**: May face restrictions from battery optimization features on some devices, potentially affecting notifications from virtualized apps.
   
2. **Performance Overhead**: Running apps in the virtual environment introduces some performance overhead compared to native execution.

3. **File System Access**: Apps within VirtualXposed have a virtualized view of the file system. The storage redirection feature can affect how apps access external storage.

4. **32-bit Application Support**: As indicated in the strings resources, 32-bit applications are not supported.

Sources: [VirtualApp/app/src/main/res/values/strings.xml:58-66](), [VirtualApp/app/src/main/res/values/strings.xml:187]()

## 2. Device and Android Version Compatibility

### 2.1 Supported Android Versions

VirtualXposed supports Android versions from 5.0 (Lollipop) through 10.0 (Q). Support for newer Android versions may be available in newer releases of VirtualXposed.

```mermaid
timeline
    title "Android Version Compatibility"
    
    section Supported
        Android 5.0 (Lollipop) : "Compatible"
        Android 6.0 (Marshmallow) : "Compatible"
        Android 7.0-7.1 (Nougat) : "Compatible"
        Android 8.0-8.1 (Oreo) : "Compatible"
        Android 9.0 (Pie) : "Compatible"
        Android 10.0 (Q) : "Compatible"
    
    section Unsupported
        Android 11.0+ (R and newer) : "Untested/Incompatible"
```

Sources: [README.md:7](), [CHINESE.md:5]()

### 2.2 Device-Specific Considerations

Some device manufacturers have implemented customizations that may affect VirtualXposed's functionality:

#### Meizu Devices
Meizu devices have specific limitations:

- Apps can only be added to VirtualXposed by cloning an already installed app (cannot install directly through APK files)
- XposedInstaller must be installed manually as it's not built into VirtualXposed on Meizu OS

This is due to system restrictions in Meizu's customized Android version.

Sources: [VirtualApp/app/src/main/res/values/strings.xml:45-46]()

## 3. Xposed Module Compatibility

### 3.1 Module Compatibility Overview

The following diagram illustrates how to determine if a module is likely to be compatible with VirtualXposed:

```mermaid
flowchart TD
    Start["Is my Xposed module compatible?"] --> Q1{"Does it modify\nsystem components?"}
    Q1 -->|Yes| Incompatible1["Likely Incompatible"]
    Q1 -->|No| Q2{"Does it use\nresource hooks?"}
    Q2 -->|Yes| Incompatible2["Incompatible"]
    Q2 -->|No| Q3{"Does it require\nroot access directly?"}
    Q3 -->|Yes| Incompatible3["Incompatible"]
    Q3 -->|No| Q4{"Is it a theming\nmodule?"}
    Q4 -->|Yes| Incompatible4["Incompatible"]
    Q4 -->|No| Compatible["Likely Compatible"]
    
    Compatible --> Note["Note: Always test\nto confirm compatibility"]
```

Sources: [README.md:9-12](), [CHINESE.md:7-10]()

### 3.2 Compatible Module Types

VirtualXposed works well with modules that:

1. Hook application-level methods
2. Modify application behavior without changing resources
3. Do not require system-level modifications

#### Tested Compatible Modules

The following modules have been verified to work with VirtualXposed:

| Module Name | Purpose | Notes |
|-------------|---------|-------|
| XPrivacyLua | Privacy management | For Android 6.0+ |
| XInsta | Instagram features | Download feeds, stories, etc. |
| Minminguard | Ad removal | Removes ads and their blank spaces |
| YouTube AdAway | YouTube ad blocking | |
| QQ/WeChat modules | Various chat enhancements | Multiple modules available |
| MDWechat | WeChat UI modification | Material Design styling |
| Various game mods | Game modifications | |

Sources: [CHINESE.md:37-62](), [README.md:54-57]()

### 3.3 Incompatible Module Types

The following types of modules are known to be incompatible with VirtualXposed:

1. **System Modification Modules**:
   - GravityBox
   - Xposed Edge
   - Any system framework mods

2. **Resource Hook Modules**:
   - Theming engines
   - Icon pack applications
   - Layout modifiers

3. **Root-Dependent Modules**:
   - Modules that directly execute root commands
   - Modules that modify system partitions

Sources: [README.md:11-12](), [CHINESE.md:9-10]()

## 4. Special Cases and Workarounds

### 4.1 Google Services Integration

VirtualXposed offers integration with Google services through microG:

- Allows apps that depend on Google services to function within VirtualXposed
- Can be installed or uninstalled through VirtualXposed settings
- May increase battery consumption
- Approximately 2MB download size

The implementation is handled through the settings interface and can be toggled as needed.

Sources: [VirtualApp/app/src/main/res/values/strings.xml:149-158](), [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:214-223]()

### 4.2 GameGuardian Support

GameGuardian is supported through a specialized version of VirtualXposed:

- Not available in the standard version
- Requires downloading a specific "For_GameGuardian" version
- Designed specifically to work with game modification tools

Users interested in using GameGuardian should download the special version from the release page rather than using the standard VirtualXposed build.

Sources: [README.md:62-66](), [CHINESE.md:67-71]()

### 4.3 Permission Handling

VirtualXposed has specific considerations for permission handling:

1. Runtime permissions are not fully supported for all apps
2. Some apps require permissions to be granted in advance
3. For problematic apps, permissions may need to be granted at the system level to VirtualXposed

This affects how applications within VirtualXposed can access system resources and features.

```mermaid
sequenceDiagram
    participant User
    participant VXP as "VirtualXposed"
    participant App as "Virtual App"
    participant System as "Android System"
    
    User->>VXP: Install app
    VXP->>User: Permission warning (if needed)
    Note over VXP,User: For apps without runtime permission support
    User->>VXP: Grant permissions up front
    VXP->>System: Request permissions
    System->>VXP: Grant permissions
    VXP->>App: Forward permissions
    
    User->>App: Use app features requiring permissions
    App->>VXP: Request access to protected resource
    VXP->>System: Access resource with granted permissions
    System->>VXP: Resource access
    VXP->>App: Provide resource access
```

Sources: [VirtualApp/app/src/main/res/values/strings.xml:142-148]()

## 5. Performance Considerations

Using VirtualXposed introduces some performance overhead compared to native execution:

1. **Memory Usage**: Running apps within the virtual environment requires additional memory
2. **Startup Time**: Applications take longer to start within VirtualXposed
3. **Battery Impact**: May increase battery consumption, especially with Google services enabled
4. **Storage**: Each virtualized app creates its own virtual data storage

These factors should be considered when deciding which and how many apps to run within VirtualXposed.

Sources: [VirtualApp/app/src/main/res/values/strings.xml:104](), [VirtualApp/app/src/main/res/values/strings.xml:149-151]()

## 6. Alternative Solutions

If VirtualXposed limitations affect your use case, alternative solutions exist:

1. **TaiChi/Taichi**: Another non-root Xposed implementation that runs directly in the native system. It offers better performance and stability than VirtualXposed but without the app virtualization capabilities.

2. **Traditional Xposed**: If root is available, the original Xposed Framework provides full functionality without the limitations of VirtualXposed.

3. **EdXposed**: A newer implementation of Xposed for Android 8.0+ with root.

Sources: [VirtualApp/app/src/main/res/values/strings.xml:169-185]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/AndroidManifest.xml](VirtualApp/lib/src/main/AndroidManifest.xml)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/mount/MountServiceStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/mount/MountServiceStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/wifi/WifiManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/wifi/WifiManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubCP.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubCP.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubExcludeFromRecentActivity.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubExcludeFromRecentActivity.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/VASettings.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/VASettings.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java)
- [VirtualApp/lib/src/main/res/values/strings.xml](VirtualApp/lib/src/main/res/values/strings.xml)

</details>



This document provides a comprehensive overview of the VirtualXposed system architecture. It explains the core components that enable running applications with Xposed modules without requiring root access. For details on installation and requirements, see [Installation and Requirements](#1.1).

## High-Level Architecture Overview

VirtualXposed combines app virtualization technology with Xposed module functionality to create a sandbox environment where Xposed modules can modify app behavior without system-level privileges.

```mermaid
graph TD
    subgraph "Client Side"
        VirtualCore["VirtualCore"]
        VClientImpl["VClientImpl"]
        InvocationStub["InvocationStubManager"]
        AppInstrumentation["AppInstrumentation"]
    end
    
    subgraph "Server Side"
        VActivityManager["VActivityManagerService"]
        ActivityStack["ActivityStack"]
        VAppManagerService["VAppManagerService"]
        BroadcastSystem["BroadcastSystem"]
    end
    
    subgraph "Hook System"
        MethodProxies["MethodProxies"]
        ActivityManagerStub["ActivityManagerStub"]
        HCallbackStub["HCallbackStub"]
    end
    
    subgraph "Native Components"
        NativeEngine["NativeEngine"]
        IOUniformer["IOUniformer"]
    end
    
    subgraph "Xposed Integration"
        ExposedBridge["ExposedBridge"]
        Epic["Epic Library"]
    end
    
    VirtualCore --"manages"--> VClientImpl
    VClientImpl --"uses"--> NativeEngine
    VClientImpl --"initializes"--> ExposedBridge
    VClientImpl --"registers"--> AppInstrumentation
    
    VirtualCore --"communicates with"--> VActivityManager
    VActivityManager --"manages"--> ActivityStack
    
    InvocationStub --"installs"--> MethodProxies
    InvocationStub --"installs"--> ActivityManagerStub
    InvocationStub --"installs"--> HCallbackStub
    
    NativeEngine --"controls"--> IOUniformer
    
    ExposedBridge --"uses"--> Epic
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)

## Core Virtualization System

At the heart of VirtualXposed is a virtual environment that simulates Android components for installed apps. The system follows a client-server architecture with distinct process types.

### Process Types and Lifecycle

VirtualXposed operates with four different process types:

```mermaid
graph TD
    subgraph "Process Types"
        Main["Main Process\n(UI & Management)"]
        Server["Server Process\n(:x Engine)"]
        VAppClient["Virtual App Process\n(:pX)"]
        Child["Child Process\n(Support)"]
    end
    
    Main --"starts"--> Server
    Server --"launches"--> VAppClient
    Main --"may create"--> Child
    
    User["User"] --"interacts with"--> Main
    VAppClient --"runs"--> VirtualApps["Virtual Applications"]
```

Source: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:908-924](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java)

### Initialization Sequence

The initialization process establishes the virtualization environment:

1. **Startup** - Called in the main process to initialize the core components
2. **Process Detection** - Determines the process type (Main, Server, VAppClient, Child)
3. **Server Launch** - The server process provides IPC services to other processes
4. **Component Hooking** - Installs hooks for system services

```mermaid
sequenceDiagram
    participant App as Application
    participant VC as VirtualCore
    participant ISM as InvocationStubManager
    participant SMS as ServiceManagerNative
    
    App->>VC: startup(context)
    VC->>VC: detectProcessType()
    VC->>ISM: init()
    ISM->>ISM: injectAll()
    VC->>SMS: ensureServerStarted()
    
    Note over VC,SMS: System now initialized
```

Source: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:182-205](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java)

## Virtual App Management

### App Installation and Execution

VirtualXposed installs applications into its private storage without modifying system files. The installation process includes:

1. Package parsing and verification
2. Copying APK files to private storage
3. Creating virtual user data directories

When launching a virtual app:

1. VirtualXposed starts a stub activity
2. This activity is replaced with the target app activity
3. The app runs in a dedicated virtual process

```mermaid
sequenceDiagram
    participant User
    participant Home as HomeActivity
    participant VCore as VirtualCore
    participant VAMS as VAppManagerService
    participant VClient as VClientImpl
    
    User->>Home: Click app icon
    Home->>VCore: getLaunchIntent(pkg, userId)
    Home->>VAMS: startActivity(intent)
    VAMS-->>VCore: getStubActivityName()
    VAMS->>VClient: bindApplication(pkg, process)
    VClient->>VClient: setupRuntime()
    VClient->>VClient: startIOUniformer()
    VClient->>VClient: loadXposedModules()
    
    Note over User,VClient: App launches in virtual environment
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:235-406](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:131-134](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java)

## Component Virtualization

### Activity Management

Activities are a key component to virtualize because they represent the user interface of apps. The `ActivityStack` class manages activities in the virtual environment, handling:

- Activity creation and destruction
- Task management
- Activity state persistence
- Intent resolution and routing

The system intercepts activity launch requests and redirects them through stub activities:

```mermaid
graph TD
    subgraph "Host System"
        StubActivity["StubActivity (C0-C49)"]
        StubDialog["StubDialog (C0-C49)"]
        ExcludeStub["StubExcludeFromRecentActivity (C0-C49)"]
    end
    
    subgraph "Virtual System"
        VActivityManager["VActivityManagerService"]
        ActivityStack["ActivityStack"]
        TaskRecord["TaskRecord"]
        ActivityRecord["ActivityRecord"]
    end
    
    Intent["Intent (launch request)"] --"intercepted by"--> ActivityManagerStub
    ActivityManagerStub --"handled by"--> VActivityManager
    VActivityManager --"managed by"--> ActivityStack
    ActivityStack --"creates"--> TaskRecord
    TaskRecord --"contains"--> ActivityRecord
    ActivityStack --"selects appropriate stub"--> StubActivity
    ActivityStack --"selects appropriate stub"--> StubDialog
    ActivityStack --"selects appropriate stub"--> ExcludeStub
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:404-423](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java), [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/VASettings.java:37-49](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/VASettings.java)

### Service Management

The system virtualizes Android services by:

1. Intercepting service operations (start, bind, stop)
2. Maintaining service records in the server process
3. Routing service calls to the appropriate virtual process

```mermaid
sequenceDiagram
    participant Client
    participant VAM as VActivityManager
    participant VAMS as VActivityManagerService
    participant VClient as VClientImpl
    
    Client->>VAM: startService(intent)
    VAM->>VAMS: startService(caller, intent, resolvedType, userId)
    VAMS->>VAMS: startServiceCommon(intent, userId)
    VAMS->>VAMS: resolveServiceInfo(intent, userId)
    VAMS->>VAMS: startProcessIfNeeded(processName, userId)
    VAMS->>VClient: scheduleCreateService()
    VAMS->>VAMS: addRecord(serviceRecord)
    
    Note over Client,VAMS: Service now running in virtual environment
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:315-356](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java), [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java:176-182](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java)

### Broadcast System

VirtualXposed also virtualizes broadcast receivers, allowing apps to receive system and custom broadcasts:

```mermaid
flowchart TD
    subgraph "Host System"
        SystemBroadcast["System Broadcast"]
        VirtualBroadcast["Virtual Broadcast"]
    end
    
    subgraph "Virtual System"
        BroadcastSystem["BroadcastSystem"]
        StaticReceiver["StaticBroadcastReceiver"]
        VAMS["VActivityManagerService"]
    end
    
    subgraph "Virtual App"
        AppReceiver["App BroadcastReceiver"]
    end
    
    SystemBroadcast --"filtered by"--> BroadcastSystem
    VirtualBroadcast --"handled by"--> BroadcastSystem
    BroadcastSystem --"registered"--> StaticReceiver
    StaticReceiver --"dispatches via"--> VAMS
    VAMS --"delivers to"--> AppReceiver
```

Source: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java:129-150](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java)

## Method Hooking System

VirtualXposed implements method hooking to intercept and modify Android framework method calls. This system consists of:

1. **InvocationStubManager** - Coordinates the hooking of various system services
2. **MethodProxy classes** - Implement specific method interception logic
3. **Native components** - Handle low-level hooking

```mermaid
graph TD
    subgraph "Hook System Components"
        ISM["InvocationStubManager"]
        Proxies["MethodProxies"]
        AMS["ActivityManagerStub"]
        PMS["PackageManagerStub"]
        Other["Other Service Stubs"]
    end
    
    subgraph "Android Framework"
        Framework["Android System Services"]
    end
    
    ISM --"installs"--> AMS
    ISM --"installs"--> PMS
    ISM --"installs"--> Other
    
    AMS --"proxies"--> Framework
    PMS --"proxies"--> Framework
    Other --"proxies"--> Framework
    
    Proxies --"used by"--> AMS
    Proxies --"used by"--> PMS
    Proxies --"used by"--> Other
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityManagerStub.java:42-148](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityManagerStub.java), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java:29-157](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java)

## I/O Redirection System

VirtualXposed implements I/O redirection to provide each virtual app with its own isolated file system:

```mermaid
flowchart TD
    subgraph "Virtual App"
        App["Application"]
        FileOps["File Operations"]
    end
    
    subgraph "I/O Redirection"
        IOUniformer["IOUniformer"]
        NativeEngine["NativeEngine"]
    end
    
    subgraph "File Systems"
        VirtualStorage["Virtual Storage\n(/data/data/host.pkg/virtual/...)"]
        HostStorage["Host Storage\n(/data/data/...)"]
        SDCard["External Storage\n(/sdcard/...)"]
    end
    
    App --"performs"--> FileOps
    FileOps --"intercepted by"--> IOUniformer
    IOUniformer --"redirected through"--> NativeEngine
    
    NativeEngine --"redirects app paths to"--> VirtualStorage
    NativeEngine --"allows access to whitelisted"--> HostStorage
    NativeEngine --"redirects external storage to"--> SDCard
```

This system provides each virtual app with:

1. A private `/data/data/package` directory
2. A virtualized external storage space
3. Controlled access to shared storage areas

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:463-494](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:496-565](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)

## Xposed Module Integration

VirtualXposed provides Xposed module functionality without requiring system modification by:

1. Loading Xposed modules as regular apps within the virtual environment
2. Using the Epic library to implement method hooking
3. Providing the Xposed API interface through exposed-core

```mermaid
sequenceDiagram
    participant VClient as VClientImpl
    participant EB as ExposedBridge
    participant Epic as Epic Library
    participant Module as Xposed Module
    participant App as Target App
    
    VClient->>VClient: bindApplication()
    VClient->>EB: initOnce(context, appInfo, classLoader)
    VClient->>VClient: Enumerate installed modules
    loop For each module
        VClient->>EB: loadModule(apkPath, odexPath, libPath)
        EB->>Module: Load and initialize
        Module->>EB: Register hooks
        EB->>Epic: Hook methods
    end
    
    App->>App: Method called
    App->>Epic: Method intercepted
    Epic->>Module: Callback to module
    Module->>App: Modified behavior applied
```

Source: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:336-348](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)

## IPC Mechanism

VirtualXposed implements an Inter-Process Communication (IPC) system to facilitate communication between its various components:

```mermaid
graph TD
    subgraph "Client Side"
        VCore["VirtualCore"]
        VAM["VActivityManager"]
        VPM["VPackageManager"]
        Other["Other Managers"]
    end
    
    subgraph "Service Managers"
        Service["ServiceManagerNative"]
        BinderProvider["BinderProvider"]
    end
    
    subgraph "Server Side"
        VAMS["VActivityManagerService"]
        VAPMS["VAppManagerService"]
        VPMS["VPackageManagerService"]
    end
    
    VCore --"gets service via"--> Service
    VAM --"gets service via"--> Service
    VPM --"gets service via"--> Service
    Other --"gets service via"--> Service
    
    Service --"connects to"--> BinderProvider
    
    BinderProvider --"provides"--> VAMS
    BinderProvider --"provides"--> VAPMS
    BinderProvider --"provides"--> VPMS
```

The IPC system enables:

1. Client-server communication between different process types
2. Service registration and discovery
3. Remote method invocation across process boundaries

Source: [VirtualApp/lib/src/main/AndroidManifest.xml:301-305](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/AndroidManifest.xml), [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl](https://github.com/android-hacker/VirtualXposed/blob/master/VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl)

## Component Structure Table

The following table summarizes the key components of the VirtualXposed system:

| Component | Location | Purpose |
|-----------|----------|---------|
| `VirtualCore` | client/core | Central manager of the virtualization system |
| `VClientImpl` | client | Handles client-side virtual app execution |
| `VActivityManagerService` | server/am | Manages virtual activities and services |
| `ActivityStack` | server/am | Manages the activity task stack |
| `BroadcastSystem` | server/am | Handles broadcast receivers and intents |
| `InvocationStubManager` | client/core | Coordinates the system service hooking |
| `IOUniformer` | client/env | Redirects file system operations |
| `ExposedBridge` | exposed | Implements the Xposed API for modules |
| `VAppManagerService` | server/pm | Manages virtual app installation and metadata |
| `VPackageManagerService` | server/pm | Provides package information services |

Sources: All files reviewed for this document

## Conclusion

VirtualXposed's architecture successfully combines app virtualization with method hooking to enable Xposed module functionality without requiring root access. The system provides a complete virtualized Android environment, including activities, services, broadcasts, and file system access, while enabling the powerful customization capabilities that Xposed modules provide.

For more details on specific components, see [Core Virtualization System](#2.1) and [Xposed Integration](#2.2).

---

# Page: Core Virtualization System

# Core Virtualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java](VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java)

</details>



This page documents the foundational virtualization technology that enables VirtualXposed to create an isolated environment where apps and Xposed modules can run without modifying the Android system or requiring root privileges. For information about the Xposed-specific components, see [Xposed Integration](#2.2).

## Overview

The Core Virtualization System provides the fundamental infrastructure for application virtualization. It creates isolated environments for running applications, handles their lifecycle, redirects file I/O operations, and provides service interception through method hooking. This infrastructure is built on a client-server architecture where the host app provides services to virtualized apps.

### Component Architecture

```mermaid
graph TD
    subgraph "Core Components"
        VirtualCore["VirtualCore<br>(Central Manager)"]
        VClientImpl["VClientImpl<br>(Client-side Runtime)"]
        VEnvironment["VEnvironment<br>(Virtual File System)"]
    end
    
    subgraph "Server-side Services"
        VAppManagerService["VAppManagerService<br>(Package Management)"]
        BinderProvider["BinderProvider<br>(Service Registry)"]
        ServiceManagerNative["ServiceManagerNative<br>(Service Discovery)"]
    end
    
    subgraph "Native Components"
        IOUniformer["IOUniformer<br>(File Path Redirection)"]
        NativeEngine["NativeEngine<br>(Native Hooks)"]
    end
    
    VirtualCore --> VClientImpl
    VirtualCore --> VAppManagerService
    VClientImpl --> VEnvironment
    VClientImpl --> IOUniformer
    VClientImpl --> NativeEngine
    
    VAppManagerService --> VEnvironment
    ServiceManagerNative --> BinderProvider
    VirtualCore --> ServiceManagerNative
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:66-936](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:85-840](), [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java:21-215]()

## Key Components

### VirtualCore

`VirtualCore` is the central manager of the virtualization system. It provides the main API for interacting with the virtual environment, handles process type detection, and manages initialization of the virtual environment.

Key responsibilities:
- System initialization and startup
- Process type detection (main, server, VApp client)
- App installation and management
- Virtual process creation and management

```mermaid
classDiagram
    class VirtualCore {
        -static VirtualCore gCore
        -ProcessType processType
        -Context context
        -IAppManager mService
        +startup(Context)
        +getInstalledAppInfo(String, int)
        +installPackage(String, int)
        +isVAppProcess()
        +isServerProcess()
        +isMainProcess()
    }
    
    class ProcessType {
        <<enumeration>>
        Main
        Server
        VAppClient
        CHILD
    }
    
    VirtualCore --> ProcessType
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:66-936]()

### VClientImpl

`VClientImpl` handles the client-side runtime of virtual applications. It is responsible for:
- Application lifecycle management
- I/O redirection
- Content provider interception
- Binding applications to processes

```mermaid
sequenceDiagram
    participant App as "Host App"
    participant VCore as "VirtualCore"
    participant VClient as "VClientImpl"
    participant IORedirect as "IOUniformer"
    participant VEnv as "VEnvironment"
    
    App->>VCore: Launch virtual app
    VCore->>VClient: bindApplication(packageName, processName)
    activate VClient
    VClient->>VClient: setupUncaughtHandler()
    VClient->>VClient: fixInstalledProviders()
    VClient->>VEnv: Create virtual directories
    VClient->>IORedirect: startIOUniformer()
    VClient->>IORedirect: redirectDirectory(paths)
    VClient->>VClient: callApplicationOnCreate()
    deactivate VClient
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:85-840]()

### I/O Redirection System

A crucial part of the virtualization system is the I/O redirection, which ensures that apps operate within their own virtual file system without affecting the real device.

```mermaid
graph TD
    subgraph "I/O Redirection"
        VClientImpl["VClientImpl"]
        startIO["startIOUniformer()"]
        redirect["redirectDirectory()"]
        IOUniformer["IOUniformer (Native)"]
    end

    subgraph "Virtual File System"
        VEnvironment["VEnvironment"]
        dataDir["getDataDirectory()"]
        appDir["getDataAppDirectory()"]
        userDir["getUserSystemDirectory()"]
    end

    VClientImpl -->|"calls"| startIO
    startIO -->|"initializes"| IOUniformer
    VClientImpl -->|"calls"| redirect
    redirect -->|"maps paths"| IOUniformer
    VClientImpl -->|"uses"| VEnvironment
    VEnvironment -->|"provides"| dataDir
    VEnvironment -->|"provides"| appDir
    VEnvironment -->|"provides"| userDir
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:462-494](), [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java:21-215]()

## Virtual File System Structure

VirtualXposed creates a complete virtual file system structure to isolate applications. The structure mimics the Android filesystem hierarchy.

| Virtual Path | Description | Real Path |
|--------------|-------------|-----------|
| `/data/data/[package]` | App data directory | `[host_app_data]/virtual/data/user/[user_id]/[package]` |
| `/data/user/0/[package]` | App data directory (Android 7+) | `[host_app_data]/virtual/data/user/[user_id]/[package]` |
| `/data/app/[package]` | App installation directory | `[host_app_data]/virtual/data/app/[package]` |
| `/sdcard/` | External storage | `[external_storage]/VirtualXposed/vsdcard/[user_id]` |

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java:21-215](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:462-494]()

## App Installation Process

The virtualization system handles the installation of apps into its virtual environment. This process extracts and copies app files without modifying the host system.

```mermaid
sequenceDiagram
    participant User
    participant VCore as "VirtualCore"
    participant AppManager as "VAppManagerService"
    participant Parser as "PackageParserEx"
    participant FileSystem as "VEnvironment"
    
    User->>VCore: installPackage(apkPath, flags)
    VCore->>AppManager: installPackage(apkPath, flags)
    activate AppManager
    AppManager->>Parser: parsePackage(packageFile)
    Parser-->>AppManager: VPackage
    AppManager->>FileSystem: Create app directories
    AppManager->>AppManager: Copy APK to virtual storage
    AppManager->>AppManager: Extract native libraries
    AppManager->>FileSystem: Set up virtual file system
    AppManager-->>VCore: InstallResult
    deactivate AppManager
    VCore-->>User: Installation result
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java:140-272](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:352-358]()

## Application Binding Process

When a virtual application is launched, it needs to be "bound" to the current process. This binding sets up the virtual environment for the app to run in.

```mermaid
sequenceDiagram
    participant VClientImpl
    participant VirtualCore
    participant VEnvironment
    participant IOUniformer
    participant InvocationStubManager
    
    VClientImpl->>VClientImpl: bindApplication(packageName, processName)
    activate VClientImpl
    VClientImpl->>VEnvironment: Create virtual directories
    VClientImpl->>VClientImpl: setupUncaughtHandler()
    VClientImpl->>VClientImpl: fixInstalledProviders()
    
    VClientImpl->>IOUniformer: startIOUniformer()
    VClientImpl->>IOUniformer: redirectDirectory(paths)
    VClientImpl->>IOUniformer: enableIORedirect()
    
    VClientImpl->>InvocationStubManager: checkEnv(AppInstrumentation.class)
    VClientImpl->>VClientImpl: makeApplication()
    VClientImpl->>VClientImpl: callApplicationOnCreate()
    deactivate VClientImpl
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:235-406]()

## Service Management Architecture

The core virtualization system implements a client-server architecture for managing virtual services. The `BinderProvider` acts as the service registry, while `ServiceManagerNative` provides service discovery capabilities.

```mermaid
graph TD
    subgraph "Service Management"
        BinderProvider["BinderProvider<br>(Service Registry)"]
        ServiceManagerNative["ServiceManagerNative<br>(Service Discovery)"]
        ServiceCache["ServiceCache"]
    end
    
    subgraph "Service Implementations"
        VPackageManagerService["VPackageManagerService"]
        VActivityManagerService["VActivityManagerService"]
        VAppManagerService["VAppManagerService"]
        OtherServices["Other Services..."]
    end
    
    BinderProvider -->|"registers"| ServiceCache
    ServiceManagerNative -->|"queries"| ServiceCache
    VPackageManagerService -->|"registered with"| BinderProvider
    VActivityManagerService -->|"registered with"| BinderProvider
    VAppManagerService -->|"registered with"| BinderProvider
    OtherServices -->|"registered with"| BinderProvider
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java:32-129](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java:17-112]()

## Process Types

The core virtualization system distinguishes between several process types, each with a different role:

| Process Type | Description |
|--------------|-------------|
| Main Process | The main process of the host app |
| Server Process | Process that hosts the virtual services |
| VApp Client Process | Process that runs a virtual application |
| Child Process | Other processes spawned by the system |

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:907-923]()

## Application Launch Flow

When launching a virtual application, the system follows a complex flow to set up the environment and start the app.

```mermaid
sequenceDiagram
    participant User
    participant VCore as "VirtualCore"
    participant VClient as "VClientImpl"
    participant HCallback as "HCallbackStub"
    participant AppInst as "AppInstrumentation"
    
    User->>VCore: Launch virtual app
    VCore->>HCallback: handleMessage(LAUNCH_ACTIVITY)
    activate HCallback
    HCallback->>HCallback: Extract intent and info
    HCallback->>VClient: bindApplicationForActivity()
    activate VClient
    VClient->>VClient: Set up virtual environment
    VClient->>VClient: Prepare application context
    VClient->>VClient: Call application onCreate()
    deactivate VClient
    HCallback->>AppInst: callActivityOnCreate()
    AppInst->>AppInst: ContextFixer.fixContext()
    AppInst->>AppInst: ActivityFixer.fixActivity()
    deactivate HCallback
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java:29-158](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java:31-197](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:214-218]()

## Technical Challenges and Solutions

### File System Isolation

One of the main challenges in application virtualization is properly isolating file systems. VirtualXposed solves this by:

1. Creating a parallel virtual file system structure
2. Redirecting I/O operations through native hooks
3. Maintaining a whitelist for shared resources

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:462-494](), [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java:162-193]()

### Process Isolation

To achieve process isolation while still maintaining communication capabilities:

1. A multi-process architecture separates host, server, and client processes
2. Inter-component communication is managed through proxy services
3. AIDL interfaces define communication contracts between processes

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:243-266](), [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl:9-37]()

### Error Handling

The virtualization system has robust error handling to prevent crashes from affecting the host app:

1. Custom exception handlers for virtual processes
2. Activity/application launch error detection and reporting
3. UI callback mechanisms to notify users of failures

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:421-460](), [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl:4-7](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java:183-196]()

## Conclusion

The Core Virtualization System of VirtualXposed provides a sophisticated application virtualization environment. It enables the running of apps and Xposed modules without system modification or root access through a combination of process isolation, service virtualization, and file system redirection. This foundation serves as the basis for the Xposed integration layer, which builds upon these capabilities to support module functionality.

---

# Page: Xposed Integration

# Xposed Integration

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
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ContextFixer.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ContextFixer.java)
- [VirtualApp/lib/src/main/java/mirror/android/app/ContextImpl.java](VirtualApp/lib/src/main/java/mirror/android/app/ContextImpl.java)

</details>



This document explains how VirtualXposed implements Xposed module functionality without requiring root access or system modification. It details the core components, architecture, and technical implementation that allow Xposed modules to run in a virtual environment.

For information about the core virtualization system that provides the foundation for this functionality, see [Core Virtualization System](#2.1).

## 1. Overview of Xposed Integration

VirtualXposed combines the app virtualization capabilities of VirtualApp with method hooking provided by the Epic library to create a non-root Xposed environment. This integration allows users to run Xposed modules without modifying their system files or requiring root privileges.

The Xposed integration in VirtualXposed consists of several components:

- **exposed-core**: The main implementation that bridges VirtualApp and Xposed functionality
- **Epic library**: A method hooking framework that enables runtime method interception
- **exposed-xposedapi**: Provides the standard Xposed API surface that modules interact with
- **free_reflection**: Enables reflection operations in restrictive Android environments

Sources: [VirtualApp/lib/build.gradle:42-49](), [README.md:7-12]()

## 2. Architecture Components

The following diagram illustrates how the Xposed integration components fit within the overall VirtualXposed architecture:

```mermaid
graph TD
    subgraph "VirtualXposed Framework"
        VirtualCore["VirtualCore"]
        VirtualAppComponents["VirtualApp Components"]
    end
    
    subgraph "Xposed Integration Layer"
        ExposedCore["exposed-core"]
        ExposedAPI["exposed-xposedapi"]
        EpicLib["epic library"]
        FreeReflection["free_reflection"]
    end
    
    subgraph "Module Layer"
        XposedModules["Xposed Modules"]
        XposedInstaller["Xposed Installer"]
    end
    
    subgraph "Target Applications"
        VirtualizedApps["Virtualized Applications"]
    end
    
    VirtualCore --> ExposedCore
    VirtualCore --> VirtualAppComponents
    ExposedCore --> EpicLib
    ExposedCore --> FreeReflection
    ExposedCore --> ExposedAPI
    XposedModules --> ExposedAPI
    XposedInstaller --> XposedModules
    EpicLib --> VirtualizedApps
    ExposedAPI --> VirtualizedApps
```

Sources: [VirtualApp/lib/build.gradle:42-49](), [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:86-147]()

## 3. Core Components in Detail

### 3.1 exposed-core Library

The `exposed-core` library serves as the main component that implements the Xposed framework's functionality. It handles:

- Module initialization and loading
- Method hooking coordination
- Communication between modules and hooked applications
- API compatibility with the original Xposed framework

This is the central piece that enables Xposed functionality without root access.

### 3.2 Epic Library

Epic is a powerful method hooking framework that allows modifying method implementations at runtime. In VirtualXposed, it's responsible for:

- Intercepting method calls
- Providing hooks for method entry and exit points
- Enabling modification of method parameters and return values

Epic performs these operations without requiring system modifications by leveraging the Android runtime directly.

### 3.3 Xposed API Implementation

The `exposed-xposedapi` library provides the standard Xposed API interface that modules use. This ensures compatibility with existing Xposed modules and includes:

- XposedHelpers class
- XC_MethodHook classes
- Callback interfaces for hooking

Sources: [VirtualApp/lib/build.gradle:42-49](), [CHINESE.md:5]()

## 4. Method Hooking Mechanism

The following diagram illustrates how method hooking works in VirtualXposed:

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant XposedAPI as "exposed-xposedapi"
    participant Core as "exposed-core"
    participant Epic as "epic library"
    participant Module as "Xposed Module"
    
    Module->>XposedAPI: hookMethod(targetMethod, callback)
    XposedAPI->>Core: processHook(targetMethod, callback)
    Core->>Epic: createHook(targetMethod)
    App->>App: Call targetMethod()
    App->>Epic: Intercepted by hook
    Epic->>Core: beforeHookedMethod()
    Core->>Module: beforeHookedMethod callback
    Module->>Core: Return modified parameters
    Core->>Epic: Continue with modified parameters
    Epic->>App: Execute original or replacement code
    App->>Epic: Return result
    Epic->>Core: afterHookedMethod()
    Core->>Module: afterHookedMethod callback
    Module->>Core: Return modified result
    Core->>App: Return final result
```

This method hooking mechanism allows Xposed modules to modify the behavior of applications without requiring system-level modifications, working entirely within the virtual environment.

Sources: [VirtualApp/lib/build.gradle:48](), [README.md:7-12]()

## 5. Module Loading Process

### 5.1 Module Installation

VirtualXposed handles the installation of Xposed modules like any other app in its virtual environment. The modules can be installed through:

1. Cloning existing modules from the system
2. Installing APK files directly
3. Using the embedded Xposed Installer

### 5.2 Xposed Installer Integration

VirtualXposed comes with the Xposed Installer app built-in, which is automatically installed in the virtual environment:

```mermaid
flowchart TD
    Start["VirtualXposed Launch"]
    CheckXposed["Check if Xposed Installer is installed"]
    InstallXposed["Install Xposed Installer from embedded APK"]
    XposedReady["Xposed Installer Ready"]
    
    Start --> CheckXposed
    CheckXposed -- "Not installed" --> InstallXposed
    InstallXposed --> XposedReady
    CheckXposed -- "Already installed" --> XposedReady
```

The application automatically installs the Xposed Installer APK from its assets during the first launch if it's not already installed.

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java:86-147]()

### 5.3 Module Activation

Modules are activated through the Xposed Installer interface. The process involves:

1. User selects modules to activate in Xposed Installer
2. Configuration is saved
3. VirtualXposed environment is rebooted (no physical device reboot needed)
4. On restart, modules are loaded and initialized
5. Hooks are registered with the system

Sources: [README.md:42-52]()

## 6. Limitations and Compatibility

VirtualXposed's Xposed integration has two major limitations:

### 6.1 System Modification Restriction

Because VirtualXposed operates in a virtual environment, modules cannot modify the actual system. This means:

- System UI modifications are not possible
- Systemwide tweaks don't work
- Only apps running within VirtualXposed can be modified

### 6.2 Resource Hook Limitation

The current implementation does not support resource hooks, which means:

- Theming modules that modify app resources won't work
- Modules relying on resource modifications have limited functionality
- UI customization capabilities are restricted

This limitation is due to the technical complexity of virtualizing resource access across the application.

Sources: [CHINESE.md:7-11](), [README.md:9-12]()

## 7. Technical Implementation Details

### 7.1 Dependencies and Configuration

The build configuration shows the key dependencies that enable Xposed functionality:

| Component | Version | Purpose |
|-----------|---------|---------|
| exposed-core | 0.8.1 | Main implementation of Xposed framework |
| free_reflection | 3.0.1 | Enables reflection operations without restrictions |
| epic | 0.11.1 | Method hooking framework |
| exposed-xposedapi | 0.4.6 | Standard Xposed API implementation |

Sources: [VirtualApp/lib/build.gradle:42-49]()

### 7.2 Context Manipulation

To enable proper operation of modules, VirtualXposed manipulates context objects through the `ContextFixer` class:

```mermaid
flowchart LR
    App["Application/Activity"]
    ContextFixer["ContextFixer.fixContext()"]
    FixedContext["Modified Context"]
    XposedHooks["Xposed Hooks"]
    
    App --> ContextFixer
    ContextFixer --> FixedContext
    FixedContext --> XposedHooks
    XposedHooks --> App
```

This context manipulation ensures that hooks can properly access and modify application behavior within the virtual environment.

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ContextFixer.java:26-94]()

## 8. Module Support

VirtualXposed supports a wide range of Xposed modules, including:

- Privacy managers (XPrivacyLua)
- Social media enhancements (XInsta, WeChat modules)
- Ad blockers (YouTube AdAway, MinMinGuard)
- App behavior modifications
- System tweak modules (within the virtual environment)

The supported modules list continues to grow as compatibility issues are addressed. You can find a list of tested and working modules in the project's documentation.

Sources: [CHINESE.md:37-62]()

## 9. Summary

VirtualXposed's Xposed integration provides a powerful way to use Xposed modules without root access or system modification. By combining app virtualization with advanced method hooking techniques, it creates an environment where modules can run safely and effectively.

Despite some limitations regarding system modification and resource hooks, the implementation supports a wide range of popular modules and continues to improve with ongoing development.

---

# Page: Client-Side Implementation

# Client-Side Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png](VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java)
- [VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java](VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java)
- [VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java](VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java)

</details>



This document provides a technical overview of the client-side implementation of VirtualXposed, detailing the components that operate within the virtual app process. The client-side implementation is responsible for managing application binding, handling I/O redirection, method hooking, and Xposed integration within the virtual environment. For information about the server-side implementation that manages the virtual environment as a whole, see [Server-Side Implementation](#4).

## Architecture Overview

The client-side implementation consists of several core components that work together to create a seamless virtualization environment within app processes.

```mermaid
flowchart TD
    subgraph "Core Client Components"
        VClientImpl["VClientImpl"]
        VirtualCore["VirtualCore"]
        InvocationStubManager["InvocationStubManager"]
    end
    
    subgraph "Method Hooking System"
        AppInstrumentation["AppInstrumentation"]
        HCallbackStub["HCallbackStub"]
        MethodProxies["MethodProxies"]
    end
    
    subgraph "Native Layer"
        NativeEngine["NativeEngine"]
        IOUniformer["IOUniformer"]
        VMPatch["VMPatch"]
    end
    
    subgraph "Xposed Integration"
        ExposedBridge["ExposedBridge"]
        XposedModules["Xposed Modules"]
    end
    
    VClientImpl -->|"manages"| InvocationStubManager
    VClientImpl -->|"initializes"| NativeEngine
    VClientImpl -->|"loads"| ExposedBridge
    VirtualCore -->|"controls"| VClientImpl
    
    InvocationStubManager -->|"injects"| AppInstrumentation
    InvocationStubManager -->|"injects"| HCallbackStub
    InvocationStubManager -->|"uses"| MethodProxies
    
    NativeEngine -->|"controls"| IOUniformer
    NativeEngine -->|"applies"| VMPatch
    
    ExposedBridge -->|"initializes"| XposedModules
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java]()

## VClientImpl

The `VClientImpl` class is the central component of the client-side implementation. It manages the virtual app process, coordinates with other components, and handles application binding.

### Key Responsibilities

- **Application Binding**: Initializes the virtual environment for apps
- **I/O Redirection**: Sets up file system isolation
- **Xposed Integration**: Loads and initializes Xposed modules
- **Process Management**: Manages the application process state
- **Content Providers**: Installs and manages content providers

```mermaid
sequenceDiagram
    participant App as "Virtual App Process"
    participant VClientImpl
    participant NativeEngine
    participant InvocationStubManager
    participant ExposedBridge
    
    App->>VClientImpl: bindApplication(packageName, processName)
    VClientImpl->>VClientImpl: setupUncaughtHandler()
    VClientImpl->>VClientImpl: fixInstalledProviders()
    
    VClientImpl->>NativeEngine: launchEngine()
    VClientImpl->>VClientImpl: startIOUniformer()
    VClientImpl->>NativeEngine: redirectDirectory()
    VClientImpl->>NativeEngine: enableIORedirect()
    
    alt isXposedEnabled() == true
        VClientImpl->>ExposedBridge: initOnce(context, appInfo, classLoader)
        VClientImpl->>ExposedBridge: loadModule(module) for each module
    end
    
    VClientImpl->>InvocationStubManager: checkEnv(AppInstrumentation.class)
    VClientImpl->>App: callApplicationOnCreate(mInitialApplication)
    VClientImpl->>InvocationStubManager: checkEnv(HCallbackStub.class)
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:235-406]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:463-494]()

### Application Binding Process

The binding process is the core functionality of `VClientImpl`, which sets up the virtual environment for an app:

1. **Environment Setup**: Configures the runtime environment and process name
2. **I/O Redirection**: Sets up file system isolation using the native engine
3. **Xposed Integration**: Initializes Xposed bridge if enabled
4. **Component Installation**: Sets up content providers and other components
5. **Application Creation**: Calls the application's `onCreate` method

Key method:
```java
public void bindApplication(final String packageName, final String processName) {
    // Main binding logic that prepares the virtual environment
}
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:219-233]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:235-406]()

## Method Hooking System

The method hooking system intercepts Android framework calls to virtualize them, ensuring they work within the virtualized environment.

### InvocationStubManager

`InvocationStubManager` coordinates all the hooking mechanisms, injecting hooks for various system services.

```mermaid
flowchart TD
    InvocationStubManager["InvocationStubManager"]
    
    subgraph "System Service Hooks"
        ActivityManager["ActivityManagerStub"]
        PackageManager["PackageManagerStub"]
        LocationManager["LocationManagerStub"]
        WindowManager["WindowManagerStub"]
        ContentProvider["ContentServiceStub"]
        OtherServices["Other Service Stubs..."]
    end
    
    InvocationStubManager -->|"injects"| ActivityManager
    InvocationStubManager -->|"injects"| PackageManager
    InvocationStubManager -->|"injects"| LocationManager
    InvocationStubManager -->|"injects"| WindowManager
    InvocationStubManager -->|"injects"| ContentProvider
    InvocationStubManager -->|"injects"| OtherServices
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java:116-204]()

### Method Proxies

Method proxies are individual hooks that intercept specific system service methods. The `MethodProxies` class contains many implementations for `ActivityManager` methods.

For example, the `StartActivity` proxy intercepts the `startActivity` method:

```java
static class StartActivity extends MethodProxy {
    @Override
    public String getMethodName() {
        return "startActivity";
    }

    @Override
    public Object call(Object who, Method method, Object... args) throws Throwable {
        // Logic to handle starting activities in the virtual environment
    }
}
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java:387-502]()

### AppInstrumentation

`AppInstrumentation` hooks into the app instrumentation to intercept activity lifecycle methods, allowing VirtualXposed to apply fixes and modifications to activities.

```mermaid
sequenceDiagram
    participant App as "Virtual App"
    participant AppInstrumentation
    participant VActivityManager
    participant UiCallback
    
    App->>AppInstrumentation: callActivityOnCreate(activity, bundle)
    AppInstrumentation->>VActivityManager: getActivityRecord(token)
    AppInstrumentation->>App: Activity fixes and virtualization
    AppInstrumentation->>App: super.callActivityOnCreate(activity, bundle)
    
    App->>AppInstrumentation: callActivityOnResume(activity)
    AppInstrumentation->>VActivityManager: onActivityResumed(activity)
    AppInstrumentation->>UiCallback: onAppOpened(packageName, userId)
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java:73-111]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java:148-156]()

### HCallbackStub

`HCallbackStub` intercepts messages in the ActivityThread's Handler, which is crucial for proper activity management.

```java
public boolean handleMessage(Message msg) {
    if (LAUNCH_ACTIVITY == msg.what) {
        if (!handleLaunchActivity(msg)) {
            return true;
        }
    } else if (CREATE_SERVICE == msg.what) {
        // Handle service creation
    }
    // ...
}
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java:72-101]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java:103-139]()

## I/O Redirection System

The I/O redirection system ensures that virtual apps operate in an isolated file system environment.

```mermaid
flowchart TD
    VClientImpl["VClientImpl"]
    
    subgraph "I/O Redirection"
        startIOUniformer["startIOUniformer()"]
        setupVirtualStorage["setupVirtualStorage()"]
        NativeEngine["NativeEngine"]
    end
    
    subgraph "Redirection Rules"
        DataDir["/data/data/packageName"]
        LibDir["/data/.../lib"]
        SdcardDir["/sdcard"]
        SystemDirs["Other system directories"]
    end
    
    VClientImpl -->|"calls"| startIOUniformer
    startIOUniformer -->|"calls"| NativeEngine
    startIOUniformer -->|"calls"| setupVirtualStorage
    setupVirtualStorage -->|"calls"| NativeEngine
    
    NativeEngine -->|"redirects"| DataDir
    NativeEngine -->|"redirects"| LibDir
    NativeEngine -->|"redirects"| SdcardDir
    NativeEngine -->|"redirects"| SystemDirs
```

### Key Components

1. **NativeEngine**: Native library providing I/O redirection capabilities
2. **IOUniformer**: Java interface to the native I/O redirection system
3. **VirtualStorage**: Virtual storage for applications

### Implementation

The `startIOUniformer` method sets up path redirection for various system paths:

```java
private void startIOUniformer() {
    ApplicationInfo info = mBoundApplication.appInfo;
    
    // Redirect system paths to virtual paths
    NativeEngine.redirectDirectory("/data/data/" + info.packageName, info.dataDir);
    // Additional redirections...
    
    setupVirtualStorage(info, userId);
    
    NativeEngine.enableIORedirect();
}
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:463-494]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:496-565]()

## Xposed Integration

The Xposed integration allows modules to hook into app methods without root access.

```mermaid
flowchart TD
    VClientImpl["VClientImpl"]
    VirtualCore["VirtualCore"]
    
    subgraph "Xposed System"
        isXposedEnabled["isXposedEnabled()"]
        ExposedBridge["ExposedBridge"]
        initOnce["initOnce()"]
        loadModule["loadModule()"]
    end
    
    subgraph "Modules"
        InstalledModules["Installed Xposed Modules"]
        HookMethods["Hooked Methods"]
    end
    
    VClientImpl -->|"checks"| VirtualCore
    VirtualCore -->|"provides"| isXposedEnabled
    
    VClientImpl -->|"if enabled"| ExposedBridge
    ExposedBridge -->|"initializes"| initOnce
    ExposedBridge -->|"loads each"| loadModule
    
    loadModule -->|"accesses"| InstalledModules
    InstalledModules -->|"hook into"| HookMethods
```

### Implementation

The Xposed integration is implemented in the `bindApplicationNoCheck` method:

```java
boolean enableXposed = VirtualCore.get().isXposedEnabled();
if (enableXposed) {
    VLog.i(TAG, "Xposed is enabled.");
    ClassLoader originClassLoader = context.getClassLoader();
    ExposedBridge.initOnce(context, data.appInfo, originClassLoader);
    List<InstalledAppInfo> modules = VirtualCore.get().getInstalledApps(0);
    for (InstalledAppInfo module : modules) {
        ExposedBridge.loadModule(module.apkPath, module.getOdexFile().getParent(), 
            module.libPath, data.appInfo, originClassLoader);
    }
}
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:336-348]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java:400-402]()

## UI Callback System

The UI callback system allows communication between the virtual app and the host UI, notifying of app launch success or failure.

```mermaid
sequenceDiagram
    participant Host as "Host UI"
    participant VirtualCore
    participant AppInstrumentation
    participant VClientImpl
    participant App as "Virtual App"
    
    Host->>VirtualCore: setUiCallback(intent, callback)
    Host->>App: Launch app
    App->>VClientImpl: bindApplication()
    
    alt App launches successfully
        App->>AppInstrumentation: callActivityOnResume()
        AppInstrumentation->>Host: callback.onAppOpened()
    else App fails to launch
        VClientImpl->>Host: callback.onOpenFailed()
        App->>AppInstrumentation: callActivityOnCreate() fails
        AppInstrumentation->>Host: callback.onOpenFailed()
    end
```

### Implementation

The UI callback is implemented through the `IUiCallback` interface and called at appropriate points:

```java
private void callUiCallback(Intent intent, boolean success) {
    IUiCallback callback = VirtualCore.getUiCallback(intent);
    if (callback != null) {
        try {
            if (success) {
                callback.onAppOpened(VClientImpl.get().getCurrentPackage(), VUserHandle.myUserId());
            } else {
                callback.onOpenFailed(VClientImpl.get().getCurrentPackage(), VUserHandle.myUserId());
            }
        } catch (RemoteException e) {
            e.printStackTrace();
        }
    }
}
```

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java:183-196]()
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl]()

## Summary

The client-side implementation of VirtualXposed provides the core functionality needed to run apps in a virtualized environment and enable Xposed module integration without root access. Key components include:

| Component | Function |
|-----------|----------|
| VClientImpl | Central management of virtual app processes |
| InvocationStubManager | Coordination of method hooking |
| NativeEngine | Native-level hooking and I/O redirection |
| AppInstrumentation | Management of activity lifecycle |
| HCallbackStub | Interception of activity thread messages |
| MethodProxies | Implementations of method hooks |
| ExposedBridge | Xposed module integration |

Together, these components create a seamless virtualization environment that maintains compatibility with both standard Android apps and Xposed modules.

For more detailed information about specific components of the client-side implementation, see [VClientImpl](#3.1), [Native Hooking System](#3.2), and [Method and Provider Hooks](#3.3).

---

# Page: VClientImpl

# VClientImpl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java)

</details>



VClientImpl is a central component in VirtualXposed's client-side architecture that manages the lifecycle and runtime environment of virtualized applications. It serves as the bridge between the host system and virtual applications, handling everything from application initialization to I/O redirection and Xposed module integration.

## Overview

`VClientImpl` is a singleton class that runs in each virtual application process. It's responsible for binding applications to the virtual environment, setting up the necessary runtime hooks, managing component lifecycles, and enabling both I/O virtualization and Xposed functionality.

```mermaid
flowchart TD
    subgraph "Virtual App Process"
        VClientImpl["VClientImpl (Singleton)"]
        AppBindData["AppBindData"]
        Application["Virtual Application"]
    end
    
    subgraph "Core Services"
        VirtualCore["VirtualCore"]
        VActivityManager["VActivityManager"]
        VPackageManager["VPackageManager"]
    end
    
    subgraph "Hook System"
        InvocationStubManager["InvocationStubManager"]
        AppInstrumentation["AppInstrumentation"]
        HCallbackStub["HCallbackStub"]
    end
    
    subgraph "Native Components"
        NativeEngine["NativeEngine"]
        IOUniformer["IOUniformer"]
    end
    
    subgraph "Xposed Integration"
        ExposedBridge["ExposedBridge"]
    end
    
    VClientImpl -->|"creates"| AppBindData
    VClientImpl -->|"initializes"| Application
    VClientImpl -->|"uses"| InvocationStubManager
    VClientImpl -->|"uses"| NativeEngine
    VClientImpl -->|"communicates with"| VActivityManager
    VClientImpl -->|"gets app info from"| VPackageManager
    VClientImpl -->|"enables"| IOUniformer
    VClientImpl -->|"initializes"| ExposedBridge
    
    HCallbackStub -->|"checks if bound"| VClientImpl
    AppInstrumentation -->|"delegates lifecycle"| VClientImpl
    VirtualCore -->|"manages"| VClientImpl
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java]()

## Application Binding Process

The most critical function of `VClientImpl` is binding a virtual application to the runtime environment, which happens when a virtualized app is launched. This process sets up the necessary environment for the app to run within the virtual container.

### Binding Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Activity as "Activity Launcher"
    participant HCallback as "HCallbackStub"
    participant VClient as "VClientImpl"
    participant VMgr as "VActivityManager"
    participant NEngine as "NativeEngine"
    participant XBridge as "ExposedBridge"
    
    User->>Activity: Click app icon
    Activity->>HCallback: Launch activity message
    HCallback->>HCallback: Intercept LAUNCH_ACTIVITY message
    
    alt Not bound yet
        HCallback->>VClient: bindApplicationForActivity()
        VClient->>VClient: bindApplication()
        
        VClient->>VClient: setupUncaughtHandler()
        VClient->>VClient: fixInstalledProviders()
        VClient->>VClient: setupVirtualRuntime()
        
        VClient->>NEngine: enableIORedirect()
        VClient->>NEngine: launchEngine()
        
        alt Xposed enabled
            VClient->>XBridge: initOnce()
            VClient->>XBridge: loadModule() for each module
        end
        
        VClient->>VClient: makeApplication()
        VClient->>VClient: installContentProviders()
        VClient->>VClient: callApplicationOnCreate()
        
        VClient->>VMgr: appDoneExecuting()
    end
    
    HCallback->>Activity: Continue launch
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:214-405](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java:103-139]()

### Key Binding Functions

1. **`bindApplication`**: The main entry point for application initialization
   ```java
   public void bindApplication(final String packageName, final String processName)
   ```

2. **`bindApplicationNoCheck`**: Performs the actual binding work
   ```java
   private void bindApplicationNoCheck(String packageName, String processName, ConditionVariable lock)
   ```

This function performs several critical steps:
- Fetches application information from `VPackageManager`
- Sets up the virtual runtime environment
- Enables I/O redirection if configured
- Initializes Xposed modules if enabled
- Creates the application instance
- Installs content providers
- Calls `Application.onCreate()`

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:219-405]()

## Virtual Environment Setup

`VClientImpl` sets up various aspects of the virtual environment to create a sandboxed space for the application to run in.

### Runtime Environment

The virtual runtime environment is prepared by:
1. Setting up a custom thread group for exception handling
2. Modifying the process name and application info
3. Patching the class loader if needed
4. Setting the target SDK version

```mermaid
flowchart TD
    subgraph "VirtualRuntime Setup"
        BindApp["bindApplicationNoCheck()"]
        SetupRuntime["VirtualRuntime.setupRuntime()"]
        ThreadGroup["setupUncaughtHandler()"]
        IORedirect["startIOUniformer()"]
        VMPatch["VMRuntime.setTargetSdkVersion()"]
    end
    
    BindApp --> ThreadGroup
    BindApp --> SetupRuntime
    BindApp --> IORedirect 
    BindApp --> VMPatch
    
    subgraph "Application Creation"
        CreateContext["createPackageContext()"]
        MakeApp["makeApplication()"]
        FixContext["ContextFixer.fixContext()"]
        OnCreate["callApplicationOnCreate()"]
    end
    
    BindApp --> CreateContext
    CreateContext --> MakeApp
    MakeApp --> FixContext
    FixContext --> OnCreate
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:235-405]()

### I/O Redirection

VClientImpl sets up I/O redirection to provide a virtual filesystem for the app, ensuring that:
- App-specific files are stored in a private directory
- System paths are redirected to virtual paths
- Certain directories can be shared with the host system via a whitelist

The redirection is primarily handled by `startIOUniformer()`, which:
1. Redirects various standard Android directories to virtual paths
2. Sets up virtual storage for external storage access
3. Configures a whitelist for directories that should be accessible from the host

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:463-495](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:496-565]()

## Xposed Integration

`VClientImpl` is responsible for initializing and loading Xposed modules when they're enabled:

```java
boolean enableXposed = VirtualCore.get().isXposedEnabled();
if (enableXposed) {
    VLog.i(TAG, "Xposed is enabled.");
    ClassLoader originClassLoader = context.getClassLoader();
    ExposedBridge.initOnce(context, data.appInfo, originClassLoader);
    List<InstalledAppInfo> modules = VirtualCore.get().getInstalledApps(0);
    for (InstalledAppInfo module : modules) {
        ExposedBridge.loadModule(module.apkPath, module.getOdexFile().getParent(), module.libPath,
                data.appInfo, originClassLoader);
    }
}
```

This process involves:
1. Checking if Xposed is enabled
2. Initializing the Xposed bridge with the app's context and class loader
3. Getting a list of all installed apps/modules
4. Loading each module with the app's class loader

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:336-348]()

## Component Lifecycle Management

`VClientImpl` is responsible for managing the lifecycle of various Android components within virtual applications.

### Handling Intents and Activities

`VClientImpl` processes new intents for activities through `scheduleNewIntent` and `handleNewIntent`:

```java
public void scheduleNewIntent(String creator, IBinder token, Intent intent) {
    NewIntentData data = new NewIntentData();
    data.creator = creator;
    data.token = token;
    data.intent = intent;
    sendMessage(NEW_INTENT, data);
}
```

The main activity lifecycle events are managed through `AppInstrumentation`, which delegates to `VClientImpl` for application-level handling.

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:727-733](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:188-212]()

### Handling Broadcast Receivers

Broadcast receivers are handled through `scheduleReceiver` and `handleReceiver`:

```java
public void scheduleReceiver(String processName, ComponentName component, Intent intent, PendingResultData resultData) {
    ReceiverData receiverData = new ReceiverData();
    receiverData.resultData = resultData;
    receiverData.intent = intent;
    receiverData.component = component;
    receiverData.processName = processName;
    sendMessage(RECEIVER, receiverData);
}
```

This allows broadcast receivers to be invoked within the virtual app's process.

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:736-743](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:745-769]()

### Content Provider Management

Content providers are installed during application binding through `installContentProviders`:

```java
private void installContentProviders(Context app, List<ProviderInfo> providers) {
    long origId = Binder.clearCallingIdentity();
    Object mainThread = VirtualCore.mainThread();
    try {
        for (ProviderInfo cpi : providers) {
            try {
                ActivityThread.installProvider(mainThread, app, cpi, null);
            } catch (Throwable e) {
                e.printStackTrace();
            }
        }
    } finally {
        Binder.restoreCallingIdentity(origId);
    }
}
```

Additionally, `VClientImpl` handles content provider acquisition through `acquireProviderClient` and fixes installed providers with `fixInstalledProviders`.

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:607-621](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:624-650](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:652-719]()

## Interaction with Other Components

`VClientImpl` interacts with several other key components in the VirtualXposed system:

| Component | Interaction |
|-----------|-------------|
| `VirtualCore` | Uses `VirtualCore` to access the main thread, get package information, check Xposed status, etc. |
| `InvocationStubManager` | Uses the invocation stub manager to check and ensure hooks are properly installed |
| `VActivityManager` | Communicates with the activity manager for component lifecycle events |
| `VPackageManager` | Obtains package information needed for application binding |
| `NativeEngine` | Uses the native engine for I/O redirection and other low-level operations |
| `ExposedBridge` | Initializes and loads Xposed modules |
| `AppInstrumentation` | Works with the instrumentation to handle activity lifecycle events |
| `HCallbackStub` | Handles message interception for activities and ensures proper binding |

```mermaid
flowchart LR
    VCI["VClientImpl"]
    
    VCore["VirtualCore"]
    VAM["VActivityManager"]
    VPM["VPackageManager"]
    ISM["InvocationStubManager"]
    NE["NativeEngine"]
    EB["ExposedBridge"]
    AI["AppInstrumentation"]
    HCS["HCallbackStub"]
    
    VCI <-->|"gets singleton"| VCore
    VCI -->|"notifies"| VAM
    VCI -->|"queries"| VPM
    VCI -->|"uses"| ISM
    VCI -->|"enables"| NE
    VCI -->|"initializes"| EB
    AI -->|"delegates lifecycle"| VCI
    HCS -->|"initiates binding"| VCI
    
    style VCI fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/VirtualCore.java](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/HCallbackStub.java]()

## UI Callback Mechanism

`VClientImpl` implements a UI callback mechanism to communicate the status of application launching back to the UI layer:

```java
private IUiCallback mUiCallback;

public void bindApplicationForActivity(final String packageName, final String processName, final Intent intent) {
    mUiCallback = VirtualCore.getUiCallback(intent);
    bindApplication(packageName, processName);
}
```

This allows the UI to receive notifications about:
- When an application has successfully opened
- When an application failed to open

The `IUiCallback` interface defines two methods:
```java
void onAppOpened(in String packageName, in int userId);
void onOpenFailed(in String packageName, in int userId);
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:214-217](), [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/interfaces/IUiCallback.aidl](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/delegate/AppInstrumentation.java:183-196]()

## Error Handling and Crash Management

`VClientImpl` provides comprehensive error handling to ensure the stability of the virtual environment:

1. **Custom Thread Group**: Sets up a custom root thread group to catch unhandled exceptions:
   ```java
   private static class RootThreadGroup extends ThreadGroup {
       @Override
       public void uncaughtException(Thread t, Throwable e) {
           CrashHandler handler = VClientImpl.gClient.crashHandler;
           if (handler != null) {
               handler.handleUncaughtException(t, e);
           } else {
               VLog.e("uncaught", e);
               System.exit(0);
           }
       }
   }
   ```

2. **Application Creation Error Handling**: Handles errors during application creation and notifies the UI about failures:
   ```java
   try {
       mInstrumentation.callApplicationOnCreate(mInitialApplication);
       // ...
   } catch (Exception e) {
       if (!mInstrumentation.onException(mInitialApplication, e)) {
           // tell ui that do not need wait use now.
           if (mUiCallback != null) {
               try {
                   mUiCallback.onOpenFailed(packageName, VUserHandle.myUserId());
               } catch (RemoteException ignored) {}
           }
           // tell vams that launch finish.
           VActivityManager.get().appDoneExecuting();
           
           // rethrow
           throw new RuntimeException(
                   "Unable to create application " + (mInitialApplication == null ? " [null application] " : mInitialApplication.getClass().getName()) 
                   + ": " + e.toString(), e);
       }
   }
   ```

3. **Custom Crash Handler**: Allows setting a custom crash handler for virtual apps:
   ```java
   public void setCrashHandler(CrashHandler crashHandler) {
       this.crashHandler = crashHandler;
   }
   ```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:376-403](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:783-799](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/VClientImpl.java:144-146]()

## Summary

The `VClientImpl` class stands as a central component in the VirtualXposed architecture, responsible for:

1. **Application Lifecycle Management**: Binding applications to the virtual environment and managing their lifecycle
2. **Runtime Environment Setup**: Creating a suitable runtime environment for virtual applications
3. **I/O Redirection**: Setting up file system redirection to provide isolated storage
4. **Component Management**: Handling activities, services, content providers, and broadcast receivers
5. **Xposed Integration**: Enabling and loading Xposed modules
6. **Error Handling**: Providing robust error handling and crash management
7. **UI Communication**: Notifying the UI about application launch status

Understanding `VClientImpl` is crucial for comprehending how VirtualXposed creates an environment where applications can run without modifying the system, and how Xposed modules can function without root access.

---

# Page: Native Hooking System

# Native Hooking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png](VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/natives/NativeMethods.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/natives/NativeMethods.java)
- [VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java](VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java)
- [VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java](VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java)
- [VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.cpp](VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.cpp)
- [VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.hpp](VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.hpp)
- [VirtualApp/lib/src/main/jni/Android.mk](VirtualApp/lib/src/main/jni/Android.mk)
- [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp](VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h](VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h)
- [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp](VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h](VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h)
- [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp](VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/VMPatch.h](VirtualApp/lib/src/main/jni/Foundation/VMPatch.h)
- [VirtualApp/lib/src/main/jni/fb/jni/Environment.cpp](VirtualApp/lib/src/main/jni/fb/jni/Environment.cpp)

</details>



The Native Hooking System is a critical low-level component of VirtualXposed that provides method interception and I/O redirection capabilities. It operates at the native level, hooking into essential Android system functions to create the virtual environment that allows Xposed modules to function without root access. While the [Client-Side Implementation](#3) handles higher-level virtualization, this native layer provides the deep system integration needed for transparent method interception and file system virtualization.

## Architecture Overview

The Native Hooking System consists of three primary components: method hooking (VMPatch), I/O redirection (IOUniformer), and file system sandboxing (SandboxFs). These components work together to create a transparent virtual environment for applications.

```mermaid
graph TD
    subgraph "Native Hooking System"
        NativeEngine["NativeEngine"]
        VMPatch["VMPatch"]
        IOUniformer["IOUniformer"]
        SandboxFs["SandboxFs"]
    end

    subgraph "Java Layer"
        VClientImpl["VClientImpl"]
        InvocationStubManager["InvocationStubManager"]
        MethodProxies["MethodProxies"]
    end

    VClientImpl --> NativeEngine
    InvocationStubManager --> NativeEngine
    NativeEngine --> VMPatch
    NativeEngine --> IOUniformer
    IOUniformer --> SandboxFs
    MethodProxies --> NativeEngine

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:25-43](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:9-23](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:19-25]()

## Native Method Hooking

### Hooking Engine

At the core of the native method hooking system is a cross-platform hooking engine that handles both ARM and ARM64 architectures. The system uses different hooking implementations depending on the device architecture:

```mermaid
graph TD
    subgraph "Native Method Hooking"
        direction LR
        HookFunction["hook_function()"]
        
        subgraph "ARM64 Implementation"
            And64InlineHook["A64HookFunction"]
        end
        
        subgraph "ARM Implementation"
            SubstrateHook["MSHookFunction"]
        end
        
        HookFunction --> ArchCheck{"Architecture?"}
        ArchCheck -->|ARM64| And64InlineHook
        ArchCheck -->|ARM| SubstrateHook
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:77-94](), [VirtualApp/lib/src/main/jni/Android.mk:23-24]()

The hooking mechanism uses `hook_function()` as a unified interface, which internally delegates to either `A64HookFunction` for ARM64 devices or `MSHookFunction` for ARM devices:

```
hook_function(void *addr, void *new_func, void **old_func)
```

This function replaces the implementation at `addr` with `new_func` and stores the original function pointer in `old_func`, allowing for call chaining.

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:77-84]()

### VM Method Hooking

VMPatch specializes in hooking Android Runtime (ART) and Dalvik VM methods. It focuses on intercepting key VM functions to enable the Xposed-like functionality:

```mermaid
flowchart TD
    subgraph "VMPatch Core Functions"
        hookAndroidVM["hookAndroidVM()"]
        measureNativeOffset["measureNativeOffset()"]
        replaceGetCallingUid["replaceGetCallingUid()"]
        replaceOpenDexFileMethod["replaceOpenDexFileMethod()"]
        replaceCameraNativeSetupMethod["replaceCameraNativeSetupMethod()"]
        replaceAudioRecordNativeCheckPermission["replaceAudioRecordNativeCheckPermission()"]
        disableJit["disableJit()"]
    end

    hookAndroidVM --> measureNativeOffset
    hookAndroidVM --> replaceGetCallingUid
    hookAndroidVM --> replaceOpenDexFileMethod
    hookAndroidVM --> replaceCameraNativeSetupMethod
    hookAndroidVM --> replaceAudioRecordNativeCheckPermission

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:387-453](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:466-497]()

Key method hooks include:

1. **getCallingUid**: Controls the UID reported by the system, allowing for identity virtualization
2. **openDexFileNative**: Intercepts DEX file loading for virtual package management
3. **Camera native setup**: Redirects camera access to use the host package's permissions
4. **Audio permission checks**: Virtualizes audio recording permission checks

The system also disables the Just-In-Time (JIT) compiler on certain devices to avoid issues with dynamic code generation.

Sources: [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:466-497]()

## I/O Redirection System

### Architecture

The I/O Redirection system intercepts file system operations to create a virtual file system environment. This is critical for application sandboxing and preventing conflicts between the host and virtual apps.

```mermaid
flowchart TD
    subgraph "I/O Redirection System"
        IOUniformer["IOUniformer"]
        SandboxFs["SandboxFs"]
        LibcHooks["libc.so Hooks"]
    end

    subgraph "Path Rules"
        KeepItems["Keep Items"]
        ForbiddenItems["Forbidden Items"]
        ReplaceItems["Replace Items"]
    end

    App["App File Operations"] --> LibcHooks
    LibcHooks --> RelocatePath["relocate_path()"]
    RelocatePath --> SandboxFs
    SandboxFs --> KeepItems
    SandboxFs --> ForbiddenItems
    SandboxFs --> ReplaceItems
    IOUniformer --> |"Initializes"| SandboxFs
    IOUniformer --> |"Hooks"| LibcHooks

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:509-537](), [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:94-130]()

### Path Redirection Logic

The I/O redirection system uses three types of path rules:

| Rule Type | Description | Implementation |
|-----------|-------------|----------------|
| Keep | Paths that should remain unchanged | `add_keep_item()` |
| Forbidden | Paths that should be blocked from access | `add_forbidden_item()` |
| Replace | Paths that should be redirected to another location | `add_replace_item()` |

When a file operation occurs, `relocate_path()` checks the path against these rules and determines how it should be handled:

1. If the path matches a keep rule, it's passed through unchanged
2. If the path matches a forbidden rule, access is denied (returns EACCES)
3. If the path matches a replace rule, the path is rewritten to the target location
4. Otherwise, the original path is used

Sources: [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:12-56](), [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:94-130]()

### System Call Hooking

IOUniformer hooks various file-related system calls to intercept file operations:

```mermaid
graph TD
    subgraph "Hooked System Calls"
        syscall_open["open()"]
        syscall_fstatat64["fstatat64()"]
        syscall_mknodat["mknodat()"]
        syscall_utimensat["utimensat()"]
        syscall_fchownat["fchownat()"]
        syscall_chroot["chroot()"]
        syscall_renameat["renameat()"]
        syscall_unlinkat["unlinkat()"]
        syscall_symlinkat["symlinkat()"]
        syscall_linkat["linkat()"]
        syscall_mkdirat["mkdirat()"]
        syscall_readlinkat["readlinkat()"]
        syscall_truncate["truncate()"]
        syscall_chdir["chdir()"]
        syscall_execve["execve()"]
        syscall_statfs64["statfs64()"]
    end

    IOUniformer["IOUniformer::startUniformer()"] --> Register["Register Hooks"]
    Register --> |"HOOK_SYMBOL"| syscall_open
    Register --> |"HOOK_SYMBOL"| syscall_fstatat64
    Register --> |"HOOK_SYMBOL"| syscall_mknodat
    Register --> |"HOOK_SYMBOL"| syscall_utimensat
    Register --> |"HOOK_SYMBOL"| syscall_fchownat
    Register --> |"HOOK_SYMBOL"| syscall_chroot
    Register --> |"HOOK_SYMBOL"| syscall_renameat
    Register --> |"HOOK_SYMBOL"| syscall_unlinkat
    Register --> |"HOOK_SYMBOL"| syscall_symlinkat
    Register --> |"HOOK_SYMBOL"| syscall_linkat
    Register --> |"HOOK_SYMBOL"| syscall_mkdirat
    Register --> |"HOOK_SYMBOL"| syscall_readlinkat
    Register --> |"HOOK_SYMBOL"| syscall_truncate
    Register --> |"HOOK_SYMBOL"| syscall_chdir
    Register --> |"HOOK_SYMBOL"| syscall_execve
    Register --> |"HOOK_SYMBOL"| syscall_statfs64

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:519-534](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:128-415]()

Each hooked function follows a similar pattern:

1. Call `relocate_path()` to check if the path needs redirection
2. Apply appropriate action based on the result
3. Call the original function with the potentially modified path
4. Free memory for any paths created during redirection
5. Return the result

Source: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:128-252]()

## Java Integration Layer

NativeEngine serves as the bridge between the Java and native layers, providing methods to initialize and use the native hooking system.

```mermaid
flowchart TD
    subgraph "Java Layer"
        VClientImpl["VClientImpl"]
        InvocationStubManager["InvocationStubManager"]
    end

    subgraph "NativeEngine"
        enableIORedirect["enableIORedirect()"]
        redirectDirectory["redirectDirectory()"]
        redirectFile["redirectFile()"]
        whitelist["whitelist()"]
        forbid["forbid()"]
        launchEngine["launchEngine()"]
        disableJit["disableJit()"]
    end

    subgraph "Native Layer"
        nativeEnableIORedirect["nativeEnableIORedirect()"]
        nativeIORedirect["nativeIORedirect()"]
        nativeIOWhitelist["nativeIOWhitelist()"]
        nativeIOForbid["nativeIOForbid()"]
        nativeLaunchEngine["nativeLaunchEngine()"]
    end

    VClientImpl -->|"Initialize"| launchEngine
    VClientImpl -->|"Setup I/O"| enableIORedirect
    launchEngine --> nativeLaunchEngine
    enableIORedirect --> nativeEnableIORedirect
    redirectDirectory --> nativeIORedirect
    redirectFile --> nativeIORedirect
    whitelist --> nativeIOWhitelist
    forbid --> nativeIOForbid

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:145-156](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:158-169]()

Key features provided by the Java layer:

1. **Method Interception**: `launchEngine()` initializes the method hooking system
   ```java
   static void launchEngine() {
       if (sFlag) {
           return;
       }
       Method[] methods = {NativeMethods.gOpenDexFileNative, NativeMethods.gCameraNativeSetup, NativeMethods.gAudioRecordNativeCheckPermission};
       try {
           nativeLaunchEngine(methods, VirtualCore.get().getHostPkg(), VirtualRuntime.isArt(), Build.VERSION.SDK_INT, NativeMethods.gCameraMethodType);
       } catch (Throwable e) {
           VLog.e(TAG, VLog.getStackTraceString(e));
       }
       sFlag = true;
   }
   ```

2. **I/O Redirection**: `enableIORedirect()` initializes the I/O redirection system
   ```java
   public static void enableIORedirect() {
       try {
           String soPath = VirtualCore.get().getContext().getApplicationInfo().nativeLibraryDir + File.separator + "lib" + LIB_NAME + ".so";
           if (!new File(soPath).exists()) {
               throw new RuntimeException("io redirect failed.");
           }
           redirectDirectory(VESCAPE, "/");
           nativeEnableIORedirect(soPath, Build.VERSION.SDK_INT, BuildCompat.getPreviewSDKInt());
       } catch (Throwable e) {
           VLog.e(TAG, VLog.getStackTraceString(e));
       }
   }
   ```

3. **Path Management**: Methods for managing path redirection rules:
   - `redirectDirectory()`: Redirects directory paths
   - `redirectFile()`: Redirects file paths
   - `whitelist()`: Adds paths to the whitelist (kept unchanged)
   - `forbid()`: Blocks access to specific paths

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:81-143]()

## Initialization Flow

The initialization of the Native Hooking System follows a specific sequence to ensure everything is properly set up:

```mermaid
sequenceDiagram
    participant VClientImpl
    participant NativeEngine
    participant IOUniformer
    participant VMPatch
    
    VClientImpl->>NativeEngine: launchEngine()
    NativeEngine->>VMPatch: nativeLaunchEngine(methods, hostPkg, isArt, apiLevel, cameraType)
    VMPatch->>VMPatch: measureNativeOffset()
    VMPatch->>VMPatch: replaceGetCallingUid()
    VMPatch->>VMPatch: replaceOpenDexFileMethod()
    VMPatch->>VMPatch: replaceCameraNativeSetupMethod()
    VMPatch->>VMPatch: replaceAudioRecordNativeCheckPermission()
    VClientImpl->>NativeEngine: enableIORedirect()
    NativeEngine->>IOUniformer: nativeEnableIORedirect(soPath, apiLevel, previewApiLevel)
    IOUniformer->>IOUniformer: init_env_before_all()
    IOUniformer->>IOUniformer: startUniformer(soPath, apiLevel, previewApiLevel)
    IOUniformer->>IOUniformer: HOOK_SYMBOL(handle, fchownat)
    IOUniformer->>IOUniformer: HOOK_SYMBOL(handle, renameat)
    IOUniformer->>IOUniformer: HOOK_SYMBOL(handle, fstatat64)
    IOUniformer->>IOUniformer: HOOK_SYMBOL(handle, ...)
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:158-169](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:145-156](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:26-75](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:509-537]()

## Media Capture Handling

One specific use case is how the Native Hooking System handles media capture requests to ensure proper file redirection:

```mermaid
flowchart TD
    StartActivity["StartActivity.call()"]
    CheckMediaCapture{"Is Media Capture?"}
    HandleMediaCaptureRequest["handleMediaCaptureRequest()"]
    GetRedirectedPath["NativeEngine.getRedirectedPath()"]
    UpdateIntent["Update Intent with New URI"]

    StartActivity --> CheckMediaCapture
    CheckMediaCapture -->|"Yes"| HandleMediaCaptureRequest
    HandleMediaCaptureRequest --> |"Extract URI"| GetRedirectedPath
    GetRedirectedPath --> |"Create New File URI"| UpdateIntent
    CheckMediaCapture -->|"No"| Continue["Continue normal processing"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java:428-550]()

This specialized handling ensures that when applications use the camera to capture media, the files are correctly stored in the virtualized file system rather than the host file system.

## Integration with Method Proxies

The Native Hooking System works in conjunction with Java-level method proxies to provide a comprehensive hooking solution:

```mermaid
graph TD
    subgraph "Java Method Proxies"
        ActivityManagerStub["ActivityManagerStub"]
        PackageManagerStub["PackageManagerStub"]
        MethodProxies["MethodProxies"]
    end

    subgraph "Native Hooking System"
        NativeEngine["NativeEngine"]
        VMPatch["VMPatch"]
        IOUniformer["IOUniformer"]
    end

    InvocationStubManager["InvocationStubManager"] --> ActivityManagerStub
    InvocationStubManager --> PackageManagerStub
    InvocationStubManager --> MethodProxies

    ActivityManagerStub -.-> NativeEngine
    MethodProxies -.->|"Uses for path redirection"| NativeEngine
    VClientImpl["VClientImpl"] --> NativeEngine
    NativeEngine --> VMPatch
    NativeEngine --> IOUniformer

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java:116-127](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java:537-550]()

For instance, the `StartActivity` proxy in `MethodProxies` uses `NativeEngine.getRedirectedPath()` to handle media capture requests, demonstrating how Java method proxies leverage the native hooking system for file path virtualization.

## Performance Optimization

The Native Hooking System includes several performance optimizations:

1. **JIT Disabling**: In some cases, the JIT compiler is disabled to avoid issues with dynamic code generation that might conflict with the hooking mechanism:

```java
public static native void disableJit(int apiLevel);
```

2. **Selective Hooking**: Only hooks the minimum necessary system calls to reduce overhead

3. **Memory Management**: Careful management of memory allocations and frees in the native code to prevent leaks

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:227](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:466-497]()

## Conclusion

The Native Hooking System provides the foundation for VirtualXposed's ability to run Xposed modules without root access. By intercepting key system functions at the native level and providing virtualized file system access, it creates an isolated environment where applications believe they are interacting with the actual system while everything is being carefully controlled and virtualized.

This system works in close coordination with the [Client-Side Implementation](#3) and the [Method and Provider Hooks](#3.3) to provide a comprehensive virtualization solution.

---

# Page: Method and Provider Hooks

# Method and Provider Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png](VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/DownloadProviderHook.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/DownloadProviderHook.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/ExternalProviderHook.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/ExternalProviderHook.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/MediaProviderHook.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/MediaProviderHook.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/ProviderHook.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/ProviderHook.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/QueryRedirectCursor.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/QueryRedirectCursor.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/SettingsProviderHook.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/providers/SettingsProviderHook.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubActivity.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubActivity.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/ParcelHelper.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/ParcelHelper.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/compat/BuildCompat.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/compat/BuildCompat.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/compat/PackageParserCompat.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/compat/PackageParserCompat.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/remote/VDeviceInfo.java](VirtualApp/lib/src/main/java/com/lody/virtual/remote/VDeviceInfo.java)
- [VirtualApp/lib/src/main/java/mirror/android/app/ActivityThread.java](VirtualApp/lib/src/main/java/mirror/android/app/ActivityThread.java)
- [VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java](VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java)
- [VirtualApp/lib/src/main/java/mirror/android/content/pm/PackageParserP28.java](VirtualApp/lib/src/main/java/mirror/android/content/pm/PackageParserP28.java)
- [VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java](VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java)

</details>



Method and Provider Hooks form the core interception mechanism in VirtualXposed, allowing the system to intercept, modify, and redirect method calls to Android system services and content providers. These hooks enable VirtualXposed to virtualize applications without requiring root access by creating a layer between the virtual applications and the actual Android system.

This page details the hooking mechanisms used to intercept system service method calls and content provider operations. For information about the native hooking system, see [Native Hooking System](#3.2).

## Hook System Overview

VirtualXposed employs a comprehensive hooking architecture to intercept calls to Android system services and content providers. When virtual applications attempt to communicate with the Android system, these hooks intercept the calls, modify them as needed, and then either process them internally or pass them to the actual system.

```mermaid
flowchart TD
    subgraph "Virtual App Process"
        VApp["Virtual Application"]
        HookLayer["Hook Layer"]
        VirtualCore["VirtualCore"]
    end
    
    subgraph "Android System"
        SystemServices["System Services"]
        ContentProviders["Content Providers"]
    end
    
    VApp -->|"Makes system call"| HookLayer
    HookLayer -->|"1. Intercept"| HookLayer
    HookLayer -->|"2. Process/Modify"| VirtualCore
    HookLayer -->|"3a. Handle internally"| VirtualCore
    HookLayer -->|"3b. Pass modified call"| SystemServices
    HookLayer -->|"3c. Redirect provider calls"| ContentProviders
```

Sources: [com/lody/virtual/client/hook/proxies/am/MethodProxies.java:85-1535](), [com/lody/virtual/client/hook/providers/ProviderHook.java:31-267](), [com/lody/virtual/client/core/InvocationStubManager.java:77-235]()

## Method Hooks Architecture

Method hooks intercept method calls to Android system services such as ActivityManager, PackageManager, and others. These hooks are implemented as proxy classes that implement the same interfaces as the system services they're hooking.

### Method Hook Components

The method hook system consists of several key components:

```mermaid
classDiagram
    class InvocationStubManager {
        +init()
        +injectAll()
        +addInjector()
        +findInjector()
    }
    
    class MethodInvocationProxy {
        +inject()
        +getInvocationStub()
    }
    
    class MethodInvocationStub {
        +addMethodProxy()
        +setInvocationHandler()
    }
    
    class MethodProxy {
        +call()
        +beforeCall()
        +afterCall()
        +getMethodName()
    }
    
    InvocationStubManager --> MethodInvocationProxy : manages
    MethodInvocationProxy --> MethodInvocationStub : contains
    MethodInvocationStub --> MethodProxy : contains multiple
```

Sources: [com/lody/virtual/client/core/InvocationStubManager.java:77-235]()

### Method Proxy Implementation

Method proxies are the actual implementations that intercept and handle specific method calls. The `MethodProxies` class contains numerous inner classes, each handling a specific method of the ActivityManager service.

For example, the `StartActivity` method proxy intercepts activity launch requests:

```mermaid
sequenceDiagram
    participant App as Virtual App
    participant Proxy as MethodProxy (StartActivity)
    participant AM as VActivityManager
    participant System as Android System
    
    App->>Proxy: startActivity(Intent)
    Proxy->>Proxy: Intercept and modify Intent
    Proxy->>AM: Check if virtual activity
    
    alt Virtual Activity
        AM->>AM: Handle internally
        AM-->>App: Return result
    else System Activity
        Proxy->>System: Forward to real ActivityManager
        System-->>Proxy: Return result
        Proxy-->>App: Return result
    end
```

Sources: [com/lody/virtual/client/hook/proxies/am/MethodProxies.java:387-501]()

## Provider Hook Architecture

Provider hooks intercept and modify operations on Android content providers. The base class for all provider hooks is `ProviderHook`, which implements the `InvocationHandler` interface to intercept content provider calls.

### Provider Hook Structure

```mermaid
classDiagram
    class ProviderHook {
        +invoke()
        +call()
        +query()
        +insert()
        +update()
        +delete()
    }
    
    class ExternalProviderHook {
        +processArgs()
    }
    
    class SettingsProviderHook {
        +call()
    }
    
    class DownloadProviderHook {
        +insert()
        +query()
    }
    
    class MediaProviderHook {
        +insert()
        +query()
    }
    
    ProviderHook <|-- ExternalProviderHook
    ExternalProviderHook <|-- SettingsProviderHook
    ProviderHook <|-- DownloadProviderHook
    ProviderHook <|-- MediaProviderHook
```

Sources: [com/lody/virtual/client/hook/providers/ProviderHook.java:31-267](), [com/lody/virtual/client/hook/providers/SettingsProviderHook.java:18-97](), [com/lody/virtual/client/hook/providers/DownloadProviderHook.java:18-70](), [com/lody/virtual/client/hook/providers/MediaProviderHook.java:18-51](), [com/lody/virtual/client/hook/providers/ExternalProviderHook.java:11-26]()

### Provider Hook Operation

Provider hooks work by intercepting methods such as `query()`, `insert()`, `update()`, and `delete()` on content providers. The hooks can modify arguments, perform custom processing, or redirect the operation.

```mermaid
flowchart TD
    subgraph "Provider Hook Operation"
        direction LR
        Call["Method Call\n(query, insert, etc.)"]
        Intercept["Intercept Call\n(invoke method)"]
        Process["Process Arguments\n(processArgs method)"]
        Method["Specific Method Handler\n(query, insert, etc.)"]
        Original["Call Original Method\n(methodBox.call())"]
        ModifyResult["Modify Result\n(if needed)"]
        Return["Return Result"]
    end
    
    Call --> Intercept
    Intercept --> Process
    Process --> Method
    Method --> Original
    Original --> ModifyResult
    ModifyResult --> Return
```

Sources: [com/lody/virtual/client/hook/providers/ProviderHook.java:149-242]()

## Common Method Hook Implementations

The `MethodProxies` class contains numerous hook implementations for different system service methods. Here are some notable examples:

| Method Hook | Purpose | Implementation |
|-------------|---------|----------------|
| `StartActivity` | Intercepts activity launch requests | Redirects to virtual activities or modifies intents |
| `GetContentProvider` | Hooks provider acquisition | Wraps providers with `ProviderHook` implementations |
| `BindService` | Intercepts service binding | Redirects to virtual services |
| `StartService` | Intercepts service starting | Redirects to virtual services |
| `GetPackageForToken` | Gets package name for a token | Returns package from virtual environment |
| `ForceStopPackage` | Handles app force stopping | Redirects to virtual process management |

Sources: [com/lody/virtual/client/hook/proxies/am/MethodProxies.java:85-1535]()

### StartActivity Method Hook

The `StartActivity` method hook is particularly important as it handles the launching of activities in the virtual environment:

```mermaid
flowchart TD
    subgraph "StartActivity Hook"
        Start["StartActivity called"]
        CheckStub["Check if stub component"]
        CheckInstall["Check for install/uninstall intents"]
        ResolveActivity["Resolve ActivityInfo"]
        LaunchVirtual["Launch in virtual environment"]
    end
    
    Start --> CheckStub
    CheckStub -->|"Yes"| PassThrough["Pass to system directly"]
    CheckStub -->|"No"| CheckInstall
    CheckInstall -->|"Yes"| HandleSpecial["Handle special intent"]
    CheckInstall -->|"No"| ResolveActivity
    ResolveActivity -->|"Found"| LaunchVirtual
    ResolveActivity -->|"Not found"| PassThrough
```

Sources: [com/lody/virtual/client/hook/proxies/am/MethodProxies.java:387-501]()

## Provider Hook Implementations

VirtualXposed includes several specialized provider hooks for different content providers:

### Settings Provider Hook

The `SettingsProviderHook` intercepts calls to the Android settings provider, allowing VirtualXposed to:
- Return preset values for certain settings
- Handle device identifier requests
- Prevent unauthorized settings changes

```mermaid
flowchart TD
    subgraph "SettingsProviderHook Operation"
        CallSettings["call() method invoked"]
        CheckMethod["Check method type (GET/PUT)"]
        CheckPreset["Check for preset values"]
        CheckIdentifier["Check for device identifier request"]
        ReturnValue["Return appropriate value"]
    end
    
    CallSettings --> CheckMethod
    CheckMethod -->|"GET"| CheckPreset
    CheckPreset -->|"Found preset"| ReturnValue
    CheckPreset -->|"No preset"| CheckIdentifier
    CheckIdentifier -->|"Is androidId"| ReturnDeviceInfo["Return virtual android_id"]
    CheckIdentifier -->|"Other"| CallOriginal["Call original method"]
    CheckMethod -->|"PUT"| CheckSecure["Check if secure method"]
    CheckSecure -->|"Yes"| BlockOperation["Block operation"]
    CheckSecure -->|"No"| CallOriginal
```

Sources: [com/lody/virtual/client/hook/providers/SettingsProviderHook.java:18-97]()

### Download Provider Hook

The `DownloadProviderHook` modifies operations on the download provider to ensure they work within the virtual environment:

- Redirects notifications to the host package
- Handles cookie data properly
- Ensures proper file access permissions

Sources: [com/lody/virtual/client/hook/providers/DownloadProviderHook.java:18-70]()

### Media Provider Hook

The `MediaProviderHook` handles media content provider operations, ensuring proper path redirection and access:

- Redirects file paths to virtual storage
- Handles query results to present correct paths
- Ensures virtual apps can access their media files

Sources: [com/lody/virtual/client/hook/providers/MediaProviderHook.java:18-51](), [com/lody/virtual/client/hook/providers/QueryRedirectCursor.java:13-54]()

## Hook Registration and Management

The `InvocationStubManager` is responsible for registering and managing all hooks in the VirtualXposed system. During initialization, it adds all necessary hooks based on the process type and Android version.

### Hook Registration Process

```mermaid
sequenceDiagram
    participant VC as VirtualCore
    participant ISM as InvocationStubManager
    participant Hooks as Hook Classes
    
    VC->>ISM: init()
    ISM->>ISM: injectInternal()
    
    alt VAppProcess
        ISM->>Hooks: addInjector(ActivityManagerStub)
        ISM->>Hooks: addInjector(PackageManagerStub)
        ISM->>Hooks: addInjector(Various Service Stubs)
    else ServerProcess
        ISM->>Hooks: addInjector(ActivityManagerStub)
        ISM->>Hooks: addInjector(PackageManagerStub)
    end
    
    ISM->>ISM: injectAll()
    ISM->>Hooks: inject() for each injector
```

Sources: [com/lody/virtual/client/core/InvocationStubManager.java:91-204]()

### Android Version Compatibility

The hook system handles different Android versions by using conditional registration of hooks:

```mermaid
flowchart TD
    subgraph "Version-Based Hook Registration"
        Check["Check Android Version"]
        JB["Jelly Bean Hooks"]
        KK["KitKat Hooks"]
        L["Lollipop Hooks"]
        M["Marshmallow Hooks"]
        N["Nougat Hooks"]
        O["Oreo Hooks"]
        P["Pie Hooks"]
        Q["Android 10 Hooks"]
        R["Android 11 Hooks"]
        S["Android 12 Hooks"]
    end
    
    Check -->|"≥ JELLY_BEAN_MR1"| JB
    Check -->|"≥ KITKAT"| KK
    Check -->|"≥ LOLLIPOP"| L
    Check -->|"≥ M"| M
    Check -->|"≥ N"| N
    Check -->|"isOreo()"| O
    Check -->|"isPie()"| P
    Check -->|"isQ()"| Q
    Check -->|"isR()"| R
    Check -->|"isS()"| S
```

Sources: [com/lody/virtual/client/core/InvocationStubManager.java:153-203](), [com/lody/virtual/helper/compat/BuildCompat.java:9-49]()

## Provider Hook Creation Process

The `ProviderHook` class includes a factory pattern to create appropriate hooks for different content providers:

```mermaid
flowchart TD
    subgraph "Provider Hook Creation"
        Provider["Content Provider Request"]
        Authority["Check Authority"]
        Fetcher["Get Hook Fetcher"]
        CreateHook["Create Provider Hook"]
        CreateProxy["Create Proxy Provider"]
        Return["Return Proxied Provider"]
    end
    
    Provider --> Authority
    Authority --> Fetcher
    Fetcher --> CreateHook
    CreateHook --> CreateProxy
    CreateProxy --> Return
```

The system has specialized fetchers for common providers:
- Settings provider
- Downloads provider
- Media provider
- Default external/internal providers for others

Sources: [com/lody/virtual/client/hook/providers/ProviderHook.java:41-108]()

## Cross-Process Communication Handling

The hook system pays special attention to cross-process communication, ensuring that the virtual environment maintains proper isolation:

- Service connections are wrapped with delegate classes
- Content provider operations manage cursor results correctly
- Intent senders/receivers are properly redirected

```mermaid
flowchart TD
    subgraph "Cross-Process Communication"
        VApp["Virtual App"]
        Binder["Binder Interface"]
        Hook["Hook Layer"]
        VService["Virtual Service/Provider"]
        System["System Service/Provider"]
    end
    
    VApp -->|"Makes IPC call"| Hook
    Hook -->|"Virtualize?"| Decision{"Decision"}
    Decision -->|"Yes"| VService
    Decision -->|"No"| Binder
    Binder --> System
    VService -->|"Result"| Hook
    System -->|"Result"| Hook
    Hook -->|"Modified result"| VApp
```

This handling ensures that virtual apps can communicate with each other and with system services while maintaining proper isolation and security.

Sources: [com/lody/virtual/client/hook/proxies/am/MethodProxies.java:167-188](), [com/lody/virtual/client/hook/providers/ProviderHook.java:110-147]()

## Summary

The Method and Provider Hooks system is a critical component of VirtualXposed that enables application virtualization without root access. By intercepting and redirecting system service calls and content provider operations, VirtualXposed can create a virtual environment where applications run with their own identity and storage, isolated from the host system.

The flexible architecture with specialized hooks for different services and providers, combined with version-specific adaptations, ensures that VirtualXposed can work across a wide range of Android versions and device types.

---

# Page: Server-Side Implementation

# Server-Side Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java](VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java)

</details>



The server-side implementation in VirtualXposed forms the backbone of its virtualization capabilities, providing critical services that manage the virtual application environment. This document details the server components responsible for managing virtual applications, processes, activities, services, and the overall lifecycle within the isolated environment.

For information about client-side implementation that operates within virtual app processes, see [Client-Side Implementation](#3).

## Core Server Components

The server-side of VirtualXposed is structured as a set of interconnected services that mimic Android's system services, providing virtual versions of these services to applications running in the virtual environment.

```mermaid
graph TD
    subgraph "Service Initialization and Registration"
        BinderProvider["BinderProvider"]
        ServiceCache["ServiceCache"]
        ServiceFetcher["IServiceFetcher"]
    end
    
    subgraph "Core Server Services"
        VAMS["VActivityManagerService"]
        VPMS["VPackageManagerService"]
        VAMS_Core["ActivityStack"]
        VUMS["VUserManagerService"]
        BroadcastSystem["BroadcastSystem"]
    end
    
    subgraph "Package Management"
        VAMS["VAppManagerService"]
        PackagePersistenceLayer["PackagePersistenceLayer"]
        PackageCacheManager["PackageCacheManager"]
    end
    
    subgraph "Virtual Environment"
        VEnvironment["VEnvironment"]
        TaskRecord["TaskRecord"]
        ProcessRecord["ProcessRecord"]
        ServiceRecord["ServiceRecord"]
    end
    
    BinderProvider -->|"initializes"| VAMS
    BinderProvider -->|"initializes"| VPMS
    BinderProvider -->|"initializes"| VAMS
    
    BinderProvider -->|"registers"| ServiceCache
    ServiceCache -->|"provides"| ServiceFetcher
    
    VAMS -->|"manages"| TaskRecord
    VAMS -->|"manages"| ProcessRecord
    VAMS -->|"manages"| ServiceRecord
    VAMS -->|"uses"| VAMS_Core
    
    VAMS -->|"interacts with"| BroadcastSystem
    VAMS -->|"interacts with"| VAMS
    
    VAMS -->|"uses"| PackageCacheManager
    VAMS -->|"persists data via"| PackagePersistenceLayer
    
    VAMS -->|"uses"| VEnvironment
    VPMS -->|"uses"| VEnvironment
```

Sources: [com/lody/virtual/server/BinderProvider.java:33-129](), [com/lody/virtual/server/am/VActivityManagerService.java:77-98](), [com/lody/virtual/server/pm/VAppManagerService.java:41-53]()

### Service Registration and Discovery

VirtualXposed uses a service registry mechanism similar to Android's ServiceManager. The `BinderProvider` acts as the entry point, initializing and registering all services during startup.

```mermaid
sequenceDiagram
    participant Client as "Client Process"
    participant BinderProvider as "BinderProvider"
    participant ServiceCache as "ServiceCache"
    participant ServiceManagerNative as "ServiceManagerNative"
    participant VActivityManagerService as "VActivityManagerService"
    
    BinderProvider->>ServiceCache: addService("activity", VActivityManagerService)
    BinderProvider->>ServiceCache: addService("package", VPackageManagerService)
    BinderProvider->>ServiceCache: addService("app", VAppManagerService)
    
    Client->>ServiceManagerNative: getService("activity")
    ServiceManagerNative->>BinderProvider: call("@", null, null)
    BinderProvider-->>ServiceManagerNative: Return IServiceFetcher
    ServiceManagerNative->>BinderProvider: IServiceFetcher.getService("activity")
    BinderProvider->>ServiceCache: getService("activity")
    ServiceCache-->>BinderProvider: Return service IBinder
    BinderProvider-->>ServiceManagerNative: Return service IBinder
    ServiceManagerNative-->>Client: Return IBinder proxy
    Client->>Client: Convert to IActivityManager
```

Sources: [com/lody/virtual/server/BinderProvider.java:37-70](), [com/lody/virtual/client/ipc/ServiceManagerNative.java:36-87]()

## VActivityManagerService: Process and Activity Management

The `VActivityManagerService` is responsible for managing processes, activities, and services in the virtual environment. It maintains a record of running processes, activity stacks, and service connections.

### Process Management

```mermaid
graph TD
    subgraph "Process Management"
        startProcessIfNeedLocked["startProcessIfNeedLocked()"]
        performStartProcessLocked["performStartProcessLocked()"]
        queryFreeStubProcessLocked["queryFreeStubProcessLocked()"]
        attachClient["attachClient()"]
    end
    
    subgraph "Process Data Structures"
        mProcessNames["mProcessNames: ProcessMap<ProcessRecord>"]
        mPidsSelfLocked["mPidsSelfLocked: SparseArray<ProcessRecord>"]
        ProcessRecord["ProcessRecord"]
    end
    
    subgraph "Client-Side"
        ProviderCall["ProviderCall"]
        VClientImpl["VClientImpl"]
    end
    
    startProcessIfNeedLocked -->|"1. Find free stub process"| queryFreeStubProcessLocked
    queryFreeStubProcessLocked -->|"2. Return vpid"| startProcessIfNeedLocked
    startProcessIfNeedLocked -->|"3. Start process"| performStartProcessLocked
    performStartProcessLocked -->|"4. Create ProcessRecord"| ProcessRecord
    performStartProcessLocked -->|"5. Call stub provider"| ProviderCall
    ProviderCall -->|"6. Return client binder"| performStartProcessLocked
    performStartProcessLocked -->|"7. Attach client"| attachClient
    attachClient -->|"8. Store process record"| mProcessNames
    attachClient -->|"9. Store process record"| mPidsSelfLocked
```

Sources: [com/lody/virtual/server/am/VActivityManagerService.java:761-827](), [com/lody/virtual/server/am/VActivityManagerService.java:691-746]()

### Activity Management

The `ActivityStack` class is responsible for managing activity tasks and records. It keeps track of running activities, handles activity launches, and manages the activity back stack.

```mermaid
graph TD
    subgraph "Activity Stack"
        mMainStack["mMainStack: ActivityStack"]
        mHistory["mHistory: SparseArray<TaskRecord>"]
        TaskRecord["TaskRecord"]
        ActivityRecord["ActivityRecord"]
    end
    
    subgraph "Activity Operations"
        startActivity["startActivityLocked()"]
        startProcessIfNeedLocked["startProcessIfNeedLocked()"]
        realStartActivityLocked["realStartActivityLocked()"]
        onActivityCreated["onActivityCreated()"]
        onActivityResumed["onActivityResumed()"]
        onActivityDestroyed["onActivityDestroyed()"]
    end
    
    startActivity -->|"1. Start process if needed"| startProcessIfNeedLocked
    startActivity -->|"2. Start activity process"| startActivityProcess
    startActivity -->|"3. Start activity"| realStartActivityLocked
    realStartActivityLocked -->|"4. Invoke system ActivityManager"| SystemActivityManager["System ActivityManager"]
    
    onActivityCreated -->|"5. Create record"| ActivityRecord
    onActivityCreated -->|"6. Add to task"| TaskRecord
    TaskRecord -->|"contains"| ActivityRecord
    mHistory -->|"stores"| TaskRecord
    mMainStack -->|"manages"| mHistory
```

Sources: [com/lody/virtual/server/am/ActivityStack.java:42-57](), [com/lody/virtual/server/am/ActivityStack.java:267-402](), [com/lody/virtual/server/am/ActivityStack.java:578-594]()

## VAppManagerService: Package Management

The `VAppManagerService` handles app installation, uninstallation, and package management within the virtual environment. It maintains a database of installed apps and their settings.

### App Installation Process

```mermaid
sequenceDiagram
    participant Client
    participant VAppManagerService
    participant PackageParserEx
    participant PackageCacheManager
    participant VEnvironment
    participant BroadcastSystem
    
    Client->>VAppManagerService: installPackage(path, flags)
    VAppManagerService->>PackageParserEx: parsePackage(packageFile)
    PackageParserEx-->>VAppManagerService: VPackage
    
    VAppManagerService->>VEnvironment: getDataAppPackageDirectory()
    VEnvironment-->>VAppManagerService: appDir
    
    alt !dependSystem
        VAppManagerService->>VAppManagerService: Copy APK to appDir/base.apk
        VAppManagerService->>VAppManagerService: Copy native libraries
    end
    
    VAppManagerService->>VAppManagerService: Create PackageSetting
    VAppManagerService->>PackageParserEx: savePackageCache(pkg)
    VAppManagerService->>PackageCacheManager: put(pkg, ps)
    VAppManagerService->>VAppManagerService: mPersistenceLayer.save()
    VAppManagerService->>BroadcastSystem: startApp(pkg)
    VAppManagerService->>VAppManagerService: notifyAppInstalled(ps, -1)
    VAppManagerService-->>Client: InstallResult
```

Sources: [com/lody/virtual/server/pm/VAppManagerService.java:139-272]()

### Package Data Structure and Management

```mermaid
graph TD
    subgraph "Package Management"
        VAppManagerService["VAppManagerService"]
        PackageCacheManager["PackageCacheManager"]
        mPersistenceLayer["mPersistenceLayer: PackagePersistenceLayer"]
    end
    
    subgraph "Package Data"
        VPackage["VPackage"]
        PackageSetting["PackageSetting"]
        InstalledAppInfo["InstalledAppInfo"]
    end
    
    subgraph "File Structure"
        VEnvironment["VEnvironment"]
        DataAppDir["DataAppDir"]
        DataUserDir["DataUserDir"]
    end
    
    VAppManagerService -->|"manages"| PackageCacheManager
    VAppManagerService -->|"persists via"| mPersistenceLayer
    
    PackageCacheManager -->|"stores"| VPackage
    VPackage -->|"has extra"| PackageSetting
    PackageSetting -->|"provides"| InstalledAppInfo
    
    VAppManagerService -->|"uses"| VEnvironment
    VEnvironment -->|"provides"| DataAppDir
    VEnvironment -->|"provides"| DataUserDir
    
    VAppManagerService -->|"scanApps()"| VAppManagerService
    VAppManagerService -->|"installPackage()"| VAppManagerService
    VAppManagerService -->|"uninstallPackage()"| VAppManagerService
```

Sources: [com/lody/virtual/server/pm/VAppManagerService.java:45-51](), [com/lody/virtual/server/pm/VAppManagerService.java:67-78](), [com/lody/virtual/server/pm/VAppManagerService.java:437-465]()

## Service Management

`VActivityManagerService` also manages service lifecycle, including starting, binding, and stopping services.

```mermaid
graph TD
    subgraph "Service Management"
        startService["startService()"]
        bindService["bindService()"]
        unbindService["unbindService()"]
        stopService["stopService()"]
    end
    
    subgraph "Service Data"
        mHistory["mHistory: Set<ServiceRecord>"]
        ServiceRecord["ServiceRecord"]
        IntentBindRecord["ServiceRecord.IntentBindRecord"]
    end
    
    subgraph "Client Process"
        scheduleCreateService["scheduleCreateService()"]
        scheduleBindService["scheduleBindService()"]
        scheduleUnbindService["scheduleUnbindService()"]
        scheduleStopService["scheduleStopService()"]
    end
    
    startService -->|"1. Resolve service info"| resolveServiceInfo
    startService -->|"2. Start process if needed"| startProcessIfNeedLocked
    startService -->|"3. Find or create record"| ServiceRecord
    startService -->|"4. Schedule creation"| scheduleCreateService
    startService -->|"5. Add to history"| mHistory
    
    bindService -->|"1. Resolve service info"| resolveServiceInfo
    bindService -->|"2. Find or start service"| startServiceCommon
    bindService -->|"3. Schedule binding"| scheduleBindService
    bindService -->|"4. Add connection to record"| IntentBindRecord
    
    unbindService -->|"1. Find record"| findRecordLocked
    unbindService -->|"2. Remove connection"| IntentBindRecord
    unbindService -->|"3. Schedule unbinding"| scheduleUnbindService
    unbindService -->|"4. Maybe stop service"| scheduleStopService
    
    stopService -->|"1. Find record"| findRecordLocked
    stopService -->|"2. Stop service common"| stopServiceCommon
    stopServiceCommon -->|"3. Schedule unbind"| scheduleUnbindService
    stopServiceCommon -->|"4. Schedule stop"| scheduleStopService
    stopServiceCommon -->|"5. Remove from history"| mHistory
```

Sources: [com/lody/virtual/server/am/VActivityManagerService.java:308-356](), [com/lody/virtual/server/am/VActivityManagerService.java:417-458](), [com/lody/virtual/server/am/VActivityManagerService.java:462-494](), [com/lody/virtual/server/am/VActivityManagerService.java:358-372](), [com/lody/virtual/server/am/VActivityManagerService.java:387-415]()

## Broadcast System

The `BroadcastSystem` manages broadcasts within the virtual environment, handling both dynamic and static broadcast receivers.

```mermaid
graph TD
    subgraph "Broadcast System"
        BroadcastSystem["BroadcastSystem"]
        mReceivers["mReceivers: ArrayMap<String, List<BroadcastReceiver>>"]
        mBroadcastRecords["mBroadcastRecords: Map<IBinder, BroadcastRecord>"]
        StaticBroadcastReceiver["StaticBroadcastReceiver"]
    end
    
    subgraph "Operations"
        startApp["startApp(VPackage)"]
        stopApp["stopApp(String)"]
        broadcastSent["broadcastSent()"]
        broadcastFinish["broadcastFinish()"]
    end
    
    BroadcastSystem -->|"manages"| mReceivers
    BroadcastSystem -->|"tracks"| mBroadcastRecords
    
    startApp -->|"1. Register receivers"| mReceivers
    startApp -->|"2. Create receivers"| StaticBroadcastReceiver
    
    stopApp -->|"1. Finish pending broadcasts"| mBroadcastRecords
    stopApp -->|"2. Unregister receivers"| mReceivers
    
    broadcastSent -->|"1. Create record"| BroadcastRecord["BroadcastRecord"]
    broadcastSent -->|"2. Store record"| mBroadcastRecords
    broadcastSent -->|"3. Set timeout"| TimeoutHandler["TimeoutHandler"]
    
    broadcastFinish -->|"1. Remove record"| mBroadcastRecords
    broadcastFinish -->|"2. Cancel timeout"| TimeoutHandler
    broadcastFinish -->|"3. Finish result"| PendingResultData["PendingResultData"]
```

Sources: [com/lody/virtual/server/am/BroadcastSystem.java:42-64](), [com/lody/virtual/server/am/BroadcastSystem.java:129-175](), [com/lody/virtual/server/am/BroadcastSystem.java:177-196]()

## Virtual File System

The `VEnvironment` class provides a virtual file system for apps running in the virtual environment. It creates and manages directories for app data, packages, and system files.

```mermaid
graph TD
    subgraph "Virtual Environment"
        VEnvironment["VEnvironment"]
        ROOT["ROOT: /data/data/host.pkg/virtual"]
        DATA_DIRECTORY["DATA_DIRECTORY: /virtual/data"]
        USER_DIRECTORY["USER_DIRECTORY: /virtual/data/user"]
        DALVIK_CACHE_DIRECTORY["DALVIK_CACHE_DIRECTORY: /virtual/opt"]
    end
    
    subgraph "App Directories"
        getDataAppDirectory["getDataAppDirectory()"]
        getDataAppPackageDirectory["getDataAppPackageDirectory(pkg)"]
        getDataUserPackageDirectory["getDataUserPackageDirectory(userId, pkg)"]
        getAppLibDirectory["getAppLibDirectory(pkg)"]
    end
    
    subgraph "System Directories"
        getSystemSecureDirectory["getSystemSecureDirectory()"]
        getPackageListFile["getPackageListFile()"]
        getUidListFile["getUidListFile()"]
    end
    
    VEnvironment -->|"creates"| ROOT
    ROOT -->|"contains"| DATA_DIRECTORY
    DATA_DIRECTORY -->|"contains"| USER_DIRECTORY
    ROOT -->|"contains"| DALVIK_CACHE_DIRECTORY
    
    VEnvironment -->|"provides"| getDataAppDirectory
    getDataAppDirectory -->|"returns"| DataAppDir["/virtual/data/app"]
    
    VEnvironment -->|"provides"| getDataAppPackageDirectory
    getDataAppPackageDirectory -->|"returns"| DataAppPkgDir["/virtual/data/app/pkg"]
    
    VEnvironment -->|"provides"| getDataUserPackageDirectory
    getDataUserPackageDirectory -->|"returns"| DataUserPkgDir["/virtual/data/user/userId/pkg"]
    
    VEnvironment -->|"provides"| getSystemSecureDirectory
    getSystemSecureDirectory -->|"returns"| SystemDir["/virtual/data/app/system"]
```

Sources: [com/lody/virtual/os/VEnvironment.java:21-40](), [com/lody/virtual/os/VEnvironment.java:65-81](), [com/lody/virtual/os/VEnvironment.java:192-205]()

## Server Initialization

The server-side components are initialized during the startup of VirtualXposed through the `BinderProvider` content provider.

```mermaid
sequenceDiagram
    participant Android as "Android System"
    participant BinderProvider as "BinderProvider"
    participant VPMS as "VPackageManagerService"
    participant VAMS as "VActivityManagerService"
    participant VUMS as "VUserManagerService"
    participant VAMS as "VAppManagerService"
    participant BroadcastSystem as "BroadcastSystem"
    
    Android->>BinderProvider: onCreate()
    BinderProvider->>VPMS: systemReady()
    BinderProvider->>BinderProvider: addService(PACKAGE, VPMS)
    
    BinderProvider->>VAMS: systemReady(context)
    BinderProvider->>BinderProvider: addService(ACTIVITY, VAMS)
    
    BinderProvider->>BinderProvider: addService(USER, VUMS)
    
    BinderProvider->>VAMS: systemReady()
    BinderProvider->>BinderProvider: addService(APP, VAMS)
    
    BinderProvider->>BroadcastSystem: attach(VAMS, VAMS)
    
    BinderProvider->>VAMS: scanApps()
```

Sources: [com/lody/virtual/server/BinderProvider.java:37-64]()

## Service Communication

Communication between different components in VirtualXposed is achieved through AIDL-defined interfaces and Binder IPC.

```mermaid
graph TD
    subgraph "Client Side"
        VirtualCore["VirtualCore"]
        VActivityManager["VActivityManager"]
        ServiceManagerNative["ServiceManagerNative"]
    end
    
    subgraph "IPC Bridge"
        IActivityManager["IActivityManager.aidl"]
        IAppManager["IAppManager.aidl"]
        ProviderCall["ProviderCall"]
    end
    
    subgraph "Server Side"
        BinderProvider["BinderProvider"]
        ServiceCache["ServiceCache"]
        VActivityManagerService["VActivityManagerService"]
        VAppManagerService["VAppManagerService"]
    end
    
    VActivityManager -->|"calls via proxy"| IActivityManager
    IActivityManager -->|"routes to"| VActivityManagerService
    
    ServiceManagerNative -->|"get service"| ProviderCall
    ProviderCall -->|"call()"| BinderProvider
    BinderProvider -->|"getService()"| ServiceCache
    
    ServiceCache -->|"provides"| VActivityManagerService
    ServiceCache -->|"provides"| VAppManagerService
```

Sources: [com/lody/virtual/client/ipc/VActivityManager.java:41-66](), [com/lody/virtual/client/ipc/ServiceManagerNative.java:36-87](), [com/lody/virtual/server/BinderProvider.java:106-128]()

## Conclusion

The server-side implementation of VirtualXposed provides a comprehensive framework for virtualizing Android applications. By emulating Android's system services and managing virtual components, it creates an isolated environment where applications can run without affecting the host system. The key components work together to manage processes, activities, services, broadcasts, and file system access, providing a complete virtual Android environment.

The architecture follows a client-server model where server-side components run in the main VirtualXposed process, while client-side components operate within the virtual app processes. The server-side handles resource management, component lifecycles, and inter-component communication, enabling the seamless operation of virtual applications.

Sources: [com/lody/virtual/server/BinderProvider.java:33-129](), [com/lody/virtual/server/am/VActivityManagerService.java:77-98](), [com/lody/virtual/server/pm/VAppManagerService.java:41-53]()

---

# Page: Activity Management

# Activity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IActivityManager.aidl)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IJobScheduler.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IJobScheduler.aidl)
- [VirtualApp/lib/src/main/java/android/app/ActivityOptions.java](VirtualApp/lib/src/main/java/android/app/ActivityOptions.java)
- [VirtualApp/lib/src/main/java/android/app/ActivityThread.java](VirtualApp/lib/src/main/java/android/app/ActivityThread.java)
- [VirtualApp/lib/src/main/java/android/app/ClientTransactionHandler.java](VirtualApp/lib/src/main/java/android/app/ClientTransactionHandler.java)
- [VirtualApp/lib/src/main/java/android/app/LoadedApk.java](VirtualApp/lib/src/main/java/android/app/LoadedApk.java)
- [VirtualApp/lib/src/main/java/android/app/TransactionHandlerProxy.java](VirtualApp/lib/src/main/java/android/app/TransactionHandlerProxy.java)
- [VirtualApp/lib/src/main/java/android/app/servertransaction/ClientTransaction.java](VirtualApp/lib/src/main/java/android/app/servertransaction/ClientTransaction.java)
- [VirtualApp/lib/src/main/java/android/app/servertransaction/PendingTransactionActions.java](VirtualApp/lib/src/main/java/android/app/servertransaction/PendingTransactionActions.java)
- [VirtualApp/lib/src/main/java/android/app/servertransaction/TransactionExecutor.java](VirtualApp/lib/src/main/java/android/app/servertransaction/TransactionExecutor.java)
- [VirtualApp/lib/src/main/java/android/content/res/CompatibilityInfo.java](VirtualApp/lib/src/main/java/android/content/res/CompatibilityInfo.java)
- [VirtualApp/lib/src/main/java/android/view/DisplayAdjustments.java](VirtualApp/lib/src/main/java/android/view/DisplayAdjustments.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/VLog.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/VLog.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/BroadcastSystem.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java)

</details>



This page documents the activity management system in VirtualXposed, which is responsible for handling the lifecycle, stacking, and task organization of activities running within the virtual environment. For information about package management, see [Package Management](#4.2).

## Overview

VirtualXposed implements a custom activity management system that mirrors Android's native system to provide virtual application execution. This system manages virtual activity lifecycles, organizes activities into tasks, handles activity intents, and maintains proper activity stack behavior—all while ensuring applications run without requiring system modification or root access.

```mermaid
flowchart TB
    subgraph "Activity Management System"
        direction TB
        VAMS["VActivityManagerService"]
        AS["ActivityStack"]
        VAMS --> AS
        
        subgraph "Activity Records"
            TaskRecords["Task Records"]
            ActRecords["Activity Records"]
            TaskRecords --> ActRecords
        end
        
        VAMS --> TaskRecords
        AS --> TaskRecords
    end
    
    subgraph "Client Components"
        VAM["VActivityManager"]
        Client["Virtual App Process"]
        THP["TransactionHandlerProxy"]
        
        Client --> VAM
        Client --> THP
    end
    
    VAMS <-.-> VAM
    THP --> VAM
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:77-127](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:42-57](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java:41-59]()

## Core Components

### VActivityManagerService

`VActivityManagerService` is the central server-side component that manages the lifecycle of all activities running within the virtual environment. It acts as an implementation of the `IActivityManager.aidl` interface, providing APIs for:

- Starting activities and activity stacks
- Managing activity lifecycle events
- Tracking processes and tasks
- Handling activity tokens and results

```mermaid
classDiagram
    class VActivityManagerService {
        -ActivityStack mMainStack
        -ProcessMap<ProcessRecord> mProcessNames
        -SparseArray<ProcessRecord> mPidsSelfLocked
        -Set<ServiceRecord> mHistory
        -PendingIntents mPendingIntents
        +startActivity()
        +startActivities()
        +onActivityCreated()
        +onActivityResumed()
        +onActivityDestroyed()
        +getTaskInfo()
        +startProcessIfNeedLocked()
    }
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:79-127]()

### ActivityStack

The `ActivityStack` class directly manages the stacking of activities, handling tasks, and implementing the proper activity launch behaviors. It maintains:

- A mapping of task IDs to task records
- Task affinity handling
- Activity launch mode implementations
- Activity state transitions

```mermaid
classDiagram
    class ActivityStack {
        -SparseArray<TaskRecord> mHistory
        +startActivityLocked()
        +startActivitiesLocked()
        +onActivityCreated()
        +onActivityResumed()
        +onActivityDestroyed()
        +findTaskByAffinityLocked()
        +findTaskByIntentLocked()
        +findActivityByToken()
        +processDied()
    }
    
    class TaskRecord {
        +int taskId
        +int userId
        +String affinity
        +Intent taskRoot
        +List<ActivityRecord> activities
    }
    
    class ActivityRecord {
        +TaskRecord task
        +ComponentName component
        +ComponentName caller
        +IBinder token
        +ProcessRecord process
        +int launchMode
        +int flags
    }
    
    ActivityStack --> "0..*" TaskRecord : contains
    TaskRecord --> "0..*" ActivityRecord : contains
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:43-57](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:114-132]()

### VActivityManager

`VActivityManager` provides the client-side interface for virtual applications to interact with the activity management system. It:

- Communicates with `VActivityManagerService` through IPC
- Caches activity records for the current process
- Provides APIs for virtual applications to manage activities

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java:41-67]()

## Activity Launch Process

The activity launch process in VirtualXposed involves several steps and components to ensure proper virtual activity handling:

```mermaid
sequenceDiagram
    participant App as "Virtual App"
    participant VAM as "VActivityManager"
    participant VAMS as "VActivityManagerService"
    participant AS as "ActivityStack"
    participant THP as "TransactionHandlerProxy"
    
    App->>VAM: startActivity(intent, userId)
    VAM->>VAMS: startActivity(intent, info, resultTo, ...)
    VAMS->>AS: startActivityLocked(userId, intent, info, ...)
    
    AS->>AS: Check launch flags & modes
    AS->>AS: Determine reuse target
    
    alt Reuse existing task
        AS->>AS: Find existing task
        AS->>AS: Apply ClearTarget if needed
    else Create new task
        AS->>AS: startActivityInNewTaskLocked()
    end
    
    AS->>VAMS: startProcessIfNeedLocked()
    VAMS-->>AS: ProcessRecord
    
    AS->>AS: startActivityProcess()
    AS->>+THP: handleLaunchActivity()
    THP->>VAM: onActivityCreate()
    VAM->>VAMS: onActivityCreated()
    THP-->>-App: Activity started
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:268-402](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java:69-94](), [VirtualApp/lib/src/main/java/android/app/TransactionHandlerProxy.java:193-244]()

### Launch Mode Handling

VirtualXposed carefully implements Android's four launch modes:

| Launch Mode | Implementation |
|-------------|----------------|
| `standard` | Creates new activity instance each time |
| `singleTop` | Reuses existing instance if already at top of stack |
| `singleTask` | Clears activities above the target in its task |
| `singleInstance` | Creates a dedicated task and clears other activities |

The implementation can be found in `ActivityStack.startActivityLocked()` where it processes launch modes along with intent flags to determine the correct behavior:

```mermaid
flowchart TD
    Start([Start Activity]) --> CheckLaunchMode{Check Launch Mode}
    
    CheckLaunchMode -->|"standard"| Standard["Standard: Create new instance"]
    CheckLaunchMode -->|"singleTop"| SingleTop["SingleTop: Check if can reuse top"]
    CheckLaunchMode -->|"singleTask"| SingleTask["SingleTask: Clear activities above"]
    CheckLaunchMode -->|"singleInstance"| SingleInstance["SingleInstance: Dedicated task"]
    
    SingleTop --> CheckTop{Activity at top?}
    CheckTop -->|"Yes"| ReuseTop["Reuse top instance"]
    CheckTop -->|"No"| NewInstance["Create new instance"]
    
    Standard --> CheckFlags{Check Intent Flags}
    ReuseTop --> Done
    NewInstance --> Done
    SingleTask --> Done
    SingleInstance --> Done
    
    CheckFlags -->|"FLAG_ACTIVITY_NEW_TASK"| NewTask["Create in new/existing task"]
    CheckFlags -->|"FLAG_ACTIVITY_CLEAR_TOP"| ClearTop["Clear activities above"]
    CheckFlags -->|"FLAG_ACTIVITY_SINGLE_TOP"| StSingleTop["SingleTop behavior"]
    
    NewTask --> Done
    ClearTop --> Done
    StSingleTop --> Done
    
    Done([Complete])
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:268-341](), [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java:28-37]()

## Activity Lifecycle Management

VirtualXposed intercepts and manages the lifecycle of all virtual activities through a combination of client and server components:

```mermaid
sequenceDiagram
    participant Client as "Client Process"
    participant THP as "TransactionHandlerProxy"
    participant VAM as "VActivityManager"
    participant VAMS as "VActivityManagerService"
    participant AS as "ActivityStack"
    
    %% Create
    Note over Client,AS: Activity Creation
    Client->>THP: handleLaunchActivity()
    THP->>VAM: onActivityCreate()
    VAM->>VAMS: onActivityCreated()
    VAMS->>AS: onActivityCreated()
    AS->>AS: Add to task's activities
    
    %% Resume
    Note over Client,AS: Activity Resume
    Client->>THP: handleResumeActivity()
    THP->>VAM: onActivityResumed()
    VAM->>VAMS: onActivityResumed()
    VAMS->>AS: onActivityResumed()
    AS->>AS: Move to top of task
    
    %% Destroy
    Note over Client,AS: Activity Destruction
    Client->>THP: handleDestroyActivity()
    THP->>VAM: onActivityDestroy()
    VAM->>VAMS: onActivityDestroyed()
    VAMS->>AS: onActivityDestroyed()
    AS->>AS: Remove from task
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:578-621](), [VirtualApp/lib/src/main/java/android/app/TransactionHandlerProxy.java:197-243](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/VActivityManager.java:96-134]()

### Activity Creation

When a virtual activity is created:

1. The `TransactionHandlerProxy` intercepts the `handleLaunchActivity()` call
2. It extracts the `StubActivityRecord` from the intent
3. The activity token and information are sent to `VActivityManagerService` 
4. The `ActivityStack` creates an `ActivityRecord` and adds it to the appropriate `TaskRecord`

Sources: [VirtualApp/lib/src/main/java/android/app/TransactionHandlerProxy.java:197-243](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:184-189](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:578-593]()

### Activity Resuming and Pausing

Activity resuming is managed similarly:

1. `TransactionHandlerProxy` intercepts the resume call
2. The token is sent to `VActivityManagerService`
3. `ActivityStack` moves the activity to the top of its task

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:193-195](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:595-606]()

### Activity Destruction

When an activity is destroyed:

1. `onActivityDestroyed` is called with the activity token
2. The `ActivityRecord` is removed from its task
3. If the task is now empty, it may be removed from the task history

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:198-201](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:608-621]()

## Task Management

Tasks in VirtualXposed are represented by the `TaskRecord` class, which maintains:

- A unique task ID
- A task affinity string
- A root intent
- A list of activity records

The `ActivityStack` class contains several methods for managing tasks:

```mermaid
flowchart TD
    subgraph "Task Management"
        OptimizeTasks["optimizeTasksLocked()
        Remove obsolete tasks"]
        
        FindByAffinity["findTaskByAffinityLocked()
        Find task with matching affinity"]
        
        FindByIntent["findTaskByIntentLocked()
        Find task with matching root intent"]
        
        MarkTask["markTaskByClearTarget()
        Mark activities for removal"]
        
        FinishMarked["scheduleFinishMarkedActivityLocked()
        Finish marked activities"]
        
        StartInNew["startActivityInNewTaskLocked()
        Start activity in new task"]
    end
    
    OptimizeTasks --> FindByAffinity
    OptimizeTasks --> FindByIntent
    FindByAffinity --> MarkTask
    FindByIntent --> MarkTask
    MarkTask --> FinishMarked
    FinishMarked --> StartInNew
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:181-202](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:94-112](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:404-423]()

### Task Affinity

The task affinity determines which task an activity should be placed in. It is calculated based on:

1. The activity's explicitly declared `taskAffinity` attribute
2. The application's `taskAffinity` attribute (if the activity doesn't specify one)
3. Default to the package name if neither is specified
4. Special handling for `singleInstance` activities

This logic is implemented in the `ComponentUtils.getTaskAffinity()` method:

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/ComponentUtils.java:28-37]()

## Process Management

`VActivityManagerService` not only manages activities but also handles the processes in which they run:

```mermaid
flowchart TD
    subgraph "Process Management"
        direction LR
        StartProcess["startProcessIfNeedLocked()
        Start process if needed"]
        
        PerformStart["performStartProcessLocked()
        Create process record"]
        
        QueryFree["queryFreeStubProcessLocked()
        Find available stub process"]
        
        AttachClient["attachClient()
        Attach to client"]
        
        ProcessDied["processDied()
        Handle process death"]
    end
    
    StartProcess --> QueryFree
    QueryFree --> PerformStart
    PerformStart --> AttachClient
    AttachClient --> |"If failure"| ProcessDied
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:761-790](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:812-826](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:829-846]()

### Process-Activity Relationship

Each `ActivityRecord` is associated with a `ProcessRecord`, which represents the process in which the activity runs. When a process dies, all associated activities must be removed from the activity stack:

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/VActivityManagerService.java:219-230](), [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:623-644]()

## Key Implementation Details

### Activity Token Management

Each activity in the virtual environment is identified by an `IBinder` token that is used to reference the activity in various operations. These tokens are managed by:

1. Creating them when activities are created
2. Using them to identify activities in lifecycle events
3. Finding activities by token using `findActivityByToken()`

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:114-132]()

### Intent Redirection

When an activity is started within VirtualXposed, the intent is:

1. Redirected to a stub activity in the host app
2. Packaged with the original intent and activity information
3. Unpacked and executed in the virtual environment

This redirection is handled by `startActivityProcess()` in `ActivityStack`:

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/server/am/ActivityStack.java:559-576]()

### Protected Intents

VirtualXposed handles intent protection to ensure system broadcasts and other special intents are properly intercepted and redirected:

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/SpecialComponentList.java:62-190]()

## Conclusion

The Activity Management system in VirtualXposed provides a comprehensive implementation of Android's activity framework within a virtual environment. By maintaining its own activity stack, task records, and lifecycle management, it enables applications to run seamlessly within the virtual container without requiring system modifications or root access.

The careful handling of launch modes, task affinities, and activity flags ensures that applications behave the same way they would in a native Android environment, making VirtualXposed a powerful tool for running apps that require Xposed modules without modifying the underlying system.

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl)
- [VirtualApp/lib/src/main/java/android/content/pm/PackageParser.java](VirtualApp/lib/src/main/java/android/content/pm/PackageParser.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ComponentFixer.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ComponentFixer.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java](VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VPackageManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VPackageManagerService.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/installer/PackageInstallerSession.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/installer/PackageInstallerSession.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/installer/VPackageInstallerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/installer/VPackageInstallerService.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/parser/PackageParserEx.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/parser/PackageParserEx.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/parser/VPackage.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/parser/VPackage.java)
- [VirtualApp/lib/src/main/java/mirror/android/content/pm/PackageParser.java](VirtualApp/lib/src/main/java/mirror/android/content/pm/PackageParser.java)

</details>



Package Management in VirtualXposed is responsible for installing, uninstalling, and managing applications within the virtual environment. This subsystem forms the foundation for enabling users to run both normal apps and Xposed modules without requiring root access or system modifications.

## Package Management Architecture

The package management system in VirtualXposed consists of several interconnected components that work together to handle all aspects of package processing, from installation to querying and removal.

```mermaid
graph TD
    subgraph "Package Management Core"
        VAppManagerService["VAppManagerService"]
        VPackageManagerService["VPackageManagerService"]
        PackageCacheManager["PackageCacheManager"]
    end
    
    subgraph "Package Processing"
        PackageParserEx["PackageParserEx"]
        VPackage["VPackage"]
    end
    
    subgraph "Storage Management"
        VEnvironment["VEnvironment"]
        FileUtils["FileUtils"]
    end
    
    VAppManagerService -->|"installs/uninstalls"| PackageCacheManager
    VAppManagerService -->|"parses packages via"| PackageParserEx
    VPackageManagerService -->|"queries"| PackageCacheManager
    
    PackageParserEx -->|"creates"| VPackage
    PackageParserEx -->|"accesses storage via"| VEnvironment
    
    VAppManagerService -->|"uses"| FileUtils
    VAppManagerService -->|"stores in"| VEnvironment
    
    PackageCacheManager -->|"stores"| VPackage
```

Sources: [VAppManagerService.java:41-626](), [PackageParserEx.java:46-573](), [VEnvironment.java:20-214]()

## Installation Process

When a user installs an application in VirtualXposed, the following process takes place:

```mermaid
sequenceDiagram
    participant User
    participant VAppMgrService as "VAppManagerService"
    participant Parser as "PackageParserEx"
    participant VEnv as "VEnvironment"
    participant FileOps as "FileUtils"
    participant CacheMgr as "PackageCacheManager"
    
    User->>VAppMgrService: installPackage(path, flags)
    VAppMgrService->>Parser: parsePackage(packageFile)
    Parser-->>VAppMgrService: VPackage object
    
    VAppMgrService->>VEnv: getDataAppPackageDirectory(packageName)
    VEnv-->>VAppMgrService: appDir
    
    VAppMgrService->>FileOps: copyFile(sourceApk, privatePackageFile)
    Note over VAppMgrService: Copy splits if present
    
    VAppMgrService->>FileOps: copyNativeBinaries(apkFile, libDir)
    VAppMgrService->>FileOps: chmod(packageFile, 755)
    
    VAppMgrService->>Parser: savePackageCache(pkg)
    VAppMgrService->>CacheMgr: put(pkg, setting)
    
    VAppMgrService->>VAppMgrService: notifyAppInstalled(ps, -1)
    VAppMgrService-->>User: InstallResult
```

Sources: [VAppManagerService.java:140-271](), [PackageParserEx.java:55-78](), [FileUtils.java:203-239]()

### Key Installation Steps:

1. **Parse Package**: The APK file is parsed to extract metadata including activities, services, permissions, and other components.
2. **Prepare Directories**: Create directories for the application in the virtual environment.
3. **Copy Files**: Copy the APK file to VirtualXposed's private storage.
4. **Extract Libraries**: Native libraries are extracted to the lib directory if present.
5. **Set Permissions**: Set appropriate file permissions for security.
6. **Save Cache**: Package information is saved to cache for faster access later.
7. **Notify Observers**: Registered package observers are notified about the installation.

### Installation Flags

VAppManagerService supports various installation strategies through flags:

| Flag | Description |
|------|-------------|
| `COMPARE_VERSION` | Only install if new version is higher |
| `IGNORE_NEW_VERSION` | Skip installation if package already exists |
| `UPDATE_IF_EXIST` | Always update if package exists |
| `TERMINATE_IF_EXIST` | Fail if package already exists |
| `DEPEND_SYSTEM_IF_EXIST` | Use host system's package if available |

Sources: [VAppManagerService.java:305-317]()

## Package Storage Structure

VirtualXposed organizes application files in a structured directory hierarchy:

```mermaid
graph TD
    root["VirtualXposed Root Directory"]
    data["data/"]
    app["app/"]
    user["user/"]
    opt["opt/"]
    
    root --> data
    data --> app
    data --> user
    root --> opt
    
    app --> pkgDirs["Package Directories (per app)"]
    pkgDirs --> baseApk["base.apk"]
    pkgDirs --> splits["Split APKs (if any)"]
    pkgDirs --> libDir["lib/"]
    pkgDirs --> packageIni["package.ini"]
    pkgDirs --> signatureIni["signature.ini"]
    
    user --> userIds["User ID Directories"]
    userIds --> userPkgs["User-specific Package Data"]
    
    opt --> dalvikCache["Dalvik Cache (DEX files)"]
```

Sources: [VEnvironment.java:20-40](), [VEnvironment.java:66-152]()

Important storage locations include:

1. **Base APK Storage**: `data/app/{packageName}/base.apk`
2. **Native Libraries**: `data/app/{packageName}/lib/`
3. **Package Cache**: `data/app/{packageName}/package.ini`
4. **Signature Information**: `data/app/{packageName}/signature.ini`
5. **User Data**: `data/user/{userId}/{packageName}/`
6. **Dalvik Cache**: `opt/` directory for optimized DEX files

## Package Parsing

When installing an application, VirtualXposed uses `PackageParserEx` to analyze the APK and extract metadata:

```mermaid
graph TD
    parse["parsePackage()"]
    buildSig["buildSignature()"]
    buildCache["buildPackageCache()"]
    
    parse -->|"extracts metadata"| buildSig
    parse -->|"creates"| buildCache
    buildCache -->|"constructs"| vpackage["VPackage object"]
    
    vpackage --> activities["Activities"]
    vpackage --> services["Services"]
    vpackage --> receivers["Receivers"]
    vpackage --> providers["Providers"]
    vpackage --> permissions["Permissions"]
    vpackage --> instrumentation["Instrumentation"]
    vpackage --> meta["App Metadata"]
```

Sources: [PackageParserEx.java:55-78](), [PackageParserEx.java:171-249]()

The parsing process extracts:
- Activity components
- Service components
- Broadcast receivers
- Content providers
- Permission declarations
- Application metadata
- Package signatures
- Resource configurations

## Package Cache Management

VirtualXposed maintains a cache of installed packages for efficient access:

```mermaid
graph TD
    saveCache["savePackageCache()"]
    readCache["readPackageCache()"]
    
    saveCache -->|"writes"| packageIni["package.ini file"]
    saveCache -->|"writes"| signatureFile["signature.ini file"]
    
    readCache -->|"reads"| packageIni
    readCache -->|"reads"| signatureFile
    
    packageIni -->|"contains"| components["Component Data"]
    signatureFile -->|"contains"| signatures["Package Signatures"]
    
    components --> PackageCacheManager["PACKAGE_CACHE Map"]
    signatures --> PackageCacheManager
```

Sources: [PackageParserEx.java:90-169]()

The cache system:
1. Serializes `VPackage` objects to Parcel data
2. Writes the data to cache files (`package.ini` and `signature.ini`)
3. Reads and deserializes the data on demand
4. Maintains an in-memory cache (`PACKAGE_CACHE`) for quick lookups

## Package Queries and Information

VirtualXposed provides APIs to query installed packages and retrieve information:

### Query Methods

| Method | Description |
|--------|-------------|
| `getInstalledApps()` | Get all installed applications |
| `getInstalledAppsAsUser()` | Get applications installed for a specific user |
| `getInstalledAppInfo()` | Get detailed information about a specific package |
| `isAppInstalled()` | Check if a package is installed |
| `isAppInstalledAsUser()` | Check if a package is installed for a specific user |
| `getPackageInstalledUsers()` | Get all users that have a package installed |

Sources: [VAppManagerService.java:437-482](), [VAppManagerService.java:421-434]()

## Package Uninstallation

When uninstalling a package, VirtualXposed performs the following operations:

```mermaid
sequenceDiagram
    participant User
    participant VAppMgrService as "VAppManagerService"
    participant BroadcastSystem
    participant ActivityMgr as "VActivityManagerService"
    participant FileOps as "FileUtils"
    participant CacheMgr as "PackageCacheManager"
    
    User->>VAppMgrService: uninstallPackage(packageName)
    VAppMgrService->>VAppMgrService: uninstallPackageFully(ps)
    VAppMgrService->>BroadcastSystem: stopApp(packageName)
    VAppMgrService->>ActivityMgr: killAppByPkg(packageName, USER_ALL)
    
    VAppMgrService->>FileOps: deleteDir(getDataAppPackageDirectory(packageName))
    VAppMgrService->>FileOps: deleteDir(getUserDataDirectories(packageName))
    
    VAppMgrService->>CacheMgr: remove(packageName)
    VAppMgrService->>VAppMgrService: notifyAppUninstalled(ps, -1)
    VAppMgrService-->>User: true/false
```

Sources: [VAppManagerService.java:321-329](), [VAppManagerService.java:400-418]()

### Uninstallation Steps:
1. Stop any running processes of the application
2. Kill the application if it's running
3. Delete the package's APK and library files
4. Remove user data for all users
5. Remove the package from the cache
6. Notify observers about the uninstallation

## Multi-User Support

VirtualXposed supports multiple virtual users, each with their own set of installed applications:

```mermaid
graph TD
    multiUser["Multi-user Package Management"]
    
    multiUser --> installUser["installPackageAsUser()"]
    multiUser --> uninstallUser["uninstallPackageAsUser()"]
    multiUser --> clearUser["clearPackageAsUser()"]
    multiUser --> queryUser["isAppInstalledAsUser()"]
    
    installUser -->|"modifies"| packageSetting["PackageSetting"]
    uninstallUser -->|"modifies"| packageSetting
    clearUser -->|"modifies"| packageSetting
    queryUser -->|"reads"| packageSetting
    
    packageSetting -->|"contains"| userStates["User States (per user ID)"]
    userStates -->|"tracks"| installed["installed flag"]
    userStates -->|"tracks"| hidden["hidden flag"]
    userStates -->|"tracks"| launched["launched flag"]
```

Sources: [VAppManagerService.java:276-289](), [VAppManagerService.java:374-398](), [VAppManagerService.java:597-607]()

Each user has separate:
- Installation status for each package
- User data directories
- Application launch history
- Visibility settings (hidden/shown apps)

## Integration with System Services

The package management system integrates with other core VirtualXposed services:

```mermaid
graph TD
    VAppManagerService -->|"registers with"| BinderProvider["BinderProvider"]
    VPackageManagerService -->|"registers with"| BinderProvider
    
    BinderProvider -->|"exposes"| ServiceManagerNative["ServiceManagerNative"]
    
    ServiceManagerNative -->|"provides access via"| APP["APP service name"]
    ServiceManagerNative -->|"provides access via"| PACKAGE["PACKAGE service name"]
    
    Client["Client Components"] -->|"access through"| ServiceManagerNative
```

Sources: [BinderProvider.java:33-64](), [ServiceManagerNative.java:17-112]()

The package management services are accessible to other components through a service registry system that allows:
1. Service lookup by name
2. Remote process access through IPC
3. Lifecycle management of services

## Conclusion

The Package Management subsystem in VirtualXposed provides a comprehensive solution for installing, managing, and uninstalling applications within a virtual environment. Through a well-structured architecture with clearly defined responsibilities, it enables the core functionality that makes VirtualXposed useful as a non-root Xposed module platform.

The system handles everything from parsing APKs to managing user-specific application data, ensuring secure and isolated operation of third-party applications and Xposed modules.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/java/io/virtualapp/delegate/MyTaskDescDelegate.java](VirtualApp/app/src/main/java/io/virtualapp/delegate/MyTaskDescDelegate.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java](VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java)
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java](VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java)
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java](VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java)
- [VirtualApp/app/src/main/res/layout/activity_splash.xml](VirtualApp/app/src/main/res/layout/activity_splash.xml)
- [VirtualApp/app/src/main/res/values-es/strings.xml](VirtualApp/app/src/main/res/values-es/strings.xml)
- [VirtualApp/app/src/main/res/values-fr/strings.xml](VirtualApp/app/src/main/res/values-fr/strings.xml)
- [VirtualApp/app/src/main/res/values-pt-rBR/strings.xml](VirtualApp/app/src/main/res/values-pt-rBR/strings.xml)
- [VirtualApp/app/src/main/res/values-ru/strings.xml](VirtualApp/app/src/main/res/values-ru/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml](VirtualApp/app/src/main/res/values-zh-rCN/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rTW/strings.xml](VirtualApp/app/src/main/res/values-zh-rTW/strings.xml)
- [VirtualApp/app/src/main/res/values/strings.xml](VirtualApp/app/src/main/res/values/strings.xml)
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml](VirtualApp/app/src/main/res/xml/settings_preferences.xml)

</details>



The User Interface (UI) system of VirtualXposed serves as the primary means for users to interact with the virtual environment. This document covers the structure and functionality of the UI components that facilitate managing virtual applications and Xposed modules.

For information about the underlying virtualization system, see [Core Virtualization System](#2.1). For details on Xposed integration, see [Xposed Integration](#2.2).

## Overview

VirtualXposed's UI consists of several interconnected components that provide a complete management interface for the virtual app environment:

```mermaid
graph TD
    subgraph "Main UI Components"
        HomeScreen["Home Screen"]
        AppInstallation["App Installation Interface"]
        Settings["Settings Interface"]
        TaskManager["Task Manager"]
        AppManager["App Manager"]
    end
    
    SplashScreen["Splash Screen"] --> HomeScreen
    HomeScreen --> AppInstallation
    HomeScreen --> Settings
    HomeScreen --> AppLaunch["App Launch"]
    
    Settings --> TaskManager
    Settings --> AppManager
    Settings --> ModuleManager["Xposed Module Manager"]
    Settings --> AdvancedConfig["Advanced Configuration"]
    
    AppLaunch --> LoadingScreen["Loading Screen"]
    LoadingScreen --> VirtualApp["Virtual Application"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:1-188]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:30-340]()

## Splash Screen

The splash screen appears when VirtualXposed starts and initializes the virtualization engine.

```mermaid
sequenceDiagram
    participant User
    participant SplashActivity
    participant VirtualCore
    participant NewHomeActivity

    User->>SplashActivity: Launch application
    SplashActivity->>VirtualCore: isEngineLaunched()
    alt Engine not launched
        SplashActivity->>VirtualCore: waitForEngine()
    end
    Note over SplashActivity,VirtualCore: Engine initialization occurs here
    SplashActivity->>NewHomeActivity: goHome()
    SplashActivity->>SplashActivity: finish()
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java:17-45]()
- [VirtualApp/app/src/main/res/layout/activity_splash.xml:1-22]()

The splash screen has a minimalist design with just the application name displayed at the bottom. The `SplashActivity` implements a deferred action pattern with `VUiKit.defer()` to wait for the engine to launch before proceeding to the home screen.

## Home Screen

The home screen displays installed virtual applications and provides the main navigation interface.

```mermaid
graph TD
    subgraph "Home Screen Components"
        AppGrid["App Grid"]
        SettingsButton["Settings Button"]
        MenuButton["Menu Button"]
        AddAppButton["Add App Button"]
    end
    
    AppGrid --> AppIcon["App Icons"]
    AppIcon --> AppContextMenu["Long-press Context Menu"]
    
    AppContextMenu --> DeleteApp["Delete App"]
    AppContextMenu --> ClearData["Clear App Data"]
    AppContextMenu --> ForceStop["Force Stop"]
    AppContextMenu --> CreateShortcut["Create Shortcut"]
    
    MenuButton --> VirtualLocation["Virtual Location"]
    MenuButton --> About["About"]
    MenuButton --> Reboot["Reboot VirtualXposed"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:6-10]()
- [VirtualApp/app/src/main/res/values/strings.xml:69-75]()

The home screen uses the `PackageAppData` model to present installed applications. When a user taps on an app icon, the app launch process begins through the `LoadingActivity`, which prepares the virtual environment before starting the application.

## App Data Models

VirtualXposed uses specific data models to represent applications in the UI:

```mermaid
classDiagram
    class AppData {
        <<interface>>
        +isInstalling() boolean
        +isLoading() boolean
        +isFirstOpen() boolean
        +getIcon() Drawable
        +getName() String
        +canReorder() boolean
        +canLaunch() boolean
        +canDelete() boolean
        +canCreateShortcut() boolean
    }
    
    class PackageAppData {
        +String packageName
        +String name
        +Drawable icon
        +boolean isFirstOpen
        +boolean isLoading
        +boolean isInstalling
        +loadData(Context, ApplicationInfo)
    }
    
    class MultiplePackageAppData {
        +InstalledAppInfo appInfo
        +int userId
        +boolean isFirstOpen
        +boolean isInstalling
        +boolean isLoading
        +Drawable icon
        +String name
    }
    
    AppData <|.. PackageAppData : implements
    AppData <|.. MultiplePackageAppData : implements
    
    class PackageAppDataStorage {
        -Map<String, PackageAppData> packageDataMap
        +acquire(String packageName)
        +acquire(ApplicationInfo appInfo)
        -loadAppData(String packageName)
        -loadAppData(ApplicationInfo appInfo)
    }
    
    PackageAppDataStorage --> PackageAppData : manages
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java:1-28]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java:1-94]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java:1-79]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java:1-84]()

These models handle the presentation layer for apps in the VirtualXposed UI:

- `AppData`: Interface defining common properties and behaviors for app data
- `PackageAppData`: Implementation for regular app packages
- `MultiplePackageAppData`: Implementation for apps that can have multiple instances across users
- `PackageAppDataStorage`: Caches loaded app data to improve UI performance

## App Installation Interface

The app installation interface allows users to add applications to the virtual environment.

```mermaid
sequenceDiagram
    participant User
    participant ListAppActivity
    participant VAppManagerService
    participant VPackageManagerService
    
    User->>ListAppActivity: Select app to install
    ListAppActivity->>ListAppActivity: Show loading dialog
    ListAppActivity->>VAppManagerService: installPackage(apkPath, flags)
    VAppManagerService->>VPackageManagerService: parsePackage(apkFile)
    VPackageManagerService-->>VAppManagerService: Return VPackage
    VAppManagerService->>VAppManagerService: Install package data
    VAppManagerService-->>ListAppActivity: Return result
    ListAppActivity->>User: Show completion status
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:7]()
- [VirtualApp/app/src/main/res/values/strings.xml:30-34]()
- [VirtualApp/app/src/main/res/values/strings.xml:75-78]()

The app installation process provides user feedback through progress indicators and status messages. The UI shows:

- Package parsing status (`add_app_loading_tips`)
- Installation progress (`add_app_installing_tips`)
- Installation completion (`add_app_loading_complete`)
- Special instructions for Xposed modules (`install_success_tips`)

## Settings Interface

The settings interface provides comprehensive configuration options for VirtualXposed.

| Category | Purpose | Key Settings |
|----------|---------|-------------|
| App Management | Add and manage apps | Add App, Module Management |
| System Settings | Configure system behavior | Task Manager, App Manager |
| Advanced Options | Fine-tune VirtualXposed | Xposed toggle, Notification settings |
| Support | Get help and support | FAQ, About, Donate |

```mermaid
graph TD
    SettingsActivity["SettingsActivity"] --> PreferenceScreen["PreferenceScreen"]
    
    PreferenceScreen --> AddApp["Add App\n(settings_add_app)"]
    PreferenceScreen --> ModuleManage["Module Management\n(settings_module_manage)"]
    PreferenceScreen --> PluginRecommend["Recommended Plugins\n(settings_plugin_recommend)"]
    
    PreferenceScreen --> AdvancedSettings["Advanced Settings\n(settings_advance)"]
    AdvancedSettings --> InstallGMS["Install Google Services\n(advance_settings_install_gms)"]
    AdvancedSettings --> FileManage["File Management\n(settings_file_manage)"]
    AdvancedSettings --> DisableXposed["Disable Xposed\n(advance_settings_disable_xposed)"]
    AdvancedSettings --> DisableNotification["Disable Notification\n(advance_settings_disable_resident_notification)"]
    AdvancedSettings --> HideSettings["Hide Settings Button\n(advance_settings_hide_settings)"]
    AdvancedSettings --> AllowFakeSignature["Allow Fake Signatures\n(advance_settings_allow_fake_signature)"]
    AdvancedSettings --> DisableInstaller["Disable Installer\n(advance_settings_disable_installer)"]
    AdvancedSettings --> EnableLauncher["Enable Launcher\n(advance_settings_enable_launcher)"]
    AdvancedSettings --> DirectlyBack["Direct Back Navigation\n(advance_settings_directly_back)"]
    
    PreferenceScreen --> PermissionManage["Permission Management\n(settings_permission_manage)"]
    PreferenceScreen --> AppManage["App Management\n(settings_app_manage)"]
    PreferenceScreen --> TaskManage["Task Management\n(settings_task_manage)"]
    PreferenceScreen --> Donate["Donate\n(settings_donate)"]
    PreferenceScreen --> FAQ["FAQ\n(settings_faq)"]
    PreferenceScreen --> About["About\n(settings_about)"]
    PreferenceScreen --> Reboot["Reboot VirtualXposed\n(settings_reboot)"]
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:33-307]()
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml:1-124]()

The settings are implemented through Android's preference framework. The `SettingsActivity` uses a `PreferenceFragment` to display and handle the preferences defined in `settings_preferences.xml`. 

Each preference has a corresponding key defined as a constant in `SettingsActivity`, such as `ADD_APP_KEY`, `MODULE_MANAGE_KEY`, etc. When a preference is clicked, the `onPreferenceClickListener` handles the action, such as starting a new activity or showing a dialog.

The advanced settings section contains specialized options like:

- Toggling Xposed functionality
- Managing Google services
- Configuring launcher behavior
- Controlling notification visibility
- File system permissions

## Task Management

The task manager allows users to view and kill running virtual applications.

```mermaid
graph TD
    TaskManageActivity["TaskManageActivity"] --> TaskList["Running Task List"]
    TaskList --> TaskItem["Task Item"]
    TaskItem --> KillProcess["Kill Process Button"]
    KillProcess --> VActivityManager["VActivityManager.killAppByPkg()"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:82]()
- [VirtualApp/app/src/main/res/values/strings.xml:86]()

The task manager displays a list of running virtual applications and provides a button to force stop each app. When the user clicks the "Kill Process" button, the app calls `VActivityManager.killAppByPkg()` to terminate the virtual application.

## App Management

The app manager provides functionality to manage installed virtual applications.

```mermaid
graph TD
    AppManageActivity["AppManageActivity"] --> AppList["Installed App List"]
    AppList --> AppItem["App Item"]
    
    AppItem --> Uninstall["Uninstall\n(app_manage_uninstall)"]
    AppItem --> Repair["Repair\n(app_manage_repair)"]
    AppItem --> RedirectStorage["Storage Redirection\n(app_manage_redirect_on/off)"]
    
    Uninstall --> VirtualCore["VirtualCore.uninstallPackage()"]
    Repair --> VirtualCore["VirtualCore.repairPackage()"]
    RedirectStorage --> IORedirection["IO Redirection System"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:81]()
- [VirtualApp/app/src/main/res/values/strings.xml:83-85]()
- [VirtualApp/app/src/main/res/values/strings.xml:102-106]()

The app manager provides several management functions:

1. **Uninstall**: Remove an app from the virtual environment
2. **Repair**: Attempt to fix issues with a virtual app installation
3. **Storage Redirection**: Toggle redirection of storage access for an app

The storage redirection feature is particularly important as it determines whether the app accesses the real device storage or virtual storage. When enabled, the app is restricted to the virtual SD card to prevent it from creating unwanted directories on the real device.

## UI Navigation Flow

The complete navigation flow between UI components:

```mermaid
graph TD
    SplashActivity["SplashActivity"] --> HomeActivity["Home Activity"]
    
    HomeActivity --> ListAppActivity["App Installation"]
    HomeActivity --> SettingsActivity["Settings"]
    HomeActivity --> LoadingActivity["Loading Screen"]
    
    SettingsActivity --> ListAppActivity
    SettingsActivity --> TaskManageActivity["Task Manager"]
    SettingsActivity --> AppManageActivity["App Manager"]
    SettingsActivity --> AboutActivity["About"]
    SettingsActivity --> XposedInstallerActivity["Xposed Installer"]
    
    LoadingActivity --> VirtualApp["Virtual Application"]
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java:17-45]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:57-339]()

The UI navigation begins at the `SplashActivity`, which then leads to the `HomeActivity`. From there, users can navigate to various management interfaces or launch virtual applications. The `SettingsActivity` serves as a hub for accessing different management interfaces like the task manager, app manager, and module manager.

## Conclusion

The User Interface system of VirtualXposed provides a comprehensive set of tools for managing virtual applications and Xposed modules. It follows Android design patterns and leverages the preference framework for settings, while using custom components for app management and launching.

The data models that represent applications in the UI are well-structured and support caching for performance. The UI provides clear feedback during operations like app installation and offers detailed configuration options through the settings interface.

For more detailed information about specific UI components, see:
- [Home Screen and App Launcher](#5.1)
- [App Installation Interface](#5.2)
- [Settings and Configuration](#5.3)

---

# Page: Home Screen and App Launcher

# Home Screen and App Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/java/io/virtualapp/delegate/MyTaskDescDelegate.java](VirtualApp/app/src/main/java/io/virtualapp/delegate/MyTaskDescDelegate.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java](VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java](VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java)
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java](VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java)
- [VirtualApp/app/src/main/res/layout/activity_loading.xml](VirtualApp/app/src/main/res/layout/activity_loading.xml)
- [VirtualApp/app/src/main/res/layout/activity_splash.xml](VirtualApp/app/src/main/res/layout/activity_splash.xml)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/client/IVClient.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/client/IVClient.aidl)

</details>



This document describes the home screen interface and app launching mechanism in VirtualXposed. It covers how virtual applications are displayed to users and the process of launching these apps in the virtual environment. For information about installing applications into the virtual environment, see [App Installation Interface](#5.2).

## Overview

The Home Screen and App Launcher component provides the main user interface for interacting with virtualized applications in VirtualXposed. It displays installed virtual apps, handles app launching, and manages the transition from the VirtualXposed environment to the virtualized app environment.

### App Launch Flow Diagram

```mermaid
sequenceDiagram
    participant "User" as User
    participant "HomeActivity" as HomeActivity
    participant "LoadingActivity" as LoadingActivity
    participant "VirtualCore" as VirtualCore
    participant "VActivityManager" as VActivityManager
    participant "PackageAppDataStorage" as PackageAppDataStorage
    
    User->>HomeActivity: Click app icon
    HomeActivity->>LoadingActivity: launch(packageName, userId)
    LoadingActivity->>VirtualCore: getLaunchIntent(packageName, userId)
    VirtualCore-->>LoadingActivity: Return launch intent
    LoadingActivity->>PackageAppDataStorage: acquire(packageName)
    PackageAppDataStorage-->>LoadingActivity: Return PackageAppData
    LoadingActivity->>LoadingActivity: Display loading screen with app icon/name
    LoadingActivity->>LoadingActivity: Check runtime permissions
    LoadingActivity->>VActivityManager: startActivity(intent, userId)
    VActivityManager-->>LoadingActivity: App launch result
    LoadingActivity->>User: Finish loading, show virtualized app
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:60-73](), [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:219-227]()

## Key Components

### LoadingActivity

`LoadingActivity` serves as the bridge between the VirtualXposed home screen and virtualized applications. It handles:

1. Retrieving app metadata (icon, name) from `PackageAppDataStorage`
2. Displaying a transition screen with loading animation while the app initializes
3. Permission handling for apps targeting pre-Android M SDKs
4. Launching the virtual app process through `VActivityManager`

#### Launch Method

The static `launch()` method is the entry point for starting virtualized applications:

```mermaid
flowchart TD
    A["launch(context, packageName, userId)"] --> B{"Get launch intent from VirtualCore"}
    B -->|"Intent found"| C["Create LoadingActivity intent"]
    B -->|"No intent"| D["Return false"]
    C --> E["Add app info to intent"]
    E --> F["Start LoadingActivity"]
    F --> G["Return true"]
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:60-73]()

### App Data Models

The home screen uses several data models to represent virtual applications:

1. `AppData`: Interface defining properties of launchable items
2. `PackageAppData`: Implementation for virtual applications
3. `MultiplePackageAppData`: Implementation for apps with multiple user profiles

```mermaid
classDiagram
    AppData <|-- PackageAppData
    AppData <|-- MultiplePackageAppData
    
    class AppData {
        <<interface>>
        +isInstalling()
        +isLoading()
        +isFirstOpen()
        +getIcon()
        +getName()
        +canReorder()
        +canLaunch()
        +canDelete()
        +canCreateShortcut()
    }
    
    class PackageAppData {
        +String packageName
        +String name
        +Drawable icon
        +boolean fastOpen
        +boolean isFirstOpen
        +boolean isLoading
        +boolean isInstalling
        +PackageAppData(Context, InstalledAppInfo)
        +PackageAppData(Context, ApplicationInfo)
    }
    
    class MultiplePackageAppData {
        +InstalledAppInfo appInfo
        +int userId
        +boolean isFirstOpen
        +boolean isInstalling
        +boolean isLoading
        +MultiplePackageAppData(PackageAppData, int)
    }
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java:9-28](), [VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java:13-94](), [VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java:12-79]()

### PackageAppDataStorage

`PackageAppDataStorage` manages a cache of `PackageAppData` objects to improve performance when displaying and launching apps:

```mermaid
flowchart TD
    A["acquire(packageName)"] --> B{"Check packageDataMap cache"}
    B -->|"Data found"| C["Return cached data"]
    B -->|"Not found"| D["loadAppData(packageName)"]
    D --> E["Get InstalledAppInfo from VirtualCore"]
    E --> F["Create new PackageAppData"]
    F --> G["Add to packageDataMap cache"]
    G --> H["Return new data"]
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java:30-39](), [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java:47-57]()

## Loading Screen UI

The loading screen appears when launching a virtual app, showing:

1. The app's icon
2. A text label indicating which app is being opened
3. A custom loading animation (`EatBeansView`)

The UI is intentionally minimalistic, showing just enough information to let the user know that their app is launching, while the complex virtualization operations happen in the background.

| UI Element | Description | XML Reference |
|------------|-------------|---------------|
| EatBeansView | Custom loading animation | R.id.loading_anim |
| ImageView | App icon | R.id.app_icon |
| TextView | "Opening [App Name]..." | R.id.app_name |

Sources: [VirtualApp/app/src/main/res/layout/activity_loading.xml:1-43](), [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:92-95]()

## Permission Handling

For apps targeting Android M (API 23) and above, runtime permissions are handled by the Android system. However, for apps targeting earlier API levels, `LoadingActivity` implements special handling:

1. Checks if the app requires dangerous permissions
2. Requests those permissions from the user if needed
3. Shows dialogs explaining why permissions are necessary
4. Proceeds with app launch after permissions are granted

```mermaid
flowchart TD
    A["checkAndLaunch(intent, userId)"] --> B{"Check API level"}
    B -->|"Below Android M"| C["Launch directly"]
    B -->|"Android M+"| D{"Check targetSdkVersion"}
    D -->|">=23"| C
    D -->|"<23"| E["Get requested permissions"]
    E --> F{"Any dangerous permissions?"}
    F -->|"No"| C
    F -->|"Yes"| G{"All granted?"}
    G -->|"Yes"| C
    G -->|"No"| H["Show permission dialog"]
    H --> I["Request permissions"]
    I --> J["onRequestPermissionsResult"]
    J -->|"All granted"| C
    J -->|"Some denied"| K["Show warning dialog"]
    K --> C
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:130-204](), [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:229-276]()

## Launch Process

The actual app launch proceeds in these steps:

1. `LoadingActivity` is started through the `launch()` method
2. App data is retrieved from `PackageAppDataStorage`
3. Loading UI is displayed
4. Permission checks are performed
5. A possible delay is added to ensure the loading animation is visible
6. The app is launched through `VActivityManager.get().startActivity()`
7. `LoadingActivity` finishes when the app is successfully opened

This process is optimized to handle various edge cases, including:
- Apps already running in the background
- Permission requirements
- Launch failures

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:60-73](), [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:207-227](), [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:278-297]()

## Splash Screen and Initial App Flow

When VirtualXposed itself is launched, it shows a splash screen through `SplashActivity`, which:

1. Initializes the VirtualCore engine if needed
2. Waits for the engine to be fully launched
3. Transitions to the home screen (`NewHomeActivity`)

```mermaid
sequenceDiagram
    participant "User" as User
    participant "SplashActivity" as SplashActivity
    participant "VirtualCore" as VirtualCore
    participant "NewHomeActivity" as NewHomeActivity
    
    User->>SplashActivity: Launch VirtualXposed
    SplashActivity->>VirtualCore: isEngineLaunched()
    VirtualCore-->>SplashActivity: Engine status
    alt Engine not launched
        SplashActivity->>VirtualCore: waitForEngine()
    end
    SplashActivity->>NewHomeActivity: goHome()
    SplashActivity->>SplashActivity: finish()
    NewHomeActivity-->>User: Show home screen
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java:18-44]()

## UX Considerations

The Home Screen and App Launcher component incorporates several UX features:

1. **Loading delay**: If app initialization is too quick, a delay is added to ensure the loading animation is visible
2. **Error handling**: Shows appropriate error messages if app launching fails
3. **Permission dialogs**: Explains permission requirements to users
4. **State tracking**: Marks apps as "first open" to potentially show tutorials or special first-run handling

Sources: [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:207-217](), [VirtualApp/app/src/main/java/io/virtualapp/home/LoadingActivity.java:286-296]()

---

# Page: App Installation Interface

# App Installation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/java/io/virtualapp/home/ListAppFragment.java](VirtualApp/app/src/main/java/io/virtualapp/home/ListAppFragment.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/adapters/CloneAppListAdapter.java](VirtualApp/app/src/main/java/io/virtualapp/home/adapters/CloneAppListAdapter.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppInfo.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/AppInfo.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/AppRepository.java](VirtualApp/app/src/main/java/io/virtualapp/home/repo/AppRepository.java)
- [VirtualApp/app/src/main/java/io/virtualapp/utils/HanziToPinyin.java](VirtualApp/app/src/main/java/io/virtualapp/utils/HanziToPinyin.java)
- [VirtualApp/app/src/main/res/layout/item_clone_app.xml](VirtualApp/app/src/main/res/layout/item_clone_app.xml)
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl](VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InstallStrategy.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InstallStrategy.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/VirtualRuntime.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/ipc/ServiceManagerNative.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/compat/NativeLibraryHelperCompat.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/compat/NativeLibraryHelperCompat.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java](VirtualApp/lib/src/main/java/com/lody/virtual/helper/utils/FileUtils.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java](VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/remote/InstalledAppInfo.java](VirtualApp/lib/src/main/java/com/lody/virtual/remote/InstalledAppInfo.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/BinderProvider.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/PackageSetting.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/PackageSetting.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java](VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java)

</details>



The App Installation Interface in VirtualXposed provides a user-friendly mechanism for selecting and installing applications into the virtual environment. This page documents the components, flow, and implementation details of how applications are added to VirtualXposed without requiring root access.

For information about launching installed apps, see [Home Screen and App Launcher](#5.1).

## Overview

The App Installation Interface consists of both user-facing components and backend services working together to allow users to select, install, and manage applications within the virtual environment.

```mermaid
flowchart TB
    subgraph "User Interface Layer"
        ListAppFragment["ListAppFragment"]
        CloneAppListAdapter["CloneAppListAdapter"]
    end
    
    subgraph "Installation Service Layer"
        Installd["Installd"]
        AppRepository["AppRepository"]
        VirtualCore["VirtualCore"]
    end
    
    subgraph "Core Installation Layer"
        VAppManagerService["VAppManagerService"]
        PackageParserEx["PackageParserEx"]
        VEnvironment["VEnvironment"]
        FileUtils["FileUtils"]
    end
    
    User(("User")) --> |"Selects apps"| ListAppFragment
    ListAppFragment --> |"Displays apps"| CloneAppListAdapter
    ListAppFragment --> |"Initiates installation"| Installd
    Installd --> |"Requests installation"| AppRepository
    AppRepository --> |"addVirtualApp()"| VirtualCore
    VirtualCore --> |"installPackage()"| VAppManagerService
    VAppManagerService --> |"parsePackage()"| PackageParserEx
    VAppManagerService --> |"Creates directories"| VEnvironment
    VAppManagerService --> |"Copies files"| FileUtils
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/ListAppFragment.java:140-207]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/adapters/CloneAppListAdapter.java:26-155]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/AppRepository.java:222-235]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java:140-272]()

## User Interface Components

The App Installation Interface is primarily implemented through a fragment-based UI that allows users to browse and select applications to install in the virtual environment.

### ListAppFragment

`ListAppFragment` is the main UI component responsible for displaying available applications and handling user interactions. It provides:

1. A recyclerview to display installable applications
2. Checkbox selection for multiple app installation
3. An install button to initiate the installation process
4. Support for selecting APK files from external storage

The fragment includes validation checks, such as ensuring 64-bit app compatibility, and offers both VirtualXposed and TaiChi installation options.

```mermaid
classDiagram
    class ListAppFragment {
        -DragSelectRecyclerView mRecyclerView
        -ProgressBar mProgressBar
        -Button mInstallButton
        -CloneAppListAdapter mAdapter
        -View mSelectFromExternal
        +onViewCreated()
        +startLoading()
        +loadFinish()
        +chooseInstallWay()
        +onActivityResult()
    }
    class CloneAppListAdapter {
        -List~AppInfo~ mAppList
        -ItemEventListener mItemEventListener
        +setList()
        +getSelectedIndices()
        +toggleSelected()
        +getSelectedCount()
    }
    
    ListAppFragment --> CloneAppListAdapter: uses
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/ListAppFragment.java:44-277]()

### CloneAppListAdapter

`CloneAppListAdapter` is responsible for binding app data to the UI elements. It extends `DragSelectRecyclerViewAdapter` to support multi-selection capabilities.

Key features:
- Displays app icons, names, and versions
- Manages app selection state
- Shows indicators for already installed apps (clone count)
- Handles UI state changes based on user interactions

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/adapters/CloneAppListAdapter.java:26-155]()
- [VirtualApp/app/src/main/res/layout/item_clone_app.xml:1-64]()

## Installation Process Flow

The following sequence diagram illustrates the complete flow from user selection to successful installation of an app in VirtualXposed:

```mermaid
sequenceDiagram
    actor User
    participant ListAppFragment
    participant AppRepository
    participant VirtualCore
    participant VAppManagerService
    participant VEnvironment
    participant PackageParserEx
    
    User->>ListAppFragment: Selects app(s) & clicks install
    ListAppFragment->>ListAppFragment: Collects AppInfoLite objects
    ListAppFragment->>AppRepository: addVirtualApp(AppInfoLite)
    AppRepository->>AppRepository: Sets installation flags
    AppRepository->>VirtualCore: installPackage(path, flags)
    VirtualCore->>VAppManagerService: installPackage(path, flags)
    VAppManagerService->>VAppManagerService: Validates package path
    VAppManagerService->>PackageParserEx: parsePackage(packageFile)
    PackageParserEx-->>VAppManagerService: Returns VPackage
    VAppManagerService->>VAppManagerService: Check if update needed
    VAppManagerService->>VEnvironment: Get directory paths
    VAppManagerService->>FileUtils: Copy APK files & libraries
    VAppManagerService->>VAppManagerService: Update package settings
    VAppManagerService->>VAppManagerService: Save package cache
    VAppManagerService->>VAppManagerService: Notify installation complete
    VAppManagerService-->>VirtualCore: Return InstallResult
    VirtualCore-->>AppRepository: Return InstallResult
    AppRepository-->>ListAppFragment: Installation complete
    ListAppFragment-->>User: Show success or error message
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/ListAppFragment.java:177-196]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/AppRepository.java:222-235]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java:140-272]()

## Backend Implementation Details

### VAppManagerService

VAppManagerService is the core component responsible for installing, uninstalling, and managing apps in the virtual environment. It implements the IAppManager interface defined in the AIDL.

Key methods include:

| Method | Purpose |
|--------|---------|
| `installPackage(String path, int flags)` | Main entry point for installing a package |
| `installPackageAsUser(int userId, String packageName)` | Installs a package for a specific user |
| `uninstallPackage(String packageName)` | Removes a package from the virtual environment |
| `uninstallPackageAsUser(String packageName, int userId)` | Removes a package for a specific user |
| `getInstalledApps(int flags)` | Returns a list of all installed applications |
| `getInstalledAppInfo(String packageName, int flags)` | Returns information about a specific installed app |
| `clearPackage(String packageName)` | Clears a package's data without uninstalling it |

The most important method is `installPackage()`, which:
1. Validates the package path
2. Parses the APK file
3. Checks if it's an update to an existing app
4. Creates the appropriate directories
5. Copies the APK file and extracts native libraries
6. Registers the package in the system
7. Sends broadcast notifications about the installation

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java:140-272]()
- [VirtualApp/lib/src/main/aidl/com/lody/virtual/server/IAppManager.aidl:1-38]()

### Installation Strategies

VirtualXposed supports various installation strategies through flags passed to the `installPackage` method:

| Flag | Purpose |
|------|---------|
| `TERMINATE_IF_EXIST` | Abort if the package already exists |
| `UPDATE_IF_EXIST` | Update the package if it already exists |
| `COMPARE_VERSION` | Only update if the new version is higher |
| `IGNORE_NEW_VERSION` | Keep the existing version even if a newer one is available |
| `DEPEND_SYSTEM_IF_EXIST` | Use the system installed app if available |
| `SKIP_DEX_OPT` | Skip dex optimization during installation |

These flags allow flexible handling of different installation scenarios and are defined in `InstallStrategy.java`.

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InstallStrategy.java:1-16]()

### File System Management

VEnvironment manages the virtual file system structure for installed applications. It provides methods to access various locations within the virtual environment:

```mermaid
flowchart TD
    root["ROOT (virtual/)"] --> data["DATA_DIRECTORY (data/)"]
    root --> dalvik["DALVIK_CACHE_DIRECTORY (opt/)"]
    data --> user["USER_DIRECTORY (user/)"]
    data --> app["app/ directory"]
    app --> pkg["Package directories"]
    pkg --> base["base.apk"]
    pkg --> lib["lib/ directory"]
    pkg --> split["Split APK files"]
    user --> userId["User specific directories"]
    userId --> pkgUser["Package user data"]
```

Key methods related to app installation include:

- `getDataAppDirectory()` - Returns the directory for all installed apps
- `getDataAppPackageDirectory(String packageName)` - Returns the directory for a specific package
- `getPackageResourcePath(String packageName)` - Returns the path to the base APK file
- `getAppLibDirectory(String packageName)` - Returns the directory for native libraries

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/os/VEnvironment.java:65-145]()

## Loading and Displaying Available Apps

ListAppFragment delegates to a presenter to load the list of available apps that can be installed. This list comes from two sources:

1. System-installed apps (excluding system apps)
2. APK files found in storage

```mermaid
sequenceDiagram
    participant ListAppFragment
    participant ListAppPresenter
    participant AppRepository
    participant PackageManager
    
    ListAppFragment->>ListAppPresenter: start()
    ListAppPresenter->>ListAppFragment: startLoading()
    alt From storage
        ListAppPresenter->>AppRepository: getStorageApps()
        AppRepository->>AppRepository: findAndParseApkRecursively()
        AppRepository->>AppRepository: convertPackageInfoToAppData()
        AppRepository-->>ListAppPresenter: Return AppInfo list
    else From system
        ListAppPresenter->>AppRepository: getInstalledApps()
        AppRepository->>PackageManager: getInstalledPackages()
        PackageManager-->>AppRepository: Return PackageInfo list
        AppRepository->>AppRepository: convertPackageInfoToAppData()
        AppRepository-->>ListAppPresenter: Return AppInfo list
    end
    ListAppPresenter->>ListAppFragment: loadFinish(List<AppInfo>)
    ListAppFragment->>CloneAppListAdapter: setList(List<AppInfo>)
```

The adapter filters out system apps, already installed apps, and sorts the list alphabetically to provide a clean interface for selection.

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/AppRepository.java:87-219]()

## App Model Structure

The system uses several model classes to represent application data at different stages of the installation process:

```mermaid
classDiagram
    class AppInfo {
        +String packageName
        +String path
        +boolean fastOpen
        +Drawable icon
        +CharSequence name
        +CharSequence version
        +int cloneCount
        +boolean disableMultiVersion
        +boolean splitApk
    }
    
    class AppInfoLite {
        +String packageName
        +String path
        +boolean fastOpen
        +boolean disableMultiVersion
    }
    
    class InstalledAppInfo {
        +String packageName
        +String apkPath
        +String libPath
        +boolean dependSystem
        +int appId
        +String[] splitCodePaths
        +getApplicationInfo()
        +getPackageInfo()
        +getInstalledUsers()
    }
    
    class PackageSetting {
        +String packageName
        +String apkPath
        +String libPath
        +boolean dependSystem
        +int appId
        +long firstInstallTime
        +long lastUpdateTime
        +String[] splitCodePaths
        +getAppInfo()
        +isInstalled(userId)
        +setInstalled(userId, value)
    }
    
    AppInfo --> AppInfoLite: simplified to
    InstalledAppInfo --> PackageSetting: stored as
```

- `AppInfo` is used in the UI to display information about an installable app
- `AppInfoLite` is a lightweight version used during installation
- `InstalledAppInfo` represents an app that has been installed in the virtual environment
- `PackageSetting` stores the persistent data about an installed app

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppInfo.java:9-19]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/remote/InstalledAppInfo.java:17-92]()
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/PackageSetting.java:13-128]()

## Notification and Observer Pattern

VAppManagerService uses a RemoteCallbackList to notify observers about package installations and uninstallations. This allows other components to react to changes in the installed app list.

Key methods:
- `registerObserver(IPackageObserver observer)` - Registers an observer
- `unregisterObserver(IPackageObserver observer)` - Unregisters an observer
- `notifyAppInstalled(PackageSetting, int userId)` - Notifies observers about an installation
- `notifyAppUninstalled(PackageSetting, int userId)` - Notifies observers about an uninstallation

When an app is installed or uninstalled, the system also sends a broadcast intent with `Intent.ACTION_PACKAGE_ADDED` or `Intent.ACTION_PACKAGE_REMOVED` to notify interested components.

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java:484-523]()

## Supporting Split APKs

VirtualXposed supports installation of split APKs (bundled APKs), which are becoming more common in modern Android apps. This is handled during the installation process:

1. The main APK (base.apk) is installed first
2. Each split APK is processed and installed alongside the main APK
3. The paths to the split APKs are stored in the `splitCodePaths` array of the package settings

This implementation allows large apps with multiple APK files to be installed and run correctly in the virtual environment.

Sources:
- [VirtualApp/lib/src/main/java/com/lody/virtual/server/pm/VAppManagerService.java:216-235]()

## Conclusion

The App Installation Interface in VirtualXposed provides a comprehensive system for selecting, installing, and managing applications in the virtual environment. By leveraging Android's package management capabilities and adding virtualization layers, it allows users to run Xposed modules without requiring root access or system modifications.

The interface has been designed with flexibility in mind, supporting various installation scenarios including:
- Installing apps from the system
- Installing apps from storage
- Installing split APKs
- Updating existing installations
- Managing multiple users

This makes it a powerful tool for developers and users who need to run modified apps or test Xposed modules in a safe environment.

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java](VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java)
- [VirtualApp/app/src/main/res/values-es/strings.xml](VirtualApp/app/src/main/res/values-es/strings.xml)
- [VirtualApp/app/src/main/res/values-fr/strings.xml](VirtualApp/app/src/main/res/values-fr/strings.xml)
- [VirtualApp/app/src/main/res/values-pt-rBR/strings.xml](VirtualApp/app/src/main/res/values-pt-rBR/strings.xml)
- [VirtualApp/app/src/main/res/values-ru/strings.xml](VirtualApp/app/src/main/res/values-ru/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml](VirtualApp/app/src/main/res/values-zh-rCN/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rTW/strings.xml](VirtualApp/app/src/main/res/values-zh-rTW/strings.xml)
- [VirtualApp/app/src/main/res/values/strings.xml](VirtualApp/app/src/main/res/values/strings.xml)
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml](VirtualApp/app/src/main/res/xml/settings_preferences.xml)

</details>



This page documents the Settings and Configuration system of VirtualXposed, which allows users to customize the behavior of the virtual environment, manage virtual apps and Xposed modules, and control various system parameters. For information on the Home Screen interface, see [Home Screen and App Launcher](#5.1).

## Overview

The Settings system in VirtualXposed provides a comprehensive interface organized into multiple categories, allowing users to:
- Add and manage applications in the virtual environment
- Configure and manage Xposed modules
- Customize advanced system behavior
- Manage resources and permissions
- Access system utilities and information

## Settings Implementation

The settings interface is implemented using Android's Preference Framework with a hierarchical structure defined in XML, and handled by a dedicated activity class.

```mermaid
graph TD
    subgraph "SettingsActivity Structure"
        SettingsActivity["SettingsActivity"]
        SettingsFragment["SettingsFragment"]
        PreferenceScreen["PreferenceScreen"]
    end
    
    subgraph "Main Preference Categories"
        AddApp["Add App"]
        ModuleManage["Module Management"]
        PluginRecommend["Recommended Plugins"]
        AdvSettings["Advanced Settings"]
        AppManage["App Management"]
        TaskManage["Task Management"]
        PermManage["Permission Management"]
        FileManage["File Management"]
        Support["Donate/FAQ/About"]
        Reboot["Reboot VirtualXposed"]
    end
    
    SettingsActivity --> SettingsFragment
    SettingsFragment --> PreferenceScreen
    
    PreferenceScreen --> AddApp
    PreferenceScreen --> ModuleManage
    PreferenceScreen --> PluginRecommend
    PreferenceScreen --> AdvSettings
    PreferenceScreen --> AppManage
    PreferenceScreen --> TaskManage
    PreferenceScreen --> PermManage
    PreferenceScreen --> FileManage
    PreferenceScreen --> Support
    PreferenceScreen --> Reboot
    
    class SettingsActivity,SettingsFragment,PreferenceScreen highlight
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:1-340](). [VirtualApp/app/src/main/res/xml/settings_preferences.xml:1-124]().

## Main Settings Categories

The Settings interface is divided into several major categories, each managing a distinct aspect of the VirtualXposed environment:

### Application Management

- **Add App**: Allows adding applications to VirtualXposed environment
- **App Management**: Provides options to uninstall, repair, or modify existing virtual apps
- **Task Management**: Enables users to manage running virtual app processes

### Module Management

- **Module Management**: Interface for enabling/disabling Xposed modules (requires manual activation after installation)
- **Recommended Plugins**: Curated list of useful Xposed modules compatible with VirtualXposed

### Advanced Settings

The Advanced Settings section provides fine-grained control over VirtualXposed behavior:

```mermaid
graph TD
    subgraph "Advanced Settings Screen"
        AdvancedSettings["Advanced Settings"]
        GMS["Install/Uninstall Google Services"]
        FileManager["File Management"]
        DisableXposed["Disable Xposed"]
        DisableNotification["Disable Resident Notification"]
        HideSettings["Hide Settings Button"]
        FakeSignature["Allow Fake Signature"]
        DisableInstaller["Disable APK Installer"]
        EnableLauncher["Enable Launcher"]
        DirectBack["Directly Back to System"]
        Desktop["Desktop Settings"]
    end
    
    subgraph "Configuration Implementation"
        FlagFiles["File-Based Flags"]
        ComponentStates["Component States"]
    end
    
    AdvancedSettings --> GMS
    AdvancedSettings --> FileManager
    AdvancedSettings --> DisableXposed
    AdvancedSettings --> DisableNotification
    AdvancedSettings --> HideSettings
    AdvancedSettings --> FakeSignature
    AdvancedSettings --> DisableInstaller
    AdvancedSettings --> EnableLauncher
    AdvancedSettings --> DirectBack
    AdvancedSettings --> Desktop
    
    DisableXposed --> FlagFiles
    DisableNotification --> FlagFiles
    FakeSignature --> FlagFiles
    
    DisableInstaller --> ComponentStates
    EnableLauncher --> ComponentStates
```

Sources: [VirtualApp/app/src/main/res/xml/settings_preferences.xml:21-88](). [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:96-305]().

### System Management

- **Permission Management**: Controls app permissions in the virtual environment
- **File Management**: Provides access to file system within the virtual environment
- **Reboot**: Restarts the VirtualXposed environment, killing all running apps

## Configuration Storage Mechanism

VirtualXposed uses a combination of methods to store configuration options:

### File-Based Configuration Flags

Many settings are implemented using simple file presence/absence in the app's private storage directory:

| Setting | Flag File | When Enabled | Effect |
|---------|-----------|--------------|--------|
| Disable Xposed | `.disable_xposed` | File created | All Xposed modules become ineffective |
| Disable Notification | `NO_NOTIFICATION_FLAG` | File created | Persistent notification is hidden (may lead to process killing) |
| Allow Fake Signature | `FAKE_SIGNATURE_FLAG` | File created | Allows installation of unsigned APK files |

### Component-Based Settings

Some settings modify Android component states:

| Setting | Implementation | Effect |
|---------|---------------|--------|
| Disable Installer | Component state change | Hides VirtualXposed from system APK installation dialog |
| Enable Launcher | Component state change | Allows VirtualXposed to be set as system launcher |

Example code for component state settings:

```java
// For the Disable Installer setting
PackageManager packageManager = getActivity().getPackageManager();
packageManager.setComponentEnabledSetting(
    new ComponentName(getActivity().getPackageName(), "vxp.installer"),
    !disable ? PackageManager.COMPONENT_ENABLED_STATE_ENABLED : 
               PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
    PackageManager.DONT_KILL_APP
);
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:182-196](). [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:238-278]().

## Flag Implementation Details

The file-based settings are implemented through direct file operations:

```mermaid
flowchart TD
    User["User"] -->|"Toggles Setting"| SettingsUI["Settings UI"]
    SettingsUI -->|"OnPreferenceChangeListener"| Handler["Change Handler"]
    Handler -->|"When Enabled"| CreateFile["Create Flag File"]
    Handler -->|"When Disabled"| DeleteFile["Delete Flag File"]
    CreateFile --> UpdateState["System State Updated"]
    DeleteFile --> UpdateState
    UpdateState --> AffectedComponent["Affected Component Behavior"]
```

Example for the "Disable Xposed" setting:

```java
File disableXposedFile = getActivity().getFileStreamPath(".disable_xposed");
if (on) {
    // Creating the file enables the setting
    boolean success;
    try {
        success = disableXposedFile.createNewFile();
    } catch (IOException e) {
        success = false;
    }
    return success;
} else {
    // Deleting the file disables the setting
    return !disableXposedFile.exists() || disableXposedFile.delete();
}
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:237-257](). [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:259-279]().

## Settings Action Flow

When a user interacts with the settings interface, here's the typical flow of actions:

```mermaid
sequenceDiagram
    participant User
    participant SettingsActivity
    participant PreferenceHandler
    participant SystemService
    participant ActivityManager
    
    User->>SettingsActivity: Open Settings
    SettingsActivity->>User: Display Settings UI
    
    User->>SettingsActivity: Click "Add App"
    SettingsActivity->>ListAppActivity: Launch via Intent
    ListAppActivity->>User: Show App Selection UI
    
    User->>SettingsActivity: Toggle "Disable Xposed"
    SettingsActivity->>PreferenceHandler: Handle Change
    PreferenceHandler->>SystemService: Create/Delete Flag File
    SystemService->>User: Setting Applied (on restart)
    
    User->>SettingsActivity: Click "Reboot"
    SettingsActivity->>ActivityManager: Kill All Apps
    ActivityManager->>User: Show Reboot Complete Message
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:103-106](). [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:164-180]().

## Important Settings Options

### Google Services Installation

VirtualXposed provides an option to install or uninstall Google Services (based on microG) in the virtual environment:

```java
Preference installGms = findPreference(INSTALL_GMS_KEY);
installGms.setOnPreferenceClickListener(preference -> {
    boolean alreadyInstalled = FakeGms.isAlreadyInstalled(getActivity());
    if (alreadyInstalled) {
        FakeGms.uninstallGms(getActivity());
    } else {
        FakeGms.installGms(getActivity());
    }
    return true;
});
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:214-223]().

### Xposed Module Management

VirtualXposed allows managing Xposed modules through integration with the Xposed Installer:

```java
moduleManage.setOnPreferenceClickListener(preference -> {
    try {
        Intent t = new Intent();
        t.setComponent(new ComponentName("de.robv.android.xposed.installer", 
                                        "de.robv.android.xposed.installer.WelcomeActivity"));
        t.putExtra("fragment", 1);
        int ret = VActivityManager.get().startActivity(t, 0);
        if (ret < 0) {
            Toast.makeText(getActivity(), R.string.xposed_installer_not_found, 
                          Toast.LENGTH_SHORT).show();
        }
    } catch (Throwable ignored) {
        ignored.printStackTrace();
    }
    return false;
});
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:108-121]().

### System Reboot

The Reboot option allows users to restart the VirtualXposed environment:

```java
reboot.setOnPreferenceClickListener(preference -> {
    android.app.AlertDialog alertDialog = new android.app.AlertDialog.Builder(getActivity())
            .setTitle(R.string.settings_reboot_title)
            .setMessage(getResources().getString(R.string.settings_reboot_content))
            .setPositiveButton(android.R.string.yes, (dialog, which) -> {
                VirtualCore.get().killAllApps();
                Toast.makeText(getActivity(), R.string.reboot_tips_1, Toast.LENGTH_SHORT).show();
            })
            .setNegativeButton(android.R.string.no, null)
            .create();
    try {
        alertDialog.show();
    } catch (Throwable ignored) {
    }
    return false;
});
```

Sources: [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:165-180]().

## Accessibility Considerations

The settings interface is localized in multiple languages with string resources defined for different locales:
- English (default)
- Chinese (Simplified and Traditional)
- Spanish
- Russian
- French
- Portuguese

This ensures that users from different regions can navigate and use the settings interface in their preferred language.

Sources: [VirtualApp/app/src/main/res/values/strings.xml:79-188](). [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml:75-165]().

## Conclusion

The Settings and Configuration system of VirtualXposed provides a comprehensive interface for users to customize their virtual environment. Through a combination of file-based flags and component state changes, users can control various aspects of the application's behavior, manage virtual apps and Xposed modules, and configure system parameters to suit their needs.

The system is designed to be user-friendly while offering advanced options for power users who want more control over their virtual environment. The modular design allows for easy addition of new settings options in future versions of VirtualXposed.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png](VirtualApp/app/src/main/res/drawable-xxhdpi/ic_reboot.png)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityTaskManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/battery/BatteryStatsStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/natives/NativeMethods.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/natives/NativeMethods.java)
- [VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java](VirtualApp/lib/src/main/java/mirror/android/app/IActivityTaskManager.java)
- [VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java](VirtualApp/lib/src/main/java/mirror/android/os/IDeviceIdentifiersPolicyService.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/app/IBatteryStats.java)
- [VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java](VirtualApp/lib/src/main/java/mirror/com/android/internal/os/health/SystemHealthManager.java)
- [VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.cpp](VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.cpp)
- [VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.hpp](VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.hpp)
- [VirtualApp/lib/src/main/jni/Android.mk](VirtualApp/lib/src/main/jni/Android.mk)
- [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp](VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h](VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h)
- [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp](VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h](VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h)
- [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp](VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/VMPatch.h](VirtualApp/lib/src/main/jni/Foundation/VMPatch.h)
- [VirtualApp/lib/src/main/jni/fb/jni/Environment.cpp](VirtualApp/lib/src/main/jni/fb/jni/Environment.cpp)

</details>



This document provides an in-depth exploration of VirtualXposed's advanced technical features, focusing on the core mechanisms that enable app virtualization without root access. Specifically, we'll cover the I/O redirection system, method hooking framework, notification handling, and other advanced capabilities that form the foundation of VirtualXposed's functionality.

For basic usage information and general overview, see [Overview](#1). For details on system architecture, see [System Architecture](#2).

## I/O Redirection System

The I/O redirection system is one of the most critical components of VirtualXposed, providing virtual apps with a sandboxed file system environment while maintaining the illusion that they're running in a normal environment.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Java Layer"
        NativeEngine["NativeEngine"]
        VClientImpl["VClientImpl"]
    end
    
    subgraph "Native Layer"
        IOUniformer["IOUniformer"]
        SandboxFs["SandboxFs"]
        libc["libc.so Hooks"]
    end
    
    subgraph "Path Categories"
        Whitelist["Whitelisted Paths"]
        Forbidden["Forbidden Paths"]
        Redirected["Redirected Paths"]
    end
    
    NativeEngine -->|"enableIORedirect()"| IOUniformer
    NativeEngine -->|"redirectDirectory()"| IOUniformer
    NativeEngine -->|"redirectFile()"| IOUniformer
    NativeEngine -->|"whitelist()"| IOUniformer
    NativeEngine -->|"forbid()"| IOUniformer
    
    VClientImpl -->|"initializes"| NativeEngine
    
    IOUniformer -->|"hook_function()"| libc
    IOUniformer -->|"uses"| SandboxFs
    
    SandboxFs -->|"manages"| Whitelist
    SandboxFs -->|"manages"| Forbidden
    SandboxFs -->|"manages"| Redirected
    
    libc -->|"intercepts"| syscalls["System Calls"]
```

The I/O redirection system works by intercepting file system-related syscalls at the native level, then applying path translation rules to redirect operations to virtualized locations.

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp](), [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java]()

### Path Classification System

VirtualXposed organizes paths into three categories for handling:

1. **Whitelisted Paths**: Original paths that are allowed to be accessed directly by the virtual app
2. **Forbidden Paths**: Paths that virtual apps are not permitted to access
3. **Redirected Paths**: Paths that are translated from an original location to a virtualized location

```mermaid
flowchart TD
    syscall["File System Syscall"] --> relocate["relocate_path()"]
    relocate --> isWhitelisted{"Is Whitelisted?"}
    
    isWhitelisted -->|"Yes"| keepOriginal["Keep Original Path"]
    isWhitelisted -->|"No"| isForbidden{"Is Forbidden?"}
    
    isForbidden -->|"Yes"| denyAccess["Return FORBID (Error 13: Permission Denied)"]
    isForbidden -->|"No"| checkRedirect{"Match Redirect Rule?"}
    
    checkRedirect -->|"Yes"| redirectPath["Create New Path\noriginal_path → virtual_path"]
    checkRedirect -->|"No"| noMatch["Return NOT_MATCH\n(Use Original Path)"]
    
    redirectPath --> returnPath["Return New Path"]
    keepOriginal --> returnResult["Return Original Path"]
    noMatch --> returnResult
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:94-169](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:99-143]()

### Implementation Details

The I/O redirection system operates in several layers:

1. **Java Layer**: Provides APIs to configure path redirection through `NativeEngine` class
2. **JNI Bridge**: Connects Java calls to native implementation
3. **Native Implementation**: Hooks system calls and implements redirection logic

#### Native Hooks

The system hooks various file-related system calls, including:

| System Call | Purpose | Implementation |
|-------------|---------|----------------|
| `fstatat64` | Get file status | [IOUniformer.cpp:128-134]() |
| `mknodat` | Create special file | [IOUniformer.cpp:138-144]() |
| `utimensat` | Change file timestamps | [IOUniformer.cpp:148-155]() |
| `fchownat` | Change file ownership | [IOUniformer.cpp:159-165]() |
| `renameat` | Rename a file | [IOUniformer.cpp:178-187]() |
| `unlinkat` | Delete a file | [IOUniformer.cpp:191-197]() |
| `mkdirat` | Create a directory | [IOUniformer.cpp:227-233]() |
| `chdir` | Change working directory | [IOUniformer.cpp:258-265]() |
| `execve` | Execute program | [IOUniformer.cpp:386-415]() |

The hooks are installed in the `startUniformer` function:

```
void IOUniformer::startUniformer(const char *so_path, int api_level, int preview_api_level) {
    // Set environment variables
    // ...
    void *handle = dlopen("libc.so", RTLD_NOW);
    if (handle) {
        HOOK_SYMBOL(handle, fchownat);
        HOOK_SYMBOL(handle, renameat);
        // ... more hooks
        dlclose(handle);
    }
}
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:509-538]()

### Java API for I/O Redirection

The `NativeEngine` class provides methods to configure the I/O redirection system:

```java
// Enable I/O redirection for the current process
public static void enableIORedirect()

// Redirect a directory to a virtual location
public static void redirectDirectory(String origPath, String newPath)

// Redirect a file to a virtual location
public static void redirectFile(String origPath, String newPath)

// Add a path to the whitelist (direct access allowed)
public static void whitelist(String path, boolean directory)

// Add a path to the forbidden list (access denied)
public static void forbid(String path)
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:145-156](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:81-143]()

## Method Hooking Framework

VirtualXposed uses a sophisticated method hooking system to intercept and modify calls to Android framework APIs. This allows VirtualXposed to virtualize components like activities, services, and content providers.

### Architecture

```mermaid
flowchart TD
    subgraph "Hooking System"
        InvocationStubManager["InvocationStubManager"]
        MethodInvocationStub["MethodInvocationStub"]
        MethodProxy["MethodProxy"]
    end
    
    subgraph "System Service Proxies"
        ActivityManagerStub["ActivityManagerStub"]
        PackageManagerStub["PackageManagerStub"]
        NotificationManagerStub["NotificationManagerStub"]
        ActivityTaskManagerStub["ActivityTaskManagerStub"]
        OtherStubs["Other Service Stubs"]
    end
    
    subgraph "Native Hooking"
        VMPatch["VMPatch"]
        NativeEngine["NativeEngine"]
    end
    
    VClientImpl["VClientImpl"] -->|"init"| InvocationStubManager
    
    InvocationStubManager -->|"addInjector()"| ActivityManagerStub
    InvocationStubManager -->|"addInjector()"| PackageManagerStub
    InvocationStubManager -->|"addInjector()"| NotificationManagerStub
    InvocationStubManager -->|"addInjector()"| ActivityTaskManagerStub
    InvocationStubManager -->|"addInjector()"| OtherStubs
    
    ActivityManagerStub -->|"extends"| BinderInvocationProxy["BinderInvocationProxy"]
    PackageManagerStub -->|"extends"| BinderInvocationProxy
    NotificationManagerStub -->|"extends"| BinderInvocationProxy
    
    BinderInvocationProxy -->|"contains"| MethodInvocationStub
    MethodInvocationStub -->|"addMethodProxy()"| MethodProxy
    
    NativeEngine -->|"launchEngine()"| VMPatch
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/core/InvocationStubManager.java](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp]()

### Method Proxy Mechanism

The method hooking framework in VirtualXposed works by proxying Android system services and intercepting their method calls. This is primarily done through the `MethodProxy` class and its subclasses.

#### Key Components:

1. **MethodProxy**: Base class for method interception
2. **InvocationStubManager**: Coordinates all the method proxies
3. **System Service Stubs**: Specific implementations for different Android services

```mermaid
sequenceDiagram
    participant App as "Virtual App"
    participant Proxy as "Method Proxy"
    participant Original as "Original Method"
    participant VirtualCore as "VirtualXposed Core"
    
    App->>Proxy: Call Android API
    Proxy->>Proxy: beforeCall()
    
    alt Needs Virtual Implementation
        Proxy->>VirtualCore: Handle virtualized operation
        VirtualCore-->>Proxy: Return virtualized result
    else Pass to Original with Modifications
        Proxy->>Original: call(modified args)
        Original-->>Proxy: Return result
    end
    
    Proxy->>Proxy: afterCall()
    Proxy-->>App: Return final result
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/base/MethodProxy.java](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java]()

### Native Method Hooking

For some Android features, VirtualXposed needs to hook native methods that can't be intercepted through Java reflection. This is handled by the `VMPatch` component:

#### Key Native Hooks:

1. **OpenDexFileNative**: Intercepts dex file loading
2. **CameraNativeSetup**: Enables camera access for virtual apps
3. **AudioRecordNativeCheckPermission**: Handles audio recording permissions

```java
// Initializing native method hooks in NativeEngine.java
static void launchEngine() {
    if (sFlag) {
        return;
    }
    Method[] methods = {
        NativeMethods.gOpenDexFileNative, 
        NativeMethods.gCameraNativeSetup, 
        NativeMethods.gAudioRecordNativeCheckPermission
    };
    try {
        nativeLaunchEngine(methods, VirtualCore.get().getHostPkg(), 
                          VirtualRuntime.isArt(), Build.VERSION.SDK_INT, 
                          NativeMethods.gCameraMethodType);
    } catch (Throwable e) {
        VLog.e(TAG, VLog.getStackTraceString(e));
    }
    sFlag = true;
}
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:158-169](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:387-453]()

## Notification Handling

VirtualXposed implements a specialized notification handling system to ensure notifications from virtual apps appear properly in the host system.

### Notification Interception Mechanism

```mermaid
flowchart TD
    VA["Virtual App"] -->|"Shows Notification"| ServiceProxy["SetServiceForeground\nMethodProxy"]
    ServiceProxy -->|"Intercepts"| VNotificationManager["VNotificationManager"]
    
    ServiceProxy -->|"Modifies"| Notification["Notification"]
    
    VNotificationManager -->|"dealNotification()"| SystemNotification["Host System\nNotification Service"]
    
    subgraph "Special Cases"
        SamsungFix["Samsung Device Fix"]
        IconReplacement["Icon Replacement"]
    end
    
    ServiceProxy -->|"Detects"| SamsungFix
    SamsungFix -->|"Applies"| IconReplacement
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java:724-771]()

### Implementation Details

The notification handling in VirtualXposed is primarily implemented in the `SetServiceForeground` class within `MethodProxies.java`. Key aspects include:

1. **Notification Interception**: Intercepts `setServiceForeground` calls from virtual apps
2. **Notification Processing**: Processes notifications through `VNotificationManager`
3. **Samsung Device Handling**: Special case handling for Samsung devices to prevent crashes

```java
static class SetServiceForeground extends MethodProxy {
    @Override
    public Object call(Object who, Method method, Object... args) throws Throwable {
        ComponentName component = (ComponentName) args[0];
        IBinder token = (IBinder) args[1];
        int id = (int) args[2];
        Notification notification = (Notification) args[3];
        boolean removeNotification = false;
        // ... determine if notification should be removed ...
        
        // Process the notification through VNotificationManager
        VNotificationManager.get().dealNotification(id, notification, getAppPkg());

        // Special handling for Samsung devices
        if (notification != null && Build.VERSION.SDK_INT >= Build.VERSION_CODES.M &&
                (Build.BRAND.equalsIgnoreCase("samsung") || Build.MANUFACTURER.equalsIgnoreCase("samsung"))) {
            notification.icon = getHostContext().getApplicationInfo().icon;
            Icon icon = Icon.createWithResource(getHostPkg(), notification.icon);
            Reflect.on(notification).call("setSmallIcon", icon);
        }

        VActivityManager.get().setServiceForeground(component, token, id, notification, removeNotification);
        return 0;
    }
}
```

This implementation ensures that notifications from virtual apps display correctly and don't cause crashes on different device manufacturers.

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java:724-771]()

## Other Advanced Features

### Media Capture Handling

VirtualXposed provides special handling for media capture intents (camera and audio recording) to ensure they work correctly in virtual apps.

```mermaid
flowchart TD
    subgraph "Camera Handling"
        CameraIntent["Camera Intent"] --> MediaCaptureRequest["handleMediaCaptureRequest()"]
        MediaCaptureRequest --> CheckScheme{"Is File Scheme?"}
        CheckScheme -->|"Yes"| GetRedirectedPath["Get Redirected Path"]
        GetRedirectedPath --> CreateNewUri["Create New URI"]
        CreateNewUri --> UpdateIntent["Update Intent Extra"]
    end
    
    subgraph "Camera Native Setup"
        CameraNativeSetup["CameraNativeSetup"] --> UseHostPackage["Use Host Package Name"]
        UseHostPackage --> AllowCameraAccess["Allow Camera Access"]
    end
```

The implementation:

1. Intercepts media capture intents in `StartActivity` method proxy
2. Redirects file paths for captured media
3. Uses the host app's permissions for camera access

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/MethodProxies.java:537-550](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:176-204]()

### Binder Identity Management

VirtualXposed manages Binder identity to ensure virtual apps have the correct UID/PID context when communicating with the Android system.

```mermaid
flowchart TD
    GetCallingUid["getCallingUid()"] -->|"Intercept"| OnGetCallingUid["onGetCallingUid()"]
    OnGetCallingUid --> CheckCallingPid{"Check Calling\nProcess"}
    
    CheckCallingPid -->|"Same Process"| ReturnBaseVUID["Return Base VUID"]
    CheckCallingPid -->|"System Process"| ReturnSystemUID["Return SYSTEM_UID"]
    CheckCallingPid -->|"Other VA Process"| GetUIDByPID["Get UID by PID"]
    
    GetUIDByPID -->|"Found"| ReturnAppID["Return App ID"]
    GetUIDByPID -->|"Not Found"| LogWarning["Log Warning"]
    LogWarning --> ReturnBaseVUID
```

This system ensures that:
1. Permissions checks work correctly
2. Inter-app communication works within the virtual environment
3. System services receive appropriate identity information

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:178-192](), [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:79-91]()

### Device Identifier Virtualization

VirtualXposed virtualizes device identifiers to provide consistent identifiers within the virtual environment and protect privacy.

```java
addMethodProxy(new ReplaceCallingPkgMethodProxy("getSerialForPackage") {
    @Override
    public Object call(Object who, Method method, Object... args) throws Throwable {
        ApplicationInfo info = VClientImpl.get().getCurrentApplicationInfo();
        if (info != null && info.targetSdkVersion >= 29 && BuildCompat.isQ()) {
            return "unknown";
        }
        return super.call(who, method, args);
    }
});
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/os/DeviceIdentifiersPolicyServiceStub.java:26-35]()

## Runtime JIT Optimization

VirtualXposed includes advanced features for controlling JIT (Just-In-Time) compilation behavior of virtual apps. This can improve performance or compatibility in certain scenarios.

```mermaid
flowchart TD
    disableJit["disableJit()"] --> hookCompileMethod["Hook CompileMethod"]
    disableJit --> hookProcessProfileInfo["Hook ProcessProfilingInfo"]
    disableJit --> hookNotifyActivity["Hook NotifyJitActivity"]
    
    hookCompileMethod -->|"Replace with"| compileNothing["compileNothing()"]
    hookProcessProfileInfo -->|"Replace with"| processNothing["processNothing()"]
    hookNotifyActivity -->|"Replace with"| notifyNothing["notifyNothing()"]
```

This system:
1. Prevents JIT compilation which can reduce memory usage
2. Disables profiling to prevent performance changes
3. Controls JIT activity notifications

Sources: [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp:457-497]()

## Conclusion

The advanced features of VirtualXposed represent a sophisticated set of technical mechanisms that enable app virtualization without requiring root access. Through I/O redirection, method hooking, notification handling, and other specialized systems, VirtualXposed creates a virtual environment that closely mimics the behavior of a standard Android system while providing isolation and flexibility.

These features work together to create a seamless experience for users, allowing them to run apps with Xposed modules in a contained environment without modifying the underlying system.

---

# Page: I/O Redirection

# I/O Redirection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/natives/NativeMethods.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/natives/NativeMethods.java)
- [VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.cpp](VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.cpp)
- [VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.hpp](VirtualApp/lib/src/main/jni/A64Inlinehook/And64InlineHook.hpp)
- [VirtualApp/lib/src/main/jni/Android.mk](VirtualApp/lib/src/main/jni/Android.mk)
- [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp](VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h](VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h)
- [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp](VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h](VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h)
- [VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp](VirtualApp/lib/src/main/jni/Foundation/VMPatch.cpp)
- [VirtualApp/lib/src/main/jni/Foundation/VMPatch.h](VirtualApp/lib/src/main/jni/Foundation/VMPatch.h)
- [VirtualApp/lib/src/main/jni/fb/jni/Environment.cpp](VirtualApp/lib/src/main/jni/fb/jni/Environment.cpp)

</details>



This page documents the I/O redirection system in VirtualXposed, which creates a virtual file system environment for applications running within the VirtualApp container. I/O redirection is essential for app virtualization as it ensures apps can read and write files in isolated directories while maintaining proper functionality without modifying the host system.

For information about other virtualization components, see [Core Virtualization System](#2.1).

## Overview

The I/O redirection subsystem intercepts file system operations performed by applications running in the virtual environment, redirecting them to app-specific directories. This creates the illusion that apps are operating on real system paths while actually accessing isolated containers.

```mermaid
flowchart TD
    subgraph "Virtual App Process"
        App["Virtual App"]
        SystemCalls["File System Calls"]
    end
    
    subgraph "Native Layer"
        IOUniformer["IOUniformer"]
        SandboxFs["SandboxFs"]
        LibcHooks["libc function hooks"]
    end
    
    subgraph "Java Layer"
        NativeEngine["NativeEngine"]
        VirtualCore["VirtualCore"]
    end
    
    subgraph "File System"
        VirtualFS["App Virtual Directory"]
        HostFS["Host File System"]
        ForbiddenFS["Forbidden Paths"]
    end
    
    App -->|"open(), read(), write()"| SystemCalls
    SystemCalls --> LibcHooks
    
    VirtualCore -->|"enableIORedirect()"| NativeEngine
    NativeEngine -->|"nativeEnableIORedirect()"| IOUniformer
    
    IOUniformer -->|"hook_function()"| LibcHooks
    LibcHooks -->|"intercept"| SandboxFs
    
    SandboxFs -->|"KEEP"| HostFS
    SandboxFs -->|"MATCH"| VirtualFS
    SandboxFs -->|"FORBID"| ForbiddenFS
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:19-25](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:145-156]()

## Core Components

The I/O redirection system consists of three main components:

| Component | Language | Purpose |
|-----------|----------|---------|
| IOUniformer | C++ | Hooks low-level file system functions in libc.so |
| SandboxFs | C++ | Manages path relocation rules and performs path transformations |
| NativeEngine | Java | Provides Java interface to control the native redirection system |

### IOUniformer

The IOUniformer is the core component responsible for hooking file system operations at the native level. It intercepts calls to libc functions and redirects paths according to configured rules.

```mermaid
classDiagram
    class IOUniformer {
        +startUniformer(so_path, api_level, preview_api_level)
        +redirect(orig_path, new_path)
        +whitelist(path)
        +forbid(path)
        +init_env_before_all()
        +query(orig_path)
        +reverse(redirected_path)
    }
    
    class "Hooked Functions" {
        +fstatat64()
        +renameat()
        +unlinkat()
        +openat()
        +statfs()
        +execve()
        +chdir()
        +...other syscalls
    }
    
    IOUniformer --> "Hooked Functions" : hooks
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:509-537](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.h:28-43]()

### SandboxFs

SandboxFs handles the rules for path relocations, determining whether a path should be kept as-is, redirected to a virtual location, or blocked entirely.

```mermaid
classDiagram
    class SandboxFs {
        +relocate_path(path, result)
        +reverse_relocate_path(path)
        +add_keep_item(path)
        +add_forbidden_item(path)
        +add_replace_item(orig_path, new_path)
    }
    
    class PathItem {
        +char* path
        +bool is_folder
        +size_t size
    }
    
    class ReplaceItem {
        +char* orig_path
        +char* new_path
        +size_t orig_size
        +size_t new_size
        +bool is_folder
    }
    
    class RelocateResult {
        <<enumeration>>
        MATCH
        NOT_MATCH
        FORBID
        KEEP
    }
    
    SandboxFs --> PathItem : manages
    SandboxFs --> ReplaceItem : manages
    SandboxFs --> RelocateResult : returns
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:1-183](), [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.h:1-56]()

### NativeEngine (Java Interface)

NativeEngine provides Java methods to configure and control the I/O redirection system from the Java side of VirtualXposed.

```mermaid
classDiagram
    class NativeEngine {
        +static enableIORedirect()
        +static redirectDirectory(origPath, newPath)
        +static redirectFile(origPath, newPath)
        +static whitelist(path, directory)
        +static forbid(path)
        +static getRedirectedPath(redirectPath)
        +static resverseRedirectedPath(origPath)
    }
    
    class "Native Methods" {
        +nativeIORedirect(origPath, newPath)
        +nativeIOWhitelist(path)
        +nativeIOForbid(path)
        +nativeEnableIORedirect(selfSoPath, apiLevel, previewApiLevel)
        +nativeGetRedirectedPath(orgPath)
        +nativeReverseRedirectedPath(redirectedPath)
    }
    
    NativeEngine --> "Native Methods" : calls
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:81-143](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:211-225]()

## Path Redirection Workflow

The I/O redirection system uses a prioritized set of rules to determine how to handle each file system path:

1. Check against whitelist (keep items) - direct access to real files
2. Check against forbidden list - block access
3. Check against replacement list - redirect to virtual location
4. If no rules match, proceed with original path

```mermaid
flowchart TD
    Start["App accesses path"] --> CheckWhitelist["Check Whitelist"]
    CheckWhitelist -- "Match" --> OriginalPath["Use Original Path\n(KEEP)"]
    CheckWhitelist -- "No Match" --> CheckForbidden["Check Forbidden List"]
    CheckForbidden -- "Match" --> Denied["Access Denied\n(FORBID)"]
    CheckForbidden -- "No Match" --> CheckReplace["Check Replacement List"]
    CheckReplace -- "Match" --> Transform["Replace Path Prefix\n(MATCH)"]
    CheckReplace -- "No Match" --> OriginalPath2["Use Original Path\n(NOT_MATCH)"]
    
    Transform --> FinalPath["Final Virtual Path"]
    OriginalPath --> End["Execute Operation"]
    OriginalPath2 --> End
    FinalPath --> End
    Denied --> ReturnError["Return Error Code"]
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:94-130](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:127-144]()

## Hooked System Calls

The I/O redirection system hooks various file system functions in libc.so to intercept file operations:

| Function Name | Purpose | Hooked Implementation |
|---------------|---------|----------------------|
| fstatat64 | Get file status | Redirects path before checking file status |
| mknodat | Create special/regular file | Redirects path before creation |
| utimensat | Set file access/modification times | Redirects path before operation |
| fchownat | Change file owner and group | Redirects path before changing ownership |
| chroot | Change root directory | Redirects path before changing root |
| renameat | Rename a file | Redirects both old and new paths |
| unlinkat | Remove a file or directory | Redirects path before removal |
| symlinkat | Create a symbolic link | Redirects both old and new paths |
| linkat | Create a hard link | Redirects both old and new paths |
| mkdirat | Create a directory | Redirects path before directory creation |
| readlinkat | Read value of a symbolic link | Redirects path before reading link |
| truncate | Truncate a file to a specified length | Redirects path before truncation |
| chdir | Change working directory | Redirects path before changing directory |
| execve | Execute program | Redirects program path before execution |
| statfs64 | Get file system statistics | Redirects path before getting stats |

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:128-284](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:518-534]()

## Implementation Details

### Hooking Mechanism

The I/O redirection system uses function hooking to intercept libc functions:

```mermaid
flowchart TD
    EnableIORedirect["enableIORedirect()"] --> GetLibCHandle["Get libc.so handle"]
    GetLibCHandle --> HookFunctions["Hook file system functions"]
    HookFunctions --> SetupHooks["Replace original functions with redirected versions"]
    
    subgraph "Hook Example"
        OriginalFunction["Original fstatat64()"] --> HookedFunction["Hooked fstatat64()"]
        HookedFunction --> RelocatePath["relocate_path()"]
        RelocatePath --> CallOriginal["Call original syscall"]
    end
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:76-94](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:509-537]()

### Path Relocation Process

The core of the I/O redirection is the path relocation process:

1. Convert path to canonical form
2. Check against whitelist paths (KEEP)
3. Check against forbidden paths (FORBID)
4. Check against replacement paths (MATCH)
5. If no rules match, return original path (NOT_MATCH)

When a path is matched for replacement, the system:
1. Substitutes the matched prefix with its replacement
2. Preserves the remainder of the path
3. Returns the new path for the operation

Example:
```
Original path: /data/data/com.example.app/files/document.txt
Replacement rule: /data/data/com.example.app -> /data/user/0/virtual/data/app/com.example.app
Redirected path: /data/user/0/virtual/data/app/com.example.app/files/document.txt
```

Sources: [VirtualApp/lib/src/main/jni/Foundation/SandboxFs.cpp:94-130](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:81-119]()

### Initialization Process

The I/O redirection system is initialized when a virtualized app is started:

```mermaid
sequenceDiagram
    participant VC as VirtualCore
    participant NE as NativeEngine
    participant IOU as IOUniformer
    participant SFS as SandboxFs
    
    VC->>NE: enableIORedirect()
    NE->>NE: Get native library path
    NE->>IOU: nativeEnableIORedirect(soPath, apiLevel, previewApiLevel)
    IOU->>IOU: startUniformer(soPath, apiLevel, previewApiLevel)
    IOU->>IOU: dlopen("libc.so")
    IOU->>IOU: HOOK_SYMBOL for each file system function
    
    Note over NE,SFS: Configure redirection rules
    NE->>IOU: redirectDirectory(VESCAPE, "/")
    NE->>IOU: Various redirectFile() calls
    NE->>IOU: Various whitelist() calls
    NE->>IOU: Various forbid() calls
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:145-156](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:509-537]()

## Environment Variables

The I/O redirector uses environment variables to persist redirection rules across processes:

| Environment Variable Prefix | Purpose |
|---------------------------|---------|
| V_KEEP_ITEM_n | Paths that should not be redirected |
| V_FORBID_ITEM_n | Paths that are forbidden to access |
| V_REPLACE_ITEM_SRC_n | Original path to be replaced |
| V_REPLACE_ITEM_DST_n | Destination path to redirect to |
| V_SO_PATH | Path to the native library |
| V_API_LEVEL | Android API level |
| V_PREVIEW_API_LEVEL | Android preview API level |

These environment variables allow the redirection rules to be inherited by child processes, ensuring consistent virtualization across app components.

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:26-75](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:293-333]()

## Integration with VirtualXposed

I/O redirection is a fundamental component of VirtualXposed's app virtualization system. When a virtual app starts:

1. VirtualCore calls into NativeEngine to enable I/O redirection
2. App-specific directories are set up for redirection
3. Standard Android data directories are redirected to virtual locations
4. Certain system paths are whitelisted for direct access
5. Sensitive or protected paths may be forbidden

This system ensures that:
- Each virtual app has its own isolated storage
- Apps cannot access other apps' private data
- System integrity is maintained
- Virtual apps operate as if they were installed normally

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:145-156](), [VirtualApp/lib/src/main/java/com/lody/virtual/client/NativeEngine.java:81-143]()

## Special Handling

### execve Handling

The system provides special handling for the `execve` system call, which is used to execute programs. The implementation includes logic for:
- Handling dex2oat compilation commands
- Providing correct environment variables to child processes
- Ensuring proper redirection for executables

This enables proper execution of child processes within the virtual environment.

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:386-415]()

### dlopen Handling

The I/O redirection system also handles library loading through `dlopen`. When a virtualized app loads a library:
1. The library path is redirected if necessary
2. The system tracks loaded libraries
3. Special logic may be applied for certain libraries

This ensures that dynamic libraries are properly loaded from the virtual locations.

Sources: [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:418-455](), [VirtualApp/lib/src/main/jni/Foundation/IOUniformer.cpp:480-506]()

## Conclusion

The I/O redirection system is a critical component of VirtualXposed that enables app virtualization by creating isolated file system environments. Through a combination of:

- Native function hooking
- Path relocation rules
- Configurable whitelist and blacklist paths

VirtualXposed can run applications in a sandboxed environment that mimics a standard Android installation without requiring system modifications or root access. This system works transparently to the virtualized applications, allowing them to function normally while ensuring system security and isolation.

---

# Page: Notification Handling

# Notification Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java)

</details>



## Purpose and Scope

This document describes how VirtualXposed manages notifications from applications running in its virtual environment. It examines the notification interception mechanism, processing workflow, and configuration options that control notification behavior. For information about the overall app virtualization, see [Core Virtualization System](#2.1).

## Overview

In VirtualXposed, applications run in a sandboxed environment isolated from the host system. When these virtual applications generate notifications, VirtualXposed must intercept, process, and forward these notifications to the Android system notification service while maintaining the virtual context. This document outlines the architecture and implementation of this notification handling system.

## Configuration Options

VirtualXposed provides specific configuration flags related to notification handling:

```java
public static String NO_NOTIFICATION_FLAG = ".no_notification";
```

This constant, defined in [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java:37](), enables VirtualXposed to selectively disable notifications for specific virtual applications. When this flag is set for an application, its notifications are suppressed rather than being forwarded to the system.

## Notification Handling Architecture

### Notification Flow Diagram

```mermaid
graph TD
    VA["Virtual Application"] -->|"NotificationManager.notify()"| NSH["NotificationService Hook"]
    NSH -->|"Intercept notification call"| NP["Notification Processor"]
    NP -->|"Check application flags"| CF{"Is NO_NOTIFICATION_FLAG set?"}
    CF -->|"No"| MN["Process Notification"]
    CF -->|"Yes"| DN["Drop Notification"]
    MN -->|"Modify for virtual context"| FN["Forward Notification"]
    FN -->|"System call"| SNM["System NotificationManager"]
    SNM -->|"Display"| USER["User"]
```

Sources: [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java:37]()

### Component Interaction

```mermaid
sequenceDiagram
    participant VApp as "Virtual Application"
    participant VClient as "VClientImpl"
    participant ISM as "InvocationStubManager"
    participant NHook as "NotificationManager Hook"
    participant SysNoti as "System NotificationManager"
    
    VApp->>VClient: Create and show notification
    VClient->>ISM: Route system service call
    ISM->>NHook: Intercept notification request
    NHook->>NHook: Check app configuration flags
    alt NO_NOTIFICATION_FLAG not set
        NHook->>NHook: Process notification (add app info, modify content)
        NHook->>SysNoti: Forward to system notification service
        SysNoti->>User: Display notification
    else NO_NOTIFICATION_FLAG set
        NHook->>NHook: Suppress notification
    end
```

Sources: Inferred from high-level architecture and [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java:37]()

## Notification Processing

VirtualXposed performs several operations when handling notifications from virtual applications:

### Identity and Resource Management

```mermaid
graph TD
    ON["Original Notification"] -->|"Intercept"| NP["Notification Processor"]
    NP -->|"1. Identity"| IM["Add Virtual App Identity"]
    IM -->|"2. Resources"| RH["Process Resources/Icons"]
    RH -->|"3. Actions"| AH["Modify Click Actions"]
    AH -->|"4. Check"| PC["Permission Check"]
    PC -->|"If allowed"| MN["Modified Notification"]
    MN -->|"Forward"| SN["System Notification"]
```

The notification processor likely performs these key modifications:

1. **Package Identity Modification**: Adds metadata to identify the notification's source virtual application
2. **Resource Handling**: Ensures notification icons and resources are properly loaded from the virtual app's package
3. **Click Action Rewriting**: Modifies notification intents to properly route back to the virtual application when clicked
4. **Permission Verification**: Checks if the virtual application has appropriate permissions to show notifications

Sources: Inferred from general app virtualization principles and constants defined in [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java]()

## Special Cases Handling

### Privileged Applications

VirtualXposed defines certain applications as privileged in [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java:40-43](), which may receive special treatment for their notifications:

```java
public static final List<String> PRIVILEGE_APP = Arrays.asList(
        WECHAT_PACKAGE,
        EncodeUtils.decode("Y29tLnRlbmNlbnQubW9iaWxlcXE=")); // qq
```

These privileged applications (WeChat and QQ) might have different notification handling rules or optimizations compared to regular applications.

## Technical Challenges in Notification Virtualization

The notification virtualization system in VirtualXposed must address several technical challenges:

| Challenge | Description |
|-----------|-------------|
| Notification Identity | Ensuring notifications are properly identified as coming from a virtual app |
| Resource Access | Loading notification icons and other resources from the virtual app's package |
| Click Handling | Ensuring notification clicks are routed back to the correct virtual app |
| Notification Channels | Supporting Android's notification channel system in the virtual environment |
| Ongoing Notifications | Managing persistent notifications from virtual apps |

## Limitations

The notification handling system in VirtualXposed likely has these limitations:

1. Some notification features that require system-level access may not be fully supported
2. Notification delivery may have slight delays due to the additional processing
3. Apps that use custom notification implementations may experience compatibility issues
4. Notification interactions (replies, actions) might have limited functionality in some cases

Sources: Inferred from non-root virtualization constraints and [VirtualApp/lib/src/main/java/com/lody/virtual/client/env/Constants.java:37]()

---

# Page: Development Guide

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/build.gradle](VirtualApp/app/build.gradle)
- [VirtualApp/app/src/main/AndroidManifest.xml](VirtualApp/app/src/main/AndroidManifest.xml)
- [VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java](VirtualApp/app/src/main/java/io/virtualapp/home/NewHomeActivity.java)
- [VirtualApp/build.gradle](VirtualApp/build.gradle)
- [VirtualApp/gradle/wrapper/gradle-wrapper.properties](VirtualApp/gradle/wrapper/gradle-wrapper.properties)
- [VirtualApp/lib/build.gradle](VirtualApp/lib/build.gradle)
- [VirtualApp/lib/src/main/AndroidManifest.xml](VirtualApp/lib/src/main/AndroidManifest.xml)
- [VirtualApp/lib/src/main/aidl/android/net/wifi/IWifiScanner.aidl](VirtualApp/lib/src/main/aidl/android/net/wifi/IWifiScanner.aidl)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ActivityFixer.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/fixer/ActivityFixer.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/am/ActivityManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/mount/MountServiceStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/mount/MountServiceStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/wifi/WifiManagerStub.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/hook/proxies/wifi/WifiManagerStub.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubCP.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubCP.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubExcludeFromRecentActivity.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/StubExcludeFromRecentActivity.java)
- [VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/VASettings.java](VirtualApp/lib/src/main/java/com/lody/virtual/client/stub/VASettings.java)
- [VirtualApp/lib/src/main/res/values/strings.xml](VirtualApp/lib/src/main/res/values/strings.xml)

</details>



This page provides a detailed overview of the VirtualXposed build system, including how to compile the project from source, the structure of build files, and dependencies required. For information about creating Xposed modules compatible with VirtualXposed, see [Creating Compatible Modules](#7.2).

## Overview

VirtualXposed uses a Gradle-based build system with a multi-module architecture. The build system is configured to:

- Build specifically for 64-bit architectures (arm64-v8a and x86_64)
- Support multiple build variants (aosp and fdroid)
- Compile native C/C++ code via Android NDK
- Integrate with the Xposed framework via specialized libraries
- Apply appropriate app signing based on build configuration

### Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Tools"
        Gradle["Gradle 4.6"]
        AGP["Android Gradle Plugin 3.2.1"]
        NDK["Android NDK"]
    end
    
    subgraph "Project Modules"
        AppModule["app module"]
        LibModule["lib module"]
        LauncherModule["launcher module"]
        JNICode["Native C/C++ code"]
    end
    
    subgraph "Build Outputs"
        APK["VirtualXposed APK"]
        AAR["Library modules (.aar)"]
    end
    
    Gradle -->|"configures"| AGP
    AGP -->|"builds"| AppModule
    AGP -->|"builds"| LibModule
    AGP -->|"builds"| LauncherModule
    NDK -->|"compiles"| JNICode
    JNICode -->|"included in"| LibModule
    LibModule -->|"dependency"| AppModule
    LauncherModule -->|"dependency"| AppModule
    AppModule -->|"produces"| APK
```

Sources: [build.gradle](), [VirtualApp/app/build.gradle:20-73](), [VirtualApp/lib/build.gradle:3-37](), [VirtualApp/gradle/wrapper/gradle-wrapper.properties:1-7]()

## Project Structure

VirtualXposed consists of three main modules, each with its own build configuration:

| Module | Purpose | Main Package |
|--------|---------|-------------|
| app | User interface and application launcher | `io.virtualapp` |
| lib | Core virtualization functionality | `com.lody.virtual` |
| launcher | Custom launcher for virtual apps | - |

### Module Dependency Diagram

```mermaid
flowchart LR
    subgraph "Application Module"
        AppModule["app"]
        AppManifest["AndroidManifest.xml"]
        Activities["Activities (SplashActivity, NewHomeActivity, etc.)"]
    end
    
    subgraph "Core Library Module"
        LibModule["lib"]
        VirtualCore["VirtualCore"]
        VClientImpl["VClientImpl"]
        Hooks["Hook System"]
        NativeComponents["Native Components"]
    end
    
    subgraph "Third-Party Dependencies"
        ExposedCore["exposed-core (0.8.1)"]
        FreeReflection["free_reflection (3.0.1)"]
        Epic["epic (0.11.1)"]
        XposedAPI["exposed-xposedapi (0.4.6)"]
        SupportLibs["Android Support Libraries"]
        UILibs["UI Libraries (Glide, SwitchButton, etc.)"]
    end
    
    AppModule -->|"depends on"| LibModule
    AppModule -->|"depends on"| SupportLibs
    AppModule -->|"depends on"| UILibs
    LibModule -->|"depends on"| ExposedCore
    LibModule -->|"depends on"| FreeReflection
    LibModule -->|"depends on"| Epic
    LibModule -->|"depends on"| XposedAPI
```

Sources: [VirtualApp/app/build.gradle:75-103](), [VirtualApp/lib/build.gradle:39-54]()

## Build Configuration

### SDK Requirements

The project's SDK requirements are configured in the respective build.gradle files:

| Setting | App Module | Lib Module |
|---------|------------|------------|
| compileSdkVersion | 28 | 28 |
| buildToolsVersion | '28.0.3' | '28.0.3' |
| minSdkVersion | 21 | 21 |
| targetSdkVersion | 23 | 22 |
| Application ID | io.va.exposed64 | N/A |
| Version Code | 220 | 1 |
| Version Name | 0.22.0 | 1.0 |

Sources: [VirtualApp/app/build.gradle:20-36](), [VirtualApp/lib/build.gradle:3-17]()

### Build Variants

VirtualXposed is configured with two product flavors:

1. **aosp** - The standard build that includes AppCenter analytics
2. **fdroid** - A build variant suitable for distribution on F-Droid without proprietary dependencies

```mermaid
flowchart TD
    AppSource["Source Code"] --> BuildType
    
    subgraph "Build Types"
        BuildType{{"Build Type"}}
        Debug["Debug"]
        Release["Release"]
    end
    
    BuildType -->|"debug"| Debug
    BuildType -->|"release"| Release
    
    Debug --> Flavor
    Release --> Flavor
    
    subgraph "Product Flavors"
        Flavor{{"Product Flavor"}}
        AOSP["aosp"]
        FDroid["fdroid"]
    end
    
    Flavor -->|"aosp"| AOSP
    Flavor -->|"fdroid"| FDroid
    
    AOSP -->|"includes AppCenter"| FinalBuild
    FDroid -->|"no proprietary dependencies"| FinalBuild
    
    FinalBuild["Final APK"]
```

Sources: [VirtualApp/app/build.gradle:38-51](), [VirtualApp/app/build.gradle:89-91]()

## Native Code Integration

VirtualXposed includes native C/C++ code that is built using the NDK build system. The native code mainly supports the virtualization and hooking functionality.

### Native Build Configuration

The lib module configures the NDK build to compile native code for 64-bit architectures:

```mermaid
flowchart TD
    subgraph "Native Build Configuration"
        AndroidMk["src/main/jni/Android.mk"]
        NDKBuild["NDK Build"]
        ABIs["Supported ABIs"]
    end
    
    subgraph "Native Source Files"
        NativeSrc["C/C++ Source Files"]
        IOUniformer["IO Redirection"]
        VMPatch["VM Hooking"]
    end
    
    subgraph "Native Outputs"
        ARM64["arm64-v8a .so libraries"]
        X86_64["x86_64 .so libraries"]
    end
    
    AndroidMk -->|"defines build"| NDKBuild
    ABIs -->|"specifies"| ARM64
    ABIs -->|"specifies"| X86_64
    NativeSrc -->|"compiled by"| NDKBuild
    NDKBuild -->|"produces"| ARM64
    NDKBuild -->|"produces"| X86_64
    IOUniformer -->|"part of"| NativeSrc
    VMPatch -->|"part of"| NativeSrc
```

Sources: [VirtualApp/lib/build.gradle:12-16](), [VirtualApp/lib/build.gradle:24-28](), [VirtualApp/app/build.gradle:29-35]()

## Dependencies

### Main Dependencies

The project relies on several key dependencies:

#### App Module Dependencies
- Android Support Libraries (v27.1.1)
- Multidex support
- JDeferred for promises
- UI components (SwitchButton, AppCenter, etc.)
- Glide for image loading

#### Lib Module Dependencies
- Exposed Core (0.8.1) - The core Xposed implementation
- Free Reflection (3.0.1) - Reflection helper for Android P+
- Epic (0.11.1) - Method hooking library
- Exposed Xposed API (0.4.6) - Xposed framework API

Sources: [VirtualApp/app/build.gradle:75-103](), [VirtualApp/lib/build.gradle:39-54]()

## App Signing Configuration

VirtualXposed implements a flexible signing configuration that reads key information from a local.properties file:

```mermaid
flowchart TD
    LocalProps["local.properties"]
    KeystorePath["keystore.path"]
    KeystoreAlias["keystore.alias"]
    KeystorePwd["keystore.pwd"]
    KeystoreAliasPwd["keystore.alias_pwd"]
    SigningConfig["Signing Configuration"]
    
    LocalProps -->|"provides"| KeystorePath
    LocalProps -->|"provides"| KeystoreAlias
    LocalProps -->|"provides"| KeystorePwd
    LocalProps -->|"provides"| KeystoreAliasPwd
    
    KeystorePath -->|"used in"| SigningConfig
    KeystoreAlias -->|"used in"| SigningConfig
    KeystorePwd -->|"used in"| SigningConfig
    KeystoreAliasPwd -->|"used in"| SigningConfig
    
    SigningConfig -->|"applied to"| AospFlavor["aosp flavor (conditional)"]
```

The signing configuration is only applied to the aosp flavor if the keystore file exists:

```groovy
if (keyFile.exists()) {
    signingConfig signingConfigs.config
}
```

Sources: [VirtualApp/app/build.gradle:3-17](), [VirtualApp/app/build.gradle:42-45]()

## Building from Source

### Prerequisites

To build VirtualXposed from source, you'll need:

1. JDK 8
2. Android SDK with Build Tools 28.0.3
3. Android NDK
4. Gradle 4.6 (automatically downloaded by the wrapper)

### Build Commands

Clone the repository and run the following commands:

```
# Build the aosp debug variant
./gradlew assembleAospDebug

# Build the fdroid debug variant
./gradlew assembleFdroidDebug

# Build the release variant
./gradlew assembleAospRelease
```

For signing the release builds, you'll need to create a `local.properties` file in the project root with the following properties:

```
keystore.path=/path/to/your/keystore.jks
keystore.alias=your_alias
keystore.pwd=your_keystore_password
keystore.alias_pwd=your_key_password
```

Sources: [VirtualApp/app/build.gradle:11-18](), [VirtualApp/app/build.gradle:57-62](), [VirtualApp/app/build.gradle:63-66]()

## Build System Limitations and Notes

1. **64-bit Only Support**: VirtualXposed is configured to build only for 64-bit architectures (arm64-v8a, x86_64), which means it won't run on 32-bit devices.

2. **Lint Configuration**: The build system is configured to ignore lint errors in release builds to prevent build failures.

3. **Multidex Disabled**: In the app module, multidex is explicitly disabled, which means the app must keep its method count below the 65K limit.

4. **Build Tools Version**: The project uses a specific buildToolsVersion (28.0.3), which needs to be installed via the SDK Manager.

Sources: [VirtualApp/app/build.gradle:28](), [VirtualApp/app/build.gradle:67-72](), [VirtualApp/lib/build.gradle:29-36]()

---

# Page: Creating Compatible Modules

# Creating Compatible Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHINESE.md](CHINESE.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java](VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java)
- [VirtualApp/app/src/main/res/values-es/strings.xml](VirtualApp/app/src/main/res/values-es/strings.xml)
- [VirtualApp/app/src/main/res/values-fr/strings.xml](VirtualApp/app/src/main/res/values-fr/strings.xml)
- [VirtualApp/app/src/main/res/values-pt-rBR/strings.xml](VirtualApp/app/src/main/res/values-pt-rBR/strings.xml)
- [VirtualApp/app/src/main/res/values-ru/strings.xml](VirtualApp/app/src/main/res/values-ru/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml](VirtualApp/app/src/main/res/values-zh-rCN/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rTW/strings.xml](VirtualApp/app/src/main/res/values-zh-rTW/strings.xml)
- [VirtualApp/app/src/main/res/values/strings.xml](VirtualApp/app/src/main/res/values/strings.xml)
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml](VirtualApp/app/src/main/res/xml/settings_preferences.xml)

</details>



This document provides guidance for developers who want to create Xposed modules that are compatible with VirtualXposed. VirtualXposed allows users to use Xposed modules without requiring root access, but has certain limitations that module developers need to understand and work around. For information about building VirtualXposed from source, see [Build System](#7.1).

## Understanding VirtualXposed Architecture

VirtualXposed combines several technologies to provide Xposed functionality without root:

```mermaid
flowchart TD
    subgraph "VirtualXposed Framework"
        VA["VirtualApp"]
        Epic["Epic Library"]
        ExposedCore["Exposed Core"]
        ExposedAPI["Xposed API Implementation"]
    end

    subgraph "User Components"
        XposedModule["Xposed Module"]
        TargetApp["Target Application"]
    end

    subgraph "Interaction Flow"
        ModuleInit["Module Initialization"]
        HookRegistration["Method Hook Registration"]
        MethodExecution["Method Execution"]
        HookTriggering["Hook Triggering"]
    end

    VA --> Epic
    Epic --> ExposedCore
    ExposedCore --> ExposedAPI
    XposedModule --> ExposedAPI
    ExposedAPI --> HookRegistration
    TargetApp --> MethodExecution
    MethodExecution --> HookTriggering
    HookTriggering --> XposedModule
    ModuleInit --> XposedModule
```

Sources: 
- [README.md:5-12]()
- [CHINESE.md:5-11]()

## Key Limitations

When creating Xposed modules for VirtualXposed, you must be aware of two critical limitations:

1. **No System Modifications**: Modules cannot modify the Android system itself. They can only modify apps running inside VirtualXposed.
2. **No Resource Hooks**: Resource hooks (used by theming modules) are not supported.

These constraints make certain types of modules incompatible with VirtualXposed:

| Module Type | Compatibility | Reason |
|-------------|---------------|--------|
| System UI modification | ❌ Not Compatible | Requires system-level access |
| App behavior modification | ✅ Compatible | Works within VirtualXposed's domain |
| Theming modules | ❌ Not Compatible | Relies on resource hooks |
| Performance tweaks | ❌ Generally Not Compatible | Often requires system modification |
| Privacy/permission control | ✅ Compatible | Can modify app behavior |

Sources:
- [README.md:9-12]()
- [CHINESE.md:7-10]()

## Module Lifecycle in VirtualXposed

Understanding how your module integrates with VirtualXposed is essential for proper implementation:

```mermaid
sequenceDiagram
    participant User
    participant VirtualXposed
    participant XposedInstaller
    participant YourModule
    participant TargetApp

    User->>VirtualXposed: Install module APK
    VirtualXposed->>VirtualXposed: Process installation
    User->>VirtualXposed: Open XposedInstaller
    User->>XposedInstaller: Enable module
    XposedInstaller->>VirtualXposed: Record module activation
    User->>VirtualXposed: Install target app
    User->>VirtualXposed: Reboot VirtualXposed
    VirtualXposed->>YourModule: Initialize module
    YourModule->>VirtualXposed: Register hooks
    User->>VirtualXposed: Launch target app
    VirtualXposed->>TargetApp: Start application
    TargetApp->>VirtualXposed: Execute methods
    VirtualXposed->>YourModule: Trigger hooks
    YourModule->>TargetApp: Modify behavior
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:32-33]()
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml:32-33]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:107-121]()

## Module Development Guidelines

### Required Project Setup

To ensure compatibility with VirtualXposed, follow these setup guidelines:

1. **Target Compatible API Levels**: 
   - Support Android 5.0 (API 21) through Android 10.0 (API 29)
   - VirtualXposed doesn't support Android 11+ features yet

2. **Module Declaration**:
   - Properly declare your module in the manifest using standard Xposed metadata
   - Define applicable packages your module will modify

3. **Avoid System Dependencies**:
   - Don't rely on root access or system privileges
   - Don't use native libraries that require system installation

### Implementation Best Practices

For optimal compatibility and performance:

1. **Efficient Hook Implementation**:
   - Hook only what's necessary
   - Handle method returns carefully
   - Implement proper exception handling

2. **Focus on App Modifications**:
   - Target specific applications, not system components
   - Modify UI components through code, not resources

3. **Handle Dynamic Loading**:
   - Implement proper hook timing
   - Be aware that VirtualXposed's environment may load apps differently

4. **Permissions Handling**:
   - Remember that permissions are virtualized
   - Don't assume system-level permission controls

Sources:
- [README.md:54-57]()
- [VirtualApp/app/src/main/res/values/strings.xml:119-120]()
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml:114-115]()

## Module Installation Flow

For proper module operation, both developers and users need to understand the correct installation sequence:

```mermaid
flowchart TD
    Start["Start Module Development"] --> Develop["Develop Module"]
    Develop --> Test["Test on Regular Xposed"]
    Test --> Adapt["Adapt for VirtualXposed Limitations"]
    Adapt --> Package["Package APK"]
    Package --> InstallVXP["Install VirtualXposed"]
    InstallVXP --> InstallXI["Install Xposed Installer in VXP"]
    InstallXI --> InstallModule["Install Module in VXP"]
    InstallModule --> InstallTargetApp["Install Target App in VXP"]
    InstallTargetApp --> EnableModule["Enable Module in Xposed Installer"]
    EnableModule --> RebootVXP["Reboot VirtualXposed"]
    RebootVXP --> TestModule["Test Module Functionality"]
    TestModule --> Debug["Debug if Necessary"]
    Debug --> Release["Release Module"]
    
    classDef process fill:#ffffff,stroke:#333333,stroke-width:1px;
    class Start,Develop,Test,Adapt,Package,InstallVXP,InstallXI,InstallModule,InstallTargetApp,EnableModule,RebootVXP,TestModule,Debug,Release process;
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:32-33]()
- [VirtualApp/app/src/main/res/values/strings.xml:119-120]()
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml:32-33]()
- [README.md:26-32]()

## Testing Your Module

To properly test your module for VirtualXposed compatibility:

1. **Set up a testing environment**:
   - Install VirtualXposed
   - Install Xposed Installer in VirtualXposed
   - Install your module and target applications

2. **Progressive testing**:
   - Test basic functionality first
   - Add advanced features incrementally
   - Verify each component works as expected

3. **Edge case testing**:
   - Test with different Android versions
   - Test with various target app versions
   - Test concurrency with other modules

4. **Performance validation**:
   - Monitor memory usage
   - Check for slowdowns or UI lags
   - Ensure your module is resource-efficient

Sources:
- [README.md:42-51]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:107-121]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Module not loading | Module not enabled in Xposed Installer | Enable module and reboot VirtualXposed |
| Hooks not triggering | Target app not installed in VirtualXposed | Install the target app inside VirtualXposed |
| Resource-related crashes | Attempting to use resource hooks | Refactor code to avoid resource hooks |
| System-level features not working | Attempting to access system components | Limit scope to in-app modifications only |
| Compatibility issues with specific app versions | API changes in target app | Test with multiple versions, implement version checks |
| Performance problems | Excessive hooking | Optimize by hooking only necessary methods |

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:32-33]()
- [README.md:9-12]()
- [CHINESE.md:7-10]()

## Example Compatible Modules

Several modules have been confirmed to work well with VirtualXposed:

1. **XPrivacyLua**: Privacy management module
2. **MiXplorer**: File management module
3. **QX Module**: QQ enhancements
4. **WechatMagician**: WeChat enhancements
5. **YouTube AdAway**: YouTube ad blocking

Study these modules for examples of good practices. They generally follow these principles:

- Focus solely on modifying application behavior
- Avoid resource hooks completely
- Work within app boundaries without system modification
- Implement proper exception handling
- Use efficient hooking techniques

Sources:
- [CHINESE.md:37-61]()
- [README.md:54-57]()

## Distribution Recommendations

When distributing your VirtualXposed-compatible module:

1. **Clear documentation**:
   - Explicitly state VirtualXposed compatibility
   - Document any limitations specific to VirtualXposed
   - Provide installation instructions for VirtualXposed users

2. **Version control**:
   - Maintain separate versions if necessary
   - Track compatibility with VirtualXposed versions

3. **Support channels**:
   - Create specific support sections for VirtualXposed users
   - Address VirtualXposed-specific issues separately

4. **Staged rollout**:
   - Test with a limited user base first
   - Gather feedback about VirtualXposed compatibility
   - Iterate based on user experiences

Sources:
- [README.md:54-57]()
- [README.md:85-86]()

## Conclusion

Creating Xposed modules compatible with VirtualXposed requires understanding its unique environment and limitations. By focusing on application-level modifications, avoiding resource hooks, and following the guidelines outlined in this document, developers can create effective modules that work well within VirtualXposed's constraints.

Remember that VirtualXposed is constantly evolving, so stay informed about updates that might affect your module's compatibility.