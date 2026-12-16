# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/__init__.py](biosutilities/__init__.py)

</details>



This page describes what BIOSUtilities is, which firmware formats it handles, and the two execution models it supports. For installation instructions see [Getting Started](#2). For architecture details see [Architecture](#3). For per-utility documentation see [Extraction Utilities](#4).

---

## What Is BIOSUtilities

BIOSUtilities is a Python 3 library and command-line tool for parsing and extracting firmware from BIOS/UEFI update packages produced by various hardware vendors. It is primarily intended for firmware research and modding.

The project is distributed as the `biosutilities` Python package ([biosutilities/__init__.py:1-8]()). The current version follows a CalVer scheme (e.g. `25.07.01`).

All extraction logic is implemented as subclasses of a single base class, `BIOSUtility`. Each subclass targets one vendor format and exposes exactly two public methods: `check_format()` and `parse_format()`. This uniform interface allows the project to operate in both a fully automatic mode (try every utility against a given file) and a targeted mode (run a single named utility).

---

## Supported Formats

The table below maps each utility class to the vendor format it handles and lists any required external tools.

| Class | Vendor / Format | Required Extras |
|---|---|---|
| `AmiPfatExtract` | AMI BIOS Guard (PFAT) images | `big_script_tool.py` (optional) |
| `AmiUcpExtract` | AMI UCP Update executables | 7-Zip, TianoCompress, `big_script_tool.py` (optional) |
| `AppleEfiIm4pSplit` | Apple IM4P multi-EFI files | — |
| `AppleEfiIdentify` | Apple EFI image identification | UEFIFind, UEFIExtract |
| `AppleEfiPkgExtract` | Apple EFI PKG archives | 7-Zip, UEFIFind, UEFIExtract |
| `AppleEfiPbzxExtract` | Apple PBZX compressed images | 7-Zip |
| `AwardBiosExtract` | Award BIOS LZH modules | 7-Zip |
| `DellPfsExtract` | Dell PFS / ThinOS PKG | `big_script_tool.py` (optional) |
| `FujitsuSfxExtract` | Fujitsu SFX BIOS packages | 7-Zip |
| `FujitsuUpcExtract` | Fujitsu UPC EFI images | TianoCompress |
| `InsydeIfdExtract` | Insyde iFlash / iFdPacker | 7-Zip |
| `PanasonicBiosExtract` | Panasonic PE BIOS packages | 7-Zip, `pefile`, `dissect.util` |
| `PhoenixTdkExtract` | Phoenix TDK Packer executables | `pefile` |
| `PortwellEfiExtract` | Portwell EFI update executables | `pefile`, TianoCompress |
| `ToshibaComExtract` | Toshiba BIOS COM images | ToshibaComExtractor (`comextract`) |
| `VaioPackageExtract` | VAIO Packaging Manager archives | 7-Zip |

Sources: [README.md:239-548]()

---

## Execution Models

There are two ways to use BIOSUtilities.

**Main flow** — Run `main.py` or the `biosutilities` CLI entrypoint. The entry point collects one or more input file paths, then attempts each utility against every file in succession. No Python knowledge is required.

**Package flow** — Import a specific utility class directly into Python code, instantiate it with `input_object` and `extract_path`, and call `check_format()` / `parse_format()`. Suitable for programmatic or library use.

**Entry point diagram:**

```mermaid
flowchart TD
    U["User"]

    subgraph entry["Entry Points"]
        MP["main.py"]
        PKG["biosutilities CLI\n(installed entrypoint)"]
        LIB["Python import"]
    end

    subgraph core["biosutilities.__main__"]
        MAIN["main()"]
    end

    subgraph dispatch["Dispatch"]
        ALL["Auto-detect mode\n(try all utilities)"]
        ONE["Targeted mode\n(-u UTILITY flag)"]
    end

    subgraph util["BIOSUtility subclass"]
        CHK["check_format()"]
        PRS["parse_format()"]
    end

    U -->|"python main.py [paths] [flags]"| MP
    U -->|"biosutilities [paths] [flags]"| PKG
    U -->|"from biosutilities.X import Y"| LIB

    MP --> MAIN
    PKG --> MAIN
    MAIN --> ALL
    MAIN --> ONE
    ALL --> CHK
    ONE --> CHK
    CHK -->|"True"| PRS
    LIB -->|"instantiate directly"| CHK
```

Sources: [README.md:92-174]()

---

## Utility Class Hierarchy

All 16 utility classes share the same interface defined by the `BIOSUtility` base class.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object : str | bytes | bytearray
        +extract_path : str
        +padding : int
        +check_format() bool
        +parse_format() bool
    }

    class AmiPfatExtract { "ami_pfat_extract.py" }
    class AmiUcpExtract { "ami_ucp_extract.py" }
    class AppleEfiIm4pSplit { "apple_efi_im4p.py" }
    class AppleEfiIdentify { "apple_efi_id.py" }
    class AppleEfiPkgExtract { "apple_efi_pkg.py" }
    class AppleEfiPbzxExtract { "apple_efi_pbzx.py" }
    class AwardBiosExtract { "award_bios_extract.py" }
    class DellPfsExtract { "dell_pfs_extract.py" }
    class FujitsuSfxExtract { "fujitsu_sfx_extract.py" }
    class FujitsuUpcExtract { "fujitsu_upc_extract.py" }
    class InsydeIfdExtract { "insyde_ifd_extract.py" }
    class PanasonicBiosExtract { "panasonic_bios_extract.py" }
    class PhoenixTdkExtract { "phoenix_tdk_extract.py" }
    class PortwellEfiExtract { "portwell_efi_extract.py" }
    class ToshibaComExtract { "toshiba_com_extract.py" }
    class VaioPackageExtract { "vaio_package_extract.py" }

    BIOSUtility <|-- AmiPfatExtract
    BIOSUtility <|-- AmiUcpExtract
    BIOSUtility <|-- AppleEfiIm4pSplit
    BIOSUtility <|-- AppleEfiIdentify
    BIOSUtility <|-- AppleEfiPkgExtract
    BIOSUtility <|-- AppleEfiPbzxExtract
    BIOSUtility <|-- AwardBiosExtract
    BIOSUtility <|-- DellPfsExtract
    BIOSUtility <|-- FujitsuSfxExtract
    BIOSUtility <|-- FujitsuUpcExtract
    BIOSUtility <|-- InsydeIfdExtract
    BIOSUtility <|-- PanasonicBiosExtract
    BIOSUtility <|-- PhoenixTdkExtract
    BIOSUtility <|-- PortwellEfiExtract
    BIOSUtility <|-- ToshibaComExtract
    BIOSUtility <|-- VaioPackageExtract
```

Sources: [README.md:220-238]()

---

## Nested Extraction

Several utilities detect embedded formats inside the payload they are processing and delegate to another utility class internally. This nesting is transparent to the caller.

| Outer Utility | Embedded Format | Delegates To |
|---|---|---|
| `DellPfsExtract` | PFAT blocks inside PFS entries | `AmiPfatExtract` |
| `AmiUcpExtract` | Nested PFAT image in UCP | `AmiPfatExtract` |
| `AmiUcpExtract` | Insyde SFX inside UCP | `InsydeIfdExtract` |
| `AmiUcpExtract` | Nested UCP inside UCP | `AmiUcpExtract` (recursive) |
| `PanasonicBiosExtract` | PFAT in RCDATA resource | `AmiPfatExtract` |
| `InsydeIfdExtract` | Extracted files that are Insyde images | `InsydeIfdExtract` (recursive) |

Sources: [README.md:259-280](), [README.md:383-401](), [README.md:457-476]()

---

## Common Infrastructure

All utility classes depend on a shared support package at `biosutilities/common/`. The four modules it provides are:

| Module | Key Exports | Purpose |
|---|---|---|
| `common/paths.py` | `safe_name()`, `safe_path()`, `make_dirs()`, `delete_dirs()`, `is_file_read()`, `runtime_root()` | Filesystem operations and safe path construction |
| `common/compression.py` | `szip_decompress()`, `efi_decompress()`, `is_szip_supported()`, `is_efi_compressed()` | 7-Zip and EFI decompression wrappers |
| `common/patterns.py` | `PAT_DELL_HDR`, `PAT_DELL_FTR`, `PAT_INSYDE_IFL`, `PAT_AWARD_LZH`, `PAT_MICROSOFT_MZ`, etc. | Pre-compiled regex constants for format detection |
| `common/externals.py` | `get_external_path()`, `szip_path()`, `tiano_path()`, `uefifind_path()`, `uefiextract_path()`, `comextract_path()`, `big_script_tool()` | Resolves paths to external executables via `PATH` or the `/external/` directory |

For a detailed description of each module see [Common Utilities](#3.2). For the external tool resolution mechanism see [External Dependencies](#3.3).

Sources: [README.md:44-83]()

---

## Operating System Compatibility

BIOSUtilities targets Python 3.10–3.13 and runs on Windows, Linux, and macOS. Per [README.md:87]():

> Unless explicitly noted, all utilities should work under Windows, Linux or macOS operating systems which have Python 3.10 - 3.13 support.

Some external tools (TianoCompress, ToshibaComExtractor) must be compiled from source on Linux and macOS since no pre-built binaries are available for those platforms.

Sources: [README.md:85-88]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page covers the prerequisites, installation steps, and a quick-start overview of the two ways to run BIOSUtilities. For detailed reference on every CLI flag, see [CLI Usage](#2.2). For code examples using BIOSUtilities as a Python library, see [Programmatic Usage](#2.3). For details on all external executable dependencies, see [External Dependencies](#3.3).

---

## Prerequisites

BIOSUtilities requires **Python 3.10 through 3.13**. No other Python version is supported.

[pyproject.toml:23-23]()

On Windows, install Python from the [official installer](https://www.python.org/downloads/) rather than the Microsoft Store. During installation, ensure that:
- **pip** and **py launcher** optional features are selected
- Files are associated with Python and the install location is added to `PATH`

---

## Installation

There are two ways to install and run BIOSUtilities. The choice affects which entry point and command you use.

**Diagram: Installation Paths to Entry Points**

```mermaid
flowchart TD
    A["Clone or download repository"]
    B["pip install biosutilities[pefile,lznt1]"]

    A -->|"run directly"| C["python main.py"]
    B -->|"installed entrypoint"| D["biosutilities CLI\n(biosutilities.__main__:main)"]
    B -->|"Python import"| E["from biosutilities.X import Y"]

    C -->|"calls"| F["biosutilities/__main__.py main()"]
    D -->|"calls"| F
    E -->|"instantiates"| G["BIOSUtility subclass"]
```

Sources: [README.md:92-163](), [pyproject.toml:53-54]()

---

### Option A — Clone and Run Directly

No pip install required. Dependencies must be installed manually.

```
git clone https://github.com/platomav/BIOSUtilities
cd BIOSUtilities
python -m pip install --upgrade -r requirements.txt
python main.py "/path/to/input/file.bin"
```

External executables (7-Zip, TianoCompress, etc.) must be on `PATH` or placed in a directory named `external/` at the project root, next to the `biosutilities/common/` directory.

Sources: [README.md:99-135](), [requirements.txt:1-2]()

---

### Option B — Install as a Package (Recommended)

```
python -m pip install --upgrade biosutilities[pefile,lznt1]
```

This installs the `biosutilities` CLI entrypoint and makes all utility classes importable. The two optional extras are:

| Extra    | PyPI Package        | Pinned Version | Used By                                              |
|----------|---------------------|----------------|------------------------------------------------------|
| `pefile` | `pefile`            | `2023.2.7`     | `PanasonicBiosExtract`, `PortwellEfiExtract`, `AmiUcpExtract`, `PhoenixTdkExtract` |
| `lznt1`  | `dissect.util`      | `3.20`         | `PanasonicBiosExtract`                               |

Install both extras to cover all utilities. You may omit an extra if you do not plan to use the utility that requires it.

Sources: [pyproject.toml:36-38](), [README.md:141-145](), [requirements.txt:1-2]()

---

## External Executables

Several utilities delegate to external binaries that must be available at runtime. Place these on your system `PATH` **or** in an `external/` folder at the project root.

| Executable              | Required By                                     | Notes                                          |
|-------------------------|-------------------------------------------------|------------------------------------------------|
| `7zzs` / `7zz` / `7z`  | `AwardBiosExtract`, `InsydeIfdExtract`, `DellPfsExtract`, `FujitsuSfxExtract`, `VaioPackageExtract`, `AppleEfiPkgExtract`, `AppleEfiPbzxExtract`, `PanasonicBiosExtract`, `AmiUcpExtract` | Platform-specific binary name |
| `UEFIFind`              | `AppleEfiIdentify`, `AppleEfiPkgExtract`        |                                                |
| `UEFIExtract`           | `AppleEfiIdentify`, `AppleEfiPkgExtract`        |                                                |
| `TianoCompress`         | `FujitsuUpcExtract`, `PortwellEfiExtract`, `AmiUcpExtract` | Must be compiled from source on Linux/macOS |
| `comextract`            | `ToshibaComExtract`                             | Must be compiled from source on Linux         |
| `big_script_tool.py`    | `AmiPfatExtract`, `DellPfsExtract` (optional)   | Decompiles Intel BIOS Guard Scripts            |

Sources: [README.md:43-83]()

**Diagram: External Tool Resolution in Code**

```mermaid
flowchart LR
    U["BIOSUtility subclass"]
    E["biosutilities/common/externals.py\nget_external_path()"]
    PATH["System PATH"]
    EXT["project /external/ directory\nruntime_root() + /external/"]

    U -->|"calls szip_path()\ntiano_path()\nuefifind_path() etc"| E
    E -->|"searches"| PATH
    E -->|"fallback searches"| EXT
```

Sources: [README.md:67-68]()

---

## Usage Overview

**Diagram: The Two Execution Flows**

```mermaid
flowchart TD
    subgraph flow1["Flow 1: Auto-detect (main / CLI)"]
        IN1["Input file path(s)"]
        MAIN["main.py or biosutilities CLI\nbiosutilities/__main__.py main()"]
        ALL["Try each BIOSUtility subclass\ncheck_format() → parse_format()"]
        IN1 --> MAIN --> ALL
    end

    subgraph flow2["Flow 2: Targeted (programmatic)"]
        IN2["input_object: str | bytes | bytearray"]
        INST["Instantiate specific subclass\ne.g. AmiPfatExtract(input_object=..., extract_path=...)"]
        CF["check_format() → bool"]
        PF["parse_format() → bool"]
        IN2 --> INST --> CF --> PF
    end
```

Sources: [README.md:91-174](), [pyproject.toml:53-54]()

---

### Flow 1: CLI (Auto-detect Mode)

Run `main.py` or the installed `biosutilities` command with one or more file paths. Each file is tested against all available utility classes in sequence.

```
python main.py "/path/to/input/file.bin" -o "/path/to/output/"
```

```
biosutilities "/path/to/input/file.bin" -o "/path/to/output/"
```

If no arguments are given, the script prompts for input and output paths interactively.

Available flags:

| Flag                        | Description                                 |
|-----------------------------|---------------------------------------------|
| `paths`                     | One or more input file or directory paths   |
| `-o`, `--output-dir`        | Destination directory for extracted files   |
| `-u`, `--utility`           | Target a specific utility class by name     |
| `-e`, `--auto-exit`         | Skip the pause on exit                      |
| `-h`, `--help`              | Show help and exit                          |

For full CLI documentation, see [CLI Usage](#2.2).

Sources: [README.md:106-135]()

---

### Flow 2: Programmatic (Library Import)

Import a specific utility class, instantiate it with `input_object` and `extract_path`, then call `check_format()` and `parse_format()`.

```python
from biosutilities.ami_pfat_extract import AmiPfatExtract

