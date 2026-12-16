<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 3 Client-Side Implementation · fetched 2026-11-16 -->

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

