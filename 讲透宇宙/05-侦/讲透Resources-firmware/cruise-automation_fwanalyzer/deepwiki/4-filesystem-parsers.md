<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 4 Filesystem Parsers · fetched 2026-11-16 -->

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

