<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 7 Related Projects · fetched 2026-11-16 -->

# Related Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides information about projects related to PyInstXtractor that form part of the broader ecosystem for extracting and analyzing PyInstaller executables. This page covers the specialized implementations `pyinstxtractor-ng` and `pyinstxtractor-web`, as well as the complementary decompilation tools required for a full reverse-engineering workflow.

## PyInstXtractor Ecosystem

PyInstXtractor is part of a family of tools designed to extract content from PyInstaller-generated executables. While the original Python script (`pyinstxtractor.py`) is the focus of this repository, there are two other implementations with different characteristics and use cases.

### Ecosystem Relationship Diagram

This diagram maps the high-level project names to their specific implementation technologies and repositories.

```mermaid
flowchart TD
    subgraph "PyInstXtractor_Ecosystem"
        direction LR
        pyinstxtractor["pyinstxtractor.py
        (Python_Implementation)"]
        
        pyinstxtractor_ng["pyinstxtractor-ng
        (Standalone_C++_Binary)"]
        
        pyinstxtractor_web["pyinstxtractor-web
        (Go/GopherJS_Implementation)"]
    end
    
    "PyInstaller_Executable" --> pyinstxtractor
    "PyInstaller_Executable" --> pyinstxtractor_ng
    "PyInstaller_Executable" --> pyinstxtractor_web
    
    pyinstxtractor --> "Extracted_.pyc_Files"
    pyinstxtractor_ng --> "Extracted_.pyc_Files"
    pyinstxtractor_web --> "Extracted_.pyc_Files"
```

Sources: [README.md:50-54]()

### pyinstxtractor.py (Original Tool)

The original PyInstXtractor is a Python script that requires a Python environment to run. It supports a wide range of PyInstaller versions and can extract both Windows executables and Linux ELF binaries [README.md:44-46]().

**Key characteristics:**
- **Implementation:** Pure Python [README.md:3-3]().
- **Dependencies:** Requires Python (preferably matching the version used to create the executable to avoid unmarshalling errors) [README.md:18-19]().
- **Platform support:** Cross-platform (Windows, Linux, macOS).
- **PyInstaller version support:** Extensive (2.0 through 6.19.0 tested) [README.md:5-5]().

Sources: [README.md:3-7](), [README.md:18-19](), [README.md:44-46]()

### pyinstxtractor-ng

`pyinstxtractor-ng` is a standalone binary version of PyInstXtractor designed for environments where a Python interpreter is not available or when dealing with protected binaries.

**Key characteristics:**
- **Implementation:** Compiled standalone binary [README.md:52-53]().
- **Dependencies:** No external dependencies (self-contained).
- **Encryption Support:** Unlike the base script, it supports encrypted PyInstaller executables [README.md:53-53]().
- **Repository:** [https://github.com/pyinstxtractor/pyinstxtractor-ng](https://github.com/pyinstxtractor/pyinstxtractor-ng)

Sources: [README.md:52-53]()

### pyinstxtractor-web

`pyinstxtractor-web` is a browser-based implementation that allows users to extract PyInstaller executables directly in a web browser without installing any software locally.

**Key characteristics:**
- **Implementation:** Written in Go and compiled to JavaScript via GopherJS [README.md:54-54]().
- **Execution environment:** Client-side web browser.
- **Repository:** [https://github.com/pyinstxtractor/pyinstxtractor-go](https://github.com/pyinstxtractor/pyinstxtractor-go)

Sources: [README.md:54-54]()

## Complementary Tools

PyInstXtractor tools focus specifically on extracting contents (CArchive and PYZ) from PyInstaller executables. To work with the resulting bytecode, additional tools are required to perform decompilation.

### Python Decompilers

After extracting `.pyc` files, these decompilers are used to convert Python bytecode back to source code:

| Decompiler | Description | Repository |
|------------|-------------|------------|
| `Uncompyle6` | Python bytecode decompiler for Python versions 1.5 through 3.8 | [https://github.com/rocky/python-uncompyle6/](https://github.com/rocky/python-uncompyle6/) |
| `Decompyle++` (`pycdc`) | C++ implementation of a Python bytecode decompiler, often better for newer Python versions | [https://github.com/zrax/pycdc](https://github.com/zrax/pycdc) |

Sources: [README.md:38-43]()

## Extraction and Analysis Workflow

The following diagram illustrates the workflow from a packed executable to recovered source code, identifying the specific tools used at each stage.

```mermaid
flowchart LR
    "test.exe" --> extraction["Extraction_Stage"]
    
    subgraph extraction["Extraction_Stage"]
        direction TB
        "pyinstxtractor.py"
        "pyinstxtractor-ng"
        "pyinstxtractor-web"
    end
    
    extraction --> output_dir["test.exe_extracted/"]
    
    subgraph output_dir["Extracted_Directory"]
        direction TB
        pyc["Entry_Point_(.pyc)"]
        pyz_dir["PYZ-00.pyz_extracted/"]
    end
    
    pyc --> decomp["Decompilation_Stage"]
    pyz_dir --> decomp
    
    subgraph decomp["Decompilation_Stage"]
        direction TB
        "uncompyle6"
        "pycdc"
    end
    
    decomp --> "Recovered_.py_Source"
```

Sources: [README.md:23-36](), [README.md:38-43]()

## Comparison of Implementations

| Feature | `pyinstxtractor.py` | `pyinstxtractor-ng` | `pyinstxtractor-web` |
|---------|------------------|-------------------|---------------------|
| **Implementation** | Python | Compiled binary | Go & GopherJS |
| **Python dependency** | Required | Not required | Not required |
| **Environment** | Local machine | Local machine | Web browser |
| **Encryption Support** | No | Yes | No |
| **PyInstaller Versions** | 2.0 - 6.19.0 | All supported | Varies |
| **Modification** | High (Script) | Low (Compiled) | Medium (Go) |

Sources: [README.md:5-5](), [README.md:50-54]()

## Testing Infrastructure

The PyInstXtractor project maintains a dedicated repository for regression testing across the vast number of supported PyInstaller versions.

```mermaid
flowchart TD
    subgraph "Testing_Framework"
        repo["pyinstxtractor-test-binaries"]
        script["pyinstxtractor.py"]
    end
    
    repo --> v2["v2.0_-_v2.1_Binaries"]
    repo --> v3["v3.0_-_v4.10_Binaries"]
    repo --> v5["v5.0_-_v6.19.0_Binaries"]
    
    v2 & v3 & v5 --> validation["Automated_Extraction_Test"]
    script --> validation
    validation --> status["Supported_Version_List"]
```

Sources: [README.md:5-5]()

---

