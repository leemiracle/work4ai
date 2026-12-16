<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/BIOSUtilities · page 2 Getting Started · fetched 2026-11-16 -->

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

