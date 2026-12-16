<!-- source: DeepWiki mcp.deepwiki.com · repo anestisb/vdexExtractor · page 6 Scripts and Tools · fetched 2026-11-16 -->

# Scripts and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/extract-apps-from-device.sh](scripts/extract-apps-from-device.sh)
- [scripts/update-vdex-location-checksums.sh](scripts/update-vdex-location-checksums.sh)
- [tools/deodex/.gitignore](tools/deodex/.gitignore)
- [tools/deodex/constants.sh](tools/deodex/constants.sh)
- [tools/deodex/run.sh](tools/deodex/run.sh)

</details>



This page describes the utility scripts and tools bundled with vdexExtractor that automate common workflows around the main binary. The scripts handle device-side acquisition, Vdex checksum repair, and bulk deodexing into standard Dex format. For documentation of the `vdexExtractor` binary itself and its CLI flags, see the [Command-Line Reference](#1.2). For the output writer that the main binary uses to produce `.dex` and `.cdex` files, see [Output Writer](#5.3).

---

## Overview

Three scripts/tools are included alongside the `vdexExtractor` binary:

| Script / Tool | Path | Primary Purpose |
|---|---|---|
| Device Extraction Script | `scripts/extract-apps-from-device.sh` | Pull ART compiler output (vdex, odex, art) and optionally APKs from a connected Android device via ADB |
| Checksum Update Script | `scripts/update-vdex-location-checksums.sh` | Patch location checksums inside a Vdex file using CRC values extracted from an APK |
| Bulk Deodex Tool | `tools/deodex/run.sh` + `tools/deodex/constants.sh` | Batch-deodex a directory of Vdex files, handling CompactDex conversion via `compact_dex_converter` |

All three scripts are designed to wrap around the `vdexExtractor` binary or produce input suitable for it. None of them reimplement extraction or decompilation logic; that remains in the main C codebase.

**Diagram: Script and Tool Dependency Overview**

```mermaid
flowchart TD
    user["User / CLI"]

    subgraph scripts_group ["scripts/"]
        extract_sh["extract-apps-from-device.sh"]
        update_crc_sh["update-vdex-location-checksums.sh"]
    end

    subgraph tools_group ["tools/deodex/"]
        run_sh["run.sh"]
        consts_sh["constants.sh"]
    end

    adb["adb (system tool)"]
    unzip["unzip (system tool)"]
    wget["wget (system tool)"]
    shasum["shasum (system tool)"]
    vdex_bin["bin/vdexExtractor"]
    cdex_conv["compact_dex_converter (downloaded binary)"]

    user --> extract_sh
    user --> update_crc_sh
    user --> run_sh

    extract_sh --> adb
    extract_sh -->|"produces .vdex files"| vdex_bin

    update_crc_sh --> unzip
    update_crc_sh -->|"--new-crc"| vdex_bin

    run_sh --> vdex_bin
    run_sh -->|"sources"| consts_sh
    run_sh --> wget
    run_sh --> shasum
    run_sh --> cdex_conv
    consts_sh -->|"URL + SHA256 constants"| run_sh
```

Sources: [scripts/extract-apps-from-device.sh:1-50](), [scripts/update-vdex-location-checksums.sh:1-50](), [tools/deodex/run.sh:1-55](), [tools/deodex/constants.sh:1-14]()

---

## Script Descriptions

### `scripts/extract-apps-from-device.sh`

Connects to an Android device over ADB, enumerates installed packages via `pm list packages`, and downloads their ART compiler output files (`.art`, `.dex`, `.odex`, `.vdex`) to a local directory. Optionally downloads the APK archives themselves. Supported since Android API 24.

Key behaviors:
- Enumerates connected devices via `adb devices -l` and prompts for selection when multiple devices are found.
- Detects device ISA/ABI list via `getprop ro.product.cpu.abilist` to locate the correct per-ABI OAT directory.
- Uses a two-step ADB file copy (`cp` to `/data/local/tmp/` then `adb pull`) via `downloadFileOverAdb` to work around SELinux restrictions on `dalvikcache_data_file` paths.
- Skips files that return a permission denied error without aborting the full run.
- `--system-apps` flag adds `-f` (no `-3`) to `pm list packages` to include system applications.

For full details, see [Device Extraction Script](#6.1).

**Usage:**
```
scripts/extract-apps-from-device.sh [options]
  -o|--output <dir>  : Output directory (default: '.')
  -d|--device <devID>: Device serial (default: interactive selection)
  --system-apps      : Include system apps
  --apks             : Also extract APK files
  -h|--help
```

Sources: [scripts/extract-apps-from-device.sh:44-55](), [scripts/extract-apps-from-device.sh:233-262](), [scripts/extract-apps-from-device.sh:264-334]()

---

### `scripts/update-vdex-location-checksums.sh`

Repairs the location checksum section of a Vdex file by extracting CRC values from a corresponding APK and patching them in-place using the `vdexExtractor --new-crc` mode.

Key behaviors:
- Uses `unzip -vl` to list Dex entries inside the APK, then extracts the CRC column via `sed` and `cut`.
- Writes those CRC values to a temporary file and passes it to `vdexExtractor` via the `--new-crc` flag.
- Produces an `_updated.vdex` file in the specified output directory (the naming is handled by `outWriter_VdexFile` in the main binary).

For full details, see [Checksum Update Script](#6.2).

**Usage:**
```
scripts/update-vdex-location-checksums.sh [options]
  -i|--input <file> : Input Vdex file
  -a|--app <file>   : Input APK file
  -o|--output <dir> : Output directory (default: '.')
  -h|--help
```

Sources: [scripts/update-vdex-location-checksums.sh:44-54](), [scripts/update-vdex-location-checksums.sh:106-118]()

---

### `tools/deodex/run.sh`

A bulk deodexing workflow that iterates over a directory of `.vdex` files, runs `vdexExtractor` to extract Dex or CompactDex files, and—when CompactDex is detected—downloads and invokes `compact_dex_converter` to produce standard Dex output. API-level detection uses `vdexExtractor --get-api`.

Key behaviors:
- Creates two intermediate directories under the output path: `vdexExtractor_decompiled/` and `vdexExtractor_deodexed/`.
- For each `.vdex` file, runs `vdexExtractor -i <file> -o <outDec> --ignore-crc-error`.
- If `.cdex` output is found instead of `.dex`, queries the API level with `vdexExtractor --get-api` and calls `deps_prepare_env` to check or download the appropriate `compact_dex_converter` binary for the host OS (`Linux` or `Darwin`).
- `compact_dex_converter` is downloaded from URLs defined in `constants.sh`, identified by per-OS, per-API-level variable names (e.g., `L_DEPS_URL_API_28`, `D_DEPS_URL_API_28`).
- SHA-256 integrity of the downloaded `.zip` is verified against signatures in `constants.sh` (e.g., `L_DEPS_API_28_SIG`) using `shasum -a256`.
- With `--keep`, the `vdexExtractor_decompiled/` intermediate directory is preserved; otherwise it is deleted on completion.

For full details, see [Bulk Deodex Tool](#6.3).

**Usage:**
```
tools/deodex/run.sh [options]
  -i|--input <path> : Directory with Vdex files or single file
  -o|--output <dir> : Output directory (default: '.')
  -k|--keep         : Keep intermediate files
  -h|--help
```

Sources: [tools/deodex/run.sh:44-54](), [tools/deodex/run.sh:172-258](), [tools/deodex/constants.sh:1-14]()

---

## Workflow Relationships

**Diagram: Data Flow Between Scripts and the Main Binary**

```mermaid
flowchart LR
    subgraph acquire ["Acquire Phase"]
        extract_sh["extract-apps-from-device.sh\n(adb pull)"]
    end

    subgraph vdex_files ["Vdex Files on Disk"]
        vdex["*.vdex"]
    end

    subgraph patch ["Patch Phase"]
        update_crc["update-vdex-location-checksums.sh\n(unzip + --new-crc)"]
        apk["*.apk"]
        updated_vdex["*_updated.vdex"]
    end

    subgraph bulk ["Bulk Deodex Phase"]
        run_sh["tools/deodex/run.sh"]
        vdexExtractor_decompiled["vdexExtractor_decompiled/\n*.dex or *.cdex"]
        cdex_conv["compact_dex_converter"]
        vdexExtractor_deodexed["vdexExtractor_deodexed/\n*.dex"]
    end

    subgraph main_binary ["bin/vdexExtractor"]
        extract_mode["standard extraction\n(-i ... -o ...)"]
        newcrc_mode["--new-crc mode"]
        getapi_mode["--get-api mode"]
    end

    extract_sh -->|"adb pull"| vdex

    vdex --> update_crc
    apk --> update_crc
    update_crc -->|"--new-crc"| newcrc_mode
    newcrc_mode --> updated_vdex

    vdex --> run_sh
    run_sh -->|"extraction"| extract_mode
    extract_mode --> vdexExtractor_decompiled
    vdexExtractor_decompiled -->|"if .cdex found"| run_sh
    run_sh -->|"--get-api"| getapi_mode
    getapi_mode -->|"API level"| run_sh
    run_sh --> cdex_conv
    cdex_conv --> vdexExtractor_deodexed
    vdexExtractor_decompiled -->|"if .dex found (copy)"| vdexExtractor_deodexed
```

Sources: [tools/deodex/run.sh:192-249](), [scripts/update-vdex-location-checksums.sh:106-118](), [scripts/extract-apps-from-device.sh:302-334]()

---

## System Requirements

| Script | Required Tools |
|---|---|
| `extract-apps-from-device.sh` | `adb`, `mkdir`, `dirname`, `sed`, `grep` |
| `update-vdex-location-checksums.sh` | `unzip`, `mkdir`, `dirname`, `sed`, `grep` |
| `tools/deodex/run.sh` | `mkdir`, `dirname`, `wget`, `shasum`, `unzip` |

All scripts check for their dependencies at startup using a `commandExists` helper (implemented as `type "$1" &> /dev/null`) and abort with an error message if any required tool is missing.

The `tools/deodex/run.sh` script further requires:
- The compiled `bin/vdexExtractor` binary to exist at `../../bin/vdexExtractor` relative to the script's location [tools/deodex/run.sh:28]().
- Network access (via `wget`) to download `compact_dex_converter` binaries when processing CompactDex output (API-28 / API-29).

Sources: [scripts/extract-apps-from-device.sh:29-30](), [scripts/update-vdex-location-checksums.sh:30-31](), [tools/deodex/run.sh:30-31](), [tools/deodex/run.sh:56-59]()

---

## `compact_dex_converter` Dependency Management

The `tools/deodex/run.sh` script manages versioned precompiled `compact_dex_converter` binaries. These binaries are not bundled in the repository (excluded by [tools/deodex/.gitignore:1]()); they are downloaded on first use and cached locally.

**Diagram: `deps_prepare_env` Function Logic**

```mermaid
flowchart TD
    call["deps_prepare_env(api_level)"]
    check_bin{"bin/compact_dex_converter\nexists?"}
    check_sig{"needs_deps_update(api_level):\nSHA256 of deps.zip\n== constants.sh SIG?"}
    download["deps_download(api_level):\nwget URL → deps.zip\nunzip → hostTools/$HOST_OS/api-$api_level/"]
    ready["compact_dex_converter ready"]

    call --> check_bin
    check_bin -->|"no"| download
    check_bin -->|"yes"| check_sig
    check_sig -->|"outdated"| download
    check_sig -->|"current"| ready
    download --> ready
```

Download URLs and SHA-256 signatures are stored as readonly variables in `tools/deodex/constants.sh`. Variable names follow the pattern `{L|D}_DEPS_URL_API_{28|29}` for URLs and `{L|D}_DEPS_API_{28|29}_SIG` for signatures, where `L` = Linux and `D` = Darwin.

Sources: [tools/deodex/run.sh:60-115](), [tools/deodex/constants.sh:1-14]()

---

