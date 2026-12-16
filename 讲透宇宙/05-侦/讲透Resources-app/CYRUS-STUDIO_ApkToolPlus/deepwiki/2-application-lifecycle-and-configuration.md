<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 2 Application Lifecycle and Configuration · fetched 2026-11-16 -->

# Application Lifecycle and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/Config.java](app/src/com/linchaolong/apktoolplus/Config.java)
- [app/src/com/linchaolong/apktoolplus/core/AppManager.java](app/src/com/linchaolong/apktoolplus/core/AppManager.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java](app/src/com/linchaolong/apktoolplus/module/settings/AboutSettingsActivity.java)
- [app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml](app/src/com/linchaolong/apktoolplus/module/settings/settings_about.fxml)

</details>



This page covers how ApkToolPlus initializes at startup, how the `apktool.jar` dependency is deployed at runtime, how the release vs. development environments are distinguished, what directories the application manages, and how user configuration is persisted via `Config`. For deep dives into individual classes, see [AppManager](#2.1) and [Config](#2.2).

---

## Overview

The application lifecycle is managed by two classes that work in tandem:

| Class | File | Role |
|---|---|---|
| `AppManager` | `app/src/com/linchaolong/apktoolplus/core/AppManager.java` | Environment detection, directory management, `apktool.jar` deployment, browser/Sublime integration, exit guard |
| `Config` | `app/src/com/linchaolong/apktoolplus/Config.java` | Property loading/saving, typed accessors, all configuration keys |

`AppManager.init()` is the single entry point called at startup. It calls `Config.init()` and `initApkTool()` in sequence. The JavaFX entrypoint (`Main`) triggers this before rendering any UI.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:80-88](), [app/src/com/linchaolong/apktoolplus/Config.java:107-127]()

---

## Startup Sequence

**Title: Application Initialization Flow**

```mermaid
sequenceDiagram
    participant Main as "Main (JavaFX)"
    participant AM as "AppManager"
    participant Cfg as "Config (static initializer)"
    participant FS as "Filesystem"

    Main->>AM: "init()"
    AM->>AM: "getRoot().isDirectory() → set isReleased"
    AM->>Cfg: "Config.init()"
    Cfg->>FS: "load config.properties from getRuntimeDir()"
    Cfg->>Cfg: "read MANIFEST.MF for version"
    Cfg->>Cfg: "restore log level, log file output flag"
    Cfg->>Cfg: "set default kAppOutputDir if absent"
    AM->>AM: "initApkTool()"
    AM->>FS: "check Temp/apktool.jar freshness"
    alt "stale or missing"
        AM->>FS: "updateApkTool() → copy/extract to Temp/"
    end
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:80-88](), [app/src/com/linchaolong/apktoolplus/Config.java:86-127]()

---

## Environment Detection

`AppManager.isReleased` is a `static boolean` set during `init()` by checking whether `getRoot()` returns a directory or a `.jar` file:

```
isReleased = !getRoot().isDirectory();
```

- **Development**: `getRoot()` is the `out/production/ApkToolPlus` output directory. `isReleased = false`.
- **Release**: `getRoot()` is `ApkToolPlus.jar` itself. `isReleased = true`.

This flag changes the behavior of `initApkTool()` and `updateApkTool()`:

| Condition | `isReleased = false` (dev) | `isReleased = true` (release) |
|---|---|---|
| Freshness check | Compare mod-time with `lib.Res/src/apktool/apktool.jar` in project | Compare with entry timestamp inside the enclosing `.jar` via `JarUtils.getLastUpdatedTime()` |
| Copy source | `getProjectDir()/lib.Res/src/apktool/apktool.jar` via `FileHelper.copyFile()` | `ClassUtils.releaseResourceToFile()` extracts from JAR classpath |

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:26-78]()

---

## Directory Layout

`AppManager` provides all directory accessors. The structure is relative to the runtime directory (i.e., the folder containing the JAR or `out/production/` in dev).

**Title: Directory Accessor Relationships**

```mermaid
graph TD
    getRoot["getRoot()\njar file OR out/production dir"]
    getRuntimeDir["getRuntimeDir()\ngetRoot().getParentFile()"]
    getProjectDir["getProjectDir()\ngetRuntimeDir()../../.."]
    getTempDir["getTempDir()\ngetRuntimeDir()/Temp/"]
    getOutputDir["getOutputDir()\nfrom Config(kAppOutputDir)\nOR getRuntimeDir()/ApkToolPlus_Files/"]
    getLogDir["getLogDir()\ngetOutputDir()/Log/"]
    apkTool["apkTool\ngetTempDir()/apktool.jar"]
    configFile["configFile\ngetRuntimeDir()/config.properties"]

    getRoot --> getRuntimeDir
    getRuntimeDir --> getProjectDir
    getRuntimeDir --> getTempDir
    getRuntimeDir --> getOutputDir
    getRuntimeDir --> configFile
    getTempDir --> apkTool
    getOutputDir --> getLogDir
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:187-254](), [app/src/com/linchaolong/apktoolplus/Config.java:33]()

