# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [pkg/analyzer/analyzer.go](pkg/analyzer/analyzer.go)

</details>



This page introduces `fwanalyzer`, describes its core purpose, lists supported filesystem types, and summarizes the high-level architecture including the `FsParser` abstraction and the analyzer plugin system. For a deeper dive into the internal architecture, see [Architecture](#1.1). For installation and first-run instructions, see [Getting Started](#2).

---

## Purpose

`fwanalyzer` is a firmware security QA tool written in Go. It analyzes filesystem images against a set of configurable rules defined in a TOML configuration file and produces a JSON report. The report contains:

- **`offenders`** — files that violated a rule
- **`informational`** — files that triggered a non-enforcing check
- **`data`** — values extracted from the filesystem (versions, config values, etc.)
- **`image_digest`** — optional SHA-256 hash of the image itself

The tool is designed to slot into CI pipelines as a deterministic, automated step for firmware security review.

Sources: [Readme.md:18-61](), [pkg/analyzer/analyzer.go:69-76]()

---

## Supported Filesystem Types

The `FsType` field in `[GlobalConfig]` selects which backend parser is used. Each backend delegates to an external host binary.

| `FsType` value | Filesystem | External Tool(s) |
|---|---|---|
| `extfs` | ext2 / ext3 / ext4 | `e2ls`, `e2cp` (patched e2tools) |
| `squashfs` | SquashFS | `unsquashfs` (squashfs-tools) |
| `cpiofs` | cpio archive | `cpio` |
| `dirfs` | Host directory | OS syscalls, `cp` |
| `vfatfs` | FAT / VFAT | `mtools` (`mdir`, `mcopy`) |
| `ubifs` | UBIFS | `ubi_reader` (Python scripts) |

SELinux and Linux capability metadata require patched builds of `e2tools` (for `extfs`) and `squashfs-tools` (for `squashfs`).

Sources: [Readme.md:108-134](), [pkg/analyzer/analyzer.go:119-138]()

---

## End-to-End Data Flow

**Diagram: fwanalyzer inputs, processing stages, and outputs**

```mermaid
flowchart LR
    img["Filesystem image\n(.img, .squashfs, .cpio, dir, ...)"]
    cfg["TOML config file\n(rules + checks)"]
    bin["fwanalyzer binary"]
    report["JSON report\n(offenders, informational,\ndata, image_digest)"]

    img --> bin
    cfg --> bin
    bin --> report

    subgraph "pkg/analyzer"
        direction TB
        A["NewFromConfig()\nselects FsParser"]
        B["RunPlugins()\ntraverses file tree"]
        C["AnalyzerPluginType\nplugins evaluate rules"]
        D["JsonReport()\nserializes output"]

        A --> B --> C --> D
    end
```

Sources: [pkg/analyzer/analyzer.go:106-140](), [pkg/analyzer/analyzer.go:214-233](), [pkg/analyzer/analyzer.go:361-378]()

---

## High-Level Architecture

`fwanalyzer` is structured around three cooperating layers:

1. **FsParser** — abstracts access to any supported filesystem image behind a common interface
2. **Analyzer core** — traverses the file tree and dispatches each file to registered plugins
3. **Analyzer plugins** — evaluate specific rule types (permissions, content, ownership, etc.)

### The `FsParser` Interface

All filesystem backends implement `fsparser.FsParser` [pkg/fsparser/fsparser.go](), providing a uniform API regardless of the underlying image format:

| Method | Purpose |
|---|---|
| `GetDirInfo(path)` | List entries in a directory |
| `GetFileInfo(path)` | Get metadata (`FileInfo`) for one file |
| `CopyFile(src, dst)` | Extract a file to a host temp path |
| `ImageName()` | Return the image path string |
| `Supported()` | Check that required external tools are present |

**Diagram: FsParser implementations and their external tool dependencies**

```mermaid
graph TD
    IF["fsparser.FsParser\n(interface)"]

    EP["extparser\nExt2Parser"]
    SP["squashfsparser\nSquashFSParser"]
    CP["cpioparser\nCpioParser"]
    DP["dirparser\nDirParser"]
    VP["vfatparser\nVfatParser"]
    UP["ubifsparser\nUbifsParser"]

    IF --> EP
    IF --> SP
    IF --> CP
    IF --> DP
    IF --> VP
    IF --> UP

    EP -->|"e2ls, e2cp"| E2T["e2tools (external)"]
    SP -->|"unsquashfs"| SQT["squashfs-tools (external)"]
    CP -->|"cpio"| CPIO["cpio (external)"]
    DP -->|"syscall.Lstat, Getxattr"| OS["OS syscalls"]
    VP -->|"mdir, mcopy"| MT["mtools (external)"]
    UP -->|"ubireader_*.py"| UBI["ubi_reader (Python, external)"]
```

Sources: [pkg/analyzer/analyzer.go:119-138](), [Readme.md:8-14]()

### The Analyzer Core

`NewFromConfig` [pkg/analyzer/analyzer.go:106-140]() reads the `[GlobalConfig]` TOML section, selects and instantiates the correct `FsParser`, and returns an `*Analyzer`.

`RunPlugins` [pkg/analyzer/analyzer.go:214-233]() drives the full analysis:

1. Calls `Start()` on every registered `AnalyzerPluginType`
2. Checks the root `/` entry via `checkRoot`
3. Recursively traverses the filesystem via `iterateFiles`, calling `CheckFile` on every plugin for each file
4. Calls `Finalize()` on every plugin to collect any deferred findings

Findings are accumulated via `AddOffender` and `AddInformational` [pkg/analyzer/analyzer.go:297-319]() and serialized by `JsonReport` [pkg/analyzer/analyzer.go:361-378]().

### Analyzer Plugins

Each plugin implements `AnalyzerPluginType` [pkg/analyzer/analyzer.go:41-46]():

```
Start()                              — called once before traversal
CheckFile(fi *FileInfo, path string) — called for every file/directory
Finalize() string                    — called after traversal; returns a JSON fragment
Name() string                        — plugin identifier
```

Plugins also receive access to the `AnalyzerType` interface [pkg/analyzer/analyzer.go:48-58](), which provides helpers for file extraction, SHA-256 hashing, metadata lookup, and emitting findings.

**Diagram: Analyzer core dispatching to plugins**

```mermaid
graph TD
    CFG["TOML config"]
    NFC["NewFromConfig()"]
    AZ["Analyzer struct\n(implements AnalyzerType)"]
    RP["RunPlugins()"]

    CFG --> NFC --> AZ
    AZ --> RP

    RP -->|"Start()"| PLUG
    RP -->|"CheckFile() per file"| PLUG
    RP -->|"Finalize()"| PLUG

    subgraph PLUG["AnalyzerPluginType plugins"]
        GFC["globalfilechecks\n(SUID, WorldWrite, UID/GID, BadFiles)"]
        FSC["filestatcheck\n(Mode, Uid, Gid, Capability, LinkTarget)"]
        FCC["filecontent\n(RegEx, Digest, Script, Json)"]
        DE["dataextract\n(RegEx, Script, Json)"]
        FT["filetree\n(baseline diff)"]
        FC["filecmp\n(old vs new via script)"]
        FPO["filepathowner\n(directory ownership)"]
        DC["dircontent\n(Allowed/Required entries)"]
    end

    AZ -->|"AddOffender / AddInformational / AddData"| REPORT["AnalyzerReport\n(JSON output)"]
    PLUG --> AZ
```

Sources: [pkg/analyzer/analyzer.go:41-58](), [pkg/analyzer/analyzer.go:158-233]()

---

## JSON Report Format

`JsonReport()` [pkg/analyzer/analyzer.go:361-378]() serializes the `AnalyzerReport` struct to indented JSON. The top-level fields are:

| JSON field | Go field | Description |
|---|---|---|
| `fs_type` | `FSType` | The `FsType` value from config |
| `image_name` | `ImageName` | Path to the analyzed image |
| `image_digest` | `ImageDigest` | SHA-256 hex digest (if `DigestImage = true`) |
| `offenders` | `Offenders` | Map of filepath → list of violation messages |
| `informational` | `Informational` | Map of filepath → list of informational messages |
| `data` | `Data` | Map of key → extracted value |

Example output (from `Readme.md`):

```json
{
    "fs_type": "extfs",
    "image_digest": "9d5fd9acc98421b46976f283175cc438cf549bb0607a1bca6e881d3e7f323794",
    "image_name": "test/test.img",
    "data": {
        "Version": "1.2.3"
    },
    "informational": {
        "/bin": ["CheckFileTree: new file: 40755 1001:1001 1024 0 SeLinux label: -"]
    },
    "offenders": {
        "/file2": [
            "File is WorldWriteable, not allowed",
            "File Uid not allowed, Uid = 123"
        ]
    }
}
```

Sources: [pkg/analyzer/analyzer.go:69-76](), [pkg/analyzer/analyzer.go:361-378](), [Readme.md:32-61]()

---

## Configuration-to-Plugin Mapping

The TOML config file is the sole external input that controls which plugins run and how. The following table maps top-level TOML sections to the plugin they activate:

| TOML section | Plugin activated |
|---|---|
| `[GlobalConfig]` | Selects `FsParser`; controls `DigestImage` |
| `[GlobalFileChecks]` | `globalfilechecks` |
| `[FileStatCheck."<path>"]` | `filestatcheck` |
| `[FilePathOwner."<path>"]` | `filepathowner` |
| `[DirContent."<path>"]` | `dircontent` |
| `[FileContent."<name>"]` | `filecontent` |
| `[DataExtract."<name>"]` | `dataextract` |
| `[FileTreeCheck]` | `filetree` |
| `[FileCmp."<name>"]` | `filecmp` |
| `[Include."<file.toml>"]` | Merges another config file |

For the full configuration reference, see [Configuration Reference](#3).  
For per-plugin documentation, see [Analyzer Plugins](#5).  
For filesystem parser details, see [Filesystem Parsers](#4).

Sources: [Readme.md:103-634](), [pkg/analyzer/analyzer.go:106-140]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [pkg/analyzer/analyzer.go](pkg/analyzer/analyzer.go)
- [pkg/dirparser/dirparser.go](pkg/dirparser/dirparser.go)
- [pkg/dirparser/dirparser_test.go](pkg/dirparser/dirparser_test.go)
- [pkg/fsparser/fsparser.go](pkg/fsparser/fsparser.go)

</details>



This page describes the internal architecture of `fwanalyzer`: how configuration is loaded, how a filesystem parser is selected, how the analyzer core traverses the image, how plugins evaluate per-file rules, and how all findings are assembled into the final JSON report.

For a general product overview and supported filesystem types, see the [Overview](#1) page. For the TOML configuration reference, see [Configuration Reference](#3).

---

## Component Overview

`fwanalyzer` is structured as three cooperating layers:

| Layer | Primary Code Location | Role |
|---|---|---|
| **Filesystem Parsers** | `pkg/fsparser`, `pkg/extparser`, `pkg/squashfsparser`, etc. | Abstract filesystem-specific I/O behind a common interface |
| **Analyzer Core** | `pkg/analyzer/analyzer.go` | Reads config, owns the parser, traverses the file tree, collects findings |
| **Analyzer Plugins** | `pkg/analyzer/plugins/*` | Implement per-file rule evaluation; registered with the core |

**Component Map**

```mermaid
graph TD
    main["cmd/fwanalyzer/main.go"]
    cfg["TOML config file"]
    img["filesystem image or directory"]

    main -->|"calls NewFromConfig(imagepath, cfgdata)"| analyzer["pkg/analyzer\nAnalyzer struct"]
    cfg --> main
    img --> main

    analyzer -->|"owns"| fsp["fsparser.FsParser\n(interface)"]
    analyzer -->|"owns slice of"| plugins["[]AnalyzerPluginType\n(interface)"]
    analyzer -->|"accumulates"| report["AnalyzerReport struct"]

    fsp --> extparser["pkg/extparser\nExt2Parser"]
    fsp --> squashfsparser["pkg/squashfsparser\nSquashFSParser"]
    fsp --> cpioparser["pkg/cpioparser\nCpioParser"]
    fsp --> dirparser["pkg/dirparser\nDirParser"]
    fsp --> vfatparser["pkg/vfatparser\nVfatParser"]
    fsp --> ubifsparser["pkg/ubifsparser\nUbifsParser"]
```

Sources: [pkg/analyzer/analyzer.go:1-50](), [pkg/fsparser/fsparser.go:1-31]()

---

## Startup: `NewFromConfig` and Parser Selection

The entry point for most callers is `NewFromConfig` [pkg/analyzer/analyzer.go:106-140](). It:

1. Decodes the TOML config to extract the `[GlobalConfig]` section.
2. Reads `FSType` (case-insensitive) to select a concrete `FsParser` implementation.
3. Reads `FSTypeOptions` to pass feature flags (e.g., `selinux`, `capabilities`) to the parser constructor.
4. Calls `New(fsp, config.GlobalConfig)` to build the `Analyzer`.

**Parser Selection Logic (`NewFromConfig`)**

```mermaid
flowchart TD
    NC["NewFromConfig(imagepath, cfgdata)"]
    decode["toml.Decode → globalConfigType\n{FSType, FSTypeOptions, DigestImage}"]
    NC --> decode

    decode -->|"FSType == extfs"| ext["extparser.New(imagepath,\n  selinux: FSTypeOptions contains 'selinux',\n  caps:    FSTypeOptions contains 'capabilities')"]
    decode -->|"FSType == dirfs"| dir["dirparser.New(imagepath)"]
    decode -->|"FSType == vfatfs"| vfat["vfatparser.New(imagepath)"]
    decode -->|"FSType == squashfs"| sq["squashfsparser.New(imagepath,\n  securityinfo: FSTypeOptions contains 'securityinfo')"]
    decode -->|"FSType == ubifs"| ubi["ubifsparser.New(imagepath)"]
    decode -->|"FSType == cpiofs"| cpio["cpioparser.New(imagepath,\n  fixdirs: FSTypeOptions contains 'fixdirs')"]
    decode -->|"unknown FSType"| panic["panic"]

    ext --> New["New(fsp, config.GlobalConfig)\n→ *Analyzer"]
    dir --> New
    vfat --> New
    sq --> New
    ubi --> New
    cpio --> New
```

Sources: [pkg/analyzer/analyzer.go:106-140]()

The `New` function [pkg/analyzer/analyzer.go:87-104]() initializes the `Analyzer` struct, creates a temporary working directory via `util.MkTmpDir`, and optionally computes a SHA-256 digest of the image file (when `DigestImage = true`).

---

## The `FsParser` Interface

All filesystem access is channeled through `fsparser.FsParser` [pkg/fsparser/fsparser.go:19-31](). The interface has five methods:

| Method | Signature | Purpose |
|---|---|---|
| `GetDirInfo` | `(dirpath string) ([]FileInfo, error)` | List files in a directory (non-recursive) |
| `GetFileInfo` | `(dirpath string) (FileInfo, error)` | Stat a single file or directory |
| `CopyFile` | `(filepath string, dstDir string) bool` | Extract a file to a host-side path |
| `ImageName` | `() string` | Return the image path/name |
| `Supported` | `() bool` | Check that required external tools are available |

The `FileInfo` struct [pkg/fsparser/fsparser.go:33-42]() carries all metadata that plugins can inspect:

```
FileInfo {
    Size         int64
    Mode         uint64    // POSIX mode bits (use IsSUid(), IsDir(), IsLink(), etc.)
    Uid          int
    Gid          int
    SELinuxLabel string
    Capabilities []string
    Name         string
    LinkTarget   string    // only set for symbolic links
}
```

Helper methods on `FileInfo` — `IsSUid()`, `IsSGid()`, `IsWorldWrite()`, `IsFile()`, `IsDir()`, `IsLink()` — mask and test individual mode bits [pkg/fsparser/fsparser.go:74-97]().

Sources: [pkg/fsparser/fsparser.go:1-97]()

---

## Tree Traversal: `RunPlugins`

`RunPlugins` [pkg/analyzer/analyzer.go:214-233]() is the main execution loop. It follows a strict three-phase lifecycle:

**`RunPlugins` Execution Sequence**

```mermaid
sequenceDiagram
    participant R as "caller"
    participant A as "Analyzer.RunPlugins()"
    participant P as "AnalyzerPluginType (each plugin)"
    participant FS as "fsparser.FsParser"

    R->>A: RunPlugins()
    loop "for each plugin"
        A->>P: Start()
    end
    A->>A: checkRoot()
    note over A: calls CheckFile on "/" for all plugins
    A->>A: iterateFiles("/")
    loop "for each directory entry (recursive)"
        A->>FS: GetDirInfo(curpath)
        FS-->>A: []FileInfo
        loop "for each FileInfo"
            loop "for each plugin"
                A->>P: CheckFile(&fi, parentPath)
            end
            alt "fi.IsDir()"
                A->>A: iterateFiles(path.Join(curpath, fi.Name))
            end
        end
    end
    loop "for each plugin"
        A->>P: Finalize() string
        A->>A: addPluginReport(result)
    end
```

Sources: [pkg/analyzer/analyzer.go:162-233]()

### `iterateFiles` Detail

`iterateFiles` [pkg/analyzer/analyzer.go:162-184]() calls `GetDirInfo` on the current path. For each entry in the result:
- It dispatches to every registered plugin via `CheckFile(&fi, curpath)`.
- If the entry is a directory (`fi.IsDir()`), it recurses into it.

The root (`/`) is handled separately in `checkRoot` [pkg/analyzer/analyzer.go:186-200]() because `GetDirInfo("/")` returns only children, not the root entry itself.

---

## Plugin Interfaces

Two interfaces govern the relationship between the core and plugins.

### `AnalyzerPluginType` — what plugins must implement

[pkg/analyzer/analyzer.go:41-46]()

| Method | Called When | Purpose |
|---|---|---|
| `Name() string` | Logging | Return the plugin's human-readable name |
| `Start()` | Before traversal | Initialize plugin state |
| `CheckFile(fi *fsparser.FileInfo, path string) error` | Per file/dir | Evaluate rules for one filesystem entry |
| `Finalize() string` | After traversal | Perform post-traversal checks; return optional JSON to merge into report |

### `AnalyzerType` — what plugins can call on the core

[pkg/analyzer/analyzer.go:48-58]()

| Method | Purpose |
|---|---|
| `AddOffender(filepath, reason string)` | Record a rule violation |
| `AddInformational(filepath, reason string)` | Record a non-failing observation |
| `AddData(key, value string)` | Add a key/value pair to the report's `data` section |
| `FileGet(filepath string) (string, error)` | Extract a file to a temp path on the host |
| `FileGetSha256(filepath string) ([]byte, error)` | Extract a file and return its SHA-256 digest |
| `GetFileInfo(filepath string) (fsparser.FileInfo, error)` | Stat a file without traversal |
| `CheckAllFilesWithPath(cb, cbdata, filepath)` | Walk a subtree, invoking a callback per entry |
| `ImageInfo() AnalyzerReport` | Return image metadata (type, name, digest) |

The `Analyzer` struct implements `AnalyzerType` directly. Plugins receive an `AnalyzerType` reference so they can extract files and record findings without a direct dependency on the concrete `Analyzer` type.

**Plugin-to-Core Interface Map**

```mermaid
graph LR
    subgraph "AnalyzerPluginType (plugins implement)"
        Start["Start()"]
        CheckFile["CheckFile(fi *fsparser.FileInfo, path string)"]
        Finalize["Finalize() string"]
        Name["Name() string"]
    end

    subgraph "AnalyzerType (core implements)"
        AddOffender["AddOffender(filepath, reason)"]
        AddInformational["AddInformational(filepath, reason)"]
        AddData["AddData(key, value)"]
        FileGet["FileGet(filepath) (string, error)"]
        FileGetSha256["FileGetSha256(filepath) ([]byte, error)"]
        GetFileInfo["GetFileInfo(filepath) (FileInfo, error)"]
        CheckAllFilesWithPath["CheckAllFilesWithPath(cb, cbdata, filepath)"]
        ImageInfo["ImageInfo() AnalyzerReport"]
    end

    plugin["Plugin instance"]
    core["Analyzer struct\n(pkg/analyzer/analyzer.go)"]

    plugin -->|"implements"| Start
    plugin -->|"implements"| CheckFile
    plugin -->|"implements"| Finalize
    plugin -->|"implements"| Name

    plugin -->|"calls"| AddOffender
    plugin -->|"calls"| AddInformational
    plugin -->|"calls"| AddData
    plugin -->|"calls"| FileGet
    plugin -->|"calls"| FileGetSha256
    plugin -->|"calls"| GetFileInfo
    plugin -->|"calls"| CheckAllFilesWithPath

    core -->|"implements"| AddOffender
    core -->|"implements"| AddInformational
    core -->|"implements"| AddData
    core -->|"implements"| FileGet
    core -->|"implements"| FileGetSha256
    core -->|"implements"| GetFileInfo
    core -->|"implements"| CheckAllFilesWithPath
    core -->|"implements"| ImageInfo
```

Sources: [pkg/analyzer/analyzer.go:41-58](), [pkg/analyzer/analyzer.go:158-160](), [pkg/analyzer/analyzer.go:240-343]()

---

## Finding Collection

### `AddOffender` and `AddInformational`

Both methods [pkg/analyzer/analyzer.go:297-319]() append findings to maps keyed by filesystem path:

```
Offenders     map[string][]interface{}
Informational map[string][]interface{}
```

Both accept a `reason` string. If `reason` is valid JSON, it is stored as `json.RawMessage`; otherwise it is stored as a plain string. This allows plugins to emit either human-readable text or structured JSON objects as finding details.

### `AddData`

`AddData` [pkg/analyzer/analyzer.go:325-343]() writes to:

```
Data map[string]interface{}
```

The value can be a plain string, a JSON object, or a JSON array. All three are handled by attempting `json.Unmarshal` successively before falling back to plain text.

### Plugin `Finalize` Reports

`Finalize()` returns a JSON string. `addPluginReport` [pkg/analyzer/analyzer.go:202-212]() unmarshals it and merges all top-level keys into `PluginReports`. These are then merged into the final report by `addReportData` [pkg/analyzer/analyzer.go:345-358](). This allows plugins to inject arbitrary top-level keys (e.g., `current_file_tree_path`) into the output document.

---

## Report Serialization: `JsonReport`

`JsonReport` [pkg/analyzer/analyzer.go:361-378]() assembles the `AnalyzerReport` struct:

```
AnalyzerReport {
    FSType        string                     → "fs_type"
    ImageName     string                     → "image_name"
    ImageDigest   string                     → "image_digest" (omitempty)
    Data          map[string]interface{}     → "data"
    Offenders     map[string][]interface{}   → "offenders"
    Informational map[string][]interface{}   → "informational"
}
```

The steps are:
1. Marshal `AnalyzerReport` to JSON.
2. Call `addReportData` to merge any extra top-level keys from `PluginReports`.
3. Run `json.Indent` to produce human-readable output.

**Data Flow Through the Report Pipeline**

```mermaid
flowchart TD
    plugin["Plugin\n(CheckFile / Finalize)"]

    plugin -->|"AddOffender(path, reason)"| off["Analyzer.Offenders\nmap[string][]interface{}"]
    plugin -->|"AddInformational(path, reason)"| info["Analyzer.Informational\nmap[string][]interface{}"]
    plugin -->|"AddData(key, value)"| data["Analyzer.Data\nmap[string]interface{}"]
    plugin -->|"Finalize() → JSON string"| pr["Analyzer.PluginReports\nmap[string]interface{}"]

    off --> AR["AnalyzerReport struct\n(JsonReport)"]
    info --> AR
    data --> AR
    pr -->|"addReportData() merges top-level keys"| AR

    AR -->|"json.Marshal + json.Indent"| out["JSON output string\nwritten to -out file or stdout"]
```

Sources: [pkg/analyzer/analyzer.go:69-76](), [pkg/analyzer/analyzer.go:202-212](), [pkg/analyzer/analyzer.go:345-378]()

---

## File Extraction During Analysis

Plugins that need to inspect file content (not just metadata) call `FileGet` or `FileGetSha256` on the `AnalyzerType` interface. These delegate to `CopyFile` on the underlying `FsParser`:

- `FileGet` [pkg/analyzer/analyzer.go:244-252]() creates a temp file under `Analyzer.tmpdir`, calls `fsparser.CopyFile`, and returns the temp path.
- `FileGetSha256` [pkg/analyzer/analyzer.go:254-263]() calls `FileGet`, hashes the result, removes the temp file, and returns the digest.

The `tmpdir` is created at `Analyzer` initialization and removed by `CleanUp()` [pkg/analyzer/analyzer.go:235-238]() after the run.

Sources: [pkg/analyzer/analyzer.go:87-104](), [pkg/analyzer/analyzer.go:235-263]()

---

## Summary of Struct Relationships

```mermaid
classDiagram
    class Analyzer {
        +fsparser FsParser
        +tmpdir string
        +config globalConfigType
        +analyzers []AnalyzerPluginType
        +PluginReports map
        +AnalyzerReport
        +NewFromConfig(imagepath, cfgdata) Analyzer
        +AddAnalyzerPlugin(AnalyzerPluginType)
        +RunPlugins()
        +JsonReport() string
        +CleanUp() error
        +AddOffender(filepath, reason)
        +AddInformational(filepath, reason)
        +AddData(key, value)
        +FileGet(filepath) string
        +FileGetSha256(filepath) []byte
    }

    class AnalyzerReport {
        +FSType string
        +ImageName string
        +ImageDigest string
        +Data map
        +Offenders map
        +Informational map
    }

    class FsParser {
        <<interface>>
        +GetDirInfo(dirpath) []FileInfo
        +GetFileInfo(dirpath) FileInfo
        +CopyFile(filepath, dstDir) bool
        +ImageName() string
        +Supported() bool
    }

    class AnalyzerPluginType {
        <<interface>>
        +Name() string
        +Start()
        +CheckFile(fi FileInfo, path string) error
        +Finalize() string
    }

    class FileInfo {
        +Size int64
        +Mode uint64
        +Uid int
        +Gid int
        +SELinuxLabel string
        +Capabilities []string
        +Name string
        +LinkTarget string
        +IsDir() bool
        +IsFile() bool
        +IsLink() bool
        +IsSUid() bool
    }

    Analyzer --> FsParser : uses
    Analyzer --> AnalyzerPluginType : dispatches to
    Analyzer --> AnalyzerReport : embeds
    FsParser --> FileInfo : produces
    AnalyzerPluginType --> FileInfo : receives in CheckFile
```

Sources: [pkg/analyzer/analyzer.go:41-104](), [pkg/fsparser/fsparser.go:19-97]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Building.md](Building.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [Readme.md](Readme.md)

</details>



This page covers the minimum steps required to install dependencies, build the `fwanalyzer` binary, and run a first analysis against a filesystem image. It does not cover the full configuration reference — for that, see [Configuration Reference](#3). For a conceptual overview of the tool's architecture, see [Overview](#1).

---

## What fwanalyzer Does

`fwanalyzer` takes two primary inputs — a **filesystem image** and a **TOML config file** — and produces a **JSON report** listing rule violations, informational findings, and extracted data.

**Minimal invocation:**

```sh
fwanalyzer -cfg system_fwa.toml -in system.img -out report.json
```

**End-to-end data flow:**

```mermaid
flowchart LR
    img["system.img\n(filesystem image)"]
    cfg["system_fwa.toml\n(TOML config)"]
    bin["build/fwanalyzer\n(Go binary)"]
    report["report.json\n(JSON output)"]

    img --> bin
    cfg --> bin
    bin --> report
```

Sources: [Readme.md:79-82]()

---

## Step 1 — Install Dependencies

The canonical dependency list is the [Dockerfile](). The table below maps each external tool to the filesystem type(s) that require it.

| Tool | Package / Source | Required For |
|---|---|---|
| `e2tools` (`e2ls`, `e2cp`) | [github.com/crmulliner/e2tools](https://github.com/crmulliner/e2tools) | `extfs` (ext2/3/4) |
| `mtools` (`mdir`, `mcopy`) | `apt install mtools` | `vfatfs` |
| `squashfs-tools` (`unsquashfs`) | `apt install squashfs-tools` | `squashfs` |
| `ubi_reader` (Python) | [github.com/crmulliner/ubi_reader](https://github.com/crmulliner/ubi_reader) | `ubifs` |
| `cpio` | `apt install cpio` | `cpiofs` |
| Python | `apt install python-setuptools python-lzo` | `ubifs` (ubi_reader dependency) |
| Go (with module support) | golang 1.13+ | building fwanalyzer itself |

> **Note:** SELinux label and capability support for `extfs` and `squashfs` requires the patched `e2tools` and `squashfs-tools` forks at `github.com/crmulliner/`.

For a one-shot Debian/Ubuntu install matching the CI environment:

```sh
apt update && apt -y install e2tools mtools file squashfs-tools unzip \
    python-setuptools python-lzo cpio sudo
# ubi_reader:
wget https://github.com/crmulliner/ubi_reader/archive/master.zip -O ubireader.zip
unzip ubireader.zip && cd ubi_reader-master && python setup.py install
```

Sources: [Dockerfile:1-4](), [Readme.md:7-13]()

---

## Step 2 — Clone and Build

```sh
go get github.com/cruise-automation/fwanalyzer
cd $GOPATH/src/github.com/cruise-automation/fwanalyzer

make deps   # downloads Go module dependencies
make        # builds the binary
```

The output binary is placed at `build/fwanalyzer`.

**Key Makefile targets:**

| Target | Command | Effect |
|---|---|---|
| `deps` | `go mod download` | Downloads Go module dependencies |
| `build` (default) | `go build ... ./cmd/fwanalyzer` | Produces `build/fwanalyzer` |
| `release` | `cp build/fwanalyzer release/fwanalyzer-VERSION-linux-amd64` | Produces versioned artifact |
| `testsetup` | decompresses images, sets capabilities | One-time setup for test fixtures |
| `test` | `go test -count=3 -cover ./...` | Unit tests |
| `integration-test` | `./test/test.py` | Integration tests against real images |
| `ci-tests` | `build` + `test` + `integration-test` | Full CI suite |
| `clean` | `rm -rf build` | Removes build output |
| `distclean` | `clean` + `rm -rf vendor` | Removes build output and vendor dir |

Sources: [Makefile:1-62](), [Building.md:1-39]()

**Build pipeline diagram:**

```mermaid
flowchart TD
    deps["make deps\ngo mod download"]
    build["make build\ngo build -a -ldflags '-w -s'\n-o build/fwanalyzer\n./cmd/fwanalyzer"]
    release["make release\nbuild/fwanalyzer\n→ release/fwanalyzer-VERSION-linux-amd64"]
    binary["build/fwanalyzer"]

    deps --> build --> binary
    binary --> release
```

Sources: [Makefile:13-22]()

---

## Step 3 — Write a Minimal Config

A configuration file is a TOML file with at minimum a `[GlobalConfig]` section that specifies the filesystem type.

```toml
[GlobalConfig]
FsType      = "extfs"
DigestImage = true

[GlobalFileChecks]
WorldWrite = true
Suid       = true

[FileStatCheck."/etc/passwd"]
Uid  = 0
Gid  = 0
Mode = "0644"
```

`FsType` selects the filesystem parser backend. The supported values are:

| `FsType` value | Image Format | External Tool |
|---|---|---|
| `extfs` | ext2/3/4 | `e2ls`, `e2cp` |
| `squashfs` | SquashFS | `unsquashfs` |
| `cpiofs` | CPIO archive | `cpio` |
| `vfatfs` | FAT/VFat | `mtools` |
| `ubifs` | UBIFS | `ubi_reader` (Python) |
| `dirfs` | Host directory | OS syscalls + `cp` |

Sources: [Readme.md:109-134]()

---

## Step 4 — Run an Analysis

```sh
fwanalyzer -cfg system_fwa.toml -in system.img -out report.json
```

To exit with a non-zero status when any offenders are found (useful in CI):

```sh
fwanalyzer -cfg system_fwa.toml -in system.img -out report.json -ee
```

If your config references external scripts, add the scripts directory to `PATH`:

```sh
PATH=$PATH:./scripts fwanalyzer -cfg system_fwa.toml -in system.img -out report.json
```

**CLI flag reference:**

| Flag | Type | Description |
|---|---|---|
| `-cfg` | string | Path to the TOML config file |
| `-in` | string | Filesystem image file or path to a directory |
| `-out` | string | Output path for the JSON report, or `-` for stdout |
| `-extra` | string | Override directory for auxiliary data (filetree, filecmp) |
| `-ee` | bool | Exit with error if any offenders are found |
| `-cfgpath` | string | Search path for included config files (repeatable) |
| `-invertMatch` | bool | Invert regex matches (useful for testing) |

Sources: [Readme.md:71-82]()

---

## Step 5 — Read the Report

The JSON report has four top-level keys:

```json
{
    "fs_type": "extfs",
    "image_digest": "9d5fd9acc...",
    "image_name": "system.img",
    "data": {
        "Version": "1.2.3"
    },
    "informational": {
        "/bin": ["CheckFileTree: new file: 40755 1001:1001 1024 0 SeLinux label: -"]
    },
    "offenders": {
        "/etc/passwd": ["File Uid not allowed, Uid = 123"],
        "/world":      ["File is WorldWriteable, not allowed"]
    }
}
```

| Key | Content |
|---|---|
| `fs_type` | Filesystem parser used |
| `image_digest` | SHA-256 of the image (if `DigestImage = true`) |
| `data` | Key/value pairs extracted by `DataExtract` rules |
| `informational` | Non-blocking findings (e.g. file tree changes) |
| `offenders` | Rule violations; non-empty means the check failed |

Sources: [Readme.md:33-61]()

---

## How CLI Flags Map to Internal Components

```mermaid
flowchart LR
    cfgFlag["-cfg path/to/config.toml"]
    inFlag["-in system.img"]
    outFlag["-out report.json"]
    extraFlag["-extra path/"]
    cfgpathFlag["-cfgpath path/"]

    NewFromConfig["pkg/analyzer\nNewFromConfig()"]
    FsParser["fsparser.FsParser\n(interface)"]
    AnalyzerCore["pkg/analyzer\nAnalyzer (core)"]
    JsonReport["pkg/analyzer\nAnalyzer.JsonReport()"]

    cfgFlag --> NewFromConfig
    cfgpathFlag --> NewFromConfig
    inFlag --> FsParser
    extraFlag --> AnalyzerCore
    NewFromConfig --> AnalyzerCore
    FsParser --> AnalyzerCore
    AnalyzerCore --> JsonReport
    JsonReport --> outFlag
```

Sources: [Readme.md:71-87](), [Makefile:34-38]()

---

## Next Steps

- **Full configuration options:** [Configuration Reference](#3) covers all TOML sections including `FileContent`, `DataExtract`, `FileTreeCheck`, and `DirContent`.
- **External tool dependencies in depth:** [Installation and Dependencies](#2.1)
- **All Makefile targets explained:** [Building from Source](#2.2)
- **Available analyzer plugins:** [Analyzer Plugins](#5)
- **Device-level orchestration via `check.py`:** [Device Workflows](#7)

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Building.md](Building.md)
- [Dockerfile](Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page covers all prerequisites needed to build and run `fwanalyzer`: system-level packages, external binaries, and Go module dependencies. It explains which external tool is required by which filesystem parser implementation.

For instructions on compiling the binary after dependencies are satisfied, see [Building from Source](#2.2). For an overview of how the filesystem parsers use these tools at runtime, see [Filesystem Parsers](#4).

---

## Canonical Dependency Reference

The [Dockerfile]() is the authoritative source of truth for all dependencies. It defines the exact environment used in CI and for reproducible builds.

[Dockerfile:1-10]()

The base image is `golang:1.13`. All system packages are installed via `apt`, and `ubi_reader` is installed from source via `python setup.py install`.

---

## System Package Dependencies

The table below maps each required system package to the filesystem parser(s) that depend on it.

| Package | Used By | Filesystem Type |
|---|---|---|
| `e2tools` (`e2ls`, `e2cp`) | `pkg/extparser` | ext2 / ext3 / ext4 |
| `mtools` (`mdir`, `mcopy`) | `pkg/vfatparser` | FAT / vfat |
| `squashfs-tools` (`unsquashfs`) | `pkg/squashfsparser` | SquashFS |
| `cpio` | `pkg/cpioparser` | CPIO archives |
| `python`, `python-setuptools`, `python-lzo` | `pkg/ubifsparser` | UBI filesystem |
| `unzip` | Build-time only | Used to unpack `ubi_reader` |
| `file` | General utilities | Runtime file type detection |
| `sudo` | Test infrastructure | Capability testing in `make testsetup` |

[Dockerfile:3-4]()

### Installing System Packages

On a Debian/Ubuntu host:

```sh
apt install e2tools mtools file squashfs-tools python-setuptools python-lzo cpio sudo
```

### Installing ubi_reader

`ubi_reader` is not available as a standard apt package. Install it from source:

```sh
wget https://github.com/crmulliner/ubi_reader/archive/master.zip -O ubireader.zip
unzip ubireader.zip
cd ubi_reader-master
python setup.py install
```

[Dockerfile:4]()

---

## Tool-to-Parser Dependency Diagram

**External Binary Dependencies by Parser Package**

```mermaid
graph TD
    EP["pkg/extparser\nExt2Parser"]
    SP["pkg/squashfsparser\nSquashFSParser"]
    CP["pkg/cpioparser\nCpioParser"]
    DP["pkg/dirparser\nDirParser"]
    VP["pkg/vfatparser\nVfatParser"]
    UP["pkg/ubifsparser\nUbifsParser"]

    EP -->|"e2ls, e2cp"| E2["e2tools"]
    SP -->|"unsquashfs"| SQ["squashfs-tools"]
    CP -->|"cpio -tvn"| CPIO["cpio"]
    DP -->|"syscall.Lstat\nGetxattr, cp"| OS["OS / libc"]
    VP -->|"mdir, mcopy"| MT["mtools"]
    UP -->|"ubireader_extract_files\nubireader_display_info"| UBI["ubi_reader (Python)"]
```

Sources: [Dockerfile:3-4](), [Building.md:1-10]()

---

## Go Module Dependencies

`fwanalyzer` uses Go modules. The module definition is in [go.mod:1-9]().

| Module | Version | Purpose |
|---|---|---|
| `github.com/BurntSushi/toml` | `v0.3.1` | TOML configuration file parsing |
| `github.com/bmatcuk/doublestar` | `v1.1.4` | Glob pattern matching (used in `globalfilechecks`, `filecontent`) |
| `github.com/google/go-cmp` | `v0.2.0` | Deep equality comparison (used in tests) |

[go.mod:5-9]()

The exact checksums for these modules are pinned in [go.sum:1-7]().

### Fetching Go Dependencies

Run the following before the first build:

```sh
make deps
```

This invokes `go mod download` to fetch all modules declared in `go.mod`.

[Building.md:18-25]()

---

## Go Version Requirement

`fwanalyzer` requires **Go 1.13** or later (the first Go release with stable module support via `go.mod`).

[go.mod:3]()

The Dockerfile base image `golang:1.13` reflects this minimum version.

[Dockerfile:1]()

---

## Summary: Dependency-to-Feature Map

**Mapping packages to the capabilities they enable**

```mermaid
flowchart LR
    subgraph "System Packages"
        e2tools["e2tools"]
        squashfs["squashfs-tools"]
        cpio_pkg["cpio"]
        mtools["mtools"]
        ubireader["ubi_reader\n(Python)"]
        python["python +\npython-lzo +\npython-setuptools"]
    end

    subgraph "Go Modules"
        toml["BurntSushi/toml"]
        doublestar["bmatcuk/doublestar"]
        gocmp["google/go-cmp"]
    end

    subgraph "fwanalyzer features"
        extfs["extfs support\n(ext2/3/4)"]
        sqfs["squashfs support"]
        cpiofs["cpiofs support"]
        vfatfs["vfatfs support"]
        ubifs["ubifs support"]
        config["TOML config parsing"]
        glob["Glob pattern matching\n(BadFiles, ScriptOptions)"]
        testing["Test assertions"]
    end

    e2tools --> extfs
    squashfs --> sqfs
    cpio_pkg --> cpiofs
    mtools --> vfatfs
    python --> ubireader
    ubireader --> ubifs
    toml --> config
    doublestar --> glob
    gocmp --> testing
```

Sources: [Dockerfile:3-4](), [go.mod:1-9](), [Building.md:1-10]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Building.md](Building.md)
- [Makefile](Makefile)
- [test/e2cp](test/e2cp)
- [test/test.img.gz](test/test.img.gz)

</details>



This page covers the complete build pipeline for `fwanalyzer`: Makefile targets, the Go compilation process, test environment setup, and the structure of release artifacts. For information about required system dependencies (e.g., `e2tools`, `mtools`, `squashfs-tools`), see [Installation and Dependencies](#2.1). For the CI/CD pipeline and linting workflows, see [Build System and CI/CD](#8.1).

---

## Prerequisites

Before building, ensure Go (with module support) is installed and `$GOPATH` is configured. The full dependency list is tracked in the `Dockerfile`, which is the canonical reference for what is needed at runtime and test time.

Download Go module dependencies before the first build:

```sh
make deps
```

This runs `go mod download` [Makefile:59-61]().

---

## Makefile Target Reference

All build operations are driven by the `Makefile` at the repository root. The following table summarizes every defined target.

| Target | Depends On | Description |
|---|---|---|
| `all` | `build` | Default target; alias for `build` |
| `build` | — | Compiles the `fwanalyzer` binary into `build/` |
| `release` | `build` | Copies binary into `release/` with versioned filename |
| `deps` | — | Downloads Go module dependencies (`go mod download`) |
| `modules` | — | Tidies module files (`go mod tidy`) |
| `testsetup` | — | Decompresses test images; sets file capabilities for capability tests |
| `test` | — | Runs all Go unit tests (`-count=3 -cover`) |
| `integration-test` | `build` | Runs the Python integration test suite (`test/test.py`) |
| `ci-tests` | `build`, `test`, `integration-test` | Full CI gate: build + unit tests + integration tests |
| `deploy` | `build` | Alias for `build` (no deploy steps defined) |
| `clean` | — | Removes the `build/` directory |
| `distclean` | `clean` | Removes `build/` and `vendor/` directories |

Sources: [Makefile:1-62]()

---

## Build Pipeline

**Title: Makefile Target Dependency Graph**

```mermaid
flowchart TD
    all["all"] --> build
    release["release"] --> build
    ci["ci-tests"] --> build
    ci --> test
    ci --> integration["integration-test"]
    integration --> build
    deploy["deploy"] --> build

    build["build\ngo build -a -ldflags '-w -s'\n./cmd/fwanalyzer"]
    test["test\ngo test -count=3 -cover ./..."]
    deps["deps\ngo mod download"]
    modules["modules\ngo mod tidy"]
    testsetup["testsetup\ngunzip + sudo setcap"]
    clean["clean\nrm -rf build/"]
    distclean["distclean"] --> clean
    distclean --> vendor["rm -rf vendor/"]
```

Sources: [Makefile:1-62]()

### Go Build Command

The `build` target executes [Makefile:14-17]():

```sh
go mod verify
mkdir -p build
GOOS=$(GOOS) go build -a -ldflags '-w -s' -o build/fwanalyzer ./cmd/fwanalyzer
```

| Flag | Effect |
|---|---|
| `go mod verify` | Confirms module checksums match `go.sum` before building |
| `GOOS=$(GOOS)` | Defaults to `linux`; can be overridden for cross-compilation |
| `-a` | Forces rebuild of all packages, even up-to-date ones |
| `-ldflags '-w -s'` | Strips DWARF debug info (`-w`) and symbol table (`-s`), reducing binary size |
| `-o build/fwanalyzer` | Output path for the compiled binary |
| `./cmd/fwanalyzer` | Entry point package for the binary |

The entry point is located at `cmd/fwanalyzer/`. After a successful build, the binary is at `build/fwanalyzer`.

Sources: [Makefile:3-17](), [Building.md:17-27]()

---

## Release Artifact

The `release` target [Makefile:19-22]() copies the compiled binary into a `release/` directory with a versioned filename:

```
release/fwanalyzer-<VERSION>-linux-amd64
```

The current version is defined at the top of the Makefile [Makefile:7]():

```makefile
VERSION=1.4.1
```

The resulting artifact name follows the pattern `fwanalyzer-1.4.1-linux-amd64`.

**Title: Build and Release Artifact Flow**

```mermaid
flowchart LR
    src["./cmd/fwanalyzer\n(Go source)"]
    gomod["go.mod / go.sum"]
    gobuild["go build -a\n-ldflags '-w -s'"]
    binary["build/fwanalyzer"]
    release["release/fwanalyzer-VERSION-linux-amd64\n(e.g. fwanalyzer-1.4.1-linux-amd64)"]

    src --> gobuild
    gomod --> gobuild
    gobuild --> binary
    binary --> release
```

Sources: [Makefile:7](), [Makefile:19-22]()

---

## Test Environment Setup

Before running tests for the first time, run `make testsetup` [Makefile:24-30]():

```sh
gunzip -c test/test.img.gz    > test/test.img
gunzip -c test/ubifs.img.gz   > test/ubifs.img
gunzip -c test/cap_ext2.img.gz > test/cap_ext2.img
sudo setcap cap_net_admin+p test/test.cap.file
getcap test/test.cap.file
```

The `sudo setcap` call is required for the capability-related tests; it sets `cap_net_admin` on a test file so that the capability-detection logic in `fwanalyzer` can be exercised during testing.

> **Note:** `testsetup` requires `sudo` access. It only needs to be run once per checkout.

Sources: [Makefile:24-30](), [Building.md:29-39]()

---

## Running Tests

### Unit Tests

```sh
make test
```

This executes [Makefile:32-34]():

```sh
PATH="$(PWD)/scripts:$(PWD)/test:$(PATH)" go test -count=3 -cover ./...
```

| Flag | Effect |
|---|---|
| `PATH` extension | Prepends `scripts/`, `test/`, and the current directory so helper binaries (e.g., `e2cp` in `test/`) are found |
| `-count=3` | Runs each test 3 times to catch intermittent failures |
| `-cover` | Reports per-package test coverage |
| `./...` | Runs tests in all packages recursively |

### Integration Tests

```sh
make integration-test
```

This executes [Makefile:36-38]():

```sh
PATH="$(PWD)/scripts:$(PWD)/test:$(PWD)/build:$(PATH)" ./test/test.py
```

The Python script `test/test.py` is the integration test runner. It requires the `fwanalyzer` binary to be present in `build/`, which is why this target depends on `build`. The extended `PATH` also exposes `build/fwanalyzer` directly to the test script.

### Full CI Gate

```sh
make ci-tests
```

Runs `build`, then `test`, then `integration-test` in sequence [Makefile:40-42]().

**Title: Test Execution Flow (Targets, Commands, and File Dependencies)**

```mermaid
flowchart TD
    ts["testsetup"] --> decompressImg["gunzip test/test.img.gz\ngunzip test/ubifs.img.gz\ngunzip test/cap_ext2.img.gz"]
    ts --> setcap["sudo setcap cap_net_admin+p\ntest/test.cap.file"]

    unit["make test\ngo test -count=3 -cover ./..."]
    intg["make integration-test\n./test/test.py"]
    ci["make ci-tests"]

    decompressImg --> unit
    setcap --> unit
    unit --> ci
    intg --> ci
    build["make build\nbuild/fwanalyzer"] --> intg
    build --> ci
```

Sources: [Makefile:24-42](), [Building.md:29-39]()

---

## Cleaning the Build

| Command | Effect |
|---|---|
| `make clean` | Removes the `build/` directory |
| `make distclean` | Removes `build/` and `vendor/` directories |

Use `distclean` to return the working tree to a state that requires re-running `make deps` before the next build [Makefile:51-57]().

Sources: [Makefile:51-57]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [test/test_cfg.base.toml](test/test_cfg.base.toml)

</details>



This page covers the `fwanalyzer` command-line interface and the overall structure of the TOML configuration file: how sections are named, what top-level keys exist, and how multiple config files are composed via the `Include` mechanism. For detailed documentation on individual check sections, see:

- [GlobalConfig and Filesystem Types](#3.1)
- [File Metadata Checks](#3.2)
- [File Content and Data Extraction](#3.3)
- [File Tree Tracking and File Comparison](#3.4)
- [Example Configurations](#3.5)

---

## Command-Line Interface

`fwanalyzer` is invoked as a single binary. All behavior is driven by CLI flags and a TOML config file.

```
fwanalyzer -cfg <config.toml> -in <image_or_dir> -out <report.json>
```

| Flag | Type | Required | Description |
|---|---|---|---|
| `-cfg` | string | Yes | Path to the primary TOML config file |
| `-in` | string | Yes | Filesystem image file or path to a directory |
| `-out` | string | Yes | Output report destination; use `-` for stdout |
| `-cfgpath` | string | No (repeatable) | Additional search paths for `Include`-referenced config files |
| `-extra` | string | No | Override the directory used to resolve `OldTreeFilePath` and `OldFilePath` values at runtime |
| `-ee` | bool flag | No | Exit with a non-zero status code if any offenders are present |
| `-invertMatch` | bool flag | No | Invert all regex matches (used for testing) |

**Example invocations:**

```sh
# Basic usage
fwanalyzer -cfg system_fwa.toml -in system.img -out system_check_output.json

# Fail CI if any offenders found
fwanalyzer -cfg system_fwa.toml -in system.img -out report.json -ee

# Scripts directory on PATH, custom cfgpath for shared configs
PATH=$PATH:./scripts fwanalyzer -cfg system_fwa.toml -in system.img -out report.json -cfgpath devices/

# Redirect filetree baseline reads to a different directory
fwanalyzer -cfg testdir/test.toml -in test.img -out report.json -extra /var/baseline/
```

Sources: [Readme.md:71-87]()

---

## TOML Configuration File Structure

The configuration file is formatted as [TOML](https://toml.io/). Each top-level TOML table corresponds to a specific check or global setting. The `fwanalyzer` binary parses this file via `pkg/analyzer`'s `NewFromConfig()` function and activates the appropriate plugins.

**Top-level section overview:**

| TOML Section | Check Type | Plugin / Component |
|---|---|---|
| `[GlobalConfig]` | Global settings | FsParser selection, digest |
| `[GlobalFileChecks]` | Filesystem-wide rules | `globalfilechecks` plugin |
| `[FileStatCheck."<path>"]` | Per-file metadata | `filestatcheck` plugin |
| `[FilePathOwner."<path>"]` | Directory tree ownership | `filepathowner` plugin |
| `[DirContent."<path>"]` | Directory entry rules | `dircontent` plugin |
| `[FileContent."<name>"]` | File content inspection | `filecontent` plugin |
| `[DataExtract."<name>"]` | Data extraction to report | `dataextract` plugin |
| `[FileTreeCheck]` | Filesystem tree diff | `filetree` plugin |
| `[FileCmp."<name>"]` | File-to-file diff | `filecmp` plugin |
| `[Include."<file.toml>"]` | Config composition | Config loader |

Sources: [Readme.md:103-634](), [test/test_cfg.base.toml:1-100]()

---

## Config-to-Plugin Mapping

The following diagram shows how each TOML section activates a specific plugin within the analyzer core.

**Diagram: TOML Section → Analyzer Plugin Dispatch**

```mermaid
flowchart TD
    TOML["fwanalyzer.toml"]

    subgraph "Global"
        GC["[GlobalConfig]"]
        INC["[Include.\"file.toml\"]"]
    end

    subgraph "Plugins"
        GFC["[GlobalFileChecks]\nglobalfilechecks"]
        FSC["[FileStatCheck.\"/path\"]\nfilestatcheck"]
        FPO["[FilePathOwner.\"/path\"]\nfilepathowner"]
        DC["[DirContent.\"/path\"]\ndircontent"]
        FCC["[FileContent.\"name\"]\nfilecontent"]
        DE["[DataExtract.\"name\"]\ndataextract"]
        FT["[FileTreeCheck]\nfiletree"]
        FC["[FileCmp.\"name\"]\nfilecmp"]
    end

    TOML --> GC
    TOML --> INC
    TOML --> GFC
    TOML --> FSC
    TOML --> FPO
    TOML --> DC
    TOML --> FCC
    TOML --> DE
    TOML --> FT
    TOML --> FC

    GC -->|"selects FsParser\nvia FsType"| FSPARSER["extparser / squashfsparser\ncpioparser / dirparser\nvfatparser / ubifsparser"]
```

Sources: [Readme.md:103-634](), [test/test_cfg.base.toml:1-100]()

---

## The Include Mechanism

The `Include` section allows a config file to pull in another TOML config file. This enables modular composition: shared baseline rules live in a common file, and device-specific configs layer on top.

```toml
[Include."fw_base.toml"]
```

**Resolution rules:**

- The included filename is searched in the directory containing the referencing config file.
- Additional search directories can be added by passing `-cfgpath <dir>` one or more times on the command line.
- `Include` statements can appear anywhere in the file; ordering relative to other sections does not matter.
- Includes are processed recursively — an included file may itself include further files.

**Example structure:**

```
devices/
  fw_base.toml          ← shared GlobalFileChecks, common FileStatChecks
  android/
    system_fwa.toml     ← [Include."fw_base.toml"], device-specific rules
```

Invocation with the above layout:

```sh
fwanalyzer -cfg android/system_fwa.toml \
           -cfgpath devices/ \
           -in system.img \
           -out report.json
```

Sources: [Readme.md:144-154]()

---

## Configuration File Skeleton

The following is a minimal skeleton showing all top-level section types together. Sections that allow multiple instances (keyed by path or name) are shown with placeholder keys.

```toml
[GlobalConfig]
FsType        = "extfs"
FsTypeOptions = "selinux"
DigestImage   = true

[Include."shared_base.toml"]

[GlobalFileChecks]
Suid             = true
SuidAllowedList  = ["/bin/sudo"]
WorldWrite       = true
Uids             = [0, 1001]
Gids             = [0, 1001]
BadFiles         = ["*.bak", "/tmp/**"]

[FileStatCheck."/etc/passwd"]
Uid  = 0
Gid  = 0
Mode = "0644"

[FilePathOwner."/bin"]
Uid = 0
Gid = 0

[DirContent."/home"]
Allowed  = ["alice", "bob"]
Required = ["alice"]

[FileContent."version-check"]
File  = "/etc/version"
RegEx = ".*v2\\..*"
Match = true

[DataExtract."Version"]
File  = "/etc/version"
RegEx = "^version=(\\S+)\\n.*"

[FileTreeCheck]
OldTreeFilePath       = "baseline_tree.json"
CheckPath             = ["/etc", "/bin"]
CheckFileDigest       = true

[FileCmp."passwd-diff"]
File        = "/etc/passwd"
Script      = "diff.sh"
OldFilePath = "old_passwd"
```

Sources: [Readme.md:103-634](), [test/test_cfg.base.toml:1-100]()

---

## Report Output Structure

Every config produces a JSON report. Understanding the output structure helps when reading or post-processing results.

```json
{
  "fs_type": "extfs",
  "image_digest": "9d5fd9acc98...",
  "image_name": "test/test.img",
  "current_file_tree_path": "testtree.json.new",
  "old_file_tree_path": "testtree.json",
  "data": {
    "Version": "1.2.3"
  },
  "informational": {
    "/bin/newfile": ["CheckFileTree: new file: 40755 1001:1001 1024 0 SeLinux label: -"]
  },
  "offenders": {
    "/file2": ["File is WorldWriteable, not allowed"]
  }
}
```

| JSON Field | Populated by |
|---|---|
| `fs_type` | `[GlobalConfig].FsType` |
| `image_digest` | `[GlobalConfig].DigestImage = true` |
| `image_name` | `-in` CLI flag |
| `current_file_tree_path` | `[FileTreeCheck]` — path to newly generated tree |
| `old_file_tree_path` | `[FileTreeCheck].OldTreeFilePath` |
| `data` | `[DataExtract.*]` entries |
| `informational` | Checks with `InformationalOnly = true`, filetree diffs |
| `offenders` | Any check failure not marked informational |

Sources: [Readme.md:32-61]()

---

## Config Section Key Conventions

Several section types are keyed by a name or file path. The key is part of the TOML table header syntax.

**Diagram: Key Syntax by Section Type**

```mermaid
flowchart LR
    subgraph "Keyed by filesystem path"
        FSC_K["[FileStatCheck.\"/etc/passwd\"]"]
        FPO_K["[FilePathOwner.\"/bin\"]"]
        DC_K["[DirContent.\"/home\"]"]
    end

    subgraph "Keyed by arbitrary name"
        FCC_K["[FileContent.\"version-check\"]"]
        DE_K["[DataExtract.\"Version\"]"]
        FC_K["[FileCmp.\"passwd-diff\"]"]
    end

    subgraph "Keyed by filename"
        INC_K["[Include.\"fw_base.toml\"]"]
    end

    subgraph "Singleton"
        GC_K["[GlobalConfig]"]
        GFC_K["[GlobalFileChecks]"]
        FT_K["[FileTreeCheck]"]
    end
```

**`DataExtract` name deduplication:** multiple `DataExtract` entries sharing the same `Name` value are tried in order. The first one that produces output wins. The TOML key (e.g., `"1"`, `"2"`) is just a disambiguation suffix; the `Name` field controls the key in the report's `data` map. See [File Content and Data Extraction](#3.3) for details.

```toml
[DataExtract."1"]
File  = "/etc/versions"
RegEx = ".*Ver=(.+)\\n"
Name  = "Version"

[DataExtract."2"]
File  = "/etc/OSVersion"
RegEx = ".*OS Version: (.+)\\n"
Name  = "Version"
```

Sources: [Readme.md:612-634](), [test/test_cfg.base.toml:93-100]()

---

# Page: GlobalConfig and Filesystem Types

# GlobalConfig and Filesystem Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [pkg/analyzer/analyzer.go](pkg/analyzer/analyzer.go)

</details>



This page documents the `[GlobalConfig]` TOML section — the mandatory top-level block that tells `fwanalyzer` which filesystem backend to use, how to configure it, and whether to hash the image. Configuration of actual file checks (permissions, content, ownership) is covered in pages [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4). For a description of how the chosen `FsType` maps to an `FsParser` implementation at runtime, see [Filesystem Parsers](#4).

---

## The `[GlobalConfig]` Section

Every `fwanalyzer` config file must contain exactly one `[GlobalConfig]` block. It is parsed first by `NewFromConfig` in [pkg/analyzer/analyzer.go:106-140]() before any plugins are loaded. The three fields it accepts are:

| Field | Type | Required | Description |
|---|---|---|---|
| `FsType` | string | **Yes** | Selects the filesystem parser backend |
| `FsTypeOptions` | string | No | Space- or comma-separated flags that tune the selected parser |
| `DigestImage` | bool | No (default `false`) | If `true`, computes a SHA-256 digest of the image and includes it in the report |

**Minimal example:**

```toml
[GlobalConfig]
FsType = "extfs"
```

**Full example:**

```toml
[GlobalConfig]
FsType        = "extfs"
FsTypeOptions = "selinux"
DigestImage   = true
```

**Corresponding report output:**

```json
{
  "fs_type": "extfs",
  "image_digest": "9d5fd9acc98421b46976f283175cc438cf549bb0607a1bca6e881d3e7f323794",
  "image_name": "test/test.img"
}
```

Sources: [pkg/analyzer/analyzer.go:63-67](), [pkg/analyzer/analyzer.go:106-140](), [Readme.md:105-141]()

---

## FsType Values and Parser Mapping

The `FsType` string is matched case-insensitively in `NewFromConfig`. Each value instantiates a different `fsparser.FsParser` implementation. The diagram below maps each string value to its Go package and the external tool it depends on.

**Diagram: FsType strings → Go packages → external tools**

```mermaid
flowchart TD
    cfg["[GlobalConfig]\nFsType = \"...\""]

    cfg -->|"\"extfs\""| EP["extparser.New()\npkg/extparser"]
    cfg -->|"\"dirfs\""| DP["dirparser.New()\npkg/dirparser"]
    cfg -->|"\"vfatfs\""| VP["vfatparser.New()\npkg/vfatparser"]
    cfg -->|"\"squashfs\""| SP["squashfsparser.New()\npkg/squashfsparser"]
    cfg -->|"\"ubifs\""| UP["ubifsparser.New()\npkg/ubifsparser"]
    cfg -->|"\"cpiofs\""| CP["cpioparser.New()\npkg/cpioparser"]

    EP -->|"shells out to"| E2["e2tools\n(e2ls, e2cp)"]
    DP -->|"uses"| OS["OS syscalls\n(syscall.Lstat, Getxattr, cp)"]
    VP -->|"shells out to"| MT["mtools\n(mdir, mcopy)"]
    SP -->|"shells out to"| SQ["squashfs-tools\n(unsquashfs)"]
    UP -->|"shells out to"| UBI["ubi_reader\n(Python scripts)"]
    CP -->|"shells out to"| CPIO["cpio"]
```

Sources: [pkg/analyzer/analyzer.go:119-137](), [Readme.md:108-118]()

---

### FsType Reference Table

| `FsType` value | Go constructor | Image/source type | External dependency |
|---|---|---|---|
| `dirfs` | `dirparser.New()` | Host directory | OS syscalls, `cp` |
| `extfs` | `extparser.New()` | ext2/3/4 image | e2tools (`e2ls`, `e2cp`) |
| `squashfs` | `squashfsparser.New()` | SquashFS image | squashfs-tools (`unsquashfs`) |
| `ubifs` | `ubifsparser.New()` | UBIFS image | ubi_reader (Python) |
| `vfatfs` | `vfatparser.New()` | FAT/VFat image | mtools (`mdir`, `mcopy`) |
| `cpiofs` | `cpioparser.New()` | cpio archive | cpio |

> `FsType` matching is case-insensitive. `"extfs"`, `"ExtFS"`, and `"EXTFS"` all select the ext parser. An unrecognized `FsType` causes a `panic` at startup.

Sources: [pkg/analyzer/analyzer.go:119-137](), [Readme.md:112-118]()

---

## FsTypeOptions Flags

`FsTypeOptions` is a single string that is checked with `strings.Contains` — so flags are space- or comma-separated substrings. Only certain flags are meaningful for each `FsType`; unsupported flags are silently ignored.

**Diagram: which FsTypeOptions flags apply to which FsType**

```mermaid
flowchart LR
    OPT["FsTypeOptions\n(string field)"]

    OPT -->|"contains \"selinux\""| SL["extparser.New()\nselinux = true\nEnables SELinux xattr reads\nvia patched e2tools"]
    OPT -->|"contains \"capabilities\""| CAP["extparser.New()\ncapabilities = true\nEnables Linux capabilities\nreads via patched e2tools"]
    OPT -->|"contains \"securityinfo\""| SI["squashfsparser.New()\nsecurityinfo = true\nEnables both SELinux and\ncapabilities for SquashFS\n(patched squashfs-tools required)"]
    OPT -->|"contains \"fixdirs\""| FD["cpioparser.New()\nfixdirs = true\nSynthesizes missing directory\nentries in cpio archives"]
```

Sources: [pkg/analyzer/analyzer.go:119-135](), [Readme.md:119-124]()

### FsTypeOptions Reference Table

| Flag | Applicable `FsType` | Effect |
|---|---|---|
| `selinux` | `extfs` | Enables reading of SELinux xattr labels from ext images. Requires the patched e2tools build. |
| `capabilities` | `extfs` | Enables reading of Linux capability xattrs from ext images. Requires the patched e2tools build. |
| `securityinfo` | `squashfs` | Enables both SELinux label and Linux capability reads for SquashFS images. Requires the patched squashfs-tools build. |
| `fixdirs` | `cpiofs` | Synthesizes implicit directory entries for files whose parent directories have no explicit entry in the cpio archive. |

> `dirfs`, `ubifs`, and `vfatfs` accept no meaningful `FsTypeOptions` flags.

Sources: [Readme.md:119-124](), [pkg/analyzer/analyzer.go:119-137]()

---

## `DigestImage`

When `DigestImage = true`, `fwanalyzer` calls `util.DigestFileSha256` on the raw image file (or directory path) immediately after the parser is constructed. The hex-encoded SHA-256 digest is stored in the `AnalyzerReport.ImageDigest` field and appears as `"image_digest"` in the JSON report.

This is computed once in `New()` at [pkg/analyzer/analyzer.go:99-101]() and is separate from per-file digest checks described in [3.3](#3.3).

```toml
[GlobalConfig]
FsType      = "squashfs"
DigestImage = true
```

```json
{
  "fs_type": "squashfs",
  "image_digest": "9d5fd9acc98421b46976f283175cc438cf549bb0607a1bca6e881d3e7f323794",
  "image_name": "system.img"
}
```

If `DigestImage` is `false` (the default), the `"image_digest"` key is omitted from the report entirely (the field is tagged `json:"image_digest,omitempty"` at [pkg/analyzer/analyzer.go:72]()).

Sources: [pkg/analyzer/analyzer.go:69-76](), [pkg/analyzer/analyzer.go:87-104](), [Readme.md:125-141]()

---

## How `NewFromConfig` Resolves the Parser

The following diagram traces the code path from config file bytes to an active `fsparser.FsParser` instance.

**Diagram: `NewFromConfig` internal resolution flow**

```mermaid
flowchart TD
    A["NewFromConfig(imagepath, cfgdata)\npkg/analyzer/analyzer.go:106"]
    B["toml.Decode(cfgdata, &config)\nPopulates globalConfigType"]
    C{"config.GlobalConfig.FSType\n(case-insensitive match)"}

    A --> B --> C

    C -->|"\"extfs\""| D["extparser.New(imagepath,\n  selinux bool,\n  capabilities bool)"]
    C -->|"\"dirfs\""| E["dirparser.New(imagepath)"]
    C -->|"\"vfatfs\""| F["vfatparser.New(imagepath)"]
    C -->|"\"squashfs\""| G["squashfsparser.New(imagepath,\n  securityinfo bool)"]
    C -->|"\"ubifs\""| H["ubifsparser.New(imagepath)"]
    C -->|"\"cpiofs\""| I["cpioparser.New(imagepath,\n  fixdirs bool)"]
    C -->|"unknown"| J["panic(\"Cannot find an\nappropriate parser: ...\")"]

    D & E & F & G & H & I --> K["New(fsp, config.GlobalConfig)\nConstructs Analyzer struct"]
    K --> L["Analyzer.fsparser = fsp\nAnalyzer.FSType = cfg.FSType\nDigestImage computed if true"]
```

Sources: [pkg/analyzer/analyzer.go:106-140]()

---

## Relationship to the Rest of the Config File

`[GlobalConfig]` only controls the parser and image-level settings. It does not configure any checks. All other top-level sections in the TOML file configure analyzer plugins:

| TOML Section | Purpose | Documented in |
|---|---|---|
| `[GlobalConfig]` | Parser selection, image digest | This page |
| `[Include."file.toml"]` | Compose multiple config files | [Configuration Reference](#3) |
| `[GlobalFileChecks]` | Filesystem-wide SUID, world-write, UID/GID, BadFiles | [3.2](#3.2) |
| `[FileStatCheck."path"]` | Per-file metadata checks | [3.2](#3.2) |
| `[FileContent."name"]` | File content checks (regex, digest, script, JSON) | [3.3](#3.3) |
| `[DataExtract."name"]` | Data extraction into report | [3.3](#3.3) |
| `[FileTreeCheck]` | Baseline filesystem tree diff | [3.4](#3.4) |
| `[FileCmp."name"]` | Per-file diff against saved baseline | [3.4](#3.4) |
| `[DirContent."path"]` | Allowed/required directory contents | [3.2](#3.2) |

Sources: [Readme.md:103-180](), [pkg/analyzer/analyzer.go:106-140]()

---

# Page: File Metadata Checks

# File Metadata Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [pkg/analyzer/filestatcheck/filestatcheck.go](pkg/analyzer/filestatcheck/filestatcheck.go)
- [pkg/analyzer/globalfilechecks/globalfilechecks.go](pkg/analyzer/globalfilechecks/globalfilechecks.go)
- [test/test_cfg.base.toml](test/test_cfg.base.toml)

</details>



This page documents the four TOML configuration sections that govern file and directory **metadata** enforcement in fwanalyzer: `GlobalFileChecks`, `FileStatCheck`, `FilePathOwner`, and `DirContent`. These checks operate on filesystem metadata (permissions, ownership, labels, capabilities, directory contents) rather than file content. For content-based rules such as regex matching or SHA-256 digests, see [File Content and Data Extraction](#3.3). For file tree diffing across runs, see [File Tree Tracking and File Comparison](#3.4).

---

## How Metadata Checks Fit Into the Pipeline

**Diagram: Metadata check sections → plugin implementations**

```mermaid
flowchart LR
    subgraph "TOML Config"
        GFC["[GlobalFileChecks]"]
        FSC["[FileStatCheck.\"/path\"]"]
        FPO["[FilePathOwner.\"/path\"]"]
        DC["[DirContent.\"/path\"]"]
    end

    subgraph "pkg/analyzer plugins"
        GFCp["globalfilechecks\nglobalfilechecks.go"]
        FSCp["filestatcheck\nfilestatcheck.go"]
        FPOp["filepathowner\nfilepathowner.go"]
        DCp["dircontent\ndircontent.go"]
    end

    GFC --> GFCp
    FSC --> FSCp
    FPO --> FPOp
    DC --> DCp

    GFCp -->|"AddOffender / AddInformational"| Report["JSON Report"]
    FSCp -->|"AddOffender / AddInformational"| Report
    FPOp -->|"AddOffender"| Report
    DCp -->|"AddOffender"| Report
```

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:1-175](), [pkg/analyzer/filestatcheck/filestatcheck.go:1-165](), [Readme.md:156-267]()

---

## GlobalFileChecks

`GlobalFileChecks` applies a set of policy rules to **every file** in the filesystem. It is implemented by the `globalfilechecks` plugin ([pkg/analyzer/globalfilechecks/globalfilechecks.go]()).

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `Suid` | bool | `false` | Fail if any file has the SUID or SGID bit set |
| `SuidAllowedList` | string array | `[]` | Paths exempt from the `Suid` check |
| `WorldWrite` | bool | `false` | Fail if any non-link, non-directory file is world-writable |
| `SELinuxLabel` | bool | `false` | Fail if any file lacks an SELinux label |
| `Uids` | int array | _(skip)_ | Exhaustive list of permitted UIDs; every file must be owned by one of these |
| `Gids` | int array | _(skip)_ | Exhaustive list of permitted GIDs; every file must be owned by one of these |
| `BadFiles` | string array | `[]` | Glob patterns for files that must not exist |
| `BadFilesInformationalOnly` | bool | `false` | Downgrade `BadFiles` matches from offender to informational |
| `FlagCapabilityInformationalOnly` | bool | `false` | Flag files with any capability set as informational only |

> **Note:** `Uids` and `Gids` enforcement is skipped entirely when the respective array is empty. Specifying `Uids = [0]` means every file not owned by root becomes an offender.

> **Backward compatibility:** The field `SuidWhiteList` is accepted as an alias for `SuidAllowedList` ([pkg/analyzer/globalfilechecks/globalfilechecks.go:50-83]()).

### BadFiles Pattern Matching

`BadFiles` entries support three wildcard forms via the `doublestar` library ([pkg/analyzer/globalfilechecks/globalfilechecks.go:149-171]()):

| Pattern | Meaning |
|---|---|
| `?` | Any single character |
| `*` | Any sequence within a single path segment |
| `**` | Any sequence crossing path separators |

Patterns starting with `/` are matched against the file's full path; patterns without a leading `/` are matched against the filename alone.

### Example

```toml
[GlobalFileChecks]
Suid             = true
SuidAllowedList  = ["/bin/sudo"]
WorldWrite       = true
SELinuxLabel     = false
Uids             = [0, 1001, 1002]
Gids             = [0, 1001, 1002]
BadFiles         = ["/tmp/leftover", "*.h", "**/debug/**"]
BadFilesInformationalOnly       = false
FlagCapabilityInformationalOnly = false
```

Example offender output:

```json
"offenders": {
  "/bin/su":    ["File is SUID, not allowed"],
  "/world":     ["File is WorldWriteable, not allowed"],
  "/file1":     ["File Uid not allowed, Uid = 123"],
  "/tmp/leftover": ["File not allowed"]
}
```

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:112-174](), [Readme.md:156-188](), [test/test_cfg.base.toml:4-11]()

---

## FileStatCheck

`FileStatCheck` checks the metadata of a **specific named file or directory**. One TOML section is defined per path. The check is evaluated at `Finalize` time (after full tree traversal) by the `filestatcheck` plugin ([pkg/analyzer/filestatcheck/filestatcheck.go]()).

**Diagram: FileStatCheck evaluation logic at Finalize time**

```mermaid
flowchart TD
    FIN["fileExistType.Finalize()"]
    GFI["a.GetFileInfo(fn)"]
    NOEXIST["AddOffender:\nfile does not exist"]
    LINK["LinkTarget set?\ncheck fi.IsLink()\nand fi.LinkTarget"]
    EMPTY["AllowEmpty=false?\ncheck fi.Size==0\nor fi.IsLink()"]
    MODE["Mode set?\ncompare fi.Mode\nvs parsed octal"]
    GID["Gid >= 0?\ncompare fi.Gid"]
    UID["Uid >= 0?\ncompare fi.Uid"]
    SEL["SELinuxLabel set?\ncompare fi.SELinuxLabel"]
    CAP["Capabilities set?\ncapability.CapsEqual()"]
    RESULT["AddOffender or\nAddInformational"]

    FIN --> GFI
    GFI -->|"error"| NOEXIST
    GFI -->|"ok"| LINK
    LINK --> EMPTY
    EMPTY --> MODE
    MODE --> GID
    GID --> UID
    UID --> SEL
    SEL --> CAP
    CAP --> RESULT
```

Sources: [pkg/analyzer/filestatcheck/filestatcheck.go:85-163]()

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `AllowEmpty` | bool | `false` | If `false`, fail when file size is 0 or file is a symlink |
| `Uid` | int | `-1` | Expected UID; `-1` or omitted skips this check |
| `Gid` | int | `-1` | Expected GID; `-1` or omitted skips this check |
| `Mode` | string | _(skip)_ | Expected Unix mode in octal (e.g. `"0644"`); empty string skips |
| `SELinuxLabel` | string | _(skip)_ | Expected SELinux label; empty string skips |
| `LinkTarget` | string | _(skip)_ | Expected symlink target path; empty string skips |
| `Capability` | string array | _(skip)_ | Expected Linux capabilities (e.g. `["cap_net_admin+p"]`); empty skips |
| `Desc` | string | `""` | Free-text description appended to any failure message |
| `InformationalOnly` | bool | `false` | Downgrade all failures for this entry to informational |

> **Uid/Gid default detection:** The TOML decoder metadata is used to distinguish "field not present" from "field set to 0". If `Uid` or `Gid` is absent, the plugin sets the value to `-1` internally to skip that check ([pkg/analyzer/filestatcheck/filestatcheck.go:60-70]()).

> **Link handling:** If `AllowEmpty` is `false` and the file is a symlink, the check fails regardless of size. If `LinkTarget` is set, the file must be a symlink and its target must match exactly.

### Example

```toml
[FileStatCheck."/etc/passwd"]
AllowEmpty = false
Uid        = 0
Gid        = 0
Mode       = "0644"
Desc       = "passwd must be root-owned and not world-writable"

[FileStatCheck."/usr/bin/ping"]
Uid          = 0
Gid          = 0
Capability   = ["cap_net_raw+p"]
InformationalOnly = false

[FileStatCheck."/etc/localtime"]
LinkTarget = "/usr/share/zoneinfo/UTC"
```

Example offender output:

```json
"offenders": {
  "/etc/passwd": ["File State Check failed: mode found 664 should be 0644 : passwd must be root-owned and not world-writable"]
}
```

Sources: [pkg/analyzer/filestatcheck/filestatcheck.go:30-164](), [Readme.md:204-244](), [test/test_cfg.base.toml:28-52]()

---

## FilePathOwner

`FilePathOwner` enforces that **every file and directory** beneath a given path is owned by a specific `Uid` and `Gid`. Unlike `FileStatCheck`, which targets individual paths, `FilePathOwner` applies ownership constraints recursively to an entire subtree.

Only two parameters are supported per entry:

| Parameter | Type | Description |
|---|---|---|
| `Uid` | int | Required UID for all files under this path |
| `Gid` | int | Required GID for all files under this path |

Multiple paths can be configured independently:

```toml
[FilePathOwner."/bin"]
Uid = 0
Gid = 0

[FilePathOwner."/home/appuser"]
Uid = 1001
Gid = 1001
```

Example offender output:

```json
"offenders": {
  "/dir1/file3": [
    "FilePathOwner Uid not allowed, Uid = 1002 should be = 0",
    "FilePathOwner Gid not allowed, Gid = 1002 should be = 0"
  ]
}
```

Sources: [Readme.md:247-266](), [test/test_cfg.base.toml:20-25]()

---

## DirContent

`DirContent` constrains the **direct contents** of a specific directory. It operates at a single directory level (not recursively) and enforces two complementary rules:

| Field | Type | Description |
|---|---|---|
| `Allowed` | string array | Files/dirs permitted to exist; any entry not in this list is an offender |
| `Required` | string array | Files/dirs that must exist; absence of any entry is an offender |

Both lists support the same wildcard patterns as `BadFiles`: `?`, `*`, and `**`.

> **Constraint:** Only one `DirContent` entry may exist per directory path.

> **Allowed semantics:** `Allowed` is an exhaustive allowlist. Files present in the directory that do not match any `Allowed` pattern are reported as offenders. If a file matches an `Allowed` pattern but is absent, no error is raised — absence is only enforced by `Required`.

### Example

```toml
[DirContent."/home"]
Allowed  = ["alice", "bob", "shared"]
Required = ["alice"]

[DirContent."/etc/init.d"]
Allowed  = ["S??*", "K??*"]
Required = ["S01syslog"]
```

Example offender output for an unexpected file and a missing required file:

```json
"offenders": {
  "/home/mallory": ["File not allowed in directory"],
  "/home/alice":   ["Required file not found"]
}
```

Sources: [Readme.md:472-498](), [test/test_cfg.base.toml:85-91]()

---

## Summary: When to Use Each Check

**Diagram: Metadata check selection guide**

```mermaid
flowchart TD
    Q1{"Scope?"}
    Q1 -->|"Every file in image"| GFC["[GlobalFileChecks]\nglobalfilechecks plugin"]
    Q1 -->|"One specific file/dir"| Q2{"What to check?"}
    Q1 -->|"All files under a path"| FPO["[FilePathOwner.\"/path\"]\nfilepathowner plugin"]
    Q1 -->|"Contents of one directory"| DC["[DirContent.\"/path\"]\ndircontent plugin"]
    Q2 -->|"Mode, Uid, Gid,\nCapabilities, SELinux,\nLinkTarget, empty"| FSC["[FileStatCheck.\"/path\"]\nfilestatcheck plugin"]
    Q2 -->|"File content (regex/digest/script)"| OTHER["See page 3.3"]
```

Sources: [Readme.md:156-498](), [pkg/analyzer/globalfilechecks/globalfilechecks.go:1-175](), [pkg/analyzer/filestatcheck/filestatcheck.go:1-165]()

---

# Page: File Content and Data Extraction

# File Content and Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [pkg/analyzer/dataextract/dataextract.go](pkg/analyzer/dataextract/dataextract.go)
- [pkg/analyzer/filecontent/filecontent.go](pkg/analyzer/filecontent/filecontent.go)
- [pkg/analyzer/filecontent/filecontent_test.go](pkg/analyzer/filecontent/filecontent_test.go)
- [test/test_cfg.base.toml](test/test_cfg.base.toml)

</details>



This page covers the `FileContent` and `DataExtract` configuration sections, which inspect the _contents_ of files in the analyzed filesystem image. `FileContent` enforces content invariants and reports offenders. `DataExtract` pulls values from files and writes them to the `data` map in the JSON report for downstream processing.

For metadata-level file checks (permissions, ownership, modes), see page [3.2](#3.2). For the plugins that implement these features, see pages [5.2](#5.2) and [5.3](#5.3).

---

## FileContent

The `[FileContent."<name>"]` section defines a content check for a specific file (or directory, when using `Script`). Each check uses exactly one of four methods: `RegEx`, `Digest`, `Script`, or `Json`. Specifying more than one method, or none, results in an offender at config load time (see `validateItem` in [pkg/analyzer/filecontent/filecontent.go:57-71]()).

If the target file is never encountered during filesystem traversal, `Finalize()` [pkg/analyzer/filecontent/filecontent.go:109-118]() adds an offender for it.

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `File` | string | required | Full path to the file (or directory when using `Script`) |
| `RegEx` | string | — | POSIX/Go regular expression to match against file content |
| `RegExLineByLine` | bool | `false` | Apply `RegEx` line-by-line; report each matching line |
| `Match` | bool | `false` | `true` = regex must match to pass; `false` = regex must NOT match to pass |
| `Digest` | string | — | Expected SHA-256 hex digest of the file |
| `Script` | string | — | Path to an external script to run against the file |
| `ScriptOptions` | string array | — | `[0]` = filename glob filter; `[1..N]` = extra script args |
| `Json` | string | — | Dot-notation field path with expected value, e.g. `System.Arch:arm64` |
| `Desc` | string | — | Human-readable note appended to offender messages |
| `InformationalOnly` | bool | `false` | Route failures to `informational` instead of `offenders` |

### Check Methods

**FileContent check flow:**

```mermaid
flowchart TD
    CF["CheckFile(fi, filepath)"]
    isFile{"fi.IsFile()\nfi.IsLink()"}
    RegEx["RegEx check\nregexCompile(item.RegEx)\nFileGet + ReadFile"]
    RLbL{"RegExLineByLine?"}
    Digest["Digest check\nFileGetSha256(fn)\nhex compare"]
    Script["Script check\nfi.IsDir()?\nCheckAllFilesWithPath\nor checkFileScript()"]
    Json["Json check\nXtractJsonField(fdata, fields)\nstring compare"]
    Off["AddOffender / AddInformational"]
    Skip["skip"]

    CF --> isFile
    isFile -- "not a regular file" --> Skip
    isFile -- "regular file" --> RegEx
    isFile -- "regular file" --> Digest
    isFile -- "regular file" --> Script
    isFile -- "regular file" --> Json
    RegEx --> RLbL
    RLbL -- "true" --> Off
    RLbL -- "false" --> Off
    Digest --> Off
    Script --> Off
    Json --> Off
```

Sources: [pkg/analyzer/filecontent/filecontent.go:144-274]()

---

#### Method 1: RegEx

The regular expression is compiled first as POSIX via `regexp.CompilePOSIX`, with a fallback to standard Go `regexp.Compile` [pkg/analyzer/filecontent/filecontent.go:124-130]().

- When `RegExLineByLine = false`: the regex is applied to the entire file as a single byte slice.
- When `RegExLineByLine = true`: the file is split on `\n` and the regex is applied to each line. Every matching line is reported as a separate offender entry.

The `Match` flag controls whether a match is the passing or failing condition:

| `Match` | Regex matches | Result |
|---|---|---|
| `true` | yes | pass |
| `true` | no | offender |
| `false` | yes | offender |
| `false` | no | pass |

The `-invertMatch` CLI flag globally inverts all `Match` values at load time [pkg/analyzer/filecontent/filecontent.go:96-98]().

**Example:**
```toml
[FileContent."RegExTest1"]
File  = "/etc/version"
RegEx = ".*Ver=1337.*"
Match = true
```

**Example (line-by-line):**
```toml
[FileContent."NoRootShell"]
File            = "/etc/passwd"
RegEx           = "^root:.*:/bin/sh$"
RegExLineByLine = true
Match           = false
```

Sources: [pkg/analyzer/filecontent/filecontent.go:155-196](), [Readme.md:276-295]()

---

#### Method 2: Digest

Computes the SHA-256 digest of the file using `FileGetSha256` and compares it to the configured hex string. Both sides are decoded from hex before comparison to normalize formatting.

**Example:**
```toml
[FileContent."DigestTest1"]
File   = "/ver"
Digest = "8b15095ed1af38d5e383af1c4eadc5ae73cab03964142eb54cb0477ccd6a8dd4"
```

**Example offender output:**
```json
"/ver": ["Digest (sha256) did not match found = 44c77e... should be = 8b1509..."]
```

Sources: [pkg/analyzer/filecontent/filecontent.go:198-217](), [Readme.md:297-319]()

---

#### Method 3: Script

The file is extracted to a temporary path and the script is invoked. If the script produces any output on stdout or stderr, the file is reported as an offender.

When `File` points to a **directory**, the plugin calls `CheckAllFilesWithPath` [pkg/analyzer/filecontent/filecontent.go:221-223](), which iterates all files in the directory recursively and calls `checkFileScript` for each.

**`ScriptOptions` usage:**

| Index | Role |
|---|---|
| `ScriptOptions[0]` | Glob pattern (doublestar) applied to `fi.Name`; only matching files are passed to the script |
| `ScriptOptions[1..N]` | Extra arguments appended to the script invocation after `--` |

If `ScriptOptions[0]` is present but the filename does not match, the file is silently skipped [pkg/analyzer/filecontent/filecontent.go:308-318]().

**Script invocation signature:**

```
<tmp_filename> <original_path> <uid> <gid> <mode_octal> <selinux_label_or_dash> [--] [arg1] ... [argN]
```

**Example:**
```toml
[FileContent."ElfCheck"]
File          = "/bin"
Script        = "check_file_x8664.sh"
ScriptOptions = ["*.so", "--extra-flag"]
```

Sources: [pkg/analyzer/filecontent/filecontent.go:219-349](), [Readme.md:322-361]()

---

#### Method 4: Json

Reads the target file as JSON and extracts a field by dot-notation path. The extracted value is compared to the expected value (after `:`). All JSON types are compared as strings.

The `Json` field format is: `<dot.path>:<expected_value>`

Array elements can be indexed by position: `items.0` accesses the first element of the `items` array.

**Example:**
```toml
[FileContent."System_Arch"]
File = "/system.json"
Json = "System.Arch:arm64"
Desc = "arch must be arm64"
```

If `System.Arch` equals `"arm32"` in the file:
```json
"/system.json": ["Json field System.Arch = arm32 did not match = arm64, System_Arch, arch must be arm64"]
```

The implementation splits on `:` (limited to two parts) then calls `util.XtractJsonField` [pkg/analyzer/filecontent/filecontent.go:250-270]().

Sources: [pkg/analyzer/filecontent/filecontent.go:231-271](), [Readme.md:363-399]()

---

## DataExtract

The `[DataExtract."<name>"]` section extracts data from files and stores it in the `data` field of the JSON report. Unlike `FileContent`, a failed extraction does not produce an offender — it records an error string as the value for that key.

The extracted values appear in the report as:
```json
"data": {
  "Version": "1.2.3",
  "OSinfo": "customized"
}
```

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `File` | string | yes | Full path to the target file |
| `RegEx` | string | — | Go regex with exactly one capture group |
| `Script` | string | — | Path to script; stdout becomes the extracted value |
| `ScriptOptions` | string array | — | Extra arguments appended after `--` |
| `Json` | string | — | Dot-notation path to a JSON field |
| `Name` | string | — | Override the report key (defaults to the TOML section name) |
| `Desc` | string | — | Description for error messages |

### The `__N` Suffix Convention

TOML requires unique keys. To configure multiple fallback extractions for the same report key, append `__<digit>` to the section name. The plugin strips this suffix and uses the base name [pkg/analyzer/dataextract/dataextract.go:69-74]():

```
[DataExtract."Version__1"]   →  key = "Version"
[DataExtract."Version__2"]   →  key = "Version"
```

The first entry that produces a non-error value fills the key. Subsequent entries for the same name are skipped via the `nameFilled` map [pkg/analyzer/dataextract/dataextract.go:106-112]().

Alternatively, the explicit `Name` field may be used to achieve the same effect.

**Example:**
```toml
[DataExtract."1"]
File  = "/etc/versions"
RegEx = ".*Ver=(.+)\n"
Name  = "Version"

[DataExtract."2"]
File  = "/etc/OSVersion"
RegEx = ".*OS Version: (.+)\n"
Name  = "Version"
```

Sources: [pkg/analyzer/dataextract/dataextract.go:63-81](), [Readme.md:611-634]()

---

### Extraction Methods

**DataExtract flow:**

```mermaid
flowchart TD
    CF["CheckFile(fi, filepath)"]
    isFile{"fi.IsFile()"}
    isLink{"fi.IsLink()"}
    inConfig{"fn in config?"}
    nameFilled{"nameFilled[Name]?"}
    RegEx["RegEx method\nregexp.Compile\nFileGet + ReadFile\nFindAllStringSubmatch"]
    multiMatch{"len(res) > 1?"}
    jsonArr["json.Marshal([]string)\nAddData(Name, jsonArray)"]
    singleVal["AddData(Name, res[0][1])"]
    Script["Script method\nrunScriptOnFile()"]
    Json["Json method\nXtractJsonField(fdata, fields)\nAddData(Name, out)"]
    skip["skip"]
    addErr["AddData(Name, 'DataExtract ERROR: ...')"]

    CF --> inConfig
    inConfig -- "no" --> skip
    inConfig -- "yes" --> isFile
    isFile -- "no" --> skip
    isFile -- "yes" --> isLink
    isLink -- "yes" --> addErr
    isLink -- "no" --> nameFilled
    nameFilled -- "yes" --> skip
    nameFilled -- "no" --> RegEx
    nameFilled -- "no" --> Script
    nameFilled -- "no" --> Json
    RegEx --> multiMatch
    multiMatch -- "yes" --> jsonArr
    multiMatch -- "no" --> singleVal
```

Sources: [pkg/analyzer/dataextract/dataextract.go:93-206]()

---

#### RegEx Extraction

The regex must contain exactly one capture group. The content of the group becomes the extracted value.

If the regex matches **multiple times** in the file, all capture group values are collected into a JSON array string stored as the value. This is useful for extracting repeated entries [pkg/analyzer/dataextract/dataextract.go:150-162]().

**Single match example:**
```toml
[DataExtract."Version"]
File  = "/etc/versions"
RegEx = ".*Ver=(.+)\n"
```
Result: `"Version": "1.2.3"`

**Multiple matches** produce a JSON array:
`"Version": "[\"1.2.3\",\"2.0.0\"]"`

Sources: [pkg/analyzer/dataextract/dataextract.go:120-167]()

---

#### Script Extraction

The script's stdout becomes the extracted value. The `runScriptOnFile` function [pkg/analyzer/dataextract/dataextract.go:210-225]() handles file extraction and invocation.

**Script invocation signature** (identical to `FileContent` script):

```
<tmp_filename> <original_path> <uid> <gid> <mode_octal> <selinux_label_or_dash> [--] [arg1] ... [argN]
```

`ScriptOptions` elements are appended after `--`. Unlike `FileContent.Script`, there is no glob filtering for `DataExtract` — the full `ScriptOptions` array is passed as arguments.

**Example:**
```toml
[DataExtract.scripttest]
File          = "/etc/somefile"
Script        = "extractscripttest.sh"
ScriptOptions = ["--json-output"]
Name          = "script_test"
```

Sources: [pkg/analyzer/dataextract/dataextract.go:169-177](), [pkg/analyzer/dataextract/dataextract.go:210-225]()

---

#### Json Extraction

The target file is parsed as JSON and the field at the dot-notation path is extracted. The value is converted to a string via `util.XtractJsonField`.

```toml
[DataExtract.OS_Info]
File = "/etc/os_version.json"
Json = "System.Info"
Name = "OSinfo"
```

Given:
```json
{ "System": { "Info": "customized" } }
```

Result: `"OSinfo": "customized"`

Sources: [pkg/analyzer/dataextract/dataextract.go:180-203](), [Readme.md:568-606]()

---

## Script Argument Reference

Both `FileContent.Script` and `DataExtract.Script` use the same positional argument convention. The script receives the following arguments:

```mermaid
flowchart LR
    S["script"]
    A1["arg1:\ntmp_filename\n(extracted copy)"]
    A2["arg2:\noriginal_path\n(path in image)"]
    A3["arg3:\nuid\n(decimal)"]
    A4["arg4:\ngid\n(decimal)"]
    A5["arg5:\nmode\n(octal)"]
    A6["arg6:\nselinux_label\nor '-'"]
    A7["'--'\n(separator)"]
    AN["argN:\nScriptOptions[1..N]"]

    S --> A1 --> A2 --> A3 --> A4 --> A5 --> A6
    A6 -.->|"if ScriptOptions present"| A7 --> AN
```

| Position | Value |
|---|---|
| `$1` | Temp path of the extracted file on the host |
| `$2` | Full path of the file within the image |
| `$3` | UID (decimal) |
| `$4` | GID (decimal) |
| `$5` | File mode (octal) |
| `$6` | SELinux label, or `-` if none |
| `--` | Separator (present only if `ScriptOptions` has entries) |
| `$7+` | `ScriptOptions[1]`, `ScriptOptions[2]`, etc. |

> **Note for `FileContent.Script`:** `ScriptOptions[0]` is consumed as a glob filter and is **not** forwarded to the script. Extra script arguments begin at `ScriptOptions[1]`.

> **Note for `DataExtract.Script`:** All `ScriptOptions` elements are forwarded as script arguments (there is no glob filter slot).

Sources: [pkg/analyzer/filecontent/filecontent.go:320-331](), [pkg/analyzer/dataextract/dataextract.go:214-219](), [Readme.md:343-347]()

---

## Configuration Mapping to Code

```mermaid
flowchart LR
    toml_fc["[FileContent.\"name\"]"]
    toml_de["[DataExtract.\"name\"]"]

    fc_struct["contentType struct\n(filecontent.go)"]
    de_struct["dataType struct\n(dataextract.go)"]

    fc_new["New(config, a, MatchInvert)\nfileContentType"]
    de_new["New(config, a)\ndataExtractType"]

    fc_check["fileContentType.CheckFile(fi, filepath)"]
    de_check["dataExtractType.CheckFile(fi, filepath)"]

    fc_fin["fileContentType.Finalize()\nreports unchecked files"]
    de_fin["dataExtractType.Finalize()\n(no-op)"]

    report_off["AddOffender / AddInformational"]
    report_data["AddData(key, value)"]

    toml_fc --> fc_new --> fc_struct
    toml_de --> de_new --> de_struct

    fc_new --> fc_check --> report_off
    de_new --> de_check --> report_data

    fc_new --> fc_fin --> report_off
    de_new --> de_fin
```

Sources: [pkg/analyzer/filecontent/filecontent.go:73-105](), [pkg/analyzer/dataextract/dataextract.go:50-82]()

---

## Validation Rules

`FileContent` enforces that exactly one check method is specified. Specifying two or more methods (or none) causes `validateItem` to return `false`, and an offender is added for the check name immediately at parse time — the check is excluded from all subsequent evaluation [pkg/analyzer/filecontent/filecontent.go:57-101]().

`DataExtract` does not enforce single-method use at parse time; however, within a single `dataType` entry, only one of `RegEx`, `Script`, or `Json` should be set. If multiple are set, all three will be executed sequentially in that order, and each result overwrites the previous value unless `nameFilled` has been set [pkg/analyzer/dataextract/dataextract.go:108-203]().

---

## Practical Examples

### FileContent: Running a script on all binaries in `/bin`

```toml
[FileContent."ensure all elf files are x86 64bit"]
File   = "/bin"
Script = "check_file_x8664.sh"
```

### FileContent: Filtering files by extension when scanning a directory

```toml
[FileContent."ensure bins are stripped"]
File          = "/"
Script        = "check_file_elf_stripped.sh"
ScriptOptions = ["*"]
```

`ScriptOptions[0] = "*"` matches all filenames.

### DataExtract: Version from a text file

```toml
[DataExtract."Version"]
File  = "/ver"
RegEx = "^version=(\\S+)\\n.*"
```

### DataExtract: Fallback extraction with `__N`

```toml
[DataExtract."Version__1"]
File  = "/etc/versions"
RegEx = ".*Ver=(.+)\n"

[DataExtract."Version__2"]
File  = "/etc/OSVersion"
RegEx = ".*OS Version: (.+)\n"
```

Sources: [test/test_cfg.base.toml:53-99](), [Readme.md:514-634]()

---

# Page: File Tree Tracking and File Comparison

# File Tree Tracking and File Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Readme.md](Readme.md)
- [pkg/analyzer/filecmp/filecmp.go](pkg/analyzer/filecmp/filecmp.go)
- [pkg/analyzer/filetree/filetree.go](pkg/analyzer/filetree/filetree.go)

</details>



This page documents two configuration sections — `[FileTreeCheck]` and `[FileCmp]` — that enable **change detection across successive analysis runs**. Both features persist state to disk so that a future invocation can compare the current image against a prior baseline.

For documentation on per-file metadata verification (mode, uid, gid, capabilities), see the File Stat, Tree, and Comparison Plugins page [5.4](). For documentation on file content validation via regex, digest, or script, see [3.3]().

---

## Overview: Stateful Checks

Most fwanalyzer checks are stateless — they evaluate a rule against the current image alone. The two checks described here are different: they maintain persistent state files on disk and compare the current image against a prior run.

| Feature | Config Section | State File | Comparison Method |
|---|---|---|---|
| File Tree Tracking | `[FileTreeCheck]` | JSON snapshot of all file metadata | Internal Go logic comparing `fileInfoSaveType` structs |
| File Comparison | `[FileCmp."name"]` | Raw copy of the monitored file | External shell script called with old and new file paths |

---

## File Tree Tracking (`FileTreeCheck`)

### Purpose

`FileTreeCheck` records every file and directory's metadata (and optionally its SHA-256 digest) to a JSON baseline file. On the next run, it loads that baseline and reports any files that were **added**, **removed**, or **changed**.

All findings are emitted as **informational** entries in the report, not offenders. The intent is to make filesystem drift visible, not to fail the build automatically.

### Configuration Parameters

```toml
[FileTreeCheck]
OldTreeFilePath       = "testtree.json"
CheckPath             = [ "/etc", "/bin" ]
CheckPermsOwnerChange = true
CheckFileSize         = true
CheckFileDigest       = false
SkipFileDigest        = false
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `OldTreeFilePath` | string | — | Path to the baseline JSON file (read on input, `.new` variant written on output) |
| `CheckPath` | string array | `["/"]` | Paths to include in the comparison. Empty array `[]` builds the tree but skips comparison. |
| `CheckPermsOwnerChange` | bool | `false` | Flag file as changed if mode, uid, gid, SELinux label, capabilities, or link target changed |
| `CheckFileSize` | bool | `false` | Flag file as changed if its size changed |
| `CheckFileDigest` | bool | `false` | Flag file as changed if its SHA-256 digest changed |
| `SkipFileDigest` | bool | `false` | Skip SHA-256 computation entirely (useful for very large files) |

> **Note:** If `CheckPath` is not defined in the TOML at all, it defaults to `["/"]`. If it is explicitly set to `[]`, the tree is built but no file comparisons are performed.

Sources: [pkg/analyzer/filetree/filetree.go:40-47](), [Readme.md:435-463]()

---

### Baseline File Location and the `.new` Suffix

The baseline file path (`OldTreeFilePath`) is resolved relative to the config file's directory. The `-extra` CLI flag overrides this base directory.

**Example:**

- Config: `-cfg testdir/test.toml` with `OldTreeFilePath = "testtree.json"`
- Baseline read from: `testdir/testtree.json`
- New tree written to: `testdir/testtree.json.new`

The `.new` suffix is a hard-coded constant `newFileTreeExt = ".new"` defined at [pkg/analyzer/filetree/filetree.go:37]().

The new tree file is **only written** when the tree has actually changed (files added, removed, or — if `CheckPermsOwnerChange` is true — files changed). If nothing changed, no `.new` file is produced and `current_file_tree_path` is omitted from the report.

Sources: [pkg/analyzer/filetree/filetree.go:86-93](), [pkg/analyzer/filetree/filetree.go:240-247](), [Readme.md:441-446]()

---

### Baseline JSON Format

The baseline is stored as a `imageInfoSaveType` struct serialized to pretty-printed JSON.

**Diagram: `fileInfoSaveType` and `imageInfoSaveType` data structures**

```mermaid
classDiagram
    class imageInfoSaveType {
        +string ImageName
        +string ImageDigest
        +fileInfoSaveType[] Files
    }
    class fileInfoSaveType {
        +string Name
        +int64 Size
        +int Uid
        +int Gid
        +uint32 Mode
        +string SELinuxLabel
        +string Capabilities
        +string LinkTarget
        +string Digest
    }
    imageInfoSaveType --> fileInfoSaveType : "contains"
```

Sources: [pkg/analyzer/filetree/filetree.go:57-65]()

---

### Execution Flow

**Diagram: `fileTreeType` plugin lifecycle**

```mermaid
sequenceDiagram
    participant "analyzer.Analyzer" as Core
    participant "filetree.fileTreeType" as FT
    participant "filesystem" as FS
    participant "disk" as Disk

    Core->>FT: "Start() — initialize tree map"
    loop "per file in image"
        Core->>FT: "CheckFile(fi, filepath)"
        FT->>FS: "FileGetSha256(fn) if not SkipFileDigest"
        FT->>FT: "store fileInfoSaveType in tree map"
    end
    Core->>FT: "Finalize()"
    FT->>Disk: "readOldTree() from OldTreeFilePath"
    FT->>FT: "diff: find added, removed, changed"
    alt "tree changed"
        FT->>Disk: "saveTree() to OldTreeFilePath+\".new\""
    end
    FT->>Core: "AddInformational() for each added/removed/changed"
    FT-->>Core: "return JSON report fragment"
```

Sources: [pkg/analyzer/filetree/filetree.go:105-282]()

---

### Change Detection Logic

The diff is computed in `Finalize()` at [pkg/analyzer/filetree/filetree.go:192-282](). Three categories of change are detected:

| Category | How Detected |
|---|---|
| **Removed** | Present in `oldTree`, absent from current `tree` |
| **Added** | Absent from `oldTree`, present in current `tree` |
| **Changed** | Present in both; one or more monitored fields differ |

The fields compared for "changed" status, with the config flag that enables each:

| Field | Always Compared | Requires Flag |
|---|---|---|
| `Mode` | ✓ | — |
| `Uid` | ✓ | — |
| `Gid` | ✓ | — |
| `LinkTarget` | ✓ | — |
| `SELinuxLabel` | ✓ | — |
| `Capabilities` | ✓ (via `capability.CapsEqual`) | — |
| `Size` | — | `CheckFileSize = true` |
| `Digest` | — | `CheckFileDigest = true` |

> The mode, uid, gid, link target, SELinux label, and capabilities fields are **always** included in the stored snapshot but only flagged as a change when `CheckPermsOwnerChange = true`.

Sources: [pkg/analyzer/filetree/filetree.go:214-226]()

---

### Report Output

The `Finalize()` method returns a JSON fragment that is merged into the top-level report. It populates `old_file_tree_path` and, if the tree was updated, `current_file_tree_path`.

**Example report fragment:**

```json
{
    "old_file_tree_path": "test/oldtree.json",
    "current_file_tree_path": "test/oldtree.json.new",
    "informational": {
        "/bin/newbinary": ["CheckFileTree: new file: 40755 1001:1001 1024 0 SELinux label: -"],
        "/bin/oldbinary": ["CheckFileTree: file removed: 40755 1001:1001 2048 0 SELinux label: -"],
        "/etc/config":    ["CheckFileTree: file perms/owner/size/digest changed from: 100644 0:0 512 abc SELinux label: - to: 100755 0:0 512 abc SELinux label: -"]
    }
}
```

The string representation of each file is produced by `fiToString()` at [pkg/analyzer/filetree/filetree.go:285-291](), which formats as:

```
<mode_octal> <uid>:<gid> <size> <digest> SELinux label: <label>
```

Sources: [pkg/analyzer/filetree/filetree.go:266-281](), [Readme.md:465-470]()

---

## File Comparison (`FileCmp`)

### Purpose

`FileCmp` performs a **content-level diff** of a specific file between runs. Where `FileTreeCheck` compares digest hashes, `FileCmp` extracts both the old and current file to a temp directory and passes them to an external script for arbitrary comparison logic (e.g., a `diff`, or a custom semantic comparison).

### Configuration Parameters

```toml
[FileCmp."test.txt"]
File              = "/test.txt"
Script            = "diff.sh"
OldFilePath       = "test.txt"
ScriptOptions     = []
InformationalOnly = true
```

| Parameter | Type | Required | Description |
|---|---|---|---|
| `File` | string | ✓ | Full path of the file inside the image |
| `Script` | string | ✓ | Path to the comparison script |
| `OldFilePath` | string | ✓ | Path on host where the old version is stored |
| `ScriptOptions` | string array | — | Additional arguments appended after `--` |
| `InformationalOnly` | bool | — | If true, output goes to `informational` instead of `offenders` |

> Entries missing either `OldFilePath` or `Script` are silently skipped during config parsing. See [pkg/analyzer/filecmp/filecmp.go:62-65]().

Sources: [pkg/analyzer/filecmp/filecmp.go:34-42](), [Readme.md:401-433]()

---

### Two-Phase Execution Model

`FileCmp` operates in two distinct phases depending on whether a saved baseline exists:

**Diagram: `filecmp.fileCmpType.CheckFile` decision flow**

```mermaid
flowchart TD
    A["CheckFile called for matching file"]
    B{"fi.IsFile() and not fi.IsLink()"}
    C["AddOffender: not a file or is a link"]
    D["FileGet: extract current file to tmpfn"]
    E{"fileExists(item.OldFilePath)"}
    F["copyFile(OldFilePath+\".new\", tmpfn)"]
    G["AddInformational: saved file for next run"]
    H["makeTmpFromOld(OldFilePath) -> oldTmp"]
    I["exec.Command(Script, fi.Name, oldTmp, tmpfn, ...)"]
    J{"len(out) > 0?"}
    K["AddOffender or AddInformational based on InformationalOnly"]
    L["RemoveFile tmpfn and oldTmp"]

    A --> B
    B -- "no" --> C
    B -- "yes" --> D
    D --> E
    E -- "not found (first run)" --> F
    F --> G
    E -- "found (subsequent run)" --> H
    H --> I
    I --> J
    J -- "yes" --> K
    J -- "no" --> L
    K --> L
```

Sources: [pkg/analyzer/filecmp/filecmp.go:130-194]()

---

### Script Invocation

The comparison script is called with the following positional arguments:

```
<OrigFilename> <oldFile_tmp_path> <newFile_tmp_path> [--] [argument 1] ... [argument N]
```

| Position | Value |
|---|---|
| `$1` | `fi.Name` — the original filename (basename only) |
| `$2` | Temp path of the old file (copy of `OldFilePath`) |
| `$3` | Temp path of the current file (extracted from image) |
| `$4+` | `--` separator followed by `ScriptOptions` elements |

If the script produces **any output** on stdout or stderr (`CombinedOutput()`), the check is marked as failed. Both temp files are cleaned up after the script exits regardless of result.

Sources: [pkg/analyzer/filecmp/filecmp.go:164-183]()

---

### `OldFilePath` Resolution and the `.new` Suffix

Like `FileTreeCheck`, the `OldFilePath` is resolved relative to the config file directory, and the `-extra` CLI flag overrides this base directory. This is applied in `New()` at [pkg/analyzer/filecmp/filecmp.go:72-74]().

On the **first run** (when `OldFilePath` does not yet exist), the current file is saved to `OldFilePath + ".new"`. The operator must rename this to `OldFilePath` to activate the comparison on subsequent runs. An informational message `"FileCmp: saved file for next run"` is added to the report.

Sources: [pkg/analyzer/filecmp/filecmp.go:149-157]()

---

### Multiple `FileCmp` Entries for the Same File

Multiple `[FileCmp."name"]` blocks can reference the same `File` path. The plugin stores checks in a `map[string][]cmpType` where the key is the file path and the value is a slice of `cmpType`. All matching checks are executed independently for each file encounter.

Sources: [pkg/analyzer/filecmp/filecmp.go:44-82]()

---

## Comparison of the Two Mechanisms

| Aspect | `FileTreeCheck` | `FileCmp` |
|---|---|---|
| **Scope** | Entire filesystem (filtered by `CheckPath`) | Specific named files |
| **State stored** | JSON metadata snapshot | Raw file copy |
| **Comparison logic** | Internal Go struct diff | External script |
| **First-run behavior** | Tree built; `.new` written only if drift detected | File saved as `OldFilePath.new`; no diff run |
| **Output category** | Always `informational` | `offenders` by default; `informational` if `InformationalOnly = true` |
| **Content-level diff** | Optional via `CheckFileDigest` | Yes, via user-supplied script |
| **Plugin struct** | `filetree.fileTreeType` | `filecmp.fileCmpType` |
| **Go package** | `pkg/analyzer/filetree` | `pkg/analyzer/filecmp` |

Sources: [pkg/analyzer/filetree/filetree.go](), [pkg/analyzer/filecmp/filecmp.go]()

---

# Page: Example Configurations

# Example Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [devices/android/system.toml](devices/android/system.toml)
- [devices/generic/root.toml](devices/generic/root.toml)
- [test/test_cfg.base.toml](test/test_cfg.base.toml)

</details>



This page walks through complete, annotated TOML configuration examples drawn from the repository's `devices/` directory: a generic Linux root filesystem config and an Android `system.img` config. It explains how the `[Include]` mechanism composes multiple config files and how device-specific checks are modularized.

For the full reference of every configuration key and its semantics, see:
- [GlobalConfig and Filesystem Types](#3.1)
- [File Metadata Checks](#3.2)
- [File Content and Data Extraction](#3.3)
- [File Tree Tracking and File Comparison](#3.4)

---

## Configuration Anatomy

Every fwanalyzer config file is a TOML document consumed by `pkg/analyzer`'s `NewFromConfig()`. The sections map one-to-one to analyzer plugins.

**Diagram: TOML Sections → Analyzer Plugins**

```mermaid
flowchart TD
    T["fwanalyzer.toml"]

    subgraph "Sections in every example config"
        GC["[GlobalConfig]\nFsType, FsTypeOptions, DigestImage"]
        GFC["[GlobalFileChecks]\nSuid, SuidAllowedList, WorldWrite,\nSeLinuxLabel, Uids, Gids, BadFiles"]
        FTC["[FileTreeCheck]\nOldTreeFilePath, CheckPermsOwnerChange,\nCheckFileSize, CheckFileDigest"]
        FPO["[FilePathOwner.\"/path\"]\nUid, Gid"]
        FSC["[FileStatCheck.\"/path\"]\nMode, Uid, Gid, AllowEmpty"]
        FCC["[FileContent.\"name\"]\nFile, Script, RegEx, Digest"]
        INC["[Include.\"file.toml\"]\nComposed sub-configs"]
    end

    T --> GC
    T --> GFC
    T --> FTC
    T --> FPO
    T --> FSC
    T --> FCC
    T --> INC

    GC -->|"selects FsParser"| FSP["extparser / squashfsparser /\ncpioparser / dirparser / ..."]
    GFC -->|"configures"| GFP["globalfilechecks plugin"]
    FTC -->|"configures"| FTP["filetree plugin"]
    FPO -->|"configures"| FPOP["filepathowner plugin"]
    FSC -->|"configures"| FSCP["filestatcheck plugin"]
    FCC -->|"configures"| FCCP["filecontent plugin"]
    INC -->|"merged at load time"| T
```

Sources: [devices/generic/root.toml:1-71](), [devices/android/system.toml:1-32](), [Readme.md:103-463]()

---

## Generic Linux Root Filesystem Config

The file [devices/generic/root.toml:1-71]() is a starting-point template for any Linux device running an ext2/3/4 root partition.

### GlobalConfig

```toml
[GlobalConfig]
FsType = "extfs"
DigestImage = true
```

- `FsType = "extfs"` selects the `extparser` backend, which shells out to `e2ls` and `e2cp`.
- `DigestImage = true` records a SHA-256 digest of the image in the JSON report's `image_digest` field.
- No `FsTypeOptions` are set, so SELinux and capability parsing are both disabled.

Sources: [devices/generic/root.toml:3-5]()

### GlobalFileChecks

```toml
[GlobalFileChecks]
Suid = true
SuidAllowedList = []
SeLinuxLabel = false
WorldWrite = true
Uids = [0]
Gids = [0]
BadFiles = [ "/usr/sbin/sshd", "/usr/sbin/tcpdump" ]
```

| Key | Value | Intent |
|-----|-------|--------|
| `Suid` | `true` | Any SUID/SGID file not in `SuidAllowedList` is an offender |
| `SuidAllowedList` | `[]` | No SUID binaries are permitted |
| `SeLinuxLabel` | `false` | SELinux label presence is not enforced |
| `WorldWrite` | `true` | World-writable files are offenders |
| `Uids` | `[0]` | Only root-owned files are allowed; adjust per device |
| `Gids` | `[0]` | Only root-group files are allowed; adjust per device |
| `BadFiles` | two paths | These binaries must not exist in the image |

`BadFiles` uses `doublestar` glob matching. `/usr/sbin/sshd` and `/usr/sbin/tcpdump` represent tools that should never ship in a production image.

Sources: [devices/generic/root.toml:7-19]()

### FileTreeCheck

```toml
[FileTreeCheck]
OldTreeFilePath = "root_filetree.json"
CheckPermsOwnerChange = true
```

- On first run, produces `root_filetree.json.new` in the config file's directory.
- On subsequent runs, compares the current tree against `root_filetree.json`.
- `CheckPermsOwnerChange = true` flags any file whose owner or mode changed.
- `CheckFileSize` and `CheckFileDigest` default to `false`, so content and size changes are not tracked.

Sources: [devices/generic/root.toml:21-23]()

### FilePathOwner Checks

```toml
[FilePathOwner."/bin"]
Uid = 0
Gid = 0

[FilePathOwner."/sbin"]
Uid = 0
Gid = 0

[FilePathOwner."/usr/bin"]
Uid = 0
Gid = 0

[FilePathOwner."/usr/sbin"]
Uid = 0
Gid = 0
```

Every file or directory under these paths must be owned by UID 0 / GID 0. Any deviation is reported as an offender by the `filepathowner` plugin.

Sources: [devices/generic/root.toml:26-41]()

### FileContent Checks

```toml
[FileContent.bins_stripped]
File = "/"
Script = "check_file_elf_stripped.sh"
Desc = "elf file not stripped"
```

- Runs `check_file_elf_stripped.sh` against every file under `/`.
- The script receives: `<tmp_path> <original_path> <uid> <gid> <mode> <selinux_label>`.
- Any stdout/stderr output from the script flags the file as an offender.

The mount-flag checks use RegEx against `/etc/fstab`:

```toml
[FileContent."mount_flag_noexec"]
File = "/etc/fstab"
RegEx = ".*\\n/dev/sda1[\\t ]+/mnt[\\t ]+ext4[\\t a-z,]+noexec.*\\n.*"
Desc = "sda1 should be mounted noexec"
```

`Match` defaults to `false`, meaning the RegEx **must not** match — a counterintuitive but intentional mode that flags the absence of the expected mount option. Four mount-flag checks are defined: `noexec`, `ro`, `nodev`, `nosuid`. Adjust the device path and mount point for each target.

Sources: [devices/generic/root.toml:43-71]()

---

## Android system.img Config

The file [devices/android/system.toml:1-32]() targets Android's `system.img` partition, which is typically read-only and SELinux-enforcing.

### GlobalConfig

```toml
[GlobalConfig]
FsType = "extfs"
FsTypeOptions = "selinux"
DigestImage = true
```

- `FsTypeOptions = "selinux"` activates the SELinux label parsing path in `extparser`, requiring the patched `e2tools` build.
- This populates the `SeLinuxLabel` field in every `FileInfo` struct.

Sources: [devices/android/system.toml:3-8]()

### GlobalFileChecks

```toml
[GlobalFileChecks]
Suid = true
SuidAllowedList = ["/system/bin/runs-as"]
SeLinuxLabel = true
WorldWrite = false
Uids = [0,1000,1003,1028,1036,2000]
Gids = [0,1000,1003,1028,1036,2000]
BadFiles = [ "/system/xbin/su" ]
```

| Key | Value | Intent |
|-----|-------|--------|
| `SuidAllowedList` | one path | `run-as` is the only permitted SUID binary |
| `SeLinuxLabel` | `true` | Every file must carry an SELinux label; unlabeled files are offenders |
| `WorldWrite` | `false` | Partition is read-only; world-write violations are not expected but not checked |
| `Uids` / `Gids` | Android system UIDs | Android uses a fixed UID namespace; enumerate all valid owners |
| `BadFiles` | `/system/xbin/su` | Root shell must not be present |

Sources: [devices/android/system.toml:9-21]()

### FileTreeCheck

```toml
[FileTreeCheck]
OldTreeFilePath = "system_filetree.json"
CheckPermsOwnerChange = true
CheckFileSize = false
```

Tracks the system partition's file tree across builds. Size changes are intentionally not flagged (`CheckFileSize = false`) to reduce noise from routine binary updates.

Sources: [devices/android/system.toml:23-26]()

### FilePathOwner and Include Composition

```toml
[FilePathOwner."/system/etc"]
Uid = 0
Gid = 0

[Include."android_user_build_checks.toml"]
[Include."android_properties.toml"]
```

The two `[Include]` statements pull in additional config files. This is the primary modularization mechanism.

Sources: [devices/android/system.toml:28-32]()

---

## Include Composition

The `[Include]` statement merges another TOML file's sections into the current config at load time. Sections from the included file are appended to the parent config's rule set.

**Diagram: Include Composition for the Android Config**

```mermaid
flowchart TD
    A["system.toml\n[GlobalConfig]\n[GlobalFileChecks]\n[FileTreeCheck]\n[FilePathOwner.\"/system/etc\"]\n[Include.\"android_user_build_checks.toml\"]\n[Include.\"android_properties.toml\"]"]

    B["android_user_build_checks.toml\n(additional FileContent / FileStatCheck rules)"]
    C["android_properties.toml\n(DataExtract / FileContent rules\nfor build.prop)"]

    D["Merged config consumed by\nanalyzer.NewFromConfig()"]

    A -->|"[Include]"| B
    A -->|"[Include]"| C
    B --> D
    C --> D
    A --> D
```

**Search path resolution:**

- The `-cfgpath` CLI flag sets directories searched for included files.
- Repeating `-cfgpath` adds multiple search directories.
- The `-extra` flag overrides the directory used for `OldTreeFilePath` and `OldFilePath` references.

This pattern lets you maintain a shared base config (e.g., `android_properties.toml` extracting version fields common to all Android devices) and override or extend it in a device-specific top-level file.

Sources: [Readme.md:144-154](), [devices/android/system.toml:31-32]()

---

## Integration Test Configuration

The file [test/test_cfg.base.toml:1-100]() is the integration test's base config. It exercises nearly every plugin in a single file and is a useful reference for the full syntax.

**Diagram: Plugin Coverage in test_cfg.base.toml**

```mermaid
flowchart LR
    CFG["test/test_cfg.base.toml"]

    subgraph "Plugins exercised"
        GFC2["globalfilechecks\nSuid, WorldWrite, Uids, Gids, BadFiles"]
        FTC2["filetree\nOldTreeFilePath=oldtree.json\nCheckPermsOwnerChange\nCheckFileSize\nCheckFileDigest"]
        FPO2["filepathowner\n/dir2 → uid:0 gid:0\n/dir3 → uid:1001 gid:1001"]
        FSC2["filestatcheck\n/file2, /dir2/file22, /ver, /file1"]
        FCC2["filecontent\nScript: check_file_x8664.sh\nScript: check_file_elf_stripped.sh\nScript: script_test.sh\nDigest: /date1, /ver\nRegEx: /ver"]
        DE2["dataextract\nScript: script_test.sh\nRegEx: /ver → Version\nScript: catfile.sh → date1_file"]
        DC2["dircontent\n/dir1 Allowed/Required\n/dir2 Allowed/Required"]
    end

    CFG --> GFC2
    CFG --> FTC2
    CFG --> FPO2
    CFG --> FSC2
    CFG --> FCC2
    CFG --> DE2
    CFG --> DC2
```

Sources: [test/test_cfg.base.toml:1-100]()

### Notable Patterns in the Test Config

**Multiple DataExtract entries sharing a name:**

The test config shows two `DataExtract` entries (`Version` via RegEx, `date1_file` via script), each with a distinct TOML key and different extraction methods. The `__N` suffix convention (documented in [Data Extraction Plugin](#5.3)) allows the same `Name` key to have fallback rules.

[test/test_cfg.base.toml:93-100]()

**DirContent with wildcards:**

```toml
[DirContent."/dir2"]
Allowed=["file?1"]
Required=["file21"]
```

`file?1` uses `filepath.Match`-style single-character wildcards. `Required` entries that are absent become offenders; files not matching any `Allowed` pattern also become offenders.

[test/test_cfg.base.toml:85-91]()

**FileContent Script on a directory:**

```toml
[FileContent."ensure all elf files are x86 64bit"]
File = "/bin"
Script="check_file_x8664.sh"
```

When `File` points to a directory, the `filecontent` plugin runs the script once per file found recursively under that path. `ScriptOptions[0]` can supply a glob pattern to filter which files are visited.

[test/test_cfg.base.toml:53-55]()

---

## Side-by-Side Comparison

| Feature | `devices/generic/root.toml` | `devices/android/system.toml` |
|---|---|---|
| `FsType` | `extfs` | `extfs` |
| `FsTypeOptions` | *(none)* | `selinux` |
| `DigestImage` | `true` | `true` |
| `Suid` | `true`, empty allowlist | `true`, `["/system/bin/runs-as"]` |
| `SeLinuxLabel` | `false` | `true` |
| `WorldWrite` | `true` (flagged) | `false` (not flagged) |
| `Uids` / `Gids` | `[0]` | Android UID set |
| `BadFiles` | `sshd`, `tcpdump` | `/system/xbin/su` |
| `CheckFileSize` | *(default false)* | `false` |
| `CheckFileDigest` | *(default false)* | *(default false)* |
| `[Include]` | *(none)* | Two sub-configs |
| `FileContent` checks | Strip check, fstab mount flags | *(delegated to includes)* |

Sources: [devices/generic/root.toml:1-71](), [devices/android/system.toml:1-32]()

---

# Page: Filesystem Parsers

# Filesystem Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [pkg/analyzer/analyzer.go](pkg/analyzer/analyzer.go)
- [pkg/dirparser/dirparser.go](pkg/dirparser/dirparser.go)
- [pkg/dirparser/dirparser_test.go](pkg/dirparser/dirparser_test.go)
- [pkg/fsparser/fsparser.go](pkg/fsparser/fsparser.go)

</details>



This page describes the `FsParser` interface — the common abstraction that allows `fwanalyzer` to analyze multiple filesystem image formats using a single traversal engine — and gives an overview of each concrete parser implementation. For detailed documentation on each individual parser, see the sub-pages: [ext2/3/4 Parser](#4.1), [SquashFS Parser](#4.2), [CPIO Parser](#4.3), and [Directory and Other Parsers](#4.4). For how the `FsType` config key selects a parser, see [GlobalConfig and Filesystem Types](#3.1).

---

## Role in the Architecture

The `Analyzer` core in `pkg/analyzer/analyzer.go` never talks directly to a filesystem image format. It holds a single field of type `fsparser.FsParser` and calls its methods during tree traversal. Swapping the parser is the only thing that changes when analyzing a different image format.

**Diagram: FsParser Position in the Analysis Pipeline**

```mermaid
flowchart LR
    cfg["GlobalConfig\n(FsType + FsTypeOptions)"]
    nfc["NewFromConfig()"]
    fsp["fsparser.FsParser\n(interface)"]
    iter["iterateFiles()\ncheckRoot()"]
    plug["AnalyzerPluginType\nplugins"]

    cfg --> nfc
    nfc -->|"selects and constructs"| fsp
    fsp -->|"GetDirInfo / GetFileInfo"| iter
    iter --> plug
    fsp -->|"CopyFile"| plug
```

Sources: [pkg/analyzer/analyzer.go:106-140](), [pkg/analyzer/analyzer.go:162-200]()

---

## The `FsParser` Interface

All parsers implement the `FsParser` interface defined in `pkg/fsparser/fsparser.go`.

```
pkg/fsparser/fsparser.go
```

| Method | Signature | Description |
|---|---|---|
| `GetDirInfo` | `(dirpath string) ([]FileInfo, error)` | Returns a flat listing of all entries in the given directory. Does **not** recurse. |
| `GetFileInfo` | `(dirpath string) (FileInfo, error)` | Returns metadata for a single file or directory. |
| `CopyFile` | `(filepath string, dstDir string) bool` | Extracts a file out of the image into a host path. Returns `false` on failure. |
| `ImageName` | `() string` | Returns the image path or directory root passed to `New()`. |
| `Supported` | `() bool` | Returns `true` if the required external tools are present on the host. |

Sources: [pkg/fsparser/fsparser.go:19-31]()

---

## The `FileInfo` Struct

Every `FsParser` method that returns file metadata uses `fsparser.FileInfo`. This struct is the common currency passed to every analyzer plugin's `CheckFile` call.

| Field | Type | Notes |
|---|---|---|
| `Name` | `string` | Filename only (not full path) |
| `Size` | `int64` | File size in bytes |
| `Mode` | `uint64` | POSIX mode bits including file type bits |
| `Uid` | `int` | Numeric owner UID |
| `Gid` | `int` | Numeric owner GID |
| `SELinuxLabel` | `string` | SELinux label, or `"-"` (`SELinuxNoLabel`) if unavailable |
| `Capabilities` | `[]string` | List of POSIX capability strings (e.g. `cap_net_admin+p`), or empty |
| `LinkTarget` | `string` | Symlink target path if the entry is a symlink, empty otherwise |

The struct also provides predicate helper methods used by the analyzer plugins:

| Method | Checks |
|---|---|
| `IsFile()` | `Mode & S_IFMT == S_IFREG` |
| `IsDir()` | `Mode & S_IFMT == S_IFDIR` |
| `IsLink()` | `Mode & S_IFMT == S_IFLNK` |
| `IsSUid()` | `Mode & S_ISUID != 0` |
| `IsSGid()` | `Mode & S_ISGID != 0` |
| `IsWorldWrite()` | `Mode & S_IWOTH != 0` |

Sources: [pkg/fsparser/fsparser.go:33-97]()

---

## Parser Selection

`NewFromConfig` in `pkg/analyzer/analyzer.go` reads the `[GlobalConfig]` section of the TOML file and instantiates the correct parser using a chain of string comparisons on `FSType`. The `FSTypeOptions` string is inspected with `strings.Contains` to pass feature flags to the parser constructors.

**Diagram: FsType String → Parser Constructor**

```mermaid
flowchart TD
    NFC["NewFromConfig(imagepath, cfgdata)"]

    extfs["FSType == extfs"]
    dirfs["FSType == dirfs"]
    vfatfs["FSType == vfatfs"]
    squashfs["FSType == squashfs"]
    ubifs["FSType == ubifs"]
    cpiofs["FSType == cpiofs"]

    EP["extparser.New(imagepath,\nselinux bool,\ncapabilities bool)"]
    DP["dirparser.New(imagepath)"]
    VP["vfatparser.New(imagepath)"]
    SP["squashfsparser.New(imagepath,\nsecurityinfo bool)"]
    UP["ubifsparser.New(imagepath)"]
    CP["cpioparser.New(imagepath,\nfixdirs bool)"]

    NFC --> extfs --> EP
    NFC --> dirfs --> DP
    NFC --> vfatfs --> VP
    NFC --> squashfs --> SP
    NFC --> ubifs --> UP
    NFC --> cpiofs --> CP
```

Sources: [pkg/analyzer/analyzer.go:106-140]()

---

## Parser Implementations Overview

Each parser wraps one or more external host-side binaries or OS syscalls. The `Supported()` method checks that the required binary is available via `exec.LookPath` (or equivalent) before the analysis begins.

**Diagram: Parsers and Their External Dependencies**

```mermaid
graph TD
    IF["fsparser.FsParser (interface)\npkg/fsparser/fsparser.go"]

    EP["extparser\nExt2Parser\npkg/extparser/"]
    SP["squashfsparser\nSquashFSParser\npkg/squashfsparser/"]
    CP["cpioparser\nCpioParser\npkg/cpioparser/"]
    DP["dirparser\nDirParser\npkg/dirparser/"]
    VP["vfatparser\nVfatParser\npkg/vfatparser/"]
    UP["ubifsparser\nUbifsParser\npkg/ubifsparser/"]

    IF --> EP
    IF --> SP
    IF --> CP
    IF --> DP
    IF --> VP
    IF --> UP

    EP -->|"e2ls, e2cp"| E2T["e2tools (external binary)"]
    SP -->|"unsquashfs, cp"| SQT["squashfs-tools (external binary)"]
    CP -->|"cpio"| CPIO["cpio (external binary)"]
    DP -->|"syscall.Lstat\nsyscall.Getxattr\ncp"| OS["OS syscalls + cp"]
    VP -->|"mdir, mcopy"| MT["mtools (external binary)"]
    UP -->|"ubireader_display_files\nubireader_extract_files"| UBI["ubi_reader (Python scripts)"]
```

Sources: [pkg/analyzer/analyzer.go:31-39](), [pkg/dirparser/dirparser.go:19-33]()

---

## Per-Parser Feature Summary

| `FsType` | Go Package | External Dependency | SELinux | Capabilities | Symlink Target | `FsTypeOptions` |
|---|---|---|---|---|---|---|
| `extfs` | `pkg/extparser` | `e2tools` (`e2ls`, `e2cp`) | ✓ (opt) | ✓ (opt) | ✓ | `selinux`, `capabilities` |
| `squashfs` | `pkg/squashfsparser` | `squashfs-tools` (`unsquashfs`) | ✓ (opt) | ✓ (opt) | ✓ | `securityinfo` |
| `cpiofs` | `pkg/cpioparser` | `cpio` | ✗ | ✗ | ✓ | `fixdirs` |
| `dirfs` | `pkg/dirparser` | `cp` (host OS) | ✗ | ✓ | ✓ | none |
| `vfatfs` | `pkg/vfatparser` | `mtools` (`mdir`, `mcopy`) | ✗ | ✗ | ✗ | none |
| `ubifs` | `pkg/ubifsparser` | `ubi_reader` (Python) | ✗ | ✗ | ✓ | none |

Notes:
- SELinux and capability support for `extfs` requires the patched `e2tools` fork at `github.com/crmulliner/e2tools`.
- SELinux and capability support for `squashfs` requires the patched `squashfs-tools` fork at `github.com/crmulliner/squashfs-tools`.
- `securityinfo` in `squashfs` enables both SELinux label and capability parsing together.
- `fixdirs` in `cpiofs` synthesizes directory `FileInfo` entries for archives that contain files under a directory but have no explicit directory entry.

Sources: [Readme.md:1-15](), [pkg/analyzer/analyzer.go:119-137]()

---

## `dirparser` — Inline Example

`dirparser` is the only parser that uses no image file at all; the `imagepath` passed to `New()` is a host directory. It directly calls `syscall.Lstat` for `GetFileInfo` and `syscall.Getxattr` with key `"security.capability"` to populate `FileInfo.Capabilities`. File extraction via `CopyFile` runs the host `cp -a` command.

```
pkg/dirparser/dirparser.go
```

Key implementation details:

| Operation | Mechanism |
|---|---|
| `GetDirInfo` | `os.Open` + `Readdirnames`, then `GetFileInfo` per entry |
| `GetFileInfo` | `syscall.Lstat` → fills `Mode`, `Uid`, `Gid`, `Size`; `syscall.Getxattr` for capabilities; `os.Readlink` for symlinks |
| `CopyFile` | `exec.Command("cp", "-a", src, dst)` |
| `Supported` | `exec.LookPath("cp")` |

Sources: [pkg/dirparser/dirparser.go:45-123]()

---

## `Supported()` and Graceful Failure

Before `RunPlugins()` is called, the main program checks `FsTypeSupported()` on the `Analyzer`. This calls `fsparser.Supported()` on the underlying parser. If the required external binary is missing, the tool exits with a descriptive error message rather than panicking mid-analysis.

```go
// pkg/analyzer/analyzer.go
func (a *Analyzer) FsTypeSupported() (bool, string) {
    if !a.fsparser.Supported() {
        return false, a.config.FSType + ": requires additional tools, please refer to documentation."
    }
    return true, ""
}
```

Sources: [pkg/analyzer/analyzer.go:142-147]()

---

For detailed implementation documentation of each parser, see:

- [ext2/3/4 Parser](#4.1) — `extparser`, `e2ls`/`e2cp`, SELinux and capability flag parsing
- [SquashFS Parser](#4.2) — `squashfsparser`, `unsquashfs` output parsing, UID/GID resolution
- [CPIO Parser](#4.3) — `cpioparser`, `cpio -tvn` parsing, `fixDirs` workaround
- [Directory and Other Parsers](#4.4) — `dirparser`, `vfatparser`, `ubifsparser`

---

# Page: ext2/3/4 Parser

# ext2/3/4 Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/extparser/extparser.go](pkg/extparser/extparser.go)
- [pkg/extparser/extparser_test.go](pkg/extparser/extparser_test.go)
- [test/e2cp](test/e2cp)
- [test/test.img.gz](test/test.img.gz)

</details>



This page documents the `extparser` package, which implements the `fsparser.FsParser` interface for ext2, ext3, and ext4 filesystem images. It covers the `Ext2Parser` struct, how it shells out to `e2ls` and `e2cp`, how the regex is assembled based on enabled features, and the full `getDirList`→`parseFileLine` pipeline.

For the general `FsParser` interface contract and an overview of all parsers, see the [Filesystem Parsers](#4) page. For the squashfs, cpio, dir, vfat, and ubifs parsers, see [SquashFS Parser](#4.2), [CPIO Parser](#4.3), and [Directory and Other Parsers](#4.4).

---

## External Tool Dependencies

The ext parser delegates all filesystem access to the `e2tools` package, specifically two binaries:

| Binary | Constant       | Used for                        |
|--------|----------------|---------------------------------|
| `e2ls` | `e2ToolsLs`    | Directory listing and file info |
| `e2cp` | `e2ToolsCp`    | Copying a file out of the image |

`Supported()` verifies that both binaries are on `PATH` using `exec.LookPath`. If either is missing, `Supported()` returns `false` and the parser cannot be used.

The `e2ls` usage help string is also parsed at runtime to detect whether the installed version supports the `-Z` (SELinux) and `-C` (capabilities) flags. See [Feature Detection](#feature-detection) below.

A pre-compiled `e2cp` ELF binary is committed to `test/e2cp` for use by the integration tests, so the test suite does not require a system-installed `e2cp` on the test runner.

**Sources:** [pkg/extparser/extparser.go:40-43](), [pkg/extparser/extparser.go:189-216](), [test/e2cp]()

---

## The `Ext2Parser` Struct

**Diagram: Ext2Parser struct and its fields**

```mermaid
classDiagram
    class Ext2Parser {
        +string imagepath
        +bool selinux
        +bool capabilities
        +string regexString
        +regexp.Regexp fileinfoReg
        +New(imagepath, selinux, capabilities) Ext2Parser
        +ImageName() string
        +GetDirInfo(dirpath) FileInfo[]
        +GetFileInfo(dirpath) FileInfo
        +CopyFile(filepath, dstdir) bool
        +Supported() bool
        -enableSeLinux()
        -enableCapabilities()
        -getDirList(dirpath, ignoreDot) FileInfo[]
        -parseFileLine(line) FileInfo
    }

    class FsParserInterface {
        <<interface>>
        +GetDirInfo(dirpath) FileInfo[]
        +GetFileInfo(dirpath) FileInfo
        +CopyFile(filepath, dstdir) bool
        +ImageName() string
        +Supported() bool
    }

    FsParserInterface <|.. Ext2Parser : "implements"
```

**Sources:** [pkg/extparser/extparser.go:32-38]()

---

## Constructor and Feature Flags

`New(imagepath string, selinux, capabilities bool)` creates an `Ext2Parser`. The constructor:

1. Sets the base `regexString`.
2. If `selinux` is `true` *and* the installed `e2ls` supports `-Z`, calls `enableSeLinux()` which appends a tab-separated capture group to the regex.
3. If `capabilities` is `true` *and* the installed `e2ls` supports `-C`, calls `enableCapabilities()` which appends another capture group. If SELinux is already enabled, the tab separator is skipped (already included by the SELinux append).
4. Compiles the final `regexString` into `fileinfoReg` via `regexp.MustCompile`.

The `selinux` and `capabilities` fields on the struct track which extensions are active and are checked in `parseFileLine` to decide which capture group indices to read.

**Sources:** [pkg/extparser/extparser.go:45-62](), [pkg/extparser/extparser.go:68-90]()

---

## Regex Construction Pipeline

The regex is built incrementally. Each segment corresponds to one column in the `e2ls` output.

**Diagram: Incremental regex construction in New()**

```mermaid
flowchart TD
    A["Base regex\n(inode, mode, uid, gid, size, date, time, name)"]
    B{"selinux && seLinuxSupported()"}
    C["enableSeLinux()\nappend: tab + selinux_label group"]
    D{"capabilities && capabilitiesSupported()"}
    E["enableCapabilities() — no SELinux\nappend: tab + capability group"]
    F["enableCapabilities() — with SELinux\nappend: capability group (no extra tab)"]
    G["regexp.MustCompile(regexString)\n→ fileinfoReg"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    C --> D
    D -- "yes, no selinux" --> E
    D -- "yes, with selinux" --> F
    D -- "no" --> G
    E --> G
    F --> G
```

The base regex captures 8 groups. SELinux adds group 9. Capabilities add group 9 (no SELinux) or group 10 (with SELinux):

| Capture group | Field     | Notes                              |
|---------------|-----------|------------------------------------|
| `res[0][1]`   | inode     | Not used in `FileInfo`             |
| `res[0][2]`   | mode (octal) | parsed via `strconv.ParseUint` |
| `res[0][3]`   | uid       |                                    |
| `res[0][4]`   | gid       |                                    |
| `res[0][5]`   | size      |                                    |
| `res[0][6]`   | date      | Not stored separately              |
| `res[0][7]`   | time      | Not stored separately              |
| `res[0][8]`   | name      | May contain ` -> target` for links |
| `res[0][9]`   | SELinux label | Only when `selinux == true`    |
| `res[0][9]` or `res[0][10]` | capability string | Depends on `selinux` flag |

**Sources:** [pkg/extparser/extparser.go:45-90](), [pkg/extparser/extparser.go:92-124]()

---

## `getDirList` and `parseFileLine` Pipeline

**Diagram: getDirList / parseFileLine data flow**

```mermaid
flowchart LR
    A["getDirList(dirpath, ignoreDot)"]
    B["Build e2ls args:\n-la\n+ Z if selinux\n+ C if capabilities"]
    C["exec.Command(e2ls, params, imagepath:dirpath)"]
    D["Split output by newline"]
    E["Filter: skip lines starting with '>'"]
    F["parseFileLine(line)"]
    G["FileInfo{Mode, Uid, Gid, Size, Name}"]
    H{"IsLink() && 'name -> target'"}
    I["Split Name and LinkTarget"]
    J{"selinux flag"}
    K["Set SELinuxLabel from group 9"]
    L{"capabilities flag"}
    M["capability.New(capString)\n→ Capabilities slice"]
    N["Return []FileInfo"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "yes" --> I
    H -- "no" --> J
    I --> J
    J -- "yes" --> K
    K --> L
    J -- "no" --> L
    L -- "yes" --> M
    M --> N
    L -- "no" --> N
```

Key behaviors in `getDirList`:

- The `arg` passed to `e2ls` is always formatted as `imagepath:dirpath` (e.g., `disk.img:/etc`).
- Lines beginning with `>` are diagnostic/header output from `e2ls` and are skipped.
- The `ignoreDot` parameter controls whether `.` and `..` entries are filtered out.
- If `e2ls` returns a "File not found by ext2_lookup" error, the error is silently swallowed and `nil, err` is returned. Other errors are printed to `stderr`.

**Sources:** [pkg/extparser/extparser.go:127-156]()

---

## Public Interface Methods

### `GetDirInfo`

`GetDirInfo(dirpath string)` calls `getDirList(dirpath, true)` — dots are filtered. Returns the directory entries as `[]fsparser.FileInfo`.

### `GetFileInfo`

`GetFileInfo(dirpath string)` calls `getDirList(dirpath, false)` — dots are **not** filtered. There are two cases:

- If exactly one entry is returned, it is a regular file or symlink; that entry is returned directly.
- If multiple entries are returned (i.e., the path is a directory), the loop searches for the `.` entry, renames its `Name` to `filepath.Base(dirpath)`, and returns it as the directory's own `FileInfo`.

This design means a single `e2ls` call serves both file and directory metadata queries.

### `CopyFile`

`CopyFile(filepath string, dstdir string)` runs:

```
e2cp  <imagepath>:<filepath>  <dstdir>
```

It returns `true` on success, `false` on any error (with the error printed to `stderr`).

**Sources:** [pkg/extparser/extparser.go:158-187]()

---

## Feature Detection

Both `seLinuxSupported()` and `capabilitiesSupported()` work identically: they run `e2ls` with no arguments and check whether the usage string contains the letter `Z` or `C`, respectively. The upstream `e2tools` package includes these flags only in builds that were compiled with the relevant library support.

```
Usage: e2ls [-acDfilrtZC][-d dir] file
                         ^ ^
                         | capability support
                         SELinux support
```

If either flag is absent from the usage string, a message is printed to `stderr` and the feature is silently disabled regardless of what was requested in the config.

**Sources:** [pkg/extparser/extparser.go:198-216]()

---

## SELinux and Capability Output Formats

When either feature is active, `e2ls` separates the security fields from the filename with a tab character (`\t`). This is why the regex append uses `\t` as a separator.

**Example `e2ls` output lines:**

| Mode | Line format |
|------|-------------|
| Plain (`-la`) | `365  120777     0     0        7 12-Jul-2018 10:15 true` |
| With SELinux (`-laZ`) | `2600  100750     0  2000     1041   1-Jan-2009 03:00 init.environ.rc\tu:object_r:rootfs:s0` |
| With capabilities (`-laC`) | `2600  100750     0  2000     1041   1-Jan-2009 03:00 init.environ.rc\t0x2000001,0x0,0x0,0x0,0x0` |
| With both (`-laZC`) | `... name\tselinux_label capability_string` |

When the capability field is `-`, it indicates no capability is set, and the `Capabilities` field on `FileInfo` is left empty.

Capability string parsing is delegated to `capability.New()` from the `pkg/capability` package.

**Sources:** [pkg/extparser/extparser.go:68-124]()

---

## Test Coverage

The test file at [pkg/extparser/extparser_test.go]() covers:

| Test function       | What it asserts                                                                 |
|---------------------|---------------------------------------------------------------------------------|
| `TestMain`          | `New()` with a real image; `ImageName()` returns the correct path               |
| `TestGetDirList`    | `ignoreDot=true` omits `.`/`..`; `ignoreDot=false` includes them                |
| `TestGetDirInfo`    | Root directory has entries; `CopyFile` extracts a file to the local directory    |
| `TestGetFileInfo`   | Files, directories, and symlinks all resolve correctly; `LinkTarget` is populated |
| `TestCap`           | Capabilities are read correctly from `test/cap_ext2.img`                         |

The test fixtures used are:

- `test/test.img` — general ext2 image with files, directories, and a symlink (`/file_link → file2`)
- `test/cap_ext2.img` — ext2 image with a file `/test` that has `cap_net_admin+p`

**Sources:** [pkg/extparser/extparser_test.go]()

---

# Page: SquashFS Parser

# SquashFS Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/squashfsparser/squashfsparser.go](pkg/squashfsparser/squashfsparser.go)
- [pkg/squashfsparser/squashfsparser_test.go](pkg/squashfsparser/squashfsparser_test.go)
- [test/cap_ext2.img.gz](test/cap_ext2.img.gz)
- [test/squashfs_cap.img](test/squashfs_cap.img)

</details>



This page documents the `squashfsparser` package, which implements the `fsparser.FsParser` interface for SquashFS filesystem images. It covers the `SquashFSParser` struct, its initialization, the lazy file-listing approach, output parsing from `unsquashfs`, UID/GID resolution, security info extraction, and the multi-step file extraction process.

For a description of the `FsParser` interface itself and how parsers are selected by the analyzer, see [Filesystem Parsers](#4). For the other parser implementations, see [ext2/3/4 Parser](#4.1), [CPIO Parser](#4.3), and [Directory and Other Parsers](#4.4).

---

## Overview

The `squashfsparser` package provides a read-only view into a SquashFS image by shelling out to two external binaries: `unsquashfs` (from `squashfs-tools`) and `cp`. It does **not** mount or extract the entire image at construction time. Instead, the complete file listing is built lazily on the first call to `GetDirInfo` or `GetFileInfo`, and individual files are extracted on demand by `CopyFile`.

| Responsibility | External binary |
|---|---|
| List all files/metadata | `unsquashfs` |
| Extract individual files | `unsquashfs` + `cp` |

Sources: [pkg/squashfsparser/squashfsparser.go:34-37]()

---

## Struct and Construction

**SquashFSParser struct**

The central type is `SquashFSParser`, declared at [pkg/squashfsparser/squashfsparser.go:40-45]().

| Field | Type | Purpose |
|---|---|---|
| `fileLineRegex` | `*regexp.Regexp` | Compiled regex used to parse each output line from `unsquashfs` |
| `imagepath` | `string` | Path to the `.squashfs` image on the host |
| `files` | `map[string][]fsparser.FileInfo` | Lazy-loaded cache: directory path → list of entries |
| `securityInfo` | `bool` | Whether to parse capabilities and SELinux labels |

**Construction**

`New(imagepath string, securityInfo bool) *SquashFSParser` at [pkg/squashfsparser/squashfsparser.go:139-152]() creates a parser instance. At construction time:

1. The default regex is compiled for `unsquashfs -lls` output format (without security info).
2. If `securityInfo` is `true`, `securityInfoSupported()` is called to probe whether the installed `unsquashfs` binary supports the `-llS` flag (a patched version). If supported, `enableSecurityInfo()` switches to the extended regex.
3. `files` is left `nil` — the file list is not loaded yet.

**Security info capability probe**

`securityInfoSupported()` at [pkg/squashfsparser/squashfsparser.go:319-327]() runs `unsquashfs` with no arguments and scans the help text for the string `-ll[S]`. If not found, a warning is printed to stderr and security info is disabled silently.

---

**Initialization flow**

```mermaid
flowchart TD
    N["New(imagepath, securityInfo)"]
    setDefaultRegex["set fileLineRegex\n(standard -lls format)"]
    checkSec["securityInfo == true?"]
    probe["securityInfoSupported()\nruns unsquashfs,\nlooks for -ll[S] in help"]
    enable["enableSecurityInfo()\nswitch to extended regex\nset securityInfo = true"]
    warn["print warning to stderr\nsecurityInfo = false"]
    done["return *SquashFSParser\n(files = nil)"]

    N --> setDefaultRegex
    setDefaultRegex --> checkSec
    checkSec -->|"yes"| probe
    checkSec -->|"no"| done
    probe -->|"supported"| enable
    probe -->|"not supported"| warn
    enable --> done
    warn --> done
```

Sources: [pkg/squashfsparser/squashfsparser.go:132-152](), [pkg/squashfsparser/squashfsparser.go:319-327]()

---

## Lazy File List Loading

`loadFileList()` at [pkg/squashfsparser/squashfsparser.go:209-237]() is the core population step. It is guarded by a nil check on `s.files`, so it runs at most once per parser instance.

### Command invocation

Without security info:
```
unsquashfs -d "" -lls <imagepath>
```

With security info (patched `unsquashfs`):
```
unsquashfs -llS -d "" -lls <imagepath>
```

The `-d ""` argument sets the extraction prefix to the empty string. Combined with `-lls`, this causes `unsquashfs` to print all paths with no `squashfs-root/` prefix, making the paths directly usable as absolute paths.

The output of `exec.Command(unsquashfsCmd, args...).CombinedOutput()` is split by newlines. Each line is passed to `parseFileLine`. Successfully parsed entries are inserted into `s.files` keyed by their directory component.

### Internal map structure

```
s.files["/"]           → []FileInfo{ {Name:"dir1",...}, {Name:"file.txt",...} }
s.files["/usr/bin"]    → []FileInfo{ {Name:"sh",...}, ... }
```

Sources: [pkg/squashfsparser/squashfsparser.go:209-237]()

---

## Line Parsing Pipeline

**Standard format (from `-lls`)**

Each non-security line looks like:
```
-rw-r--r-- root/root         32 2019-04-10 14:41 /Filey McFileFace
```

**Security info format (from `-llS`)**

```
drwxr-xr-x administrator/administrator 66 2019-04-08 18:49 squashfs-root	- -
```
The trailing two fields are capabilities and SELinux label, separated by a tab from the path.

---

**parseFileLine flow**

```mermaid
flowchart LR
    input["raw line string"]
    regex["fileLineRegex.FindStringSubmatch(line)"]
    parseMode["parseMode(res[1])\nconvert 10-char string to uint64 bitmask"]
    uid["uidForUsername(res[2])\nparse int OR os/user.Lookup"]
    gid["gidForGroup(res[3])\nparse int OR user.LookupGroup"]
    size["strconv.ParseInt(res[4])"]
    pathSplit["normalizePath(res[7])\npath.Split(path.Clean(...))"]
    linkCheck["is symlink?\nS_IFLNK bit set?"]
    splitArrow["strings.Split(path, \" -> \")"]
    secinfo["securityInfo == true?\nparse res[8] capability.New()\nparse res[9] SELinuxLabel"]
    output["(dirpath string, FileInfo, error)"]

    input --> regex
    regex --> parseMode
    parseMode --> uid
    uid --> gid
    gid --> size
    size --> pathSplit
    pathSplit --> linkCheck
    linkCheck -->|"yes"| splitArrow
    linkCheck -->|"no"| secinfo
    splitArrow --> secinfo
    secinfo --> output
```

Sources: [pkg/squashfsparser/squashfsparser.go:162-207]()

### Mode parsing

`parseMode(mode string) (uint64, error)` at [pkg/squashfsparser/squashfsparser.go:103-114]() requires a 10-character string (e.g. `drwxr-xr-x`). It iterates the `modeFlags` lookup table at [pkg/squashfsparser/squashfsparser.go:74-101](), which maps `(position, character)` pairs to `fsparser` bitmask constants. This table is derived directly from the `unsquashfs` source.

Special cases handled:

| Character | Position | Bits set |
|---|---|---|
| `s` | 3 (owner execute) | `S_IXUSR \| S_ISUID` |
| `S` | 3 | `S_ISUID` only |
| `s` | 6 (group execute) | `S_IXGRP \| S_ISGID` |
| `S` | 6 | `S_ISGID` only |
| `t` | 9 (other execute) | `S_IXOTH \| S_ISVTX` |
| `T` | 9 | `S_ISVTX` only |

### UID/GID resolution

`unsquashfs` converts numeric UIDs and GIDs from the image into usernames and group names using the **host system's** user database at listing time. This means the parser receives strings like `root/root` or `administrator/administrator`, not raw numbers.

`uidForUsername(username string) (int, error)` at [pkg/squashfsparser/squashfsparser.go:47-58]() and `gidForGroup(group string) (int, error)` at [pkg/squashfsparser/squashfsparser.go:60-71]() both follow the same pattern:

1. Try `strconv.Atoi` — if the value is already a number, return it directly.
2. Otherwise, call `user.Lookup(username)` / `user.LookupGroup(group)` from the Go `os/user` standard library and parse the resulting `.Uid` / `.Gid` string.

> **Note:** If the image contains a UID/GID that has no corresponding entry on the host system, `user.Lookup` will fail and `parseFileLine` will return an error for that entry, silently skipping it.

### Symlink handling

When the mode bits indicate `S_IFLNK`, the path field has the form `./dir/file3 -> file1`. The code splits on ` -> ` (with spaces) at [pkg/squashfsparser/squashfsparser.go:191-193](), placing the link name in `fi.Name` and the target in `fi.LinkTarget`.

### Security info fields

When `s.securityInfo` is true, `res[8]` holds the capabilities string (e.g. `cap_net_admin+p`) and `res[9]` holds the SELinux label. A capabilities value of `-` means no capabilities are set and is left as nil. The label is stored as-is, including `-` when absent.

Sources: [pkg/squashfsparser/squashfsparser.go:74-114](), [pkg/squashfsparser/squashfsparser.go:47-71](), [pkg/squashfsparser/squashfsparser.go:199-204]()

---

## Interface Methods

### GetDirInfo

`GetDirInfo(dirpath string) ([]fsparser.FileInfo, error)` at [pkg/squashfsparser/squashfsparser.go:240-246]() calls `loadFileList()` then returns `s.files[path.Clean(dirpath)]`. Returns `nil, nil` (not an error) if the directory has no entries or doesn't exist.

### GetFileInfo

`GetFileInfo(filepath string) (fsparser.FileInfo, error)` at [pkg/squashfsparser/squashfsparser.go:248-267]() calls `loadFileList()`, then:

1. Splits the filepath into `dirpath` and `name` via `normalizePath`.
2. Handles the special case of root `/`: the root directory is stored with key `.` and name `.` in the map.
3. Iterates the slice for `dirpath` looking for a matching `fi.Name`.
4. Returns an error if not found.

### ImageName

`ImageName() string` at [pkg/squashfsparser/squashfsparser.go:306-308]() returns `s.imagepath` unchanged.

### Supported

`Supported() bool` at [pkg/squashfsparser/squashfsparser.go:310-317]() calls `exec.LookPath` for both `unsquashfs` and `cp`. Returns `true` only if both are found in `PATH`.

Sources: [pkg/squashfsparser/squashfsparser.go:240-317]()

---

## CopyFile: Multi-Step Extraction

`CopyFile(filepath string, dstdir string) bool` at [pkg/squashfsparser/squashfsparser.go:270-303]() cannot simply shell out to `unsquashfs -d <dstdir>` because:

- `unsquashfs` refuses to extract to an existing directory.
- It always reproduces the full path structure under the destination root.

The solution is a three-step dance:

```mermaid
sequenceDiagram
    participant C as "CopyFile caller"
    participant T as "ioutil.TempFile"
    participant D as "ioutil.TempDir"
    participant U as "unsquashfs"
    participant CP as "cp -a"

    C->>T: "getExtractFile(filepath)\nwrite filepath string to temp file"
    T-->>C: "extractFile path"
    C->>D: "TempDir(\"\", \"squashfsparser\")"
    D-->>C: "tmpdir"
    C->>U: "unsquashfs -d tmpdir/files -e extractFile imagepath"
    U-->>C: "extracted to tmpdir/files/<filepath>"
    C->>CP: "cp -a tmpdir/files/<filepath> dstdir"
    CP-->>C: "file now at dstdir/<basename>"
    C->>C: "os.RemoveAll(tmpdir)\nos.Remove(extractFile)"
```

**Step 1 – Extract list file:** `getExtractFile(filepath)` at [pkg/squashfsparser/squashfsparser.go:116-130]() writes the target filepath to a `ioutil.TempFile`. `unsquashfs` accepts a `-e` flag pointing to a file listing paths to extract.

**Step 2 – Extract to temp directory:** `unsquashfs -d tmpdir/files -e extractFile imagepath` extracts only the requested file, preserving the full directory path under `tmpdir/files/`.

**Step 3 – Copy to destination:** `cp -a tmpdir/files/<filepath> dstdir` copies the extracted file (with attributes) to the caller-specified destination directory.

Both `tmpdir` and `extractFile` are cleaned up with `defer` regardless of success or failure.

Sources: [pkg/squashfsparser/squashfsparser.go:116-130](), [pkg/squashfsparser/squashfsparser.go:270-303]()

---

## Path Normalization

`normalizePath(filepath string) (dir string, name string)` at [pkg/squashfsparser/squashfsparser.go:154-160]() applies `path.Clean` then `path.Split` to ensure:

- No `.` or `..` components.
- No trailing slash on directory names.
- Consistent `/`-prefixed absolute paths as map keys.

For example, `unsquashfs` may emit paths like `./dir2/file3`; after `path.Clean` this becomes `/dir2/file3`, then `path.Split` yields `dir="/dir2/"`, which is further `path.Clean`ed to `/dir2`.

Sources: [pkg/squashfsparser/squashfsparser.go:154-160]()

---

## Data Flow Summary

```mermaid
flowchart TD
    img["squashfs image file\n(imagepath)"]
    loadFileList["loadFileList()\nguard: s.files != nil"]
    unsquashfs_list["exec: unsquashfs\n-d '' -lls [-llS]\n<imagepath>"]
    lines["split output by newline"]
    parseFileLine["parseFileLine(line)\nfor each line"]
    filesMap["s.files\nmap[dirpath][]FileInfo"]

    GetDirInfo["GetDirInfo(dirpath)\nreturn s.files[clean(dirpath)]"]
    GetFileInfo["GetFileInfo(filepath)\niterate s.files[dirpath]\nfind fi.Name == name"]

    CopyFile["CopyFile(filepath, dstdir)"]
    extractFile["getExtractFile(filepath)\nTempFile with path content"]
    tmpdir["ioutil.TempDir()\n+ /files subdir"]
    unsquashfs_extract["exec: unsquashfs\n-d tmpdir/files\n-e extractFile\n<imagepath>"]
    cp["exec: cp -a\ntmpdir/files/filepath\ndstdir"]
    result["file available\nat dstdir/basename"]

    img --> loadFileList
    loadFileList --> unsquashfs_list
    unsquashfs_list --> lines
    lines --> parseFileLine
    parseFileLine --> filesMap

    filesMap --> GetDirInfo
    filesMap --> GetFileInfo

    CopyFile --> extractFile
    CopyFile --> tmpdir
    extractFile --> unsquashfs_extract
    tmpdir --> unsquashfs_extract
    img --> unsquashfs_extract
    unsquashfs_extract --> cp
    cp --> result
```

Sources: [pkg/squashfsparser/squashfsparser.go:209-303]()

---

## Regex Patterns

Two regex patterns are used depending on whether security info is enabled.

**Standard (`-lls` output)** — compiled in `New` at [pkg/squashfsparser/squashfsparser.go:142]():

```
^([A-Za-z-]+)\s+([\-\.\w]+|\d+)/([\-\.\w]+|\d+)\s+(\d+)\s+(\d+-\d+-\d+)\s+(\d+:\d+)\s+(.*)$
```

| Group | Content |
|---|---|
| 1 | Mode string (e.g. `drwxr-xr-x`) |
| 2 | User name or UID |
| 3 | Group name or GID |
| 4 | File size |
| 5 | Date |
| 6 | Time |
| 7 | File path (including symlink target if applicable) |

**Security info (`-llS` output)** — compiled in `enableSecurityInfo` at [pkg/squashfsparser/squashfsparser.go:134]():

```
^([A-Za-z-]+)\s+([\-\.\w]+|\d+)/([\-\.\w]+|\d+)\s+(\d+)\s+(\d+-\d+-\d+)\s+(\d+:\d+)\s+([\S ]+)\t(\S+)\s+(\S)
```

| Group | Content |
|---|---|
| 1–6 | Same as above |
| 7 | File path (tab-terminated, allows spaces) |
| 8 | Capabilities string (e.g. `cap_net_admin+p` or `-`) |
| 9 | SELinux label (single non-space token) |

Sources: [pkg/squashfsparser/squashfsparser.go:132-150]()

---

## Limitations and Caveats

| Limitation | Detail |
|---|---|
| **xattr support** | `unsquashfs -lls` does not display xattrs. The `TODO` at [pkg/squashfsparser/squashfsparser.go:163]() notes this is unimplemented. |
| **UID/GID resolution** | Usernames unknown on the host cause silent entry-skip errors at parse time. Numeric IDs in the image are preserved correctly. |
| **Security info requires patched `unsquashfs`** | The `-llS` flag is only available in the patched version shipped with fwanalyzer. Standard distro packages will fall back to no security info. |
| **`CopyFile` directory restriction** | `unsquashfs` will not extract to a pre-existing directory; thus a fresh temp directory is always created and discarded per call. |
| **`CopyFile` copies only files** | The `cp -a` step targets the specific file path, not a recursive copy of the image subtree. |

Sources: [pkg/squashfsparser/squashfsparser.go:163](), [pkg/squashfsparser/squashfsparser.go:215-219](), [pkg/squashfsparser/squashfsparser.go:283-302]()

---

# Page: CPIO Parser

# CPIO Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/cpioparser/cpioparser.go](pkg/cpioparser/cpioparser.go)
- [pkg/cpioparser/cpioparser_test.go](pkg/cpioparser/cpioparser_test.go)
- [test/test.cpio](test/test.cpio)

</details>



This page documents the `cpioparser` package (`pkg/cpioparser/`), which implements the `FsParser` interface for CPIO archive images. It covers the archive listing pipeline, regex-based line parsing, mode string decoding, the `fixDirs` mechanism for incomplete archives, and the `CopyFile` extraction flow.

For an overview of the `FsParser` interface that this package implements, see [Filesystem Parsers](#4). For the other parser implementations (ext2/3/4, SquashFS, directory, vfat, ubifs), see pages [4.1](#4.1), [4.2](#4.2), and [4.4](#4.4).

---

## Overview

The `cpioparser` package provides a read-only view of a CPIO archive by shelling out to the system `cpio` binary. It parses the verbose listing output (`cpio -tvn`) into an in-memory directory tree, then satisfies `GetDirInfo`, `GetFileInfo`, and `CopyFile` calls against that tree without re-invoking `cpio` on each request (lazy, cached load).

The parser is selected when `FsType = "cpiofs"` is specified in the `[GlobalConfig]` section of the analysis config. The `fixdirs` option in `FsTypeOptions` controls whether the parser synthesizes missing directory entries.

---

## Struct and Construction

The central type is `CpioParser`, defined in [pkg/cpioparser/cpioparser.go:38-45]().

| Field | Type | Purpose |
|---|---|---|
| `fileInfoReg` | `*regexp.Regexp` | Matches regular files and symlinks |
| `devInfoReg` | `*regexp.Regexp` | Matches character and block device entries |
| `fileLinkReg` | `*regexp.Regexp` | Extracts symlink source and target from a parsed name |
| `imagepath` | `string` | Path to the CPIO archive on the host filesystem |
| `files` | `map[string][]fsparser.FileInfo` | In-memory directory tree (nil until first load) |
| `fixDirs` | `bool` | Whether to synthesize missing parent directory entries |

`New(imagepath string, fixDirs bool)` at [pkg/cpioparser/cpioparser.go:47-62]() constructs a `CpioParser` and compiles the three regular expressions. No I/O is performed at construction time.

Sources: [pkg/cpioparser/cpioparser.go:38-62]()

---

## Archive Listing Pipeline

**Diagram: loadFileList pipeline**

```mermaid
flowchart TD
    A["GetDirInfo / GetFileInfo called"]
    B{"p.files == nil?"}
    C["exec: cpio -tvn --quiet < imagepath"]
    D["loadFileListFromString(output)"]
    E["split lines"]
    F["skip short lines\n(< MIN_LINE_LENGTH=25)"]
    G["skip lines prefixed with 'cpio'"]
    H{"line starts with\n'b' or 'c'?"}
    I["use devInfoReg\nnameIdx=8"]
    J["use fileInfoReg\nnameIdx=7"]
    K["parseFileLine(line)"]
    L["append to p.files[dirpath]"]
    M{"fixDirs == true?"}
    N["fixDir(path, name)"]
    O["return cached p.files"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> O
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "yes" --> I
    H -- "no" --> J
    I --> K
    J --> K
    K --> L
    L --> M
    M -- "yes" --> N
    M -- "no" --> E
    N --> E
```

Sources: [pkg/cpioparser/cpioparser.go:200-238]()

The command invoked is:

```
sh -c "cpio -tvn --quiet < <imagepath>"
```

The `--quiet` flag suppresses the block count summary. Exit status 2 from `cpio` is tolerated (it is emitted on some platforms even on success); any other non-zero exit is treated as an error.

Sources: [pkg/cpioparser/cpioparser.go:200-213]()

---

## Regex Patterns

Three compiled regexes handle the three line formats that `cpio -tvn` produces.

**Diagram: regex-to-line-format mapping**

```mermaid
flowchart LR
    subgraph "Line formats from cpio -tvn"
        LF["-rwxrwxrwx   1 0  0  19 Apr 24 13:37 lib/lib.c"]
        LD["lrwxrwxrwx   1 0  0  19 Apr 24 2019 lib/libnss.so.2 -> libnss-2.18.so"]
        LB["crw-r--r--   1 0  0  4,  64 Apr 24 2019 dev/ttyS0"]
    end

    subgraph "Regexes in CpioParser"
        R1["fileInfoReg\ngroups: mode nlinks uid gid size date name"]
        R2["devInfoReg\ngroups: mode nlinks uid gid major minor date name"]
        R3["fileLinkReg\ngroups: name -> target"]
    end

    LF --> R1
    LD --> R1
    R1 -->|"name contains ' -> '"| R3
    LB --> R2
```

Sources: [pkg/cpioparser/cpioparser.go:47-61]()

| Regex field | Pattern | Handles |
|---|---|---|
| `fileInfoReg` | `^([\w-]+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\w+\s+\d+\s+[\d:]+)\s+(.*)$` | Regular files, directories, symlinks |
| `devInfoReg` | `^([\w-]+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+),\s+(\d+)\s+(\w+\s+\d+\s+[\d:]+)\s+(.*)$` | Character/block devices (major, minor instead of size) |
| `fileLinkReg` | `(\S+)\s->\s(\S+)` | Symlink `name -> target` splitting |

The device regex is selected when the line begins with `b` (block) or `c` (character); otherwise `fileInfoReg` is used. Constants `NAME_IDX_NORMAL_FILE = 7` and `NAME_IDX_DEVICE_FILE = 8` track which capture group holds the filename depending on which regex was applied.

Sources: [pkg/cpioparser/cpioparser.go:122-168]()

---

## Mode String Parsing

`parseMode(mode string) (uint64, error)` at [pkg/cpioparser/cpioparser.go:101-112]() decodes the 10-character POSIX mode string (e.g., `-rw-r--r--`) into a numeric `uint64` value compatible with `fsparser.FileInfo.Mode`.

It does this by iterating over the `modeFlags` table at [pkg/cpioparser/cpioparser.go:68-95](), which maps `(position, character)` pairs to their corresponding bitmask constants from the `fsparser` package.

**Diagram: modeFlags table structure**

```mermaid
flowchart LR
    subgraph "mode string positions"
        P0["[0] file type\n- s l b d c p"]
        P1["[1] user read"]
        P2["[2] user write"]
        P3["[3] user exec / setuid"]
        P4["[4] group read"]
        P5["[5] group write"]
        P6["[6] group exec / setgid"]
        P7["[7] other read"]
        P8["[8] other write"]
        P9["[9] other exec / sticky"]
    end

    subgraph "fsparser constants"
        C1["S_IFREG S_IFSOCK S_IFLNK\nS_IFBLK S_IFDIR S_IFCHR S_IFIFO"]
        C2["S_IRUSR S_IWUSR S_IXUSR S_ISUID"]
        C3["S_IRGRP S_IWGRP S_IXGRP S_ISGID"]
        C4["S_IROTH S_IWOTH S_IXOTH S_ISVTX"]
    end

    P0 --> C1
    P1 --> C2
    P2 --> C2
    P3 --> C2
    P4 --> C3
    P5 --> C3
    P6 --> C3
    P7 --> C4
    P8 --> C4
    P9 --> C4
```

Special cases handled in the table:

| Position | Char | Bits set |
|---|---|---|
| 3 | `s` | `S_IXUSR` + `S_ISUID` |
| 3 | `S` | `S_ISUID` only (no execute) |
| 6 | `s` | `S_IXGRP` + `S_ISGID` |
| 6 | `S` | `S_ISGID` only |
| 9 | `t` | `S_IXOTH` + `S_ISVTX` |
| 9 | `T` | `S_ISVTX` only |

Sources: [pkg/cpioparser/cpioparser.go:68-112]()

---

## `parseFileLine` Logic

`parseFileLine(line string)` at [pkg/cpioparser/cpioparser.go:127-168]() converts a single line of `cpio -tvn` output into a `(dirpath string, fsparser.FileInfo, error)` tuple.

Steps:
1. Select `devInfoReg` or `fileInfoReg` based on the line's first character.
2. Extract `Mode`, `Uid`, `Gid`, `Size`, and raw `Name` from capture groups.
3. If the file is a symlink (`fi.IsLink()`) and the name contains ` -> `, apply `fileLinkReg` to split `fi.Name` and `fi.LinkTarget`.
4. Handle the root directory special case: `/.` → `dirpath = "."`, `fi.Name = "."`.
5. For all other paths, call `normalizePath` (which calls `path.Clean` then `path.Split`) to separate `dirpath` from `fi.Name`.
6. Note: `cpio` returns relative pathnames; a leading `/` is added at [pkg/cpioparser/cpioparser.go:146]().

`normalizePath` at [pkg/cpioparser/cpioparser.go:116-120]() ensures no trailing slashes on directory names and no relative components (`.`, `..`).

Sources: [pkg/cpioparser/cpioparser.go:114-168]()

---

## The `fixDirs` Mechanism

CPIO archives do not always include explicit entries for every directory that contains files. For example, a file `dev/ttyS0` may be present without any corresponding `dev` directory entry.

When `fixDirs = true`, `fixDir(dir, name)` at [pkg/cpioparser/cpioparser.go:245-268]() is called after each file entry is inserted. It walks up the directory hierarchy and synthesizes a `FileInfo` with mode `040755`, uid `0`, gid `0`, and size `0` for any parent directory that does not already have an entry in `p.files`.

**Diagram: fixDir recursive call**

```mermaid
flowchart TD
    FD["fixDir(dir, name)"]
    R{"dir == '/'?"}
    RETURN["return (root always present)"]
    SPLIT["basename = path.Base(dir)\ndirname = path.Dir(dir)"]
    NESTED{"dirname\ncontains '/'?"}
    RECURSE["fixDir(dirname, basename)"]
    SCAN["scan p.files[dirname]\nfor entry named basename"]
    EXISTS{"entry\nexists?"}
    INSERT["append FileInfo{Name:basename,\nMode:040755, Uid:0, Gid:0}\nto p.files[dirname]"]
    DONE["return"]

    FD --> R
    R -- "yes" --> RETURN
    R -- "no" --> SPLIT
    SPLIT --> NESTED
    NESTED -- "yes" --> RECURSE
    RECURSE --> SCAN
    NESTED -- "no" --> SCAN
    SCAN --> EXISTS
    EXISTS -- "yes" --> DONE
    EXISTS -- "no" --> INSERT
    INSERT --> DONE
```

This mechanism is enabled by passing `fixdirs` in `FsTypeOptions` in the config, which sets `fixDirs = true` in the constructor. See [3.1](#3.1) for configuration details.

Sources: [pkg/cpioparser/cpioparser.go:240-268]()

---

## FsParser Interface Implementation

**Diagram: CpioParser interface methods**

```mermaid
classDiagram
    class FsParser {
        <<interface>>
        +GetDirInfo(dirpath string) []FileInfo, error
        +GetFileInfo(filepath string) FileInfo, error
        +CopyFile(filepath string, dstdir string) bool
        +ImageName() string
        +Supported() bool
    }

    class CpioParser {
        -fileInfoReg *regexp.Regexp
        -devInfoReg *regexp.Regexp
        -fileLinkReg *regexp.Regexp
        -imagepath string
        -files map[string][]FileInfo
        -fixDirs bool
        +New(imagepath, fixDirs) *CpioParser
        +GetDirInfo(dirpath) []FileInfo, error
        +GetFileInfo(filepath) FileInfo, error
        +CopyFile(filepath, dstdir) bool
        +ImageName() string
        +Supported() bool
        -loadFileList() error
        -loadFileListFromString(rawFileList) error
        -parseFileLine(line) string, FileInfo, error
        -fixDir(dir, name)
    }

    FsParser <|.. CpioParser
```

### `GetDirInfo`

[pkg/cpioparser/cpioparser.go:171-177]() — Calls `loadFileList()` (no-op if already loaded), then returns `p.files[path.Clean(dirpath)]` directly. Returns `nil, nil` if the directory does not exist in the map.

### `GetFileInfo`

[pkg/cpioparser/cpioparser.go:180-198]() — Calls `loadFileList()`, then calls `normalizePath` to split the input path into `dirpath` and `name`, and scans the corresponding entry list for a matching `fi.Name`. The root directory is looked up as `dirpath = "."`, `name = "."`.

### `CopyFile`

[pkg/cpioparser/cpioparser.go:271-280]() — Extracts a single file from the archive by running:

```
sh -c "cpio -i --to-stdout <filepath> < <imagepath> > <dstdir>"
```

The `--to-stdout` flag writes the extracted file content directly to stdout, which is redirected to the destination path. The leading `/` is stripped from `filepath` because CPIO archives store relative paths. Exit status 2 is tolerated as with `loadFileList`. The destination `dstdir` parameter is used as a full output file path here, not a directory.

### `Supported`

[pkg/cpioparser/cpioparser.go:282-290]() — Checks that both `cpio` and `cp` are present on `PATH` via `exec.LookPath`. Both must be available for the parser to report itself as supported.

Sources: [pkg/cpioparser/cpioparser.go:171-290]()

---

## Internal Data Model

The file tree is stored as `map[string][]fsparser.FileInfo` where:

- **Keys** are cleaned directory paths (e.g., `/etc`, `/dev`, `.` for root).
- **Values** are slices of `FileInfo` structs representing the entries within that directory.

Each `FileInfo` stores `Name` (basename only, not the full path), `Mode`, `Uid`, `Gid`, `Size`, and `LinkTarget`. The `Mode` field encodes both the file type bits and the permission bits as a single `uint64`, consistent with how all other `FsParser` implementations represent metadata.

Sources: [pkg/cpioparser/cpioparser.go:38-45](), [pkg/cpioparser/cpioparser.go:215-238]()

---

## Limitations

| Limitation | Detail |
|---|---|
| No SELinux labels | CPIO archives and the `cpio -tvn` format do not carry SELinux xattrs in the verbose listing; `FileInfo.SELinuxLabel` is never populated. |
| No capabilities | Extended attribute capabilities are not parsed from CPIO output. |
| Device file size | Device file entries do not have a meaningful size; `fi.Size` is left at zero for entries matched by `devInfoReg`. |
| Numeric UID/GID only | `cpio -tvn` (with `-n`) outputs numeric IDs; no username/group resolution is performed. |
| `fixDirs` synthesizes minimal metadata | Synthesized directory entries always have mode `040755`, uid `0`, gid `0`. |

Sources: [pkg/cpioparser/cpioparser.go:127-168](), [pkg/cpioparser/cpioparser.go:47-62]()

---

# Page: Directory and Other Parsers

# Directory and Other Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Readme.md](Readme.md)
- [pkg/dirparser/dirparser.go](pkg/dirparser/dirparser.go)
- [pkg/dirparser/dirparser_test.go](pkg/dirparser/dirparser_test.go)
- [pkg/fsparser/fsparser.go](pkg/fsparser/fsparser.go)

</details>



This page documents three `FsParser` implementations: `dirparser` (the `dirfs` type), `vfatparser` (the `vfatfs` type), and `ubifsparser` (the `ubifs` type). For details on the shared `FsParser` interface they implement, see the filesystem parsers overview at [4](). For the ext2/3/4, SquashFS, and CPIO parsers, see [4.1](), [4.2](), and [4.3]() respectively.

---

## The FsParser Interface (recap)

All parsers implement the same interface defined in [pkg/fsparser/fsparser.go:19-31]():

| Method | Signature | Description |
|---|---|---|
| `GetDirInfo` | `(dirpath string) ([]FileInfo, error)` | Non-recursive directory listing |
| `GetFileInfo` | `(dirpath string) (FileInfo, error)` | Stat a single file or directory |
| `CopyFile` | `(filepath string, dstDir string) bool` | Extract a file to a destination path |
| `ImageName` | `() string` | Return the image path or root directory |
| `Supported` | `() bool` | Check that required external tools are available |

The `FileInfo` struct returned by these methods carries: `Size`, `Mode`, `Uid`, `Gid`, `SELinuxLabel`, `Capabilities`, `Name`, and `LinkTarget` — defined at [pkg/fsparser/fsparser.go:33-42]().

---

## dirparser (`dirfs`)

The `dirparser` package provides a parser that operates directly on a real directory on the host filesystem. It is selected in config with `FsType = "dirfs"`.

### Overview

**Title: dirparser data flow**

```mermaid
flowchart LR
    root["imagepath\n(host directory)"]
    GDI["GetDirInfo\nos.Open + Readdirnames"]
    GFI["GetFileInfo\nsyscall.Lstat\nsyscall.Getxattr\nos.Readlink"]
    CF["CopyFile\ncp -a"]
    FI["fsparser.FileInfo"]

    root --> GDI
    root --> GFI
    root --> CF
    GDI -->|"per entry"| GFI
    GFI --> FI
```

Sources: [pkg/dirparser/dirparser.go:1-124]()

### Construction

`New(imagepath string) *DirParser` at [pkg/dirparser/dirparser.go:39-43]() stores the root directory path. All subsequent operations resolve paths by joining `imagepath` with the virtual path provided by the caller.

### GetDirInfo

[pkg/dirparser/dirparser.go:45-66]()

1. Joins `dir.imagepath` with `dirpath` to get the real host path.
2. Opens the directory with `os.Open`.
3. Reads all entry names with `fp.Readdirnames(0)`.
4. Calls `GetFileInfo` for each name to build the `[]fsparser.FileInfo` slice.

`.` and `..` entries are not returned (they are excluded by the OS from `Readdirnames`).

### GetFileInfo

[pkg/dirparser/dirparser.go:68-100]()

This is the core metadata function. It uses only OS syscalls — no external binaries.

| Step | Call | Purpose |
|---|---|---|
| 1 | `syscall.Lstat(fpath, &fileStat)` | Read inode metadata (mode, uid, gid, size) without following symlinks |
| 2 | `syscall.Getxattr(fpath, "security.capability", capsBytes)` | Read raw capability xattr bytes |
| 3 | `capability.New(capsBytes)` | Decode raw bytes into a string slice (e.g. `"cap_net_admin+p"`) |
| 4 | `os.Readlink(fpath)` | Populate `LinkTarget` if the mode indicates a symlink |

`SELinuxLabel` is always set to `fsparser.SELinuxNoLabel` (`"-"`). The `dirfs` type does not read SELinux xattrs. This is a documented limitation: the `FsTypeOptions` for `dirfs` are listed as N/A in the README.

The capability package is imported from `github.com/cruise-automation/fwanalyzer/pkg/capability`.

### CopyFile

[pkg/dirparser/dirparser.go:103-114]()

Runs `cp -a <src> <dstdir>`. The `-a` flag preserves all attributes (permissions, timestamps, etc.). The constant `cpCli = "cp"` is defined at [pkg/dirparser/dirparser.go:32-34]().

### Supported

[pkg/dirparser/dirparser.go:120-123]()

Checks that the `cp` binary is on the `PATH` using `exec.LookPath`. This is the only external tool dependency for `dirfs`.

### Capability Support

`dirfs` is the only parser that reads Linux capabilities from the live host filesystem using `syscall.Getxattr`. Testing capability detection requires that the test fixture file has a capability set via `sudo setcap`. See [pkg/dirparser/dirparser_test.go:101-110]() for the test case and setup note.

**Title: DirParser struct and methods**

```mermaid
classDiagram
    class DirParser {
        +imagepath string
        +New(imagepath string) DirParser
        +GetDirInfo(dirpath string) FileInfo[]
        +GetFileInfo(dirpath string) FileInfo
        +CopyFile(filepath string, dstdir string) bool
        +ImageName() string
        +Supported() bool
    }

    class FileInfo {
        +Size int64
        +Mode uint64
        +Uid int
        +Gid int
        +SELinuxLabel string
        +Capabilities []string
        +Name string
        +LinkTarget string
    }

    DirParser --> FileInfo : "produces"
```

Sources: [pkg/dirparser/dirparser.go:35-123](), [pkg/fsparser/fsparser.go:33-42]()

---

## vfatparser (`vfatfs`)

The `vfatparser` package handles FAT/VFAT filesystem images. It is selected with `FsType = "vfatfs"`. It delegates all filesystem access to the **mtools** suite of external binaries.

### External Dependencies

| Tool | Purpose |
|---|---|
| `mdir` | Directory listing (replaces `GetDirInfo`) |
| `mcopy` | File extraction (used by `CopyFile`) |

Both tools are part of the [mtools](https://www.gnu.org/software/mtools/) package. The `Dockerfile` installs mtools via `apt install mtools` at [Dockerfile:3]().

### Capabilities and Limitations

FAT/VFAT filesystems carry no Unix permission model. As a result:

- `Uid`, `Gid`, and `Mode` values returned by `GetFileInfo` are synthesized defaults rather than values stored in the image.
- `SELinuxLabel` is always `"-"`.
- `Capabilities` is always empty.
- `FsTypeOptions` for `vfatfs` are listed as N/A.

**Title: vfatparser external tool flow**

```mermaid
flowchart LR
    img["VFat image (.img)"]
    VP["vfatparser\nVfatParser"]
    mdir["mdir\n(directory listing)"]
    mcopy["mcopy\n(file extraction)"]
    FI["fsparser.FileInfo\n(synthesized metadata)"]

    img --> VP
    VP -->|"GetDirInfo"| mdir
    VP -->|"CopyFile"| mcopy
    mdir --> FI
```

Sources: [Readme.md:6-12](), [Dockerfile:3]()

---

## ubifsparser (`ubifs`)

The `ubifsparser` package handles UBIFS filesystem images, commonly found in embedded Linux devices using NAND flash. It is selected with `FsType = "ubifs"`.

### External Dependencies

`ubifsparser` depends on the **ubi_reader** Python package, specifically the command-line scripts it installs. The `Dockerfile` fetches and installs ubi_reader from `https://github.com/crmulliner/ubi_reader` (a maintained fork) via:

```
python setup.py install
```

at [Dockerfile:4]().

The Python packages `python-lzo` and `python-setuptools` are prerequisites, also installed at [Dockerfile:3]().

### Capabilities and Limitations

- `FsTypeOptions` for `ubifs` are N/A — no SELinux or capability extraction is supported.
- The parser shells out to Python scripts, so Python must be on the `PATH` at runtime.
- `SELinuxLabel` is always `"-"`.
- `Capabilities` is always empty.

**Title: ubifsparser external tool flow**

```mermaid
flowchart LR
    img["UBIFS image"]
    UP["ubifsparser\nUbifsParser"]
    ubiscripts["ubi_reader\nPython scripts"]
    FI["fsparser.FileInfo"]

    img --> UP
    UP -->|"GetDirInfo / CopyFile"| ubiscripts
    ubiscripts --> FI
```

Sources: [Readme.md:6-12](), [Dockerfile:3-4]()

---

## Comparison of All Three Parsers

| Property | `dirparser` (`dirfs`) | `vfatparser` (`vfatfs`) | `ubifsparser` (`ubifs`) |
|---|---|---|---|
| Input | Host directory | `.img` / `.vfat` file | UBIFS image file |
| External binary | `cp` | `mdir`, `mcopy` (mtools) | `ubi_reader` scripts (Python) |
| UID/GID | Real (from `syscall.Lstat`) | Synthesized | Synthesized |
| Mode | Real (from `syscall.Lstat`) | Synthesized | Parsed from image |
| SELinux | Not supported (`"-"`) | Not supported (`"-"`) | Not supported (`"-"`) |
| Capabilities | Yes (via `Getxattr`) | No | No |
| Symlink target | Yes (`os.Readlink`) | No | Yes |
| `FsTypeOptions` | N/A | N/A | N/A |

Sources: [Readme.md:112-118](), [pkg/dirparser/dirparser.go:68-100](), [Dockerfile:3-4]()

---

## Configuration

All three parsers are selected via the `FsType` field in `[GlobalConfig]`. None of them accept `FsTypeOptions`.

```toml
# Analyze a directory on the host
[GlobalConfig]
FsType = "dirfs"

# Analyze a FAT image
[GlobalConfig]
FsType = "vfatfs"

# Analyze a UBIFS image
[GlobalConfig]
FsType = "ubifs"
```

For full `[GlobalConfig]` documentation, see [3.1]().

---

# Page: Analyzer Plugins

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

# Page: Global File Checks Plugin

# Global File Checks Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [pkg/analyzer/globalfilechecks/globalfilechecks.go](pkg/analyzer/globalfilechecks/globalfilechecks.go)
- [pkg/analyzer/globalfilechecks/globalfilechecks_test.go](pkg/analyzer/globalfilechecks/globalfilechecks_test.go)

</details>



This page documents the `globalfilechecks` plugin — its purpose, configuration, internal structure, and per-file check logic. It is one of several plugins in the analyzer framework; for an overview of the plugin lifecycle interface (`AnalyzerPluginType`) shared by all plugins, see [Analyzer Plugins](#5). For per-file metadata checks on specific named paths, see [File Stat, Tree, and Comparison Plugins](#5.4).

---

## Purpose

The `globalfilechecks` plugin applies a set of security-oriented checks to **every file** in the filesystem image during tree traversal. Unlike `filestatcheck`, which targets specific paths by name, these checks are universal — they fire on every `FileInfo` the analyzer core delivers via `CheckFile`.

The checks it performs are:

| Check | Trigger |
|---|---|
| SUID / SGID | Any file with the setuid or setgid bit set |
| World-writable | Any non-link, non-directory file writable by all users |
| Missing SELinux label | Any file whose SELinux label is the sentinel "no label" value |
| UID not in allowlist | Any file owned by a UID not in the configured `Uids` list |
| GID not in allowlist | Any file owned by a GID not in the configured `Gids` list |
| Capabilities present | Any file with one or more POSIX capabilities set |
| Bad file pattern match | Any file whose path matches a configured glob pattern |

---

## Plugin Structure

**Plugin location:** `pkg/analyzer/globalfilechecks/globalfilechecks.go`

The plugin consists of two types:

- `filePermsConfigType` — holds the parsed, normalized configuration (uses maps for O(1) lookups)
- `filePermsType` — implements `AnalyzerPluginType`; holds a pointer to config and to the `analyzer.AnalyzerType` interface

**Plugin struct and interface diagram:**

```mermaid
classDiagram
    class filePermsType {
        +config *filePermsConfigType
        +a AnalyzerType
        +Start()
        +Finalize() string
        +Name() string
        +CheckFile(fi *FileInfo, fpath string) error
    }

    class filePermsConfigType {
        +Suid bool
        +SuidAllowedList map[string]bool
        +WorldWrite bool
        +SELinuxLabel bool
        +Uids map[int]bool
        +Gids map[int]bool
        +BadFiles map[string]bool
        +BadFilesInformationalOnly bool
        +FlagCapabilityInformationalOnly bool
    }

    class AnalyzerPluginType {
        <<interface>>
        +Start()
        +CheckFile(fi *FileInfo, fpath string) error
        +Finalize() string
        +Name() string
    }

    class AnalyzerType {
        <<interface>>
        +AddOffender(filepath string, reason string)
        +AddInformational(filepath string, reason string)
    }

    filePermsType --> filePermsConfigType : "config"
    filePermsType --> AnalyzerType : "a"
    filePermsType ..|> AnalyzerPluginType
```

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:30-45]()

---

## Lifecycle

| Method | Behavior |
|---|---|
| `Start()` | No-op |
| `CheckFile(fi, fpath)` | Runs all enabled checks against the current file |
| `Finalize()` | No-op; returns `""` |
| `Name()` | Returns `"GlobalFileChecks"` |

The plugin produces no deferred output — all offenders and informational entries are emitted immediately in `CheckFile` as each file is visited.

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:103-110]()

---

## Configuration

The plugin reads the `[GlobalFileChecks]` TOML section. The `New` function parses it via `toml.Decode` and converts slice fields into maps for efficient lookup.

```toml
[GlobalFileChecks]
Suid                          = true
SuidAllowedList               = ["/bin/sudo", "/usr/bin/su"]
WorldWrite                    = true
SELinuxLabel                  = true
Uids                          = [0, 1001, 1002]
Gids                          = [0, 1001, 1002]
BadFiles                      = ["/tmp/debug", "*.h", "**/.git"]
BadFilesInformationalOnly     = false
FlagCapabilityInformationalOnly = false
```

**All fields are optional.** An unset list or `false` flag disables that check entirely.

### Field Reference

| TOML Field | Go Type | Default | Description |
|---|---|---|---|
| `Suid` | `bool` | `false` | Enable SUID/SGID check |
| `SuidAllowedList` | `[]string` | `[]` | Paths exempt from SUID check (full path) |
| `WorldWrite` | `bool` | `false` | Flag world-writable files |
| `SELinuxLabel` | `bool` | `false` | Require all files to have an SELinux label |
| `Uids` | `[]int` | `[]` | Exhaustive allowlist of permitted UIDs |
| `Gids` | `[]int` | `[]` | Exhaustive allowlist of permitted GIDs |
| `BadFiles` | `[]string` | `[]` | Glob patterns for disallowed file paths |
| `BadFilesInformationalOnly` | `bool` | `false` | Downgrade `BadFiles` hits to informational |
| `FlagCapabilityInformationalOnly` | `bool` | `false` | Report capability findings as informational |

> **Backward compatibility:** The deprecated `SuidWhiteList` field is still accepted and merged into `SuidAllowedList` during parsing.

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:47-101]()

---

## Check Logic

The `CheckFile` function runs each enabled check in sequence. The checks are independent — a single file may trigger multiple offenders.

**CheckFile control flow:**

```mermaid
flowchart TD
    CF["CheckFile(fi *FileInfo, fpath string)"]

    CF --> S1{"Suid == true?"}
    S1 -->|"yes"| S2{"fi.IsSUid() || fi.IsSGid()?"}
    S2 -->|"yes"| S3{"path in SuidAllowedList?"}
    S3 -->|"no"| O1["AddOffender: File is SUID, not allowed"]
    S3 -->|"yes"| S4["skip"]
    S2 -->|"no"| S4

    CF --> W1{"WorldWrite == true?"}
    W1 -->|"yes"| W2{"fi.IsWorldWrite() && !fi.IsLink() && !fi.IsDir()?"}
    W2 -->|"yes"| O2["AddOffender: File is WorldWriteable, not allowed"]

    CF --> SE1{"SELinuxLabel == true?"}
    SE1 -->|"yes"| SE2{"fi.SELinuxLabel == SELinuxNoLabel?"}
    SE2 -->|"yes"| O3["AddOffender: File does not have SELinux label"]

    CF --> U1{"len(Uids) > 0?"}
    U1 -->|"yes"| U2{"fi.Uid in Uids map?"}
    U2 -->|"no"| O4["AddOffender: File Uid not allowed, Uid = N"]

    CF --> G1{"len(Gids) > 0?"}
    G1 -->|"yes"| G2{"fi.Gid in Gids map?"}
    G2 -->|"no"| O5["AddOffender: File Gid not allowed, Gid = N"]

    CF --> C1{"FlagCapabilityInformationalOnly == true?"}
    C1 -->|"yes"| C2{"len(fi.Capabilities) > 0?"}
    C2 -->|"yes"| I1["AddInformational: Capabilities found: ..."]

    CF --> B1["for each pattern in BadFiles"]
    B1 --> B2{"pattern[0] == '/'?"}
    B2 -->|"yes"| B3["match against full path (fpath + fi.Name)"]
    B2 -->|"no"| B4["match against fi.Name only"]
    B3 --> B5{"doublestar.Match()?"}
    B4 --> B5
    B5 -->|"match"| B6{"BadFilesInformationalOnly?"}
    B6 -->|"yes"| I2["AddInformational: File not allowed"]
    B6 -->|"no"| O6["AddOffender: File not allowed"]
```

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:112-174]()

---

## SUID / SGID Check

When `Suid = true`, every file is tested with `fi.IsSUid()` and `fi.IsSGid()` (methods on `fsparser.FileInfo`). If either returns `true`, the plugin looks up the full file path (`path.Join(fpath, fi.Name)`) in the `SuidAllowedList` map. A match suppresses the offender.

The `SuidAllowedList` entries are normalized via `path.Clean` at parse time, preventing path traversal variants from bypassing the check.

**Example offender message:** `"File is SUID, not allowed"`

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:113-119]()

---

## World-Writable Check

When `WorldWrite = true`, `fi.IsWorldWrite()` is called. The check is **skipped for symlinks and directories** — only regular files are flagged. This avoids false positives from sticky-bit directories (e.g., `/tmp`).

**Example offender message:** `"File is WorldWriteable, not allowed"`

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:120-124]()

---

## SELinux Label Check

When `SELinuxLabel = true`, the plugin compares `fi.SELinuxLabel` against the `fsparser.SELinuxNoLabel` sentinel (the string `"-"`). Any file without a label becomes an offender.

This check is only meaningful when the filesystem parser is configured to read SELinux labels (e.g., `extfs` with `FsTypeOptions = "selinux"`, or `squashfs` with `FsTypeOptions = "securityinfo"`). See [GlobalConfig and Filesystem Types](#3.1) for parser configuration.

**Example offender message:** `"File does not have SELinux label"`

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:125-129]()

---

## UID / GID Allowlist Check

When `Uids` or `Gids` is non-empty, the plugin treats the list as an **exhaustive allowlist**. Any file whose owner UID is not present in the `Uids` map, or whose group GID is not in the `Gids` map, triggers an offender. Both checks are independent.

**Example offender messages:**
- `"File Uid not allowed, Uid = 123"`
- `"File Gid not allowed, Gid = 456"`

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:131-140]()

---

## Capability Flagging

The plugin does **not** enforce the absence of capabilities as a hard failure. Instead, when `FlagCapabilityInformationalOnly = true`, any file with a non-empty `fi.Capabilities` slice is reported via `AddInformational`. This provides visibility into capability assignments without blocking the analysis.

> If `FlagCapabilityInformationalOnly = false` (the default), capability information is silently ignored by this plugin. Per-file capability enforcement is handled by `filestatcheck` — see [File Stat, Tree, and Comparison Plugins](#5.4).

**Example informational message:** `"Capabilities found: [cap_net_admin+p]"`

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:143-147]()

---

## Bad Files Glob Matching

The `BadFiles` list specifies path patterns for files that must not exist in the image. Matching uses the `doublestar` library (`github.com/bmatcuk/doublestar`), which supports `?`, `*`, and `**` (recursive) wildcards.

**Path resolution logic:**

| Pattern starts with `/` | Matched against |
|---|---|
| Yes | Full path: `path.Join(fpath, fi.Name)` |
| No | Filename only: `fi.Name` |

This means `/file1` matches only the file at the root, while `*.h` matches any `.h` file regardless of directory depth.

**Output routing:**

| `BadFilesInformationalOnly` | Output method |
|---|---|
| `false` (default) | `AddOffender` |
| `true` | `AddInformational` |

**Example offender messages:**
- Exact match: `"File not allowed"`
- Pattern match: `"File not allowed for pattern: **.h"`

Sources: [pkg/analyzer/globalfilechecks/globalfilechecks.go:149-171]()

---

## Output Summary

| Check | Method called | Message format |
|---|---|---|
| SUID/SGID | `AddOffender` | `"File is SUID, not allowed"` |
| WorldWrite | `AddOffender` | `"File is WorldWriteable, not allowed"` |
| SELinux missing | `AddOffender` | `"File does not have SELinux label"` |
| UID not in list | `AddOffender` | `"File Uid not allowed, Uid = N"` |
| GID not in list | `AddOffender` | `"File Gid not allowed, Gid = N"` |
| Capabilities | `AddInformational` | `"Capabilities found: [...]"` |
| BadFiles (default) | `AddOffender` | `"File not allowed"` or `"File not allowed for pattern: P"` |
| BadFiles (informational) | `AddInformational` | same messages |

All paths reported are the joined full path `path.Join(fpath, fi.Name)`.

---

## Example Configuration and Output

**Config:**
```toml
[GlobalFileChecks]
Suid            = true
SuidAllowedList = ["/bin/sudo"]
WorldWrite      = true
Uids            = [0, 1001]
Gids            = [0, 1001]
BadFiles        = ["/tmp/debug_shell", "*.bak"]
```

**Report output (excerpt):**
```json
"offenders": {
  "/bin/su":       ["File is SUID, not allowed"],
  "/etc/foo.bak":  ["File not allowed for pattern: *.bak"],
  "/world":        ["File is WorldWriteable, not allowed"],
  "/file2":        ["File Uid not allowed, Uid = 999",
                    "File Gid not allowed, Gid = 999"]
}
```

Sources: [Readme.md:156-188](), [pkg/analyzer/globalfilechecks/globalfilechecks_test.go:57-112]()

---

# Page: File Content Plugin

# File Content Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [pkg/analyzer/dataextract/dataextract_test.go](pkg/analyzer/dataextract/dataextract_test.go)
- [pkg/analyzer/filecontent/filecontent.go](pkg/analyzer/filecontent/filecontent.go)
- [pkg/analyzer/filecontent/filecontent_test.go](pkg/analyzer/filecontent/filecontent_test.go)
- [pkg/analyzer/filestatcheck/filestatcheck_test.go](pkg/analyzer/filestatcheck/filestatcheck_test.go)

</details>



This page documents the `filecontent` plugin, which inspects the byte-level content of files within a firmware filesystem image. It is one of the analyzer plugins registered with the `Analyzer` core. For information about file *metadata* checks (permissions, ownership, capabilities), see [File Stat, Tree, and Comparison Plugins](#5.4). For extracting data *from* files into the report, see [Data Extraction Plugin](#5.3).

---

## Purpose and Location

The plugin lives in `pkg/analyzer/filecontent/filecontent.go` and implements the `AnalyzerPluginType` interface (see [Analyzer Plugins](#5)). It is instantiated in `New()` and registered with the `Analyzer` core via `AddAnalyzerPlugin`. Each `[FileContent."<name>"]` block in the TOML configuration corresponds to one `contentType` entry.

---

## Data Structures

**Plugin state:**

| Type | Field | Description |
|---|---|---|
| `fileContentType` | `files` | `map[string][]contentType` — maps each filesystem path to its list of configured checks |
| `fileContentType` | `a` | `analyzer.AnalyzerType` — reference back to the core analyzer |

**Per-check configuration (`contentType`):**

| Field | Go Type | TOML Key | Description |
|---|---|---|---|
| `File` | `string` | `File` | Full filesystem path to check |
| `RegEx` | `string` | `RegEx` | POSIX/Go regular expression |
| `RegExLineByLine` | `bool` | `RegExLineByLine` | Apply regex per line instead of whole file |
| `Match` | `bool` | `Match` | Whether regex should match (`true`) or not match (`false`) |
| `Digest` | `string` | `Digest` | Expected SHA-256 hex digest |
| `Script` | `string` | `Script` | Path to external script |
| `ScriptOptions` | `[]string` | `ScriptOptions` | `[0]` = filename glob filter; `[1..N]` = script arguments |
| `Json` | `string` | `Json` | `"dot.path:expected_value"` notation |
| `Desc` | `string` | `Desc` | Optional description attached to offender messages |
| `InformationalOnly` | `bool` | `InformationalOnly` | Route findings to informational instead of offenders |
| `name` | `string` | — | TOML key name; internal only |
| `checked` | `bool` | — | Set to `true` when the file is seen during traversal |

Sources: [pkg/analyzer/filecontent/filecontent.go:37-50]()

---

## Plugin Lifecycle

The following diagram maps the `AnalyzerPluginType` interface methods to their implementations in this plugin.

**Diagram: Plugin Lifecycle**

```mermaid
flowchart TD
    A["Analyzer.RunPlugins()"]
    S["fileContentType.Start()\n(no-op)"]
    C["fileContentType.CheckFile(fi, filepath)\ncalled once per filesystem entry"]
    F["fileContentType.Finalize()\nreports unchecked files as offenders"]

    A --> S
    S --> C
    C --> C
    C --> F
```

Sources: [pkg/analyzer/filecontent/filecontent.go:107-118]()

---

## Initialization: `New()`

`New(config string, a analyzer.AnalyzerType, MatchInvert bool)` parses the `[FileContent]` TOML section and builds the `files` map.

Key steps in `New()`:
1. Decodes the TOML into `fileContentListType` (a wrapper `map[string]contentType`).
2. Calls `validateItem()` on each entry — exactly **one** of `RegEx`, `Digest`, `Script`, or `Json` must be set. If not, the check name is immediately added as an offender.
3. Groups entries by `item.File` into `cfg.files[filepath][]contentType`.
4. If `MatchInvert` is `true` (the `-invertMatch` CLI flag), the `Match` field is flipped for every RegEx entry.

Sources: [pkg/analyzer/filecontent/filecontent.go:57-105]()

---

## Validation: `validateItem()`

`validateItem(item contentType) bool` enforces mutual exclusion between check methods. It returns `true` only when exactly one of `RegEx`, `Digest`, `Script`, or `Json` is non-empty.

```
Valid:   RegEx alone, Digest alone, Script alone, Json alone
Invalid: any combination of two or more methods
Invalid: none of the four methods set
```

Sources: [pkg/analyzer/filecontent/filecontent.go:57-71]()

---

## The `checked` Flag and Missing-File Detection

Each `contentType` carries a `checked bool` field (initially `false`). When `CheckFile()` processes a filesystem entry that matches a configured path, it sets `items[n].checked = true`.

`Finalize()` then iterates all configured entries. Any entry where `checked` is still `false` means the target file was never encountered in the filesystem — this is reported as an offender:

```
FileContent: file <path> not found
```

This mechanism catches misconfigured paths and missing required files.

Sources: [pkg/analyzer/filecontent/filecontent.go:109-118]()

---

## `CheckFile()` Dispatch Logic

`CheckFile(fi *fsparser.FileInfo, filepath string)` is called for every entry in the filesystem tree. If the fully qualified path (`filepath + fi.Name`) does not appear in `state.files`, the function returns immediately.

**Diagram: CheckFile dispatch**

```mermaid
flowchart TD
    CF["CheckFile(fi, filepath)"]
    LOOKUP["lookup fn in state.files\n(map[string][]contentType)"]
    NOMATCH["return nil\n(not a configured file)"]
    LOOP["for each contentType item\nset item.checked = true"]
    REGEX{"item.RegEx != \"\""}
    DIGEST{"item.Digest != \"\""}
    SCRIPT{"item.Script != \"\""}
    JSON{"item.Json != \"\""}

    RX["regexCompile()\nFileGet() -> ioutil.ReadFile()\nwhole-file or line-by-line match"]
    DG["FileGetSha256()\nhex.EncodeToString()\ncompare vs saved digest"]
    SC["fi.IsDir()?\nCheckAllFilesWithPath(checkFileScript, ...)\n: checkFileScript(fi, filepath, ...)"]
    JS["FileGet() -> ioutil.ReadFile()\nutil.XtractJsonField()\nstring compare"]

    CF --> LOOKUP
    LOOKUP -->|"not found"| NOMATCH
    LOOKUP -->|"found"| LOOP
    LOOP --> REGEX
    REGEX -->|"yes"| RX
    REGEX -->|"no"| DIGEST
    DIGEST -->|"yes"| DG
    DIGEST -->|"no"| SCRIPT
    SCRIPT -->|"yes"| SC
    SCRIPT -->|"no"| JSON
    JSON -->|"yes"| JS
```

Sources: [pkg/analyzer/filecontent/filecontent.go:144-274]()

---

## Check Method Details

### 1. RegEx

- Compiles with `regexCompile()`, which tries `regexp.CompilePOSIX()` first and falls back to `regexp.Compile()` on error.
- Calls `state.a.FileGet(fn)` to extract the file to a temp path, reads it with `ioutil.ReadFile`, then removes the temp file.
- **Whole-file mode** (`RegExLineByLine = false`): calls `reg.Match(fdata)` and compares the boolean result to `item.Match`. An offender is added when the result equals `item.Match` (i.e., when the regex matches but it shouldn't, or when it doesn't match but it should).
- **Line-by-line mode** (`RegExLineByLine = true`): splits content on `\n`, calls `reg.MatchString(line)` per line. Each line that satisfies the condition is reported individually.

| `Match` | Offender triggered when |
|---|---|
| `true` | Regex does **not** match the content |
| `false` | Regex **does** match the content |

Sources: [pkg/analyzer/filecontent/filecontent.go:124-130](), [pkg/analyzer/filecontent/filecontent.go:155-196]()

---

### 2. Digest (SHA-256)

- Calls `state.a.FileGetSha256(fn)` to obtain the raw digest bytes.
- Hex-encodes both the computed digest and the configured `item.Digest` string (using `hex.DecodeString` + `hex.EncodeToString`) to normalize formatting differences.
- Reports an offender if they differ:
  ```
  Digest (sha256) did not match found = <actual> should be = <expected>. <name> : <desc>
  ```

Sources: [pkg/analyzer/filecontent/filecontent.go:198-217]()

---

### 3. Script

Script checks are handled by the `checkFileScript()` function via a `callbackDataType` struct.

**Diagram: Script check flow**

```mermaid
flowchart TD
    ENTRY["CheckFile: item.Script != \"\""]
    ISDIR{"fi.IsDir()?"}
    WALKDIR["CheckAllFilesWithPath(\n  checkFileScript,\n  &callbackDataType{...},\n  fn\n)"]
    SINGLE["checkFileScript(fi, filepath, &cbd)"]
    FILTER["len(scriptOptions) >= 1?\ndoublestar.Match(scriptOptions[0], fi.Name)"]
    SKIP["return\n(filename does not match glob)"]
    EXTRACT["FileGet(fullname) -> fname"]
    ARGS["args = [fname, fullname, uid, gid, mode, SELinuxLabel]\nif len(scriptOptions) >= 2:\n  append \"--\", scriptOptions[1:]"]
    RUN["exec.Command(script, args...).CombinedOutput()"]
    OUTPUT{"len(out) > 0?"}
    OFFENDER["AddOffender or AddInformational\n(depending on informationalOnly)"]

    ENTRY --> ISDIR
    ISDIR -->|"yes"| WALKDIR
    ISDIR -->|"no"| SINGLE
    WALKDIR --> FILTER
    SINGLE --> FILTER
    FILTER -->|"no match"| SKIP
    FILTER -->|"match or no filter"| EXTRACT
    EXTRACT --> ARGS
    ARGS --> RUN
    RUN --> OUTPUT
    OUTPUT -->|"yes"| OFFENDER
```

**Script argument order:**

```
<tmp_filename> <original_path> <uid> <gid> <mode_octal> <selinux_label> [--] [ScriptOptions[1]...]
```

- `ScriptOptions[0]` is **not** passed to the script; it is used as a `doublestar.Match` glob filter on `fi.Name` to skip non-matching files.
- If `ScriptOptions` has two or more elements, a `--` separator is added before the extra arguments.
- A non-zero exit code records a `script(<name>) error=<err>` offender.
- Any output on stdout or stderr (combined) records the output text as an offender (or informational if `InformationalOnly` is set).

When `File` points to a **directory**, the plugin calls `state.a.CheckAllFilesWithPath()` which walks the entire subtree, invoking `checkFileScript` for each entry. Non-regular files and symlinks are silently skipped inside `checkFileScript`.

Sources: [pkg/analyzer/filecontent/filecontent.go:276-350]()

---

### 4. Json Field Comparison

- Calls `state.a.FileGet(fn)`, reads the JSON file bytes.
- Parses `item.Json` as `"dot.notation.path:expected_value"` using `strings.SplitAfterN(item.Json, ":", 2)`.
- Passes the dot-separated path as `[]string` to `util.XtractJsonField(fdata, strings.Split(field[0], "."))`.
- Compares the extracted string to `field[1]` (the value after `:`). All JSON types are stringified before comparison.
- Reports an offender if they differ:
  ```
  Json field <path> = <actual> did not match = <expected>, <name>, <desc>
  ```

Sources: [pkg/analyzer/filecontent/filecontent.go:231-271]()

---

## `canCheckFile()` Guard

Before executing RegEx, Digest, and Json checks, `canCheckFile(fi, fn, item)` validates the `fsparser.FileInfo`:

- If `fi.IsFile()` returns `false`: adds offender `FileContent: '<name>' file is NOT a file`.
- If `fi.IsLink()` returns `true`: adds offender `FileContent: '<name>' file is a link (check actual file)`.

Script checks when `fi.IsDir()` is true bypass this guard (directory scanning is intentional). When `fi` is a single non-directory target for Script, `canCheckFile` is still called.

Sources: [pkg/analyzer/filecontent/filecontent.go:132-142]()

---

## Configuration Reference

| TOML Field | Type | Required | Notes |
|---|---|---|---|
| `File` | string | yes | Full path in the target filesystem |
| `RegEx` | string | one of four | POSIX fallback to Go |
| `RegExLineByLine` | bool | no | Default `false` |
| `Match` | bool | no | Default `false` (regex must NOT match) |
| `Digest` | string | one of four | Hex-encoded SHA-256 |
| `Script` | string | one of four | Executable path, resolved via `PATH` |
| `ScriptOptions` | string array | no | `[0]` = glob, `[1..N]` = extra args |
| `Json` | string | one of four | `"a.b.c:value"` |
| `Desc` | string | no | Appended to offender messages |
| `InformationalOnly` | bool | no | Default `false` |

Exactly one of `RegEx`, `Digest`, `Script`, or `Json` must be present. The check name (TOML key) must be unique per file, though multiple distinct names can target the same `File` path.

---

## TOML Examples

**RegEx — version string must be present:**
```toml
[FileContent."VersionCheck"]
File  = "/etc/version"
RegEx = ".*Ver=1337.*"
Match = true
Desc  = "version string must be present"
```

**Digest — file must not have changed:**
```toml
[FileContent."KernelDigest"]
File   = "/boot/kernel.img"
Digest = "8b15095ed1af38d5e383af1c4eadc5ae73cab03964142eb54cb0477ccd6a8dd4"
```

**Script — run on every file in `/bin`:**
```toml
[FileContent."BinElfCheck"]
File          = "/bin"
Script        = "check_file_x8664.sh"
ScriptOptions = ["*.so"]
```

**Json — assert system architecture field:**
```toml
[FileContent."System_Arch"]
File = "/system.json"
Json = "System.Arch:arm64"
Desc = "arch must be arm64"
```

---

## Offender and Informational Message Formats

| Condition | Message |
|---|---|
| Configured file not in filesystem | `FileContent: file <path> not found` |
| Target is a directory (non-script) | `FileContent: '<name>' file is NOT a file : <desc>` |
| Target is a symlink | `FileContent: '<name>' file is a link (check actual file) : <desc>` |
| Bad regex syntax | `FileContent: regex compile error: <regex> : <name> : <desc>` |
| RegEx whole-file mismatch | `RegEx check failed, for: <name> : <desc>` |
| RegEx line mismatch | `RegEx check failed, for: <name> : <desc> : line: <line>` |
| SHA-256 mismatch | `Digest (sha256) did not match found = <a> should be = <b>. <name> : <desc>` |
| Script produces output | `<script output text>` |
| Script execution error | `script(<script>) error=<err>` |
| JSON field mismatch | `Json field <path> = <actual> did not match = <expected>, <name>, <desc>` |
| JSON config format error | `FileContent: error Json config bad = <json_str>, <name>, <desc>` |
| JSON field lookup error | `FileContent: error Json bad field = <path>, <name>, <desc>` |
| Multiple check types set | `FileContent: check must include one of Digest, RegEx, Json, or Script` |

Sources: [pkg/analyzer/filecontent/filecontent.go:57-274]()

---

## Relationship to Other Plugins

**Diagram: fileContentType in the plugin ecosystem**

```mermaid
graph LR
    CORE["pkg/analyzer\nAnalyzer (core)"]
    FCC["pkg/analyzer/filecontent\nfileContentType"]
    AT["analyzer.AnalyzerType\n(interface)\nFileGet / FileGetSha256\nAddOffender / AddInformational\nCheckAllFilesWithPath / RemoveFile"]
    FSP["fsparser.FileInfo\n(fi passed to CheckFile)"]
    DS["doublestar.Match()\n(ScriptOptions glob)"]
    UTIL["util.XtractJsonField()\n(Json field access)"]
    EXEC["exec.Command()\n(external script)"]

    CORE -->|"AddAnalyzerPlugin"| FCC
    CORE -->|"implements"| AT
    FCC -->|"uses"| AT
    FCC -->|"receives"| FSP
    FCC -->|"uses"| DS
    FCC -->|"uses"| UTIL
    FCC -->|"uses"| EXEC
```

Sources: [pkg/analyzer/filecontent/filecontent.go:1-351]()

---

# Page: Data Extraction Plugin

# Data Extraction Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [pkg/analyzer/dataextract/dataextract.go](pkg/analyzer/dataextract/dataextract.go)
- [pkg/analyzer/dataextract/dataextract_test.go](pkg/analyzer/dataextract/dataextract_test.go)
- [pkg/analyzer/filestatcheck/filestatcheck_test.go](pkg/analyzer/filestatcheck/filestatcheck_test.go)

</details>



This page documents the `dataextract` plugin, which extracts structured data from files in a filesystem image and includes that data in the final JSON report. The plugin does not produce offenders or informational entries — it only writes to the `data` map in the report via `AddData`.

For checks that *validate* file content (and may produce offenders), see the [File Content Plugin](#5.2). For metadata checks, see [File Stat, Tree, and Comparison Plugins](#5.4).

---

## Overview

The `dataextract` plugin is configured via `[DataExtract."name"]` sections in the TOML config. Each section targets a specific file and uses one of three extraction methods: a **regular expression**, an **external script**, or a **JSON field path**. The extracted value is stored in the report's `data` object under a configurable key name.

**Report output shape:**

```json
{
  "data": {
    "Version": "1.2.3",
    "OS_Info": "customized",
    "script_test": "some data\n"
  }
}
```

Sources: [pkg/analyzer/dataextract/dataextract.go:1-226](), [Readme.md:492-634]()

---

## Configuration Reference

Each `[DataExtract."name"]` section maps to a `dataType` struct internally.

| TOML Field | Type | Required | Description |
|---|---|---|---|
| `File` | string | yes | Full path of the target file in the image |
| `RegEx` | string | one of three | Go/POSIX regex with one capture group |
| `Script` | string | one of three | Path to an executable script |
| `Json` | string | one of three | Dot-notation field path (e.g. `System.Arch`) |
| `ScriptOptions` | string array | no | Extra arguments appended after `--` in script invocation |
| `Name` | string | no | Key name in the `data` output; defaults to the TOML section name |
| `Desc` | string | no | Description attached to error messages |

Only one of `RegEx`, `Script`, or `Json` should be set per section. If `Name` is omitted, the section's TOML key is used as the output key.

Sources: [pkg/analyzer/dataextract/dataextract.go:35-43](), [Readme.md:492-634]()

---

## Plugin Lifecycle

The `dataExtractType` struct implements the `AnalyzerPluginType` interface. The lifecycle is minimal compared to other plugins:

**Plugin lifecycle diagram**

```mermaid
flowchart LR
    A["Start()"] --> B["CheckFile() per file"]
    B --> C["Finalize()"]
    A -- "no-op" --> A
    C -- "returns empty string" --> C
```

- `Start()` — no-op [pkg/analyzer/dataextract/dataextract.go:84]()
- `CheckFile()` — performs all extraction work [pkg/analyzer/dataextract/dataextract.go:93-206]()
- `Finalize()` — returns `""`, no cleanup needed [pkg/analyzer/dataextract/dataextract.go:85-87]()

Unlike `filecontent`, `dataextract` does not report a missing file as an offender during `Finalize`. If a configured file is never encountered during traversal, no `data` entry is written.

Sources: [pkg/analyzer/dataextract/dataextract.go:84-91]()

---

## Internal Data Model

**Type and config structure diagram**

```mermaid
classDiagram
    class dataExtractType {
        +config map_string_dataType_slice
        +a AnalyzerType
        +Start()
        +CheckFile(fi FileInfo, filepath string) error
        +Finalize() string
        +Name() string
    }
    class dataType {
        +File string
        +Script string
        +ScriptOptions []string
        +RegEx string
        +Json string
        +Desc string
        +Name string
    }
    dataExtractType --> dataType : "config[filePath][]dataType"
```

The `config` field is a `map[string][]dataType` keyed by **file path** (not by TOML section name). This allows multiple `DataExtract` entries targeting the same file to be processed together in a single `CheckFile` call.

Sources: [pkg/analyzer/dataextract/dataextract.go:35-82]()

---

## Initialization (`New`)

`New` in [pkg/analyzer/dataextract/dataextract.go:50-82]() parses the TOML config and reorganizes entries from a name-keyed map into a file-path-keyed map:

1. Decode TOML into a temporary `dataExtractListType` struct.
2. For each entry, resolve the output key name:
   - If `item.Name` is set, use it.
   - Otherwise, apply the `__N` suffix stripping rule (see below).
   - Otherwise, use the raw TOML section key.
3. Append the `dataType` to the slice stored at `config[item.File]`.

**Initialization flow**

```mermaid
flowchart TD
    TOML["TOML Config String"]
    DEC["toml.Decode into dataExtractListType"]
    LOOP["For each DataExtract entry"]
    NAMECHECK{"item.Name set?"}
    SUFFIXCHECK{"key ends with __N?"}
    USENAME["use item.Name"]
    STRIPNAME["strip __N suffix, use prefix"]
    USEKEY["use raw TOML key"]
    APPEND["append to config[item.File]"]

    TOML --> DEC --> LOOP --> NAMECHECK
    NAMECHECK -- yes --> USENAME --> APPEND
    NAMECHECK -- no --> SUFFIXCHECK
    SUFFIXCHECK -- yes --> STRIPNAME --> APPEND
    SUFFIXCHECK -- no --> USEKEY --> APPEND
```

Sources: [pkg/analyzer/dataextract/dataextract.go:50-82]()

---

## The `__N` Suffix Convention

TOML requires all top-level keys to be unique. To define multiple fallback entries that share the same output key without setting `Name` explicitly, append `__` followed by a single digit to the TOML section name.

**Example:**

```toml
[DataExtract."Version__1"]
File  = "/etc/versions"
RegEx = ".*Ver=(.+)\n"

[DataExtract."Version__2"]
File  = "/etc/OSVersion"
RegEx = ".*OS Version: (.+)\n"
```

Both entries resolve to output key `"Version"`. The stripping logic in [pkg/analyzer/dataextract/dataextract.go:70-74]() checks:
- Last character of the key is a digit (`0`–`9`)
- The two characters before that digit are `__`
- If so, the name becomes `key[:len(key)-3]`

This is equivalent to explicitly setting `Name = "Version"` on both entries.

Sources: [pkg/analyzer/dataextract/dataextract.go:69-75](), [Readme.md:614-634](), [pkg/analyzer/dataextract/dataextract_test.go:198-240]()

---

## `CheckFile` Execution

`CheckFile` [pkg/analyzer/dataextract/dataextract.go:93-206]() is the core of the plugin. For each file encountered during traversal:

1. Skip if not a regular file (`fi.IsFile()` is false).
2. Look up the full path (`filepath + fi.Name`) in `config`. Skip if not found.
3. Create a `nameFilled map[string]bool` scoped to this file invocation.
4. Iterate over all `dataType` items registered for this file.

**`CheckFile` dispatch flow**

```mermaid
flowchart TD
    CF["CheckFile(fi, filepath)"]
    ISFILE{"fi.IsFile()?"}
    LOOKUP{"config[fn] exists?"}
    LOOP["for each dataType item"]
    FILLED{"nameFilled[item.Name]?"}
    ISLINK{"fi.IsLink()?"}
    REGEX{"item.RegEx != \"\"?"}
    SCRIPT{"item.Script != \"\"?"}
    JSON{"item.Json != \"\"?"}
    SKIP["skip (return nil)"]
    LINKERR["AddData: ERROR file is Link"]
    REGEXRUN["run regex extraction"]
    SCRIPTRUN["run script extraction"]
    JSONRUN["run JSON extraction"]

    CF --> ISFILE
    ISFILE -- no --> SKIP
    ISFILE -- yes --> LOOKUP
    LOOKUP -- no --> SKIP
    LOOKUP -- yes --> LOOP
    LOOP --> FILLED
    FILLED -- yes --> LOOP
    FILLED -- no --> ISLINK
    ISLINK -- yes --> LINKERR --> LOOP
    ISLINK -- no --> REGEX
    REGEX -- yes --> REGEXRUN --> SCRIPT
    SCRIPT -- yes --> SCRIPTRUN --> JSON
    JSON -- yes --> JSONRUN --> LOOP
```

Sources: [pkg/analyzer/dataextract/dataextract.go:93-206]()

---

## `nameFilled` Deduplication

The `nameFilled` map [pkg/analyzer/dataextract/dataextract.go:106]() prevents a name from being overwritten once it has been successfully set. This makes the multiple-entry pattern work as a **priority fallback chain**: the first item that produces a valid result "wins", and subsequent items for the same name are skipped.

```
nameFilled = {}

item "Version__1": regex fails → AddData("Version", "ERROR..."), nameFilled unchanged
item "Version__2": nameFilled["Version"] not set → tries regex → succeeds → AddData("Version", "1.2.3"), nameFilled["Version"] = true
item "Version__3": nameFilled["Version"] is true → skipped
```

Note that error values written by `AddData` do **not** set `nameFilled`. Only a successful extraction sets `nameFilled[item.Name] = true`.

Sources: [pkg/analyzer/dataextract/dataextract.go:106-114](), [pkg/analyzer/dataextract/dataextract.go:148-150](), [pkg/analyzer/dataextract/dataextract.go:160-161](), [pkg/analyzer/dataextract/dataextract_test.go:152-196]()

---

## Extraction Methods

### RegEx Extraction

[pkg/analyzer/dataextract/dataextract.go:120-167]()

- Compiles the regex with `regexp.Compile`.
- Calls `a.FileGet(fn)` to copy the file to a temp path, then reads it with `ioutil.ReadFile`.
- Runs `reg.FindAllStringSubmatch(string(fdata), -1)` to find all matches.
- The regex **must** contain exactly one capture group.

**Single vs. multiple match output:**

| Match count | Output value |
|---|---|
| 1 match (2 elements: full + group 1) | Plain string: `res[0][1]` |
| Multiple matches | JSON array string: `["val1","val2",...]` |
| 0 matches | `AddData` with `"DataExtract ERROR: regex match error, ..."` |

The JSON array encoding for multiple matches uses `json.Marshal` [pkg/analyzer/dataextract/dataextract.go:159](), so the value stored in `data` is a JSON-encoded string like `["a","b","c"]`.

Sources: [pkg/analyzer/dataextract/dataextract.go:120-167](), [pkg/analyzer/dataextract/dataextract_test.go:67-109]()

---

### Script Extraction

[pkg/analyzer/dataextract/dataextract.go:169-178]()

Delegates to `runScriptOnFile` [pkg/analyzer/dataextract/dataextract.go:210-225](), which:

1. Calls `a.FileGet(fpath)` to obtain a temp copy of the file.
2. Assembles the argument list and runs the script via `exec.Command`.
3. Cleans up the temp file with `a.RemoveFile`.
4. Returns the script's combined stdout as a string.

**Script argument order:**

```
<tmp filename>  <original filepath>  <uid>  <gid>  <mode octal>  <selinux label or "-">  [--  scriptOptions...]
```

If `ScriptOptions` is non-empty, `--` is inserted before the extra arguments [pkg/analyzer/dataextract/dataextract.go:217-219]().

If the script exits with a non-zero code (i.e., `exec.Command.Output()` returns an error), `AddData` is called with an error string and `nameFilled` is not updated.

Sources: [pkg/analyzer/dataextract/dataextract.go:169-178](), [pkg/analyzer/dataextract/dataextract.go:208-225](), [pkg/analyzer/dataextract/dataextract_test.go:111-149]()

---

### JSON Field Extraction

[pkg/analyzer/dataextract/dataextract.go:180-203]()

- Calls `a.FileGet(fn)` and reads the file.
- Splits `item.Json` on `.` to produce a path slice (e.g., `"System.Arch"` → `["System", "Arch"]`).
- Passes the slice to `util.XtractJsonField(fdata, pathSlice)`.

`util.XtractJsonField` traverses the parsed JSON object following the path. Array elements can be accessed by using a numeric string as a path component (e.g., `"a.0.c"` accesses index 0 of array `a`).

**Type coercion in output:**

| JSON type | Output string |
|---|---|
| string | `"customized"` → `customized` |
| bool | `true` → `true` |
| number | `123` → `123.000000` |

Sources: [pkg/analyzer/dataextract/dataextract.go:180-203](), [pkg/analyzer/dataextract/dataextract_test.go:242-450]()

---

## Link Handling

If the target file (`fi.IsLink()`) is a symlink, `dataextract` does not follow it. Instead it calls `a.AddData(item.Name, "DataExtract ERROR: file is Link ...")` and continues to the next item [pkg/analyzer/dataextract/dataextract.go:114-118](). The `nameFilled` map is not updated, so subsequent items for the same name can still run.

To extract data from a symlink's target, configure the `File` path to point to the actual file, not the link.

Sources: [pkg/analyzer/dataextract/dataextract.go:114-118](), [Readme.md:200-203]()

---

## Error Handling Summary

All errors result in a call to `a.AddData(item.Name, "DataExtract ERROR: ...")` rather than `a.AddOffender`. This means extraction failures are visible in the report's `data` section but do not cause the analysis to fail. The `nameFilled` map is not set on error, allowing fallback items to attempt extraction.

| Error condition | Behaviour |
|---|---|
| File is a symlink | Error string in `data`, no offender |
| Regex compile error | Error string in `data` |
| `FileGet` failure | Error string in `data` |
| File read failure | Error string in `data` |
| Regex produces no match | Error string in `data` |
| Script non-zero exit | Error string in `data` |
| JSON decode error | Error string in `data` |

Sources: [pkg/analyzer/dataextract/dataextract.go:93-206]()

---

# Page: File Stat, Tree, and Comparison Plugins

# File Stat, Tree, and Comparison Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/analyzer/dataextract/dataextract_test.go](pkg/analyzer/dataextract/dataextract_test.go)
- [pkg/analyzer/filecmp/filecmp.go](pkg/analyzer/filecmp/filecmp.go)
- [pkg/analyzer/filestatcheck/filestatcheck.go](pkg/analyzer/filestatcheck/filestatcheck.go)
- [pkg/analyzer/filestatcheck/filestatcheck_test.go](pkg/analyzer/filestatcheck/filestatcheck_test.go)
- [pkg/analyzer/filetree/filetree.go](pkg/analyzer/filetree/filetree.go)

</details>



This page documents three analyzer plugins that perform **file metadata verification**, **filesystem tree diffing**, and **file content comparison** across runs:

- `filestatcheck` — verifies per-file metadata at `Finalize` time against expected values
- `filetree` — records a baseline file tree to disk and diffs it against the current image on subsequent runs
- `filecmp` — invokes an external script to compare a current file against a previously saved version

For the plugin interface contract these all implement (`Start`, `CheckFile`, `Finalize`), see [Analyzer Plugins](#5). For global per-file metadata checks that apply to the entire tree, see [Global File Checks Plugin](#5.1).

---

## Plugin Overview

**Lifecycle diagram: how each plugin uses the AnalyzerPluginType lifecycle**

```mermaid
flowchart TD
    subgraph "AnalyzerPluginType lifecycle"
        S["Start()"]
        CF["CheckFile(fi, filepath)"]
        FIN["Finalize()"]
        S --> CF
        CF --> CF
        CF --> FIN
    end

    subgraph "filestatcheck"
        FSC_S["Start() — no-op"]
        FSC_CF["CheckFile() — no-op"]
        FSC_FIN["Finalize() — calls GetFileInfo\nfor each configured path,\nchecks Mode/Uid/Gid/\nLinkTarget/SELinuxLabel/Capabilities"]
    end

    subgraph "filetree"
        FT_S["Start() — initializes tree map"]
        FT_CF["CheckFile() — records FileInfo\n+ SHA256 digest into tree map"]
        FT_FIN["Finalize() — loads oldTree from JSON,\ndiffs added/removed/changed,\nsaves .new baseline file"]
    end

    subgraph "filecmp"
        FC_S["Start() — no-op"]
        FC_CF["CheckFile() — extracts current file,\nloads saved old file,\ninvokes Script with both paths"]
        FC_FIN["Finalize() — no-op"]
    end

    S --> FSC_S
    CF --> FSC_CF
    FIN --> FSC_FIN

    S --> FT_S
    CF --> FT_CF
    FIN --> FT_FIN

    S --> FC_S
    CF --> FC_CF
    FIN --> FC_FIN
```

Sources: [pkg/analyzer/filestatcheck/filestatcheck.go:75-164](), [pkg/analyzer/filetree/filetree.go:105-281](), [pkg/analyzer/filecmp/filecmp.go:85-194]()

---

## filestatcheck Plugin

### Purpose

`filestatcheck` verifies that specific named files have the expected metadata. Checks run entirely in `Finalize()` using `GetFileInfo` — no per-file scanning is done during traversal. This makes it suitable for asserting the state of known critical files (e.g., `/etc/shadow`, `/sbin/init`) regardless of traversal order.

### Configuration

TOML section: `[FileStatCheck."<absolute-path>"]`

| Field | Type | Default | Description |
|---|---|---|---|
| `Mode` | string (octal) | `""` (skip) | Expected octal permission bits, e.g. `"0755"` |
| `Uid` | int | `-1` (skip) | Expected owner user ID |
| `Gid` | int | `-1` (skip) | Expected owner group ID |
| `LinkTarget` | string | `""` (skip) | Expected symlink target path |
| `SELinuxLabel` | string | `""` (skip) | Expected SELinux label (case-insensitive comparison) |
| `Capabilities` | []string | `nil` (skip) | Expected Linux capabilities list |
| `AllowEmpty` | bool | `false` | If `false`, a file with `Size == 0` or that is a symlink triggers a finding |
| `Desc` | string | `""` | Human-readable description appended to offender messages |
| `InformationalOnly` | bool | `false` | Route findings to `AddInformational` instead of `AddOffender` |

**Example:**

```toml
[FileStatCheck."/etc/shadow"]
Mode = "0640"
Uid  = 0
Gid  = 42
Desc = "shadow must be root:shadow read-only"

[FileStatCheck."/usr/bin/sudo"]
Mode         = "04755"
Uid          = 0
Capabilities = []
Desc         = "sudo must be SUID root with no extra capabilities"
```

### Uid/Gid defaulting

When `Uid` or `Gid` are absent from the TOML, the TOML metadata (`md.IsDefined`) is used to detect absence and the fields are set to `-1`, causing those checks to be skipped. See [pkg/analyzer/filestatcheck/filestatcheck.go:60-70]().

### Check logic (Finalize)

**Flow of Finalize checks per configured file**

```mermaid
flowchart TD
    GFI["GetFileInfo(path)"]
    GFI -- "error" --> OFF_EXISTS["AddOffender: file does not exist"]
    GFI -- "ok" --> CHK_LINK["LinkTarget set?"]

    CHK_LINK -- "yes, not a link" --> OFF_LINK1["AddOffender/Informational:\nnot a link"]
    CHK_LINK -- "yes, is a link" --> CMP_LINK["LinkTarget matches?"]
    CMP_LINK -- "no" --> OFF_LINK2["AddOffender/Informational:\ntarget mismatch"]
    CMP_LINK -- "yes" --> CHK_EMPTY

    CHK_LINK -- "no" --> CHK_EMPTY["AllowEmpty=false\nand Size==0?"]
    CHK_EMPTY -- "yes" --> OFF_EMPTY["AddOffender/Informational:\nsize zero"]
    CHK_EMPTY -- "no" --> CHK_EMPTY2["AllowEmpty=false\nand IsLink?"]
    CHK_EMPTY2 -- "yes" --> OFF_EMPTY2["AddOffender/Informational:\nis link — check link target"]
    CHK_EMPTY2 -- "no" --> CHK_MODE

    CHK_MODE["Mode set and\nfi.Mode != mode?"]
    CHK_MODE -- "yes" --> OFF_MODE["AddOffender/Informational:\nmode mismatch"]
    CHK_MODE -- "no" --> CHK_GID

    CHK_GID["Gid>=0 and\nfi.Gid != item.Gid?"]
    CHK_GID -- "yes" --> OFF_GID["AddOffender/Informational:\nGID mismatch"]
    CHK_GID -- "no" --> CHK_UID

    CHK_UID["Uid>=0 and\nfi.Uid != item.Uid?"]
    CHK_UID -- "yes" --> OFF_UID["AddOffender/Informational:\nUID mismatch"]
    CHK_UID -- "no" --> CHK_SEL

    CHK_SEL["SELinuxLabel set\nand mismatch?"]
    CHK_SEL -- "yes" --> OFF_SEL["AddOffender/Informational:\nSELinux label mismatch"]
    CHK_SEL -- "no" --> CHK_CAP

    CHK_CAP["Capabilities set\nand CapsEqual fails?"]
    CHK_CAP -- "yes" --> OFF_CAP["AddOffender/Informational:\ncapability mismatch"]
    CHK_CAP -- "no" --> DONE["done"]
```

Sources: [pkg/analyzer/filestatcheck/filestatcheck.go:85-164]()

### Key code entities

| Symbol | File | Role |
|---|---|---|
| `fileexistType` | [pkg/analyzer/filestatcheck/filestatcheck.go:31-41]() | Per-file check config struct |
| `fileExistListType` | [pkg/analyzer/filestatcheck/filestatcheck.go:43-45]() | TOML decode target holding the `FileStatCheck` map |
| `fileExistType` | [pkg/analyzer/filestatcheck/filestatcheck.go:47-50]() | Plugin state struct |
| `New` | [pkg/analyzer/filestatcheck/filestatcheck.go:52-73]() | Parses config, applies Uid/Gid defaults |
| `Finalize` | [pkg/analyzer/filestatcheck/filestatcheck.go:85-164]() | Iterates configured paths, calls `GetFileInfo`, runs all checks |
| `capability.CapsEqual` | (external) | Used to compare capability lists |

---

## filetree Plugin

### Purpose

`filetree` builds a map of all files seen during traversal (name, mode, uid, gid, size, digest, SELinux label, capabilities, link target), then on `Finalize` loads a previously saved baseline JSON and computes the diff: **added**, **removed**, and **changed** files. The new baseline is saved with a `.new` suffix for promotion on the next run.

### Configuration

TOML section: `[FileTreeCheck]`

| Field | Type | Default | Description |
|---|---|---|---|
| `OldTreeFilePath` | string | `""` | Path to the saved baseline JSON file. If empty, the plugin is a no-op |
| `CheckPath` | []string | `["/"]` | Restrict comparison to files under these path prefixes |
| `CheckPermsOwnerChange` | bool | `false` | If `true`, report changed permissions/ownership/size/digest as informational |
| `CheckFileSize` | bool | `false` | Include size in the change-detection comparison |
| `CheckFileDigest` | bool | `false` | Include SHA256 digest in the change-detection comparison |
| `SkipFileDigest` | bool | `false` | Do not compute digests during `CheckFile` (useful for speed) |

**Example:**

```toml
[FileTreeCheck]
OldTreeFilePath       = "baseline/system.json"
CheckPath             = ["/system", "/vendor"]
CheckPermsOwnerChange = true
CheckFileDigest       = true
```

### Data structures

```mermaid
classDiagram
    class fileTreeConfig {
        +OldTreeFilePath string
        +CheckPath []string
        +CheckPermsOwnerChange bool
        +CheckFileSize bool
        +CheckFileDigest bool
        +SkipFileDigest bool
    }

    class fileTreeType {
        +config fileTreeConfig
        +a AnalyzerType
        +tree map~string~fileInfoSaveType
        +oldTree map~string~fileInfoSaveType
        +Start()
        +CheckFile(fi, filepath) error
        +Finalize() string
        +Name() string
    }

    class fileInfoSaveType {
        +fsparser.FileInfo
        +Digest string
    }

    class imageInfoSaveType {
        +ImageName string
        +ImageDigest string
        +Files []fileInfoSaveType
    }

    fileTreeType --> fileTreeConfig
    fileTreeType --> fileInfoSaveType : "tree / oldTree"
    fileInfoSaveType --> imageInfoSaveType : "embedded in Files[]"
```

Sources: [pkg/analyzer/filetree/filetree.go:40-65]()

### Lifecycle in detail

**During `CheckFile`** (called once per file in the traversal):

- Computes the full path via `path.Join(filepath, fi.Name)`.
- If `SkipFileDigest` is false and the entry is a regular file, computes SHA256 via `FileGetSha256`.
- Stores a `fileInfoSaveType` into the `tree` map keyed by full path.

See [pkg/analyzer/filetree/filetree.go:159-189]().

**During `Finalize`**:

1. Calls `readOldTree()` to unmarshal the baseline JSON into `oldTree`.
2. Walks `oldTree` to find files **removed** or **changed** vs `tree`.
3. Walks `tree` to find files **added** vs `oldTree`.
4. If any added/removed files exist (or changed files with `CheckPermsOwnerChange`), calls `saveTree()` to write the new baseline to `OldTreeFilePath + ".new"`.
5. Issues `AddInformational` for each added, removed, and (if `CheckPermsOwnerChange`) changed file.
6. Returns a JSON string reporting the `old_file_tree_path` and (if updated) `current_file_tree_path`.

See [pkg/analyzer/filetree/filetree.go:192-281]().

### Change detection logic

```mermaid
flowchart LR
    subgraph "Change triggers for a file in both old and new tree"
        M["Mode changed"]
        U["Uid changed"]
        G["Gid changed"]
        LT["LinkTarget changed"]
        SEL["SELinuxLabel changed"]
        CAP["Capabilities changed\n(CapsEqual fails)"]
        SZ["Size changed\nAND CheckFileSize=true"]
        DIG["Digest changed\nAND CheckFileDigest=true"]
    end

    M --> CHG["classified as 'changed'"]
    U --> CHG
    G --> CHG
    LT --> CHG
    SEL --> CHG
    CAP --> CHG
    SZ --> CHG
    DIG --> CHG
```

Sources: [pkg/analyzer/filetree/filetree.go:215-222]()

### Baseline file format

The baseline JSON (written by `saveTree`) has the structure defined by `imageInfoSaveType`:

```json
{
  "image_name": "system.img",
  "image_digest": "sha256:...",
  "files": [
    {
      "Name": "/system/bin/init",
      "Size": 12345,
      "Uid": 0,
      "Gid": 0,
      "Mode": 493,
      "SELinuxLabel": "u:object_r:init_exec:s0",
      "Capabilities": [],
      "LinkTarget": "",
      "digest": "abcdef..."
    }
  ]
}
```

The new baseline is always written to `OldTreeFilePath + ".new"` (constant `newFileTreeExt`). The operator must manually rename or copy it to `OldTreeFilePath` to promote it as the next baseline. See [pkg/analyzer/filetree/filetree.go:36-38]() and [pkg/analyzer/filetree/filetree.go:130-157]().

### Key code entities

| Symbol | File | Role |
|---|---|---|
| `fileTreeType` | [pkg/analyzer/filetree/filetree.go:49-55]() | Plugin state |
| `fileInfoSaveType` | [pkg/analyzer/filetree/filetree.go:57-60]() | Per-file record stored in tree map and baseline JSON |
| `imageInfoSaveType` | [pkg/analyzer/filetree/filetree.go:61-65]() | Top-level JSON structure |
| `New` | [pkg/analyzer/filetree/filetree.go:67-94]() | Parses config, resolves output directory prefix |
| `readOldTree` | [pkg/analyzer/filetree/filetree.go:113-128]() | Reads and unmarshals baseline JSON |
| `saveTree` | [pkg/analyzer/filetree/filetree.go:130-157]() | Serializes current tree to `OldTreeFilePath + ".new"` |
| `inPath` | [pkg/analyzer/filetree/filetree.go:96-103]() | Tests whether a path is under any configured `CheckPath` prefix |
| `fiToString` | [pkg/analyzer/filetree/filetree.go:285-291]() | Formats `fileInfoSaveType` as a human-readable string for informational messages |

---

## filecmp Plugin

### Purpose

`filecmp` compares a specific file in the current image against a previously saved copy of that file on the host filesystem. Comparison is delegated entirely to an external **script**. This plugin operates during `CheckFile` traversal, not at `Finalize`.

This differs from `filetree` (which tracks the whole tree at a metadata level) in that `filecmp` is intended for deep **content** comparison of individual files across firmware versions.

### Configuration

TOML section: `[FileCmp."<name>"]`

| Field | Type | Required | Description |
|---|---|---|---|
| `File` | string | yes | Absolute path of the file to check inside the image |
| `OldFilePath` | string | yes | Host path where the previous version is stored |
| `Script` | string | yes | Path to the comparison script |
| `ScriptOptions` | []string | no | Extra arguments passed after `--` to the script |
| `InformationalOnly` | bool | no | Route script output to `AddInformational` instead of `AddOffender` |

Both `OldFilePath` and `Script` must be non-empty; entries missing either are silently skipped during `New`. See [pkg/analyzer/filecmp/filecmp.go:63-64]().

**Example:**

```toml
[FileCmp."motd-check"]
File        = "/etc/motd"
OldFilePath = "saved/motd"
Script      = "/opt/scripts/diff_check.sh"
```

### CheckFile flow

```mermaid
flowchart TD
    MATCH["fi.Name matches\nconfigured File?"]
    MATCH -- "no" --> SKIP["return nil"]
    MATCH -- "yes" --> IS_FILE["fi.IsFile()\nand not IsLink()?"]

    IS_FILE -- "no" --> OFF1["AddOffender:\nnot a file or is a link"]
    IS_FILE -- "yes" --> FG["FileGet(fn)\n→ extract to tmp path"]

    FG -- "error" --> OFF2["AddOffender:\nerror getting file"]
    FG -- "ok tmpfn" --> OLD_EXISTS["OldFilePath exists?\n(syscall.Lstat)"]

    OLD_EXISTS -- "no" --> SAVE["copyFile(OldFilePath+'.new', tmpfn)\nAddInformational: saved for next run"]
    OLD_EXISTS -- "yes" --> LOAD_OLD["makeTmpFromOld(OldFilePath)\n→ copy to temp file"]

    LOAD_OLD -- "error" --> OFF3["AddOffender:\nerror getting old file"]
    LOAD_OLD -- "ok oldTmp" --> EXEC["exec Script\nargs: [fi.Name, oldTmp, tmpfn, '--', ...ScriptOptions]"]

    EXEC -- "error (non-zero exit)" --> OFF4["AddOffender:\nscript error"]
    EXEC -- "stdout not empty" --> OUT_CHECK["InformationalOnly?"]
    OUT_CHECK -- "yes" --> INFO["AddInformational(stdout)"]
    OUT_CHECK -- "no" --> OFF5["AddOffender(stdout)"]

    EXEC --> CLEANUP["RemoveFile(tmpfn)\nRemoveFile(oldTmp)"]
    SAVE --> NEXT["next item"]
    INFO --> NEXT
    OFF5 --> NEXT
    CLEANUP --> NEXT
```

Sources: [pkg/analyzer/filecmp/filecmp.go:130-193]()

### Script interface

The script receives three positional arguments:

| Position | Value |
|---|---|
| `$1` | `fi.Name` — the filename (not the full path) |
| `$2` | path to a temporary copy of the **old** file |
| `$3` | path to a temporary copy of the **current** file |
| `--` | separator (present only if `ScriptOptions` is non-empty) |
| `$4+` | entries from `ScriptOptions` |

The script should write findings to stdout. Any non-empty stdout causes a finding. A non-zero exit code is also treated as an error finding regardless of stdout.

See [pkg/analyzer/filecmp/filecmp.go:164-173]().

### First-run behavior

On the first run, `OldFilePath` does not exist. Instead of invoking the script, `filecmp` saves the current file as `OldFilePath + ".new"` and emits an informational message. The operator must rename this `.new` file to `OldFilePath` to activate comparison on future runs. This mirrors the `.new` promotion pattern used by `filetree`.

See [pkg/analyzer/filecmp/filecmp.go:149-157]().

### Key code entities

| Symbol | File | Role |
|---|---|---|
| `cmpType` | [pkg/analyzer/filecmp/filecmp.go:34-42]() | Per-check config: `File`, `OldFilePath`, `Script`, `ScriptOptions`, `InformationalOnly` |
| `fileCmpType` | [pkg/analyzer/filecmp/filecmp.go:44-47]() | Plugin state; holds `files` map keyed by filename |
| `New` | [pkg/analyzer/filecmp/filecmp.go:49-83]() | Parses config, skips incomplete entries, resolves `fileDirectory` prefix for `OldFilePath` |
| `CheckFile` | [pkg/analyzer/filecmp/filecmp.go:130-193]() | Full comparison logic |
| `fileExists` | [pkg/analyzer/filecmp/filecmp.go:95-98]() | Uses `syscall.Lstat` to check if `OldFilePath` is present |
| `makeTmpFromOld` | [pkg/analyzer/filecmp/filecmp.go:115-128]() | Copies `OldFilePath` into a temp file for passing to the script |
| `copyFile` | [pkg/analyzer/filecmp/filecmp.go:100-113]() | Used to save the initial `.new` file on first run |

---

## Comparison of the Three Plugins

| Aspect | `filestatcheck` | `filetree` | `filecmp` |
|---|---|---|---|
| **Traversal role** | No-op during traversal | Records every file into `tree` map | Intercepts specific files |
| **Work done in** | `Finalize` | `CheckFile` + `Finalize` | `CheckFile` |
| **Baseline persisted** | None | Full tree JSON to `OldTreeFilePath` | Single files to `OldFilePath` |
| **Scope** | Named specific files | Whole tree (or subtrees) | Named specific files |
| **Comparison method** | In-process field checks | In-process map diff | External script |
| **First-run behavior** | Offender if file absent | No old tree, nothing to diff | Saves `.new`, informational |
| **`.new` file pattern** | No | Yes (`saveTree` writes `.new`) | Yes (first-run saves `.new`) |
| **Findings type** | Offenders or Informational | Informational only | Offenders or Informational |
| **TOML section** | `[FileStatCheck."path"]` | `[FileTreeCheck]` | `[FileCmp."name"]` |

Sources: [pkg/analyzer/filestatcheck/filestatcheck.go:1-164](), [pkg/analyzer/filetree/filetree.go:1-291](), [pkg/analyzer/filecmp/filecmp.go:1-194]()

---

# Page: checksec Integration

# checksec Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [Checksec.md](Checksec.md)
- [Readme.md](Readme.md)
- [scripts/check_sec.sh](scripts/check_sec.sh)

</details>



This page documents the `check_sec.sh` wrapper script, how it integrates with fwanalyzer as a `FileContent` `Script` check, the JSON configuration format it accepts, and the binary security properties it enforces. For general documentation on the `FileContent` plugin and how `Script` checks are invoked, see [Analyzer Plugins](#5) and the [File Content Plugin](#5.2). For the full `FileContent` configuration reference, see [File Content and Data Extraction](#3.3).

---

## Overview

[checksec](https://github.com/slimm609/checksec.sh) is a shell script that inspects ELF binary security hardening attributes (PIE, RELRO, stack canaries, NX, etc.). `fwanalyzer` includes a wrapper at `scripts/check_sec.sh` that bridges checksec output into the fwanalyzer reporting pipeline.

The wrapper is used as the `Script` value in a `[FileContent]` configuration block. When pointed at a directory, fwanalyzer calls the script once per matching file. If the checksec result for a binary does not meet the configured acceptable values, the script prints output to stdout, causing fwanalyzer to record that file as an offender.

---

## Invocation Flow

**Diagram: check_sec.sh Execution Flow**

```mermaid
flowchart TD
    A["fwanalyzer\nFileContent Script check"]
    B["extracts file to\ntmp directory"]
    C["calls check_sec.sh\nwith standard args"]
    D["check_sec.sh\nruns: checksec --output=json --file=FILEPATH"]
    E["embedded Python\nparses CONFIG + checksec JSON"]
    F{"orig_name\nin skip list?"}
    G["exit 0 (pass silently)"]
    H{"all cfg keys\nmatch acceptable values?"}
    I["print JSON result to stdout\n(fwanalyzer records offender)"]
    J["exit 0 (pass)"]
    K{"Non-ELF\nfile?"}
    L["exit 0 (pass silently)"]

    A --> B --> C --> D --> E --> F
    F -- yes --> G
    F -- no --> H
    H -- yes --> J
    H -- no --> I
    E -- exception --> K
    K -- yes --> L
    K -- no --> I
```

Sources: [scripts/check_sec.sh:1-91]()

---

## Argument Mapping

fwanalyzer invokes `Script` checks with a fixed positional argument layout. `check_sec.sh` reads specific positions:

| Shell Position | Variable in `check_sec.sh` | Source |
|---|---|---|
| `$1` | `FILEPATH` | Temporary extracted file path |
| `$2` | `ORIG_FILENAME` | Original in-image path (e.g. `/usr/bin/foo`) |
| `$3` | `ORIG_UID` | File UID |
| `$4` | `ORIG_GID` | File GID |
| `$5` | `ORIG_MODE` | File mode (octal) |
| `$6` | `ORIG_LABEL` | SELinux label or `-` |
| `$7` | *(literal `--`)* | Argument separator |
| `$8` | `CONFIG` | JSON config string (`ScriptOptions[1]`) |

`ScriptOptions[0]` is a glob pattern consumed by fwanalyzer itself to filter which files in a directory are passed to the script. It is not forwarded to the script as an argument.

Sources: [scripts/check_sec.sh:3-9](), [Checksec.md:42-63](), [Readme.md:341-351]()

---

## CONFIG JSON Format

The `CONFIG` argument (`$8`) is a JSON object passed inline as `ScriptOptions[1]`. It has two top-level keys:

| Key | Type | Description |
|---|---|---|
| `cfg` | object | Maps checksec field names to arrays of acceptable string values |
| `skip` | string array | Full in-image paths to bypass checking entirely |

**Example CONFIG:**

```json
{
  "cfg": {
    "pie":   ["yes"],
    "nx":    ["yes"],
    "relro": ["full", "partial"]
  },
  "skip": ["/usr/bin/bla", "/bin/blabla"]
}
```

Keys omitted from `cfg` are not checked. Each key's value is an array — if the actual checksec value matches **any** entry in the array, the check passes for that key.

Sources: [scripts/check_sec.sh:19-38](), [Checksec.md:22-37]()

---

## Supported Binary Security Properties

The following field names may appear as keys in the `cfg` object. These correspond directly to the fields in checksec's JSON output:

| Field | Typical Values | Description |
|---|---|---|
| `pie` | `yes`, `no` | Position-Independent Executable |
| `relro` | `full`, `partial`, `no` | Read-Only Relocations |
| `nx` | `yes`, `no` | Non-executable stack/heap |
| `canary` | `yes`, `no` | Stack smashing protection |
| `fortify_source` | `yes`, `no` | `_FORTIFY_SOURCE` protection |
| `rpath` | `yes`, `no` | Presence of an RPATH entry |
| `runpath` | `yes`, `no` | Presence of a RUNPATH entry |
| `symbols` | `yes`, `no` | Presence of debug symbols |

Sources: [scripts/check_sec.sh:29-38](), [Checksec.md:7]()

---

## Python Comparison Logic

The embedded Python inline in `check_sec.sh` performs all evaluation. It reads three environment variables exported by the shell wrapper: `CONFIG`, `RESULT`, and `FILEPATH`.

**Diagram: Python Logic in check_sec.sh**

```mermaid
flowchart TD
    ENV["Environment variables:\nCONFIG, RESULT, FILEPATH, ORIG_FILENAME"]
    P1["json.loads(cfg) -> expected\njson.loads(res) -> result"]
    P2{"orig_name in\nexpected['skip']?"}
    P3["sys.exit(0)"]
    P4{"FILEPATH key\nin result?"}
    P5["fp = 'file'"]
    P6["fp = FILEPATH"]
    P7["for k in expected['cfg']"]
    P8{"k present\nin result[fp]?"}
    P9["bad_keys.append(k)"]
    P10{"any expected_value\n== result[fp][k]?"}
    P11["passed = True"]
    P12["print(json.dumps(result[fp]))\nsys.exit(0)"]
    P13{"bad_keys\nnon-empty?"}
    P14["print missing keys message\nsys.exit(0)"]
    P15["sys.exit(0)"]
    EXC{"'Not an ELF file:'\nin res?"}
    PASS["silent pass"]
    FAIL["print exception\n(offender)"]

    ENV --> P1
    P1 --> P2
    P2 -- yes --> P3
    P2 -- no --> P4
    P4 -- no --> P5
    P4 -- yes --> P6
    P5 --> P7
    P6 --> P7
    P7 --> P8
    P8 -- no --> P9
    P8 -- yes --> P10
    P10 -- yes --> P11
    P10 -- no --> P12
    P11 --> P7
    P9 --> P7
    P7 -- done --> P13
    P13 -- yes --> P14
    P13 -- no --> P15
    P1 -- exception --> EXC
    EXC -- yes --> PASS
    EXC -- no --> FAIL
```

Sources: [scripts/check_sec.sh:41-91]()

Key behaviors:
- The script exits `0` in all cases. fwanalyzer's offender detection is driven entirely by **stdout output**, not exit code.
- When a key is expected in `cfg` but is absent in checksec's JSON output, the key name is collected into `bad_keys`. After the loop, if `bad_keys` is non-empty, the failure message is printed. This ensures misconfigured or unrecognized field names are caught rather than silently skipped. (See `Changelog.md` v1.4.4 fix.)
- The `fp = "file"` fallback handles checksec versions that emit a top-level `"file"` key rather than keying by filepath.

Sources: [scripts/check_sec.sh:61-90](), [Changelog.md:14-16]()

---

## Non-ELF File Passthrough

When `checksec` encounters a non-ELF file, it includes `"Not an ELF file:"` in its output. The Python exception handler checks for this string and suppresses any error output, allowing the script to exit cleanly without triggering an offender. This is intentional — directories passed to fwanalyzer's script runner will typically contain both ELF and non-ELF files.

Sources: [scripts/check_sec.sh:86-88]()

---

## fwanalyzer TOML Configuration

The `check_sec.sh` script is wired into fwanalyzer via a `[FileContent]` block using the `Script` method. The `File` field may point to a directory; fwanalyzer will then invoke the script once per matching file. `ScriptOptions[0]` is a glob filter (e.g. `*` for all files); `ScriptOptions[1]` is the JSON `CONFIG` string passed as `$8`.

```toml
[FileContent."checksec_usr_bin"]
File = "/usr/bin"
Script = "check_sec.sh"
ScriptOptions = ["*",
"""
{
  "cfg": {
    "pie":   ["yes"],
    "nx":    ["yes"],
    "relro": ["full", "partial"]
  },
  "skip": ["/usr/bin/bla", "/bin/blabla"]
}
"""]
```

`check_sec.sh` must be on the system `PATH` when fwanalyzer runs. A common invocation pattern is:

```sh
PATH=$PATH:./scripts fwanalyzer -cfg system_fwa.toml -in system.img -out report.json
```

Sources: [Checksec.md:39-63](), [Readme.md:84-87]()

---

## Example Report Output

When a binary fails one or more property checks, fwanalyzer records it as an offender. The offender value is the full checksec JSON object for that binary, printed by the script.

```json
"offenders": {
  "/usr/bin/example": [
    "{\"canary\": \"no\", \"fortified\": \"0\", \"fortify-able\": \"24\", \"fortify_source\": \"no\", \"nx\": \"yes\", \"pie\": \"no\", \"relro\": \"partial\", \"rpath\": \"no\", \"runpath\": \"no\", \"symbols\": \"no\"}"
  ]
}
```

If the `InformationalOnly` flag is set on the `[FileContent]` block, failures appear under `informational` instead of `offenders`.

Sources: [Checksec.md:67-85](), [Readme.md:322-326]()

---

# Page: Device Workflows

# Device Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [devices/Readme.md](devices/Readme.md)
- [devices/android/unpack.sh](devices/android/unpack.sh)
- [devices/check.py](devices/check.py)

</details>



This page documents `devices/check.py`, the higher-level orchestration script that wraps `fwanalyzer` for multi-partition firmware analysis. It covers the CLI interface, the temporary directory lifecycle, per-partition invocation of `fwanalyzer`, report consolidation, and filetree post-processing statistics.

For documentation on writing individual `fwanalyzer` configuration files (TOML rules, check types), see [Configuration Reference](#3). For the contract that an unpacker script must satisfy, see [Writing Custom Unpackers](#7.1).

---

## Overview

A real firmware image typically contains multiple filesystem partitions (e.g., `system`, `boot`, `vendor`). `check.py` automates the process of:

1. Unpacking a firmware file into constituent partition images via a pluggable **unpacker script**.
2. Running `fwanalyzer` against each partition using a matching TOML config file.
3. Collecting per-partition JSON reports and merging them into a single output report.
4. Optionally post-processing any `FileTreeCheck` baseline output into extension-level statistics.

Sources: [devices/check.py:1-210](), [devices/Readme.md:1-70]()

---

## End-to-End Flow

**Diagram: check.py Orchestration Flow**

```mermaid
flowchart TD
    CLI["check.py\n(CLI entry point)"]
    unpack["CheckFirmware.unpack()\nrun unpacker script\nor read cached targets.json"]
    targets["targets dict\n{name: image_path}"]
    loop["for each target"]
    cfg_lookup["look up {target}.toml\nin --cfg-path"]
    run_fw["CheckFirmware.run_fwanalyzer_fs()\nsubprocess: fwanalyzer -in img -cfg cfg -out out"]
    check_res["CheckFirmware.check_result()\nparse JSON, determine pass/fail\nappend filetree analysis"]
    out["out dict\n{target: (ok, json_str)}"]
    make_report["make_report()\nmerge all per-target reports\nadd firmware path + digest"]
    write_report["write to --report\nor print to stdout"]
    exit_code["sys.exit(0) or sys.exit(1)"]

    CLI --> unpack
    unpack --> targets
    targets --> loop
    loop --> cfg_lookup
    cfg_lookup --> run_fw
    run_fw --> check_res
    check_res --> out
    out --> make_report
    make_report --> write_report
    write_report --> exit_code
```

Sources: [devices/check.py:145-209]()

---

## CLI Interface

`check.py` is invoked directly as a Python 3 script. All arguments are named flags.

| Argument | Required | Description |
|---|---|---|
| `--fw` | Yes | Path to a firmware file **or** path to a previously unpacked directory |
| `--unpacker` | Yes | Path to the unpacker executable |
| `--cfg-path` | Yes | Directory containing TOML config files (one per target) |
| `--cfg-include-path` | No | Directory for TOML `[Include]` files passed via `-cfgpath` |
| `--report` | No | Write the consolidated JSON report to this file (default: stdout) |
| `--keep-unpacked` | No | Do not delete the temp directory after analysis |
| `--fwanalyzer-bin` | No | Path to the `fwanalyzer` binary (default: `fwanalyzer` on `$PATH`) |
| `--fwanalyzer-options` | No | Extra flags forwarded verbatim to every `fwanalyzer` invocation |

Sources: [devices/check.py:146-155](), [devices/Readme.md:22-41]()

---

## The `CheckFirmware` Class

All logic is encapsulated in the `CheckFirmware` class ([devices/check.py:25-115]()). The main block instantiates it and calls its methods in sequence.

**Diagram: CheckFirmware Method Responsibilities**

```mermaid
graph TD
    CF["CheckFirmware"]

    init["__init__(fwanalyzer)\nstores binary path\ninitializes _tmpdir/_unpackdir"]
    unpack["unpack(fwfile, unpacker, cfgpath)\ncreate temp dir\nrun unpacker subprocess\nparse JSON stdout → targets dict"]
    run["run_fwanalyzer_fs(img, cfg, cfginc, out, options)\nsubprocess.check_call(fwanalyzer ...)"]
    check_res["check_result(result)\nread JSON report\ncheck 'offenders' key → status bool\nif current_file_tree_path exists → analyze_filetree()"]
    analyze["analyze_filetree(filetreefile)\nread filetree JSON\ncall files_by_ext_stat()\nreturn extension stats dict"]
    files_ext["files_by_ext_stat(data)\ncount files by extension\nreturn (total_count, ext_count_dict)"]
    del_tmp["del_tmp_dir()\nrm -rf tmpdir\n(skipped if pre-unpacked)"]

    CF --> init
    CF --> unpack
    CF --> run
    CF --> check_res
    CF --> analyze
    CF --> files_ext
    CF --> del_tmp

    check_res -->|"calls"| analyze
    analyze -->|"calls"| files_ext
```

Sources: [devices/check.py:25-115]()

---

## Temporary Directory Structure

`check.py` creates a temporary directory via `tempfile.mkdtemp()` and expects unpacked content inside an `unpacked/` subdirectory. The unpacker script is run with its working directory set to `unpacked/`.

```
/tmp/tmp<random>/
├── unpacked/          ← cwd for unpacker; partition images land here
│   ├── system.img
│   ├── vendor.img
│   └── ...
└── targets.json       ← cached JSON output from unpacker
```

The `targets.json` file is always written after a successful unpack ([devices/check.py:58-59]()). Individual per-target report files (e.g., `system_out.json`) are written to the current working directory of the `check.py` process, not inside the temp dir.

Sources: [devices/check.py:42-64]()

---

## Pre-Unpacked Directory Mode

If `--fw` points to an existing directory that contains both an `unpacked/` subdirectory and a `targets.json` file, `check.py` skips the unpacking step entirely and reads targets directly from `targets.json` ([devices/check.py:44-48]()). In this mode, `del_tmp_dir()` is also a no-op ([devices/check.py:66-68]()).

This is useful when iterating on TOML configs without waiting for re-extraction:

```sh
# First run: unpack and keep
check.py --unpacker android/unpack.sh --fw some.zip --cfg-path android --keep-unpacked

# Subsequent runs: reuse unpacked directory
check.py --unpacker android/unpack.sh --fw /tmp/tmp987689 --cfg-path android
```

Sources: [devices/check.py:44-68](), [devices/Readme.md:43-49]()

---

## Per-Target Config File Convention

For every key in the targets JSON, `check.py` expects a TOML config file named `{target}.toml` in the `--cfg-path` directory. If the file does not exist, the target is **skipped** with a printed warning ([devices/check.py:169-173]()).

**Example targets JSON:**

```json
{ "system": "unpacked/system.img", "boot": "boot/" }
```

**Expected config files in `--cfg-path`:**

```
android/
├── system.toml
└── boot.toml
```

The `fwanalyzer` invocation per target is assembled in `run_fwanalyzer_fs` ([devices/check.py:35-40]()):

```
fwanalyzer -in <img_path> [-cfgpath <include_path>] -cfg <cfg_file> -out <out_file> [options]
```

Sources: [devices/check.py:167-185](), [devices/Readme.md:52-69]()

---

## Result Checking and Pass/Fail Logic

`check_result()` ([devices/check.py:100-115]()) reads the JSON report written by `fwanalyzer` and:

- Sets `status = False` if the `"offenders"` key is present in the report (any check failures).
- Sets `status = True` otherwise.
- If the report contains a `"current_file_tree_path"` key pointing to an existing file, it calls `analyze_filetree()` and merges the result back into the report as `"file_tree_analysis"`.

The overall `all_checks_ok` boolean ([devices/check.py:179]()) is the AND of all per-target statuses, and drives the final `sys.exit()` code.

Sources: [devices/check.py:99-115](), [devices/check.py:179-206]()

---

## Filetree Extension Statistics

When `fwanalyzer` runs a `[FileTreeCheck]`, it writes a baseline file listing to disk and records its path in the report under `current_file_tree_path`. `check.py` reads this file and computes extension-level statistics.

**`analyze_filetree()` output structure:**

```json
{
  "total_files": 1234,
  "file_extension_stats_inclusion_if_more_than": 12.34,
  "file_extension_stats": [
    [45, ".so"],
    [38, ".py"],
    ...
  ]
}
```

- `total_files`: total file count in the filetree.
- `file_extension_stats_inclusion_if_more_than`: the 1% threshold (total / 100).
- `file_extension_stats`: sorted list of `(count, extension)` pairs for extensions that appear in more than 1% of files. Extensions with no suffix (empty string) are excluded.

The stats are appended inline to the per-partition report before consolidation.

Sources: [devices/check.py:70-115]()

---

## Consolidated Report Structure

`make_report()` ([devices/check.py:129-142]()) assembles the final output by merging all per-target reports under their target name as keys, then adding top-level metadata:

| Field | Value |
|---|---|
| `{target_name}` | Full per-target fwanalyzer report object (including any `file_tree_analysis`) |
| `firmware` | Value of `--fw` argument |
| `firmware_digest` | SHA-256 hex digest of the firmware file (only if `--fw` is a file, not directory) |
| `status` | `true` if all targets passed, `false` if any had offenders |

The SHA-256 digest is computed by `hashfile()` ([devices/check.py:118-126]()) reading the firmware in 64 KB chunks.

Sources: [devices/check.py:118-142]()

---

## Android Example

The `devices/android/unpack.sh` script is the reference unpacker implementation. It:

1. Accepts the OTA zip as `$1` and runs in the `unpacked/` directory.
2. Calls `unzip`, `extract_android_ota_payload.py`, and `mkboot` to produce partition images.
3. Outputs a targets JSON to stdout.

```sh
# From devices/android/unpack.sh
echo -n '{ "system": "unpacked/system.img" }'
```

The full `check.py` invocation for Android:

```sh
check.py \
  --unpacker android/unpack.sh \
  --fw some_device_ota.zip \
  --cfg-path android \
  --cfg-include-path android \
  --fwanalyzer-bin ../build/fwanalyzer
```

Sources: [devices/android/unpack.sh:1-30](), [devices/Readme.md:15-18]()

---

# Page: Writing Custom Unpackers

# Writing Custom Unpackers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [devices/Readme.md](devices/Readme.md)
- [devices/android/system.toml](devices/android/system.toml)
- [devices/android/unpack.sh](devices/android/unpack.sh)
- [devices/check.py](devices/check.py)
- [devices/generic/root.toml](devices/generic/root.toml)

</details>



This page defines the **unpacker script interface** used by `devices/check.py` to extract firmware archives before analysis. It covers the calling convention, required output format, error handling expectations, and the Android `unpack.sh` as a concrete reference implementation.

For an overview of how `check.py` orchestrates the full multi-partition analysis workflow (iterating targets, invoking `fwanalyzer`, and merging reports), see [Device Workflows](#7).

---

## Purpose

`check.py` is not coupled to any specific firmware format. Instead, it delegates extraction to an external **unpacker script** whose sole job is to decompress or mount the firmware and tell `check.py` where each filesystem image or directory ended up. The unpacker is the only component you need to write when adding support for a new firmware format.

---

## Calling Convention

**Diagram: Unpacker Invocation Flow**

```mermaid
sequenceDiagram
    participant CP as "check.py (CheckFirmware.unpack)"
    participant UP as "unpacker script"
    participant FS as "filesystem (unpacked/)"

    CP->>CP: "mkdtemp() → _tmpdir"
    CP->>CP: "mkdir(_tmpdir/unpacked) → _unpackdir"
    CP->>UP: "subprocess(cmd=[unpacker, fwfile, cfgpath], cwd=_unpackdir)"
    UP->>FS: "extract images into cwd (unpacked/)"
    UP-->>CP: "stdout: JSON targets object"
    CP->>CP: "json.loads(stdout) → targets dict"
    CP->>CP: "write targets.json to _tmpdir"
```

Sources: [devices/check.py:42-64]()

`check.py` invokes the unpacker as a subprocess with:

| Position | Value | Description |
|---|---|---|
| `argv[1]` | `fwfile` | Absolute path to the firmware archive |
| `argv[2]` | `cfgpath` | Absolute path to the config directory (`--cfg-path`) |
| `cwd` | `_tmpdir/unpacked/` | Working directory; extract files here |

The unpacker must be an **executable file** (any language). It receives no other input from `check.py`.

---

## Required Output Format

The unpacker must write a single JSON object to **stdout**. Each key is a **target name** and each value is the **path to the extracted filesystem image or directory**, expressed relative to `_tmpdir` (the parent of `unpacked/`).

```
{ "target_name": "relative/path/to/image_or_dir" }
```

**How target names are consumed:**

```mermaid
flowchart LR
    J["\"targets JSON key\"\ne.g. system"]
    T["\"TOML config file\"\n{cfg-path}/system.toml"]
    I["\"image path\"\nos.path.join(_tmpdir, targets[tgt])"]
    FA["\"fwanalyzer binary\""]

    J -->|"key → {key}.toml"| T
    J -->|"value → joined with _tmpdir"| I
    T --> FA
    I --> FA
```

Sources: [devices/check.py:168-185]()

- The **key** (`system`) maps to a TOML config file: `{cfg_path}/system.toml`. If this file does not exist, `check.py` exits with code `0` (skips that target).
- The **value** (`unpacked/system.img`) is joined with `_tmpdir` to form the absolute path passed to `fwanalyzer -in`.

Because the unpacker's `cwd` is `_tmpdir/unpacked/`, any files extracted into the working directory must be referenced in the JSON with an `unpacked/` prefix:

```
{ "system": "unpacked/system.img" }
```

Multiple targets are supported:

```
{ "system": "unpacked/system.img", "boot": "unpacked/boot/" }
```

---

## Error Handling Expectations

`check.py` wraps the entire unpack call in a `try/except` block [devices/check.py:60-64](). If the unpacker:

- **exits non-zero** — `subprocess.check_output` raises `CalledProcessError`; `check.py` prints the exception and returns `None`
- **writes invalid JSON** — `json.loads` raises a parse error; same result
- **writes nothing** — `json.loads("")` raises; same result

In all error cases `check.py` prints:

```
can't load targets from output of '<unpacker>' check your script
```

and then exits with code `1` [devices/check.py:163-165]().

**Best practices for unpacker error handling:**

| Situation | Recommended behavior |
|---|---|
| Missing required tool | `echo "tool X not found" >&2; exit 1` |
| Corrupt firmware archive | `echo "unzip failed" >&2; exit 1` |
| Successful extraction | Print only the JSON targets to stdout |
| Diagnostic/progress output | Send to stderr or redirect to a log file |

Mixing non-JSON text into stdout will break JSON parsing.

---

## Reference Implementation: Android `unpack.sh`

`devices/android/unpack.sh` is the canonical example [devices/android/unpack.sh:1-30]().

**Diagram: Android Unpacker Internal Flow**

```mermaid
flowchart TD
    A["\"argv[1] → OTAFILE\""]
    B["\"validate cwd basename == 'unpacked'\""]
    C["\"unzip OTAFILE >../unpack.log\""]
    D["\"extract_android_ota_payload.py payload.bin\""]
    E["\"mkboot boot.img boot_img\""]
    F["\"echo -n '{ \"system\": \"unpacked/system.img\" }'\""]

    A --> B
    B -->|"ok"| C
    C --> D
    D --> E
    E --> F
    B -->|"fail"| X["\"exit 1\""]
```

Sources: [devices/android/unpack.sh:1-30]()

Key points from this implementation:

1. **Argument validation** — The script checks that `$1` is set and that `pwd` ends with `unpacked`, which guards against being accidentally run outside `check.py`'s managed temp directory [devices/android/unpack.sh:5-16]().

2. **Diagnostic redirection** — All extraction tools redirect output to `../unpack.log` (inside `_tmpdir`, outside `unpacked/`), keeping stdout clean for the JSON payload [devices/android/unpack.sh:19-21]().

3. **Single target output** — The script analyzes only `system.img` and outputs the target name `system`, which tells `check.py` to look for `system.toml` in the config directory [devices/android/unpack.sh:29]().

4. **Path prefix** — The image path `unpacked/system.img` is relative to `_tmpdir`, not to `cwd`. The `unpacked/` prefix is mandatory because the file was created inside the `cwd` (`_unpackdir`).

---

## Pre-Unpacked Directory Shortcut

`check.py` provides a shortcut for iterative development. If `--fw` points to a directory that already contains both `unpacked/` and `targets.json`, `check.py` skips the unpacker entirely and reads the cached targets [devices/check.py:45-50]().

```mermaid
flowchart TD
    FW["\"--fw argument\""]
    D1{"\"is directory with\nunpacked/ + targets.json?\""}
    D2["\"use existing directory\n_unpacked = True\""]
    D3["\"mkdtemp(), run unpacker\""]

    FW --> D1
    D1 -->|"yes"| D2
    D1 -->|"no"| D3
```

Sources: [devices/check.py:45-58]()

This allows you to test or modify TOML configs repeatedly without re-extracting the firmware each time. Use `--keep-unpacked` on the first run to preserve the temp directory, then pass that directory path as `--fw` on subsequent runs.

---

## Complete Interface Contract Summary

| Contract element | Requirement |
|---|---|
| Executable type | Any (shell, Python, compiled binary) |
| Arguments | `argv[1]` = firmware file path, `argv[2]` = config dir path |
| Working directory | `_tmpdir/unpacked/` — extract files here |
| Stdout | Single JSON object: `{ "target": "unpacked/path" }` |
| Stderr | Free to use for diagnostics |
| Exit code | `0` on success, non-zero on failure |
| Path base | JSON values are relative to `_tmpdir` (parent of `cwd`) |
| Config mapping | JSON key `"foo"` requires `{cfg_path}/foo.toml` to exist |

Sources: [devices/Readme.md:51-69](), [devices/check.py:42-64](), [devices/android/unpack.sh:1-30]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Building.md](Building.md)
- [Makefile](Makefile)

</details>



This page is the contributor entry point for the `fwanalyzer` codebase. It covers the essential workflow for building, testing, and iterating on the project locally and in CI. For detailed reference on individual subsystems, see:

- Build system internals, CI pipeline, and release artifacts → [Build System and CI/CD](#8.1)
- Unit tests, integration tests, and test fixtures → [Testing](#8.2)

---

## Repository Layout

Understanding where things live is the first step to contributing effectively.

| Directory / File | Purpose |
|---|---|
| `cmd/fwanalyzer/` | Binary entry point |
| `pkg/analyzer/` | Analyzer core and plugin interface |
| `pkg/analyzer/globalfilechecks/` | Global file checks plugin |
| `pkg/analyzer/filecontent/` | File content plugin |
| `pkg/analyzer/dataextract/` | Data extraction plugin |
| `pkg/analyzer/filestatcheck/` | File stat check plugin |
| `pkg/analyzer/filetree/` | File tree diff plugin |
| `pkg/analyzer/filecmp/` | File comparison plugin |
| `pkg/fsparser/` | `FsParser` interface definition |
| `pkg/extparser/` | ext2/3/4 parser implementation |
| `pkg/squashfsparser/` | SquashFS parser implementation |
| `pkg/cpioparser/` | CPIO parser implementation |
| `pkg/dirparser/` | Directory parser implementation |
| `pkg/vfatparser/` | VFAT parser implementation |
| `pkg/ubifsparser/` | UBIFS parser implementation |
| `scripts/` | Helper scripts including `check_sec.sh` |
| `test/` | Test fixtures, images, and `test.py` integration suite |
| `Makefile` | Primary build and test automation |
| `.circleci/config.yml` | CI/CD pipeline definition |
| `Dockerfile` | Canonical dependency manifest |

---

## Development Workflow Overview

**CI/CD and Makefile workflow diagram:**

```mermaid
flowchart TD
    DEV["Developer Workstation"]
    DEPS["make deps\ngo mod download"]
    BUILD["make build\ngo build → build/fwanalyzer"]
    SETUP["make testsetup\n(decompress images, setcap)"]
    UNIT["make test\ngo test -count=3 -cover ./..."]
    INT["make integration-test\ntest/test.py"]
    CI["make ci-tests\n(build + test + integration-test)"]
    REL["make release\nbuild/fwanalyzer → release/fwanalyzer-VERSION-linux-amd64"]

    DEV --> DEPS
    DEPS --> BUILD
    BUILD --> SETUP
    SETUP --> UNIT
    SETUP --> INT
    UNIT --> CI
    INT --> CI
    BUILD --> REL

    CICD["CircleCI\n(.circleci/config.yml)"]
    DOCKER["docker-compose build fwanalyzer"]
    CICD --> DOCKER
    DOCKER -->|"make deps"| DEPS2["go mod download (in container)"]
    DEPS2 -->|"make testsetup ci-tests"| CI2["ci-tests (test job)"]
    DEPS2 -->|"make (build job)"| BUILD2["build/fwanalyzer (build job)"]
```

Sources: [Makefile:1-62](), [.circleci/config.yml:1-30]()

---

## Quick Start for Contributors

### 1. Install Dependencies

All runtime and build dependencies are captured in the `Dockerfile`. At minimum you need:

- Go (with module support)
- `e2tools` (`e2ls`, `e2cp`) — for ext2/3/4 image parsing
- `squashfs-tools` (`unsquashfs`) — for SquashFS parsing
- `mtools` (`mdir`, `mcopy`) — for VFAT parsing
- `ubi_reader` (Python) — for UBIFS parsing
- `cpio` — for CPIO parsing
- `Python` — for the integration test suite

See [Installation and Dependencies](#2.1) for the full breakdown.

### 2. Download Go Modules

```
make deps
```

This runs `go mod download` [Makefile:59-61]().

### 3. Build the Binary

```
make build
```

This runs `go mod verify` then `go build -a -ldflags '-w -s'`, placing the result at `build/fwanalyzer` [Makefile:13-17]().

### 4. Set Up the Test Environment

```
make testsetup
```

This decompresses test images (`test/test.img.gz`, `test/ubifs.img.gz`, `test/cap_ext2.img.gz`) and sets capabilities on a test binary using `sudo setcap` [Makefile:25-30](). This step is required before running any tests.

### 5. Run Tests

```
make test                # Go unit tests only
make integration-test    # Python integration tests only
make ci-tests            # Both, after build
```

See [Testing](#8.2) for what each test suite asserts.

---

## Makefile Target Reference

| Target | Command(s) Executed | Description |
|---|---|---|
| `deps` | `go mod download` | Download Go module dependencies |
| `build` | `go mod verify` + `go build` | Compile `fwanalyzer` binary to `build/` |
| `release` | `build` + `cp` | Copy binary to `release/fwanalyzer-VERSION-linux-amd64` |
| `testsetup` | `gunzip`, `sudo setcap` | Decompress test images; set file capabilities |
| `test` | `go test -count=3 -cover ./...` | Run Go unit tests with coverage (3 repetitions) |
| `integration-test` | `./test/test.py` | Run Python integration test suite |
| `ci-tests` | `build` + `test` + `integration-test` | Full test gate run by CI |
| `modules` | `go mod tidy` | Tidy `go.mod` and `go.sum` |
| `clean` | `rm -rf build` | Remove build artifacts |
| `distclean` | `clean` + `rm -rf vendor` | Remove build artifacts and vendor directory |

Sources: [Makefile:1-62]()

---

## CI/CD Pipeline

The CircleCI pipeline [.circleci/config.yml:1-30]() defines two jobs in a `test-build` workflow:

**CircleCI job dependency diagram:**

```mermaid
flowchart LR
    subgraph "workflow: test-build"
        J_TEST["job: test\ndocker-compose build\nmake deps\nmake testsetup ci-tests"]
        J_BUILD["job: build\ndocker-compose build\nmake deps\nmake (build only)\nrequires: test"]
        J_TEST --> J_BUILD
    end
```

Sources: [.circleci/config.yml:1-30]()

Both jobs:
1. Build the Docker image via `docker-compose build fwanalyzer`
2. Run `make deps` inside the container
3. Diverge: `test` runs the full test suite; `build` verifies a clean binary compile

`docker_layer_caching: false` is set on both jobs. This ensures the Docker image is always rebuilt from scratch in CI, preventing stale cached layers from masking dependency issues.

The `Dockerfile` is the authoritative record of what system packages and tool versions are present in the CI environment. Contributors adding support for a new filesystem type or external tool dependency must update the `Dockerfile`.

---

## Key Interfaces for Contributors

When writing or extending a plugin, these are the two interfaces every plugin must interact with:

**Plugin interface mapping diagram:**

```mermaid
graph LR
    subgraph "pkg/analyzer"
        API["AnalyzerType\n(interface)\nAddOffender()\nAddInformational()\nAddData()\nFileGet()\nFileGetSha256()\nGetFileInfo()\nImageInfo()"]
        PLUG["AnalyzerPluginType\n(interface)\nStart()\nCheckFile()\nFinalize()\nName()"]
        CORE["Analyzer\n(struct)\nNewFromConfig()\nAddAnalyzerPlugin()\nRunPlugins()\nJsonReport()"]
        CORE -->|"implements"| API
        CORE -->|"calls"| PLUG
    end

    subgraph "Example Plugin"
        GP["globalfilechecks\n(pkg/analyzer/globalfilechecks)"]
        FC["filecontent\n(pkg/analyzer/filecontent)"]
        DE["dataextract\n(pkg/analyzer/dataextract)"]
    end

    PLUG --> GP
    PLUG --> FC
    PLUG --> DE
    GP -->|"uses"| API
    FC -->|"uses"| API
    DE -->|"uses"| API
```

Sources: [Makefile:1-62](), [.circleci/config.yml:1-30]()

For a full description of these interfaces and the plugin lifecycle, see [Analyzer Plugins](#5).

---

## Adding a New Filesystem Parser

To add support for a new filesystem type:

1. Create a new package under `pkg/` implementing the `fsparser.FsParser` interface (`GetDirInfo`, `GetFileInfo`, `CopyFile`, `ImageName`, `Supported`).
2. Register the new parser in the factory logic inside `pkg/analyzer` where `NewFromConfig` selects a parser based on `FsType`.
3. Add the required external binary to the `Dockerfile`.
4. Add test fixtures and coverage in `test/`.

See [Filesystem Parsers](#4) for the full interface specification and existing implementations as reference.

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/golangci-lint.yml](.github/workflows/golangci-lint.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)

</details>



This page documents the build system, continuous integration pipeline, and release artifact conventions for `fwanalyzer`. It covers the `Makefile` targets, the CircleCI workflow, and the GitHub Actions linting step. For details on the test suite itself (fixtures, assertions, integration test logic), see [Testing](#8.2).

---

## Makefile Targets

The `Makefile` is the single entry point for all local and CI build operations. [Makefile:1-62]()

| Target | Depends On | Description |
|---|---|---|
| `all` | `build` | Default target; alias for `build` |
| `build` | — | Runs `go mod verify`, then compiles the binary into `build/fwanalyzer` |
| `release` | `build` | Copies the binary to `release/fwanalyzer-VERSION-linux-amd64` |
| `deps` | — | Downloads Go module dependencies via `go mod download` |
| `modules` | — | Tidies Go module files via `go mod tidy` |
| `testsetup` | — | Decompresses test images and sets file capabilities for tests |
| `test` | — | Runs Go unit tests with `-count=3 -cover` across all packages |
| `integration-test` | `build` | Runs the Python integration test suite at `test/test.py` |
| `ci-tests` | `build`, `test`, `integration-test` | Full test run used inside CI |
| `deploy` | `build` | Alias for build; no deployment logic currently |
| `clean` | — | Removes the `build/` directory |
| `distclean` | `clean` | Also removes the `vendor/` directory |

**Target dependency graph:**

```mermaid
graph TD
    A["all"] --> B["build"]
    C["release"] --> B
    D["ci-tests"] --> B
    D --> E["test"]
    D --> F["integration-test"]
    F --> B
    G["deploy"] --> B
    H["distclean"] --> I["clean"]
```

Sources: [Makefile:1-62]()

---

## Build Details

### Binary Compilation

The `build` target [Makefile:13-17]() compiles the binary with the following flags:

- **`go mod verify`** — verifies that downloaded modules match expected checksums before building.
- **`-a`** — forces recompilation of all packages.
- **`-ldflags '-w -s'`** — strips debug info and symbol tables, reducing binary size.
- **Entry point:** `./cmd/fwanalyzer`
- **Output:** `build/fwanalyzer`
- **`GOOS`** — defaults to `linux` if not set in the environment [Makefile:3-5]().

### Release Artifact

The `release` target [Makefile:19-22]() produces a versioned binary. The current version is defined at [Makefile:7]():

```
VERSION=1.4.1
```

The artifact is placed at:

```
release/fwanalyzer-1.4.1-linux-amd64
```

Both `build/` and `release/` are listed in `.gitignore` [.gitignore:1-2](), so they are never committed to version control.

Sources: [Makefile:3-22](), [.gitignore:1-2]()

---

## Docker Build Environment

The `Dockerfile` [Dockerfile:1-11]() defines the canonical build and test environment. All CI jobs run inside this container.

**Base image:** `golang:1.13`

**System packages installed:**

| Package | Purpose |
|---|---|
| `e2tools` | ext2/3/4 filesystem parsing |
| `mtools` | FAT filesystem parsing |
| `squashfs-tools` | SquashFS parsing (`unsquashfs`) |
| `cpio` | CPIO archive parsing |
| `python-setuptools`, `python-lzo` | Python dependencies for `ubi_reader` |
| `file` | File type detection |
| `sudo` | Required for `setcap` during `testsetup` |

**Python package:**
- `ubi_reader` — fetched directly from `crmulliner/ubi_reader` on GitHub and installed via `python setup.py install`.

After copying the source, the image runs `make deps` to pre-download Go modules [Dockerfile:10]().

For a full explanation of which external tool corresponds to which filesystem parser, see [Installation and Dependencies](#2.1).

Sources: [Dockerfile:1-11]()

---

## CircleCI Pipeline

The pipeline is defined at [.circleci/config.yml:1-29](). It uses CircleCI version 2 and defines two jobs: `test` and `build`, wired together in a `test-build` workflow.

### Jobs

**`test` job** [.circleci/config.yml:13-20]():
1. Checks out the source.
2. Builds the Docker image via `docker-compose build fwanalyzer`.
3. Downloads dependencies with `make deps`.
4. Runs `make testsetup ci-tests` — this decompresses test images, runs unit tests, builds the binary, and runs integration tests.

**`build` job** [.circleci/config.yml:3-11]():
1. Checks out the source.
2. Builds the Docker image.
3. Downloads dependencies with `make deps`.
4. Runs `make` (the default `build` target).

### Workflow

```mermaid
flowchart LR
    T["job: test\n(make testsetup ci-tests)"] --> B["job: build\n(make)\nrequires: test"]
```

The `build` job only runs after `test` passes, enforced by the `requires: [test]` constraint [.circleci/config.yml:26-28]().

### `docker_layer_caching: false`

Both jobs explicitly set `docker_layer_caching: false` [.circleci/config.yml:6]() [.circleci/config.yml:15](). This forces a full Docker image rebuild on every CI run. This is intentional: it ensures that any changes to the `Dockerfile` or its dependencies are always picked up, at the cost of longer build times.

Sources: [.circleci/config.yml:1-29]()

---

## GitHub Actions: Lint Workflow

A separate linting workflow runs via GitHub Actions, defined at [.github/workflows/golangci-lint.yml:1-22]().

### Trigger conditions

| Event | Condition |
|---|---|
| `push` | On `master`, `main`, or any tag matching `v*` |
| `pull_request` | All pull requests |

### Job: `golangci`

| Step | Detail |
|---|---|
| Go version | `1.13` (via `actions/setup-go@v3`) |
| Linter | `golangci/golangci-lint-action@v3`, version `v1.29` |
| Permissions | `contents: read` only |

This workflow is independent of the CircleCI pipeline and runs directly on GitHub's infrastructure without Docker.

Sources: [.github/workflows/golangci-lint.yml:1-22]()

---

## Full CI/CD Flow Summary

```mermaid
flowchart TB
    subgraph "Developer Actions"
        PR["Pull Request / Push to master"]
    end

    subgraph "GitHub Actions"
        LINT["golangci-lint workflow\n(.github/workflows/golangci-lint.yml)\ngolangci-lint v1.29"]
    end

    subgraph "CircleCI (test-build workflow)"
        DOCKER["docker-compose build fwanalyzer\n(Dockerfile: golang:1.13 + e2tools + mtools\n+ squashfs-tools + cpio + ubi_reader)"]
        DEPS["make deps\n(go mod download)"]
        TESTJOB["job: test\nmake testsetup\nmake ci-tests"]
        BUILDJOB["job: build\nmake\n(go build -> build/fwanalyzer)"]
        RELEASE["release target\nbuild/fwanalyzer\n->\nrelease/fwanalyzer-VERSION-linux-amd64"]
    end

    PR --> LINT
    PR --> DOCKER
    DOCKER --> DEPS
    DEPS --> TESTJOB
    TESTJOB -->|"passes"| BUILDJOB
    BUILDJOB --> RELEASE
```

Sources: [Makefile:1-62](), [.circleci/config.yml:1-29](), [.github/workflows/golangci-lint.yml:1-22](), [Dockerfile:1-11]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pkg/cpioparser/cpioparser.go](pkg/cpioparser/cpioparser.go)
- [pkg/cpioparser/cpioparser_test.go](pkg/cpioparser/cpioparser_test.go)
- [pkg/squashfsparser/squashfsparser_test.go](pkg/squashfsparser/squashfsparser_test.go)
- [scripts/check_file_x8664.sh](scripts/check_file_x8664.sh)
- [test/cap_ext2.img.gz](test/cap_ext2.img.gz)
- [test/squashfs_cap.img](test/squashfs_cap.img)
- [test/test.cpio](test/test.cpio)
- [test/test.py](test/test.py)
- [test/test_cfg.base.toml](test/test_cfg.base.toml)

</details>



## Purpose and Scope

This page documents the two-layer test structure for fwanalyzer: Go unit tests that validate individual parser and plugin packages in isolation, and a Python integration test suite (`test/test.py`) that exercises the compiled binary end-to-end. For information about how these tests are invoked from CI/CD, see [Build System and CI/CD](#8.1). For documentation on the analyzer plugins and parsers being tested, see [Analyzer Plugins](#5) and [Filesystem Parsers](#4).

---

## Test Architecture Overview

fwanalyzer uses two complementary test layers:

| Layer | Invocation | Command | Target audience |
|---|---|---|---|
| Go unit tests | `make test` | `go test -count=3 -cover ./...` | Individual parser and plugin packages |
| Python integration tests | `make integration-test` | `./test/test.py` | Full binary: config → JSON report |
| Both combined | `make ci-tests` | `build` + `test` + `integration-test` | CI pipeline |

**Diagram 1: Makefile Target Graph**

```mermaid
flowchart TD
    ci_tests["\"ci-tests\""] --> build["\"build\""]
    ci_tests --> test_target["\"test\"\ngo test -count=3 -cover ./..."]
    ci_tests --> int_test["\"integration-test\"\n./test/test.py"]
    build --> binary["\"build/fwanalyzer\""]
    int_test --> binary
    testsetup["\"testsetup\"\n(manual prerequisite)"] --> img["\"test/test.img\"\n\"test/ubifs.img\"\n\"test/cap_ext2.img\""]
    testsetup --> cap["\"test/test.cap.file\"\n(cap_net_admin+p via sudo setcap)"]
    test_target --> pkgs["\"pkg/cpioparser\"\n\"pkg/squashfsparser\"\n\"pkg/extparser\"\n..."]
```

Sources: [Makefile:1-62]()

---

## Test Setup Prerequisites

Before running any tests, `make testsetup` must be executed once to prepare test fixtures. This decompresses gzipped filesystem images and assigns a POSIX capability to a test binary:

[Makefile:24-30]()

The three images are stored compressed in the repository and must be decompressed to their target paths before any test that exercises a real filesystem image will work. The `sudo setcap cap_net_admin+p test/test.cap.file` step requires elevated privileges because Linux capability bits can only be set by root. This enables the capability-detection code paths in both the `globalfilechecks` plugin and the ext2/SquashFS parser security-info parsing.

> **Note:** Without `make testsetup`, any test that opens `test/test.img`, `test/ubifs.img`, `test/cap_ext2.img`, or `test/test.cap.file` will fail or produce incorrect results.

---

## Go Unit Tests

### Invocation

[Makefile:32-34]()

The `test` target augments `PATH` with `scripts/` and `test/` before running `go test`. This allows unit tests to invoke helper shell scripts (e.g., `check_file_x8664.sh`, `catfile.sh`) as subprocesses without absolute paths.

The `-count=3` flag forces each test function to run three times, surfacing intermittent failures caused by OS scheduling, subprocess timing, or temporary file collisions. The `-cover` flag emits per-package coverage output.

### Unit Test Coverage by Package

**Diagram 2: Unit Tests Mapped to Source Packages**

```mermaid
graph LR
    cpio_test["\"pkg/cpioparser/\ncpioparser_test.go\""]
    sqfs_test["\"pkg/squashfsparser/\nsquashfsparser_test.go\""]

    cpio_test --> TestParseLine["\"TestParseLine\"\nparseFileLine()"]
    cpio_test --> TestFixDir["\"TestFixDir\"\nloadFileListFromString()\nfixDir()"]
    cpio_test --> TestFull["\"TestFull\"\nGetFileInfo()\nGetDirInfo()\nCopyFile()\nuses test/test.cpio"]

    sqfs_test --> TestUidForUsername["\"TestUidForUsername\"\nuidForUsername()"]
    sqfs_test --> TestGidForGroup["\"TestGidForGroup\"\ngidForGroup()"]
    sqfs_test --> TestParseMode["\"TestParseMode\"\nparseMode()"]
    sqfs_test --> TestParseFileLine2["\"TestParseFileLine\"\nparseFileLine()"]
    sqfs_test --> TestImageName["\"TestImageName\"\nImageName()"]
    sqfs_test --> TestDirInfoRoot["\"TestDirInfoRoot\"\nGetDirInfo()\nuses test/squashfs.img"]
    sqfs_test --> TestGetFileInfo["\"TestGetFileInfo\"\nGetFileInfo()\nuses test/squashfs.img"]
    sqfs_test --> TestCopyFile["\"TestCopyFile\"\nCopyFile()\nuses test/squashfs.img"]
    sqfs_test --> TestSecurityInfo["\"TestSecurityInfo\"\nGetFileInfo() with capabilities\nuses test/squashfs_cap.img"]
```

Sources: [pkg/cpioparser/cpioparser_test.go:33-172](), [pkg/squashfsparser/squashfsparser_test.go:31-378]()

### Key Unit Test Patterns

#### Parser Line Parsing

Both `cpioparser_test.go` and `squashfsparser_test.go` use table-driven tests against hard-coded output lines to verify that regex-based line parsers correctly extract `Mode`, `Uid`, `Gid`, `Name`, `Size`, and `LinkTarget` from raw tool output.

Example from `cpioparser_test.go`:

[pkg/cpioparser/cpioparser_test.go:37-62]()

The `testData` struct records the raw cpio output line alongside expected `Mode` (octal), directory path, filename, `IsFile()` result, and `LinkTarget`. This directly tests the regex patterns in `CpioParser.fileInfoReg` and `CpioParser.devInfoReg`.

#### Parser Integration with Real Fixtures

`TestFull` in `cpioparser_test.go` and `TestDirInfoRoot`/`TestGetFileInfo`/`TestCopyFile` in `squashfsparser_test.go` open actual filesystem image files. These tests verify the full roundtrip: image → `GetDirInfo` → `[]FileInfo` / `GetFileInfo` → `FileInfo` / `CopyFile` → file on disk.

[pkg/cpioparser/cpioparser_test.go:99-172]()

[pkg/squashfsparser/squashfsparser_test.go:188-358]()

---

## Test Fixtures

All test fixtures live under the `test/` directory. Some are stored compressed (`.gz`) and must be decompressed via `make testsetup` before use.

**Diagram 3: Test Fixture Consumption Map**

```mermaid
graph LR
    subgraph "Compressed (repo)"
        gz1["\"test/test.img.gz\""]
        gz2["\"test/ubifs.img.gz\""]
        gz3["\"test/cap_ext2.img.gz\""]
    end

    subgraph "Ready-to-use (repo)"
        cpio["\"test/test.cpio\""]
        sqfs["\"test/squashfs.img\""]
        sqfs_cap["\"test/squashfs_cap.img\""]
        cap_file["\"test/test.cap.file\""]
    end

    subgraph "Decompressed by testsetup"
        img["\"test/test.img\"\n(ext2)"]
        ubifs["\"test/ubifs.img\"\n(UBI)"]
        cap_ext2["\"test/cap_ext2.img\"\n(ext2 + capabilities)"]
    end

    gz1 --> img
    gz2 --> ubifs
    gz3 --> cap_ext2

    img -->|"integration test"| testpy["\"test/test.py\""]
    cpio -->|"TestFull\nTestParseLine\nTestFixDir"| cpiotest["\"cpioparser_test.go\""]
    sqfs -->|"TestDirInfoRoot\nTestGetFileInfo\nTestCopyFile\nTestImageName"| sqfstest["\"squashfsparser_test.go\""]
    sqfs_cap -->|"TestSecurityInfo"| sqfstest
    cap_file -->|"capability detection tests"| exttest["\"extparser tests\""]
    cap_ext2 -->|"capability parsing"| exttest
```

| Fixture | Format | Stored as | Consumer |
|---|---|---|---|
| `test/test.img` | ext2 | `.gz` → decompress | `test/test.py` integration test |
| `test/ubifs.img` | UBI | `.gz` → decompress | ubifsparser unit tests |
| `test/cap_ext2.img` | ext2 with capabilities | `.gz` → decompress | extparser capability tests |
| `test/test.cpio` | CPIO archive | plain | `cpioparser_test.go` (TestFull) |
| `test/squashfs.img` | SquashFS | plain | `squashfsparser_test.go` (TestDirInfoRoot, TestGetFileInfo, TestCopyFile) |
| `test/squashfs_cap.img` | SquashFS with capabilities | plain | `squashfsparser_test.go` (TestSecurityInfo) |
| `test/test.cap.file` | Regular file | plain | Set with `cap_net_admin+p` via `sudo setcap` |

Sources: [Makefile:25-30](), [pkg/cpioparser/cpioparser_test.go:34-35](), [pkg/squashfsparser/squashfsparser_test.go:179](), [pkg/squashfsparser/squashfsparser_test.go:361-364]()

---

## Python Integration Tests

### Structure and Invocation

[Makefile:36-38]()

`test/test.py` is a standalone Python script. The `integration-test` Makefile target first builds the binary, then runs the script with `scripts/`, `test/`, and `build/` all on `PATH`. This ensures the script can invoke `fwanalyzer` by name and that helper scripts referenced in the TOML config are also resolvable.

The test function `test(cfgfile)` performs the following steps:

1. Runs `fwanalyzer -in test/test.img -cfg <cfgfile>`, redirecting both stdout and stderr to `test/test_out.json`.
2. Parses `test/test_out.json` with `json.load()`.
3. Asserts specific conditions against the parsed JSON.

[test/test.py:30-38]()

The script is invoked twice from `__main__`:

[test/test.py:104-115]()

- First pass: `test/test_cfg.toml` (standard configuration)
- Second pass: `test/test_cfg_selinux.toml` (same checks with SELinux label enabled)

If either pass sets `error = True`, the script prints `test/test_out.json` and exits with a non-zero status code.

### Integration Test Configuration

The config used by the integration test is defined in `test/test_cfg.base.toml`:

[test/test_cfg.base.toml:1-100]()

This config exercises a broad cross-section of fwanalyzer functionality in a single run:

| Config Section | What it exercises |
|---|---|
| `[GlobalFileChecks]` | SUID detection, world-write detection, UID/GID allowlists, `BadFiles` glob patterns |
| `[FileTreeCheck]` | Baseline tree diff, detecting `changed` entries in informational output |
| `[FilePathOwner.*]` | Directory ownership checks for `/dir2` and `/dir3` |
| `[FileStatCheck.*]` | Per-file mode, uid, gid, `AllowEmpty` checks for `/file2`, `/dir2/file22`, `/ver`, `/file1` |
| `[FileContent.*]` | Script-based checks (`check_file_x8664.sh`, `check_file_elf_stripped.sh`, `script_test.sh`), digest checks |
| `[DataExtract.*]` | RegEx extraction (`Version` from `/ver`), script extraction (`extract_test` via `script_test.sh`) |
| `[DirContent.*]` | `Allowed` and `Required` entry lists for `/dir1` and `/dir2` |

### What the Integration Tests Assert

**Diagram 4: test.py Assertions Mapped to fwanalyzer Output Fields**

```mermaid
flowchart LR
    json_out["\"test/test_out.json\""]

    json_out --> image_name["\"image_name\"\n= 'test/test.img'"]
    json_out --> data_block["\"data\""]
    json_out --> offenders_block["\"offenders\""]
    json_out --> informational_block["\"informational\""]

    data_block --> data_version["\"data.Version\"\n= '1.2.3'\n(DataExtract RegEx from /ver)"]
    data_block --> data_extract["\"data.extract_test\"\n= 'test extract'\n(DataExtract Script)"]

    offenders_block --> off_world["\"/world\"\n'File is WorldWriteable'"]
    offenders_block --> off_suid["\"/dir2/file21\"\n'File is SUID'"]
    offenders_block --> off_dircontent["\"/dir2/file22\"\n'DirContent: File file22 not allowed'"]
    offenders_block --> off_required["\"nofile\"\n(DirContent Required missing)"]
    offenders_block --> off_script["\"/file2\"\n'test script' (Script check)"]
    offenders_block --> off_digest["\"/ver\"\nDigest mismatch (sha256)"]
    offenders_block --> off_badfile["\"/file1\"\n'File not allowed for pattern: *1'"]
    offenders_block --> off_empty["\"/file1\"\n'size: 0 AllowEmpty=false'"]
    offenders_block --> off_stripped["\"/bin/elf_x8664\"\n'is not stripped'"]

    informational_block --> info_file1["\"/file1\"\n'changed' (FileTreeCheck)"]
    informational_block --> info_date1["\"/date1\"\n'changed' (FileTreeCheck)"]
```

Sources: [test/test.py:39-115]()

The table below maps each assertion to the plugin and config rule that produces it:

| Asserted output | Plugin | Config rule |
|---|---|---|
| `offenders["/world"]` contains `"File is WorldWriteable"` | `globalfilechecks` | `WorldWrite = true` |
| `offenders["/dir2/file21"]` contains `"File is SUID"` | `globalfilechecks` | `Suid = true` |
| `offenders["/dir2/file22"]` contains `"DirContent: File file22 not allowed"` | `dircontent` | `[DirContent."/dir2"] Allowed = ["file?1"]` |
| `offenders["nofile"]` present | `dircontent` | `[DirContent."/dir1"] Required = ["nofile"]` |
| `offenders["/file2"]` contains `"test script"` | `filecontent` | `Script = "script_test.sh"` |
| `offenders["/ver"]` contains digest mismatch | `filecontent` | `Digest = "8b15..."` |
| `offenders["/file1"]` contains `"File not allowed for pattern: *1"` | `globalfilechecks` | `BadFiles = [..., "*1", ...]` |
| `offenders["/file1"]` contains `"AllowEmpty=false"` | `filestatcheck` | `[FileStatCheck."/file1"] AllowEmpty = false` |
| `offenders["/bin/elf_x8664"]` contains `"is not stripped"` | `filecontent` | `Script = "check_file_elf_stripped.sh"` |
| `data["Version"] == "1.2.3"` | `dataextract` | `[DataExtract."Version"] RegEx = "^version=(\\S+)..."` |
| `data["extract_test"] == "test extract"` | `dataextract` | `[DataExtract."extract_test"] Script = "script_test.sh"` |
| `informational["/file1"]` contains `"changed"` | `filetree` | `[FileTreeCheck] OldTreeFilePath = "oldtree.json"` |
| `informational["/date1"]` contains `"changed"` | `filetree` | `[FileTreeCheck] OldTreeFilePath = "oldtree.json"` |
| `offenders["/dir2/file22"]` does **not** contain group-0 error | `filestatcheck` | `[FileStatCheck."/dir2/file22"]` has no Uid/Gid set — tests default behavior |

Sources: [test/test.py:39-103](), [test/test_cfg.base.toml:1-100]()

### Helper Scripts on PATH During Testing

Both `make test` and `make integration-test` prepend directories to `PATH` so that shell scripts invoked as subprocesses by fwanalyzer can be found by name:

| Target | Additional PATH entries |
|---|---|
| `make test` | `$(PWD)/scripts`, `$(PWD)/test` |
| `make integration-test` | `$(PWD)/scripts`, `$(PWD)/test`, `$(PWD)/build` |

Scripts referenced in the integration test config include:

| Script | Location | Used in config as |
|---|---|---|
| `check_file_x8664.sh` | `scripts/` | `[FileContent."ensure all elf files are x86 64bit"]` |
| `check_file_elf_stripped.sh` | `scripts/` | `[FileContent."ensure bins are stripped"]` |
| `script_test.sh` | `test/` | `[FileContent."script_test"]` and `[DataExtract."extract_test"]` |
| `catfile.sh` | `test/` | `[DataExtract."date1_file"]` |

Sources: [Makefile:32-38](), [test/test_cfg.base.toml:53-99](), [scripts/check_file_x8664.sh:1-14]()