<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 9 Environment Information · fetched 2026-11-16 -->

# Environment Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/environment.ts](agent/src/generic/environment.ts)
- [agent/src/lib/interfaces.ts](agent/src/lib/interfaces.ts)
- [objection/commands/device.py](objection/commands/device.py)
- [objection/commands/frida_commands.py](objection/commands/frida_commands.py)
- [objection/commands/jobs.py](objection/commands/jobs.py)
- [objection/state/device.py](objection/state/device.py)
- [objection/utils/helpers.py](objection/utils/helpers.py)
- [tests/commands/test_frida_commands.py](tests/commands/test_frida_commands.py)

</details>



## Purpose and Scope

This document describes the Environment Information system in objection, which allows security researchers to retrieve important information about the mobile device environment. This includes operating system details, application directories, and other platform-specific information that is valuable for understanding the execution context of a mobile application. The Environment Information system provides essential paths and system details that serve as a foundation for many other operations in objection.

## System Overview

The Environment Information system is implemented in objection's device command module and provides platform-specific information for both iOS and Android environments.

```mermaid
graph TD
    User["User"] -->|"executes 'env' command"| CLI["CLI"]
    CLI -->|"processes command"| GetEnv["get_environment()"]
    GetEnv -->|"if iOS"| GetIOSEnv["_get_ios_environment()"]
    GetEnv -->|"if Android"| GetAndroidEnv["_get_android_environment()"]
    GetIOSEnv -->|"calls"| APIiOS["env_ios_paths() API"]
    GetAndroidEnv -->|"calls"| APIAndroid["env_android_paths() API"]
    APIiOS -->|"returns paths dictionary"| Format1["Format with tabulate()"]
    APIAndroid -->|"returns paths dictionary"| Format2["Format with tabulate()"]
    Format1 -->|"display table"| User
    Format2 -->|"display table"| User
```

**Diagram: Command Flow for Environment Information Retrieval**

Sources: [objection/commands/device.py:8-24]()

## Implementation Details

The Environment Information system consists of three main functions:

| Function | Purpose |
|----------|---------|
| `get_environment()` | Main entry point that determines platform and calls appropriate function |
| `_get_ios_environment()` | Retrieves and displays iOS-specific path information |
| `_get_android_environment()` | Retrieves and displays Android-specific path information |

```mermaid
graph TD
    subgraph "Device Module"
        GetEnvFunc["get_environment()"]
        GetIOSEnvFunc["_get_ios_environment()"]
        GetAndroidEnvFunc["_get_android_environment()"]
    end
    
    GetEnvFunc -->|"checks"| DeviceState["device_state.platform"]
    DeviceState -->|"if iOS"| GetIOSEnvFunc
    DeviceState -->|"if Android"| GetAndroidEnvFunc
    
    GetIOSEnvFunc -->|"calls"| StateConn1["state_connection.get_api()"]
    GetAndroidEnvFunc -->|"calls"| StateConn2["state_connection.get_api()"]
    
    StateConn1 -->|"invokes"| EnvIOSPaths["env_ios_paths()"]
    StateConn2 -->|"invokes"| EnvAndroidPaths["env_android_paths()"]
    
    EnvIOSPaths -->|"returns"| IOSPaths["iOS Paths Dictionary"]
    EnvAndroidPaths -->|"returns"| AndroidPaths["Android Paths Dictionary"]
    
    IOSPaths -->|"formatted with"| Tabulate1["tabulate()"]
    AndroidPaths -->|"formatted with"| Tabulate2["tabulate()"]
```

**Diagram: Code Entity Relationships in Environment Information System**

Sources:
- [objection/commands/device.py:8-24]()
- [objection/commands/device.py:26-40]()
- [objection/commands/device.py:43-53]()

## Platform-Specific Information

### iOS Environment Information

The iOS implementation retrieves vital path information for iOS applications, including:

```mermaid
graph LR
    iOSEnv["iOS Environment Information"] -->|"includes"| Paths["Application Paths"]
    Paths --> DocDir["DocumentDirectory"]
    Paths --> LibDir["LibraryDirectory"]
    Paths --> BundleDir["BundlePath"]
    Paths --> CacheDir["CachesDirectory"]
```

**Diagram: iOS Environment Information Structure**

Sources: [objection/commands/device.py:26-40](), [agent/src/lib/interfaces.ts:32-37]()

#### iOS Path Information Details

| Path Name | Description | Typical Usage |
|-----------|-------------|---------------|
| `DocumentDirectory` | Where app can store user-generated content | User data, configuration files |
| `LibraryDirectory` | App's library and preference files | App settings, databases |
| `BundlePath` | Main application bundle containing the app binary | App resources, UI assets |
| `CachesDirectory` | Temporary cache storage | Non-critical cached data |

