<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 1 Overview · fetched 2026-11-16 -->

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

