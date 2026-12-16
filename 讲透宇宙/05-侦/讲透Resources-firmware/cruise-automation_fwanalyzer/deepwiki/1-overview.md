<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 1 Overview · fetched 2026-11-16 -->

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

