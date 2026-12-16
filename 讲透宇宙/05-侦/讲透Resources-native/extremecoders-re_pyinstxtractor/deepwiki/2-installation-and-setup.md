<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing and setting up PyInstXtractor, a Python script that extracts contents from PyInstaller-generated executables. For information about actually using the tool after installation, see the [Usage Guide]().

## System Requirements

PyInstXtractor has minimal requirements and is designed to run across different platforms and Python versions:

- **Python Compatibility**: Works with both Python 2.x and 3.x [README.md:5-5]().
- **Operating Systems**: Windows, Linux, and macOS [README.md:44-46]().
- **Dependencies**: No external dependencies beyond the Python standard library (e.g., `zlib`, `marshal`, `struct`).
- **Disk Space**: Minimal (< 1MB for the script itself).

### Technical Environment Mapping

The following diagram bridges the natural language requirements to the code entities and runtime environment.

**Diagram: Environment to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "System_Requirements"
        python["Python Interpreter (2.x or 3.x)"]
        os["OS (Windows/Linux/macOS)"]
    end
    
    subgraph "Code_Entity_Space"
        script["pyinstxtractor.py"]
        entry["__main__ block"]
        archiveClass["PyInstArchive Class"]
    end
    
    python -- "invokes" --> script
    os -- "provides file access to" --> script
    script -- "initializes" --> archiveClass
    
    subgraph "Input_Data"
        exe["PyInstaller Executable"]
    end
    
    archiveClass -- "parses" --> exe
```
Sources: [README.md:3-5](), [README.md:13-16](), [README.md:44-48]()

## Installation Methods

PyInstXtractor is distributed as a standalone Python script. It can be obtained using one of the following methods:

### Method 1: Direct Download
The simplest approach is to download the script directly from the GitHub repository:
1. Visit the [PyInstXtractor GitHub repository](https://github.com/extremecoders-re/pyinstxtractor).
2. Download the `pyinstxtractor.py` file.
3. Save it to your preferred directory.

### Method 2: Git Clone
For easier updates in the future, clone the entire repository:
```bash
git clone https://github.com/extremecoders-re/pyinstxtractor.git
```

### Alternative Tools
If you prefer not to use the Python script directly, consider these alternatives:
1. **pyinstxtractor-ng**: A standalone binary version that doesn't require Python to run and supports encrypted executables [README.md:52-53]().
2. **pyinstxtractor-web**: A browser-based version powered by Go and GopherJS [README.md:54-54]().

Sources: [README.md:9-16](), [README.md:51-54]()

## Version Compatibility

PyInstXtractor supports a wide range of PyInstaller versions, from 2.0 through 6.19.0 [README.md:5-5]().

| PyInstaller Version Range | Support Status |
|---------------------------|----------------|
| 2.0 - 2.1                 | Supported      |
| 3.0 - 3.6                 | Supported      |
| 4.0 - 4.10                | Supported      |
| 5.0 - 5.13.2              | Supported      |
| 6.0.0 - 6.19.0            | Supported      |

The tool has been tested extensively with these versions and likely works with others as well [README.md:5-5]().

Sources: [README.md:5-5]()

## Important Setup Considerations

### Python Version Matching
It is **strongly recommended** to run PyInstXtractor using the same version of Python that was used to generate the executable [README.md:18-18](). This is critical to prevent unmarshalling errors while extracting the `PYZ` archive [README.md:18-18]().

### Linux ELF Support
PyInstXtractor can natively extract Linux ELF binaries without requiring additional platform-specific tools [README.md:44-46]().

**Diagram: Setup Logic Flow**
```mermaid
flowchart TD
    start["Target: PyInstaller Executable"] --> checkVer["Determine Target Python Version"]
    checkVer --> match["Use Matching Python Interpreter"]
    match --> run["python pyinstxtractor.py <filename>"]
    
    subgraph "Execution_Logic"
        run --> parse["PyInstArchive.checkFile()"]
        parse --> extract["PyInstArchive.extractFiles()"]
    end
    
    extract --> fix["_fixBarePycs()"]
    fix --> done["Extracted & Fixed .pyc Files"]
```
Sources: [README.md:18-18](), [README.md:23-33]()

## Installation Verification

To verify that PyInstXtractor is correctly set up:
1. Open a terminal.
2. Navigate to the directory containing `pyinstxtractor.py`.
3. Run the script against a known PyInstaller executable [README.md:13-16]():

```bash
python pyinstxtractor.py test.exe
```

A successful setup will produce output identifying the PyInstaller and Python versions found within the archive [README.md:23-33]():

```text
[+] Processing test.exe
[+] Pyinstaller version: 2.1+
[+] Python version: 36
...
[+] Successfully extracted pyinstaller archive: test.exe
```

Sources: [README.md:13-16](), [README.md:22-36]()

## System Architecture

The following diagram shows how the script interacts with the filesystem and external decompilers after setup.

**Diagram: System Interaction and Data Flow**
```mermaid
flowchart TD
    subgraph "Input_Layer"
        EXE["PyInstaller Binary"]
    end

    subgraph "Processing_Layer"
        PY["pyinstxtractor.py"]
        CA["CArchive Parser"]
        PYZ["PYZ Archive Extractor"]
    end

    subgraph "Output_Layer"
        DIR["<filename>_extracted/"]
        PYC["Fixed .pyc Files"]
    end

    EXE --> PY
    PY --> CA
    CA --> PYZ
    PYZ --> DIR
    DIR --> PYC
    
    subgraph "Post_Extraction"
        U6["uncompyle6"]
        CPP["Decompyle++"]
    end
    
    PYC --> U6
    PYC --> CPP
```
Sources: [README.md:3-5](), [README.md:35-43]()

---

