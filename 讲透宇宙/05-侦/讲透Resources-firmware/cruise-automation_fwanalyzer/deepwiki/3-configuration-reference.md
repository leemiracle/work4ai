<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 3 Configuration Reference · fetched 2026-11-16 -->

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

