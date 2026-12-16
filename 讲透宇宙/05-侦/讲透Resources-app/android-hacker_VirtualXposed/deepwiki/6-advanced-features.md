<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 6 Advanced Features · fetched 2026-11-16 -->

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

