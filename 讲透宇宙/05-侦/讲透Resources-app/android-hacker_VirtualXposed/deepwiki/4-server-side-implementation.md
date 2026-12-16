<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 4 Server-Side Implementation · fetched 2026-11-16 -->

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

