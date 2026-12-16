<!-- source: DeepWiki mcp.deepwiki.com · repo ElderDrivers/EdXposed · page 5 Module Development · fetched 2026-11-16 -->

# Module Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkCstr.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/StartBootstrapServices.java)
- [xposed-bridge/build.gradle](xposed-bridge/build.gradle)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/util/MetaDataReader.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java](xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java)
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java](xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java)
- [xposed-bridge/src/main/java/pxb/android/ResConst.java](xposed-bridge/src/main/java/pxb/android/ResConst.java)
- [xposed-bridge/src/main/java/pxb/android/StringItem.java](xposed-bridge/src/main/java/pxb/android/StringItem.java)
- [xposed-bridge/src/main/java/pxb/android/StringItems.java](xposed-bridge/src/main/java/pxb/android/StringItems.java)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developing modules for the EdXposed framework. It covers the module structure, implementation of hooks, and how to use XSharedPreferences in your modules. For information about the internal hooking mechanisms used by EdXposed, see [Hooking Mechanisms](#4).

## Module Architecture and Lifecycle

A module in EdXposed is an Android application that interacts with the framework to modify the behavior of other applications or the system itself.

### Module Integration with EdXposed

Module integration with the EdXposed framework

```mermaid
graph TD
    subgraph "EdXposed Framework"
        XposedBridge["XposedBridge"]
        HookProvider["Hook Provider"]
        ModuleLoader["Module Loader"]
    end
    
    subgraph "Module Components"
        ModuleAPK["Module APK"]
        EntryClass["Entry Class"]
        Hooks["Method Hooks"]
        Prefs["Module Preferences"]
        XSharedPrefs["XSharedPreferences"]
    end
    
    ModuleAPK --> ModuleLoader
    ModuleLoader --> EntryClass
    EntryClass --> XposedBridge
    XposedBridge --> Hooks
    Hooks --> HookProvider
    Prefs --> XSharedPrefs
    
    subgraph "Target Application"
        TargetApp["Target App Process"]
        HookedMethod["Hooked Method"]
    end
    
    HookProvider --> HookedMethod
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:41-616]()

### Module Loading Process

Module loading and initialization flow

```mermaid
sequenceDiagram
    participant Zygote
    participant XposedInit as "XposedInit"
    participant ModuleAPK as "Module APK"
    participant Module as "Module Class"
    participant TargetApp as "Target Application"
    
    Zygote->>XposedInit: loadModules()
    XposedInit->>ModuleAPK: Read assets/xposed_init
    ModuleAPK-->>XposedInit: Entry class names
    XposedInit->>Module: Load module class
    XposedInit->>Module: Check interfaces
    
    alt implements IXposedHookZygoteInit
        XposedInit->>Module: initZygote(startupParam)
    end
    
    alt implements IXposedHookLoadPackage
        XposedInit->>XposedBridge: hookLoadPackage(callback)
    end
    
    alt implements IXposedHookInitPackageResources
        XposedInit->>XposedBridge: hookInitPackageResources(callback)
    end
    
    Note over TargetApp: Later, when app launches
    TargetApp->>XposedBridge: App process starts
    XposedBridge->>Module: handleLoadPackage(lpparam)
    Module->>TargetApp: Apply hooks
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:326-362]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()

## Module Structure and Requirements

### Required Files and Manifest Entries

A module requires specific files and manifest entries to be recognized by EdXposed:

1. **AndroidManifest.xml metadata**:
   ```xml
   <meta-data android:name="xposedmodule" android:value="true" />
   <meta-data android:name="xposedminversion" android:value="93" />
   <meta-data android:name="xposeddescription" android:value="Your module description" />
   ```

2. **Optional metadata for preferences**:
   ```xml
   <meta-data android:name="xposedsharedprefs" android:value="true" />
   <meta-data android:name="xposedmigrateprefs" android:value="true" />
   ```

3. **Entry point file**:
   Create an `assets/xposed_init` file that contains the fully qualified class names of your module's entry points (one per line).

The metadata is read by the framework's `MetaDataReader` class, which parses the APK's manifest and extracts the relevant metadata entries.

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:437-451]()
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:64-80]()
- [com/elderdrivers/riru/edxp/util/MetaDataReader.java:18-120]()

### Module Detection and Loading

EdXposed identifies modules by scanning the `assets/xposed_init` file in the APK. When a module is loaded:

1. The framework reads the `xposed_init` file to get entry class names
2. It loads each class and checks if it implements any Xposed interfaces
3. For valid module classes, it creates an instance and registers appropriate callbacks
4. Depending on the interfaces implemented, callbacks will be called at different stages

