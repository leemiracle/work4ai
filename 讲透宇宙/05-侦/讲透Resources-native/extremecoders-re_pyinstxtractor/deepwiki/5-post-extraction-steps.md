<!-- source: DeepWiki mcp.deepwiki.com · repo extremecoders-re/pyinstxtractor · page 5 Post-Extraction Steps · fetched 2026-11-16 -->

# Post-Extraction Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides guidance on what to do after successfully extracting a PyInstaller executable using PyInstXtractor. It covers how to interpret the extracted files and how to recover source code from Python bytecode files. For information about the extraction process itself, see [Usage Guide](#3).

## Understanding the Extracted Directory Structure

After running PyInstXtractor, your files will be extracted to a directory named after the original executable with `_extracted` appended. Understanding this directory structure is crucial for effective analysis.

### Code Entity Mapping: Extraction Components

The following diagram maps the logical components of a PyInstaller bundle to the specific entities handled by the `PyInstArchive` class.

```mermaid
flowchart TD
    subgraph "PyInstArchive_Output"
        direction LR
        main_pyc["Main script (.pyc)"]
        pyz["PYZ-00.pyz (PYZ Archive)"]
        pyz_extracted["PYZ-00.pyz_extracted/"]
        pyiboot["pyiboot01_bootstrap.pyc"]
        pyimod["pyimod0*.pyc (Runtime Modules)"]
        resources["Resources / Data Files"]
        binaries["Compiled Libraries (.dll, .so)"]
    end
    
    pyz -- "Extracted by PyInstArchive.extractFiles" --> pyz_extracted
    pyz_extracted -- "Contains" --> module_pycs["Module .pyc files"]
```

The key components of the extracted directory include:

- **Main script**: Usually named the same as the original executable with a `.pyc` extension. PyInstXtractor identifies these as "Possible entry points" during the execution of `PyInstArchive.extractFiles` [README.md:29-31]().
- **PYZ archive**: Named `PYZ-00.pyz`, this contains compressed Python modules. It is processed separately if found in the `tocList` [README.md:32-33]().
- **PYZ-00.pyz_extracted folder**: Contains all the Python modules extracted from the PYZ archive.
- **pyiboot01_bootstrap.pyc**: PyInstaller's bootstrap code [README.md:30]().
- **PyInstaller modules**: Files named like `pyimod0*.pyc` that are part of PyInstaller's runtime.
- **Resources and binaries**: Other files included in the executable such as images, data files, and compiled libraries.

Sources: [README.md:22-36](), [README.md:32-34]()

## Decompiling Python Bytecode

After extraction, you'll need to decompile the `.pyc` files to recover readable Python source code. PyInstXtractor automatically fixes the headers of these files so they can be recognized by standard decompilers [README.md:4-5]().

For detailed instructions and examples, see **[Decompiling Python Bytecode](#5.1)**.

### Recommended Decompilers

| Decompiler | Description | Link |
|------------|-------------|------|
| **Uncompyle6** | Supports Python 1.5 through 3.8 | [GitHub](https://github.com/rocky/python-uncompyle6/) |
| **Decompyle++ (pycdc)** | C++ based decompiler; supports newer Python versions (3.10+) | [GitHub](https://github.com/zrax/pycdc) |

Sources: [README.md:38-43]()

## Version Compatibility Considerations

It is critical to use a decompiler compatible with the Python version used to create the executable. PyInstXtractor detects and displays this version during the extraction process [README.md:26]().

### Workflow: Matching Python Environments

```mermaid
flowchart TD
    start["'Python version' from PyInstXtractor Log"] --> compatibility{"Version Match?"}
    compatibility -- "Yes" --> decompile["Run Decompiler (e.g., Uncompyle6)"]
    compatibility -- "No" --> alternative["Use pycdc or matching Python Env"]
    
    decompile --> success["Recovered .py Source"]
    alternative --> retry["Retry Decompilation"]
```

It is highly recommended to run both the extraction and the decompiler using the same version of Python as the target executable to prevent `unmarshalling errors` when processing the PYZ archive [README.md:18]().

Sources: [README.md:18](), [README.md:26]()

## Identifying Key Application Logic

After decompilation, you must locate the entry point to understand the program flow:

1.  **Entry point identification**: Look for files mentioned as "Possible entry point" in the PyInstXtractor console output [README.md:30-31]().
2.  **Main application logic**: Often resides in the main script file or modules imported within the PYZ archive.
3.  **Dependencies**: Check the `PYZ-00.pyz_extracted` directory for third-party libraries used by the application [README.md:32-33]().

### Analysis Process

```mermaid
flowchart TD
    entry["Entry point .pyc (from log)"] --> decompile_entry["Decompile to .py"]
    decompile_entry --> imports["Analyze 'import' statements"]
    imports --> dependencies["Locate modules in PYZ-00.pyz_extracted"]
    dependencies --> main_logic["Trace Application Logic"]
```

Sources: [README.md:22-36]()

## Troubleshooting Common Issues

### Unmarshalling Errors
If the PYZ archive fails to extract or modules are corrupted, ensure you are running `pyinstxtractor.py` with the correct Python major/minor version [README.md:18]().

### Obfuscated or Encrypted Code
Some executables may use obfuscation or encryption. While PyInstXtractor recovers the bytecode, the resulting source code may have mangled names. If the PYZ archive is encrypted, the standard script may fail to extract it. In such cases, specialized tools like `pyinstxtractor-ng` are required as they support encrypted PyInstaller executables [README.md:52-53]().

Sources: [README.md:18](), [README.md:52-53]()

---

