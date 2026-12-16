<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 5 Analyzer Plugins · fetched 2026-11-16 -->

# Analyzer Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [pkg/analyzer/analyzer.go](pkg/analyzer/analyzer.go)

</details>



This page describes the plugin architecture used by `fwanalyzer`: the two core interfaces that define the plugin contract, the lifecycle each plugin follows, and the services the `Analyzer` core exposes to plugins. For detailed documentation of each individual plugin's rules and configuration, see the child pages: [Global File Checks Plugin](#5.1), [File Content Plugin](#5.2), [Data Extraction Plugin](#5.3), and [File Stat, Tree, and Comparison Plugins](#5.4). For how the `Analyzer` core is constructed and how filesystem parsers are selected, see [Architecture](#1.1).

---

## Interfaces

The plugin system is built around two interfaces defined in [pkg/analyzer/analyzer.go:41-58]():

| Interface | Defined In | Role |
|---|---|---|
| `AnalyzerPluginType` | `pkg/analyzer/analyzer.go` | Implemented by each plugin |
| `AnalyzerType` | `pkg/analyzer/analyzer.go` | Implemented by `Analyzer`; injected into plugins |

### `AnalyzerPluginType`

Every plugin must satisfy this interface [pkg/analyzer/analyzer.go:41-46]():

```
Name()     string
Start()
Finalize() string
CheckFile(fi *fsparser.FileInfo, path string) error
```

| Method | Purpose |
|---|---|
| `Name()` | Returns a display name used in log/report output |
| `Start()` | Called once before filesystem traversal begins; used for initialization |
| `CheckFile(fi, path)` | Called once for every file/directory in the image |
| `Finalize()` | Called once after all files have been visited; returns a JSON string of additional report data |

### `AnalyzerType`

Plugins receive a reference to an object implementing `AnalyzerType` [pkg/analyzer/analyzer.go:48-58](). This is the only surface through which plugins interact with the rest of the system.

| Method | Purpose |
|---|---|
| `AddOffender(filepath, reason)` | Records a rule violation for inclusion in `offenders` JSON section |
| `AddInformational(filepath, reason)` | Records a non-fatal finding for the `informational` JSON section |
| `AddData(key, value)` | Adds a key/value pair to the `data` JSON section |
| `FileGet(filepath)` | Extracts a file from the image to a temp path; returns that path |
| `FileGetSha256(filepath)` | Extracts and hashes a file; returns the SHA-256 digest bytes |
| `GetFileInfo(filepath)` | Returns `fsparser.FileInfo` metadata for a specific path |
| `RemoveFile(filepath)` | Deletes a temp file after use |
| `CheckAllFilesWithPath(cb, cbdata, filepath)` | Iterates all files under a path, invoking a callback for each |
| `ImageInfo()` | Returns image metadata (`FSType`, `ImageName`, `ImageDigest`) |

The `Analyzer` struct in [pkg/analyzer/analyzer.go:78-85]() is the concrete implementation of `AnalyzerType`. Plugins are never coupled to `Analyzer` directly; they depend only on the interface.

Sources: [pkg/analyzer/analyzer.go:41-58](), [pkg/analyzer/analyzer.go:78-85]()

---

## Plugin Lifecycle

**Plugin Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant C as "Analyzer.RunPlugins()"
    participant P as "AnalyzerPluginType (plugin)"
    participant FS as "FsParser"

    C->>P: "Start()"
    C->>FS: "GetFileInfo(\"/\")"
    FS-->>C: "FileInfo for /"
    C->>P: "CheckFile(&fi, \"/\")"
    loop "iterateFiles(\"/\")"
        C->>FS: "GetDirInfo(curpath)"
        FS-->>C: "[]FileInfo"
        loop "for each file"
            C->>P: "CheckFile(&fi, curpath)"
        end
    end
    C->>P: "Finalize() string"
    P-->>C: "JSON string (plugin report)"