### Android Environment Information

The Android implementation retrieves important path information specific to Android applications:

```mermaid
graph LR
    AndroidEnv["Android Environment Information"] -->|"includes"| Paths["Application Paths"]
    Paths --> FilesDir["filesDirectory"]
    Paths --> CacheDir["cacheDirectory"]
    Paths --> ExtCacheDir["externalCacheDirectory"]
    Paths --> ObbDir["obbDir"]
    Paths --> CodeCacheDir["codeCacheDirectory"]
    Paths --> PackageCodePath["packageCodePath"]
```

**Diagram: Android Environment Information Structure**

Sources: [objection/commands/device.py:43-53](), [agent/src/generic/environment.ts:117-124]()

#### Android Path Information Details

| Path Name | Description | Typical Usage |
|-----------|-------------|---------------|
| `filesDirectory` | Internal files directory | App-specific files |
| `cacheDirectory` | App cache storage | Cached resources |
| `externalCacheDirectory` | Accessible external cache storage | Cached data on external storage |
| `obbDir` | Opaque Binary Blob directory | Expansion files for large apps |
| `codeCacheDirectory` | Directory for optimized code | Optimized DEX files |
| `packageCodePath` | Path to the application's code | Location of the APK/base.apk |

## Usage Examples

### Basic Usage

To retrieve environment information for the currently connected application, use the following command in the objection REPL:

```
env
```

This command will automatically detect the platform and display the relevant path information.

### Example Output - iOS

When running on an iOS device, you might see output similar to:

```
Name                     Path
-----------------------  -----------------------------------------------------
BundlePath               /var/containers/Bundle/Application/UUID/AppName.app
CachesDirectory          /var/mobile/Containers/Data/Application/UUID/Library/Caches
DocumentDirectory        /var/mobile/Containers/Data/Application/UUID/Documents
LibraryDirectory         /var/mobile/Containers/Data/Application/UUID/Library
```

### Example Output - Android

When running on an Android device, you might see output similar to:

```
Name                     Path
-----------------------  -----------------------------------------------------
cacheDirectory           /data/user/0/com.example.app/cache
codeCacheDirectory       /data/user/0/com.example.app/code_cache
externalCacheDirectory   /storage/emulated/0/Android/data/com.example.app/cache
filesDirectory           /data/user/0/com.example.app/files
obbDir                   /storage/emulated/0/Android/obb/com.example.app
packageCodePath          /data/app/com.example.app-1/base.apk
```

## Common Use Cases

Environment information is particularly useful for:

1.  **Locating configuration files**: Identify where an application stores its configuration files for inspection or modification.
2.  **Finding sensitive data**: Locate potential storage locations for credentials, tokens, and other sensitive information.
3.  **Navigating file system**: Use accurate paths when performing file system operations within the application sandbox.
4.  **Understanding application sandbox**: Gain insight into the application's sandbox boundaries and structure.
5.  **Preparing for file system manipulation**: Obtain correct paths for use with objection's file system commands.

## Integration with Other Objection Features

The Environment Information system integrates with other objection features:

-   **File System Operations**: Use paths obtained from environment information to navigate and manipulate files. See [File System Operations](#6).
-   **Memory Operations**: Environment information can help identify binary locations for memory analysis. See [Memory Operations](#7).
-   **Binary Analysis**: On iOS, the bundle path helps locate the application binary for further analysis. See [iOS Data Storage and Binary Info](#5.6).

By providing a map of the application's file system context, the Environment Information system serves as a foundation for many security analysis tasks in objection.

## Child Pages

For more detailed information on specific aspects of environment information, refer to the following child pages:

-   [Frida and Device Environment](#9.1) — Details the `frida_environment` command, `ping` command, `DeviceState` platform/version tracking, `environment.ts` agent queries (`runtime()`, `frida()`, `iosPackage()`, `androidPackage()`, `iosPaths()`, `androidPaths()`), and the `IFridaInfo`/`IIosPackage`/`IAndroidPackage` interfaces.
-   [SQLite Database Inspection](#9.2) — Explains the `sqlite connect` command: remote database download (with WAL/SHM/journal files), header validation, local inspection via `litecli`, and `--sync` re-upload capability.

Sources:
- [objection/commands/device.py:8-24]()
- [objection/commands/device.py:26-40]()
- [objection/commands/device.py:43-53]()
- [agent/src/lib/interfaces.ts:32-37]()
- [agent/src/generic/environment.ts:117-124]()

---