| Accessor | Path (release) | Notes |
|---|---|---|
| `getRuntimeDir()` | Folder containing `ApkToolPlus.jar` | Base for all other paths |
| `getTempDir()` | `<runtime>/Temp/` | Created on first access if absent |
| `getOutputDir()` | `<runtime>/ApkToolPlus_Files/` | Overridable via `Config.kAppOutputDir` |
| `getLogDir()` | `<output>/Log/` | Created on first access if absent |
| `getProjectDir()` | `<runtime>/../../` | Dev-mode only; three levels up from class output dir |

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:196-254]()

---

## `apktool.jar` Deployment

`apktool.jar` is a bundled dependency (see [Bundled External Tools and Resources](#1.2)) that must exist on disk to be invoked as a subprocess. `AppManager` manages this lifecycle explicitly:

1. On every startup, `initApkTool()` checks whether `Temp/apktool.jar` exists.
2. If it exists, the modification time is compared against the bundled source.
3. If stale or absent, `updateApkTool()` deletes the old file and copies a fresh one.

A custom `apktool.jar` can be set by the user via `Config.kApkToolPath`. When that key is set and the file exists, `getApkTool()` returns it directly and skips the managed copy entirely.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:32-78]()

---

## Configuration Persistence (`Config`)

`Config` is a pure-static class backed by a `java.util.Properties` object. The backing file is `<runtime>/config.properties`.

### Loading

The `static {}` initializer runs when the class is first referenced — before `Config.init()` is called. It loads `config.properties` if the file exists, silently proceeding with an empty `Properties` object if it does not.

[app/src/com/linchaolong/apktoolplus/Config.java:86-102]()

### `Config.init()`

Called by `AppManager.init()`. Performs:
1. Reads `META-INF/MANIFEST.MF` from the classpath to extract `Manifest-Version` as the application version string.
2. Calls `LogUtils.setLogLevel()` using the persisted `kLogLevel` value.
3. Restores the `LogManager` file-output flag from `kIsLogOutputFile`.
4. Sets `kAppOutputDir` to `AppManager.getOutputDir()` if not already stored.

[app/src/com/linchaolong/apktoolplus/Config.java:107-127]()

### Saving

`Config.save()` is asynchronous. It submits a task to `TaskManager` that writes the `Properties` object to `config.properties`. An optional `Runnable` callback fires after a successful write.

[app/src/com/linchaolong/apktoolplus/Config.java:141-165]()

### Typed Accessors

| Method | Return type | Behavior |
|---|---|---|
| `get(key)` | `String` | Delegates to `Properties.getProperty()` |
| `get(key, defaultVal)` | `String` | Returns `defaultVal` if key absent |
| `getBoolean(key, defaultVal)` | `boolean` | Case-insensitive `"true"` check |
| `getInt(key, defaultVal)` | `int` | `Integer.parseInt()` on stored string |
| `getFile(key)` | `File` | Returns `null` if path is empty/absent |
| `getDir(key)` | `File` | If stored path is a file, returns its parent; returns `null` if path doesn't exist |
| `set(key, String/Boolean/Number)` | `void` | Overloaded; all convert to string storage |

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:192-237]()

