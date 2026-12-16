<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 2 System Architecture · fetched 2026-11-16 -->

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