| Interface | Trigger Point | Purpose |
| --- | --- | --- |
| `IXposedHookZygoteInit` | Zygote initialization | Early system initialization, affect all apps |
| `IXposedHookLoadPackage` | App process creation | Hook into specific app processes |
| `IXposedHookInitPackageResources` | Resource initialization | Modify app resources |

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/LoadedApkGetCL.java:34-75]()

## Implementing Module Functionality

### Entry Point Interfaces

Your module must implement at least one of these interfaces:

1. `IXposedHookLoadPackage`: Most commonly used interface. Triggered when an app is loaded.
   ```java
   public class MyModule implements IXposedHookLoadPackage {
       @Override
       public void handleLoadPackage(XC_LoadPackage.LoadPackageParam lpparam) throws Throwable {
           if (lpparam.packageName.equals("target.package")) {
               // Hook methods in the target package
           }
       }
   }
   ```

2. `IXposedHookZygoteInit`: Called during Android's Zygote initialization.
   ```java
   public class MyModule implements IXposedHookZygoteInit {
       @Override
       public void initZygote(StartupParam startupParam) throws Throwable {
           // Code that affects all apps
       }
   }
   ```

3. `IXposedHookInitPackageResources`: Called when a package's resources are initialized.
   ```java
   public class MyModule implements IXposedHookInitPackageResources {
       @Override
       public void handleInitPackageResources(InitPackageResourcesParam resparam) throws Throwable {
           if (resparam.packageName.equals("target.package")) {
               // Modify resources
           }
       }
   }
   ```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:461-501]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:403-407]()

### Hooking Methods

The primary function of most modules is to hook into methods of target applications. EdXposed provides several ways to hook methods:

Method Hooking Architecture:

```mermaid
graph TD
    subgraph "Module Code"
        findAndHookMethod["findAndHookMethod()"]
        XC_MethodHook["XC_MethodHook"]
        beforeHooked["beforeHookedMethod()"]
        afterHooked["afterHookedMethod()"]
    end
    
    subgraph "XposedBridge"
        hookMethod["hookMethod()"]
        handleHookedMethod["handleHookedMethod()"]
    end
    
    subgraph "Hook Provider"
        hookMethodNative["hookMethodNative()"]
        invokeOriginal["invokeOriginalMethod()"]
    end
    
    subgraph "Target App"
        OriginalMethod["Original Method"]
    end
    
    findAndHookMethod --> hookMethod
    XC_MethodHook --> beforeHooked
    XC_MethodHook --> afterHooked
    hookMethod --> hookMethodNative
    hookMethodNative -.-> OriginalMethod
    OriginalMethod -.-> handleHookedMethod
    handleHookedMethod --> beforeHooked
    beforeHooked --> invokeOriginal
    invokeOriginal --> OriginalMethod
    OriginalMethod --> afterHooked
```

#### Using XposedHelpers for Hooking

The `XposedHelpers` class provides convenient methods for finding and hooking methods:

```java
// Hook a specific method
XposedHelpers.findAndHookMethod(
    "com.target.app.ClassName",   // Target class name
    lpparam.classLoader,          // ClassLoader of the target app
    "methodName",                 // Method name to hook
    String.class, int.class,      // Parameter types
    new XC_MethodHook() {         // Hook callback
        @Override
        protected void beforeHookedMethod(MethodHookParam param) throws Throwable {
            // Code to run before the original method
            
            // Access/modify parameters
            String arg0 = (String) param.args[0];
            param.args[0] = "modified value";
            
            // Skip original method and return custom value
            param.setResult("custom result");
            param.returnEarly = true;
        }
        
        @Override
        protected void afterHookedMethod(MethodHookParam param) throws Throwable {
            // Code to run after the original method
            
            // Access the original result
            Object originalResult = param.getResult();
            
            // Modify the result
            param.setResult("modified result");
            
            // Handle exceptions from the original method
            if (param.hasThrowable()) {
                Throwable thrown = param.getThrowable();
                param.setThrowable(new RuntimeException("Wrapped: " + thrown.getMessage()));
            }
        }
    }
);
```

#### Hooking Constructors

```java
// Hook a constructor
XposedHelpers.findAndHookConstructor(
    "com.target.app.ClassName",
    lpparam.classLoader,
    String.class, int.class,  // Constructor parameter types
    new XC_MethodHook() {
        // Implementation
    }
);
```

#### Hooking All Methods or Constructors

