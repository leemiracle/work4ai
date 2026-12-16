<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 7 Configuration and Settings · fetched 2026-11-16 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ZH.md](README-ZH.md)
- [README.md](README.md)
- [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt](manager/src/main/java/top/nkbe/npatch/LSPApplication.kt)
- [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt](manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt)
- [manager/src/main/java/top/nkbe/npatch/config/Configs.kt](manager/src/main/java/top/nkbe/npatch/config/Configs.kt)
- [manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt](manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt)
- [meta-loader/build.gradle.kts](meta-loader/build.gradle.kts)
- [patch/src/main/java/top/nkbe/patch/NPatch.java](patch/src/main/java/top/nkbe/patch/NPatch.java)
- [patch/src/main/java/top/nkbe/patch/util/ManifestParser.java](patch/src/main/java/top/nkbe/patch/util/ManifestParser.java)
- [share/java/build.gradle.kts](share/java/build.gradle.kts)
- [share/java/src/main/java/top/nkbe/npatch/share/Constants.java](share/java/src/main/java/top/nkbe/npatch/share/Constants.java)

</details>



This document provides a technical deep dive into the configuration and settings system of NPatch. It covers the structure of the `PatchConfig` object embedded in patched applications, the global application settings managed by the Manager app, and the database-driven module configuration.

## PatchConfig Structure

The `PatchConfig` class is the primary data structure that defines the behavior of a patched APK at runtime. It is serialized to JSON and embedded as an asset in the patched APK at the path defined by `Constants.CONFIG_ASSET_PATH` (`assets/npatch/config.json`).

### Data Fields

| Field | Type | Description | Source |
|-------|------|-------------|--------|
| `useManager` | `boolean` | If true, the app fetches module configurations from the NPatch Manager. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:5-5]() |
| `debuggable` | `boolean` | Forces the `android:debuggable` flag in the manifest. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:6-6]() |
| `sigBypassLevel` | `int` | Level of signature verification bypass (0-3). | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:11-11]() |
| `originalSignature` | `String` | Base64 encoded original signature of the APK. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:12-12]() |
| `appComponentFactory` | `String` | The original `AppComponentFactory` class name to delegate to. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:13-13]() |
| `useMicroG` | `boolean` | Enables GMS core redirection for MicroG support. | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:17-17]() |
| `newPackage` | `String` | The package name after patching (if changed). | [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:16-16]() |

### Signature Bypass Levels
The `sigBypassLevel` field maps to constants defined in the `Constants` class:
*   `SIGBYPASS_NONE` (0): No bypass.
*   `SIGBYPASS_BASIC` (1): Java-level `PackageManager` hooks.
*   `SIGBYPASS_HIGH` (2): Native `openat` hooks.
*   `SIGBYPASS_EXTREME` (3): Advanced native interception using Seccomp or advanced ART hooks.

Sources: [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:19-47](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:19-22]()

## Asset Path Constants

The `Constants` class defines standardized paths for all assets injected during the patching process. These are used by both the `patch` engine and the `patch-loader` runtime.

| Constant | Value | Description |
|----------|-------|-------------|
| `CONFIG_ASSET_PATH` | `assets/npatch/config.json` | The JSON configuration file. |
| `LOADER_DEX_ASSET_PATH` | `assets/npatch/loader.bin` | The primary `loader.dex`. |
| `META_LOADER_DEX_ASSET_PATH` | `assets/npatch/metaloader.dex` | The bootstrap meta-loader. |
| `ORIGINAL_APK_ASSET_PATH` | `assets/npatch/origin.apk` | The original APK (Integrated mode). |
| `EMBEDDED_MODULES_ASSET_PATH` | `assets/npatch/modules/` | Directory for embedded Xposed modules. |
| `PROVIDER_DEX_ASSET_PATH` | `assets/npatch/mtprovider.dex` | DEX for the injected Content Provider. |

Sources: [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:5-10]()

