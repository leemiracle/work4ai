<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyinstxtractor.py](pyinstxtractor.py)

</details>



This page defines codebase-specific terms, technical jargon, and domain concepts essential for understanding the PyInstXtractor implementation and the PyInstaller archive format.

## Core Concepts & Data Structures

### CArchive
The primary container format used by PyInstaller to bundle Python scripts, shared libraries, and metadata into a single executable [pyinstxtractor.py:16-17](). It consists of a payload, a Table of Contents (TOC), and a trailing Cookie [pyinstxtractor.py:191-200]().

### Cookie
A data structure located at the end of a PyInstaller executable used to identify the archive and locate the Table of Contents. PyInstXtractor performs a reverse search for the `MAGIC` bytes to find this structure [pyinstxtractor.py:141-163]().

| Attribute | Description | Code Pointer |
| :--- | :--- | :--- |
| `MAGIC` | The 8-byte string `MEI\014\013\012\013\016` | [pyinstxtractor.py:112]() |
| `lengthofPackage` | Total size of the PyInstaller package | [pyinstxtractor.py:192]() |
| `toc` | Offset to the Table of Contents | [pyinstxtractor.py:192]() |
| `tocLen` | Length of the Table of Contents | [pyinstxtractor.py:192]() |
| `pyver` | Python version used to create the archive | [pyinstxtractor.py:192]() |

### CTOCEntry
An internal class representing a single entry in the CArchive Table of Contents [pyinstxtractor.py:99-106]().

**Data Mapping: Code to Logic**

```mermaid
graph TD
    subgraph "CTOCEntry Structure [pyinstxtractor.py:99]"
        A["CTOCEntry Instance"] --> B["position: Offset in file"]
        A --> C["cmprsdDataSize: Size on disk"]
        A --> D["uncmprsdDataSize: Size after zlib"]
        A --> E["cmprsFlag: 1 if compressed, 0 if raw"]
        A --> F["typeCmprsData: Entry Type (s, M, m, etc.)"]
        A --> G["name: Filename or Module name"]
    end
```
Sources: [pyinstxtractor.py:99-107]()

---

## Archive Components

### PYZ Archive
A secondary archive (usually named `PYZ-00.pyz`) found within the CArchive [pyinstxtractor.py:231](). It contains the bulk of the compiled Python modules (`.pyc` files) bundled with the application [pyinstxtractor.py:21-22](). PyInstXtractor handles these by identifying the `PYZ` magic header and unmarshalling the embedded TOC [pyinstxtractor.py:233-242]().

### Entry Point
The script or scripts executed by the PyInstaller bootloader to start the application. PyInstXtractor identifies these by looking for entries with types `s` (script) or `m` (module) that are likely to be the main execution logic [pyinstxtractor.py:80-81]().

### Bare PYC
Compiled Python files (`.pyc`) stored within the CArchive that lack the standard Python bytecode header (Magic Number + Timestamp/Hash) [pyinstxtractor.py:117](). PyInstXtractor retroactively fixes these headers using `_fixBarePycs` to ensure they are compatible with decompilers [pyinstxtractor.py:87-88]().

---

## Technical Operations

### Reverse Search
The process of scanning the executable from the end toward the beginning to find the `MAGIC` cookie [pyinstxtractor.py:148-164](). This is necessary because the PyInstaller payload is prepended to the bootloader, making the cookie's absolute position variable.

### Type Codes
Characters in the `CTOCEntry.typeCmprsData` field that define the nature of the extracted file [pyinstxtractor.py:105]().

| Code | Meaning | Handling in Code |
| :--- | :--- | :--- |
| `s` | Python Script (Entry Point) | [pyinstxtractor.py:255]() |
| `m` | Python Module | [pyinstxtractor.py:255]() |
| `M` | Compiled Python Module | [pyinstxtractor.py:255]() |
| `z` | Compressed Data / PYZ | [pyinstxtractor.py:255]() |
| `b` | Binary File (DLL/SO) | [pyinstxtractor.py:255]() |

**System Logic Flow: Extraction Pipeline**

```mermaid
graph LR
    subgraph "PyInstArchive Logic [pyinstxtractor.py:109]"
        OP["open()"] --> CF["checkFile()"]
        CF --> GCI["getCArchiveInfo()"]
        GCI --> PT["parseTOC()"]
        PT --> EF["extractFiles()"]
        EF --> FBP["_fixBarePycs()"]
    end

    subgraph "Data Entities"
        CF -- "Finds" --> Cookie["MAGIC Cookie"]
        PT -- "Populates" --> TOC["tocList (CTOCEntry)"]
        EF -- "Processes" --> PYZ["PYZ Archive"]
    end
```
Sources: [pyinstxtractor.py:109-120](), [pyinstxtractor.py:137-143](), [pyinstxtractor.py:185-188]()

---

## Jargon & Abbreviations

*   **ELF Extraction**: The ability of the script to process Linux Executable and Linkable Format binaries natively [README.md:44-46]().
*   **Magic Number**: A 4-byte identifier at the start of `.pyc` files that indicates the Python version used for compilation. PyInstXtractor extracts this from the `struct` module or known entries to fix "bare" files [pyinstxtractor.py:116]().
*   **Unmarshalling**: The process of converting a string of bytes back into a Python object. PyInstXtractor uses `marshal.load()` to read the TOC of PYZ archives [pyinstxtractor.py:93]().
*   **Zlib Decompression**: The standard compression algorithm used by PyInstaller. PyInstXtractor uses `zlib.decompress()` to expand entries where `cmprsFlag` is set [pyinstxtractor.py:94]().

Sources: [pyinstxtractor.py:1-118](), [README.md:1-59]()