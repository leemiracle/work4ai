<!-- source: DeepWiki mcp.deepwiki.com · repo ElderDrivers/EdXposed · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java)
- [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java](edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java)
- [edxp-core/src/main/cpp/main/include/utils.h](edxp-core/src/main/cpp/main/include/utils.h)
- [edxp-core/src/main/cpp/main/src/config_manager.cpp](edxp-core/src/main/cpp/main/src/config_manager.cpp)
- [edxp-core/src/main/cpp/main/src/config_manager.h](edxp-core/src/main/cpp/main/src/config_manager.h)
- [edxp-core/src/main/cpp/main/src/edxp_context.cpp](edxp-core/src/main/cpp/main/src/edxp_context.cpp)
- [edxp-core/src/main/cpp/main/src/edxp_context.h](edxp-core/src/main/cpp/main/src/edxp_context.h)
- [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp](edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp)
- [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java](xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java)

</details>



This page provides a technical overview of the internal architecture of EdXposed, explaining how its various components work together to enable Xposed framework functionality on Android 8.0+ without modifying the system image. This document focuses on the core systems that power EdXposed rather than how to use it (for installation instructions, see [Installation and Setup](#2)).

## Core Components Overview

EdXposed's architecture is built around several key components that work together to enable runtime method hooking and module management.

```mermaid
graph TD
    subgraph "System Integration Layer"
        Magisk["Magisk"] --> Riru["Riru Module"]
        Riru --> |"injects into"| Zygote["Zygote Process"]
        Zygote --> |"forks"| AppProcesses["App Processes"]
    end
    
    subgraph "EdXposed Core Components"
        Riru --> EdXposed["EdXposedManager"]
        EdXposed --> ConfigManager["ConfigManager"]
        EdXposed --> Context["Context"]
        EdXposed --> HookProvider["HookProvider Interface"]
        
        HookProvider --> YahfaProvider["YahfaHookProvider"]
        HookProvider --> SandhookProvider["SandhookProvider"]
        
        Context --> ModuleLoader["Module Loading"]
        ModuleLoader --> XposedBridge["XposedBridge API"]
    end
    
    subgraph "Configuration System"
        ConfigManager --> Whitelist["App Whitelist"]
        ConfigManager --> Blacklist["App Blacklist"]
        ConfigManager --> ModuleList["Module List"]
        ConfigManager --> ModuleScope["Module Scopes"]
    end
    
    AppProcesses <--> |"hooks applied to"| XposedBridge
```

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp](), [edxp-core/src/main/cpp/main/src/config_manager.h]()

## Configuration System

The `ConfigManager` class is a central component that manages all configuration data for EdXposed on a per-user basis.

```mermaid
classDiagram
    class ConfigManager {
        -static std::unordered_map~uid_t, ConfigManager*~ instances_
        -static uid_t current_user_
        -static filesystem::path misc_path_
        -static vector~filesystem::path~ inject_dex_paths_
        
        -uid_t user_
        -filesystem::path data_path_prefix_
        -filesystem::path base_config_path_
        -bool initialized_
        -string installer_pkg_name_
        -bool white_list_enable_
        -bool resources_hook_enabled_
        -bool no_module_log_enabled_
        -bool selinux_enforcing_
        -unordered_set~string~ white_list_
        -unordered_set~string~ black_list_
        -unordered_map modules_list_
        
        +static ConfigManager* GetInstance()
        +static void SetCurrentUser(uid_t)
        +static std::filesystem::path GetFrameworkPath()
        +IsAppNeedHook(string) bool
        +GetAppModuleList(string) vector~string~
        +IsInstaller(string) bool
        +GetConfigPath(string) auto
        +GetPrefsPath(string) auto
        +IsInitialized() bool
    }
```

The configuration system manages:

1. **Per-user configuration**: Each Android user has a separate configuration instance
2. **App filtering**: Controls which apps get hooked through blacklists or whitelists
3. **Module management**: Tracks installed modules and their scope (which apps they target)
4. **Preference paths**: Manages paths for module preferences via XSharedPreferences
5. **Framework options**: Various system-wide settings like resource hooking

Key files and directories managed by `ConfigManager`:

| Path | Purpose |
|------|---------|
| `/data/misc/$misc_path/$uid/conf/` | Configuration files |
| `/data/misc/$misc_path/$uid/prefs/` | Module preferences |
| `/data/misc/$misc_path/$uid/log/` | Log files |
| `.../conf/whitelist/` | Apps that should be hooked (whitelist mode) |
| `.../conf/blacklist/` | Apps that should not be hooked (blacklist mode) |
| `.../conf/modules.list` | List of installed module APK paths |
| `.../conf/$module_pkg_name.conf` | Module scope configuration |

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:86-103](), [edxp-core/src/main/cpp/main/src/config_manager.h:18-159]()