## Manager Application Settings (`Configs.kt`)

The NPatch Manager uses `SharedPreferences` to persist global user settings. These are managed via the `Configs` singleton object, which utilizes delegated properties for reactive UI updates.

### Key Configuration Properties
*   **Keystore Settings**: Used for signing patched APKs. Includes `keyStorePassword`, `keyStoreAlias`, and `keyStoreAliasPassword`. Default values are set to `"123456"` and `"key0"`.
*   **Storage**: `storageDirectory` stores the URI/Path where patched APKs are saved.
*   **Logging**: `detailPatchLogs` and `outputFullLog` control the verbosity of the patching engine output.
*   **Localization**: `language` stores the user-selected locale code.

Sources: [manager/src/main/java/top/nkbe/npatch/config/Configs.kt:11-70](), [manager/src/main/java/top/nkbe/npatch/LSPApplication.kt:61-61]()

## Module Configuration Database (`ConfigManager.kt`)

While `PatchConfig` handles per-app static settings, the `ConfigManager` handles dynamic module assignments using a Room database named `modules_config.db`.

### Database Architecture and Flow

```mermaid
flowchart TD
    subgraph "Data_Storage"
        [LSPDatabase] --> [Module_Entity]
        [LSPDatabase] --> [Scope_Entity]
    end

    subgraph "ConfigManager_Logic"
        [ConfigManager.getModulesForApp] --> [ScopeDao]
        [ConfigManager.updateModules] --> [ModuleDao]
        [ConfigManager.getModuleFilesForApp] --> [ScopeDao]
    end

    subgraph "Runtime_Cache"
        [loadedModules_ConcurrentHashMap]
    end

    [ConfigManager.getModuleFilesForApp] --> [loadedModules_ConcurrentHashMap]
    [loadedModules_ConcurrentHashMap] -->|Cache_Miss| [ModuleLoader.loadModule]
```

### Key Functions
*   `getModulesForApp(pkgName)`: Queries the `ScopeDao` to find all modules enabled for a specific target application. [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:85-88]()
*   `updateModules(newModules)`: Synchronizes the database with the currently installed APKs on the system, removing entries for uninstalled apps. [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:43-70]()
*   `getModuleFilesForApp(pkgName)`: A high-performance query that returns `LoadedModule` objects. It checks if the module APK still exists, updates paths if moved, and utilizes an in-memory `loadedModules` cache to avoid redundant DEX loading. [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:105-113]()

Sources: [manager/src/main/java/top/nkbe/npatch/config/ConfigManager.kt:21-41](), [manager/src/main/java/top/nkbe/npatch/database/LSPDatabase.kt:1-20]()

## Runtime Configuration Flow

When a patched application starts, the configuration is resolved through the following sequence:

```mermaid
sequenceDiagram
    participant App as "Patched App Process"
    participant Loader as "patch-loader (loader.dex)"
    participant Provider as "ConfigProvider (top.nkbe.npatch)"
    participant CM as "ConfigManager.kt"

    App->>Loader: Initialize via LSPAppComponentFactoryStub
    Loader->>Loader: Read assets/npatch/config.json
    Note right of Loader: Loads PatchConfig object

    alt useManager == true
        Loader->>Provider: query(uri?package=targetPkg)
        Provider->>CM: getModulesForApp(targetPkg)
        CM-->>Provider: List of module package names
        Provider-->>Loader: MatrixCursor with packageNames
    else useManager == false
        Loader->>Loader: Scan assets/npatch/modules/
    end

    Loader->>Loader: Load Xposed Modules via ModuleLoader.java
```

Sources: [share/java/src/main/java/top/nkbe/npatch/share/PatchConfig.java:5-17](), [manager/src/main/java/top/nkbe/npatch/manager/ConfigProvider.kt:21-45](), [share/java/src/main/java/top/nkbe/npatch/share/Constants.java:14-14]()

---

