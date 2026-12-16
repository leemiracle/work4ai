<!-- source: DeepWiki mcp.deepwiki.com · repo cruise-automation/fwanalyzer · page 6 checksec Integration · fetched 2026-11-16 -->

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