```java
// First, get the target class
Class<?> targetClass = XposedHelpers.findClass(
    "com.target.app.ClassName", 
    lpparam.classLoader
);

// Hook all methods with a specific name
XposedBridge.hookAllMethods(
    targetClass,
    "methodName",
    new XC_MethodHook() {
        // Implementation
    }
);

// Hook all constructors
XposedBridge.hookAllConstructors(
    targetClass,
    new XC_MethodHook() {
        // Implementation
    }
);
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:194-248]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:282-303]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:307-392]()

## Using XSharedPreferences

The `XSharedPreferences` class provides a way for modules to read their preferences across process boundaries, allowing the module's hook code to access settings configured in the module's UI.

Preferences Architecture:

```mermaid
graph TD
    subgraph "Module UI Process"
        ModuleActivity["Module Activity"]
        StandardPrefs["SharedPreferences"]
    end
    
    subgraph "Target App Process"
        ModuleHook["Module Hook Code"]
        XSharedPrefs["XSharedPreferences"]
    end
    
    subgraph "Storage"
        OldPath["Standard Prefs Path<br>/data/data/pkg/shared_prefs"]
        NewPath["EdXposed Prefs Path<br>/data/user_de/0/pkg"]
    end
    
    ModuleActivity --> StandardPrefs
    StandardPrefs --> OldPath
    
    XSharedPrefs --> NewPath
    
    ModuleHook --> XSharedPrefs
    
    OldPath -.-> |"If xposedmigrateprefs=true"| NewPath
```

### Basic Usage

```java
// Create an instance with your package name
XSharedPreferences prefs = new XSharedPreferences("your.package.name");

// Make it world-readable (needed for some Android versions)
prefs.makeWorldReadable();

// Read preferences
boolean enabled = prefs.getBoolean("key_enabled", false);
String value = prefs.getString("key_value", "default");
int number = prefs.getInt("key_number", 0);
Set<String> stringSet = prefs.getStringSet("key_set", null);

// Reload preferences if they might have changed
prefs.reload();
```

### Modern Preferences Support

For newer modules (with `xposedminversion` > 92 or with the `xposedsharedprefs` metadata tag), EdXposed provides enhanced preference handling:

1. Add this metadata to your manifest:
   ```xml
   <meta-data android:name="xposedsharedprefs" android:value="true" />
   ```

2. EdXposed will automatically redirect your preferences to a special location that's accessible to your module's hooks.

3. To migrate existing preferences to the new location, add:
   ```xml
   <meta-data android:name="xposedmigrateprefs" android:value="true" />
   ```

4. Your module's hook code can still use `XSharedPreferences` as before, but with improved security and reliability.

### Detecting Changes

You can register a listener to be notified of preference changes:

```java
XSharedPreferences prefs = new XSharedPreferences("your.package.name");
prefs.registerOnSharedPreferenceChangeListener(new OnSharedPreferenceChangeListener() {
    @Override
    public void onSharedPreferenceChanged(SharedPreferences sharedPreferences, String key) {
        // Handle preference change
        // Note: key will be null; you need to reload all preferences
        if (sharedPreferences.getBoolean("key_enabled", false)) {
            // Feature is now enabled
        }
    }
});

// Don't forget to unregister when done
prefs.unregisterOnSharedPreferenceChangeListener(listener);
```

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XSharedPreferences.java:40-558]()
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/_hooker/impl/HandleBindApp.java:85-124]()

## Best Practices and Tips

### Error Handling

Always use try/catch blocks to prevent crashes in the target application:

```java
try {
    // Your hooking code
} catch (Throwable t) {
    // Log the error but don't crash the app
    XposedBridge.log("Error in MyModule: " + t.getMessage());
}
```

### Compatibility Checks

Verify Android version and app version before applying hooks:

```java
if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
    // Oreo-specific hooks
} else {
    // Pre-Oreo hooks
}

// Check target app version
PackageInfo pkgInfo = context.getPackageManager().getPackageInfo(packageName, 0);
if (pkgInfo.versionCode >= TARGET_VERSION) {
    // Version-specific hooks
}
```

### Logging

Use `XposedBridge.log()` for debugging:

```java
// Log a message
XposedBridge.log("MyModule: " + someVariable);

// Log an exception
try {
    // Code that might throw
} catch (Throwable t) {
    XposedBridge.log(t);
}
```

### Performance Considerations

1. Only hook what you need
2. Avoid expensive operations in frequently called hooks
3. Use early returns when possible
4. Keep shared preferences access to a minimum

### Security and Privacy

1. Don't collect or transmit sensitive user data
2. Use the modern preferences system with `xposedsharedprefs`
3. Handle user data securely
4. Clearly document what your module modifies

Sources:
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedBridge.java:160-177]()
- [xposed-bridge/src/main/java/de/robv/android/xposed/XposedInit.java:398-515]()

---