---

## Configuration Key Reference

All keys are `public static final String` constants on the `Config` class.

**Title: Config Key Categories**

```mermaid
graph LR
    subgraph "Tool Paths"
        kApkToolPath["kApkToolPath"]
        kApkSignerPath["kApkSignerPath"]
        kSublimePath["kSublimePath"]
        kSublimeCmdParams["kSublimeCmdParams"]
        kFrameworkFilePath["kFrameworkFilePath"]
    end

    subgraph "Keystore / Signing"
        kKeystoreFilePath["kKeystoreFilePath"]
        kKeystoreAlias["kKeystoreAlias"]
        kAliasPassword["kAliasPassword"]
        kKeystorePassword["kKeystorePassword"]
    end

    subgraph "Directory Memory"
        kLastOpenDecompileDir["kLastOpenDecompileDir"]
        kLastOpenRecompileDir["kLastOpenRecompileDir"]
        kLastOpenApkSignDir["kLastOpenApkSignDir"]
        kLastOpenApkInfoDir["kLastOpenApkInfoDir"]
        kLastOpenDex2SmaliDir["kLastOpenDex2SmaliDir"]
        kLastOpenSmali2DexDir["kLastOpenSmali2DexDir"]
        kLastOpenClass2DexDir["kLastOpenClass2DexDir"]
        kLastOpenDex2JarDir["kLastOpenDex2JarDir"]
        kLastOpenJar2SmaliDir["kLastOpenJar2SmaliDir"]
        kLastOpenClass2SmaliDir["kLastOpenClass2SmaliDir"]
        kLastOpenJadDir["kLastOpenJadDir"]
    end

    subgraph "App / UI State"
        kAppOutputDir["kAppOutputDir"]
        kLogLevel["kLogLevel"]
        kIsLogOutputFile["kIsLogOutputFile"]
        kLastPageIndex["kLastPageIndex"]
        kIconShowBorder["kIconShowBorder"]
    end
```

Sources: [app/src/com/linchaolong/apktoolplus/Config.java:40-77]()

---

## Application Exit Flow

`AppManager.exit()` checks whether any tasks are still queued in `TaskManager` before allowing the process to terminate. If tasks are pending, it shows a confirmation dialog. Once confirmed (or if no tasks are pending), `quit()` runs `Platform.exit()` on the JavaFX thread and installs a `PlatformImpl.FinishListener` that calls `System.exit(0)` to kill the JVM process.

```mermaid
flowchart TD
    exitCall["AppManager.exit()"]
    checkQueue["TaskManager.get().queueSize() > 0?"]
    dialog["Global.dialog() confirmation"]
    quit["quit()"]
    platformExit["Platform.runLater → Platform.exit()"]
    listener["PlatformImpl.FinishListener.exitCalled()"]
    kill["System.exit(0)"]

    exitCall --> checkQueue
    checkQueue -- "yes" --> dialog
    checkQueue -- "no" --> quit
    dialog -- "confirmed" --> quit
    quit --> platformExit --> listener --> kill
```

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:93-126]()

---

## Sublime Text Integration

`AppManager.showInSublime(File file)` opens a file or directory in Sublime Text. It reads the executable path from `Config.kSublimePath` and optional command parameters from `Config.kSublimeCmdParams`. The placeholder `%target%` in the params string is replaced with the absolute path of the target file before executing via `CmdUtils.exec()`. The `isAdd` variant appends `--add` to the command to add the path to an existing Sublime window.

Sources: [app/src/com/linchaolong/apktoolplus/core/AppManager.java:282-323]()

---

