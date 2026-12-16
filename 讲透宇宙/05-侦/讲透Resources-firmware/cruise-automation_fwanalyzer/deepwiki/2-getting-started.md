<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 2 Getting Started · fetched 2026-11-16 -->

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

