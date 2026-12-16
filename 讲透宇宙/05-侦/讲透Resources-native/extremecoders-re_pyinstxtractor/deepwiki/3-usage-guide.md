<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 3 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyinstxtractor.py](pyinstxtractor.py)

</details>



This guide provides comprehensive instructions for using PyInstXtractor to extract contents from PyInstaller-generated executables. For installation details, see [Installation and Setup](#2).

## Basic Usage

PyInstXtractor is a command-line tool designed to extract the contents of PyInstaller-generated executables. The script is compatible with both Python 2.x and 3.x [pyinstxtractor.py:53]().

```bash
$ python pyinstxtractor.py <filename>
```

Where `<filename>` is the path to the PyInstaller-generated executable. For detailed command-line arguments and interface behavior, see [Command-line Interface](#3.1).

### Workflow Diagram

The following diagram illustrates the high-level workflow from the input executable to the final source code recovery.

```mermaid
flowchart TD
    EXE["PyInstaller Executable"] --> RUN["python pyinstxtractor.py <filename>"]
    RUN --> DIR["<filename>_extracted/ Directory Created"]
    DIR --> PYC["Fixed .pyc Files"]
    DIR --> PYZ_DIR["PYZ-00.pyz_extracted/ Sub-directory"]
    PYC --> DEC["Python Decompiler (Uncompyle6 / Decompyle++)"]
    PYZ_DIR --> DEC
    DEC --> SRC["Original Python Source Code"]

    subgraph "PyInstXtractor Core"
    RUN
    DIR
    PYZ_DIR
    end
```
Sources: [pyinstxtractor.py:24-28](), [pyinstxtractor.py:447-466](), [README.md:9-18]()

### Python Version Matching

For optimal results, it is recommended to run PyInstXtractor using the same version of Python that was used to create the executable [pyinstxtractor.py:19-22](). This is primarily to prevent `marshal` unmarshalling errors when extracting the PYZ archive [pyinstxtractor.py:391-396]().

If a version mismatch is detected, the script may output a warning and skip PYZ extraction to avoid crashes:
```text
[!] Warning: This script is running in a different Python version than the one used to build the executable.
[!] Please run this script in Python X.Y to prevent extraction errors during unmarshalling
[!] Skipping pyz extraction
```
Sources: [pyinstxtractor.py:391-396](), [README.md:18]()

## Extraction Process

The extraction is handled by the `PyInstArchive` [pyinstxtractor.py:109]() class, which follows a linear pipeline to locate the PyInstaller cookie, parse the Table of Contents (TOC), and write files to disk.

```mermaid
sequenceDiagram
    participant User
    participant Main as "pyinstxtractor.py (Main)"
    participant Arch as "PyInstArchive Class"
    participant FS as "File System"
    
    User->>Main: Execute with filename
    Main->>Arch: __init__(path)
    Main->>Arch: open()
    Main->>Arch: checkFile() (Search for MAGIC cookie)
    Main->>Arch: getCArchiveInfo()
    Main->>Arch: parseTOC()
    Main->>Arch: extractFiles()
    
    loop For each CTOCEntry
        Arch->>Arch: Read & Decompress (zlib)
        Arch->>FS: Write to <filename>_extracted/
    end
    
    Arch->>Arch: _fixBarePycs() (Patch .pyc headers)
    Main->>User: Display success message
```
Sources: [pyinstxtractor.py:109-119](), [pyinstxtractor.py:137-182](), [pyinstxtractor.py:273-346](), [pyinstxtractor.py:447-466]()

### Archive Item Types

PyInstaller archives contain various item types, identified by a single character flag in the `CTOCEntry` [pyinstxtractor.py:99-106]() `typeCmprsData` attribute [pyinstxtractor.py:105](). PyInstXtractor handles these as follows:

| Type Flag | PyInstaller Constant | Processing Behavior |
|-----------|----------------------|---------------------|
| `s` | `ARCHIVE_ITEM_PYSOURCE` | Python script (Entry Point). Written as `.pyc` with fixed header. |
| `M` | `ARCHIVE_ITEM_PYPACKAGE` | Python package. Written as `.pyc` with fixed header. |
| `m` | `ARCHIVE_ITEM_PYMODULE` | Python module. Written as `.pyc` with fixed header. |
| `z` / `Z` | `ARCHIVE_ITEM_PYZ` | PYZ archive. Extracted to a sub-directory via `_extractPyz` [pyinstxtractor.py:372](). |
| `d` | `ARCHIVE_ITEM_DEPENDENCY` | Shared library dependency. Written to disk. |
| `o` | `ARCHIVE_ITEM_RUNTIME_OPTION` | Runtime configuration. Not extracted as a standalone file. |

Sources: [pyinstxtractor.py:296-344](), [pyinstxtractor.py:372-375]()

## Output Structure

Upon successful execution, PyInstXtractor creates a dedicated directory named `<filename>_extracted` [pyinstxtractor.py:46-47](). 

The structure typically includes:
- **Entry Points**: `.pyc` files that were originally the main scripts [pyinstxtractor.py:308-316]().
- **PYZ Sub-directory**: A folder named `PYZ-00.pyz_extracted` containing all modules bundled in the PYZ archive [pyinstxtractor.py:372-444]().
- **Fixed Headers**: All extracted `.pyc` files have their headers automatically repaired by `_fixBarePycs` [pyinstxtractor.py:349-370]() to match the expected format for decompilers [pyinstxtractor.py:87-88]().

For a detailed breakdown of the directory layout and file naming conventions, see [Output Structure](#3.2).

## Special Cases

### Linux ELF Binaries
PyInstXtractor natively supports the extraction of Linux ELF binaries [README.md:44-48](). The extraction logic remains identical as the PyInstaller `CArchive` structure is appended to the end of the ELF file, similar to how it is appended to Windows PE files. The `checkFile` [pyinstxtractor.py:137]() method performs a reverse search for the `MAGIC` [pyinstxtractor.py:112]() cookie regardless of the host executable format.

### Encrypted PYZ Archives
If a PYZ archive is encrypted, PyInstXtractor cannot decompress the individual modules. It will instead dump the encrypted contents as-is with an `.encrypted` extension to allow for manual analysis [pyinstxtractor.py:67-68](), [pyinstxtractor.py:437-442](). For automated handling of encrypted archives, users are referred to [Related Projects](#7) like `pyinstxtractor-ng`.

Sources: [pyinstxtractor.py:67-68](), [pyinstxtractor.py:137-169](), [pyinstxtractor.py:437-442](), [README.md:44-48]()

---