## Context Management System

The `Context` class is responsible for managing the runtime environment and initialization of EdXposed.

```mermaid
classDiagram
    class Context {
        -static unique_ptr~Context~ instance_
        -bool initialized_
        -Variant variant_
        -jobject inject_class_loader_
        -jclass entry_class_
        -jstring app_data_dir_
        -jstring nice_name_
        -JavaVM* vm_
        -jclass class_linker_class_
        -jmethodID post_fixup_static_mid_
        -bool skip_
        -vector~vector~signed char~~ dexes
        -vector~string~ app_modules_list_
        
        +static Context* GetInstance()
        +static unique_ptr~Context~ ReleaseInstance()
        +PrepareJavaEnv(JNIEnv*)
        +OnNativeForkAndSpecializePre(...)
        +OnNativeForkAndSpecializePost(...)
        +OnNativeForkSystemServerPre(...)
        +OnNativeForkSystemServerPost(...)
        +CallOnPostFixupStaticTrampolines(void*)
        +FindClassFromLoader(JNIEnv*, string)
        +GetAppModulesList() auto
    }
```

Key responsibilities of the `Context` class:

1. **Zygote process hooks**: Intercepts app process creation through Riru's callbacks
2. **Dex injection**: Loads EdXposed's own dex files into new processes
3. **Environment preparation**: Sets up the Java environment for hooking
4. **Module loading**: Determines which modules apply to an app and loads them
5. **App filtering**: Checks if an app should be hooked based on configurations
6. **Variant management**: Handles different hooking implementations (YAHFA/SandHook)

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:37-441](), [edxp-core/src/main/cpp/main/src/edxp_context.h:19-124]()

## Initialization Flow

The following sequence diagram shows how EdXposed initializes and hooks into app processes:

```mermaid
sequenceDiagram
    participant Zygote as "Zygote Process"
    participant Riru as "Riru Module"
    participant Context as "EdXposed Context"
    participant ConfigManager as "ConfigManager"
    participant App as "App Process"
    participant Modules as "Xposed Modules"
    
    Zygote->>Riru: Load Riru
    Riru->>Context: Initialize EdXposed
    Context->>ConfigManager: Init()
    ConfigManager->>ConfigManager: Load configuration paths
    
    Note over Zygote,App: App Launch Process
    
    Zygote->>Riru: Pre-fork callback
    Riru->>Context: OnNativeForkAndSpecializePre
    Context->>ConfigManager: SetCurrentUser
    Context->>ConfigManager: GetAppModuleList
    Context->>Context: Check if app needs hooks
    
    alt App needs to be hooked
        Context->>Context: PreLoadDex(InjectDexPaths)
        Context->>ConfigManager: EnsurePermission
    end
    
    Zygote->>App: Fork process
    
    Zygote->>Riru: Post-fork callback
    Riru->>Context: OnNativeForkAndSpecializePost
    
    alt App needs to be hooked
        Context->>Context: InstallInlineHooks
        Context->>Context: PrepareJavaEnv
        Context->>Context: InjectDexAndInit
        Context->>App: Apply hooks via XposedBridge
        App->>Modules: Load and initialize modules
        Modules->>App: Register method hooks
    end
```

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:386-439](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp:206-320]()

## Module Management

EdXposed has a sophisticated module management system that controls which modules are loaded for each app.