```

Sources: [pkg/analyzer/analyzer.go:214-233](), [pkg/analyzer/analyzer.go:162-184](), [pkg/analyzer/analyzer.go:186-200]()

The key steps in `RunPlugins` [pkg/analyzer/analyzer.go:214-233]():

1. **`Start()`** is called on all registered plugins before traversal.
2. The root entry `/` is visited first via `checkRoot()`.
3. `iterateFiles("/")` performs a recursive depth-first walk. Each entry invokes `CheckFile` on every registered plugin before descending into subdirectories.
4. **`Finalize()`** is called on each plugin. The returned JSON string is merged into the report via `addPluginReport`.

Plugins are registered with `AddAnalyzerPlugin` [pkg/analyzer/analyzer.go:158-160](). They are called in registration order.

---

## Plugin–Core Relationship

**Plugin Architecture Code Map**

```mermaid
graph TD
    A["Analyzer\npkg/analyzer/analyzer.go\n.analyzers []AnalyzerPluginType"]

    subgraph "Plugin Interface"
        AP["AnalyzerPluginType\nStart()\nCheckFile(fi, path)\nFinalize() string\nName() string"]
    end

    subgraph "Core Service Interface"
        AT["AnalyzerType\nAddOffender()\nAddInformational()\nAddData()\nFileGet()\nFileGetSha256()\nGetFileInfo()\nCheckAllFilesWithPath()\nImageInfo()"]
    end

    subgraph "Registered Plugins"
        GFC["globalfilechecks\npkg/globalfilechecks"]
        FSC["filestatcheck\npkg/filestatcheck"]
        FCC["filecontent\npkg/filecontent"]
        DE["dataextract\npkg/dataextract"]
        FT["filetree\npkg/filetree"]
        FC["filecmp\npkg/filecmp"]
        FPO["filepathowner\npkg/filepathowner"]
        DC["dircontent\npkg/dircontent"]
    end

    A -->|"implements"| AT
    A -->|"holds slice of"| AP
    AP --> GFC
    AP --> FSC
    AP --> FCC
    AP --> DE
    AP --> FT
    AP --> FC
    AP --> FPO
    AP --> DC

    GFC -->|"calls"| AT
    FSC -->|"calls"| AT
    FCC -->|"calls"| AT
    DE -->|"calls"| AT
    FT -->|"calls"| AT
    FC -->|"calls"| AT
    FPO -->|"calls"| AT
    DC -->|"calls"| AT
```

Sources: [pkg/analyzer/analyzer.go:41-58](), [pkg/analyzer/analyzer.go:78-85](), [pkg/analyzer/analyzer.go:158-160]()

---

## Report Output

Plugins write to three distinct sections of the JSON report. All writes go through `AnalyzerType` methods on the `Analyzer`.

| Plugin calls | Report section | JSON key |
|---|---|---|
| `AddOffender(path, reason)` | `offenders` | `"offenders"` |
| `AddInformational(path, reason)` | `informational` | `"informational"` |
| `AddData(key, value)` | `data` | `"data"` |
| `Finalize()` return value | top-level merge | various |

`AddOffender` and `AddInformational` both accept either a plain string reason or a valid JSON object string [pkg/analyzer/analyzer.go:297-319](). When the reason is valid JSON, it is stored as `json.RawMessage` rather than a quoted string, preserving structure in the report.

`AddData` similarly handles plain strings, JSON objects, and JSON arrays [pkg/analyzer/analyzer.go:325-343]().

`Finalize()` returns a JSON string that is unmarshalled and merged into the top-level report via `addPluginReport` [pkg/analyzer/analyzer.go:202-212](). This allows plugins to add arbitrary top-level fields (e.g., `filetree` adds `current_file_tree_path` and `old_file_tree_path`).

---

## `InformationalOnly` Flag Pattern

Several plugins support an `InformationalOnly` configuration flag. When set, the plugin routes findings to `AddInformational` instead of `AddOffender`. This means the finding appears in the report but does not cause `fwanalyzer` to exit with a non-zero status (when using `-ee`).

This pattern is implemented individually by each plugin at the point where it decides to report a finding — the core `AnalyzerType` interface treats `AddOffender` and `AddInformational` identically in terms of storage; the distinction is only in report section placement and in `HasOffenders()` [pkg/analyzer/analyzer.go:321-323]().

Plugins that support this flag include `filestatcheck`, `filecontent`, `filecmp`, `globalfilechecks` (per-check variants: `BadFilesInformationalOnly`, `FlagCapabilityInformationalOnly`), and `filepathowner`.

---

## Plugin Summary

| Plugin | Config Section | `CheckFile` Role | `Finalize` Role |
|---|---|---|---|
| `globalfilechecks` | `[GlobalFileChecks]` | Checks SUID, world-write, UID/GID, SELinux, bad files, capabilities on every file | No-op |
| `filestatcheck` | `[FileStatCheck."<path>"]` | Collects file metadata for configured paths | Compares collected metadata against expected values; emits offenders |
| `filecontent` | `[FileContent."<name>"]` | Extracts and checks file content when path matches | Reports any configured files that were never visited |
| `dataextract` | `[DataExtract."<name>"]` | Extracts data from matching files via regex/script/JSON; calls `AddData` | No-op |
| `filetree` | `[FileTreeCheck]` | Builds current tree snapshot for configured paths | Diffs against saved baseline; emits informational entries for new/removed/changed files |
| `filecmp` | `[FileCmp."<name>"]` | Extracts current file to disk; runs diff script against saved old file | No-op |
| `filepathowner` | `[FilePathOwner."<path>"]` | Checks UID/GID of every file under configured paths | No-op |
| `dircontent` | `[DirContent."<path>"]` | Enforces allowed/required file sets within configured directories | Reports required files that were never found |

For detailed documentation of each plugin, see [Global File Checks Plugin](#5.1), [File Content Plugin](#5.2), [Data Extraction Plugin](#5.3), and [File Stat, Tree, and Comparison Plugins](#5.4).

Sources: [pkg/analyzer/analyzer.go:41-58](), [pkg/analyzer/analyzer.go:214-233](), [Readme.md:156-634]()

---

