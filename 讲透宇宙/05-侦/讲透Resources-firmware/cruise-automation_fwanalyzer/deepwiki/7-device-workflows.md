<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 7 Device Workflows · fetched 2026-11-16 -->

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