```mermaid
graph TD
    subgraph "Module Loading System"
        ConfigManager["ConfigManager"] --> |"reads"| ModulesList["modules.list"]
        ConfigManager --> |"parses"| ModuleScopes["Module Scope Configs"]
        ConfigManager --> |"generates"| AppModuleList["App-specific Module List"]
        
        ModulesList --> |"contains"| ModulePaths["Module APK Paths"]
        ModuleScopes --> |"contains"| TargetApps["Target App Packages"]
        
        Context["Context"] --> |"uses"| AppModuleList
        Context --> |"injects"| EDDexFiles["EdXposed Dex Files"]
        Context --> |"loads"| ModuleDexes["Module Code"]
        
        ModuleDexes --> |"uses"| XposedBridge["XposedBridge API"]
        XposedBridge --> |"calls"| HookProvider["Hook Provider"]
    end
```

Key aspects of module management:

1. **Module listing**: EdXposed reads the list of installed modules from `modules.list`
2. **Module scoping**: Each module can specify which apps it should affect
3. **Per-app filtering**: EdXposed generates a specific list of modules for each app
4. **Permissions**: EdXposed ensures proper permissions for module preferences

The module loading process:
1. When an app is launched, EdXposed checks if it needs to be hooked
2. If yes, it determines which modules apply to this app
3. It injects its own dex files into the process
4. It loads the relevant modules
5. Modules register method hooks via the XposedBridge API
6. EdXposed applies these hooks using its hooking mechanism

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:213-255](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:257-264](), [edxp-core/src/main/cpp/main/src/edxp_context.cpp:57-188]()

## Hooking Implementation

EdXposed supports two different hooking mechanisms: YAHFA and SandHook.

```mermaid
graph TD
    subgraph "Hook Provider System"
        XposedBridge["XposedBridge"] --> |"uses"| HookProvider["BaseHookProvider"]
        HookProvider --> YahfaProvider["YahfaHookProvider"]
        HookProvider --> SandhookProvider["SandhookProvider"]
        
        YahfaProvider --> |"uses"| YAHFA["YAHFA Implementation"]
        SandhookProvider --> |"uses"| SandHook["SandHook Implementation"]
        
        YAHFA --> |"hooks"| ArtMethod["ART Method Structures"]
        SandHook --> |"hooks"| ArtMethod
        
        XposedBridge --> |"manages"| XC_MethodHook["XC_MethodHook Callbacks"]
        XC_MethodHook --> |"before/after"| OriginalMethod["Original Method"]
    end
```

Key characteristics of the hooking system:

1. **Abstraction layer**: The `BaseHookProvider` interface allows switching between implementations
2. **YAHFA variant**: "Yet Another Hook Framework for Android" uses direct method replacement
3. **SandHook variant**: Alternative implementation with potentially different compatibility
4. **Dynamic selection**: Users can choose which variant to use based on their device compatibility
5. **ART integration**: Both mechanisms hook into the Android Runtime (ART) method structures
6. **Callback system**: Uses the standard Xposed callback mechanism with before/after hooks

Sources: [edxp-core/src/main/cpp/main/src/edxp_context.cpp:131-160](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/hooker/XposedInstallerHooker.java:36-47]()

## Configuration Java Interface

EdXposed provides a Java interface to access the native configuration system:

```mermaid
classDiagram
    class EdxpConfig {
        <<interface>>
        +getConfigPath(String) String
        +getDataPathPrefix() String
        +getInstallerPackageName() String
        +getLibSandHookName() String
        +isNoModuleLogEnabled() boolean
        +isResourcesHookEnabled() boolean
        +isSELinuxEnforced() boolean
        +isBlackWhiteListMode() boolean
        +getModulesList() String
    }
    
    class BaseEdxpConfig {
        +getConfigPath(String) String
        +getDataPathPrefix() String
        +getInstallerPackageName() String
        +getLibSandHookName() String
        +isNoModuleLogEnabled() boolean
        +isResourcesHookEnabled() boolean
        +isSELinuxEnforced() boolean
        +isBlackWhiteListMode() boolean
        +getModulesList() String
    }
    
    class ConfigManager {
        +static boolean isBlackWhiteListEnabled()
        +static boolean isNoModuleLogEnabled()
        +static boolean isResourcesHookEnabled()
        +static boolean isSELinuxEnforced()
        +static String getInstallerPackageName()
        +static String getLibSandHookName()
        +static String getConfigPath(String)
        +static String getPrefsPath(String)
        +static String getCachePath(String)
        +static String getBaseConfigPath()
        +static String getDataPathPrefix()
        +static String getModulesList()
    }
    
    EdxpConfig <|.. BaseEdxpConfig : implements
    BaseEdxpConfig --> ConfigManager : uses
```