extractor = AmiPfatExtract(
    input_object='/path/to/input/file.bin',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

The `input_object` parameter accepts either a file path string or raw `bytes` / `bytearray`. The `extract_path` parameter is the output directory. An optional `padding` integer (default `0`) controls log indentation for nested calls.

For detailed examples covering multiple utilities, see [Programmatic Usage](#2.3). For the full constructor and method contract, see [BIOSUtility Base Class](#3.1).

Sources: [README.md:155-218]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



This page covers how to install BIOSUtilities and its dependencies: the Python package itself, optional Python extras, and the external executables required by specific utilities. For how to run the installed package from the command line, see [CLI Usage](#2.2). For how to use BIOSUtilities as a Python library inside your own code, see [Programmatic Usage](#2.3).

---

## Python Version Requirement

BIOSUtilities requires Python **3.10 through 3.13**. This is declared in [pyproject.toml:23]() as:

```
requires-python = ">= 3.10"
```

On Windows, install Python from the [official installer](https://www.python.org/downloads/) rather than the Microsoft Store. During installation, enable both the `pip` and `py launcher` optional features, and ensure Python is added to environment variables.

---

## Installing the Python Package

The recommended installation method is via `pip` from PyPI:

```bash
python -m pip install --upgrade biosutilities[pefile,lznt1]
```

This installs the `biosutilities` package and both optional Python dependency extras. Installing the package also registers the `biosutilities` command-line entry point, defined in [pyproject.toml:53-54]():

```
biosutilities = "biosutilities.__main__:main"
```

### Optional Extras

The package declares two optional extras in [pyproject.toml:36-39](). Neither is installed by default unless explicitly requested.

| Extra flag | Pinned package | Purpose |
|---|---|---|
| `pefile` | `pefile == 2023.2.7` | PE file parsing (used by `PanasonicBiosExtract`, `PortwellEfiExtract`, `AmiUcpExtract`, `PhoenixTdkExtract`) |
| `lznt1` | `dissect.util == 3.20` | LZNT1 decompression (used by `PanasonicBiosExtract`) |

You may install one or both:

```bash
# Both extras (recommended for full functionality)
python -m pip install biosutilities[pefile,lznt1]

# pefile only
python -m pip install biosutilities[pefile]

# lznt1 only
python -m pip install biosutilities[lznt1]

# No extras (core utilities only)
python -m pip install biosutilities
```

### Installing via requirements.txt

If you are working from a cloned copy of the repository rather than the PyPI package, you can install both Python packages directly using [requirements.txt:1-2]():

```bash
python -m pip install --upgrade -r requirements.txt
```

This installs `dissect.util==3.20` and `pefile==2023.2.7` without going through the package extras mechanism.

Sources: [pyproject.toml:36-39](), [requirements.txt:1-2](), [README.md:28-41]()

---

## Dependency Map

The following diagram maps each utility class to the Python packages it requires, showing which extras activate each dependency.

**Diagram: Python Package Dependencies by Utility**

```mermaid
graph TD
    subgraph extras["pip extras"]
        PF["[pefile]\npefile == 2023.2.7"]
        LZ["[lznt1]\ndissect.util == 3.20"]
    end

    subgraph utilities["BIOSUtility subclasses"]
        PAN["PanasonicBiosExtract"]
        PORT["PortwellEfiExtract"]
        UCP["AmiUcpExtract"]
        PHX["PhoenixTdkExtract"]
    end

    PF -->|"PE parsing"| PAN
    PF -->|"PE parsing"| PORT
    PF -->|"PE parsing"| UCP
    PF -->|"PE parsing"| PHX
    LZ -->|"LZNT1 decompress"| PAN
```

Sources: [README.md:471-493](), [pyproject.toml:36-39]()

---

## External Executables

Several utilities depend on external binary tools that are **not** installed by `pip`. These must be placed either on the system `PATH` or inside an `external/` directory at the root of the `biosutilities` package (i.e., alongside the `common/` subdirectory).

The path resolution logic for these tools is implemented in `biosutilities/common/externals.py`. The function `get_external_path()` searches both locations.

### Required External Tools

| Executable | Source | Used By |
|---|---|---|
| `7zzs` / `7zz` / `7z` / `7z.exe` | 7-Zip | `AwardBiosExtract`, `InsydeIfdExtract`, `DellPfsExtract`, `FujitsuSfxExtract`, `VaioPackageExtract`, `AppleEfiPbzxExtract`, `AppleEfiPkgExtract`, `PanasonicBiosExtract` |
| `UEFIFind` / `UEFIFind.exe` | UEFITool releases | `AppleEfiIdentify`, `AppleEfiPkgExtract` |
| `UEFIExtract` / `UEFIExtract.exe` | UEFITool releases | `AppleEfiIdentify`, `AppleEfiPkgExtract` |
| `TianoCompress` / `TianoCompress.exe` | EDK2 BaseTools | `AmiUcpExtract`, `FujitsuUpcExtract`, `PortwellEfiExtract` |
| `comextract` / `comextract.exe` | ToshibaComExtractor | `ToshibaComExtract` |
| `big_script_tool.py` | BGScriptTool (optional) | `AmiPfatExtract`, `AmiUcpExtract`, `DellPfsExtract` |

> **Note:** On Linux and macOS, both `TianoCompress` and `comextract` must be compiled from source. No pre-built binaries are distributed for these platforms.

> **Note:** On Windows, `.PY` may need to be added to the `PATHEXT` environment variable for `big_script_tool.py` to be found on `PATH`.

Sources: [README.md:43-83]()

---

## External Tool Placement

**Diagram: External Tool Resolution by** `get_external_path()`

```mermaid
flowchart TD
    CALL["get_external_path(exec_name)"]
    PATH["System PATH\n(OS environment variable)"]
    EXTDIR["biosutilities/external/\n(project-local directory)"]
    FOUND["Resolved executable path"]
    NOTFOUND["Tool unavailable\n(feature disabled or error raised)"]

    CALL --> PATH
    CALL --> EXTDIR
    PATH -->|"found"| FOUND
    EXTDIR -->|"found"| FOUND
    PATH -->|"not found"| NOTFOUND
    EXTDIR -->|"not found"| NOTFOUND
```

To use the `external/` directory approach, create it at the root of the cloned repository and copy the executables into it. Example layout:

```
biosutilities/
├── common/
├── external/          <-- create this directory
│   ├── 7zzs
│   ├── UEFIFind
│   ├── UEFIExtract
│   ├── TianoCompress
│   ├── comextract
│   └── big_script_tool.py
├── ami_pfat_extract.py
└── ...
```

Sources: [README.md:67-68](), [README.md:43-83]()

---

## Setting Up PATH by OS

If you prefer `PATH`-based tool discovery instead of the `external/` directory, add each executable to your system path:

| OS | Method |
|---|---|
| **Linux** | `sudo install "/path/to/executable" /usr/local/bin` |
| **Windows** | Add the containing directory to `Path` under User or System environment variables |
| **macOS** | Update `~/.zshrc` or `~/.bash_profile` with the directory added to `$PATH` |

Sources: [README.md:47-67]()

---

## Development Dependencies

If you are contributing to the project, install the development tools from [requirements-dev.txt:1-2]():

```bash
python -m pip install -r requirements-dev.txt
```

| Package | Pinned Version | Purpose |
|---|---|---|
| `mypy` | `1.16.1` | Static type checking |
| `pylint` | `3.3.7` | Linting |

These are not required for end-user installation or runtime use. For more on build configuration and tooling, see [Project Configuration](#5).

Sources: [requirements-dev.txt:1-2]()

---

# Page: CLI Usage

# CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page documents the command-line interface for BIOSUtilities: the available flags, both entry points (`main.py` and the installed `biosutilities` command), and concrete invocation examples. For information on importing and calling utilities from Python code, see [Programmatic Usage](#2.3). For installation instructions, see [Installation](#2.1).

---

## Entry Points

There are two CLI entry points, both of which resolve to the same underlying `main()` function in [biosutilities/__main__.py]().

| Entry Point | How to Invoke | When to Use |
|---|---|---|
| `main.py` | `python main.py [args]` | Cloned repository; also supports drag-and-drop on Windows |
| `biosutilities` | `biosutilities [args]` | Package installed via `pip` |

Both entry points call `biosutilities.__main__.main`. The `main.py` script at the project root simply imports and calls that function [main.py:1-12]().

The `biosutilities` command is registered as a console script in [pyproject.toml:53-54]():

```
[project.scripts]
biosutilities = "biosutilities.__main__:main"
```

**Execution Flow Diagram**

```mermaid
flowchart TD
    A["python main.py [paths] [flags]"] --> C["biosutilities.__main__.main()"]
    B["biosutilities [paths] [flags]"] --> C
    C --> D{"-u flag provided?"}
    D -- "Yes" --> E["Instantiate named\nBIOSUtility subclass only"]
    D -- "No" --> F["Try all BIOSUtility\nsubclasses in sequence"]
    E --> G["check_format() -> parse_format()"]
    F --> G
```

Sources: [main.py:1-12](), [pyproject.toml:53-54](), [README.md:98-153]()

---

## CLI Arguments

```
usage: main.py [-h] [-e] [-o OUTPUT_DIR] [-u UTILITY] [paths ...]
```

| Argument | Short Form | Type | Required | Description |
|---|---|---|---|---|
| `paths` | — | positional (multiple) | No | One or more input file or directory paths to process |
| `--help` | `-h` | flag | No | Show help message and exit |
| `--auto-exit` | `-e` | flag | No | Exit without pausing after processing completes |
| `--output-dir OUTPUT_DIR` | `-o OUTPUT_DIR` | string | No | Directory where extracted output will be written |
| `--utility UTILITY` | `-u UTILITY` | string | No | Name of a specific `BIOSUtility` subclass to use |

Sources: [README.md:108-119]()

---

## Operating Modes

### Auto-Detect Mode

When no `-u` flag is given, the dispatcher tries every available `BIOSUtility` subclass against each input in sequence. This is the default behavior and requires no knowledge of the input format.

```
python main.py "/path/to/input/file.bin" --output-dir "/path/to/output/folder"
```

```
biosutilities "/path/to/input/file.bin" -o "/path/to/output/folder/"
```

### Targeted Utility Mode

Pass `-u` with the exact class name of the desired utility. This skips format detection for all other utilities and is faster when the format is already known.

```
python main.py "/path/to/input/file.bin" -e -o "/path/to/output/folder" -u AmiUcpExtract
```

```
biosutilities "/path/to/input/file.bin" -o "/path/to/output/folder/" -u PhoenixTdkExtract -e
```

The string passed to `-u` must match a `BIOSUtility` subclass name exactly (case-sensitive). See the [Utility Class Name Reference](#utility-class-name-reference) table below.

### Interactive Mode

If no `paths` are provided at all, the CLI prompts the user to enter paths interactively:

```
Enter input file or directory path: "C:\P5405CSA.303"

Enter output directory path: "C:\P5405CSA.303_output"
```

If no output path is provided in interactive mode, the utility falls back to the parent directory of the first input file, or the runtime execution directory if that is unavailable.

Sources: [README.md:98-135]()

---

## The `--auto-exit` Flag

By default, the CLI pauses before exiting (useful for drag-and-drop usage on Windows, where the terminal window would otherwise close immediately). Passing `-e` / `--auto-exit` suppresses this pause, which is appropriate for scripted or automated use.

Sources: [README.md:108-119]()

---

## Output Directory Behavior

| Condition | Output Location |
|---|---|
| `-o PATH` provided | Files extracted to `PATH` |
| No `-o` flag, path provided as positional | Parent directory of the first input file |
| No `-o` flag, no positional path (interactive, no output given) | Runtime execution directory |

Sources: [README.md:129-135]()

---

## Utility Class Name Reference

The value passed to `-u` must be one of the following class names.

**Argument-to-Class Mapping Diagram**

```mermaid
flowchart LR
    CLI["\"-u UTILITY\" flag value"] --> DISPATCH["main() dispatcher"]
    DISPATCH --> C1["AmiPfatExtract"]
    DISPATCH --> C2["AmiUcpExtract"]
    DISPATCH --> C3["AppleEfiIm4pSplit"]
    DISPATCH --> C4["AppleEfiIdentify"]
    DISPATCH --> C5["AppleEfiPkgExtract"]
    DISPATCH --> C6["AppleEfiPbzxExtract"]
    DISPATCH --> C7["AwardBiosExtract"]
    DISPATCH --> C8["DellPfsExtract"]
    DISPATCH --> C9["FujitsuSfxExtract"]
    DISPATCH --> C10["FujitsuUpcExtract"]
    DISPATCH --> C11["InsydeIfdExtract"]
    DISPATCH --> C12["PanasonicBiosExtract"]
    DISPATCH --> C13["PhoenixTdkExtract"]
    DISPATCH --> C14["PortwellEfiExtract"]
    DISPATCH --> C15["ToshibaComExtract"]
    DISPATCH --> C16["VaioPackageExtract"]
```

| `-u` Value | Vendor / Format Handled |
|---|---|
| `AmiPfatExtract` | AMI BIOS Guard (PFAT) images |
| `AmiUcpExtract` | AMI UCP Update executables |
| `AppleEfiIm4pSplit` | Apple IM4P multi-EFI files |
| `AppleEfiIdentify` | Apple EFI image identification |
| `AppleEfiPkgExtract` | Apple EFI PKG firmware packages |
| `AppleEfiPbzxExtract` | Apple EFI PBZX compressed images |
| `AwardBiosExtract` | Award BIOS images (LZH modules) |
| `DellPfsExtract` | Dell PFS Update images and ThinOS PKG |
| `FujitsuSfxExtract` | Fujitsu SFX BIOS packages |
| `FujitsuUpcExtract` | Fujitsu UPC EFI-compressed images |
| `InsydeIfdExtract` | Insyde iFlash / iFdPacker images |
| `PanasonicBiosExtract` | Panasonic BIOS Package executables |
| `PhoenixTdkExtract` | Phoenix TDK Packer executables |
| `PortwellEfiExtract` | Portwell UEFI Unpacker EFI executables |
| `ToshibaComExtract` | Toshiba BIOS COM images |
| `VaioPackageExtract` | VAIO Packaging Manager executables |

Sources: [README.md:239-548]()

---

## Quick Reference Examples

```bash
# Auto-detect, specify output directory
python main.py "/path/to/file.bin" -o "/path/to/output/"

# Auto-detect, auto-exit (no pause on finish)
python main.py "/path/to/file.bin" -o "/path/to/output/" -e

# Target a specific utility
python main.py "/path/to/file.bin" -o "/path/to/output/" -u DellPfsExtract

# Multiple input files, auto-detect
python main.py "/path/to/file1.bin" "/path/to/file2.bin" -o "/path/to/output/"

# Installed package entrypoint, targeted utility, auto-exit
biosutilities "/path/to/file.bin" -o "/path/to/output/" -u AmiUcpExtract -e

# Show help
biosutilities --help
```

Sources: [README.md:121-153]()

---

# Page: Programmatic Usage

# Programmatic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [biosutilities/__init__.py](biosutilities/__init__.py)

</details>



This page covers how to use BIOSUtilities as a Python library: importing individual utility classes, constructing instances, and invoking the two public methods. It does not cover the CLI (`main.py` or `biosutilities` entrypoint) — for that, see [CLI Usage](#2.2). For installation prerequisites and optional extras, see [Installation](#2.1).

---

## Overview

Every extraction utility in BIOSUtilities is a subclass of `BIOSUtility` and exposes an identical interface: a constructor that accepts an input and an output path, plus two methods — `check_format()` and `parse_format()`. This makes it straightforward to embed any utility in your own Python code.

**Import pattern:**

```python
from biosutilities.<module_name> import <ClassName>
```

**Instantiate and run:**

```python
instance = ClassName(input_object=..., extract_path=...)
if instance.check_format():
    instance.parse_format()
```

Sources: [README.md:155-174]()

---

## Constructor Arguments

All `BIOSUtility` subclasses share the same constructor signature. The two required arguments must be supplied for `check_format()` and `parse_format()` to yield meaningful results. If omitted, placeholder defaults are used, which allows accessing class constants and auxiliary methods but prevents actual format detection or extraction.

| Argument | Type | Default | Required | Description |
|---|---|---|---|---|
| `input_object` | `str \| bytes \| bytearray` | `b''` | Yes | Path to input file (as `str`) or raw file data (as `bytes`/`bytearray`) |
| `extract_path` | `str` | `runtime_root()` | Yes | Directory path where extracted output will be written |
| `padding` | `int` | `0` | No | Indentation level used in log output; useful when a utility calls another recursively |

Sources: [README.md:178-198]()

---

## Public Methods

**Diagram: Programmatic call flow**

```mermaid
sequenceDiagram
    participant "Caller Code" as caller
    participant "BIOSUtility subclass" as util
    participant "Filesystem" as fs

    caller->>util: "__init__(input_object, extract_path)"
    caller->>util: "check_format() -> bool"
    util-->>caller: "True if input matches format"
    caller->>util: "parse_format() -> bool"
    util->>fs: "writes extracted components to extract_path"
    util-->>caller: "True if extraction succeeded"
```

Sources: [README.md:202-218]()

### `check_format() -> bool`

Inspects `input_object` to determine whether it matches the format the utility handles. Returns `True` if the format is recognized, `False` otherwise. This method does not write any output.

### `parse_format() -> bool`

Processes `input_object` and writes extracted components to `extract_path`. Returns `True` on success. Calling `parse_format()` before `check_format()` is technically allowed but not recommended — the format check acts as a guard.

---

## Module and Class Reference

**Diagram: Import paths mapped to class names**

```mermaid
flowchart LR
    subgraph modules["biosutilities package"]
        M1["ami_pfat_extract.py"]
        M2["ami_ucp_extract.py"]
        M3["apple_efi_im4p.py"]
        M4["apple_efi_id.py"]
        M5["apple_efi_pkg.py"]
        M6["apple_efi_pbzx.py"]
        M7["award_bios_extract.py"]
        M8["dell_pfs_extract.py"]
        M9["fujitsu_sfx_extract.py"]
        M10["fujitsu_upc_extract.py"]
        M11["insyde_ifd_extract.py"]
        M12["panasonic_bios_extract.py"]
        M13["phoenix_tdk_extract.py"]
        M14["portwell_efi_extract.py"]
        M15["toshiba_com_extract.py"]
        M16["vaio_pkg_extract.py"]
    end

    subgraph classes["Utility Classes"]
        C1["AmiPfatExtract"]
        C2["AmiUcpExtract"]
        C3["AppleEfiIm4pSplit"]
        C4["AppleEfiIdentify"]
        C5["AppleEfiPkgExtract"]
        C6["AppleEfiPbzxExtract"]
        C7["AwardBiosExtract"]
        C8["DellPfsExtract"]
        C9["FujitsuSfxExtract"]
        C10["FujitsuUpcExtract"]
        C11["InsydeIfdExtract"]
        C12["PanasonicBiosExtract"]
        C13["PhoenixTdkExtract"]
        C14["PortwellEfiExtract"]
        C15["ToshibaComExtract"]
        C16["VaioPackageExtract"]
    end

    M1 --> C1
    M2 --> C2
    M3 --> C3
    M4 --> C4
    M5 --> C5
    M6 --> C6
    M7 --> C7
    M8 --> C8
    M9 --> C9
    M10 --> C10
    M11 --> C11
    M12 --> C12
    M13 --> C13
    M14 --> C14
    M15 --> C15
    M16 --> C16
```

Sources: [README.md:239-548]()

The full table of classes, their modules, and what each handles:

| Class | Module | Handles |
|---|---|---|
| `AmiPfatExtract` | `ami_pfat_extract` | AMI BIOS Guard / PFAT images |
| `AmiUcpExtract` | `ami_ucp_extract` | AMI UCP update executables |
| `AppleEfiIm4pSplit` | `apple_efi_im4p` | Apple IM4P multi-EFI files |
| `AppleEfiIdentify` | `apple_efi_id` | Apple EFI image identification |
| `AppleEfiPkgExtract` | `apple_efi_pkg` | Apple EFI PKG archives |
| `AppleEfiPbzxExtract` | `apple_efi_pbzx` | Apple PBZX compressed images |
| `AwardBiosExtract` | `award_bios_extract` | Award BIOS LZH modules |
| `DellPfsExtract` | `dell_pfs_extract` | Dell PFS and ThinOS PKG |
| `FujitsuSfxExtract` | `fujitsu_sfx_extract` | Fujitsu SFX BIOS packages |
| `FujitsuUpcExtract` | `fujitsu_upc_extract` | Fujitsu UPC EFI images |
| `InsydeIfdExtract` | `insyde_ifd_extract` | Insyde iFlash and iFdPacker |
| `PanasonicBiosExtract` | `panasonic_bios_extract` | Panasonic PE BIOS packages |
| `PhoenixTdkExtract` | `phoenix_tdk_extract` | Phoenix TDK Packer executables |
| `PortwellEfiExtract` | `portwell_efi_extract` | Portwell EFI update executables |
| `ToshibaComExtract` | `toshiba_com_extract` | Toshiba BIOS COM images |
| `VaioPackageExtract` | `vaio_pkg_extract` | VAIO Packaging Manager archives |

---

## Class-Specific Constructor Arguments

Most utilities use only the three base arguments. A few subclasses add their own keyword arguments:

| Class | Extra Argument | Type | Default | Effect |
|---|---|---|---|---|
| `DellPfsExtract` | `advanced` | `bool` | `False` | Extract signatures and metadata sections in addition to firmware |
| `DellPfsExtract` | `structure` | `bool` | `False` | Print PFS structure information during parsing |
| `AmiUcpExtract` | `checksum` | `bool` | `False` | Verify AMI UCP checksums (slower) |
| `AppleEfiIdentify` | `silent` | `bool` | `False` | Suppress structure display output |

Sources: [README.md:269-319]()

### Post-Execution Attributes on `AppleEfiIdentify`

After a successful `parse_format()` call, `AppleEfiIdentify` exposes additional public attributes:

| Attribute | Type | Content |
|---|---|---|
| `efi_file_name` | `str` | Suggested filename derived from Intel `IBIOSI` data |
| `intel_bios_info` | `dict[str, str]` | Fields from the Intel `IBIOSI` structure |
| `apple_rom_version` | `dict[str, str]` | Fields from the Apple ROM Version structure |

Sources: [README.md:311-320]()

---

## Examples

### Example 1: `AmiPfatExtract` with a file path

Pass a string path directly as `input_object`. The utility opens and reads the file internally.

```python
from biosutilities.ami_pfat_extract import AmiPfatExtract

extractor = AmiPfatExtract(
    input_object='/path/to/firmware.bin',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

Sources: [README.md:155-162]()

---

### Example 2: `DellPfsExtract` with raw bytes

Read the file yourself and pass the bytes as `input_object`. This is useful when you have already loaded data into memory, or when the data comes from a non-file source (e.g. a network buffer or an embedded resource).

```python
from biosutilities.dell_pfs_extract import DellPfsExtract

with open('/path/to/firmware.bin', 'rb') as f:
    pfs_data = f.read()

extractor = DellPfsExtract(
    input_object=pfs_data,
    extract_path='/path/to/output/',
    padding=8
)

if extractor.check_format():
    extractor.parse_format()
```

Sources: [README.md:164-174]()

---

### Example 3: `DellPfsExtract` with extra flags

```python
from biosutilities.dell_pfs_extract import DellPfsExtract

extractor = DellPfsExtract(
    input_object='/path/to/firmware.bin',
    extract_path='/path/to/output/',
    advanced=True,
    structure=True
)

if extractor.check_format():
    extractor.parse_format()
```

Sources: [README.md:394-401]()

---

### Example 4: Reading attributes from `AppleEfiIdentify`

```python
from biosutilities.apple_efi_id import AppleEfiIdentify

identifier = AppleEfiIdentify(
    input_object='/path/to/apple_efi.bin',
    extract_path='/path/to/output/'
)

if identifier.check_format() and identifier.parse_format():
    print(identifier.efi_file_name)
    print(identifier.intel_bios_info)
    print(identifier.apple_rom_version)
```

Sources: [README.md:311-320]()

---

## Input Type Decision

**Diagram: Choosing `input_object` type**

```mermaid
flowchart TD
    Q1{"Do you have a file path?"}
    Q2{"Is the data already in memory?"}
    S1["Pass str path as input_object\nUtility reads file internally"]
    S2["Pass bytes or bytearray as input_object\nUtility uses data directly"]

    Q1 -->|"Yes"| S1
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| S2
```

The `input_object` parameter accepts three types. When a `str` is provided, the utility resolves it as a filesystem path. When `bytes` or `bytearray` is provided, the data is used directly without any filesystem access.

Sources: [README.md:182-184]()

---

## Checking Format Without Extracting

`check_format()` is independent of `parse_format()`. You can call it alone to probe whether a file matches a format without performing extraction or writing any output:

```python
from biosutilities.phoenix_tdk_extract import PhoenixTdkExtract

probe = PhoenixTdkExtract(
    input_object='/path/to/unknown.bin',
    extract_path='/tmp/unused/'
)

if probe.check_format():
    print("Recognized as Phoenix TDK Packer format")
else:
    print("Not a Phoenix TDK image")
```

This pattern is also how `biosutilities/__main__.py` implements auto-detect mode: it instantiates each available utility in turn and calls `check_format()` on it until one returns `True`.

Sources: [README.md:92-96]()

---

## Notes on Default Values

If `input_object` or `extract_path` are left at their defaults (`b''` and `runtime_root()` respectively), `check_format()` will return `False` and `parse_format()` will return `False` without performing any work. This is a deliberate design choice so that a utility instance can be created solely to access its class-level constants or auxiliary methods. For details on the full `BIOSUtility` contract, see [BIOSUtility Base Class](#3.1).

Sources: [README.md:196-198]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page describes the structural design of BIOSUtilities: how utility classes are organized, how execution flows through the system, and how shared infrastructure is arranged. It serves as the parent for three detail pages:

- For the `BIOSUtility` base class contract, constructor parameters, and what subclasses must implement, see [BIOSUtility Base Class](#3.1).
- For the `biosutilities/common/` support modules (paths, compression, patterns, externals), see [Common Utilities](#3.2).
- For external executable and Python package dependencies, see [External Dependencies](#3.3).

---

## Design Principles

BIOSUtilities is structured around three ideas:

1. **Uniform interface** — every firmware utility exposes exactly two public methods (`check_format()` and `parse_format()`) via inheritance from a single base class.
2. **Two execution flows** — users can invoke utilities through a CLI dispatcher or import them directly as library classes.
3. **Shared infrastructure** — file I/O, compression, pattern matching, and external tool resolution are handled by a common support package, not duplicated per utility.

---

## Package Layout

```
biosutilities/
├── __init__.py
├── __main__.py          ← CLI entry point (biosutilities command)
├── common/
│   ├── compression.py   ← 7-Zip and EFI decompression wrappers
│   ├── externals.py     ← external tool path resolution
│   ├── paths.py         ← filesystem helpers
│   └── patterns.py      ← compiled regex constants
├── ami_pfat_extract.py
├── ami_ucp_extract.py
├── apple_efi_id.py
├── apple_efi_im4p.py
├── apple_efi_pbzx.py
├── apple_efi_pkg.py
├── award_bios_extract.py
├── dell_pfs_extract.py
├── fujitsu_sfx_extract.py
├── fujitsu_upc_extract.py
├── insyde_ifd_extract.py
├── panasonic_bios_extract.py
├── phoenix_tdk_extract.py
├── portwell_efi_extract.py
├── toshiba_com_extract.py
└── vaio_pkg_extract.py
main.py                  ← standalone drag-and-drop / CLI script
```

Sources: [README.md:1-100](), [biosutilities/common/compression.py](), [biosutilities/common/externals.py](), [biosutilities/common/paths.py](), [biosutilities/common/patterns.py]()

---

## Inheritance Model

Every extraction utility is a subclass of `BIOSUtility`. The base class defines a uniform constructor and two abstract-equivalent public methods. Subclasses implement the detection and extraction logic; they do not define their own argument parsers or I/O loops.

**BIOSUtility class hierarchy**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object : "str | bytes | bytearray"
        +extract_path : str
        +padding : int
        +check_format() bool
        +parse_format() bool
    }

    class AmiPfatExtract { }
    class AmiUcpExtract { }
    class AppleEfiIm4pSplit { }
    class AppleEfiIdentify { }
    class AppleEfiPkgExtract { }
    class AppleEfiPbzxExtract { }
    class AwardBiosExtract { }
    class DellPfsExtract {
        +advanced : bool
        +structure : bool
    }
    class FujitsuSfxExtract { }
    class FujitsuUpcExtract { }
    class InsydeIfdExtract { }
    class PanasonicBiosExtract { }
    class PhoenixTdkExtract { }
    class PortwellEfiExtract { }
    class ToshibaComExtract { }
    class VaioPackageExtract { }

    BIOSUtility <|-- AmiPfatExtract
    BIOSUtility <|-- AmiUcpExtract
    BIOSUtility <|-- AppleEfiIm4pSplit
    BIOSUtility <|-- AppleEfiIdentify
    BIOSUtility <|-- AppleEfiPkgExtract
    BIOSUtility <|-- AppleEfiPbzxExtract
    BIOSUtility <|-- AwardBiosExtract
    BIOSUtility <|-- DellPfsExtract
    BIOSUtility <|-- FujitsuSfxExtract
    BIOSUtility <|-- FujitsuUpcExtract
    BIOSUtility <|-- InsydeIfdExtract
    BIOSUtility <|-- PanasonicBiosExtract
    BIOSUtility <|-- PhoenixTdkExtract
    BIOSUtility <|-- PortwellEfiExtract
    BIOSUtility <|-- ToshibaComExtract
    BIOSUtility <|-- VaioPackageExtract
```

Sources: [README.md:139-198]()

The two public methods follow a consistent contract across all subclasses:

| Method | Return | Meaning |
|---|---|---|
| `check_format()` | `bool` | Returns `True` if `input_object` matches the format this utility handles |
| `parse_format()` | `bool` | Returns `True` if extraction completed without fatal errors |

`check_format()` is always safe to call without side effects. `parse_format()` writes files to `extract_path`.

---

## Execution Flows

There are two independent ways to drive any utility.

**Entry points and dispatch**

```mermaid
flowchart TD
    U(["User"])

    subgraph entry["Entry Points"]
        MP["main.py"]
        PKG["biosutilities\n(__main__.py)"]
        LIB["Python import"]
    end

    subgraph dispatcher["biosutilities/__main__.main()"]
        AUTO["Auto-detect mode\ntry all utility classes in sequence"]
        TARGETED["Targeted mode\n-u UtilityClassName"]
    end

    subgraph inst["BIOSUtility subclass instance"]
        CHK["check_format()"]
        PRS["parse_format()"]
    end

    U -->|"python main.py [paths] [flags]"| MP
    U -->|"biosutilities [paths] [flags]"| PKG
    U -->|"from biosutilities.X import Y"| LIB

    MP --> dispatcher
    PKG --> dispatcher
    dispatcher --> AUTO
    dispatcher --> TARGETED
    AUTO --> inst
    TARGETED --> inst

    LIB -->|"direct instantiation"| inst
    CHK --> PRS
```

Sources: [README.md:91-174](), [biosutilities/__main__.py](), [main.py]()

### Main / CLI Flow

Both `main.py` and the installed `biosutilities` command funnel into `biosutilities/__main__.main()`. This function:

1. Accepts one or more file/directory paths plus optional flags.
2. Either tries every known utility class against each input file (auto-detect), or targets a single class by name (`-u UtilityClassName`).
3. For each input, instantiates the utility with `input_object` set to the file path and calls `check_format()` followed by `parse_format()`.

CLI flags accepted by both entry points:

| Flag | Description |
|---|---|
| `paths` | One or more input file or directory paths |
| `-o / --output-dir` | Destination directory for extracted output |
| `-u / --utility` | Target a specific utility class by name |
| `-e / --auto-exit` | Do not pause on exit (useful in scripts) |

### Programmatic / Library Flow

Individual utility classes can be imported and used directly without any CLI layer:

```python
from biosutilities.ami_pfat_extract import AmiPfatExtract

extractor = AmiPfatExtract(
    input_object='/path/to/file.bin',
    extract_path='/path/to/output/'
)
supported = extractor.check_format()
extracted = extractor.parse_format()
```

`input_object` accepts a file path string, a `bytes` object, or a `bytearray`. This means utilities can be embedded in pipelines that pass data in memory without writing temporary files.

Sources: [README.md:139-218]()

---

## Common Infrastructure

All utility subclasses rely on the `biosutilities/common/` package. No utility reimplements these concerns independently.

**Common module responsibilities**

```mermaid
graph TD
    subgraph common["biosutilities/common/"]
        PAT["patterns.py\nCompiled regex constants\nPAT_DELL_HDR, PAT_DELL_FTR\nPAT_INSYDE_IFL, PAT_INSYDE_SFX\nPAT_AWARD_LZH, PAT_MICROSOFT_MZ\nPAT_MICROSOFT_CAB"]

        PTH["paths.py\nsafe_name(), safe_path()\nmake_dirs(), delete_dirs()\ndelete_file(), copy_file()\nis_file_read()\nproject_root(), runtime_root()"]

        CMP["compression.py\nszip_decompress()\nis_szip_supported()\nefi_decompress()\nis_efi_compressed()"]

        EXT["externals.py\nget_external_path()\nszip_path()\ntiano_path()\nuefifind_path()\nuefiextract_path()\ncomextract_path()\nbig_script_tool()"]
    end

    EXT -->|"resolves tool paths for"| CMP
    PTH -->|"used by"| CMP
    PAT -->|"imported by"| U["All BIOSUtility subclasses"]
    PTH -->|"imported by"| U
    CMP -->|"imported by"| U
    EXT -->|"imported by"| U
```

Sources: [biosutilities/common/patterns.py](), [biosutilities/common/paths.py](), [biosutilities/common/compression.py](), [biosutilities/common/externals.py]()

| Module | Key exports | Purpose |
|---|---|---|
| `patterns.py` | `PAT_DELL_HDR`, `PAT_AWARD_LZH`, `PAT_MICROSOFT_MZ`, etc. | Pre-compiled `re.Pattern` objects used in `check_format()` implementations |
| `paths.py` | `safe_name()`, `safe_path()`, `make_dirs()`, `runtime_root()` | Filesystem operations with path-traversal protection |
| `compression.py` | `szip_decompress()`, `efi_decompress()`, `is_szip_supported()` | Wrappers around 7-Zip and TianoCompress external tools |
| `externals.py` | `get_external_path()`, `szip_path()`, `tiano_path()`, `uefifind_path()` | Resolves external tool locations from `PATH` or the project `/external/` directory |

`get_external_path()` in `externals.py` implements the two-step search: `PATH` environment variable first, then the `external/` directory adjacent to the `biosutilities/` package. This is the mechanism that lets users place executables in the project folder instead of modifying system paths.

---

## Inter-Utility Delegation

Some utilities detect embedded formats and delegate to other utility classes rather than implementing redundant parsing. This is done by directly instantiating the target utility class from within a parent utility's `parse_format()` method.

**Nesting relationships between utility classes**

```mermaid
flowchart LR
    DellPfsExtract -->|"PFAT-protected blocks"| AmiPfatExtract
    AmiUcpExtract -->|"embedded PFAT image"| AmiPfatExtract
    AmiUcpExtract -->|"embedded Insyde SFX"| InsydeIfdExtract
    AmiUcpExtract -->|"nested UCP structure"| AmiUcpExtract
    PanasonicBiosExtract -->|"RCDATA PFAT payload"| AmiPfatExtract
    InsydeIfdExtract -->|"iFdPacker extracted files"| InsydeIfdExtract
```

Sources: [biosutilities/dell_pfs_extract.py](), [biosutilities/ami_ucp_extract.py](), [biosutilities/panasonic_bios_extract.py](), [biosutilities/insyde_ifd_extract.py](), [README.md:248-268]()

The nesting is always driven by the parent's `parse_format()` — it constructs the child utility with appropriate `input_object` and `extract_path` values and calls `check_format()` then `parse_format()` on it. This reuses the same contract at every level.

---

## Summary

| Layer | Location | Role |
|---|---|---|
| Entry point (CLI) | `main.py`, `biosutilities/__main__.py` | Argument parsing, input enumeration, utility dispatch |
| Base class | `biosutilities/biosutility.py` (or equivalent base) | Defines `check_format()` / `parse_format()` contract |
| Utility subclasses | `biosutilities/*.py` | Format-specific detection and extraction logic |
| Common infrastructure | `biosutilities/common/` | Filesystem ops, compression, regex patterns, external tool resolution |
| External tools | `PATH` or `biosutilities/external/` | 7-Zip, TianoCompress, UEFIFind, UEFIExtract, comextract, big_script_tool.py |

---

# Page: BIOSUtility Base Class

# BIOSUtility Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/__init__.py](biosutilities/__init__.py)

</details>



This page documents the `BIOSUtility` abstract base class: its constructor, instance attributes, the two-method public contract, and what every concrete subclass must implement. For information about running utilities from the command line, see [CLI Usage](#2.2). For importing and calling utilities programmatically, see [Programmatic Usage](#2.3). For a survey of all concrete subclasses and the formats they handle, see [Extraction Utilities](#4).

---

## Purpose

`BIOSUtility` is the single shared template that every extraction utility in the project inherits from. It defines the interface through which both the CLI dispatcher and calling Python code interact with any utility, regardless of the firmware format being handled. The class enforces a strict two-method contract — `check_format()` and `parse_format()` — that all subclasses must implement.

---

## Class Location and Inheritance

The class hierarchy is flat: every concrete utility is a direct subclass of `BIOSUtility`. There are no intermediate abstract layers.

**BIOSUtility inheritance diagram**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object: "str | bytes | bytearray"
        +extract_path: str
        +padding: int
        +check_format() bool
        +parse_format() bool
    }

    class AmiPfatExtract["AmiPfatExtract\nami_pfat_extract.py"]
    class AmiUcpExtract["AmiUcpExtract\nami_ucp_extract.py"]
    class AppleEfiIm4pSplit["AppleEfiIm4pSplit\napple_efi_im4p.py"]
    class AppleEfiIdentify["AppleEfiIdentify\napple_efi_id.py"]
    class AppleEfiPkgExtract["AppleEfiPkgExtract\napple_efi_pkg.py"]
    class AppleEfiPbzxExtract["AppleEfiPbzxExtract\napple_efi_pbzx.py"]
    class AwardBiosExtract["AwardBiosExtract\naward_bios_extract.py"]
    class DellPfsExtract["DellPfsExtract\ndell_pfs_extract.py"]
    class FujitsuSfxExtract["FujitsuSfxExtract\nfujitsu_sfx_extract.py"]
    class FujitsuUpcExtract["FujitsuUpcExtract\nfujitsu_upc_extract.py"]
    class InsydeIfdExtract["InsydeIfdExtract\ninsyde_ifd_extract.py"]
    class PanasonicBiosExtract["PanasonicBiosExtract\npanasonic_bios_extract.py"]
    class PhoenixTdkExtract["PhoenixTdkExtract\nphoenix_tdk_extract.py"]
    class PortwellEfiExtract["PortwellEfiExtract\nportwell_efi_extract.py"]
    class ToshibaComExtract["ToshibaComExtract\ntoshiba_com_extract.py"]
    class VaioPackageExtract["VaioPackageExtract\nvaio_pkg_extract.py"]

    BIOSUtility <|-- AmiPfatExtract
    BIOSUtility <|-- AmiUcpExtract
    BIOSUtility <|-- AppleEfiIm4pSplit
    BIOSUtility <|-- AppleEfiIdentify
    BIOSUtility <|-- AppleEfiPkgExtract
    BIOSUtility <|-- AppleEfiPbzxExtract
    BIOSUtility <|-- AwardBiosExtract
    BIOSUtility <|-- DellPfsExtract
    BIOSUtility <|-- FujitsuSfxExtract
    BIOSUtility <|-- FujitsuUpcExtract
    BIOSUtility <|-- InsydeIfdExtract
    BIOSUtility <|-- PanasonicBiosExtract
    BIOSUtility <|-- PhoenixTdkExtract
    BIOSUtility <|-- PortwellEfiExtract
    BIOSUtility <|-- ToshibaComExtract
    BIOSUtility <|-- VaioPackageExtract
```

Sources: [README.md:139-174]()

---

## Constructor Parameters

Every `BIOSUtility` subclass is instantiated with the following parameters. Parameters are keyword arguments with default values that act as safe placeholders, allowing a utility instance to be created and used to access public class constants or auxiliary methods even without real input.

| Parameter | Type | Default | Required | Description |
|---|---|---|---|---|
| `input_object` | `str \| bytes \| bytearray` | `b''` | Yes | Path to the input file (as a `str`) or in-memory binary content (as `bytes` or `bytearray`) |
| `extract_path` | `str` | `runtime_root()` | Yes | Directory where extracted files will be written |
| `padding` | `int` | `0` | No | Indentation level for nested log output; used when a utility is invoked by another utility |

When placeholder defaults are used (i.e., the required arguments are omitted), `check_format()` and `parse_format()` will not yield meaningful results. The defaults exist solely to allow access to class-level constants and auxiliary public methods.

Sources: [README.md:177-198]()

### `input_object`: Path or Buffer

`input_object` accepts either a filesystem path or raw binary data. This dual-mode design means callers do not need to pre-read files:

```
# Path-based
AmiPfatExtract(input_object='/path/to/file.bin', extract_path='/output/')

# Buffer-based (caller reads the file)
with open('/path/to/file.bin', 'rb') as f:
    data = f.read()
DellPfsExtract(input_object=data, extract_path='/output/', padding=8)
```

Sources: [README.md:155-174]()

### `padding`: Nesting Depth

`padding` is an integer counter that tracks recursion depth when utilities delegate to other utilities internally. For example, when `DellPfsExtract` calls `AmiPfatExtract` internally to handle PFAT blocks embedded in a PFS image, it passes an incremented `padding` value. This value controls the indentation of log messages printed during extraction, making nested output visually distinguishable.

**How `padding` flows through nested utility calls**

```mermaid
flowchart TD
    A["DellPfsExtract\npadding=0"]
    B["AmiPfatExtract\npadding=1"]
    C["AmiUcpExtract\npadding=0"]
    D["AmiPfatExtract\npadding=1"]
    E["AmiUcpExtract\npadding=1"]
    F["InsydeIfdExtract\npadding=1"]

    A -->|"PFAT blocks found\npadding+1"| B
    C -->|"PFAT image found\npadding+1"| D
    C -->|"Nested UCP found\npadding+1"| E
    C -->|"Insyde SFX found\npadding+1"| F
```

Sources: [README.md:155-174]()

---

## Public Method Contract

Every subclass must implement exactly two public methods. The base class defines these as the sole interface for all callers — whether the CLI dispatcher or external Python code.

### `check_format() -> bool`

Inspects `input_object` and returns `True` if the data matches the format the utility handles, `False` otherwise. This method must not perform any extraction or write any files; it is a read-only probe.

The CLI dispatcher calls `check_format()` before `parse_format()`. If `check_format()` returns `False`, `parse_format()` is not called.

```
is_supported: bool = utility_instance.check_format()
```

### `parse_format() -> bool`

Processes `input_object` as the utility's supported format and writes extracted components to `extract_path`. Returns `True` if extraction was successful, `False` otherwise.

```
is_extracted: bool = utility_instance.parse_format()
```

**Interaction between `check_format` and `parse_format`**

```mermaid
sequenceDiagram
    participant Caller
    participant Instance as "BIOSUtility subclass instance"
    participant FS as "Filesystem (extract_path)"

    Caller->>Instance: "check_format()"
    Instance-->>Caller: "True / False"
    alt "True"
        Caller->>Instance: "parse_format()"
        Instance->>FS: "write extracted files"
        Instance-->>Caller: "True / False"
    end
```

Sources: [README.md:202-218]()

---

## Subclass Requirements

A class is a valid `BIOSUtility` subclass if it satisfies the following:

| Requirement | Details |
|---|---|
| Inherits from `BIOSUtility` | Direct inheritance; no intermediate classes |
| Implements `check_format()` | Must return `bool`; must not write files |
| Implements `parse_format()` | Must return `bool`; writes to `extract_path` |
| Accepts base constructor parameters | `input_object`, `extract_path`, `padding` |
| May add extra constructor parameters | Subclass-specific options are appended (e.g., `advanced`, `structure` on `DellPfsExtract`; `checksum` on `AmiUcpExtract`; `silent` on `AppleEfiIdentify`) |

### Subclasses with Extra Parameters

Some utilities extend the constructor with format-specific options:

| Subclass | Extra Parameter | Type | Purpose |
|---|---|---|---|
| `DellPfsExtract` | `advanced` | `bool` | Extract signatures and metadata |
| `DellPfsExtract` | `structure` | `bool` | Display PFS structure information |
| `AmiUcpExtract` | `checksum` | `bool` | Verify AMI UCP checksums (slow) |
| `AppleEfiIdentify` | `silent` | `bool` | Suppress structure display output |

Sources: [README.md:251-323]()

---

## Public Attributes Exposed After `parse_format()`

Most subclasses expose no additional public state. The exception is `AppleEfiIdentify`, which populates the following attributes after a successful `parse_format()` call:

| Attribute | Type | Description |
|---|---|---|
| `efi_file_name` | `str` | Suggested image filename based on Intel `IBIOSI` info |
| `intel_bios_info` | `dict[str, str]` | Contents of the Intel `IBIOSI` structure |
| `apple_rom_version` | `dict[str, str]` | Contents of the `Apple ROM Version` structure |

Sources: [README.md:314-321]()

---

## Relationship to the CLI Dispatcher

The main dispatcher in `biosutilities/__main__.py` interacts with all utilities exclusively through the `BIOSUtility` interface. It does not call any utility-specific methods. The dispatch loop:

1. Instantiates a subclass with `input_object` and `extract_path`
2. Calls `check_format()`; skips to the next utility on `False`
3. Calls `parse_format()` on `True`

This is why the two-method contract is sufficient for the CLI to work with all 16 utilities without any format-specific branching logic.

For details on how the dispatcher selects which utility to run, see [CLI Usage](#2.2) and [Architecture](#3).

Sources: [README.md:92-162]()

---

## Relationship to Common Infrastructure

`BIOSUtility` subclasses use shared modules from `biosutilities/common/` directly — the base class does not mediate access to them. The common modules provide:

- **`paths.py`** — `safe_name()`, `make_dirs()`, `delete_dirs()`, `is_file_read()`, `runtime_root()` (used as the default for `extract_path`)
- **`compression.py`** — `szip_decompress()`, `efi_decompress()`, and their availability checks
- **`patterns.py`** — compiled `re` pattern constants (e.g., `PAT_DELL_HDR`, `PAT_MICROSOFT_MZ`)
- **`externals.py`** — `get_external_path()` for locating external executables

For full documentation of these modules, see [Common Utilities](#3.2).

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [biosutilities/common/compression.py](biosutilities/common/compression.py)
- [biosutilities/common/externals.py](biosutilities/common/externals.py)
- [biosutilities/common/paths.py](biosutilities/common/paths.py)

</details>



The `biosutilities/common/` package provides shared infrastructure used by every extraction utility in the project. This page documents the four modules it contains: filesystem operations (`paths.py`), decompression wrappers (`compression.py`), compiled regex constants (`patterns.py`), and external tool resolution (`externals.py`).

This page covers internal support code only. For information about the external tools that `externals.py` resolves paths to, see [External Dependencies](#3.3). For the `BIOSUtility` base class that consumes these utilities, see [BIOSUtility Base Class](#3.1).

---

## Module Overview

**Module dependency diagram: `biosutilities/common/`**

```mermaid
graph TD
    EXT["externals.py"]
    CMP["compression.py"]
    PTH["paths.py"]
    PAT["patterns.py"]

    subgraph consumers["BIOSUtility subclasses"]
        UTILS["AmiPfatExtract, DellPfsExtract,\nInsydeIfdExtract, etc."]
    end

    PTH -->|"is_file_read, is_dir,\npath_size, is_empty_dir"| CMP
    EXT -->|"szip_path, tiano_path"| CMP
    PTH -->|"is_dir, is_file_read,\nproject_root"| EXT
    PAT --> UTILS
    PTH --> UTILS
    CMP --> UTILS
    EXT --> UTILS
```

Sources: [biosutilities/common/paths.py:1-20](), [biosutilities/common/compression.py:1-16](), [biosutilities/common/externals.py:1-21]()

---

## `paths.py` — Filesystem Operations

[biosutilities/common/paths.py]() provides path construction, validation, and filesystem manipulation functions used throughout the codebase. All path operations are designed to be cross-platform and to prevent directory traversal attacks.

### Path Safety

| Function | Signature | Purpose |
|---|---|---|
| `safe_name` | `(in_name: str) -> str` | Replaces illegal Windows path characters (`\/:"*?<>|`) with underscores using regex substitution. Also sanitizes via `repr()`. |
| `safe_path` | `(base_path: str, user_paths: str \| list \| tuple) -> str` | Constructs an absolute path and verifies it does not escape `base_path` via traversal. Raises `OSError` if the path cannot be made safe. |
| `is_safe_path` | `(base_path: str, target_path: str) -> bool` | Returns `True` if `target_path` shares `base_path` as its common ancestor. |

`safe_path` first attempts to build a path with `norm_path`. If that path fails the traversal check, it applies `safe_name` to the user-supplied portion and retries. If both attempts fail, it raises `OSError`. [biosutilities/common/paths.py:34-58]()

### Path Introspection

| Function | Returns | Purpose |
|---|---|---|
| `real_path(in_path)` | `str` | Absolute, symlink-resolved path via `os.path.realpath`. |
| `path_parent(in_path)` | `Path` | Absolute parent directory. |
| `path_name(in_path, limit)` | `str` | Final component with suffix. When `limit=True` on Windows, truncates to `MAX_WIN_COMP_LEN` (255) minus the extraction suffix length. |
| `path_stem(in_path)` | `str` | Final component without suffix. |
| `path_size(in_path)` | `int` | File size in bytes via `os.stat`. |
| `path_suffixes(in_path)` | `list[str]` | All file extensions, or `['']` if none. |
| `agnostic_path(in_path)` | `PurePath` | Normalizes backslashes to the OS separator, returning a `PurePath` usable on both Windows and POSIX. |

Sources: [biosutilities/common/paths.py:79-124]()

### Filesystem Mutation

| Function | Purpose |
|---|---|
| `make_dirs(in_path, parents, exist_ok, delete)` | Creates directory tree. When `delete=True`, removes the target first by calling `delete_dirs`. |
| `delete_dirs(in_path)` | Recursively removes a directory using `shutil.rmtree`, handling read-only files via `clear_readonly_callback`. |
| `delete_file(in_path)` | Removes a single file after clearing its read-only attribute. |
| `rename_file(in_path, in_dest)` | Renames or moves a file; handles read-only attributes on both source and destination. |
| `copy_file(in_path, out_path, metadata)` | Copies a file; uses `shutil.copy2` when `metadata=True` to preserve timestamps. |
| `clear_readonly(in_path)` | Sets `stat.S_IWRITE` on a path. |
| `clear_readonly_callback(in_func, in_path, _)` | `shutil.rmtree` error callback that clears read-only before retrying the failed function. |

Sources: [biosutilities/common/paths.py:126-187]()

### File/Directory Checks

| Function | Returns | Notes |
|---|---|---|
| `is_file(in_path, allow_broken_links)` | `bool` | True for regular files. When `allow_broken_links=True`, also matches broken symlinks. |
| `is_dir(in_path)` | `bool` | True if path is a directory. |
| `is_access(in_path, access_mode, follow_links)` | `bool` | Checks OS access permissions. |
| `is_file_read(in_path)` | `bool` | True only if `in_path` is a `str`, is a file, and is readable. Used as the primary guard before opening files. |
| `is_dir_read(in_path)` | `bool` | Same composite check for directories. |
| `is_empty_dir(in_path, follow_links)` | `bool` | Returns `True` if no files exist anywhere under the path. |
| `path_files(in_path, follow_links, root_only)` | `list[str]` | Walks a directory tree and returns all readable file paths. `root_only=True` limits to the immediate directory. |

Sources: [biosutilities/common/paths.py:208-258]()

### Extraction Path Helpers

Two functions define the naming convention for output directories:

- `extract_suffix() -> str` — Returns the string `'_extracted'`. [biosutilities/common/paths.py:260-263]()
- `extract_folder(in_path, suffix) -> str` — Appends the suffix to a base path, producing a name like `firmware_extracted`. [biosutilities/common/paths.py:266-269]()

### Root Discovery

| Function | Purpose |
|---|---|
| `project_root()` | Returns the absolute path to `biosutilities/` package root by resolving `__file__`. |
| `runtime_root()` | Returns `project_root()` in normal execution, or the directory containing the executable when running as a frozen (PyInstaller) binary (`sys.frozen`). |

Sources: [biosutilities/common/paths.py:272-287]()

---

## `compression.py` — Decompression Wrappers

[biosutilities/common/compression.py]() wraps two external tools—7-Zip and TianoCompress—with a consistent interface. It depends on `externals.py` for tool paths and `paths.py` for output validation.

### 7-Zip Integration

**7-Zip control flow**

```mermaid
flowchart TD
    A["szip_decompress(in_path, out_path, ...)"]
    B["szip_switches(in_switches)"]
    C["subprocess.run: 7zz x ... -o{out_path}"]
    D{"is_szip_successful\n(exit_code)"}
    E{"is_dir(out_path) and\nnot is_empty_dir(out_path)"}
    F["return True"]
    G["return False"]

    A --> B
    B --> C
    C --> D
    D -->|"exit code in [0, 1]"| E
    D -->|"other"| G
    E -->|"yes"| F
    E -->|"no"| G
```

Sources: [biosutilities/common/compression.py:27-81]()

#### Constants

| Constant | Value | Purpose |
|---|---|---|
| `SZIP_COMMON` | `['-aou', '-p', '-y', '-spd', '-spe', '-sccUTF-8', '-bso0', '-bse0', '-bsp0', '-ba', '-bd', '-bb0']` | Default 7-Zip switches applied to every invocation: auto-rename on collision, suppress prompts, disable wildcards, eliminate root duplication, suppress all output. |
| `SZIP_SUCCESS` | `[0, 1]` | Exit codes treated as success: `0` = OK, `1` = Warnings (e.g. missing files, non-fatal errors). |

Sources: [biosutilities/common/compression.py:20-24]()

#### Functions

| Function | Signature | Purpose |
|---|---|---|
| `szip_switches` | `(in_switches: list[str]) -> list[str]` | Merges caller-supplied switches with `SZIP_COMMON`, stripping any default switch whose prefix (`-p`, `-ao`, `-bs`, `-bb`, `-scc`) conflicts with a caller switch. Appends `--` to terminate flag parsing. |
| `is_szip_successful` | `(exit_code: int) -> bool` | Returns `True` if `exit_code` is in `SZIP_SUCCESS`. |
| `is_szip_supported` | `(in_path: str, args: list \| None) -> bool` | Runs `7zz t` (test) on the file and returns whether 7-Zip recognises the format. |
| `szip_decompress` | `(in_path, out_path, in_name, padding, args, check, silent) -> bool` | Runs `7zz x` to extract `in_path` into `out_path`. Returns `True` only when the output directory exists and is non-empty. |

When `check=False` (the default), `szip_decompress` ignores the 7-Zip exit code and relies solely on whether the output directory is non-empty. Set `check=True` to also require a successful exit code. [biosutilities/common/compression.py:63-81]()

### EFI / Tiano Decompression

EFI-compressed payloads use a fixed 8-byte header encoding the compressed and decompressed sizes.

```mermaid
flowchart TD
    A["is_efi_compressed(in_object, strict)"]
    B["efi_header_info(in_object)"]
    C{"size_compressed < size_decompressed"}
    D{"strict=True:\nsize_compressed + 8 == len(data)\nstrict=False:\nsize_compressed + 8 <= len(data)"}
    E["return True"]
    F["return False"]

    A --> B
    B --> C
    C -->|"yes"| D
    C -->|"no"| F
    D -->|"yes"| E
    D -->|"no"| F
```

Sources: [biosutilities/common/compression.py:84-110]()

| Function | Signature | Purpose |
|---|---|---|
| `efi_header_info` | `(in_object: str \| bytes \| bytearray) -> dict[str, int]` | Reads the 8-byte EFI header. Returns `{'size_compressed': int, 'size_decompressed': int}`. Bytes `0x0–0x3` = compressed size, `0x4–0x7` = decompressed size, both little-endian. |
| `is_efi_compressed` | `(in_object, strict: bool) -> bool` | Returns `True` when the header sizes are consistent with valid EFI compression. `strict=True` (default) requires the data to end exactly at the compressed payload boundary; `strict=False` allows trailing padding. |
| `efi_decompress` | `(in_path, out_path, padding, silent, comp_type) -> bool` | Runs `TianoCompress -d` to decompress. Verifies success by comparing the output file size against `size_decompressed` from the header. `comp_type` defaults to `'--uefi'`. |

Sources: [biosutilities/common/compression.py:84-128]()

---

## `patterns.py` — Compiled Regex Constants

`biosutilities/common/patterns.py` defines named, pre-compiled `re.Pattern` constants used as format detection signatures across multiple utilities. Because the patterns are compiled once at import time, there is no per-call compilation overhead.

The constants are used by utility `check_format()` implementations to quickly determine whether an input matches a known format before attempting full parsing.

| Constant | Used By |
|---|---|
| `PAT_DELL_HDR` | `DellPfsExtract` |
| `PAT_DELL_FTR` | `DellPfsExtract` |
| `PAT_DELL_PKG` | `DellPfsExtract` (ThinOS PKG detection) |
| `PAT_INSYDE_IFL` | `InsydeIfdExtract` (iFlash detection) |
| `PAT_INSYDE_SFX` | `InsydeIfdExtract` (iFdPacker detection) |
| `PAT_AWARD_LZH` | `AwardBiosExtract` |
| `PAT_MICROSOFT_MZ` | `PortwellEfiExtract`, others |
| `PAT_MICROSOFT_CAB` | `PanasonicBiosExtract` |

For detailed descriptions of each pattern and how individual utilities apply them, see the respective utility pages under [Extraction Utilities](#4).

---

## `externals.py` — External Tool Path Resolution

[biosutilities/common/externals.py]() provides a single lookup function and per-tool convenience wrappers. It resolves executable paths in two locations: the system `PATH` environment variable and the project's `external/` directory.

### Resolution Logic

**`get_external_path` lookup flow**

```mermaid
flowchart TD
    A["get_external_path(cmd)"]
    B["external_root = project_root() + '/external'"]
    C{"is_dir(external_root)"}
    D["external_path = external_root"]
    E["external_path = None (use PATH only)"]
    F["for command in cmd:"]
    G["shutil.which(command, path=external_path)"]
    H{"command_path found\nand is_file_read?"}
    I["return command_path"]
    J{"more commands?"}
    K["raise OSError"]

    A --> B
    B --> C
    C -->|"yes"| D
    C -->|"no"| E
    D --> F
    E --> F
    F --> G
    G --> H
    H -->|"yes"| I
    H -->|"no"| J
    J -->|"yes"| F
    J -->|"no"| K
```

Sources: [biosutilities/common/externals.py:23-36]()

`get_external_path` accepts a single command name or a list of candidate names (to handle platform or packaging variants). It passes `external_path` as the search scope to `shutil.which`, which searches that directory before falling back to nothing if `external_path` is `None`. The first readable match is returned; if no candidate is found, `OSError` is raised with a descriptive message.

### Per-Tool Wrappers

Each function below calls `get_external_path` with the appropriate candidate names for a specific external executable.

| Function | Candidate Names | Used By |
|---|---|---|
| `szip_path()` | `['7zzs', '7zz', '7z']` | `compression.szip_decompress`, `compression.is_szip_supported` |
| `tiano_path()` | `['TianoCompress', 'tianocompress']` | `compression.efi_decompress` |
| `uefifind_path()` | `['uefifind', 'UEFIFind']` | `AppleEfiIdentify` |
| `uefiextract_path()` | `['uefiextract', 'UEFIExtract']` | `AppleEfiPkgExtract` |
| `comextract_path()` | `['comextract', 'ComExtract']` | `ToshibaComExtract` |
| `big_script_tool()` | `'big_script_tool'` | `AmiPfatExtract` (optional) |

Sources: [biosutilities/common/externals.py:62-89]()

### `big_script_tool()` — Dynamic Module Loading

Unlike the other wrappers, `big_script_tool()` does not return a path string. It dynamically loads `big_script_tool.py` as a Python module using `importlib` and returns the `BigScript` class from it, or `None` if the file is not found. [biosutilities/common/externals.py:39-58]()

This allows `AmiPfatExtract` to treat the BIOS Guard script decompiler as a truly optional dependency: if `big_script_tool.py` is absent, the function returns `None` and the calling code skips script decompilation without error.

---

## Relationship Between Modules

**Call-graph: common modules to external tools**

```mermaid
graph LR
    subgraph "biosutilities/common/"
        PTH["paths.py\nproject_root()\nis_file_read()\nis_dir()"]
        EXT["externals.py\nget_external_path()\nszip_path()\ntiano_path()\ncomextract_path()\nuefifind_path()\nuefiextract_path()\nbig_script_tool()"]
        CMP["compression.py\nszip_decompress()\nis_szip_supported()\nefi_decompress()\nis_efi_compressed()\nefi_header_info()"]
    end

    subgraph "External Executables"
        SZIP["7zzs / 7zz / 7z"]
        TIANO["TianoCompress / tianocompress"]
        COMX["comextract / ComExtract"]
        UFIND["uefifind / UEFIFind"]
        UEXT["uefiextract / UEFIExtract"]
        BST["big_script_tool.py"]
    end

    PTH --> EXT
    EXT --> CMP
    CMP -->|"subprocess"| SZIP
    CMP -->|"subprocess"| TIANO
    EXT -->|"shutil.which"| COMX
    EXT -->|"shutil.which"| UFIND
    EXT -->|"shutil.which"| UEXT
    EXT -->|"importlib"| BST
```

Sources: [biosutilities/common/externals.py:23-89](), [biosutilities/common/compression.py:1-16](), [biosutilities/common/paths.py:272-287]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [biosutilities/common/compression.py](biosutilities/common/compression.py)
- [biosutilities/common/externals.py](biosutilities/common/externals.py)
- [biosutilities/common/paths.py](biosutilities/common/paths.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page documents the external dependencies that BIOSUtilities relies on: Python packages installable via pip, and external executables or scripts that must be present on the system. It covers how the codebase locates these tools at runtime and which utility classes require each one.

For details on how the common infrastructure modules use these tools (e.g., `szip_decompress`, `efi_decompress`), see [Common Utilities](#3.2). For installation steps, see [Installation](#2.1).

---

## Python Package Dependencies

Two optional Python packages extend the capabilities of specific utilities. Neither is required for the majority of utilities, but certain extraction flows will fail without them.

| Package | Pinned Version | pip extra key | Purpose |
|---|---|---|---|
| `pefile` | `2023.2.7` | `pefile` | PE executable parsing (imports, resources, sections) |
| `dissect.util` | `3.20` | `lznt1` | LZNT1 decompression of embedded firmware blobs |

These are declared as optional extras in [pyproject.toml:36-38]():

```
[project.optional-dependencies]
lznt1 = ["dissect.util == 3.20"]
pefile = ["pefile == 2023.2.7"]
```

They can be installed individually or together:

```bash
pip install biosutilities[pefile,lznt1]
```

or from [requirements.txt:1-2]() when working directly from the repository:

```bash
pip install -r requirements.txt
```

The versions are pinned — substituting other versions is not supported.

**Sources:** [pyproject.toml:36-38](), [requirements.txt:1-2](), [README.md:27-41]()

---

## External Executable Dependencies

Six external programs are invoked as subprocesses or dynamically imported. Five are binary executables; one is a Python script.

| Tool | Required By | Necessity | Platform Notes |
|---|---|---|---|
| 7-Zip | `AmiUcpExtract`, `AppleEfiPkgExtract`, `AppleEfiPbzxExtract`, `AwardBiosExtract`, `DellPfsExtract`, `FujitsuSfxExtract`, `InsydeIfdExtract`, `PanasonicBiosExtract`, `VaioPackageExtract` | Required | Binary name differs by OS (see below) |
| TianoCompress | `AmiUcpExtract`, `FujitsuUpcExtract`, `PortwellEfiExtract` | Required | Must be compiled from source on Linux/macOS |
| UEFIFind | `AppleEfiIdentify`, `AppleEfiPkgExtract` | Required | Pre-built binaries available for Windows/Linux/macOS |
| UEFIExtract | `AppleEfiIdentify`, `AppleEfiPkgExtract` | Required | Pre-built binaries available for Windows/Linux/macOS |
| ToshibaComExtractor (`comextract`) | `ToshibaComExtract` | Required | Must be compiled from source on Linux |
| `big_script_tool.py` | `AmiPfatExtract`, `AmiUcpExtract`, `DellPfsExtract` | Optional | Python script; decompiles Intel BIOS Guard scripts |

### Platform-Specific Executable Names

The `szip_path()` function in [biosutilities/common/externals.py:68-71]() searches for 7-Zip using the following candidate names in order: `7zzs`, `7zz`, `7z`. The first one found and readable is used.

| OS | 7-Zip binary name |
|---|---|
| Linux | `7zzs` or `7zz` |
| macOS | `7zz` |
| Windows | `7z` |

TianoCompress is searched as `TianoCompress` or `tianocompress` ([biosutilities/common/externals.py:73-77]()).  
ToshibaComExtractor is searched as `comextract` or `ComExtract` ([biosutilities/common/externals.py:62-65]()).  
UEFIFind is searched as `uefifind` or `UEFIFind` ([biosutilities/common/externals.py:79-83]()).  
UEFIExtract is searched as `uefiextract` or `UEFIExtract` ([biosutilities/common/externals.py:85-89]()).

**Sources:** [biosutilities/common/externals.py:62-89](), [README.md:69-83]()

---

## Dependency Resolution: `get_external_path()`

All tool lookups go through a single function, `get_external_path`, defined in [biosutilities/common/externals.py:23-36]().

**Resolution algorithm:**

1. Compute `external_root = project_root() / "external"` using `project_root()` from [biosutilities/common/paths.py:272-275]().
2. If `external_root` is a readable directory, restrict the `shutil.which()` search to that directory.
3. Otherwise, `shutil.which()` searches the system `PATH` environment variable.
4. For each candidate name in `cmd` (which may be a list), call `shutil.which(command, path=external_path)`.
5. Return the first result that is also a readable file (`is_file_read()`).
6. If no candidate resolves, raise `OSError`.

This means the `/external/` directory acts as a self-contained override: tools placed there take precedence over anything on `PATH`.

**`/external/` directory placement:**

Create a folder named `external` directly inside the `biosutilities/` package root (i.e., adjacent to the `common/` subdirectory) and place executables there.

**Diagram: `get_external_path()` Resolution Flow**

```mermaid
flowchart TD
    A["Caller invokes\nget_external_path(cmd)"]
    B["Compute external_root =\nproject_root() + /external"]
    C{"is_dir(external_root)?"}
    D["external_path = external_root"]
    E["external_path = None\n(use system PATH)"]
    F["For each name in cmd:\nshutil.which(name, path=external_path)"]
    G{"Result found and\nis_file_read()?"}
    H["Return resolved path"]
    I["OSError: requirement\ncould not be found"]

    A --> B
    B --> C
    C -->|"Yes"| D
    C -->|"No"| E
    D --> F
    E --> F
    F --> G
    G -->|"Yes"| H
    G -->|"No, all candidates exhausted"| I
```

**Sources:** [biosutilities/common/externals.py:23-36](), [biosutilities/common/paths.py:272-275]()

---

## Per-Tool Resolver Functions

Each external tool has a dedicated resolver function in `biosutilities/common/externals.py`. These are called by `compression.py` and the utility classes themselves.

**Diagram: Resolver Functions in `externals.py`**

```mermaid
graph LR
    subgraph externals["biosutilities/common/externals.py"]
        GEP["get_external_path(cmd)"]
        BST["big_script_tool()"]
        CX["comextract_path()"]
        SZ["szip_path()"]
        TC["tiano_path()"]
        UF["uefifind_path()"]
        UE["uefiextract_path()"]
    end

    subgraph binaries["External Tools"]
        SZIP["7-Zip\n(7zzs / 7zz / 7z)"]
        TIANO["TianoCompress"]
        UFIND["UEFIFind"]
        UEXT["UEFIExtract"]
        COMX["comextract"]
        BGST["big_script_tool.py\n(BigScript class)"]
    end

    BST --> GEP
    CX --> GEP
    SZ --> GEP
    TC --> GEP
    UF --> GEP
    UE --> GEP

    SZ -->|"resolves"| SZIP
    TC -->|"resolves"| TIANO
    UF -->|"resolves"| UFIND
    UE -->|"resolves"| UEXT
    CX -->|"resolves"| COMX
    BST -->|"dynamically imports BigScript from"| BGST
```

### Special Case: `big_script_tool()`

Unlike the binary tools, `big_script_tool` is a Python script. The `big_script_tool()` function in [biosutilities/common/externals.py:39-58]() does the following:

1. Calls `get_external_path(cmd='big_script_tool')` to locate `big_script_tool.py`.
2. Normalizes a `.PY` suffix to `.py` (Windows case-insensitive workaround).
3. Uses `importlib` (`spec_from_file_location`, `module_from_spec`) to dynamically load the module.
4. Returns the `BigScript` class from the loaded module, or `None` if the script is not found.

This means `big_script_tool.py` must be either on `PATH` (with `.PY` in `PATHEXT` on Windows) or placed in the `external/` directory.

**Sources:** [biosutilities/common/externals.py:39-58]()

---

## Utility–Dependency Matrix

The following table maps every utility class to its dependencies. "Required" means the utility will raise an error or silently fail without the tool. "Optional" means the utility will still extract firmware, but additional functionality (script decompilation) is skipped.

| Utility Class | `pefile` | `dissect.util` | 7-Zip | TianoCompress | UEFIFind | UEFIExtract | `comextract` | `big_script_tool` |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `AmiPfatExtract` | | | | | | | | Optional |
| `AmiUcpExtract` | Required | | Required | Required | | | | Optional |
| `AppleEfiIm4pSplit` | | | | | | | | |
| `AppleEfiIdentify` | | | | | Required | Required | | |
| `AppleEfiPkgExtract` | | | Required | | Required | Required | | |
| `AppleEfiPbzxExtract` | | | Required | | | | | |
| `AwardBiosExtract` | | | Required | | | | | |
| `DellPfsExtract` | | | Required | | | | | Optional |
| `FujitsuSfxExtract` | | | Required | | | | | |
| `FujitsuUpcExtract` | | | | Required | | | | |
| `InsydeIfdExtract` | | | Required | | | | | |
| `PanasonicBiosExtract` | Required | Required | Required | | | | | |
| `PhoenixTdkExtract` | Required | | | | | | | |
| `PortwellEfiExtract` | Required | | | Required | | | | |
| `ToshibaComExtract` | | | | | | | Required | |
| `VaioPackageExtract` | | | Required | | | | | |

**Diagram: Dependency Usage by Utility Class**

```mermaid
flowchart LR
    subgraph python["Python Packages"]
        PE["pefile == 2023.2.7"]
        DU["dissect.util == 3.20"]
    end

    subgraph executables["External Executables"]
        SZIP["7-Zip\nszip_path()"]
        TIANO["TianoCompress\ntiano_path()"]
        UFIND["UEFIFind\nuefifind_path()"]
        UEXT["UEFIExtract\nuefiextract_path()"]
        COMX["comextract\ncomextract_path()"]
        BGST["big_script_tool.py\nbig_script_tool()"]
    end

    AmiPfatExtract -->|"optional"| BGST
    AmiUcpExtract --> PE
    AmiUcpExtract --> SZIP
    AmiUcpExtract --> TIANO
    AmiUcpExtract -->|"optional"| BGST
    AppleEfiIdentify --> UFIND
    AppleEfiIdentify --> UEXT
    AppleEfiPkgExtract --> SZIP
    AppleEfiPkgExtract --> UFIND
    AppleEfiPkgExtract --> UEXT
    AppleEfiPbzxExtract --> SZIP
    AwardBiosExtract --> SZIP
    DellPfsExtract --> SZIP
    DellPfsExtract -->|"optional"| BGST
    FujitsuSfxExtract --> SZIP
    FujitsuUpcExtract --> TIANO
    InsydeIfdExtract --> SZIP
    PanasonicBiosExtract --> PE
    PanasonicBiosExtract --> DU
    PanasonicBiosExtract --> SZIP
    PhoenixTdkExtract --> PE
    PortwellEfiExtract --> PE
    PortwellEfiExtract --> TIANO
    ToshibaComExtract --> COMX
    VaioPackageExtract --> SZIP
```

**Sources:** [README.md:255-548](), [biosutilities/common/externals.py:62-89](), [biosutilities/common/compression.py:51-128]()

---

## How `compression.py` Uses the Resolvers

The `compression.py` module wraps subprocess calls to 7-Zip and TianoCompress. Utility classes call these wrappers rather than invoking `szip_path()` or `tiano_path()` directly.

| Function | Resolver called | What it does |
|---|---|---|
| `szip_decompress()` | `szip_path()` | Decompresses archives via `7z x` |
| `is_szip_supported()` | `szip_path()` | Tests archive readability via `7z t` |
| `efi_decompress()` | `tiano_path()` | Decompresses EFI/Tiano payloads via `TianoCompress -d` |
| `is_efi_compressed()` | _(no subprocess)_ | Validates EFI compression header in-process |

`szip_decompress` and `is_szip_supported` both build their command lines using `szip_switches()`, which merges caller-supplied switches with a fixed set of 7-Zip flags defined in `SZIP_COMMON` ([biosutilities/common/compression.py:19-21]()).

**Sources:** [biosutilities/common/compression.py:51-128](), [biosutilities/common/externals.py:68-77]()

---

# Page: Extraction Utilities

# Extraction Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page is an index of all `BIOSUtility` subclasses that perform format detection and extraction. It describes what format each class handles, what external dependencies each requires, and how some utilities delegate to other utilities internally (nested extraction). For details on the base class contract (`check_format`, `parse_format`, constructor parameters), see [BIOSUtility Base Class](#3.1). For the shared infrastructure these utilities rely on, see [Common Utilities](#3.2) and [External Dependencies](#3.3).

---

## Utility Index

Each utility is a subclass of `BIOSUtility` defined in its own module under `biosutilities/`. The table below maps each class to its module, target format, and required dependencies.

| Class | Module | Vendor / Format | Required Extras |
|---|---|---|---|
| `AmiPfatExtract` | `ami_pfat_extract.py` | AMI BIOS Guard (PFAT) images | `big_script_tool.py` (optional) |
| `AmiUcpExtract` | `ami_ucp_extract.py` | AMI UCP Update executables | 7-Zip, TianoCompress, `big_script_tool.py` (optional) |
| `AppleEfiIm4pSplit` | `apple_efi_im4p_split.py` | Apple IM4P multi-EFI files | — |
| `AppleEfiIdentify` | `apple_efi_identify.py` | Apple EFI image identification | UEFIFind, UEFIExtract |
| `AppleEfiPkgExtract` | `apple_efi_pkg_extract.py` | Apple EFI PKG packages | 7-Zip, UEFIFind, UEFIExtract |
| `AppleEfiPbzxExtract` | `apple_efi_pbzx_extract.py` | Apple PBZX compressed images | 7-Zip |
| `AwardBiosExtract` | `award_bios_extract.py` | Award BIOS LZH modules | 7-Zip |
| `DellPfsExtract` | `dell_pfs_extract.py` | Dell PFS update images, ThinOS PKG | `big_script_tool.py` (optional) |
| `FujitsuSfxExtract` | `fujitsu_sfx_extract.py` | Fujitsu SFX BIOS packages | 7-Zip |
| `FujitsuUpcExtract` | `fujitsu_upc_extract.py` | Fujitsu UPC EFI images | TianoCompress |
| `InsydeIfdExtract` | `insyde_ifd_extract.py` | Insyde iFlash / iFdPacker | 7-Zip |
| `PanasonicBiosExtract` | `panasonic_bios_extract.py` | Panasonic BIOS Package executables | 7-Zip, `pefile`, `dissect.util` |
| `PhoenixTdkExtract` | `phoenix_tdk_extract.py` | Phoenix TDK Packer executables | `pefile` |
| `PortwellEfiExtract` | `portwell_efi_extract.py` | Portwell EFI update executables | `pefile`, TianoCompress |
| `ToshibaComExtract` | `toshiba_com_extract.py` | Toshiba BIOS COM images | ToshibaComExtractor (`comextract`) |
| `VaioPackageExtract` | `vaio_pkg_extract.py` | VAIO Packaging Manager archives | 7-Zip |

Sources: [README.md:220-548]()

---

## Class-to-Module Map

**Diagram: Utility classes and their source modules**

```mermaid
graph LR
    subgraph "AMI"
        AmiPfatExtract["AmiPfatExtract\nami_pfat_extract.py"]
        AmiUcpExtract["AmiUcpExtract\nami_ucp_extract.py"]
    end
    subgraph "Apple"
        AppleEfiIm4pSplit["AppleEfiIm4pSplit\napple_efi_im4p_split.py"]
        AppleEfiIdentify["AppleEfiIdentify\napple_efi_identify.py"]
        AppleEfiPkgExtract["AppleEfiPkgExtract\napple_efi_pkg_extract.py"]
        AppleEfiPbzxExtract["AppleEfiPbzxExtract\napple_efi_pbzx_extract.py"]
    end
    subgraph "Other Vendors"
        AwardBiosExtract["AwardBiosExtract\naward_bios_extract.py"]
        DellPfsExtract["DellPfsExtract\ndell_pfs_extract.py"]
        FujitsuSfxExtract["FujitsuSfxExtract\nfujitsu_sfx_extract.py"]
        FujitsuUpcExtract["FujitsuUpcExtract\nfujitsu_upc_extract.py"]
        InsydeIfdExtract["InsydeIfdExtract\ninsyde_ifd_extract.py"]
        PanasonicBiosExtract["PanasonicBiosExtract\npanasonic_bios_extract.py"]
        PhoenixTdkExtract["PhoenixTdkExtract\nphoenix_tdk_extract.py"]
        PortwellEfiExtract["PortwellEfiExtract\nportwell_efi_extract.py"]
        ToshibaComExtract["ToshibaComExtract\ntoshiba_com_extract.py"]
        VaioPackageExtract["VaioPackageExtract\nvaio_pkg_extract.py"]
    end
    subgraph "Base"
        BIOSUtility["BIOSUtility\nbiosutility.py"]
    end
    BIOSUtility --> AmiPfatExtract
    BIOSUtility --> AmiUcpExtract
    BIOSUtility --> AppleEfiIm4pSplit
    BIOSUtility --> AppleEfiIdentify
    BIOSUtility --> AppleEfiPkgExtract
    BIOSUtility --> AppleEfiPbzxExtract
    BIOSUtility --> AwardBiosExtract
    BIOSUtility --> DellPfsExtract
    BIOSUtility --> FujitsuSfxExtract
    BIOSUtility --> FujitsuUpcExtract
    BIOSUtility --> InsydeIfdExtract
    BIOSUtility --> PanasonicBiosExtract
    BIOSUtility --> PhoenixTdkExtract
    BIOSUtility --> PortwellEfiExtract
    BIOSUtility --> ToshibaComExtract
    BIOSUtility --> VaioPackageExtract
```

Sources: [README.md:220-548]()

---

## Additional Constructor Arguments

Most utilities accept only the three base arguments (`input_object`, `extract_path`, `padding`). A few expose extra flags that affect extraction behavior:

| Class | Extra Argument | Type | Purpose |
|---|---|---|---|
| `AmiUcpExtract` | `checksum` | `bool` | Verify AMI UCP checksums (slow) |
| `AppleEfiIdentify` | `silent` | `bool` | Suppress structure display |
| `DellPfsExtract` | `advanced` | `bool` | Extract signatures and metadata |
| `DellPfsExtract` | `structure` | `bool` | Show PFS structure information |

`AppleEfiIdentify` also populates public attributes after `parse_format()` completes: `efi_file_name` (`str`), `intel_bios_info` (`dict[str, str]`), and `apple_rom_version` (`dict[str, str]`).

Sources: [README.md:251-321]()

---

## Nested Extraction Pattern

Several utilities detect embedded sub-formats during extraction and instantiate other utility classes internally to process them. This allows recursive handling of layered firmware packaging without any action from the caller.

**Diagram: Inter-utility delegation relationships**

```mermaid
flowchart TD
    DellPfsExtract["DellPfsExtract\ndell_pfs_extract.py"]
    AmiUcpExtract["AmiUcpExtract\nami_ucp_extract.py"]
    InsydeIfdExtract["InsydeIfdExtract\ninsyde_ifd_extract.py"]
    PanasonicBiosExtract["PanasonicBiosExtract\npanasonic_bios_extract.py"]
    AmiPfatExtract["AmiPfatExtract\nami_pfat_extract.py"]

    DellPfsExtract -->|"PFS entry contains PFAT blocks\n_parse_pfat_pfs()"| AmiPfatExtract
    AmiUcpExtract -->|"UAF tag contains PFAT image"| AmiPfatExtract
    AmiUcpExtract -->|"UAF tag contains Insyde SFX"| InsydeIfdExtract
    AmiUcpExtract -->|"UAF tag contains nested UCP"| AmiUcpExtract
    PanasonicBiosExtract -->|"RCDATA resource contains PFAT\nafter LZNT1 decompress"| AmiPfatExtract
    InsydeIfdExtract -->|"iFdPacker extracted files\nmay be Insyde images"| InsydeIfdExtract
```

Key points about this pattern:

- **`AmiPfatExtract`** is the most-reused delegate. It is invoked by `DellPfsExtract`, `AmiUcpExtract`, and `PanasonicBiosExtract` whenever a PFAT block is encountered during their own parsing.
- **`AmiUcpExtract`** calls itself recursively when a UAF module contains a nested UCP structure.
- **`InsydeIfdExtract`** calls itself recursively when files decompressed from an iFdPacker archive are themselves valid Insyde images.
- The caller passes the intermediate extracted data as `input_object` (bytes) to the delegated utility, keeping all interactions within the standard `check_format()` / `parse_format()` interface.

Sources: [README.md:247-268](), [README.md:446-476]()

---

## Format Detection Summary

Each utility's `check_format()` method looks for a format-specific signature. The table below summarizes the primary detection mechanism used by each class.

| Class | Primary Detection Mechanism |
|---|---|
| `AmiPfatExtract` | AMI PFAT header magic / revision byte |
| `AmiUcpExtract` | UAF container header tag |
| `AppleEfiIm4pSplit` | IM4P ASN.1 structure tag |
| `AppleEfiIdentify` | `PAT_MICROSOFT_MZ` + UEFIFind IBIOSI pattern |
| `AppleEfiPkgExtract` | PKG / `.tar` archive structure |
| `AppleEfiPbzxExtract` | PBZX magic bytes |
| `AwardBiosExtract` | `PAT_AWARD_LZH` regex pattern |
| `DellPfsExtract` | `PAT_DELL_HDR` / `PAT_DELL_PKG` regex patterns |
| `FujitsuSfxExtract` | CAB-based SFX signature |
| `FujitsuUpcExtract` | EFI compression header / `.UPC` extension |
| `InsydeIfdExtract` | `PAT_INSYDE_IFL` / `PAT_INSYDE_SFX` regex patterns |
| `PanasonicBiosExtract` | PE description string (`UNPACK UTILITY` / `BIOS UPDATE`) |
| `PhoenixTdkExtract` | TDK Packer executable signature + base offset |
| `PortwellEfiExtract` | `PAT_MICROSOFT_MZ` + `PAT_PORTWELL_EFI` pattern |
| `ToshibaComExtract` | Toshiba COM image byte pattern |
| `VaioPackageExtract` | VAIO Packaging Manager header / magic |

Pattern constants (`PAT_DELL_HDR`, `PAT_AWARD_LZH`, etc.) are defined in `biosutilities/common/patterns.py` and imported by the utilities that use them. See [Common Utilities](#3.2) for the full list.

Sources: [README.md:220-548]()

---

## Detail Pages

Each utility or utility group has a dedicated sub-page with full structural documentation:

| Page | Utilities Covered |
|---|---|
| [AMI Utilities](#4.1) | `AmiPfatExtract`, `AmiUcpExtract` |
| [Apple EFI Utilities](#4.2) | `AppleEfiIm4pSplit`, `AppleEfiIdentify`, `AppleEfiPkgExtract`, `AppleEfiPbzxExtract` |
| [Award BIOS Extractor](#4.3) | `AwardBiosExtract` |
| [Dell PFS Extractor](#4.4) | `DellPfsExtract` |
| [Fujitsu Utilities](#4.5) | `FujitsuSfxExtract`, `FujitsuUpcExtract` |
| [Insyde iFlash/iFdPacker Extractor](#4.6) | `InsydeIfdExtract` |
| [Panasonic BIOS Extractor](#4.7) | `PanasonicBiosExtract` |
| [Phoenix TDK Extractor](#4.8) | `PhoenixTdkExtract` |
| [Portwell EFI Extractor](#4.9) | `PortwellEfiExtract` |
| [Toshiba COM Extractor](#4.10) | `ToshibaComExtract` |
| [VAIO Package Extractor](#4.11) | `VaioPackageExtract` |

---

# Page: AMI Utilities

# AMI Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/ami_ucp_extract.py](biosutilities/ami_ucp_extract.py)
- [biosutilities/common/patterns.py](biosutilities/common/patterns.py)
- [biosutilities/dell_pfs_extract.py](biosutilities/dell_pfs_extract.py)
- [biosutilities/portwell_efi_extract.py](biosutilities/portwell_efi_extract.py)

</details>



This page covers the two AMI-specific extraction utilities in BIOSUtilities: `AmiPfatExtract`, which handles AMI BIOS Guard (PFAT) firmware images, and `AmiUcpExtract`, which handles AMI UCP update executables. Both are subclasses of `BIOSUtility` (see page [3.1](#3.1)) and follow the standard `check_format()` / `parse_format()` contract. For information about the base class and general execution flow, see page [3](#3). For details on how other utilities delegate to `AmiPfatExtract`, see page [4](#4).

---

## AMI BIOS Guard Extractor (`AmiPfatExtract`)

**Source file:** `biosutilities/ami_pfat_extract.py`

### Purpose

`AmiPfatExtract` parses AMI BIOS Guard images, also known as PFAT (Platform Firmware Armoring Technology) images. It extracts individual SPI/BIOS/UEFI firmware components and optionally decompiles Intel BIOS Guard Scripts using the external `big_script_tool.py` utility. It handles all PFAT revisions, including images with Index Information tables and nested AMI PFAT structures.

### Format Detection

Detection is performed via the compiled pattern `PAT_AMI_PFAT` defined in `biosutilities/common/patterns.py`:

| Constant | Pattern | Location |
|---|---|---|
| `PAT_AMI_PFAT` | `_AMIPFAT.AMI_BIOS_GUARD_FLASH_CONFIGURATIONS` | [biosutilities/common/patterns.py:12-15]() |

`check_format()` searches `input_buffer` for this signature. It uniquely identifies AMI PFAT containers regardless of surrounding file format.

### Key Structures

`AmiPfatExtract` defines several `ctypes.LittleEndianStructure` classes to parse the binary layout of PFAT images. One of these, `IntelBiosGuardHeader`, is also imported and used by `DellPfsExtract` to detect PFAT payloads inside Dell PFS entries.

**Diagram: AmiPfatExtract — Structures and Their Relationships**

```mermaid
classDiagram
    class AmiPfatExtract {
        +check_format() bool
        +parse_format() bool
        -PAT_AMI_PFAT
    }

    class IntelBiosGuardHeader {
        +get_platform_id()
        +DataSize: UINT32
        +ScriptSize: UINT16
        +struct_print()
    }

    class AmiPfatHeader {
        +PlatformSize: UINT32
        +BlockCount: UINT32
        +struct_print()
    }

    AmiPfatExtract --> AmiPfatHeader : "parses main header"
    AmiPfatExtract --> IntelBiosGuardHeader : "parses each block header"
```

Sources: [biosutilities/ami_pfat_extract.py](), [biosutilities/dell_pfs_extract.py:30](), [biosutilities/common/patterns.py:12-15]()

### Extraction Output

| Output File | Description |
|---|---|
| `<index> -- <name>` | Each individual firmware component |
| `00 -- ALL` | All components merged into a single binary |
| `<n+1> -- OOB` | Any trailing OEM data found after the final PFAT block |

Note from the README: AMI PFAT does not always encode an explicit component order. The merged `ALL` file may not represent a valid flashable SPI image; its usefulness is left to the end user.

Nested PFAT structures within any component data are detected and extracted recursively during the same `parse_format()` call.

### Requirements

| Dependency | Role | Required |
|---|---|---|
| `big_script_tool.py` | Decompiles Intel BIOS Guard Scripts | Optional |

Sources: [README.md:239-257]()

---

## AMI UCP Update Extractor (`AmiUcpExtract`)

**Source file:** `biosutilities/ami_ucp_extract.py`

### Purpose

`AmiUcpExtract` parses AMI UCP (Utility Configuration Program) update executables. These are self-contained packages that contain multiple tagged firmware modules (BIOS, EC, ME, utilities, etc.) in a structured binary layout. The extractor enumerates all modules, names them using a built-in tag dictionary or embedded `@NAL` name list, decompresses EFI/Tiano-compressed payloads, and delegates to other extractors when it detects nested formats.

### Constructor

```python
AmiUcpExtract(
    input_object: str | bytes | bytearray = b'',
    extract_path: str = '',
    padding: int = 0,
    checksum: bool = False   # additional argument: verify UCP checksums (slow)
)
```

The `checksum` flag is unique to this utility. When `True`, each module's 16-bit checksum is validated via `_chk16_validate()`.

Sources: [biosutilities/ami_ucp_extract.py:258-262]()

### Format Detection

| Constant | Pattern | Meaning |
|---|---|---|
| `PAT_AMI_UCP` | `@(UAF\|HPU).{12}@` | Matches the `@UAF` or `@HPU` root module tag followed by additional module data |

`check_format()` calls `_get_ami_ucp()`, which iterates all `PAT_AMI_UCP` matches in the input buffer. For each candidate, it parses a `UafHeader` and validates:

1. Buffer is larger than `UAF_HDR_LEN`
2. `ModuleSize >= 0x400`
3. Buffer length matches declared `ModuleSize`
4. 16-bit checksum of the full buffer is zero

The largest valid match is returned as the canonical UCP buffer.

Sources: [biosutilities/ami_ucp_extract.py:264-267](), [biosutilities/ami_ucp_extract.py:325-360](), [biosutilities/common/patterns.py:17-20]()

### Binary Structures

**Diagram: AmiUcpExtract — ctypes Structures**

```mermaid
classDiagram
    class UafHeader {
        +ModuleTag: CHAR[4]
        +ModuleSize: UINT32
        +Checksum: UINT16
        +Unknown0: UINT8
        +Unknown1: UINT8
        +Reserved: UINT8[4]
        +get_tag() str
        +struct_print()
    }

    class UafModule {
        +CompressSize: UINT32
        +OriginalSize: UINT32
        +struct_print()
    }

    class UiiHeader {
        +UIISize: UINT16
        +Checksum: UINT16
        +UtilityVersion: UINT32
        +InfoSize: UINT16
        +SupportBIOS: UINT8
        +SupportOS: UINT8
        +DataBusWidth: UINT8
        +ProgramType: UINT8
        +ProgramMode: UINT8
        +SourceSafeRel: UINT8
        +struct_print()
    }

    class DisHeader {
        +PasswordSize: UINT16
        +EntryCount: UINT16
        +Password: CHAR[12]
        +struct_print()
    }

    class DisModule {
        +EnabledDisabled: UINT8
        +ShownHidden: UINT8
        +Command: CHAR[32]
        +Description: CHAR[256]
        +struct_print()
    }

    UafHeader --> UafModule : "followed by in each module block"
    DisHeader --> DisModule : "followed by EntryCount entries"
```

Each UAF module block in the binary has the layout:

```
[ UafHeader (0x10 bytes) ][ UafModule (0x08 bytes) ][ raw/compressed payload ]
```

For `@UII` modules, the raw payload is parsed as a `UiiHeader` followed by a description string.
For `@DIS` modules, the raw payload is parsed as a `DisHeader` followed by `EntryCount` × `DisModule` entries.

Sources: [biosutilities/ami_ucp_extract.py:31-183]()

### UAF Tag Dictionary (`UAF_TAG_DICT`)

The class constant `UAF_TAG_DICT` maps every known four-byte module tag to a list of `[filename, description, type]`. The third element is `'Text'` for plain-text modules (printed to console) or `''` otherwise.

Selected entries from the dictionary:

| Tag | Filename | Description | Type |
|---|---|---|---|
| `@UAF` | `UCP_Main.bin` | Utility Auxiliary File (AMI) | |
| `@HPU` | `UCP_Main.bin` | Utility Auxiliary File (HP) | |
| `@UII` | `UCP_Info.txt` | Utility Identification Information | |
| `@NAL` | `UCP_List.txt` | AMI UCP Module Name List | |
| `@DIS` | `Command_Status.bin` | Default Command Status | |
| `@AMI` | `UCP_Nested.bin` | Nested AMI UCP | |
| `@INS` | `Insyde_Nested.bin` | Nested Insyde SFX | |
| `@CMD` | `AFU_Command.txt` | AMI AFU Command | Text |
| `@VER` | `OEM_Version.txt` | OEM Version | Text |
| `@CKV` | `Check_Version.txt` | Check Version | Text |
| `@PFC` | `BGT_Command.txt` | AMI BGT Command | Text |
| `@MEC` | `FWUpdLcl.txt` | Intel FWUpdLcl Command | Text |
| `@D32` / `@D64` | `amifldrv32/64.sys` | AMI flash driver | |
| `@3FI` … `@USG` | HP-specific files | HP BIOS update utilities | |

For a complete list, see [biosutilities/ami_ucp_extract.py:199-256]().

### Module Naming Priority

When naming an extracted module file, `_uaf_extract()` applies this priority order:

**Diagram: Module Naming Logic in `_uaf_extract`**

```mermaid
flowchart TD
    A["tag in nal_dict\n(from @NAL module)"]
    B["tag in UAF_TAG_DICT\n(built-in dictionary)"]
    C["tag == '@ROM'"]
    D["tag starts with '@R0'"]
    E["tag starts with '@S0'"]
    F["tag starts with '@DR'"]
    G["tag starts with '@DS'"]
    H["tag starts with '@EC'"]
    I["tag starts with '@ME'"]
    J["fallback: use raw tag"]

    A -->|"yes: nal_dict[tag][1]"| OUT["final uaf_name"]
    A -->|"no"| B
    B -->|"yes: UAF_TAG_DICT[tag][0]"| OUT
    B -->|"no"| C
    C -->|"yes: BIOS.bin"| OUT
    C -->|"no"| D
    D -->|"yes: BIOS_0{suffix}.bin"| OUT
    D -->|"no"| E
    E -->|"yes: BIOS_0{suffix}.sig"| OUT
    E -->|"no"| F
    F -->|"yes: DROM_0{suffix}.bin"| OUT
    F -->|"no"| G
    G -->|"yes: DROM_0{suffix}.sig"| OUT
    G -->|"no"| H
    H -->|"yes: EC_0{suffix}.bin"| OUT
    H -->|"no"| I
    I -->|"yes: ME_0{suffix}.bin"| OUT
    I -->|"no"| J
    J --> OUT
```

Sources: [biosutilities/ami_ucp_extract.py:414-433]()

### The `@NAL` Module

The `@NAL` tag (`UCP_List.txt`, "AMI UCP Module Name List") provides the most authoritative naming for all modules in a given UCP package. Its payload is a newline-delimited text file in the format:

```
@TAG:\path\to\subdir\filename.ext
```

`_uaf_extract()` detects `@NAL` by checking that the tag is `@NAL`, the first byte is `0x40` (`@`), and the fifth byte is `0x3A` (`:`). It then parses each entry to build `nal_dict`, a mapping of `tag -> (subdirectory_path, filename)`.

The function `_get_uaf_mod()` ensures `@NAL` is moved to position 1 in the module list (after `@UII`) so that `nal_dict` is populated before any other module is processed.

Sources: [biosutilities/ami_ucp_extract.py:362-389](), [biosutilities/ami_ucp_extract.py:563-586]()

### Checksum Validation

All module checksums use a 16-bit algorithm. The static method `_chk16_validate()` calls `checksum_16()` from `biosutilities/common/checksums.py` and expects a result of zero. This validation is applied to:

- The root `@UAF` / `@HPU` container
- Each individual module, if `checksum=True` was passed to the constructor

Sources: [biosutilities/ami_ucp_extract.py:316-323](), [biosutilities/ami_ucp_extract.py:305-306](), [biosutilities/ami_ucp_extract.py:461-462]()

### EFI/Tiano Decompression

When `UafModule.CompressSize != UafModule.OriginalSize`, the module payload is EFI/Tiano compressed. The extractor:

1. Prepends the `UafModule` header bytes to the raw payload (required by TianoCompress)
2. Writes the result to a `.temp` file
3. Calls `efi_decompress()` from `biosutilities/common/compression.py`
4. Replaces the `.temp` file with the decompressed output on success

Sources: [biosutilities/ami_ucp_extract.py:488-518]()

### Nested Format Delegation

After extracting and optionally decompressing each module, `_uaf_extract()` probes for nested formats in this order:

**Diagram: Nested Extraction Delegation in `_uaf_extract`**

```mermaid
flowchart TD
    MOD["Module data extracted\n(uaf_data_raw)"]

    INS["uaf_tag == '@INS'"]
    PFAT["AmiPfatExtract.check_format()"]
    ME["uaf_tag.startswith('@ME')\nand PAT_INTEL_ENGINE matches"]
    UCP["AmiUcpExtract.check_format()"]

    MOD --> INS
    INS -->|"yes: instantiate InsydeIfdExtract\ncheck_format() + parse_format()\ndelete raw file on success"| INSOUT["InsydeIfdExtract\n(insyde_ifd_extract.py)"]
    INS -->|"no"| PFAT
    PFAT -->|"yes: instantiate AmiPfatExtract\nparse_format()\ndelete raw file on success"| PFATOUT["AmiPfatExtract\n(ami_pfat_extract.py)"]
    PFAT -->|"no"| ME
    ME -->|"yes: print ME Analyzer advice"| MEOUT["(advisory message only)"]
    ME -->|"no"| UCP
    UCP -->|"yes: instantiate AmiUcpExtract\nparse_format()\ndelete raw file on success"| UCPOUT["AmiUcpExtract\n(recursive)"]
    UCP -->|"no"| DONE["module file retained as-is"]
```

All three nested extractors receive `padding=padding + 4` so that console output is indented correctly relative to the parent UCP level.

Sources: [biosutilities/ami_ucp_extract.py:589-625]()

### Full Parse Flow

**Diagram: `AmiUcpExtract.parse_format()` Execution Flow**

```mermaid
flowchart TD
    START["parse_format()"]
    GETBUF["_get_ami_ucp()\nlocate best @UAF or @HPU match\nvalidate size and checksum_16"]
    PARSEHDR["parse UafHeader\nparse root UafModule (synthetic)\nprint @UAF/@HPU info"]
    GETMODS["_get_uaf_mod(buffer, UAF_HDR_LEN)\nenumerate all @-prefixed modules\nmove @NAL to index 1"]
    LOOP["for each mod_info in uaf_all"]
    EXTRACT["_uaf_extract(buffer, extract_path,\nmod_info, nal_dict)"]
    SPECIAL["Handle special tags:\n@UII -> parse UiiHeader, write .txt\n@DIS -> parse DisHeader + DisModules, write .txt\n@NAL -> build nal_dict"]
    EFI["EFI decompress if CompressSize != OriginalSize"]
    TEXT["Print text content if UAF_TAG_DICT[tag][2] == 'Text'"]
    DELEGATE["Delegate to InsydeIfdExtract / AmiPfatExtract / AmiUcpExtract"]
    RETNAL["return updated nal_dict"]

    START --> GETBUF
    GETBUF --> PARSEHDR
    PARSEHDR --> GETMODS
    GETMODS --> LOOP
    LOOP --> EXTRACT
    EXTRACT --> SPECIAL
    SPECIAL --> EFI
    EFI --> TEXT
    TEXT --> DELEGATE
    DELEGATE --> RETNAL
    RETNAL --> LOOP
```

Sources: [biosutilities/ami_ucp_extract.py:269-314](), [biosutilities/ami_ucp_extract.py:391-627]()

### Requirements

| Dependency | Role | Required |
|---|---|---|
| `7-Zip` (`7zzs` / `7zz` / `7z`) | Decompresses Insyde SFX within `@INS` modules | Required |
| `TianoCompress` | EFI/Tiano decompression of compressed modules | Required |
| `big_script_tool.py` | Decompiles Intel BIOS Guard Scripts in PFAT payloads | Optional |

For details on how external executables are resolved, see page [3.3](#3.3).

Sources: [README.md:273-280]()

---

## Relationship Between the Two Utilities

`AmiUcpExtract` delegates to `AmiPfatExtract` when a module's decompressed payload is a PFAT image. `AmiPfatExtract` is also used by `DellPfsExtract` and `PanasonicBiosExtract` as an independent utility. `AmiUcpExtract` is unique in that it can also call itself recursively to handle nested UCP structures embedded in a module tagged `@AMI`.

**Diagram: AMI Utility Interdependencies**

```mermaid
flowchart LR
    AmiUcpExtract -->|"@INS module"| InsydeIfdExtract
    AmiUcpExtract -->|"PFAT payload in any module"| AmiPfatExtract
    AmiUcpExtract -->|"@AMI nested UCP"| AmiUcpExtract
    DellPfsExtract -->|"PFAT blocks in PFS entry"| AmiPfatExtract
    PanasonicBiosExtract -->|"PFAT in RCDATA resource"| AmiPfatExtract
```

Sources: [biosutilities/ami_ucp_extract.py:27-28](), [biosutilities/ami_ucp_extract.py:589-625](), [biosutilities/dell_pfs_extract.py:30]()

---

# Page: Apple EFI Utilities

# Apple EFI Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page covers the four utility classes that handle Apple EFI firmware formats: `AppleEfiIm4pSplit`, `AppleEfiIdentify`, `AppleEfiPkgExtract`, and `AppleEfiPbzxExtract`. These utilities target Apple-specific packaging, compression, and firmware identification formats and are often composed together in a processing pipeline.

For general information about the `BIOSUtility` base class that all four inherit from, see [3.1](#3.1). For external tool path resolution, see [3.3](#3.3).

---

## Utility Overview

| Class | File | Input Format | Key Output |
|---|---|---|---|
| `AppleEfiIm4pSplit` | `biosutilities/apple_efi_im4p.py` | IM4P multi-EFI container | Individual Intel SPI/BIOS images |
| `AppleEfiIdentify` | `biosutilities/apple_efi_id.py` | Apple EFI image | IBIOSI metadata, suggested filename |
| `AppleEfiPkgExtract` | `biosutilities/apple_efi_pkg.py` | Apple PKG/TAR archives | Identified and renamed SPI/BIOS images |
| `AppleEfiPbzxExtract` | `biosutilities/apple_efi_pbzx.py` | Apple PBZX image | CPIO payload contents (IM4P, EFI, scripts) |

Sources: [README.md:281-344]()

---

## Inter-Utility Relationships

`AppleEfiPkgExtract` is the top-level pipeline orchestrator. It internally instantiates `AppleEfiIm4pSplit` to split multi-EFI containers, and `AppleEfiIdentify` to rename the resulting images. `AppleEfiPbzxExtract` operates independently but produces IM4P files that can subsequently be processed by `AppleEfiIm4pSplit`.

**Diagram: Apple EFI utility composition and data flow**

```mermaid
flowchart TD
    PKG["PKG / TAR archive\n(FirmwareUpdate.pkg,\nInstallAssistant.pkg, etc.)"]
    PBZX["PBZX image"]
    IM4P_FILE["IM4P file\n(multi-EFI container)"]
    EFI_FILE["Apple EFI image"]

    AppleEfiPkgExtract["AppleEfiPkgExtract\napple_efi_pkg.py"]
    AppleEfiPbzxExtract["AppleEfiPbzxExtract\napple_efi_pbzx.py"]
    AppleEfiIm4pSplit["AppleEfiIm4pSplit\napple_efi_im4p.py"]
    AppleEfiIdentify["AppleEfiIdentify\napple_efi_id.py"]

    SZIP_PKG["7-Zip\n(archive extraction)"]
    SZIP_PBZX["7-Zip\n(CPIO extraction)"]
    UFIND["UEFIFind"]
    UEXT["UEFIExtract"]

    PKG --> AppleEfiPkgExtract
    AppleEfiPkgExtract --> SZIP_PKG
    SZIP_PKG -->|"IM4P files"| AppleEfiIm4pSplit
    AppleEfiIm4pSplit -->|"split EFI images"| AppleEfiIdentify
    AppleEfiIdentify --> UFIND
    AppleEfiIdentify --> UEXT
    AppleEfiIdentify -->|"efi_file_name\nintel_bios_info\napple_rom_version"| OUT1["Named SPI/BIOS images"]

    PBZX --> AppleEfiPbzxExtract
    AppleEfiPbzxExtract --> SZIP_PBZX
    SZIP_PBZX --> OUT2["IM4P, EFI, Utilities, Scripts"]

    IM4P_FILE --> AppleEfiIm4pSplit
    EFI_FILE --> AppleEfiIdentify
```

Sources: [README.md:281-344]()

---

## AppleEfiIm4pSplit

`AppleEfiIm4pSplit` parses an IM4P container, which Apple uses to bundle multiple Intel SPI/BIOS images together into a single firmware delivery file. The utility detects the IM4P magic bytes in `check_format()`, then in `parse_format()` locates each embedded EFI firmware region and writes them as separate files.

**Format:** IM4P is an Apple Image4 payload format. A single IM4P file may embed multiple complete Intel Flash images, each covering a different Mac model or configuration.

### Arguments and Requirements

| Parameter | Type | Description |
|---|---|---|
| `input_object` | `str \| bytes \| bytearray` | Path to or bytes of IM4P file |
| `extract_path` | `str` | Output directory |
| `padding` | `int` | Indentation level for log output |

No additional constructor arguments. No external tool dependencies.

Sources: [README.md:281-297]()

---

## AppleEfiIdentify

`AppleEfiIdentify` locates and parses two identification structures embedded in an Apple EFI image:

- **Intel IBIOSI tag** (`$IBIOSI$`): Contains Model, Version, Build, Date, and Time fields.
- **Apple ROM Version structure**: Contains Apple-specific version metadata when present.

Detection uses `UEFIFind` to search for the `$IBIOSI$` pattern, and `UEFIExtract` to extract the containing UEFI firmware volume for further parsing.

When two EFI images share the same IBIOSI string (e.g., a Production and a Pre-Production variant), the utility appends a checksum of the image data to differentiate the suggested filename.

### Constructor Arguments

| Parameter | Type | Description |
|---|---|---|
| `input_object` | `str \| bytes \| bytearray` | Path to or bytes of EFI image |
| `extract_path` | `str` | Output directory |
| `padding` | `int` | Indentation level for log output |
| `silent` | `bool` | Suppress structure display when `True` |

### Public Attributes (available after `parse_format()`)

| Attribute | Type | Description |
|---|---|---|
| `efi_file_name` | `str` | Suggested filename derived from IBIOSI fields |
| `intel_bios_info` | `dict[str, str]` | Fields from the `$IBIOSI$` structure |
| `apple_rom_version` | `dict[str, str]` | Fields from the Apple ROM Version structure |

### Requirements

| Tool | Role |
|---|---|
| `UEFIFind` | Pattern search for `$IBIOSI$` in UEFI image |
| `UEFIExtract` | Extract UEFI firmware volume component |

**Diagram: AppleEfiIdentify internal identification flow**

```mermaid
flowchart LR
    INPUT["input_object\n(Apple EFI image)"]
    CF["check_format()"]
    PF["parse_format()"]
    UFIND["UEFIFind\n(locate IBIOSI pattern)"]
    UEXT["UEFIExtract\n(extract UEFI volume)"]
    IBIOSI["Parse IBIOSI structure\n(Model, Version, Build, Date, Time)"]
    ROMVER["Parse Apple ROM Version\nstructure"]
    ATTRS["Public attributes:\nefi_file_name\nintel_bios_info\napple_rom_version"]

    INPUT --> CF
    CF -->|"IBIOSI magic\ndetected"| PF
    PF --> UFIND
    UFIND --> UEXT
    UEXT --> IBIOSI
    UEXT --> ROMVER
    IBIOSI --> ATTRS
    ROMVER --> ATTRS
```

Sources: [README.md:299-324]()

---

## AppleEfiPkgExtract

`AppleEfiPkgExtract` is a multi-stage pipeline that processes the PKG and TAR archives Apple distributes as firmware updates. Supported input formats include:

- `FirmwareUpdate.pkg`
- `BridgeOSUpdateCustomer.pkg`
- `InstallAssistant.pkg`
- `iMacEFIUpdate.pkg`
- `iMacFirmwareUpdate.tar`

The utility uses 7-Zip to extract the archive contents, then internally delegates to `AppleEfiIm4pSplit` for any discovered IM4P files, and to `AppleEfiIdentify` for identification and renaming of the resulting EFI images.

### Arguments and Requirements

No additional constructor arguments beyond the base `BIOSUtility` parameters.

| Tool | Role |
|---|---|
| `7-Zip` | Archive extraction (PKG/TAR/XAR) |
| `UEFIFind` | Passed through to `AppleEfiIdentify` |
| `UEFIExtract` | Passed through to `AppleEfiIdentify` |

**Diagram: AppleEfiPkgExtract multi-stage pipeline**

```mermaid
flowchart TD
    IN["input_object\n(PKG or TAR archive)"]
    CHECK["check_format()\nDetect PKG/TAR magic"]
    PARSE["parse_format()"]
    SZIP["szip_decompress()\n(7-Zip archive extraction)"]
    SCAN["Scan extracted contents\nfor IM4P files"]
    IM4P["AppleEfiIm4pSplit.parse_format()\n(split IM4P into EFI images)"]
    IDENTIFY["AppleEfiIdentify.parse_format()\n(IBIOSI lookup and rename)"]
    OUT["Named Intel SPI/BIOS images\nin extract_path"]

    IN --> CHECK
    CHECK --> PARSE
    PARSE --> SZIP
    SZIP --> SCAN
    SCAN -->|"IM4P found"| IM4P
    IM4P --> IDENTIFY
    IDENTIFY --> OUT
    SCAN -->|"EFI directly found"| IDENTIFY
```

Sources: [README.md:326-344]()

---

## AppleEfiPbzxExtract

`AppleEfiPbzxExtract` handles Apple's PBZX compressed image format. PBZX is a container used in macOS recovery and firmware distribution. Internally, a PBZX image is composed of sequential chunks, each of which is either:

- **Raw** — uncompressed data written directly.
- **XZ compressed** — must be decompressed before appending to the CPIO stream.

The utility reads each chunk, decompresses XZ chunks as needed, and re-assembles the full CPIO archive. It then uses 7-Zip to extract the CPIO payload, yielding individual firmware components such as IM4P files, EFI images, utilities, and scripts.

### Arguments and Requirements

No additional constructor arguments beyond the base `BIOSUtility` parameters.

| Tool | Role |
|---|---|
| `7-Zip` | CPIO payload extraction |

**Diagram: PBZX chunk reassembly and extraction**

```mermaid
flowchart LR
    IN["input_object\n(PBZX image)"]
    CF["check_format()\nDetect PBZX magic"]
    PF["parse_format()"]
    CHUNKS["Iterate PBZX chunks"]
    RAW["Raw chunk\n(append directly)"]
    XZ["XZ-compressed chunk\n(decompress, then append)"]
    CPIO["Reassembled CPIO archive"]
    SZIP["szip_decompress()\n(7-Zip CPIO extraction)"]
    OUT["Extracted contents:\nIM4P, EFI, Utilities, Scripts"]

    IN --> CF
    CF --> PF
    PF --> CHUNKS
    CHUNKS --> RAW
    CHUNKS --> XZ
    RAW --> CPIO
    XZ --> CPIO
    CPIO --> SZIP
    SZIP --> OUT
```

Sources: [README.md:346-362]()

---

## Programmatic Usage

### AppleEfiIm4pSplit

```python
from biosutilities.apple_efi_im4p import AppleEfiIm4pSplit

splitter = AppleEfiIm4pSplit(
    input_object='/path/to/firmware.im4p',
    extract_path='/path/to/output/'
)

if splitter.check_format():
    splitter.parse_format()
```

### AppleEfiIdentify

```python
from biosutilities.apple_efi_id import AppleEfiIdentify

identifier = AppleEfiIdentify(
    input_object='/path/to/firmware.efi',
    extract_path='/path/to/output/',
    silent=False
)

if identifier.check_format():
    identifier.parse_format()
    print(identifier.efi_file_name)
    print(identifier.intel_bios_info)
    print(identifier.apple_rom_version)
```

### AppleEfiPkgExtract

```python
from biosutilities.apple_efi_pkg import AppleEfiPkgExtract

pkg = AppleEfiPkgExtract(
    input_object='/path/to/FirmwareUpdate.pkg',
    extract_path='/path/to/output/'
)

if pkg.check_format():
    pkg.parse_format()
```

### AppleEfiPbzxExtract

```python
from biosutilities.apple_efi_pbzx import AppleEfiPbzxExtract

pbzx = AppleEfiPbzxExtract(
    input_object='/path/to/image.pbzx',
    extract_path='/path/to/output/'
)

if pbzx.check_format():
    pbzx.parse_format()
```

Sources: [README.md:155-162](), [README.md:178-218]()

---

## Dependency Summary

| Utility | 7-Zip | UEFIFind | UEFIExtract | pefile | dissect.util |
|---|:---:|:---:|:---:|:---:|:---:|
| `AppleEfiIm4pSplit` | — | — | — | — | — |
| `AppleEfiIdentify` | — | ✓ | ✓ | — | — |
| `AppleEfiPkgExtract` | ✓ | ✓ | ✓ | — | — |
| `AppleEfiPbzxExtract` | ✓ | — | — | — | — |

For details on how external executables are located at runtime (PATH vs. `/external/` directory), see [3.3](#3.3). For `szip_decompress()` and `is_szip_supported()` wrapper details, see [3.2](#3.2).

Sources: [README.md:281-362]()

---

# Page: Award BIOS Extractor

# Award BIOS Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [biosutilities/award_bios_extract.py](biosutilities/award_bios_extract.py)
- [biosutilities/common/compression.py](biosutilities/common/compression.py)
- [biosutilities/common/paths.py](biosutilities/common/paths.py)

</details>



This page documents the `AwardBiosExtract` utility, which parses Award BIOS images and extracts their embedded LZH-compressed module archives. It covers format detection, the LZH header parsing logic, 7-Zip decompression, and recursive extraction of nested LZH content.

For background on how all extraction utilities share a common interface and fit into the larger project, see [Architecture](#3) and [BIOSUtility Base Class](#3.1). For documentation of the shared path and compression helpers used here, see [Common Utilities](#3.2).

---

## Overview

| Property | Value |
|---|---|
| Class | `AwardBiosExtract` |
| Source file | `biosutilities/award_bios_extract.py` |
| Title constant | `'Award BIOS Module Extractor'` |
| External dependency | 7-Zip (required) |
| Python dependencies | None |
| Additional constructor arguments | None |

`AwardBiosExtract` scans a raw firmware image for LZH stream markers, extracts each matched module as a `.lzh` archive, decompresses it using 7-Zip, and then recursively checks each extracted file for further LZH content.

Sources: [biosutilities/award_bios_extract.py:1-87]()

---

## Format Detection

`check_format()` returns `True` if `PAT_AWARD_LZH` finds at least one match anywhere in `self.input_buffer`:

```python
return bool(PAT_AWARD_LZH.search(self.input_buffer))
```

`PAT_AWARD_LZH` is a compiled regular expression defined in `biosutilities/common/patterns.py`. It matches the 5-byte LZH method identifier field — strings of the form `-lhX-` (e.g., `-lh0-`, `-lh5-`) — which are embedded in every LZH archive header.

**Extraction diagram: `check_format` data flow**

```mermaid
flowchart LR
    IB["self.input_buffer"]
    PAT["PAT_AWARD_LZH\n(biosutilities/common/patterns.py)"]
    CF["check_format()"]
    RESULT["bool"]

    IB --> CF
    PAT --> CF
    CF -->|"PAT_AWARD_LZH.search(input_buffer)"| RESULT
```

Sources: [biosutilities/award_bios_extract.py:25-28]()

---

## LZH Header Layout

Each LZH module is located by backing up 2 bytes from the start of the matched method identifier. The header fields used during extraction are:

```
Offset (from mod_bgn)   Size    Field
─────────────────────────────────────────────
+0x00                   1 B     header_length (hdr_len)
+0x01                   1 B     checksum
+0x02                   5 B     method_id  ← PAT_AWARD_LZH matches here
+0x07                   4 B     compressed_size (mod_len, little-endian)
+0x0B                   4 B     original_size
  ...
+0x15                   1 B     filename_length
+0x16                   N B     filename (tag_txt)
```

The computed boundaries are:

| Variable | Expression | Meaning |
|---|---|---|
| `lzh_bgn` | `lzh_match.start()` | Byte offset of the method ID in `input_buffer` |
| `mod_bgn` | `lzh_bgn - 0x2` | Start of the full LZH header |
| `hdr_len` | `input_buffer[mod_bgn]` | Length of the LZH level-0 header |
| `mod_len` | `input_buffer[mod_bgn+0x7 : mod_bgn+0xB]` LE | Size of the compressed data |
| `mod_end` | `lzh_bgn + hdr_len + mod_len` | End of the complete module |

A completeness check verifies that the slice is exactly `0x2 + hdr_len + mod_len` bytes. If not, the module is skipped with a warning.

Sources: [biosutilities/award_bios_extract.py:36-58]()

---

## Extraction Process

**Diagram: `parse_format` execution flow**

```mermaid
flowchart TD
    START["parse_format()"]
    MKDIR["make_dirs(extract_path)"]
    ITER["for lzh_match in PAT_AWARD_LZH.finditer(input_buffer)"]
    BOUNDS["Compute mod_bgn, hdr_len, mod_len, mod_end"]
    VALID{"len(mod_bin) ==\n0x2 + hdr_len + mod_len?"}
    SKIP["Log warning, continue"]
    TAG["Extract tag_txt from mod_bin[0x16]"]
    WRITE["Write mod_bin to {tag_txt}.lzh"]
    DECOMP["szip_decompress(lzh_path, extract_path)"]
    CHECK["is_file_read(mod_path)?"]
    DEL["delete_file(lzh_path)"]
    RECURSE["AwardBiosExtract(mod_path, extract_folder(mod_path))"]
    NESTED{"check_format()?"}
    PARSE["parse_format()"]
    DONE["return True"]

    START --> MKDIR
    MKDIR --> ITER
    ITER --> BOUNDS
    BOUNDS --> VALID
    VALID -->|"No"| SKIP
    VALID -->|"Yes"| TAG
    SKIP --> ITER
    TAG --> WRITE
    WRITE --> DECOMP
    DECOMP --> CHECK
    CHECK -->|"No (7-Zip CRC error)"| ITER
    CHECK -->|"Yes"| DEL
    DEL --> RECURSE
    RECURSE --> NESTED
    NESTED -->|"Yes"| PARSE
    NESTED -->|"No"| ITER
    PARSE --> ITER
    ITER -->|"exhausted"| DONE
```

Sources: [biosutilities/award_bios_extract.py:30-86]()

### Step-by-step summary

1. **Directory creation** — `make_dirs(in_path=self.extract_path)` ensures the output directory exists.

2. **Iterating matches** — `PAT_AWARD_LZH.finditer(self.input_buffer)` yields each LZH method identifier found in the image.

3. **Boundary computation** — For each match, `mod_bgn`, `hdr_len`, `mod_len`, and `mod_end` are derived from header fields as described above.

4. **Completeness validation** — If the byte slice length does not match `0x2 + hdr_len + mod_len`, extraction is skipped for that module.

5. **Name derivation** — If the module is longer than `0x16` bytes, the filename field (`mod_bin[0x16 : 0x16 + mod_bin[0x15]]`) is decoded as UTF-8 and sanitized via `safe_name()`. Otherwise, a fallback hex range string (`{mod_bgn:X}_{mod_end:X}`) is used.

6. **Archive write** — The raw module bytes are written to `{tag_txt}.lzh` inside `extract_path`.

7. **7-Zip decompression** — `szip_decompress()` is called with `check=False` (default). The exit code is not verified because 7-Zip can return exit code 2 (critical error) on LZH CRC failures even when extraction partially succeeds.

8. **Post-decompression check** — `is_file_read(mod_path)` is used to determine whether 7-Zip actually produced the output file. If so, the `.lzh` file is deleted via `delete_file()`.

9. **Recursive extraction** — A new `AwardBiosExtract` instance is constructed with `input_object=mod_path` and `extract_path=extract_folder(mod_path)`. If `check_format()` returns `True`, `parse_format()` is called on the extracted file.

Sources: [biosutilities/award_bios_extract.py:30-86]()

---

## Recursive Nesting

Nested LZH archives occur when a decompressed module itself contains further LZH-compressed content. The recursion is handled at [biosutilities/award_bios_extract.py:79-84]():

```
AwardBiosExtract(
    input_object  = mod_path,               # path to the extracted file
    extract_path  = extract_folder(mod_path), # e.g., "filename_extracted"
    padding       = self.padding + 8         # indentation for log output
)
```

`extract_folder()` (from `biosutilities/common/paths.py`) appends `_extracted` to the file path to produce the nested output directory. The `padding` value increases by 8 at each recursion depth, which controls log message indentation.

**Diagram: recursive instantiation**

```mermaid
flowchart TD
    A["AwardBiosExtract\n(input_object=image_path)"]
    B["parse_format() — top level"]
    C["szip_decompress → produces mod_path"]
    D["AwardBiosExtract\n(input_object=mod_path,\nextract_path=extract_folder(mod_path),\npadding=self.padding+8)"]
    E["check_format() → True?"]
    F["parse_format() — nested level"]
    G["...further nesting..."]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"Yes"| F
    F --> G
```

Sources: [biosutilities/award_bios_extract.py:79-84](), [biosutilities/common/paths.py:260-269]()

---

## 7-Zip CRC Handling

A specific design decision governs the 7-Zip call:

```python
# 7-Zip returns critical exit code (i.e. 2) if LZH CRC is wrong, do not check result
szip_decompress(in_path=lzh_path, out_path=self.extract_path, in_name=lzh_text,
                padding=self.padding + 4)
```

`szip_decompress` is called without `check=True`, so its return value is not used to determine success. Instead, `is_file_read(mod_path)` is the authoritative success indicator. This handles Award BIOS images that contain LZH streams with incorrect or non-standard CRC values that 7-Zip flags as errors but still extracts successfully.

Sources: [biosutilities/award_bios_extract.py:69-77](), [biosutilities/common/compression.py:63-81]()

---

## Module Label Format

Each found module is logged and named using a two-part label:

| Part | Source | Example |
|---|---|---|
| `lzh_text` | Method ID stripped of `-` and uppercased | `LZH-LH5` |
| `tag_txt` | Filename field from LZH header, sanitized | `MEMINIT`, `_EN_CODE`, `awardext` |

The log output format is:
```
LZH-LH5 > MEMINIT [0x001234-0x005678]
```

The combined display provides the compression type, the module name, and its byte range within the original image.

Sources: [biosutilities/award_bios_extract.py:37-60]()

---

## Dependencies

| Dependency | Type | Role |
|---|---|---|
| `PAT_AWARD_LZH` | Regex constant (`biosutilities/common/patterns.py`) | Detects LZH method IDs in firmware images |
| `szip_decompress` | Function (`biosutilities/common/compression.py`) | Decompresses `.lzh` archives via 7-Zip |
| `make_dirs` | Function (`biosutilities/common/paths.py`) | Creates extraction output directories |
| `safe_name` | Function (`biosutilities/common/paths.py`) | Sanitizes module filenames for OS compatibility |
| `is_file_read` | Function (`biosutilities/common/paths.py`) | Checks whether extraction produced a readable file |
| `clear_readonly` | Function (`biosutilities/common/paths.py`) | Removes read-only attribute before deletion |
| `delete_file` | Function (`biosutilities/common/paths.py`) | Removes the intermediate `.lzh` file after extraction |
| `extract_folder` | Function (`biosutilities/common/paths.py`) | Computes `{path}_extracted` subdirectory for nested output |
| 7-Zip binary | External executable | LZH decompression |

7-Zip must be available either on the system `PATH` or in the project's `external/` directory. See [External Dependencies](#3.3) for details on how `szip_path()` resolves the binary location.

Sources: [biosutilities/award_bios_extract.py:12-17](), [biosutilities/common/compression.py:63-81]()

---

## Usage

### CLI

```text
python main.py "/path/to/award_bios.bin" -o "/path/to/output/" -u AwardBiosExtract
```

```text
biosutilities "/path/to/award_bios.bin" -o "/path/to/output/" -u AwardBiosExtract -e
```

### Programmatic

```python
from biosutilities.award_bios_extract import AwardBiosExtract

extractor = AwardBiosExtract(
    input_object='/path/to/award_bios.bin',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

`input_object` may also be a `bytes` or `bytearray` value instead of a file path. The constructor accepts an optional `padding` integer for log indentation, used internally when recursing.

Sources: [biosutilities/award_bios_extract.py:20-86](), [README.md:364-380]()

---

# Page: Dell PFS Extractor

# Dell PFS Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/common/patterns.py](biosutilities/common/patterns.py)
- [biosutilities/dell_pfs_extract.py](biosutilities/dell_pfs_extract.py)

</details>



This page documents `DellPfsExtract`, the utility that parses Dell PFS Update images and extracts their firmware and utility components. It covers the binary structure layout, format detection logic, ThinOS PKG decompression, ZLIB section parsing, PFAT payload reassembly, and the two extra constructor flags (`advanced`, `structure`).

For the base class contract (`check_format`, `parse_format`, constructor parameters), see [BIOSUtility Base Class](#3.1). For the `AmiPfatExtract` utility that `DellPfsExtract` delegates PFAT block processing to, see [AMI Utilities](#4.1).

---

## Overview

`DellPfsExtract` handles two related input formats:

| Format | Detection | Description |
|---|---|---|
| **Dell PFS** | `PAT_DELL_HDR` + `PAT_DELL_FTR` | Native ZLIB-sectioned PFS volume |
| **ThinOS PKG** | `PAT_DELL_PKG` | LZMA2-compressed TAR archive containing one or more PFS volumes |

Within a PFS volume, individual entries may themselves contain:
- **ZLIB-compressed sub-PFS** volumes (recursively parsed)
- **PFAT-protected** payloads (delegated to `AmiPfatExtract` logic for reassembly)

The only required external tool is **7-Zip**, used during ThinOS PKG TAR and CAB extraction. The optional **BIOS Guard Script Tool** is used to display PFAT block scripts when `structure=True`.

Sources: [biosutilities/dell_pfs_extract.py:1-31](), [README.md:383-402]()

---

## Constructor and Flags

`DellPfsExtract` accepts two flags beyond the base-class parameters:

```
DellPfsExtract(
    input_object: str | bytes | bytearray = b'',
    extract_path: str = '',
    padding: int = 0,
    advanced: bool = False,
    structure: bool = False
)
```

| Flag | Default | Effect |
|---|---|---|
| `advanced` | `False` | Also extracts data signatures (`.sig`), metadata payloads (`.meta.bin`), and metadata signatures. Without this, only final firmware files are written. |
| `structure` | `False` | Prints binary structure fields (header values, GUIDs, sizes, checksums) to stdout during extraction. |

Sources: [biosutilities/dell_pfs_extract.py:237-242]()

---

## Binary Structures

All structures are little-endian (`ctypes.LittleEndianStructure`, `_pack_ = 1`).

### PFS Volume Envelope

**PFS Volume layout diagram**

```mermaid
block-beta
    columns 1
    A["DellPfsHeader (0x10 bytes)\nTag='PFS.HDR.' | HeaderVersion | PayloadSize"]
    B["PFS Payload\n(PayloadSize bytes, contains DellPfsEntryR1/R2 records)"]
    C["DellPfsFooter (0x10 bytes)\nPayloadSize | Checksum (CRC-32) | Tag='PFS.FTR.'"]
```

| Structure | Size | Key Fields |
|---|---|---|
| `DellPfsHeader` | `0x10` | `Tag` (`PFS.HDR.`), `HeaderVersion` (1 or 2), `PayloadSize` |
| `DellPfsFooter` | `0x10` | `PayloadSize`, `Checksum` (~CRC-32 with vector 0), `Tag` (`PFS.FTR.`) |

Sources: [biosutilities/dell_pfs_extract.py:33-69]()

### PFS Entry Structures

Each entry in the PFS payload starts with a common base (`DellPfsEntryBase`) plus an `Unknown` field whose size depends on the entry's `HeaderVersion`.

```mermaid
classDiagram
    class DellPfsEntryBase {
        +GUID: UINT32[4]
        +HeaderVersion: UINT32
        +VersionType: UINT8[4]
        +Version: UINT16[4]
        +Reserved: UINT64
        +DataSize: UINT32
        +DataSigSize: UINT32
        +DataMetSize: UINT32
        +DataMetSigSize: UINT32
    }
    class DellPfsEntryR1 {
        +Unknown: UINT32[4]
        "Total: 0x48 bytes"
    }
    class DellPfsEntryR2 {
        +Unknown: UINT32[8]
        "Total: 0x58 bytes"
    }
    DellPfsEntryBase <|-- DellPfsEntryR1
    DellPfsEntryBase <|-- DellPfsEntryR2
```

The entry revision is selected at runtime by `_get_pfs_entry()`, which reads the `HeaderVersion` field at `offset + 0x10`. Version 1 → `DellPfsEntryR1`; version 2 (or unknown) → `DellPfsEntryR2`.

**PFS Entry data layout** (immediately follows the struct):

```
[Entry Struct] [Data: DataSize] [DataSig: DataSigSize] [Metadata: DataMetSize] [MetaSig: DataMetSigSize]
```

Sources: [biosutilities/dell_pfs_extract.py:71-123](), [biosutilities/dell_pfs_extract.py:1183-1196]()

### Metadata and Info Structures

| Structure | Size | Purpose |
|---|---|---|
| `DellPfsInfo` | `0x14` | Links a filename/version to a PFS Entry by GUID |
| `DellPfsName` | `0x0E` | Version and character count for a UTF-16 name string |
| `DellPfsMetadata` | `0x3C0` | Model IDs, file name, version, date, brand, model info |
| `DellPfsPfatMetadata` | `0x19` | Address, offset, and data size for one PFAT block |

`DellPfsInfo` appears in two special entry types: the filename info entry and the signature info entry. The `CharacterCount` field of `DellPfsName` is multiplied by 2 to get the byte length of the UTF-16 name that follows it immediately.

Sources: [biosutilities/dell_pfs_extract.py:126-221]()

---

## Format Detection

`check_format()` returns `True` if either condition holds:

1. **ThinOS PKG**: `_is_pfs_pkg()` succeeds — `_re_pfs_pkg()` finds `PAT_DELL_PKG` with the byte immediately before it being `0x72` (Classic RAW) or `0x73` (LVFS/FWUPD CAB).
2. **Native PFS**: `_is_pfs_hdr()` (finds `PAT_DELL_HDR`) AND `_is_pfs_ftr()` (finds `PAT_DELL_FTR`) both return `True`.

**Detection pattern constants** (from `biosutilities/common/patterns.py`):

| Constant | Pattern | Matches |
|---|---|---|
| `PAT_DELL_HDR` | `\xEE\xAA\x76\x1B\xEC\xBB\x20\xF1\xE6\x51.\x78\x9C` | ZLIB section header marker ending in zlib magic `78 9C` |
| `PAT_DELL_FTR` | `\xEE\xAA\xEE\x8F\x49\x1B\xE8\xAE\x14\x37\x90` | ZLIB section footer marker |
| `PAT_DELL_PKG` | `\x13\x55\x00.{45}7zXZ` | ThinOS PKG header containing LZMA2 stream marker |

Sources: [biosutilities/dell_pfs_extract.py:244-253](), [biosutilities/dell_pfs_extract.py:284-338](), [biosutilities/common/patterns.py:38-50]()

---

## Execution Flow

**High-level parse_format() flow**

```mermaid
flowchart TD
    PF["parse_format()"]
    PKG{"_is_pfs_pkg?"}
    TPKG["_thinos_pkg_extract()\nLZMA2 decompress → TAR → CAB → PFS files\nReturns dict[name, bytes]"]
    SINGLE["Single entry dict\nname=file stem or 'Image'"]
    LOOP["For each (pfs_name, pfs_buffer)"]
    OFFSETS["_get_section_offsets(buffer)\nFind all non-nested PAT_DELL_HDR offsets"]
    SECTION["_pfs_section_parse()\nValidate header/footer checksums\nZLIB decompress"]
    EXTRACT["_pfs_extract()\nParse DellPfsHeader\nIterate DellPfsEntryR1/R2 records"]
    CLASSIFY["Classify each entry by GUID\nNAME_INFO / MODEL_INFO / SIG_INFO\nNESTED_PFS / ZLIB / PFAT / OTHER"]
    WRITE["_pfs_file_write()\nWrite .bin / .meta.bin / .sig files"]
    PF --> PKG
    PKG -->|"yes"| TPKG --> LOOP
    PKG -->|"no"| SINGLE --> LOOP
    LOOP --> OFFSETS --> SECTION --> EXTRACT --> CLASSIFY --> WRITE
```

Sources: [biosutilities/dell_pfs_extract.py:255-282]()

---

## ThinOS PKG Extraction

`_thinos_pkg_extract()` handles PKG images, which wrap one or more PFS volumes in an LZMA2-compressed TAR archive.

**ThinOS PKG section layout:**

| Offset | Size | Content |
|---|---|---|
| `+0x00` | 1 byte | `0x72` (RAW) or `0x73` (LVFS/CAB) — precedes `PAT_DELL_PKG` |
| `+0x01` | 2 bytes | `\x13\x55\x00` (start of `PAT_DELL_PKG`) |
| `+0x10` | 4 bytes | LZMA2 compressed stream length (little-endian) |
| `+0x20` | 16 bytes | Optional MD5 hash |
| `+0x30` | *variable* | LZMA2 (`7zXZ`) compressed stream |

**Extraction sequence:**

1. `_re_pfs_pkg()` locates the PKG start offset.
2. Length is read at `start + 0x10`; stream is read at `start + 0x30`.
3. `lzma.decompress()` decompresses to a TAR archive written to a temp path.
4. `szip_decompress(..., args=['-tTAR'])` extracts the TAR.
5. Any CAB files found are extracted with `szip_decompress(..., args=['-tCAB'])`.
6. All extracted files are tested with `_is_pfs_hdr()`; passing files are returned as `{name: bytes}`.
7. The temp directory is removed with `delete_dirs()`.

Sources: [biosutilities/dell_pfs_extract.py:340-402]()

---

## ZLIB Section Parsing

Each PFS image (whether extracted from a PKG or read directly) is divided into ZLIB-compressed sections.

**`_get_section_offsets(buffer)`** finds all `PAT_DELL_HDR` matches, then removes any offset that falls inside another match's compressed range to avoid duplicates.

**`_pfs_section_parse()`** processes one section:

**ZLIB section memory map** (relative to `PAT_DELL_HDR` match position = `zlib_start`):

```
zlib_start - 0x05 : [4 bytes] compressed stream size
zlib_start - 0x01 : [1 byte]  section type (0xAA=Firmware, 0xBB=Utilities)
zlib_start + 0x00 : [10 bytes] fixed marker (\xEE\xAA\x76\x1B\xEC\xBB\x20\xF1\xE6\x51)
zlib_start + 0x0A : [1 byte]  header checksum (XOR-8 of preceding 15 bytes)
zlib_start + 0x0B : [N bytes] zlib compressed payload (starts with \x78\x9C)
zlib_start + 0x0B + N : [16 bytes] footer (PAT_DELL_FTR + size + XOR-8 checksum)
```

Both header and footer are validated:
- XOR-8 checksum via `checksum_8_xor()` from `biosutilities/common/checksums.py`
- Compressed size in header must equal size in footer
- Footer pattern must match `PAT_DELL_FTR`

On success, `zlib.decompress()` is called on the compressed payload, and the result is passed to `_pfs_extract()`.

Sources: [biosutilities/dell_pfs_extract.py:404-520]()

---

## PFS Entry Parsing and Entry Types

`_pfs_extract()` iterates `DellPfsEntryR1` or `DellPfsEntryR2` records from the decompressed section data, calling `_parse_pfs_entry()` for each.

### Entry Classification by GUID

Special entries are identified by hardcoded GUIDs (Big-Endian format):

| GUID | `entry_type` | Purpose |
|---|---|---|
| `E0717CE3A9BB25824B9F0DC8FD041960` | `NAME_INFO` | Maps GUIDs to file names and versions (`filename_info`) |
| `B033CB16EC9B45A14055F80E4D583FD3` | `NAME_INFO` | Alternate name info GUID |
| `6F1D619A22A6CB924FD4DA68233AE3FB` | `MODEL_INFO` | Model compatibility data |
| `D086AFEE3ADBAEA94D5CED583C880BB7` | `SIG_INFO` | Signature entries (`signature_info`) |
| `900FAE60437F3AB14055F456AC9FDA84` | `NESTED_PFS` | Zlib-compressed sub-PFS volume |

All other entries start as `OTHER`. The type is later revised to `ZLIB` if ZLIB section offsets are found in `entry_data`, or to `PFAT` if the data contains a PFS sub-volume with a DELL-platform PFAT header.

### Name Resolution

After all entries are parsed, `filename_info` (the `NAME_INFO` payload) is iterated as a sequence of `DellPfsInfo` + `DellPfsName` + UTF-16 name records. Each record matches an entry GUID and supplies the human-readable name and version used in output filenames.

When `filename_info` is empty but a `NESTED_PFS` entry has metadata ≥ `PFS_META_LEN`, the `DellPfsMetadata` structure is used as a fallback to supply `FileName` and `FileVersion`.

Sources: [biosutilities/dell_pfs_extract.py:522-917]()

---

## Version String Formatting

`get_entry_ver(version_fields, version_types)` is a public static method that converts four 2-byte version fields and their corresponding type bytes into a dot-separated string:

| `VersionType` byte | Meaning | Format |
|---|---|---|
| `0x4E` (`N`) | Numeric | decimal integer |
| `0x41` (`A`) | ASCII/hex | uppercase hex |
| `0x00` or `0x20` | Unused | trailing `.` stripped |
| Other | Unknown | uppercase hex |

Sources: [biosutilities/dell_pfs_extract.py:1198-1218]()

---

## PFAT Payload Reassembly

When a PFS entry is PFAT-protected, `_parse_pfat_pfs()` reassembles the final firmware image from out-of-order BIOS Guard blocks.

**`_parse_pfat_pfs()` flow diagram**

```mermaid
flowchart TD
    INPUT["pfat_payload: bytes"]
    LOOP["Iterate sub-PFS PFAT entries\n(_get_pfs_entry + _parse_pfs_entry)"]
    PFATHDR["Read IntelBiosGuardHeader\nat pfat_entry_start + pfat_entry_size"]
    SCRIPT["Read PFAT script data\n[pfat_hdr_off + PFAT_HDR_LEN :\n pfat_hdr_off + PFAT_HDR_LEN + pfat_hdr.ScriptSize]"]
    OFFLEN["Extract offset from script[0xC:0x10]\nExtract length from script[0x1C:0x20]"]
    META["Read DellPfsPfatMetadata\nfrom entry metadata (if len >= PFS_PFAT_LEN)\nPrefer Metadata.Offset over script offset"]
    SIGN["If SFAM flag set:\nParse PFAT signature via\nAmiPfatExtract.parse_bg_sign()"]
    STORE["Store (offset, address, ordinal, raw_data)\nin pfat_entries_all"]
    SORT["pfat_entries_all.sort()\n(primary: offset, secondary: address)"]
    MERGE["Merge in order\nFill gaps with 0xFF padding"]
    RETURN["Return total_pfat_data: bytes"]
    INPUT --> LOOP --> PFATHDR --> SCRIPT --> OFFLEN --> META --> SIGN --> STORE --> SORT --> MERGE --> RETURN
```

Key details:
- Block offset in the final image comes from BIOS Guard script bytes `[0xC:0x10]` (OpCode 2, operand 3).
- Block length comes from script bytes `[0x1C:0x20]` (OpCode 4, operand 3).
- `DellPfsPfatMetadata.Offset` and `.DataSize` are cross-checked against script values; `Metadata.Offset` wins on conflict.
- `DellPfsPfatMetadata.Address` is the second sort key for entries sharing the same offset.
- Gaps between sorted blocks are filled with `b'\xFF'` bytes.
- `AmiPfatExtract.parse_bg_sign()` and `AmiPfatExtract.parse_bg_script()` are called on a throwaway `AmiPfatExtract()` instance.

Sources: [biosutilities/dell_pfs_extract.py:976-1181]()

---

## Output Files

`_pfs_file_write()` writes files under `extract_path`. Output filenames follow the pattern:

```
{pfs_index} {pfs_name} -- {file_index} {file_name} v{file_version}{extension}
```

**Extension logic:**

| Condition | Extension |
|---|---|
| Signature payload | `.data.sig` or `.meta.sig` |
| Non-advanced, plain binary | `.bin` |
| Advanced, data payload | `.data.bin` |
| Advanced, metadata | `.meta.bin` |
| Text with `,END` suffix | `.txt` |
| Text starting with `VendorName=Dell` | `.txt` |
| XML with `<Rimm x-schema=` | `.xml` |
| `NESTED_PFS`/`ZLIB` metadata == `PFS_META_LEN` | `.txt` (via `DellPfsMetadata.struct_print`) |

In non-advanced mode, `NAME_INFO` and `SIG_INFO` entries are skipped entirely. `ZLIB` entries also skip data output but retain metadata (model compatibility info).

Sources: [biosutilities/dell_pfs_extract.py:1255-1332]()

---

## Key Constants

All struct sizes are computed once at class level using `ctypes.sizeof()`:

| Constant | Value source | Used for |
|---|---|---|
| `PFS_HEAD_LEN` | `sizeof(DellPfsHeader)` = `0x10` | Payload start offset |
| `PFS_FOOT_LEN` | `sizeof(DellPfsFooter)` = `0x10` | Footer slice |
| `PFS_INFO_LEN` | `sizeof(DellPfsInfo)` = `0x14` | Info entry iteration step |
| `PFS_NAME_LEN` | `sizeof(DellPfsName)` = `0x0E` | Name record base size |
| `PFS_META_LEN` | `sizeof(DellPfsMetadata)` = `0x3C0` | Metadata vs. text detection |
| `PFS_PFAT_LEN` | `sizeof(DellPfsPfatMetadata)` = `0x19` | PFAT metadata presence check |
| `PFAT_HDR_LEN` | `sizeof(IntelBiosGuardHeader)` | PFAT block header size (imported from `ami_pfat_extract`) |

Sources: [biosutilities/dell_pfs_extract.py:229-235]()

---

## Programmatic Usage Example

```python
from biosutilities.dell_pfs_extract import DellPfsExtract

with open('/path/to/input.bin', 'rb') as f:
    data = f.read()

extractor = DellPfsExtract(
    input_object=data,
    extract_path='/path/to/output/',
    padding=0,
    advanced=False,
    structure=True   # print structure info to stdout
)

if extractor.check_format():
    extractor.parse_format()
```

Sources: [README.md:165-174]()

---

## External Dependencies

| Dependency | Required | Purpose |
|---|---|---|
| **7-Zip** (`7zz` / `7zzs` / `7z`) | Required for ThinOS PKG only | TAR extraction (`-tTAR`) and CAB extraction (`-tCAB`) inside `_thinos_pkg_extract()` |
| **BIOS Guard Script Tool** (`big_script_tool.py`) | Optional | Decompiles PFAT block scripts when `structure=True`; called via `AmiPfatExtract.parse_bg_script()` |

For how external executables are located at runtime, see [External Dependencies](#3.3).

Sources: [README.md:394-401](), [biosutilities/dell_pfs_extract.py:373-380](), [biosutilities/dell_pfs_extract.py:1065-1069]()

---

# Page: Fujitsu Utilities

# Fujitsu Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/common/compression.py](biosutilities/common/compression.py)
- [biosutilities/common/paths.py](biosutilities/common/paths.py)
- [biosutilities/fujitsu_upc_extract.py](biosutilities/fujitsu_upc_extract.py)
- [biosutilities/panasonic_bios_extract.py](biosutilities/panasonic_bios_extract.py)

</details>



This page covers the two utility classes that handle Fujitsu firmware formats: `FujitsuSfxExtract` and `FujitsuUpcExtract`. These are independent utilities targeting different Fujitsu packaging schemes — one for SFX self-extracting BIOS packages and one for EFI-compressed UPC images. Neither delegates to the other, and neither is invoked by other utilities in the project. For the base class contract both implement, see [BIOSUtility Base Class](#3.1). For common infrastructure (compression helpers, path utilities) referenced below, see [Common Utilities](#3.2).

---

## Overview

| Class | Source File | Input Format | External Dependency |
|---|---|---|---|
| `FujitsuSfxExtract` | `biosutilities/fujitsu_sfx_extract.py` | Fujitsu SFX BIOS package (obfuscated CAB) | 7-Zip (required) |
| `FujitsuUpcExtract` | `biosutilities/fujitsu_upc_extract.py` | Fujitsu UPC EFI-compressed BIOS image | TianoCompress (required) |

**Sources:** [README.md:403-438](), [biosutilities/fujitsu_upc_extract.py:1-64]()

---

## FujitsuSfxExtract

### Purpose

`FujitsuSfxExtract` processes Fujitsu SFX BIOS self-extracting packages. These packages embed firmware components (e.g. SPI, BIOS/UEFI, EC, ME) and utilities (e.g. WinPhlash, `PHLASH.INI`) inside an obfuscated Microsoft CAB archive. The utility de-obfuscates the archive and delegates actual decompression to 7-Zip.

**Sources:** [README.md:403-419]()

### Format Detection (`check_format`)

Format detection for `FujitsuSfxExtract` is based on recognizing the Fujitsu SFX packaging signature within the input data. The check is intentionally lightweight and does not require invoking 7-Zip.

**Sources:** [biosutilities/fujitsu_sfx_extract.py]()

### Extraction Flow (`parse_format`)

**Diagram: FujitsuSfxExtract execution flow**

```mermaid
flowchart TD
    A["check_format()"] --> B{"SFX signature\ndetected?"}
    B -- "No" --> Z["return False"]
    B -- "Yes" --> C["parse_format()"]
    C --> D["De-obfuscate embedded CAB archive data"]
    D --> E["Write de-obfuscated CAB to extract_path"]
    E --> F["szip_decompress()\n(7-Zip extract)"]
    F --> G{"7-Zip\nsucceeded?"}
    G -- "No" --> Z2["return False"]
    G -- "Yes" --> H["Firmware and utility files\nwritten to extract_path"]
    H --> I["return True"]
```

**Sources:** [README.md:403-419](), [biosutilities/common/compression.py:63-81]()

### Requirements

| Dependency | Role |
|---|---|
| 7-Zip (`szip_decompress`) | Decompresses the extracted CAB archive |

**Sources:** [README.md:417-419]()

---

## FujitsuUpcExtract

### Purpose

`FujitsuUpcExtract` processes Fujitsu UPC BIOS images. These files carry a single EFI-compressed firmware payload. The utility detects the EFI compression header, then shells out to TianoCompress to decompress the payload to a `.bin` output file.

**Sources:** [biosutilities/fujitsu_upc_extract.py:17-63](), [README.md:421-437]()

### Format Detection (`check_format`)

Detection is a two-stage check, implemented in `FujitsuUpcExtract.check_format` [biosutilities/fujitsu_upc_extract.py:22-33]():

1. **Input type gate:**
   - If `input_object` is a file path (`str`): the file must be readable and its final suffix must be `.UPC` (case-insensitive).
   - If `input_object` is `bytes` or `bytearray`: the extension check is skipped; any byte buffer is provisionally accepted.
2. **EFI compression header validation:** regardless of how stage 1 resolved, `is_efi_compressed(in_object=self.input_object)` is called. This verifies:
   - Bytes `0x00–0x03` encode `size_compressed`.
   - Bytes `0x04–0x07` encode `size_decompressed`.
   - `size_compressed < size_decompressed` (the data is actually compressed).
   - `size_compressed + 0x8 == len(data)` (strict mode, no trailing padding).

**Diagram: FujitsuUpcExtract.check_format() decision logic**

```mermaid
flowchart TD
    START["check_format()"] --> T{"type(input_object)"}
    T -- "str" --> FR{"is_file_read()\nand suffix == .UPC?"}
    T -- "bytes / bytearray" --> EFI
    FR -- "No" --> RET_FALSE["return False"]
    FR -- "Yes" --> EFI["is_efi_compressed(input_object)\n[compression.py:96-110]"]
    EFI -- "False" --> RET_FALSE
    EFI -- "True" --> RET_TRUE["return True"]
```

**Sources:** [biosutilities/fujitsu_upc_extract.py:22-33](), [biosutilities/common/compression.py:96-110]()

### Extraction Flow (`parse_format`)

`FujitsuUpcExtract.parse_format` [biosutilities/fujitsu_upc_extract.py:36-63]() follows this sequence:

1. Call `make_dirs(in_path=self.extract_path)` to ensure the output directory exists.
2. Determine the input file path and base name for the output:
   - **File path input:** uses `path_name()` to get the filename; strips the `.UPC` suffix to form the base name.
   - **Bytes input:** sets base name to `'Fujitsu_UPC_Image'`; writes `self.input_buffer` to a temporary file `Fujitsu_UPC_Image.UPC` inside `extract_path`.
3. Set `output_path` to `<extract_path>/<base_name>.bin`.
4. Call `efi_decompress(in_path, out_path, padding=self.padding)` which invokes TianoCompress with the `--uefi` flag.
5. If a temporary input file was created in step 2, delete it with `delete_file()`.
6. Return the boolean result of `efi_decompress`.

**Diagram: FujitsuUpcExtract.parse_format() execution flow**

```mermaid
flowchart TD
    A["parse_format()"] --> B["make_dirs(extract_path)"]
    B --> C{"type(input_object)"}
    C -- "str (file path)" --> D["path_name(input_object)\nStrip .UPC suffix\ninput_path = input_object"]
    C -- "bytes / bytearray" --> E["input_name = Fujitsu_UPC_Image\nWrite self.input_buffer\nto extract_path/Fujitsu_UPC_Image.UPC\ninput_path = temp file"]
    D --> F["output_path = extract_path/input_name.bin"]
    E --> F
    F --> G["efi_decompress(input_path, output_path, padding)\n[compression.py:113-128]"]
    G --> H{"TianoCompress\nexited 0 and\noutput file size matches\nsize_decompressed?"}
    H -- "No" --> CLEANUP
    H -- "Yes" --> I["Decompressed .bin written\nto extract_path"]
    I --> CLEANUP
    CLEANUP{"input_path\n!= input_object?"}
    CLEANUP -- "Yes (temp file)" --> J["delete_file(input_path)"]
    CLEANUP -- "No" --> K
    J --> K["return efi_status (bool)"]
```

**Sources:** [biosutilities/fujitsu_upc_extract.py:36-63](), [biosutilities/common/compression.py:113-128]()

### EFI Decompression Detail

`efi_decompress` [biosutilities/common/compression.py:113-128]() constructs and runs the following command:

```
TianoCompress -d <in_path> -o <out_path> -q --uefi
```

Success is confirmed by two conditions:
- TianoCompress exit code is `0`.
- The output file exists, is readable, and its size on disk equals `size_decompressed` from the EFI header (bytes `0x04–0x07` of the input).

**Sources:** [biosutilities/common/compression.py:113-128](), [biosutilities/common/compression.py:84-93]()

### Requirements

| Dependency | Role |
|---|---|
| TianoCompress (`tiano_path()`) | Performs EFI/Tiano decompression of the UPC payload |

**Sources:** [README.md:433-438](), [biosutilities/common/compression.py:113-128]()

---

## Programmatic Usage

```python
from biosutilities.fujitsu_sfx_extract import FujitsuSfxExtract

sfx = FujitsuSfxExtract(input_object='/path/to/bios.sfx', extract_path='/path/to/output/')
if sfx.check_format():
    sfx.parse_format()
```

```python
from biosutilities.fujitsu_upc_extract import FujitsuUpcExtract

upc = FujitsuUpcExtract(input_object='/path/to/firmware.UPC', extract_path='/path/to/output/')
if upc.check_format():
    upc.parse_format()
```

When passing raw bytes for `FujitsuUpcExtract`, the `.UPC` extension check is bypassed but the EFI compression header is still verified:

```python
with open('/path/to/firmware.UPC', 'rb') as f:
    data = f.read()

upc = FujitsuUpcExtract(input_object=data, extract_path='/path/to/output/')
if upc.check_format():
    upc.parse_format()
```

**Sources:** [biosutilities/fujitsu_upc_extract.py:22-63](), [README.md:155-162]()

---

## Relationship to Other Utilities

Neither `FujitsuSfxExtract` nor `FujitsuUpcExtract` is invoked by any other utility in the project, and neither invokes any other utility class internally. They are fully standalone leaf utilities in the extraction graph.

**Diagram: Fujitsu utilities position in the utility graph**

```mermaid
flowchart LR
    MAIN["biosutilities.__main__.main()"]
    SFX["FujitsuSfxExtract\nfujitsu_sfx_extract.py"]
    UPC["FujitsuUpcExtract\nfujitsu_upc_extract.py"]
    SZIP["szip_decompress()\ncompression.py"]
    EFI["efi_decompress()\ncompression.py"]
    SZIP7Z["7-Zip"]
    TIANO["TianoCompress"]

    MAIN -->|"check_format()\nparse_format()"| SFX
    MAIN -->|"check_format()\nparse_format()"| UPC
    SFX --> SZIP --> SZIP7Z
    UPC --> EFI --> TIANO
```

**Sources:** [biosutilities/fujitsu_upc_extract.py:1-64](), [biosutilities/common/compression.py:51-81](), [biosutilities/common/compression.py:113-128]()

---

# Page: Insyde iFlash/iFdPacker Extractor

# Insyde iFlash/iFdPacker Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/insyde_ifd_extract.py](biosutilities/insyde_ifd_extract.py)

</details>



This page covers the `InsydeIfdExtract` utility, which handles Insyde iFlash update images and Insyde iFdPacker SFX archives. It describes the two supported container formats, the binary structures involved, the de-obfuscation and decompression pipeline, and the recursive extraction pattern.

For general information about the `BIOSUtility` base class contract (`check_format()`, `parse_format()`, constructor arguments), see [3.1](#3.1). For how `InsydeIfdExtract` is invoked from within `AmiUcpExtract`, see [4.1](#4.1).

---

## Overview

`InsydeIfdExtract` handles two distinct container formats produced by Insyde's firmware update toolchain:

| Format | Detection Pattern | Description |
|---|---|---|
| **iFlash** | `PAT_INSYDE_IFL` (`$_IFLASH` signature) | Structured image container with typed component payloads |
| **iFdPacker** | `PAT_INSYDE_SFX` | 7-Zip SFX archive, optionally obfuscated or password-protected |

A single input may contain both formats simultaneously. `parse_format()` attempts both extraction paths independently.

**External requirement:** 7-Zip (`7zz`, `7zzs`, or `7z`) must be available on `PATH` or in the `/external/` directory. It is only needed for iFdPacker inputs; iFlash-only inputs have no external dependencies.

Sources: [biosutilities/insyde_ifd_extract.py:1-105]()

---

## Supported Components (`INS_IFL_IMG`)

The `INS_IFL_IMG` class constant maps each 8-byte iFlash image tag to a human-readable component name and a default file extension.

| Tag | Component Name | Extension |
|---|---|---|
| `BIOSCER` | Certificate | `.bin` |
| `BIOSCR2` | Certificate 2nd | `.bin` |
| `BIOSIMG` | BIOS-UEFI | `.bin` |
| `DRV_IMG` | isflash | `.efi` |
| `EC_IMG` | Embedded Controller | `.bin` |
| `INI_IMG` | platform | `.ini` |
| `IOM_IMG` | IO Manageability | `.bin` |
| `ISH_IMG` | Integrated Sensor Hub | `.bin` |
| `ME_IMG` | Management Engine | `.bin` |
| `OEM_ID` | OEM Identifier | `.bin` |
| `PDT_IMG` | Platform Descriptor Table | `.bin` |
| `TBT_IMG` | Integrated Thunderbolt | `.bin` |

If a tag is not present in `INS_IFL_IMG`, the raw tag string is used as the component name, and the extension defaults to `bin`. The utility logs a notice for any unrecognised tags.

Sources: [biosutilities/insyde_ifd_extract.py:63-78]()

---

## `IflashHeader` Binary Structure

Each iFlash component is prefixed by a 24-byte `IflashHeader` (little-endian, packed).

**Diagram: `IflashHeader` field layout**

```mermaid
packet-beta
0-63: "Signature (8 bytes): $_IFLASH"
64-127: "ImageTag (8 bytes): component tag"
128-159: "TotalSize (4 bytes): total payload incl. padding"
160-191: "ImageSize (4 bytes): actual image data size"
```

| Field | Offset | Size | Description |
|---|---|---|---|
| `Signature` | `0x00` | 8 bytes | Fixed string `$_IFLASH` |
| `ImageTag` | `0x08` | 8 bytes | Component type identifier (see `INS_IFL_IMG`) |
| `TotalSize` | `0x10` | 4 bytes | Total component size from end of header, including alignment padding |
| `ImageSize` | `0x14` | 4 bytes | Actual image data size from end of header |

`TotalSize - ImageSize` gives the trailing padding length (`_get_padd_len()`). Image data starts immediately after the header at offset `0x18` (`INS_IFL_LEN`).

Sources: [biosutilities/insyde_ifd_extract.py:25-53]()

---

## Detection Logic (`check_format`)

**Diagram: `check_format` decision flow**

```mermaid
flowchart TD
    A["check_format()"] --> B["_insyde_iflash_detect(input_buffer)"]
    B --> C{"non-empty\nresult list?"}
    C -->|"yes"| Z1["return True"]
    C -->|"no"| D["PAT_INSYDE_SFX.search(input_buffer)"]
    D --> E{"match\nfound?"}
    E -->|"yes"| Z2["return True"]
    E -->|"no"| Z3["return False"]
```

`_insyde_iflash_detect()` scans the buffer for all `PAT_INSYDE_IFL` matches and validates each candidate header:

1. Remaining buffer from match start must exceed `INS_IFL_LEN` (24 bytes).
2. `TotalSize` and `ImageSize` must not be `0x0` or `0xFFFFFFFF`.
3. `TotalSize >= ImageSize`.
4. The declared payload must not extend beyond the buffer boundary.

Any candidate passing all four checks is appended to the result list.

Sources: [biosutilities/insyde_ifd_extract.py:82-128]()

---

## Extraction Pipeline (`parse_format`)

`parse_format()` runs both extraction paths sequentially. The combined return value is `True` if both paths report exit code `0`.

**Diagram: `parse_format` top-level orchestration**

```mermaid
flowchart TD
    PF["parse_format()"] --> IFL["_insyde_iflash_extract(\n  input_buffer,\n  extract_path,\n  padding\n)"]
    PF --> IFD["_insyde_packer_extract(\n  input_buffer,\n  extract_path / 'Insyde iFdPacker SFX',\n  padding\n)"]
    IFL --> C1["iflash_code"]
    IFD --> C2["ifdpack_code"]
    C1 --> R["return (iflash_code and ifdpack_code) == 0"]
    C2 --> R
```

Exit code semantics used internally:

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Extracted size mismatch |
| `125` | 7-Zip decompression failed |
| `126` | 7-Zip cannot open the archive |
| `127` | Format not detected (no-op) |

Sources: [biosutilities/insyde_ifd_extract.py:93-104]()

---

## iFlash Extraction (`_insyde_iflash_extract`)

For each validated `[offset, IflashHeader]` pair returned by `_insyde_iflash_detect()`:

1. Compute image bounds: `img_bgn = ifl_bgn + INS_IFL_LEN`, `img_end = img_bgn + ifl_hdr.ImageSize`.
2. Slice `img_bin = input_buffer[img_bgn:img_end]`.
3. Look up `ifl_hdr.get_image_tag()` in `INS_IFL_IMG`; fall back to raw tag and `bin` extension.
4. Construct output filename: `<ComponentName> [0x<start>-0x<end>].<ext>`.
5. Sanitise filename via `safe_name()` and write to `extract_path`.

`get_image_tag()` decodes `ImageTag` as UTF-8 and strips any leading or trailing `_` characters.

Sources: [biosutilities/insyde_ifd_extract.py:130-179]()

---

## iFdPacker Extraction (`_insyde_packer_extract`)

This path handles the 7-Zip SFX archive embedded in iFdPacker update executables.

**Diagram: `_insyde_packer_extract` pipeline**

```mermaid
flowchart TD
    A["PAT_INSYDE_SFX.search(input_buffer)"] --> B{"match?"}
    B -->|"no"| Z1["return 127"]
    B -->|"yes"| C["slice sfx_buffer from match_sfx.end() - 0x5"]
    C --> D{"first 5 bytes ==\n0x6EF4795F4E?"}
    D -->|"yes (obfuscated)"| E["de-obfuscate:\nbyte = byte//2 + (128 if byte%2 else 0)"]
    E --> F
    D -->|"no"| F["write sfx_buffer to\n'Insyde_iFdPacker_SFX.7z'"]
    F --> G{"UTF-16LE(INS_SFX_PWD)\nin input_buffer[:match_start]?"}
    G -->|"yes"| H["log password\npass -p<INS_SFX_PWD> to 7-Zip"]
    G -->|"no"| I["pass -p<INS_SFX_PWD> anyway\n(7-Zip ignores unused passwords)"]
    H --> J["is_szip_supported(sfx_path, args)"]
    I --> J
    J -->|"no"| Z2["return 126"]
    J -->|"yes"| K["szip_decompress(sfx_path, extract_path, ...)"]
    K -->|"fail"| Z3["return 125"]
    K -->|"success"| L["delete_file(sfx_path)"]
    L --> M["iterate path_files(extract_path)"]
    M --> N["InsydeIfdExtract(file, extract_folder(file), padding+16)"]
    N --> O{"check_format()?"}
    O -->|"yes"| P["parse_format() recursively"]
    O -->|"no"| Q["skip"]
    P --> R["accumulate exit_codes"]
    Q --> R
    R --> S["return sum(exit_codes)"]
```

### De-obfuscation

When the first 5 bytes of the candidate SFX buffer equal the sentinel `\x6E\xF4\x79\x5F\x4E`, the entire buffer is de-obfuscated in-place before writing to disk:

```
for each byte b at index i:
    sfx_buffer[i] = b // 2 + (128 if b % 2 != 0 else 0)
```

This reversal reconstructs the original 7-Zip stream. See [biosutilities/insyde_ifd_extract.py:194-200]() for the exact implementation.

### Password Handling

The known SFX password is stored as the class constant `INS_SFX_PWD`:

```
Y`t~i!L@i#t$U%h^s7A*l(f)E-d=y+S_n?i
```

Before calling `is_szip_supported()` or `szip_decompress()`, the utility checks whether the UTF-16LE encoding of `INS_SFX_PWD` appears in the bytes preceding the SFX match. If so, it logs the password explicitly. In all cases, the password is passed to 7-Zip via `-p<INS_SFX_PWD>`. 7-Zip silently ignores the flag if the archive is not password-protected.

### Recursive Processing

After successful SFX decompression, every file in `extract_path` is tested with a fresh `InsydeIfdExtract` instance. If `check_format()` returns `True`, `parse_format()` is called recursively. The nested extraction path is set to `extract_folder(sfx_file)`, which derives a sibling output directory from the extracted file's path. `padding` is incremented by 16 per nesting level.

Sources: [biosutilities/insyde_ifd_extract.py:181-238]()

---

## Module and Dependency Map

**Diagram: `InsydeIfdExtract` internal relationships**

```mermaid
flowchart LR
    subgraph "biosutilities/insyde_ifd_extract.py"
        IflashHeader["IflashHeader\n(ctypes.LittleEndianStructure)"]
        InsydeIfdExtract["InsydeIfdExtract\n(BIOSUtility)"]
        INS_IFL_IMG["INS_IFL_IMG\n(class constant)"]
        INS_SFX_PWD["INS_SFX_PWD\n(class constant)"]
        INS_IFL_LEN["INS_IFL_LEN\n(class constant)"]
    end

    subgraph "biosutilities/common/"
        PAT_INSYDE_IFL["PAT_INSYDE_IFL\npatterns.py"]
        PAT_INSYDE_SFX["PAT_INSYDE_SFX\npatterns.py"]
        is_szip_supported["is_szip_supported()\ncompression.py"]
        szip_decompress["szip_decompress()\ncompression.py"]
        safe_name["safe_name()\npaths.py"]
        make_dirs["make_dirs()\npaths.py"]
        delete_file["delete_file()\npaths.py"]
        path_files["path_files()\npaths.py"]
        extract_folder["extract_folder()\npaths.py"]
        ctypes_struct["ctypes_struct()\nstructs.py"]
    end

    subgraph "external"
        SZIP["7-Zip\n(7zz / 7zzs / 7z)"]
    end

    InsydeIfdExtract --> IflashHeader
    InsydeIfdExtract --> INS_IFL_IMG
    InsydeIfdExtract --> INS_SFX_PWD
    InsydeIfdExtract --> INS_IFL_LEN
    InsydeIfdExtract --> PAT_INSYDE_IFL
    InsydeIfdExtract --> PAT_INSYDE_SFX
    InsydeIfdExtract --> is_szip_supported
    InsydeIfdExtract --> szip_decompress
    InsydeIfdExtract --> safe_name
    InsydeIfdExtract --> make_dirs
    InsydeIfdExtract --> delete_file
    InsydeIfdExtract --> path_files
    InsydeIfdExtract --> extract_folder
    InsydeIfdExtract --> ctypes_struct
    szip_decompress --> SZIP
    is_szip_supported --> SZIP
    IflashHeader --> ctypes_struct
```

Sources: [biosutilities/insyde_ifd_extract.py:10-23](), [biosutilities/insyde_ifd_extract.py:55-81]()

---

## Programmatic Usage

```python
from biosutilities.insyde_ifd_extract import InsydeIfdExtract

extractor = InsydeIfdExtract(
    input_object='/path/to/insyde_update.bin',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

`input_object` may be a file path (`str`) or raw bytes (`bytes` / `bytearray`). No additional constructor arguments are defined beyond the three base class parameters (`input_object`, `extract_path`, `padding`).

Sources: [biosutilities/insyde_ifd_extract.py:55-104](), [README.md:439-455]()

---

## Nesting Context

`InsydeIfdExtract` appears as a nested target in two other utilities:

- **`AmiUcpExtract`** — when a UAF module is identified as an Insyde SFX payload, it is passed directly to `InsydeIfdExtract`. See [4.1](#4.1).
- **`InsydeIfdExtract` itself** — after iFdPacker SFX decompression, every extracted file is tested recursively through `check_format()` / `parse_format()`.

```mermaid
flowchart LR
    AmiUcpExtract["AmiUcpExtract"] -->|"Insyde SFX UAF module"| InsydeIfdExtract["InsydeIfdExtract"]
    InsydeIfdExtract -->|"SFX-extracted file\ncheck_format() == True"| InsydeIfdExtract
```

Sources: [biosutilities/insyde_ifd_extract.py:224-236]()

---

# Page: Panasonic BIOS Extractor

# Panasonic BIOS Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/fujitsu_upc_extract.py](biosutilities/fujitsu_upc_extract.py)
- [biosutilities/panasonic_bios_extract.py](biosutilities/panasonic_bios_extract.py)

</details>



## Purpose and Scope

This page documents `PanasonicBiosExtract`, the utility class responsible for parsing Panasonic BIOS Package executables and extracting their embedded firmware and utility components. It covers format detection, the multi-stage extraction pipeline (CAB, RCDATA/LZNT1, raw PE data), and the delegation path to `AmiPfatExtract` when an AMI PFAT payload is found in decompressed output.

For background on the `BIOSUtility` base class that `PanasonicBiosExtract` inherits from, see [3.1](#3.1). For details on the `AmiPfatExtract` utility that this extractor may delegate to, see [4.1](#4.1). For how external dependencies like 7-Zip and Python packages (`pefile`, `dissect.util`) are resolved, see [3.3](#3.3).

---

## Class Overview

| Item | Value |
|------|-------|
| Class | `PanasonicBiosExtract` |
| File | `biosutilities/panasonic_bios_extract.py` |
| Base class | `BIOSUtility` |
| `TITLE` | `'Panasonic BIOS Package Extractor'` |
| Required Python packages | `pefile`, `dissect.util` |
| Required external tools | 7-Zip |
| Optional arguments | None |

Sources: [biosutilities/panasonic_bios_extract.py:33-37]()

---

## Format Detection

`check_format()` identifies a Panasonic BIOS Package by inspecting the PE file description string embedded in the executable's version resources.

**Detection criteria:**
1. The input must parse successfully as a Windows PE file (via `ms_pe()`).
2. The PE file description, read via `ms_pe_desc()`, must equal one of two strings (case-insensitive):

| Constant | Value | Meaning |
|----------|-------|---------|
| `PAN_PE_DESC_UNP` | `'UNPACK UTILITY'` | Outer packaging executable |
| `PAN_PE_DESC_UPD` | `'BIOS UPDATE'` | Inner BIOS update executable |

Both description strings are matched at the top level, so either type of Panasonic executable is accepted as a valid input.

**Format detection flow:**

```mermaid
flowchart TD
    A["check_format()"] --> B["ms_pe(in_file=self.input_object, silent=True)"]
    B --> C{"PE parse\nsuccessful?"}
    C -->|"No"| D["return False"]
    C -->|"Yes"| E["ms_pe_desc(pe_file=pe_file, silent=True)"]
    E --> F{"desc.upper() in\n(PAN_PE_DESC_UNP,\nPAN_PE_DESC_UPD)?"}
    F -->|"No"| D
    F -->|"Yes"| G["return True"]
```

Sources: [biosutilities/panasonic_bios_extract.py:42-54]()

---

## Extraction Pipeline

`parse_format()` orchestrates a multi-stage extraction. The outer PE may contain an embedded CAB archive that itself holds the actual BIOS UPDATE executable. Once the correct PE is identified, firmware components are extracted from its RCDATA resources. A raw PE data fallback exists if no RCDATA is present.

**High-level extraction stages:**

```mermaid
flowchart TD
    PF["parse_format()"] --> A["ms_pe() — parse outer PE"]
    A --> B["_panasonic_cab_extract() — find and extract embedded CAB"]
    B --> C{"CAB contained\nBIOS UPDATE PE?"}
    C -->|"Yes"| D["ms_pe() — parse inner BIOS UPDATE PE\ndelete interim CAB-extracted file"]
    C -->|"No"| E["Use original PE"]
    D --> F["_panasonic_res_extract() — extract RCDATA resources"]
    E --> F
    F --> G{"RCDATA\nfound?"}
    G -->|"Yes"| H["return True"]
    G -->|"No"| I["_panasonic_img_extract() — extract raw PE data\n(fallback)"]
    I --> J["return bool(img_bin)"]
```

Sources: [biosutilities/panasonic_bios_extract.py:56-94]()

---

## Stage 1: CAB Archive Extraction — `_panasonic_cab_extract`

The outer Panasonic packaging executable often embeds a Microsoft CAB archive containing the actual BIOS UPDATE PE. This stage:

1. Reads the full input into bytes.
2. Searches for a CAB header using the compiled regex `PAT_MICROSOFT_CAB` (from `biosutilities/common/patterns.py`).
3. Reads the CAB size from bytes at offset `+0x8` to `+0xC` (little-endian `uint32`).
4. Writes the located CAB bytes to `CAB_[0xSTART-0xEND].cab` in the extract path.
5. Verifies the file is a valid archive using `is_szip_supported()`.
6. Decompresses the CAB with `szip_decompress()` (7-Zip), then deletes the intermediate `.cab` file.
7. Iterates all extracted files: if a file is a PE with description `'BIOS UPDATE'`, returns its path.

If no such PE is found, returns an empty string, and `parse_format()` continues with the original input PE.

Sources: [biosutilities/panasonic_bios_extract.py:105-143]()

---

## Stage 2: RCDATA Resource Extraction — `_panasonic_res_extract`

This is the primary extraction stage for firmware components. Panasonic BIOS UPDATE executables store firmware payloads as RCDATA entries (resource type ID `0xA`) in the PE resource directory.

**Procedure:**

1. Call `pe_file.parse_data_directories()` for `IMAGE_DIRECTORY_ENTRY_RESOURCE` to force parsing of resource structures (required when `fast_load` was used).
2. Iterate `pe_file.DIRECTORY_ENTRY_RESOURCE.entries`.
3. For each entry where `entry.struct.name == 'IMAGE_RESOURCE_DIRECTORY_ENTRY'` and `entry.struct.Id == 0xA` (RCDATA):
   - Read offset and size from `resource.directory.entries[0].data.struct`.
   - Extract raw bytes via `pe_file.get_data()`.
   - Attempt LZNT1 decompression.
   - Check decompressed output for AMI PFAT format; delegate if found.
   - Otherwise, detect output type and write to disk.

**LZNT1 decompression detail:**

- The compressed payload starts at offset `+0x8` of the RCDATA blob (skipping an 8-byte header).
- The expected decompressed size is read from bytes `[0x4:0x8]` of the blob (little-endian `uint32`).
- Decompression is performed via `dissect.util.compression.lznt1.decompress()`.
- If decompression fails or size mismatches, the raw blob is used as-is.

**Output type detection after decompression:**

| Condition | Extension |
|-----------|-----------|
| `is_ms_pe(res_raw)` returns `True` | `.exe` |
| Starts with `b'['` and ends with CRLF or LF | `.txt` (content is also printed to console) |
| Otherwise | `.bin` |

**Output file naming pattern:**

```
{pe_name} [0x{res_bgn:06X}-0x{res_end:06X}].{ext}
```

Sources: [biosutilities/panasonic_bios_extract.py:145-214]()

---

## Stage 3: AMI PFAT Delegation

When an RCDATA resource is successfully decompressed, the result is tested against `AmiPfatExtract.check_format()`. If the decompressed data is a valid AMI PFAT image, `AmiPfatExtract.parse_format()` is invoked with its own subdirectory under the current extract path.

```mermaid
flowchart LR
    RES["RCDATA decompressed bytes\n(res_raw)"] --> CHK["AmiPfatExtract.check_format()"]
    CHK -->|"True"| PFAT["AmiPfatExtract.parse_format()\nextract_path = pfat_dir"]
    CHK -->|"False"| SAVE["Detect type (exe/txt/bin)\nWrite to disk"]
```

The `pfat_dir` is a subdirectory named after the resource tag (`{pe_name} [0x{start}-0x{end}]`) inside the current `extract_path`.

Sources: [biosutilities/panasonic_bios_extract.py:187-213]()

---

## Stage 4: Fallback PE Data Extraction — `_panasonic_img_extract`

If no RCDATA entries are present (`_panasonic_res_extract` returns `False`), the utility falls back to extracting the raw firmware payload embedded directly in the PE image data.

**Byte range calculation:**

| Boundary | Source |
|----------|--------|
| Start (`img_bgn`) | `OPTIONAL_HEADER.BaseOfData + OPTIONAL_HEADER.SizeOfInitializedData` |
| End (`img_end`) | `IMAGE_DIRECTORY_ENTRY_SECURITY.VirtualAddress` if non-zero, else `len(pe_data)` |

The extracted bytes are written as `{pe_name} [0x{img_bgn:X}-0x{img_end:X}].bin`.

Returns `True` if any bytes were extracted, `False` otherwise.

Sources: [biosutilities/panasonic_bios_extract.py:216-244]()

---

## Internal Method Reference

The diagram below maps the extraction pipeline to concrete code entities in `panasonic_bios_extract.py`.

```mermaid
flowchart TD
    subgraph "PanasonicBiosExtract"
        CF["check_format()\n:42"]
        PF["parse_format()\n:56"]
        PKG["_panasonic_pkg_name()\n:96"]
        CAB["_panasonic_cab_extract()\n:105"]
        RES["_panasonic_res_extract()\n:145"]
        IMG["_panasonic_img_extract()\n:216"]
    end

    subgraph "External classes / functions"
        MSPE["ms_pe() — biosutilities/common/executables.py"]
        MSDESC["ms_pe_desc() — biosutilities/common/executables.py"]
        MSPESHOW["ms_pe_info_show() — biosutilities/common/executables.py"]
        ISMSPE["is_ms_pe() — biosutilities/common/executables.py"]
        CABPAT["PAT_MICROSOFT_CAB — biosutilities/common/patterns.py"]
        SZIP["szip_decompress() — biosutilities/common/compression.py"]
        ISSZIP["is_szip_supported() — biosutilities/common/compression.py"]
        LZNT1["lznt1.decompress() — dissect.util"]
        PFAT["AmiPfatExtract — biosutilities/ami_pfat_extract.py"]
    end

    CF --> MSPE
    CF --> MSDESC
    PF --> MSPE
    PF --> MSPESHOW
    PF --> PKG
    PF --> CAB
    PF --> RES
    PF --> IMG
    CAB --> CABPAT
    CAB --> ISSZIP
    CAB --> SZIP
    CAB --> MSPE
    CAB --> MSDESC
    RES --> LZNT1
    RES --> ISMSPE
    RES --> PFAT
```

Sources: [biosutilities/panasonic_bios_extract.py:1-31](), [biosutilities/panasonic_bios_extract.py:42-244]()

---

## Dependencies Summary

| Dependency | Type | Used in | Purpose |
|------------|------|---------|---------|
| `pefile` | Python package | `check_format`, `parse_format`, `_panasonic_res_extract`, `_panasonic_img_extract` | PE file parsing |
| `dissect.util.compression.lznt1` | Python package | `_panasonic_res_extract` | LZNT1 decompression of RCDATA payloads |
| 7-Zip (`7zz` / `7zzs` / `7z`) | External executable | `_panasonic_cab_extract` | CAB archive decompression |
| `PAT_MICROSOFT_CAB` | Internal regex | `_panasonic_cab_extract` | Locate embedded CAB header in PE bytes |
| `AmiPfatExtract` | Internal class | `_panasonic_res_extract` | Handle AMI PFAT payloads in RCDATA |

Sources: [biosutilities/panasonic_bios_extract.py:17-30](), [README.md:457-475]()

---

## Programmatic Usage

```python
from biosutilities.panasonic_bios_extract import PanasonicBiosExtract

extractor = PanasonicBiosExtract(
    input_object='/path/to/panasonic_bios_update.exe',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

The utility also accepts raw bytes as `input_object`. Note that `_panasonic_pkg_name()` only derives a display name when the input is a file path string; byte inputs will display an empty name in console output.

Sources: [biosutilities/panasonic_bios_extract.py:96-103](), [README.md:457-475]()

---

# Page: Phoenix TDK Extractor

# Phoenix TDK Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page documents `PhoenixTdkExtract`, the utility class responsible for parsing Phoenix Tools Development Kit (TDK) Packer executables and unpacking their embedded firmware and utility components. It covers format detection, base offset resolution, component extraction, and LZMA decompression support.

For the base class contract that all utility classes (including this one) implement, see [3.1](#3.1). For shared infrastructure modules (path helpers, compression wrappers, pattern constants), see [3.2](#3.2). For external dependency resolution, see [3.3](#3.3).

---

## Overview

Phoenix TDK Packer executables bundle firmware payloads (SPI/BIOS/UEFI images, EC firmware) and update utilities (e.g. WinFlash) into a PE-format Windows executable. The TDK data is embedded at a specific offset within the PE binary, and individual components may optionally be LZMA-compressed.

`PhoenixTdkExtract` is implemented in `biosutilities/phoenix_tdk_extract.py` and follows the standard `BIOSUtility` two-method contract: `check_format()` for detection and `parse_format()` for extraction.

**Key characteristics:**

| Property | Value |
|---|---|
| Class name | `PhoenixTdkExtract` |
| Source file | `biosutilities/phoenix_tdk_extract.py` |
| Input type | Phoenix TDK Packer PE executable |
| Required dependency | `pefile` Python package |
| Optional compression | LZMA (per-component) |
| Extra constructor arguments | None |

---

## Class in Context

**Diagram: PhoenixTdkExtract in the BIOSUtility hierarchy**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object: "str | bytes | bytearray"
        +extract_path: str
        +padding: int
        +check_format() bool
        +parse_format() bool
    }

    class PhoenixTdkExtract {
        "handles: Phoenix TDK Packer executables"
        "requires: pefile"
        "supports: LZMA-compressed components"
    }

    BIOSUtility <|-- PhoenixTdkExtract
```

Sources: `README.md` [README.md:477-493](), high-level system diagram 2.

---

## Format Detection — `check_format()`

`check_format()` determines whether the input is a valid Phoenix TDK Packer executable. Detection relies on two mechanisms working together:

1. **PE structure validation** — `pefile` is used to parse the input as a Windows PE executable. Non-PE inputs are rejected early.
2. **TDK signature pattern matching** — a compiled regex pattern searches for the Phoenix TDK marker within the binary data. This pattern-based approach was significantly optimized in version `v2.0_a6` to improve detection speed.

The method returns `True` only if both the PE structure and the TDK signature are confirmed.

**Diagram: check_format() detection flow in PhoenixTdkExtract**

```mermaid
flowchart TD
    IN["input_object\n(str path or bytes)"]
    PE["pefile.PE()\nparse as Windows PE"]
    PAT["regex pattern search\nfor Phoenix TDK marker"]
    FAIL1["return False"]
    FAIL2["return False"]
    OK["return True"]

    IN --> PE
    PE -->|"parse error"| FAIL1
    PE -->|"valid PE"| PAT
    PAT -->|"no match"| FAIL2
    PAT -->|"matched"| OK
```

Sources: `README.md` [README.md:477-493](), `CHANGELOG` [CHANGELOG:241-242](), [CHANGELOG:249-251]().

---

## Base Offset Detection

A critical step before extraction is locating the exact byte offset within the PE executable where the TDK data region begins. Phoenix TDK Packer images embed their payload at varying offsets depending on the revision and the size of the surrounding PE wrapper.

The CHANGELOG records two dedicated iterations for this logic:

- **v2.0_a5**: Initial implementation of base offset detection, which also improved handling of "weird images" with non-standard layouts ([CHANGELOG:263-265]()).
- **v2.0_a6**: Regex-based approach applied to dramatically accelerate offset resolution ([CHANGELOG:256-258]()).

The resolved base offset anchors all subsequent structure reads and component address calculations.

---

## Extraction — `parse_format()`

Once the base offset is resolved, `parse_format()` iterates over the TDK component table embedded in the executable and extracts each component to `extract_path`.

**Diagram: parse_format() extraction pipeline in PhoenixTdkExtract**

```mermaid
flowchart TD
    START["parse_format() called"]
    OFFSET["resolve TDK base offset\n(regex + PE parsing via pefile)"]
    TABLE["read component table\nat base offset"]
    LOOP["for each component entry"]
    META["read component metadata\n(name, offset, size, compression flag)"]
    LZMA["LZMA decompress\ncomponent data"]
    RAW["use raw\ncomponent data"]
    WRITE["write component file\nto extract_path"]
    DONE["return True"]

    START --> OFFSET
    OFFSET --> TABLE
    TABLE --> LOOP
    LOOP --> META
    META -->|"compressed"| LZMA
    META -->|"not compressed"| RAW
    LZMA --> WRITE
    RAW --> WRITE
    WRITE --> LOOP
    LOOP -->|"all components done"| DONE
```

Sources: `README.md` [README.md:484-486](), `CHANGELOG` [CHANGELOG:256-265]().

### Extracted Component Types

| Component category | Examples |
|---|---|
| Firmware | SPI image, BIOS/UEFI, EC firmware |
| Utilities | WinFlash and similar update tools |

---

## LZMA Compression Support

Individual components within a TDK Packer image may be LZMA-compressed. `PhoenixTdkExtract` detects the compression flag per component and decompresses as needed before writing output. No external executable is required for this step — LZMA decompression is handled within Python.

---

## Dependencies

| Dependency | Type | Purpose |
|---|---|---|
| `pefile` | Python package (required) | Parse the PE wrapper to validate format and assist with offset resolution |

`pefile` must be installed at version `2023.2.7`. It can be installed as part of the `biosutilities[pefile]` extras or directly:

```
pip install pefile==2023.2.7
```

No external executables (7-Zip, TianoCompress, etc.) are required by this utility.

Sources: `README.md` [README.md:492-493](), [README.md:27-28]().

---

## Usage

### CLI

```
biosutilities "/path/to/TDK_packer.exe" -o "/path/to/output/" -u PhoenixTdkExtract -e
```

### Programmatic

```python
from biosutilities.phoenix_tdk_extract import PhoenixTdkExtract

extractor = PhoenixTdkExtract(
    input_object='/path/to/TDK_packer.exe',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

`PhoenixTdkExtract` accepts no constructor arguments beyond the standard `input_object`, `extract_path`, and `padding` defined by `BIOSUtility`. See [3.1](#3.1) for the full base class contract and [2.2](#2.2) for all CLI flags.

Sources: `README.md` [README.md:148-162](), [README.md:176-218]().

---

## Version History (Selected)

| Version tag | Change |
|---|---|
| `v2.0_a4` | Initial addition of Phoenix TDK Packer Extractor |
| `v2.0_a5` | Added TDK base offset detection; improved handling of non-standard images |
| `v2.0_a6` | Regex-pattern approach applied to dramatically speed up base offset detection |
| `v2.0_a7` | Further pattern and detection improvements |

Sources: `CHANGELOG` [CHANGELOG:241-265]().

---

# Page: Portwell EFI Extractor

# Portwell EFI Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [biosutilities/ami_ucp_extract.py](biosutilities/ami_ucp_extract.py)
- [biosutilities/common/compression.py](biosutilities/common/compression.py)
- [biosutilities/common/paths.py](biosutilities/common/paths.py)
- [biosutilities/portwell_efi_extract.py](biosutilities/portwell_efi_extract.py)

</details>



This page documents `PortwellEfiExtract`, the utility that handles Portwell UEFI Unpacker EFI executables. It covers format detection, payload segmentation, file naming, and conditional EFI decompression. For general information on the `BIOSUtility` base class that all extractors share, see [3.1](#3.1). For the common compression and path utilities referenced here, see [3.2](#3.2).

---

## Overview

`PortwellEfiExtract` parses Portwell UEFI Unpacker EFI executables—typically distributed as a file named `Update.efi`—and extracts the firmware and utility components bundled inside. It supports all known Portwell UEFI Unpacker revisions (v1.1, v1.2, v2.0) and handles used, empty, and null payload slots, including payloads that are EFI/Tiano compressed.

**Requirements:**

| Dependency | Type | Role |
|---|---|---|
| `pefile` | Python package | Parse the PE/EFI executable header |
| `TianoCompress` | External executable | Decompress EFI/Tiano-compressed payload files |

No additional constructor arguments beyond the base class `input_object`, `extract_path`, and `padding` are accepted.

Sources: [biosutilities/portwell_efi_extract.py:1-30](), [README.md:495-512]()

---

## Format Structure

A Portwell EFI update executable is a standard Windows PE image (`MZ` header) whose payload data is appended **after** the PE image proper. The payload is divided into sequential chunks, each prefixed by a `<UU>` marker. Each chunk corresponds to a specific firmware or utility file, identified by its position index.

**Payload layout diagram:**

```mermaid
block-beta
    columns 1
    block:pe["PE Image (MZ Header ... SizeOfImage bytes)"]
        columns 1
        A["PE Header (MZ)"]
        B["PE Sections (.text, .data, ...)"]
    end
    block:payload["Appended Payload (after SizeOfImage)"]
        columns 1
        C["&lt;UU&gt; marker + File 0 data"]
        D["&lt;UU&gt; marker + File 1 data"]
        E["&lt;UU&gt; marker + File 2 data"]
        F["&lt;UU&gt; marker + File N data"]
    end
```

Sources: [biosutilities/portwell_efi_extract.py:84-95](), [biosutilities/portwell_efi_extract.py:72-78]()

---

## File Naming

Each payload slot is named by its index using the `FILE_NAMES` class constant. Any slot index not present in `FILE_NAMES` is written as `Unknown_N.bin` and a notice is printed.

| Index | Filename | Description |
|---|---|---|
| 0 | `Flash.efi` | EFI flash utility |
| 1 | `Fparts.txt` | Flash parts/configuration text |
| 2 | `Update.nsh` | EFI shell update script |
| 3 | `Temp.bin` | Temporary/auxiliary binary |
| 4 | `SaveDmiData.efi` | DMI data save utility |
| N | `Unknown_N.bin` | Unrecognised slot (with warning) |

Sources: [biosutilities/portwell_efi_extract.py:31-37](), [biosutilities/portwell_efi_extract.py:136-143]()

---

## Detection and Extraction Flow

**Detection and extraction sequence:**

```mermaid
flowchart TD
    A["check_format()"] --> B["_get_portwell_pe(input_buffer)"]
    B --> B1["ms_pe(in_buffer)\npefile.PE parse"]
    B1 --> B2["pe_data = in_buffer[SizeOfImage:]"]
    B2 --> C{"PAT_MICROSOFT_MZ\nmatches first 2 bytes?"}
    C -- "No" --> FAIL["return False"]
    C -- "Yes" --> D{"PAT_PORTWELL_EFI\nmatches first 4 bytes\nof pe_data?"}
    D -- "No" --> FAIL
    D -- "Yes" --> PASS["return True"]

    P["parse_format()"] --> P1["_get_portwell_pe(input_buffer)"]
    P1 --> P2["_get_unpacker_tag(input_buffer, pe_file)"]
    P2 --> P3["PAT_PORTWELL_EFI.finditer(pe_data)\nbuild efi_list"]
    P3 --> P4["slice pe_data into efi_files chunks"]
    P4 --> P5["_parse_efi_files(extract_path, efi_files, padding)"]
```

Sources: [biosutilities/portwell_efi_extract.py:39-82]()

---

## Key Code Entities

**Class and method map:**

```mermaid
classDiagram
    class PortwellEfiExtract {
        +TITLE: str
        +FILE_NAMES: dict[int, str]
        +check_format() bool
        +parse_format() bool
        -_get_portwell_pe(in_buffer) tuple
        -_get_unpacker_tag(input_buffer, pe_file) str
        -_parse_efi_files(extract_path, efi_files, padding) None
    }
    class BIOSUtility {
        +input_object: str | bytes | bytearray
        +extract_path: str
        +padding: int
        +check_format() bool
        +parse_format() bool
    }
    BIOSUtility <|-- PortwellEfiExtract
```

Sources: [biosutilities/portwell_efi_extract.py:26-163]()

---

## Method Reference

### `check_format()`

[biosutilities/portwell_efi_extract.py:39-55]()

1. Calls `_get_portwell_pe()` with `self.input_buffer`. If this raises an exception (e.g. not a valid PE), returns `False`.
2. Applies `PAT_MICROSOFT_MZ` to the first two bytes of `self.input_buffer` to confirm the MZ signature.
3. Applies `PAT_PORTWELL_EFI` to the first four bytes of the post-PE data (`pe_data`) to confirm the `<UU>` Portwell marker.
4. Returns `True` only when both patterns match.

---

### `parse_format()`

[biosutilities/portwell_efi_extract.py:57-82]()

1. Creates the output directory via `make_dirs`.
2. Calls `_get_portwell_pe()` to obtain the parsed PE object and the trailing payload bytes.
3. Calls `_get_unpacker_tag()` to extract the UEFI Unpacker version string from the `.data` PE section and prints it.
4. Uses `PAT_PORTWELL_EFI.finditer(pe_data)` to locate every `<UU>` delimiter. Each chunk is sliced as `pe_data[match.end() : next_match.start()]`.
5. Passes the collected chunks to `_parse_efi_files()`.

---

### `_get_portwell_pe(in_buffer)` *(static)*

[biosutilities/portwell_efi_extract.py:84-95]()

- Calls `ms_pe(in_buffer, silent=True)` from `biosutilities/common/executables.py` to parse the PE file using `pefile`.
- Slices the post-image payload as `in_buffer[pe_file.OPTIONAL_HEADER.SizeOfImage:]`.
- Returns `(pe_file, pe_data)`.

---

### `_get_unpacker_tag(input_buffer, pe_file)` *(static)*

[biosutilities/portwell_efi_extract.py:97-127]()

- Iterates over `pe_file.sections`.
- Finds the section whose `Name` starts with `b'.data'`.
- Decodes the raw section bytes as UTF-16 (ignoring errors).
- Searches for the literal string `'UEFI Unpacker'` and reads forward until a `=` character to capture the version string (e.g. `UEFI Unpacker v2.0`).
- Returns a cleaned, printable tag string.

---

### `_parse_efi_files(extract_path, efi_files, padding)`

[biosutilities/portwell_efi_extract.py:129-163]()

For each `(file_index, file_data)` pair in `efi_files`:

1. **Skip** if `file_data` is `b''` or `b'NULL'` (empty/unused slot).
2. **Name** the file using `FILE_NAMES.get(file_index, f'Unknown_{file_index}.bin')`.
3. **Write** raw `file_data` to `os.path.join(extract_path, safe_name(file_name))`.
4. **Decompress** if `is_efi_compressed(file_data)` returns `True`:
   - Rename the written file to `<name>.temp`.
   - Call `efi_decompress(in_path=file_path_temp, out_path=file_path)`.
   - On success, delete the `.temp` file via `delete_file`.

**EFI decompression sub-flow:**

```mermaid
flowchart TD
    A["file_data written to file_path"] --> B{"is_efi_compressed\n(file_data)?"}
    B -- "No" --> DONE["file kept as-is"]
    B -- "Yes" --> C["rename_file(file_path -> file_path_temp)"]
    C --> D["efi_decompress(file_path_temp, file_path)"]
    D -- "success" --> E["delete_file(file_path_temp)"]
    D -- "failure" --> F["temp file retained"]
    E --> DONE
```

Sources: [biosutilities/portwell_efi_extract.py:129-163](), [biosutilities/common/compression.py:96-128]()

---

## Dependencies and Patterns

| Symbol | Module | Role |
|---|---|---|
| `PAT_MICROSOFT_MZ` | `biosutilities.common.patterns` | Regex matching the `MZ` PE magic bytes |
| `PAT_PORTWELL_EFI` | `biosutilities.common.patterns` | Regex matching the `<UU>` Portwell payload delimiter |
| `ms_pe` | `biosutilities.common.executables` | Wraps `pefile.PE` to parse a PE image from a buffer |
| `is_efi_compressed` | `biosutilities.common.compression` | Validates EFI/Tiano compression header |
| `efi_decompress` | `biosutilities.common.compression` | Invokes `TianoCompress -d` to decompress |
| `make_dirs` | `biosutilities.common.paths` | Creates output directory tree |
| `safe_name` | `biosutilities.common.paths` | Sanitizes a filename for safe filesystem use |
| `rename_file` | `biosutilities.common.paths` | Renames a file on disk |
| `delete_file` | `biosutilities.common.paths` | Deletes a file if it exists |

Sources: [biosutilities/portwell_efi_extract.py:10-24](), [biosutilities/common/compression.py:96-128]()

---

## Programmatic Usage

```python
from biosutilities.portwell_efi_extract import PortwellEfiExtract

extractor = PortwellEfiExtract(
    input_object='/path/to/Update.efi',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

Or using the CLI:

```text
biosutilities "/path/to/Update.efi" -o "/path/to/output/" -u PortwellEfiExtract -e
```

Sources: [README.md:495-512](), [biosutilities/portwell_efi_extract.py:26-82]()

---

# Page: Toshiba COM Extractor

# Toshiba COM Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/common/externals.py](biosutilities/common/externals.py)

</details>



This page covers the `ToshibaComExtract` utility: its purpose, format detection logic, external dependency, and the execution flow from format check through extraction. For general information on the `BIOSUtility` base class contract that all utilities share, see [3.1](#3.1). For how external tool paths are resolved at runtime, see [3.3](#3.3).

---

## Overview

`ToshibaComExtract` parses Toshiba BIOS COM images and extracts their raw or compressed SPI/BIOS/UEFI firmware component. It is implemented as a thin Python wrapper around the external [ToshibaComExtractor](https://github.com/LongSoft/ToshibaComExtractor) binary (`comextract`). The utility handles format detection internally via byte-pattern matching, then delegates all actual extraction work to the external tool.

The output is a single firmware component directly usable by end users.

---

## Format Detection

Detection is **pattern-based only** — file extension is not considered. This was intentionally changed in version `4.0` (see CHANGELOG entry `24.06.17`: *"Improved Toshiba COM detection (pattern only, no file extension)"*).

The `check_format()` method scans the input object's bytes for the byte signature characteristic of Toshiba BIOS COM images. If the pattern is found, the input is considered a supported format.

**Detection flow:**

```mermaid
flowchart TD
    A["check_format()"] --> B["Read input bytes"]
    B --> C{"Pattern match\nfound in data?"}
    C -->|"Yes"| D["Return True"]
    C -->|"No"| E["Return False"]
```

Sources: [README.md:514-531](), [CHANGELOG:113-117]()

---

## Extraction Flow

Once `check_format()` returns `True`, `parse_format()` executes extraction by invoking the `comextract` binary as a subprocess.

**Execution sequence:**

```mermaid
sequenceDiagram
    participant C as "Caller"
    participant U as "ToshibaComExtract"
    participant E as "comextract_path()"
    participant X as "comextract binary"

    C->>U: "parse_format()"
    U->>E: "comextract_path()"
    E-->>U: "resolved path to comextract"
    U->>X: "subprocess call(comextract, input, output)"
    X-->>U: "exit code"
    U-->>C: "bool (success/failure)"
```

Sources: [biosutilities/common/externals.py:62-65](), [README.md:514-531]()

---

## Class and Module Map

```mermaid
classDiagram
    class BIOSUtility {
        +input_object: "str | bytes | bytearray"
        +extract_path: str
        +padding: int
        +check_format() bool
        +parse_format() bool
    }

    class ToshibaComExtract {
        +check_format() bool
        +parse_format() bool
    }

    BIOSUtility <|-- ToshibaComExtract

    class comextract_path {
        <<function>>
        "biosutilities/common/externals.py"
        +returns: str
    }

    class get_external_path {
        <<function>>
        "biosutilities/common/externals.py"
        +cmd: "str | list | tuple"
        +returns: str
    }

    ToshibaComExtract ..> comextract_path : "calls to resolve binary"
    comextract_path ..> get_external_path : "delegates with cmd=['comextract','ComExtract']"
```

Sources: [biosutilities/common/externals.py:62-65](), [biosutilities/common/externals.py:23-36]()

---

## External Dependency: `comextract`

`ToshibaComExtract` has one required external dependency.

| Property | Value |
|---|---|
| Tool name | ToshibaComExtractor |
| Executable (Windows) | `comextract.exe` |
| Executable (Linux/macOS) | `comextract` |
| Search names | `comextract`, `ComExtract` |
| Resolution function | `comextract_path()` in `biosutilities/common/externals.py` |
| Source repository | `https://github.com/LongSoft/ToshibaComExtractor` |
| Linux note | Must be compiled from source; no pre-built binary available |

The `comextract_path()` function [biosutilities/common/externals.py:62-65]() calls `get_external_path()` with `cmd=['comextract', 'ComExtract']`. That function searches, in order:

1. The `external/` directory at the project root (i.e., `biosutilities/external/`)
2. The system `PATH` environment variable

If neither location yields a readable executable, an `OSError` is raised and extraction cannot proceed.

Sources: [biosutilities/common/externals.py:62-65](), [biosutilities/common/externals.py:23-36](), [README.md:73-75]()

---

## Arguments and Requirements Summary

| Item | Detail |
|---|---|
| Module | `biosutilities/toshiba_com_extract.py` |
| Class | `ToshibaComExtract` |
| Additional constructor arguments | None |
| `input_object` | Path to a Toshiba BIOS COM file, or its bytes |
| `extract_path` | Directory where the extracted firmware component is written |
| `padding` | Optional indent padding (inherited from `BIOSUtility`) |
| Required external tool | `comextract` / `comextract.exe` |
| Required Python packages | None |

Sources: [README.md:514-531](), [README.md:176-198]()

---

## Usage Example

```python
from biosutilities.toshiba_com_extract import ToshibaComExtract

extractor = ToshibaComExtract(
    input_object='/path/to/bios.com',
    extract_path='/path/to/output/'
)

if extractor.check_format():
    extractor.parse_format()
```

For programmatic usage patterns common to all utilities, see [2.3](#2.3).

Sources: [README.md:154-162](), [README.md:514-531]()

---

# Page: VAIO Package Extractor

# VAIO Package Extractor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page documents `VaioPackageExtract`, the BIOSUtilities extraction utility for VAIO Packaging Manager archives. It covers format detection, the de-obfuscation and unlock mechanisms, the extraction flow, and the external dependencies required.

For the base class contract that all extraction utilities share, see [3.1](#3.1). For the full list of extraction utilities and the nested-extraction pattern, see [4](#4). For information on how 7-Zip is located at runtime, see [3.3](#3.3).

---

## Overview

`VaioPackageExtract` handles VAIO Packaging Manager executables, which bundle firmware and driver components into obfuscated Microsoft CAB archives embedded inside a Windows PE executable. The utility:

- Detects VAIO Packaging Manager executables by format signature.
- Attempts direct extraction of the embedded obfuscated CAB archive via 7-Zip.
- If direct extraction fails, de-obfuscates and applies an unlock value to make the executable run on non-VAIO systems, then delegates extraction.
- Supports obfuscated unlock values in addition to obfuscated archive data.

The extracted output includes firmware images (SPI/BIOS/UEFI, EC, ME), flashing utilities (e.g. WBFLASH), and drivers (audio, video, etc.).

**Sources:** [README.md:532-548]()

---

## Supported Content Types

| Category | Examples |
|---|---|
| Firmware | SPI, BIOS/UEFI, EC, ME images |
| Flash Utilities | WBFLASH and related tools |
| Drivers | Audio, video, and other device drivers |

**Sources:** [README.md:538-541]()

---

## Class Location and Inheritance

The utility lives in `biosutilities/vaio_package_extract.py` and follows the standard `BIOSUtility` subclass pattern.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object: "str | bytes | bytearray"
        +extract_path: str
        +padding: int
        +check_format() bool
        +parse_format() bool
    }

    class VaioPackageExtract {
        +check_format() bool
        +parse_format() bool
    }

    BIOSUtility <|-- VaioPackageExtract
```

**Sources:** [README.md:532-548](), [README.md:155-162]()

---

## External Dependencies

| Dependency | Type | Role | Required? |
|---|---|---|---|
| 7-Zip (`7zz`, `7zzs`, `7z`) | External executable | Extraction of embedded CAB archives | Required |

7-Zip must be available on `PATH` or placed in the `biosutilities/external/` directory. The path is resolved at runtime via `get_external_path()` in `biosutilities/common/externals.py`. See [3.3](#3.3) for the full resolution mechanism.

**Sources:** [README.md:544-548](), [README.md:43-67]()

---

## Extraction Flow

**Overall processing flow diagram:**

```mermaid
flowchart TD
    IN["input_object\n(VAIO Packaging Manager executable)"]

    CF["check_format()\ndetect VAIO Packaging Manager signature"]

    CF -->|"not VAIO format"| FAIL["return False"]
    CF -->|"format confirmed"| PF["parse_format()"]

    PF --> DIRECT["attempt direct CAB extraction\nvia szip_decompress() with 7-Zip"]

    DIRECT -->|"extraction succeeds"| OUT["extracted firmware,\nutilities, and drivers"]
    DIRECT -->|"extraction fails"| DEOBF["de-obfuscate embedded CAB\nand/or unlock value"]

    DEOBF --> UNLOCK["apply unlock to executable\n(enable run on non-VAIO systems)"]
    UNLOCK --> RETRY["retry extraction\nvia szip_decompress() with 7-Zip"]

    RETRY -->|"succeeds"| OUT
    RETRY -->|"fails"| ERR["log error, return False"]

    IN --> CF
```

**Sources:** [README.md:538-541](), [README.md:532-548]()

---

## Format Detection (`check_format`)

`check_format()` inspects the input object to determine whether it is a VAIO Packaging Manager executable. Detection is signature-based, identifying the characteristic markers of the VAIO Packaging Manager PE format.

If the input does not match the expected format, `check_format()` returns `False` and no extraction is attempted.

**Sources:** [README.md:206-212](), [README.md:532-548]()

---

## De-Obfuscation and Unlock Mechanism

VAIO Packaging Manager executables use two layers of protection that the utility handles:

**Obfuscated CAB archives**

The Microsoft CAB archive embedded in the executable has its bytes transformed (obfuscated). `VaioPackageExtract` reverses this transformation before passing the data to 7-Zip. The de-obfuscation algorithm saw a major performance improvement in v2.0 (up to ×13 faster), indicating a bulk byte transformation approach rather than byte-by-byte processing.

**Obfuscated unlock values**

A separate unlock value controls whether the Packaging Manager executable will run on non-VAIO hardware. When the unlock value itself is obfuscated, the utility de-obfuscates it as well before applying it.

**Unlock flow:**

```mermaid
flowchart LR
    EXE["VAIO Packaging Manager\nexecutable (PE)"]

    subgraph deobf["De-obfuscation layer"]
        CABDEOBF["de-obfuscate CAB\narchive bytes"]
        UNLKDEOBF["de-obfuscate\nunlock value"]
    end

    subgraph unlock["Unlock layer"]
        APPLY["apply unlock value\nto executable"]
    end

    subgraph extract["Extraction layer"]
        SZIP["szip_decompress()\n7-Zip"]
    end

    EXE --> CABDEOBF
    EXE --> UNLKDEOBF
    UNLKDEOBF --> APPLY
    APPLY --> SZIP
    CABDEOBF --> SZIP
    SZIP --> FILES["firmware, utilities,\ndrivers"]
```

**Sources:** [README.md:538-541](), [CHANGELOG:14-15](), [CHANGELOG:454-455]()

---

## Common Infrastructure Used

`VaioPackageExtract` relies on the shared modules in `biosutilities/common/`. The table below maps each dependency to its role in this utility.

| Module | Relevant symbol(s) | Role |
|---|---|---|
| `biosutilities/common/compression.py` | `szip_decompress()`, `is_szip_supported()` | CAB archive extraction via 7-Zip |
| `biosutilities/common/externals.py` | `get_external_path()`, `szip_path()` | Locate the 7-Zip binary |
| `biosutilities/common/paths.py` | `safe_name()`, `make_dirs()`, `delete_dirs()` | Output directory and file management |
| `biosutilities/common/patterns.py` | `PAT_MICROSOFT_CAB` (and VAIO-specific patterns) | Format and embedded archive detection |

For full documentation of these modules, see [3.2](#3.2).

**Sources:** [README.md:532-548](), [README.md:44-67]()

---

## Usage

### CLI

```text
# Auto-detect mode
biosutilities "/path/to/VaioUpdate.exe" -o "/path/to/output/"

# Target this utility explicitly
biosutilities "/path/to/VaioUpdate.exe" -o "/path/to/output/" -u VaioPackageExtract -e
```

### Programmatic

```python
from biosutilities.vaio_package_extract import VaioPackageExtract

vaio = VaioPackageExtract(
    input_object='/path/to/VaioUpdate.exe',
    extract_path='/path/to/output/'
)

if vaio.check_format():
    vaio.parse_format()
```

Both `input_object` and `extract_path` are required. `input_object` accepts a file path string, `bytes`, or `bytearray`. See [3.1](#3.1) for the full argument specification and [2.3](#2.3) for more programmatic usage examples.

**Sources:** [README.md:96-162](), [README.md:532-548]()

---

## Version History (Selected)

| Version / Date | Notable change |
|---|---|
| v1.0 (2019-02-03) | Initial release |
| v2.0 (2020-06-26) | De-obfuscation up to ×13 faster; improved unlock procedure |
| v3.0_a4 (2022-06-02) | Integrated into unified BIOSUtilities package |
| 24.10.29 | Fixed input name detection |

**Sources:** [CHANGELOG:14-15](), [CHANGELOG:247-248](), [CHANGELOG:451-456](), [CHANGELOG:516-517]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [biosutilities/__init__.py](biosutilities/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



This page covers the project's packaging metadata, versioning scheme, dependency management, external executable conventions, development tooling, and license. For information about how external executables are located and invoked at runtime, see [External Dependencies](#3.3). For installation instructions, see [Installation](#2.1).

---

## Package Metadata

The project is packaged using **setuptools** and defined entirely in `pyproject.toml`. The package name is `biosutilities`.

### Build System

[pyproject.toml:1-3]()

```
build-backend = "setuptools.build_meta"
requires = ["setuptools >= 61.0"]
```

Package discovery is restricted to the `biosutilities` namespace and its sub-packages:

[pyproject.toml:47-48]()

```
[tool.setuptools.packages.find]
include = ["biosutilities*"]
```

### Project Metadata Summary

| Field | Value |
|---|---|
| `name` | `biosutilities` |
| `license` | `BSD-2-Clause-Patent` |
| `requires-python` | `>= 3.10` |
| `version` (source) | `biosutilities.__version__` (dynamic) |
| `description` | Various BIOS Utilities for Modding/Research |

Sources: [pyproject.toml:1-55]()

---

## Versioning

The project uses **CalVer** (Calendar Versioning). The version string is defined in a single location:

[biosutilities/__init__.py:1-8]()

```
__version__ = '25.07.01'
```

The format is `YY.MM.DD`. `pyproject.toml` reads this value dynamically rather than duplicating it:

[pyproject.toml:50-51]()

```
[tool.setuptools.dynamic]
version = {attr = "biosutilities.__version__"}
```

This means bumping the version requires only editing `biosutilities/__init__.py`.

**Version flow diagram:**

```mermaid
flowchart LR
    A["biosutilities/__init__.py\n__version__ = '25.07.01'"]
    B["pyproject.toml\nversion = {attr = 'biosutilities.__version__'}"]
    C["installed package metadata\nbiosutilities-25.07.01"]

    A -->|"read at build time"| B
    B -->|"produces"| C
```

Sources: [biosutilities/__init__.py:1-8](), [pyproject.toml:50-51]()

---

## CLI Entrypoint

The installed `biosutilities` command maps directly to `biosutilities.__main__:main`:

[pyproject.toml:53-54]()

```
[project.scripts]
biosutilities = "biosutilities.__main__:main"
```

This is one of the two user-facing entry points. For full CLI documentation, see [CLI Usage](#2.2).

Sources: [pyproject.toml:53-54]()

---

## Python Dependencies

Dependencies are declared in two ways: via `pyproject.toml` (canonical, for packaging) and `requirements.txt` (convenience, for direct installs).

### Runtime Dependencies

All runtime Python dependencies are **optional extras**. There are no mandatory third-party packages.

| Extra name | Package | Version | Used by |
|---|---|---|---|
| `pefile` | `pefile` | `== 2023.2.7` | `AmiUcpExtract`, `PanasonicBiosExtract`, `PortwellEfiExtract` |
| `lznt1` | `dissect.util` | `== 3.20` | `PanasonicBiosExtract` |

Install with extras:

```
pip install biosutilities[pefile,lznt1]
```

[pyproject.toml:36-38]()

### requirements.txt

[requirements.txt:1-2]()

The `requirements.txt` file pins both optional packages for environments that install dependencies directly rather than through `pip install` with extras. Its contents are equivalent to `biosutilities[pefile,lznt1]`.

Sources: [pyproject.toml:36-38](), [requirements.txt:1-2]()

---

## External Executables

Several utility classes depend on external binary executables (7-Zip, TianoCompress, UEFIFind, UEFIExtract, ToshibaComExtractor). These are **not Python packages** and are not managed by pip.

### Placement Convention

Executables can be placed in one of two locations, searched in order at runtime:

1. **System `PATH`** — any directory on the operating system's executable search path.
2. **`/external/` directory** — a directory named `external` at the project root.

The `/external/` directory is explicitly excluded from version control:

[.gitignore:3-4]()

```
/biosutilities/external/
/external/
```

Both paths are gitignored, so executables placed there are never accidentally committed.

**External executable resolution diagram:**

```mermaid
flowchart TD
    U["utility subclass\n(e.g. AwardBiosExtract)"]
    F["biosutilities/common/externals.py\nget_external_path()"]
    P["system PATH"]
    E["/external/ directory\n(project root, gitignored)"]
    R["resolved executable path\n(str or None)"]

    U -->|"calls e.g. szip_path()"| F
    F -->|"search 1"| P
    F -->|"search 2"| E
    P -->|"found"| R
    E -->|"found"| R
    F -->|"not found → None"| R
```

For the full list of which utilities require which executables and how `get_external_path()` works, see [External Dependencies](#3.3).

Sources: [.gitignore:3-4]()

---

## Development Tooling

Development dependencies are listed separately from runtime dependencies.

### requirements-dev.txt

[requirements-dev.txt:1-2]()

| Tool | Version | Purpose |
|---|---|---|
| `mypy` | `1.16.1` | Static type checking |
| `pylint` | `3.3.7` | Linting and code quality |

Neither tool is referenced in `pyproject.toml`; they are development-only utilities and are not part of the installed package or its extras.

To install development tools:

```
pip install -r requirements-dev.txt
```

A `.mypy_cache/` directory is produced by mypy runs and is gitignored:

[.gitignore:2]()

Sources: [requirements-dev.txt:1-2](), [.gitignore:1-6]()

---

## Dependency Relationship Overview

```mermaid
flowchart TD
    subgraph "pyproject.toml"
        OPT1["optional: pefile\npefile == 2023.2.7"]
        OPT2["optional: lznt1\ndissect.util == 3.20"]
        ENTRY["project.scripts\nbiosutilities = biosutilities.__main__:main"]
        VER["version\n{attr = biosutilities.__version__}"]
    end

    subgraph "requirements.txt"
        REQ1["pefile==2023.2.7"]
        REQ2["dissect.util==3.20"]
    end

    subgraph "requirements-dev.txt"
        DEV1["mypy==1.16.1"]
        DEV2["pylint==3.3.7"]
    end

    subgraph "biosutilities/__init__.py"
        VSTR["__version__ = '25.07.01'"]
    end

    VSTR -->|"read by"| VER
    OPT1 -.->|"mirrors"| REQ1
    OPT2 -.->|"mirrors"| REQ2
```

Sources: [pyproject.toml:1-55](), [requirements.txt:1-2](), [requirements-dev.txt:1-2](), [biosutilities/__init__.py:8]()

---

## License

The project is released under **BSD-2-Clause-Patent**.

[LICENSE:1-19]()

This license combines the two-clause BSD license with a patent grant. The key terms are:

- **BSD-2-Clause**: Redistribution (source or binary) is permitted with attribution. No warranty is provided.
- **Patent grant**: Each copyright holder grants a perpetual, worldwide, royalty-free, irrevocable patent license to anyone receiving rights under this license, covering patent claims necessarily infringed by their contribution.

The license file is referenced explicitly in `pyproject.toml`:

[pyproject.toml:7-8]()

```
license = "BSD-2-Clause-Patent"
license-files = ["LICENSE"]
```

Copyright years: 2018–2025 (code); 2019–2025 (license file).

Sources: [LICENSE:1-19](), [pyproject.toml:7-8](), [biosutilities/__init__.py:4-6]()

---

## Python Version Support

[pyproject.toml:23-34]()

| Python Version | Supported |
|---|---|
| 3.10 | ✓ |
| 3.11 | ✓ |
| 3.12 | ✓ |
| 3.13 | ✓ |

Supported operating systems: Windows, Linux, macOS.

Sources: [pyproject.toml:23-34]()