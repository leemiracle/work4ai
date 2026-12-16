<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [util/ghidrathon_configure.py](util/ghidrathon_configure.py)

</details>



This document covers the complete process for installing and configuring Ghidrathon in your Ghidra environment. It provides an overview of the installation workflow, key configuration components, and the files involved in setting up the Python-Java bridge that enables Python 3 scripting within Ghidra.

For detailed information about specific prerequisites and dependency versions, see [Prerequisites and Dependencies](#2.1). For in-depth coverage of the configuration script functionality, see [Configuration Script](#2.2). For building Ghidrathon from source code, see [Building from Source](#2.3).

## Installation Overview

Ghidrathon installation involves three main phases: dependency setup, Python environment configuration, and Ghidra extension installation. The process requires coordinating multiple components including the Jep library, Python interpreter paths, and Ghidra's extension system.

The installation creates a bridge between your local Python environment and Ghidra's Java runtime through the Jep (Java Embedded Python) library. This bridge is configured via the `ghidrathon_configure.py` script, which generates a `ghidrathon.save` file containing the necessary Python interpreter paths and configuration data.

## Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckReq["Verify Requirements"]
    CheckReq --> DownloadRelease["Download Ghidrathon Release"]
    DownloadRelease --> InstallDeps["Install Python Dependencies"]
    InstallDeps --> RunConfig["Run ghidrathon_configure.py"]
    RunConfig --> InstallExt["Install Extension in Ghidra"]
    InstallExt --> RestartGhidra["Restart Ghidra"]
    RestartGhidra --> Complete["Installation Complete"]
    
    CheckReq --> ReqDetails["Python >= 3.8.0<br/>Jep == 4.2.0<br/>Ghidra >= 10.3.2<br/>Java >= 17.0.0"]
    InstallDeps --> PipInstall["pip install -r requirements.txt"]
    RunConfig --> ConfigScript["ghidrathon_configure.py<br/><ghidra_install_dir>"]
    ConfigScript --> SaveFile["Creates ghidrathon.save"]
    InstallExt --> GhidraUI["File > Install Extensions..."]
```

**Installation Workflow Diagram**

The workflow shows the sequential steps required to install Ghidrathon, from initial requirement verification through final Ghidra restart. Each step validates the previous step's success before proceeding.

Sources: [README.md:20-54](), [util/ghidrathon_configure.py:35-156]()

## Configuration System Architecture

```mermaid
flowchart TB
    subgraph "Python Environment"
        PythonInterp["sys.executable"]
        PythonHome["sys.base_prefix"] 
        JepModule["jep module (v4.2.0)"]
    end
    
    subgraph "Configuration Process"
        ConfigScript["ghidrathon_configure.py"]
        ValidateJep["Validate Jep Version"]
        ValidatePaths["Validate Python Paths"]
        CreateSave["Create ghidrathon.save"]
    end
    
    subgraph "Configuration Files"
        SaveFile["ghidrathon.save"]
        SavePath["GHIDRATHON_SAVE_PATH"]
        RequirementsTxt["requirements.txt"]
    end
    
    subgraph "Ghidra Integration"
        GhidraInstall["Ghidra Install Directory"]
        Extension["Ghidrathon Extension"]
        Interpreter["GhidrathonInterpreter"]
    end
    
    PythonInterp --> ConfigScript
    PythonHome --> ConfigScript
    JepModule --> ValidateJep
    ConfigScript --> ValidateJep
    ConfigScript --> ValidatePaths
    ConfigScript --> CreateSave
    CreateSave --> SaveFile
    SavePath --> SaveFile
    RequirementsTxt --> JepModule
    
    SaveFile --> GhidraInstall
    Extension --> Interpreter
    Interpreter --> SaveFile
```

**Configuration System Architecture**

This diagram illustrates how the `ghidrathon_configure.py` script bridges the Python environment with Ghidra's extension system. The script validates the Python setup and creates the `ghidrathon.save` file that the `GhidrathonInterpreter` uses at runtime.

Sources: [util/ghidrathon_configure.py:40-94](), [util/ghidrathon_configure.py:122-126]()

## Key Configuration Components

### ghidrathon_configure.py Script

The configuration script performs several critical validation and setup tasks:

- **Jep Version Validation**: Verifies that Jep version 4.2.0 is installed by checking the `version.py` file in the Jep module directory [util/ghidrathon_configure.py:47-62]()
- **Python Path Detection**: Captures `sys.executable` and `sys.base_prefix` values from the running Python interpreter [util/ghidrathon_configure.py:74-94]()
- **Save File Generation**: Creates a JSON-formatted configuration file containing Python interpreter paths [util/ghidrathon_configure.py:96-130]()

### Configuration File Structure 

The `ghidrathon.save` file contains two essential keys:
- `executable`: Path to the Python interpreter binary
- `home`: Path to the Python installation home directory

These values are defined by constants in the configuration script [util/ghidrathon_configure.py:19-20]():

```python
PYTHON_HOME_DIR_KEY = "home"
PYTHON_EXECUTABLE_FILE_KEY = "executable"
```

### Environment Variable Support

The configuration system supports custom save file locations via the `GHIDRATHON_SAVE_PATH` environment variable [util/ghidrathon_configure.py:97-124](). When set, this variable overrides the default save location within the Ghidra install directory.

## Installation Requirements

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| Python | >= 3.8.0 | Runtime interpreter for Python scripts |
| Jep | == 4.2.0 | Java-Python bridge library |
| Ghidra | >= 10.3.2 | Host application for the extension |
| Java | >= 17.0.0 | Required by Ghidra and Jep |

The script enforces exact version matching for Jep to ensure compatibility [util/ghidrathon_configure.py:18](), [util/ghidrathon_configure.py:57-62]().

## Installation Commands

The standard installation sequence from the release package:

```bash
# Install Python dependencies
python -m pip install -r requirements.txt

# Configure Ghidrathon for your Python environment  
python ghidrathon_configure.py <absolute_path_to_ghidra_install_dir>
```

For custom save file locations:

```bash
# Linux/macOS
export GHIDRATHON_SAVE_PATH="/path/to/custom/dir"

# Windows  
set GHIDRATHON_SAVE_PATH="C:\path\to\custom\dir"

python ghidrathon_configure.py <absolute_path_to_ghidra_install_dir>
```

Sources: [README.md:32-42](), [util/ghidrathon_configure.py:97-124]()

## Virtual Environment Support

Ghidrathon supports Python virtual environments by running the configuration script from within the activated virtual environment. The script captures the virtual environment's Python interpreter paths and stores them in the configuration file. To switch virtual environments, re-run the configuration script from the new environment.

Sources: [README.md:59-61]()

## Next Steps

After completing the basic installation:

- Review [Prerequisites and Dependencies](#2.1) for detailed version requirements and compatibility information
- Understand the [Configuration Script](#2.2) internals for troubleshooting and advanced configuration
- Learn about [Building from Source](#2.3) if you need to modify or build Ghidrathon yourself

The installation process prepares Ghidrathon for use through Ghidra's interactive console, script manager, and headless mode, as covered in the [User Interfaces](#5) section.

Sources: [README.md:18-98]()

---