This Java interface allows modules and the EdXposed Manager app to interact with the native configuration system. Native methods in `ConfigManager` are exposed as JNI functions that communicate with the C++ `ConfigManager` class.

Sources: [xposed-bridge/src/main/java/com/elderdrivers/riru/edxp/config/EdxpConfig.java:1-22](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/BaseEdxpConfig.java:1-49](), [edxp-common/src/main/java/com/elderdrivers/riru/edxp/config/ConfigManager.java:1-57](), [edxp-core/src/main/cpp/main/src/jni/edxp_config_manager.cpp:10-98]()

## Storage Structure

EdXposed organizes its data in a specific directory structure:

| Path | Purpose |
|------|---------|
| `/data/adb/edxp/misc_path` | Path to find the actual configuration directory |
| `/data/misc/$misc_path/` | Base directory for all EdXposed data |
| `/data/misc/$misc_path/$uid/` | User-specific data directory |
| `/data/misc/$misc_path/$uid/conf/` | Configuration files |
| `/data/misc/$misc_path/$uid/prefs/` | Module preferences for XSharedPreferences |
| `/data/misc/$misc_path/$uid/log/` | Log files |
| `/data/misc/$misc_path/framework/` | Framework files including hook implementations |

Each user on the device has their own separate configuration directory to ensure proper isolation between users.

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:24-83](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:352-370]()

## Permission Management

EdXposed implements a sophisticated permission system to ensure proper access to configuration files:

```mermaid
graph TD
    subgraph "EdXposed Permission System"
        ConfigManager["ConfigManager"] --> |"calls"| EnsurePermission["EnsurePermission()"]
        
        EnsurePermission --> |"for modules"| ModulePerms["Set module prefs permissions"]
        EnsurePermission --> |"for installer"| InstallerPerms["Set config dir permissions"]
        
        ModulePerms --> |"sets owner to"| AppUid["App UID"]
        ModulePerms --> |"sets permission"| PermFlag771["Permission 771"]
        
        InstallerPerms --> |"sets owner to"| InstallerUid["Installer UID"]
        InstallerPerms --> |"sets permission"| PermFlag770["Permission 770"]
    end
```

The permission system ensures:

1. Module preferences directories (`prefs/$pkg_name/`) are owned by the respective app and have permission 771
2. Configuration directories (`conf/`) are owned by the installer app and have permission 770
3. Log directories (`log/`) are accessible by the installer app
4. Base directories have the proper permissions for system access

This permission system enables the XSharedPreferences functionality, allowing modules to share preferences across different apps, while maintaining proper security isolation.

Sources: [edxp-core/src/main/cpp/main/src/config_manager.cpp:304-350](), [edxp-core/src/main/cpp/main/src/config_manager.cpp:24-83]()

## Conclusion

EdXposed's core architecture is designed for flexibility, modularity, and compatibility with modern Android versions. It uses a sophisticated system to manage configurations, modules, and hooks, while providing different implementation variants to ensure maximum device compatibility.

The key strengths of this architecture include:
1. Per-user configuration isolation
2. Fine-grained module scoping
3. Minimal-invasive hooking through Riru
4. Multiple hooking implementations for compatibility
5. Secure permission management

This design allows EdXposed to provide Xposed framework functionality on Android 8.0+ without requiring system image modifications, making it more accessible and compatible across different devices.

---

