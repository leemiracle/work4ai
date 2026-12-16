<!-- source: DeepWiki mcp.deepwiki.com · repo CYRUS-STUDIO/ApkToolPlus · page 7 Utilities · fetched 2026-11-16 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java](app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java)
- [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java](app/src/com/linchaolong/apktoolplus/utils/FileWalker.java)
- [app/src/com/linchaolong/apktoolplus/utils/Logger.java](app/src/com/linchaolong/apktoolplus/utils/Logger.java)
- [lib.Utils/libs/guava-22.0.jar](lib.Utils/libs/guava-22.0.jar)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java)
- [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java](lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java)

</details>



This page provides an overview of the shared utility classes available across the ApkToolPlus codebase. It covers where each utility lives, what category of functionality it provides, and which parts of the system use it most heavily.

Detailed API-level documentation for each utility class is in the child pages:
- For file I/O helpers, see [File Utilities](#7.1)
- For string, YAML, and logging helpers, see [String, YAML, and Logging Utilities](#7.2)

For context on how these utilities fit into the larger system, see [Overview](#1) and [Project Modules and Build Artifact](#1.1).

---

## Module Locations

Utility classes are spread across two modules. `lib.Utils` is a shared library module that other modules depend on. The `app` module contains additional utilities that are only used within the main application.

**Utility class to source file mapping:**

| Class | Module | Package | File |
|---|---|---|---|
| `FileHelper` | `lib.Utils` | `com.linchaolong.apktoolplus.utils` | `lib.Utils/src/.../utils/FileHelper.java` |
| `StringUtils` | `lib.Utils` | `com.linchaolong.apktoolplus.utils` | `lib.Utils/src/.../utils/StringUtils.java` |
| `FileWalker` | `app` | `com.linchaolong.apktoolplus.utils` | `app/src/.../utils/FileWalker.java` |
| `Logger` | `app` | `com.linchaolong.apktoolplus.utils` | `app/src/.../utils/Logger.java` |
| `ApkToolYml` | `app` | `com.linchaolong.apktoolplus.core` | `app/src/.../core/ApkToolYml.java` |

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:1-17](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-3](), [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:1-5](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-8](), [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-9]()

---

## Utility Class Overview

**Module dependency diagram — utilities in context:**

```mermaid
graph TD
    subgraph "lib.Utils module"
        FH["FileHelper\n(file copy, delete, move,\ntraversal, path creation)"]
        SU["StringUtils\n(isEmpty, isEquals,\nisEqualsIgnoreCase)"]
        FH_iface["FileHelper.FileHandler\n(functional interface)"]
        FH --> FH_iface
    end

    subgraph "app module — utils package"
        FW["FileWalker\n(abstract walk / handle)"]
        LOG["Logger\n(print → stdout,\nerror → stderr)"]
    end

    subgraph "app module — core package"
        AYml["ApkToolYml\n(read/write apktool.yml,\nsetTargetVersion, save)"]
    end

    subgraph "app module — consumers"
        PT["PackageTool"]
        MC["ManifestCombiner"]
        RM["ResMerger"]
        ACT["UI Activity classes"]
        APK["ApkToolPlus"]
    end

    PT --> FH
    PT --> SU
    PT --> AYml
    RM --> FH
    MC --> SU
    APK --> FH
    APK --> LOG
    ACT --> LOG
    ACT --> FH
    ACT --> SU
    PT --> FW
```

Sources: [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:1-312](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:1-17](), [app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:1-25](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:1-26](), [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:1-46]()

---

## Functional Summary

**What each utility class does at a glance:**

| Class | Primary Responsibility | Key Methods / Members |
|---|---|---|
| `FileHelper` | File and directory I/O operations | `copyDir`, `copyFile`, `copy`, `delete`, `move`, `cleanDirectory`, `exists`, `makePath`, `getNoSuffixName`, `isSuffix`, `listAllFiles`, `showInExplorer`, `recusive` |
| `FileHelper.FileHandler` | Callback interface for `recusive()` traversal | `boolean handle(File)` |
| `StringUtils` | Null-safe string predicates | `isEmpty`, `isEquals`, `isEqualsIgnoreCase` |
| `FileWalker` | Abstract recursive directory walker | `walk(String)`, abstract `handle(File)` |
| `Logger` | Console output routing | `print(...)` → `System.out`, `error(...)` → `System.err`, `TAG = "ApkToolPlus"` |
| `ApkToolYml` | Read and modify `apktool.yml` | `setTargetVersion(String)`, `save()` |

---

## Key Design Patterns

**`FileHelper.recusive` and `FileHandler`**

`FileHelper` implements recursive file traversal using the `FileHandler` functional interface. Callers pass a lambda or anonymous class; returning `true` from `handle()` continues recursion into subdirectories, returning `false` stops it.

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:93-108]()

`listAllFiles()` is a built-in use of this pattern that collects every file and directory under a root:

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:263-270]()

**`FileWalker` abstract class**

`FileWalker` provides an alternative traversal strategy as an abstract class. Subclasses implement `handle(File)`. Unlike `FileHelper.recusive`, the walk always descends into all subdirectories — there is no early-stop mechanism.

[app/src/com/linchaolong/apktoolplus/utils/FileWalker.java:5-25]()

**`FileHelper` dependency on other utilities**

`FileHelper.showInExplorer()` internally uses `StringUtils.isEmpty()` to guard against null/blank paths and `OSUtils.isWindows()` + `CmdUtils.exec()` to issue OS-specific shell commands.

[lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:286-296]()

**`ApkToolYml` — line-based YAML editing**

`ApkToolYml` does not parse YAML structurally. It reads all lines from `apktool.yml` via Apache Commons IO's `FileUtils.readLines()`, locates the `targetSdkVersion` line by index during construction, and replaces it on `setTargetVersion()`. `save()` writes all lines back with `FileUtils.writeLines()`.

[app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:15-44]()

---

## Usage Across the Codebase

**Call flow diagram — utility usage in the PackageTool pipeline:**

```mermaid
sequenceDiagram
    participant PT as "PackageTool.build()"
    participant FH as "FileHelper"
    participant SU as "StringUtils"
    participant AYml as "ApkToolYml"
    participant LOG as "Logger"

    PT->>FH: "copyDir() — merge SDK resources"
    PT->>FH: "copyFile() — copy icons, extra files"
    PT->>SU: "isEmpty() — validate config fields"
    PT->>AYml: "setTargetVersion().save()"
    PT->>LOG: "print() — progress messages"
    PT->>FH: "delete() — clean up temp dirs"
```

Sources: [app/src/com/linchaolong/apktoolplus/core/ApkToolYml.java:32-44](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/FileHelper.java:116-174](), [lib.Utils/src/com/linchaolong/apktoolplus/utils/StringUtils.java:5-7](), [app/src/com/linchaolong/apktoolplus/utils/Logger.java:10-25]()

---

## Child Pages

| Page | Topic |
|---|---|
| [File Utilities (7.1)](#7.1) | `FileHelper`, `FileWalker`, `FileHandler` interface — full API reference |
| [String, YAML, and Logging Utilities (7.2)](#7.2) | `StringUtils`, `ApkToolYml`, `Logger` — full API reference |

---

